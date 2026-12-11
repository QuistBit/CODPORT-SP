"""Run original Actor throw into the real GAME grenade factory with isolated engine leaves."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EDI,
    UC_X86_REG_EIP, UC_X86_REG_ESP, UC_X86_REG_FPCW,
)

THROW, CREATE, SPAWN, MODEL_INDEX, PUBLISH = 0x200687B0, 0x20025210, 0x20045FA0, 0x20044600, 0x200448F0
RECOMPUTE, RELEASE = 0x2005D190, 0x2005DE30
HELD_DEADLINE = 1279
GAME_SEED = 0x200A6330
INITIAL_SEED = 0x50182918
WEAPON_SHA = "e6c9f4d39655dfa315c6caca022699816dba2e28efa0e41f4a0cff0f40bc5409"
LAUNCH = (14.25,-3.5,72.125)
VELOCITY = (0.0,0.0,483.125)
MODELED_INDEX = 43
WEAPON_ID = 3


def load_reference(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail_actor_reference", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def weapon_fields(path):
    payload = path.read_bytes()
    assert hashlib.sha256(payload).hexdigest() == WEAPON_SHA
    parts = payload.rstrip().decode("ascii").split("\\")
    assert parts[0] == "WEAPONFILE"
    fields = dict(zip(parts[1::2], parts[2::2], strict=True))
    return {key: (int(fields[key]) if key != "projectileModel" else fields[key])
            for key in ("damage", "explosionInnerDamage", "explosionOuterDamage", "explosionRadius", "fuseTime", "projectileModel")}


def verify(game, witness, reference_path):
    raw = game.read_bytes()
    ref = load_reference(reference_path)
    assert hashlib.sha256(raw).hexdigest() == ref.GAME_SHA256
    fields = weapon_fields(witness)
    fields_by_offset = {0x1C0:"damage", 0x30C:"explosionInnerDamage",
                        0x310:"explosionOuterDamage", 0x308:"explosionRadius"}
    client, origin, motion, model_name = (ref.OTHER + offset for offset in (0x100, 0x200, 0x220, 0x320))
    set_string = ref.SHIM + 0x30

    class Fixture(ref.Fixture):
        def __init__(self, *, has_model=True, client_time=None, recalculated=False,
                     counts=4, velocity=VELOCITY, seed=INITIAL_SEED, synthetic_weapon=False, held=False):
            super().__init__(raw)
            self.has_model = has_model
            self.client_time = client_time
            self.recalculated = recalculated
            self.counts = counts
            self.velocity = velocity
            self.seed = seed
            self.held = held
            self.entries = []
            self.put(GAME_SEED,seed)
            self.put(self.entity+0x104,0 if client_time is None else client)
            self.put(self.entity+0x1D8,100)
            self.put(client+0x34,0 if client_time is None else client_time)
            self.vector(origin,LAUNCH)
            self.vector(motion,velocity)
            self.put(ref.MODEL+0x31C,model_name)
            self.cpu.mem_write(model_name,(fields["projectileModel"] if has_model else "").encode("ascii")+b"\0")
            self.payload = [37, 183, 41, 297] if synthetic_weapon else [fields[key] for key in fields_by_offset.values()]
            for (offset, value) in zip(fields_by_offset,self.payload,strict=True):
                self.put(ref.MODEL+offset,value)
            self.put(0x200E9A90,set_string)
            self.put(0x202E05D0,0x231)
            self.put(ref.ACTORS+0x1168,WEAPON_ID)
            self.put(ref.ACTORS+0x116C,17)
            self.put(ref.ACTORS+0x1170,1)
            self.put(ref.ACTORS+0x1174,counts)
            self.vector(ref.ACTORS+0x1178,LAUNCH)
            self.vector(ref.ACTORS+0x1190,velocity)
            if held:
                self.put(ref.ACTORS+0x1164,ref.SHOT)
                self.put(ref.SHOT+0x1A4,HELD_DEADLINE)
                self.put(ref.SHOT+0x204,self.entity)
                self.put(ref.SHOT+0xA0,0xA1)
                self.put(ref.SHOT+0x274,702)
                self.put(ref.SHOT+0x278,703)
                self.vector(ref.SHOT+0x150,(77,66,55))
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)

        def observe(self, cpu, ip, size, context):
            stack = cpu.reg_read(UC_X86_REG_ESP)
            eax = cpu.reg_read(UC_X86_REG_EAX)
            if ip == CREATE:
                assert eax == WEAPON_ID and cpu.reg_read(UC_X86_REG_EDX) == self.entity
                launch = self.vector(self.get(stack+4))
                speed = self.vector(cpu.reg_read(UC_X86_REG_ECX))
                self.entries.append(["factory", self.get(stack+8), launch, speed])
            elif ip == SPAWN:
                self.entries.append(["allocate"])
                self.stop_after_call(result=ref.SHOT)
            elif ip == set_string:
                out, value = self.get(stack+4),self.get(stack+8)
                assert (out,value) in ((ref.SHOT+0x12E,0x231),(ref.ACTORS+0x116C,0))
                cpu.mem_write(out, struct.pack("<H",value))
                self.entries.append(["set_classname" if value else "clear_target",value])
                self.stop_after_call()
            elif ip == MODEL_INDEX:
                assert self.has_model and cpu.reg_read(UC_X86_REG_EDI) == model_name
                self.entries.append(["projectile_model"])
                self.stop_after_call(result=MODELED_INDEX)
            elif ip == PUBLISH:
                assert eax == ref.SHOT
                self.entries.append(["publish", self.get(ref.SHOT+0x1A4),
                                     self.get(ref.SHOT+0x13C), self.get(GAME_SEED)])
                self.stop_after_call()
            elif ip == RECOMPUTE:
                assert self.get(stack+4) == self.entity+0xE0 and self.get(stack+20) == 1
                self.entries.append(["recompute",self.recalculated])
                if self.recalculated:
                    self.vector(eax,(2.25,8.5,6.125))
                    self.vector(self.get(stack+16),self.velocity)
                self.stop_after_call(pop_bytes=20,result=int(self.recalculated))
            elif ip == RELEASE:
                self.entries.append(["release_same_allocation"])
            elif ip == ref.TRAP and self.get(stack+4) == 0x42:
                assert self.held and self.get(stack+8) == ref.SHOT
                self.entries.append(["link_held",self.vector(ref.SHOT+0xE0),self.vector(ref.SHOT+0x2C)])
                self.stop_after_call()
            else:
                previous = len(self.calls)
                super().observe(cpu,ip,size,context)
                for name in self.calls[previous:]:
                    self.entries.append([name])

        def run(self, *, wrapper=False, fuse=775):
            stack = ref.STACK + 0xF000
            self.put(stack,ref.STOP)
            self.put(stack+4,ref.SLOT if wrapper else origin)
            self.put(stack+8,fuse)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.reg_write(UC_X86_REG_EAX,WEAPON_ID)
            self.cpu.reg_write(UC_X86_REG_EDX,self.entity)
            self.cpu.reg_write(UC_X86_REG_ECX,motion)
            self.cpu.emu_start(THROW if wrapper else CREATE,ref.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == ref.STOP
            assert self.cpu.reg_read(UC_X86_REG_ESP) == stack+4
            if not wrapper:
                assert self.cpu.reg_read(UC_X86_REG_EAX) == ref.SHOT
            launch = (2.25,8.5,6.125) if self.recalculated else LAUNCH
            rng = ((self.seed*214013+2531011)*214013+2531011) & 0xFFFFFFFF
            duration = self.client_time or (5000 if wrapper else fuse)
            if self.held:
                assert wrapper and self.entries == [["recompute",self.recalculated],["release_same_allocation"],
                    ["detach_model"],["tag_index"],["tag_matrix"],["link_held",launch,self.velocity],["clear_target",0]]
                assert self.get(ref.ACTORS+0x1164) == ref.SHOT
                assert self.get(ref.ACTORS+0x1174) == self.counts and self.get(ref.ACTORS+0x1170) == 0
                assert self.get(ref.SHOT+0x1A4) == HELD_DEADLINE and self.get(GAME_SEED) == self.seed
                assert self.vector(ref.SHOT+0x20) == self.vector(ref.SHOT+0xE0) == launch
                assert self.vector(ref.SHOT+0x2C) == self.velocity and self.vector(ref.SHOT+0x150) == (0,0,0)
                assert [self.get(ref.SHOT+i) for i in (0x14,0x18,0xA0,0xF8,0x144,0x204,0x274,0x278)] == [
                    5,ref.TICK,0xA0,ref.SLOT,self.entity,0,702,703]
                return {"calls":self.entries,"actor_grenade_reference":True,"remaining_ammo":self.counts,
                        "fuse_deadline":HELD_DEADLINE,"legal_tag_origin":ref.POSITION,
                        "final_origin":launch,"forecast_times":[702,703],"rng_draws":0}
            expected = [["factory",5000 if wrapper else fuse,launch,self.velocity],
                        ["allocate"],["set_classname",0x231]]
            if wrapper:
                expected.insert(0,["recompute",self.recalculated])
            if self.has_model:
                expected.append(["projectile_model"])
            expected.append(["publish",ref.TICK+duration,0x0280E091,rng])
            if wrapper:
                expected.append(["clear_target",0])
            assert self.entries == expected, (self.entries,expected)
            u8 = lambda offset: self.cpu.mem_read(ref.SHOT+offset,1)[0]
            u32 = lambda offset: self.get(ref.SHOT+offset)
            vec = lambda offset: self.vector(ref.SHOT+offset)
            assert (u8(0),u8(3),u8(0x12D)) == (3,WEAPON_ID,MODELED_INDEX if self.has_model else 0)
            assert (u32(0x10),u32(0xA0),u32(0xF8),u32(0x144)) == (0x03000000,0xA0,ref.SLOT,self.entity)
            assert (u32(0x1A8),u32(0x1F0),u32(0x1F4)) == (8,3,4)
            assert [u32(offset) for offset in (0x1E0,0x1E4,0x1E8,0x1EC)] == self.payload
            assert (u32(0x14),u32(0x18),u32(0x38),u32(0x3C)) == (5,ref.TICK,2,ref.TICK)
            assert vec(0x20) == vec(0xE0) == launch and vec(0x2C) == self.velocity
            assert vec(0x44) == vec(0xEC) and self.get(client+0x34)==0
            assert self.get(ref.ACTORS+0x1170) == int(not wrapper)
            assert self.get(ref.ACTORS+0x1174) == self.counts-int(wrapper and self.counts>0)
            assert self.get(ref.ACTORS+0x1164) == 0
            return {"calls":self.entries, "actor_grenade_reference":False,
                    "remaining_ammo":self.get(ref.ACTORS+0x1174),"remaining_preparation":self.get(ref.ACTORS+0x1170),
                    "damage":self.payload, "owner_slot":u32(0xF8), "projectile_model_index":u8(0x12D),
                    "fuse_deadline":u32(0x1A4), "think_selector":u32(0x1A8),
                    "linear_trajectory":[u32(0x14),u32(0x18),vec(0x20),vec(0x2C)],
                    "angular_trajectory":[u32(0x38),u32(0x3C),vec(0x44),vec(0x50)],
                    "init_and_collision":[u32(0x10),u32(0xA0),u32(0x13C),u32(0x1F0),u32(0x1F4)],
                    "initial_rng":self.seed,"final_rng":self.get(GAME_SEED)}

    cases = {
        "factory_explicit_775":Fixture().run(),
        "factory_zero_fuse":Fixture().run(fuse=0),
        "factory_client_timer":Fixture(client_time=1351).run(fuse=2100),
        "factory_zero_client_timer":Fixture(client_time=0).run(fuse=2100),
        "factory_no_model":Fixture(has_model=False).run(fuse=2900),
        "factory_registered_damage_fields":Fixture(synthetic_weapon=True).run(),
        "actor_new_cached_launch":Fixture().run(wrapper=True),
        "actor_new_recalculated_launch":Fixture(recalculated=True).run(wrapper=True),
        "actor_new_without_ammo_decrement":Fixture(counts=0).run(wrapper=True),
        "actor_new_downward_second_seed":Fixture(velocity=(0.0,0.0,-315.625),seed=1).run(wrapper=True),
        "actor_held_cached_launch":Fixture(held=True).run(wrapper=True),
        "actor_held_recalculated_launch":Fixture(held=True,recalculated=True).run(wrapper=True),
    }
    return {"original_game_sha256":ref.GAME_SHA256,"original_weapon_sha256":WEAPON_SHA,
            "original_weapon_fields":fields,"cases":cases}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_game",type=Path)
    parser.add_argument("original_weapon",type=Path)
    parser.add_argument("--evidence-root",type=Path,default=Path(__file__).resolve().parent.parent)
    args=parser.parse_args()
    ref_path=args.evidence_root/"iteration-0339/verify_retail_actor_grenade_reference.py"
    print(json.dumps(verify(args.original_game,args.original_weapon,ref_path),indent=2))
