"""Run original GAME's live bounce, angular owner and reactive forecast."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_EDI, UC_X86_REG_EIP,
                               UC_X86_REG_ESP, UC_X86_REG_ESI, UC_X86_REG_FPCW)

BOUNCE, FORECAST, ITERATE_FIRST, ITERATE_NEXT = 0x20023d90, 0x2005d3c0, 0x2004dac0, 0x2004db10
OBSERVE_BOUNCE = 0x2005db80
TARGET, DRAW = 23, 8192
PUBLISHED, BASE, ANGLES, ANGULAR = (12.,25.,30.75), (10.,20.,30.), (90.,0.,15.), (720.,0.,360.)
RAW_BODY = 0x4000


def verify(game,evidence):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("retail",evidence)
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw=game.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ref.GAME_SHA256
    target=ref.ENTITIES+TARGET*0x2c8
    trace=ref.OTHER
    observers=tuple(ref.ACTORS+i*ref.ACTOR_SIZE for i in range(3))

    class Fixture(ref.Fixture):
        def __init__(self, *, velocity=(200,0,0), normal=(-1,0,0), damp=True, wet=False,
                     hit_bits=0, target_bits=0, gravity=False, fraction=.5):
            super().__init__(raw,draw=DRAW)
            self.wet=wet
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.put(0x202db224,ref.ENTITIES)
            self.put(0x202db25c,500)
            self.cpu.mem_write(trace, bytes(48))
            self.cpu.mem_write(trace,struct.pack("<f",fraction))
            self.vector(trace+0x10,normal)
            self.put(trace+0x20,hit_bits)
            self.cpu.mem_write(trace+0x28,struct.pack("<H",TARGET))
            self.put(target+0xc4,target_bits)
            self.put(ref.SHOT+0x10,0x3000000 if damp else 0x1000000)
            self.put(ref.SHOT+0x14,5 if gravity else 2)
            self.put(ref.SHOT+0x18,500)
            self.vector(ref.SHOT+0x20,BASE)
            self.vector(ref.SHOT+0x2c,velocity)
            self.put(ref.SHOT+0x38,2)
            self.put(ref.SHOT+0x3c,500)
            self.vector(ref.SHOT+0x44,ANGLES)
            self.vector(ref.SHOT+0x50,ANGULAR)
            self.vector(ref.SHOT+0xe0,PUBLISHED)
            self.vector(ref.SHOT+0x150,(71,72,73))
            self.put(ref.SHOT+0x13c,0x0280e091)
            self.put(ref.SHOT+0x1a4,650)
            self.put(ref.SHOT+0x274,981)
            self.put(ref.SHOT+0x278,982)
            for i, actor in enumerate(observers):
                self.put(actor+0x1164, ref.SHOT if i<2 else ref.OTHER)
                self.put(actor+0xa4, 4 if i==1 else 5)
            self.events=[]

        def observe(self,cpu,ip,size,context):
            sp=cpu.reg_read(UC_X86_REG_ESP)
            if ip==ref.TRAP:
                assert [self.get(sp+i*4) for i in range(1,5)]==[0x3c,ref.SHOT+0xe0,0xffffffff,0x20]
                self.events.append(["water",self.wet])
                self.stop_after_call(result=32 if self.wet else 0)
            elif ip==ref.DRAW:
                self.events.append(["rng",self.draw])
                self.stop_after_call(result=self.draw)
            elif ip==FORECAST:
                assert cpu.reg_read(UC_X86_REG_ESI)==ref.SHOT
                assert self.vector(ref.SHOT+0x150)==(0,0,0)
                assert [self.get(ref.SHOT+k) for k in (0x274,0x278)]==[981,982]
                assert self.get(ref.SHOT+0x18)==self.get(ref.SHOT+0x3c)==550
                self.events.append(["forecast"])
            elif ip==ITERATE_FIRST:
                assert cpu.reg_read(UC_X86_REG_ESI)==0xffffffff
                self.events.append(["actor_begin"])
                self.stop_after_call(result=observers[0])
            elif ip==ITERATE_NEXT:
                actor=cpu.reg_read(UC_X86_REG_EAX)
                assert cpu.reg_read(UC_X86_REG_EDI)==0xffffffff
                i=observers.index(actor)+1
                self.stop_after_call(result=observers[i] if i<len(observers) else 0)
            elif ip==OBSERVE_BOUNCE:
                assert cpu.reg_read(UC_X86_REG_EAX)==observers[0]
                self.events.append(["actor_react",0])
                self.stop_after_call()
            else:
                return super().observe(cpu,ip,size,context)

        def run(self):
            stack=ref.STACK+0xf000
            self.put(stack,ref.STOP)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.reg_write(UC_X86_REG_EAX,ref.SHOT)
            self.cpu.reg_write(UC_X86_REG_EDI,trace)
            self.cpu.emu_start(BOUNCE,ref.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP and self.cpu.reg_read(UC_X86_REG_ESP)==stack+4
            def trajectory(offset):
                return {"type":self.get(ref.SHOT+offset), "time":self.get(ref.SHOT+offset+4),
                        "base":self.vector(ref.SHOT+offset+12),"delta":self.vector(ref.SHOT+offset+24)}
            return {"calls":self.events,"audible":self.cpu.reg_read(UC_X86_REG_EAX),
                    "position":trajectory(0x14),"angular":trajectory(0x38),
                    "current":self.vector(ref.SHOT+0xe0),
                    "ground":struct.unpack("<H",self.cpu.mem_read(ref.SHOT+10,2))[0],
                    "forecast":self.vector(ref.SHOT+0x150),"forecast_time":[self.get(ref.SHOT+k) for k in (0x274,0x278)]}

    cases={
        "wall_dry":{},
        "wet":{"wet":True},
        "body_both":{"hit_bits":RAW_BODY,"target_bits":RAW_BODY},
        "trace_damping_only":{"hit_bits":RAW_BODY},
        "target_refresh_only":{"target_bits":RAW_BODY},
        "slow_floor_body":{"velocity":(10,0,-10),"normal":(0,0,1),"hit_bits":RAW_BODY,"target_bits":RAW_BODY},
        "speed_change_equal_100":{"velocity":(50,0,0),"damp":False},
        "floor_continuing":{"velocity":(70,0,-80),"normal":(0,0,1)},
        "signed_hit_time":{"velocity":(110,0,-180),"normal":(0,0,1),"gravity":True,"fraction":-.25},
    }
    out={name:Fixture(**args).run() for name,args in cases.items()}
    for name,value in out.items():
        labels=[row[0] for row in value["calls"]]
        expected=["water","rng"]
        if name in {"body_both","target_refresh_only"}:
            expected+=["forecast","actor_begin","actor_react"]
        if name=="slow_floor_body":
            expected=["water"]
        assert labels==expected,(name,labels)
    assert out["speed_change_equal_100"]["audible"]==0 and out["wall_dry"]["audible"]==1
    assert out["trace_damping_only"]["position"]["delta"]==(-25,0,0)
    assert out["target_refresh_only"]["position"]["delta"]==(-100,0,0)
    return {"original_game_sha256":ref.GAME_SHA256,"cases":out}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("evidence",type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())),indent=2))
