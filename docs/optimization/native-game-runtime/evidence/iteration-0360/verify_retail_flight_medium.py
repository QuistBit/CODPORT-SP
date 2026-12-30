"""Observe the original flight's stored-velocity medium check and water entry."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
from unicorn.x86_const import (UC_X86_REG_EIP,UC_X86_REG_EDI,UC_X86_REG_ESP,UC_X86_REG_FPCW)

def load(path):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("retail",path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def run(game,evidence):
    ref=load(evidence/"iteration-0339/verify_retail_actor_grenade_reference.py")
    prior=load(evidence/"iteration-0352/verify_retail_live_grenade.py")
    data=game.read_bytes()
    assert hashlib.sha256(data).hexdigest()==ref.GAME_SHA256

    class Fixture(ref.Fixture):
        def __init__(self,delta,entry,underwater):
            super().__init__(data)
            self.delta,self.entry,self.underwater=delta,entry,underwater
            self.events=[]
            self.rays=0
            self.event=ref.STACK+0xc000
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.cpu.mem_write(ref.SHOT,b"\x03")
            self.put(ref.SHOT+0x14,5)
            self.put(ref.SHOT+0x18,450)
            self.vector(ref.SHOT+0x20,(10,20,30))
            self.vector(ref.SHOT+0x2c,(100,0,delta))
            self.vector(ref.SHOT+0xe0,(10,20,30))
            self.put(ref.SHOT+0xf8,prior.OWNER)
            self.put(ref.SHOT+0x13c,prior.MASK)
            self.put(ref.SHOT+0x178,500)
            self.put(ref.SHOT+0x1a4,650)
            self.put(ref.SHOT+0x1a8,8)
            self.put(ref.SHOT+0x1e4,250)
            self.put(ref.SHOT+0x1f0,3)
            self.put(0x20294fec,0)

        def observe(self,cpu,ip,size,context):
            stack=cpu.reg_read(UC_X86_REG_ESP)
            if ip==ref.TRAP:
                cmd=self.get(stack+4)
                if cmd==0x3c:
                    assert [self.get(stack+offset) for offset in (8,12,16)]==[ref.SHOT+0xe0,0xffffffff,0x20]
                    self.events.append(["medium",self.underwater])
                    self.stop_after_call(result=0x20 if self.underwater else 0)
                elif cmd==0x42:
                    self.events.append(["link",self.vector(ref.SHOT+0xe0)])
                    self.stop_after_call()
                else:
                    assert cmd==0x3b,cmd
                    out,p,q,owner,mask,priority=[self.get(stack+offset) for offset in (8,12,16,20,24,28)]
                    assert owner==prior.OWNER and priority==prior.PRIORITY
                    self.rays+=1
                    going,finish=self.vector(p),self.vector(q)
                    self.events.append(["trace",mask,going,finish])
                    water=self.entry and self.rays==1
                    fraction=.5 if water else 1
                    hit=tuple(a+(b-a)*fraction for a,b in zip(going,finish,strict=True))
                    cpu.mem_write(out,bytes(48))
                    cpu.mem_write(out,struct.pack("<f",fraction))
                    self.vector(out+4,hit)
                    self.vector(out+0x10,(0,0,1))
                    self.put(out+0x1c,0x01400000 if water else 0)
                    cpu.mem_write(out+0x28,struct.pack("<H",prior.WORLD if water else prior.NONE))
                    self.stop_after_call()
            elif ip==0x20046530:
                assert self.get(stack+4)==0xae
                self.events.append(["water_event",self.get(stack+4),self.vector(cpu.reg_read(UC_X86_REG_EDI))])
                self.stop_after_call(result=self.event)
            elif ip==prior.SEGMENT:
                self.events.append(["segment"])
                self.stop_after_call()
            elif ip==prior.THINK:
                self.events.append(["think"])
            else:
                return super().observe(cpu,ip,size,context)

        def run(self):
            stack=ref.STACK+0xf000
            self.put(stack,ref.STOP)
            self.put(stack+4,ref.SHOT)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.emu_start(prior.RUN,ref.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP
            result={"calls":self.events,"stored_z":self.delta}
            if self.entry:
                word=self.cpu.mem_read(self.event,10)
                result["event_bytes_2_4_5_8_9"]=[word[i] for i in (2,4,5,8,9)]
            return result

    data_out={name:Fixture(*args).run() for name,args in {
        "gravity_stored_30":(30,False,False),
        "gravity_stored_80":(80,False,False),
        "gravity_stored_80_underwater":(80,False,True),
        "water_surface_entry":(80,True,False),
    }.items()}
    assert [row[0] for row in data_out["gravity_stored_30"]["calls"]]==["trace","link","segment","think"]
    assert [row[0] for row in data_out["gravity_stored_80"]["calls"]]==["medium","trace","link","segment","think"]
    assert data_out["gravity_stored_80"]["calls"][1][1]==prior.MASK|0x20
    assert data_out["gravity_stored_80_underwater"]["calls"][1][1]==prior.MASK
    entry=data_out["water_surface_entry"]["calls"]
    assert [row[0] for row in entry]==["medium","trace","water_event","trace","link","segment","think"]
    assert entry[1][1]==prior.MASK|0x20 and entry[3][1]==prior.MASK
    assert entry[1][2:]==entry[3][2:]
    return {"original_game_sha256":ref.GAME_SHA256,
            "priority_table_source":"0x200A5AEC",
            "priority_bytes":list(ref.Fixture(data).cpu.mem_read(prior.PRIORITY,20)),
            "cases":data_out}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("evidence",type=Path)
    print(json.dumps(run(**vars(parser.parse_args())),indent=2))
