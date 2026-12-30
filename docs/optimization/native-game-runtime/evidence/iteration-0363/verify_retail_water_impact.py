"""Read the direction original GAME sends to the water event and next impact."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
from unicorn.x86_const import (UC_X86_REG_EBX, UC_X86_REG_EIP, UC_X86_REG_ESI,
                               UC_X86_REG_ESP, UC_X86_REG_FPCW)

def reference(path):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("retail",path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def run(game,evidence):
    ref=reference(evidence/"iteration-0339/verify_retail_actor_grenade_reference.py")
    flight=reference(evidence/"iteration-0352/verify_retail_live_grenade.py")
    data=game.read_bytes()
    assert hashlib.sha256(data).hexdigest()==ref.GAME_SHA256

    class Fixture(ref.Fixture):
        def __init__(self,z):
            super().__init__(data)
            self.z=z
            self.rays=[]
            self.direction=None
            self.impact=None
            self.event=ref.STACK+0xc000
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.cpu.mem_write(ref.SHOT,b"\x03")
            self.put(ref.SHOT+0x14,5)
            self.put(ref.SHOT+0x18,450)
            self.vector(ref.SHOT+0x20,(10,20,30))
            self.vector(ref.SHOT+0x2c,(100,0,z))
            self.vector(ref.SHOT+0xe0,(10,20,30))
            self.put(ref.SHOT+0xf8,flight.OWNER)
            self.put(ref.SHOT+0x13c,flight.MASK)
            self.put(ref.SHOT+0x178,500)
            self.put(ref.SHOT+0x1a4,650)
            self.put(ref.SHOT+0x1a8,8)
            self.put(ref.SHOT+0x1e4,250)
            self.put(ref.SHOT+0x1f0,3)
            self.put(0x20294fec,0)

        def observe(self,cpu,ip,size,context):
            sp=cpu.reg_read(UC_X86_REG_ESP)
            if ip==ref.TRAP:
                cmd=self.get(sp+4)
                if cmd==0x3c:
                    self.stop_after_call(result=0)
                    return
                if cmd==0x42:
                    self.stop_after_call()
                    return
                assert cmd==0x3b,cmd
                out,p,q,owner,mask,priority=[self.get(sp+offset) for offset in (8,12,16,20,24,28)]
                assert owner==flight.OWNER and priority==flight.PRIORITY
                start,end=self.vector(p),self.vector(q)
                water=not self.rays
                self.rays.append([mask,start,end])
                contact=tuple((a+b)*.5 for a,b in zip(start,end,strict=True))
                cpu.mem_write(out,bytes(48))
                cpu.mem_write(out,struct.pack("<f",.5))
                self.vector(out+4,contact)
                self.vector(out+0x10,(0,0,1) if water else (1,0,0))
                self.put(out+0x1c,0x01400000 if water else 0)
                cpu.mem_write(out+0x28,struct.pack("<H",flight.WORLD))
                self.stop_after_call()
            elif ip==0x20046530:
                assert self.get(sp+4)==174 and len(self.rays)==1
                self.stop_after_call(result=self.event)
            elif ip==0x20024b38:
                self.direction=self.vector(cpu.reg_read(UC_X86_REG_ESI))
            elif ip==flight.SEGMENT:
                self.stop_after_call()
            elif ip==flight.IMPACT:
                self.impact=[self.vector(self.get(sp+8)),self.vector(self.get(sp+12)),
                    struct.unpack("<f",cpu.mem_read(cpu.reg_read(UC_X86_REG_EBX),4))[0]]
                self.stop_after_call()
            elif ip!=flight.THINK:
                return super().observe(cpu,ip,size,context)

        def run(self):
            sp=ref.STACK+0xf000
            self.put(sp,ref.STOP)
            self.put(sp+4,ref.SHOT)
            self.cpu.reg_write(UC_X86_REG_ESP,sp)
            self.cpu.emu_start(flight.RUN,ref.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP
            assert len(self.rays)==2 and self.rays[0][0]==flight.MASK|0x20 and self.rays[1][0]==flight.MASK
            assert self.rays[0][1:]==self.rays[1][1:] and self.direction==self.impact[0]
            assert self.impact[1]==(10,20,30) and self.impact[2]==.5
            size=(100**2+self.z**2)**.5
            assert max(abs(a-b) for a,b in zip(self.direction,(100/size,0,abs(self.z)/size),strict=True))<2e-7
            event=bytes(self.cpu.mem_read(self.event,10))
            return {"stored_z":self.z,"rays":self.rays,"direction_before_compression":self.direction,
                    "event_bytes_2_4_5_8_9":[event[i] for i in (2,4,5,8,9)],"impact":self.impact}

    cases=[Fixture(z).run() for z in (80,-80,900,-900)]
    for up,down in zip(cases[::2],cases[1::2],strict=True):
        assert up["event_bytes_2_4_5_8_9"]==down["event_bytes_2_4_5_8_9"]
    return {"original_game_sha256":ref.GAME_SHA256,"cases":cases}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("evidence",type=Path)
    print(json.dumps(run(**vars(parser.parse_args())),indent=2))
