"""Compare live native Actor preparation in the port fixture with original GAME x86."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_FPCW,
)

CHECK, RECOMPUTE = 0x200685A0, 0x2005D190
MASK, NONE, WORLD = 0x0280e091, 2047, 2046
METHODS = (
    "actor_motion", "player_velocity", "no_enemy", "no_ammo", "no_gravity", "already_held",
    "ally_inside_radius", "ally_outside_radius", "hostile_excluded", "first_sight_block",
    "held_recompute_refused", "held_recompute_admitted", "registry_stale_before_call",
    "shooter_slot_reused", "target_moves_during_query", "registry_changed_during_query", "terminal_world_no_sentient",
)


def reference_module(evidence):
    sys.dont_write_bytecode = True
    path = evidence / "iteration-0339/verify_retail_actor_grenade_reference.py"
    spec = importlib.util.spec_from_file_location("retail_actor_reference", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def f32(n):
    return struct.unpack("<f", struct.pack("<f", float(n)))[0]


def verify(original, dll, driver, weapon, evidence):
    ref = reference_module(evidence)
    data = original.read_bytes()
    assert hashlib.sha256(data).hexdigest() == ref.GAME_SHA256
    shooter = ref.ACTORS
    target_actor = shooter + ref.ACTOR_SIZE
    target_entity = ref.ENTITIES + (ref.SLOT+1)*0x2c8
    ally_entity = target_entity + 0x2c8
    source, ss_target, ss_ally = (ref.SENTIENT + i * 0x60 for i in range(3))
    raw_offset, base, launch, velocity, client = (ref.OTHER + i for i in (0x100,0x120,0x140,0x160,0xa00))
    get_vector, get_mode, set_mode, push_vector = (ref.SHIM+i for i in (0x30,0x40,0x50,0x60))

    class Retail(ref.Fixture):
        def __init__(self, scenario):
            super().__init__(data)
            self.scenario = scenario
            self.sights = self.traces = 0
            self.terminal = -1
            self.result = (-777,)*3
            self.put(shooter+4,source)
            self.put(source+0x34,ss_target if scenario != 2 else 0)
            self.put(0x202db238,source)
            self.put(0x202db224,ref.ENTITIES)
            self.put(ref.ENTITIES+0x163b7c,0)
            self.put(ref.MODEL+0x308,512)
            self.put(shooter+0x1164,ref.SHOT if scenario in (5,10,11) else 0)
            self.put(shooter+0x1168,3)
            self.put(shooter+0x116c,25)
            self.put(shooter+0x1170,7)
            self.put(shooter+0x1174,0 if scenario==3 else 4)
            self.vector(shooter+0x1178,(-111,)*3)
            self.vector(shooter+0x1184,(-222,)*3)
            self.vector(shooter+0x1190,(-333,)*3)
            self.vector(self.entity+0xe0,(0,0,0))
            self.vector(raw_offset,(0,0,0))
            self.vector(base,(12,0,0))
            self.vector(launch,(-777,)*3)
            self.vector(velocity,(-777,)*3)
            self.put(0x202dc12c,0)
            self.cpu.mem_write(0x2012f968,struct.pack("<f",0.0 if scenario==4 else 800.0))
            for address,value in ((0x202e05e2,25),(0x202e05e6,23),(0x202e05e8,24)):
                self.cpu.mem_write(address,struct.pack("<H",value))
            for address,destination in ((0x200e9960,get_vector),(0x200e9950,get_mode),
                                        (0x200e9a90,set_mode),(0x200e99a0,push_vector)):
                self.put(address,destination)
            for i in range(36):
                self.put(source+i*0x60+0x5c,0xffffffff)
            for s,e,team in ((source,self.entity,1),(ss_target,target_entity,2),
                             (ss_ally,ally_entity,2 if scenario==8 else 1)):
                self.put(s,e)
                self.put(s+4,team)
                self.put(s+0x5c,0)
            self.put(target_entity+0x108,0 if scenario==1 else target_actor)
            if scenario==1:
                self.put(target_entity+0x104,client)
                self.vector(target_entity+0xe0,(384,-6,0))
                self.vector(client+0x20,(8,6,0))
            else:
                self.vector(target_entity+0xe0,(384,6,-8) if scenario==0 else (384,0,0))
                self.vector(target_actor+0x278,(12,-6,8) if scenario==0 else (0,0,0))
            self.vector(ally_entity+0xe0,(460 if scenario <= 1 else 384 if scenario == 8 else 384+(24.5 if scenario==6 else 25.0),0,0))

        def observe(self,cpu,ip,size,context):
            stack=cpu.reg_read(UC_X86_REG_ESP)
            if ip==get_vector:
                self.vector(self.get(stack+8),(0,0,0))
                self.stop_after_call()
            elif ip==get_mode:
                self.stop_after_call(result=23)
            elif ip==set_mode:
                field,mode=self.get(stack+4),self.get(stack+8)
                assert field==shooter+0x116c and mode==23
                self.put(field,mode)
                self.stop_after_call()
            elif ip==push_vector:
                self.result=self.vector(self.get(stack+4))
                self.stop_after_call()
            elif ip==ref.TRAP:
                syscall,out,_,_,_,end,skip=[self.get(stack+i) for i in range(4,29,4)]
                assert skip==ref.SLOT
                if syscall==0x34:
                    assert self.get(stack+32)==NONE and self.get(stack+36)==MASK
                    self.sights+=1
                    self.put(out,23 if self.scenario==9 else 0)
                else:
                    assert syscall==0x32 and self.get(stack+32)==MASK
                    self.traces+=1
                    self.terminal=self.vector(end)[0]
                    self.cpu.mem_write(out,bytes(48))
                    self.cpu.mem_write(out,struct.pack("<f",0.75 if self.scenario==16 else 1.0))
                    self.cpu.mem_write(out+0x28,struct.pack("<H",WORLD if self.scenario==16 else NONE))
                self.stop_after_call()
            else:
                super().observe(cpu,ip,size,context)

        def run(self):
            recompute=self.scenario in (10,11)
            stack=ref.STACK+0xf000
            arguments=(base,raw_offset,23,velocity,int(self.scenario==11)) if recompute else (ref.SLOT,)
            for index, value in enumerate((ref.STOP,*arguments)):
                self.put(stack+4*index,value)
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.reg_write(UC_X86_REG_EAX,launch)
            self.cpu.reg_write(UC_X86_REG_ESI,shooter)
            self.cpu.emu_start(RECOMPUTE if recompute else CHECK,ref.STOP,count=20000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP
            ready=self.get(shooter+0x1170)
            published=self.result
            status=int(ready==1)
            hasLaunch=hasVelocity=0
            if recompute:
                status=self.cpu.reg_read(UC_X86_REG_EAX)
                hasLaunch=int(self.vector(launch)!=(-777,)*3)
                hasVelocity=int(self.vector(velocity)!=(-777,)*3)
                published=self.vector(velocity) if hasVelocity else (0,)*3
            return {
                "sight":self.sights,"box":self.traces,"terminal_x":self.terminal,"status":status,
                "ready":ready,"ammo":self.get(shooter+0x1174),"busy":0,
                "stored_mode":{23:0,25:2}[self.get(shooter+0x116c)],
                "has_launch":hasLaunch,"has_velocity":hasVelocity,"result":published,
                "stored_launch":self.vector(shooter+0x1178),
                "stored_offset":self.vector(shooter+0x1184),
                "stored_velocity":self.vector(shooter+0x1190),
            }

    result = subprocess.run((str(driver.resolve()),str(dll.resolve()),str(weapon.resolve())),
                            check=True,capture_output=True,text=True)
    records = {}
    standalone = {}
    for expected_index,line in enumerate(result.stdout.splitlines()):
        num,sight,box,terminal,status,ready,ammo,busy,mode,has_launch,has_velocity,*floats=line.split()
        assert int(num)==expected_index and len(floats)==12
        values = list(map(f32,floats))
        observed = {
            "sight":int(sight),"box":int(box),"terminal_x":f32(terminal),"status":int(status),
            "ready":int(ready),"ammo":int(ammo),"busy":int(busy),"stored_mode":int(mode),
            "has_launch":int(has_launch),"has_velocity":int(has_velocity),"result":tuple(values[:3]),
            "stored_launch":tuple(values[3:6]),"stored_offset":tuple(values[6:9]),
            "stored_velocity":tuple(values[9:12]),
        }
        name = METHODS[expected_index]
        if 12 <= expected_index <= 15:
            assert observed["status"]==-1 and observed["busy"]==0 and observed["result"]==(-777,)*3
            assert observed["sight"]==(0 if expected_index==12 else 1) and not observed["box"]
            if expected_index==13:
                assert observed["ready"]==99
            else:
                assert observed["ready"]==7 and observed["stored_launch"]==(-111,)*3
                assert observed["stored_offset"]==(-222,)*3 and observed["stored_velocity"]==(-333,)*3
            standalone[name]=observed
        else:
            retail = Retail(expected_index).run()
            assert observed==retail, (name,observed,retail)
            records[name]=observed
    assert len(records)==13 and len(standalone)==4
    for name, aim in (("actor_motion",297),("player_velocity",294),
                      ("hostile_excluded",288),("held_recompute_admitted",291)):
        assert records[name]["status"]==1 and records[name]["terminal_x"]==aim, (name,records[name])
    return {"original_game_sha256":ref.GAME_SHA256,"original_weapon_sha256":hashlib.sha256(weapon.read_bytes()).hexdigest(),
            "compared":records,"port_lifetime_cases":standalone}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_game",type=Path)
    parser.add_argument("fixture_dll",type=Path)
    parser.add_argument("driver",type=Path)
    parser.add_argument("weapon",type=Path)
    parser.add_argument("--evidence-root",type=Path,default=Path(__file__).resolve().parent.parent)
    args=parser.parse_args()
    print(json.dumps(verify(args.original_game,args.fixture_dll,args.driver,args.weapon,args.evidence_root),indent=2))
