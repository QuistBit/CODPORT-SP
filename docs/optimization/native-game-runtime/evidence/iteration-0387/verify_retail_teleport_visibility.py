"""Execute original Actor teleport visibility samples with controlled ENGINE sight replies."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

from unicorn.x86_const import (
    UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_EDI, UC_X86_REG_EIP,
    UC_X86_REG_ESP, UC_X86_REG_FPCW,
)

ENTRY = 0x2006AC50
DISTANCE_LIMIT = 0x202DC11C
SCALE = 0x2009A300
VIEWER, ACTOR = 1, 19


def compare(game, reference):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("retail_actor", reference)
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    raw = game.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ref.GAME_SHA256
    eye, origin = ref.OTHER+0x100, ref.OTHER+0x200

    class Trial(ref.Fixture):
        def __init__(self, distance, limit, clear):
            super().__init__(raw)
            self.eye=(20.0,30.0,80.0)
            self.origin=(20.0+distance,30.0,80.0)
            self.calls=[]
            self.clear=clear
            self.vector(eye,self.eye)
            self.vector(origin,self.origin)
            self.cpu.mem_write(DISTANCE_LIMIT,struct.pack("<f",limit))
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027F)

        def observe(self,cpu,ip,size,context):
            if ip != ref.TRAP:
                return super().observe(cpu,ip,size,context)
            sp=cpu.reg_read(UC_X86_REG_ESP)
            op,result,start,mins,maxs,end,viewer,actor,mask=[self.get(sp+4*i) for i in range(1,10)]
            assert (op,mins,maxs,viewer,actor,mask)==(0x34,0,0,VIEWER,ACTOR,1)
            assert self.vector(start)==self.eye
            self.calls.append([x-y for x,y in zip(self.vector(end),self.origin)])
            self.put(result,int(len(self.calls)!=self.clear))
            self.stop_after_call()

        def run(self):
            sp=ref.STACK+0xF000
            for i,v in enumerate((ref.STOP,VIEWER,ACTOR)):
                self.put(sp+4*i,v)
            self.cpu.reg_write(UC_X86_REG_ESP,sp)
            self.cpu.reg_write(UC_X86_REG_EBX,eye)
            self.cpu.reg_write(UC_X86_REG_EDI,origin)
            self.cpu.emu_start(ENTRY,ref.STOP,count=1500)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP
            assert self.cpu.reg_read(UC_X86_REG_ESP)==sp+4
            return self.cpu.reg_read(UC_X86_REG_EAX)

    scale=struct.unpack("<f",Trial(0,0,0).cpu.mem_read(SCALE,4))[0]
    assert scale > 0
    cases={}
    for name,distance,limit,clear,n,result in (
        ("outside_range",64,scale*64**2-1,1,0,0),
        ("exact_range_first_clear",64,scale*64**2,1,1,1),
        ("fourth_clear",64,1e9,4,4,1),
        ("all_blocked",64,1e9,0,11,0),
    ):
        f=Trial(distance,limit,clear)
        actual=f.run()
        assert (len(f.calls),actual)==(n,result),(name,f.calls,actual)
        cases[name]={"result":result,"queries":n,"destination_offsets":f.calls}
    assert cases["all_blocked"]["destination_offsets"][:4]==cases["fourth_clear"]["destination_offsets"]
    return {"original_game_sha256":ref.GAME_SHA256,"handler":hex(ENTRY),"distance_scale":scale,
            "sight_query":{"import":0x34,"mask":1,"player_then_actor_exclusions":True,"point_query":True},
            "cases":cases,"controlled":"ENGINE sight answers, test viewpoint and range cell"}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("game",type=Path)
    p.add_argument("reference",type=Path)
    print(json.dumps(compare(**vars(p.parse_args())),indent=2))
