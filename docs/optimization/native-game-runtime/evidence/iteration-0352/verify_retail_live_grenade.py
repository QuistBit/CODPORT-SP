"""Execute the original GAME live grenade flight owner with controlled ENGINE results."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_EDI, UC_X86_REG_EIP, UC_X86_REG_ESP, UC_X86_REG_FPCW

RUN, IMPACT, FREE, SEGMENT, THINK, EXPIRE = 0x20024940, 0x20024020, 0x20046200, 0x200442D0, 0x2001E8F0, 0x20024590
MASK, PRIORITY = 0x0280e091, 0x200a5aec
OWNER, TARGET, WORLD, NONE = 43, 23, 2046, 2047
START = (10.0,20.0,30.0)


def load_reference(path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail_actor_reference", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def verify(game, evidence):
    payload = game.read_bytes()
    ref = load_reference(evidence / "iteration-0339/verify_retail_actor_grenade_reference.py")
    assert hashlib.sha256(payload).hexdigest() == ref.GAME_SHA256
    target = ref.ENTITIES + TARGET*0x2C8

    class Fixture(ref.Fixture):
        def __init__(self, *, vz=0, motion=True, bounce=True, water=False, support=False, no_impact=False,
                     bypass=False, due=False, start_solid=False, impact_normal=None):
            super().__init__(payload)
            self.vz = vz
            self.motion = motion
            self.bounce = bounce
            self.water = water
            self.support = support
            self.no_impact = no_impact
            self.bypass = bypass
            self.due = due
            self.start_solid = start_solid
            self.impact_normal = impact_normal
            self.events = []
            self.traces = 0
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.cpu.mem_write(ref.SHOT,b"\x03")
            self.put(ref.SHOT+0x10,0x03000000 if bounce else 0)
            self.put(ref.SHOT+0x14,2)
            self.put(ref.SHOT+0x18,450)
            self.vector(ref.SHOT+0x20,START)
            self.vector(ref.SHOT+0x2C,(100,0,vz) if motion else (0,0,0))
            self.vector(ref.SHOT+0xE0,START)
            self.put(ref.SHOT+0xF8,OWNER)
            self.put(ref.SHOT+0x13C,MASK)
            self.put(ref.SHOT+0x178,500)
            self.put(ref.SHOT+0x1A4,550 if due else 650)
            self.put(ref.SHOT+0x1A8,8)
            self.put(ref.SHOT+0x1E4,250)
            self.put(ref.SHOT+0x1F0,3)
            self.put(target+0xC4,0x4000)
            self.put(target+0x134,0x80000 if bypass else 0)
            self.put(0x20294fec,0)

        def observe(self, cpu, ip, size, context):
            stack = cpu.reg_read(UC_X86_REG_ESP)
            if ip == ref.TRAP:
                cmd = self.get(stack+4)
                if cmd == 0x3C:
                    assert [self.get(stack+offset) for offset in (8,12,16)] == [ref.SHOT+0xE0,0xffffffff,0x20]
                    self.events.append(["medium",self.water])
                    self.stop_after_call(result=0x20 if self.water else 0)
                elif cmd == 0x42:
                    assert self.get(stack+8) == ref.SHOT
                    self.events.append(["link",self.vector(ref.SHOT+0xE0)])
                    self.stop_after_call()
                else:
                    assert cmd == 0x3B, cmd
                    out,start,end,owner,mask,priority = [self.get(stack+offset) for offset in (8,12,16,20,24,28)]
                    assert owner == OWNER and priority == PRIORITY
                    self.traces += 1
                    going, finish = self.vector(start),self.vector(end)
                    self.events.append(["trace",going,finish,mask,self.get(target+0xC4)])
                    slot = TARGET if self.bypass and self.traces == 1 else NONE
                    fraction = 0.5 if slot == TARGET or (self.impact_normal is not None and self.traces == 1) else 1.0
                    surface = 0
                    if self.no_impact:
                        slot,fraction,surface = WORLD,0.5,0x10
                    if self.support and self.traces == 2:
                        slot,fraction = WORLD,0.5
                    hit = tuple(a + (b-a)*fraction for a,b in zip(going,finish,strict=True))
                    cpu.mem_write(out,bytes(48))
                    cpu.mem_write(out,struct.pack("<f",fraction))
                    self.vector(out+4,hit)
                    self.vector(out+0x10,(0,0,self.impact_normal if self.impact_normal is not None else 1))
                    self.put(out+0x1C,surface)
                    cpu.mem_write(out+0x28,struct.pack("<H",slot))
                    if self.start_solid and self.traces == 1:
                        cpu.mem_write(out+0x2F,b"\x01")
                    self.stop_after_call()
            elif ip == SEGMENT:
                assert self.get(stack+4) == ref.SHOT and self.get(stack+16) == 3
                self.events.append(["segment",self.get(stack+12)])
                self.stop_after_call()
            elif ip == IMPACT:
                assert self.get(stack+4) == ref.SHOT
                fraction = struct.unpack("<f",cpu.mem_read(cpu.reg_read(UC_X86_REG_EBX),4))[0]
                self.events.append(["impact",fraction])
                self.cpu.mem_write(ref.SHOT,b"\x00")
                self.stop_after_call()
            elif ip == THINK:
                self.events.append(["think"])
            elif ip == EXPIRE:
                assert self.get(stack+4) == ref.SHOT and self.get(ref.SHOT+0x1A4) == 0
                self.events.append(["expire"])
                self.stop_after_call()
            elif ip == FREE:
                assert self.get(stack+4) == ref.SHOT
                self.events.append(["free"])
                self.stop_after_call()
            else:
                return super().observe(cpu,ip,size,context)

        def run(self):
            stack = ref.STACK+0xf000
            self.put(stack,ref.STOP)
            self.put(stack+4,ref.SHOT)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.emu_start(RUN,ref.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP) == ref.STOP
            assert self.cpu.reg_read(UC_X86_REG_ESP) == stack+4
            assert self.get(target+0xC4) == 0x4000 and self.get(ref.SHOT+0x13C) == MASK
            return dict(calls=self.events,origin=self.vector(ref.SHOT+0xE0),
                        z_base=self.vector(ref.SHOT+0x20)[2],deadline=self.get(ref.SHOT+0x1A4))

    args = {
        "clear_bounce":{}, "clear_no_bounce":{"bounce":False},
        "support_raise":{"support":True}, "flat_due":{"motion":False,"due":True},
        "flat_pending":{"motion":False}, "moving_due":{"due":True},
        "steep_air":{"vz":900}, "steep_underwater":{"vz":900,"water":True},
        "noimpact":{"bounce":False,"no_impact":True},
        "target_contents_retry":{"bypass":True}, "startsolid":{"start_solid":True,"bounce":False},
        "water_threshold_equal":{"vz":30}, "water_threshold_above":{"vz":31},
        "water_threshold_negative":{"vz":-31},
        "impact_wall":{"impact_normal":0.6}, "impact_floor":{"impact_normal":0.8},
    }
    cases = {name:Fixture(**values).run() for name,values in args.items()}
    order = {
        "clear_bounce":"trace trace link segment think",
        "clear_no_bounce":"trace link segment think",
        "support_raise":"trace trace link segment impact",
        "flat_due":"expire", "flat_pending":"",
        "moving_due":"trace trace link segment think expire",
        "steep_air":"medium trace trace link segment think",
        "steep_underwater":"medium trace trace link segment think",
        "noimpact":"trace link segment free",
        "target_contents_retry":"trace trace trace link segment think",
        "startsolid":"trace link segment impact",
        "water_threshold_equal":"trace trace link segment think",
        "water_threshold_above":"medium trace trace link segment think",
        "water_threshold_negative":"medium trace trace link segment think",
        "impact_wall":"trace link segment impact", "impact_floor":"trace trace link segment think",
    }
    for name,expected in order.items():
        assert [event[0] for event in cases[name]["calls"]] == expected.split(), (name,cases[name])
    assert cases["support_raise"]["origin"] == (20,20,30.75) and cases["support_raise"]["z_base"] == 30.75
    assert cases["clear_bounce"]["calls"][1][1:3] == [(20,20,30),(20,20,28.5)]
    assert cases["flat_due"]["deadline"] == cases["moving_due"]["deadline"] == 0
    assert [cases[name]["calls"][1][3] for name in ("steep_air","steep_underwater")] == [MASK|0x20,MASK]
    assert [event[4] for event in cases["target_contents_retry"]["calls"][:3]] == [0x4000,0,0x4000]
    assert cases["startsolid"]["calls"][-1] == ["impact",0]
    assert cases["noimpact"]["origin"] == (15,20,30)
    raw = Fixture().cpu
    constants = {key:struct.unpack(fmt,raw.mem_read(address,struct.calcsize(fmt)))[0] for key,address,fmt in (
        ("moving_distance",0x2009a1d8,"<f"), ("vertical_medium_speed",0x2009a5c0,"<d"),
        ("support_normal_z",0x2009a1c4,"<f"), ("support_probe_depth",0x2009a2d0,"<f"))}
    return {"original_game_sha256":ref.GAME_SHA256,"constants":constants,"cases":cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original_game",type=Path)
    parser.add_argument("--evidence-root",type=Path,default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    print(json.dumps(verify(args.original_game,args.evidence_root),indent=2))
