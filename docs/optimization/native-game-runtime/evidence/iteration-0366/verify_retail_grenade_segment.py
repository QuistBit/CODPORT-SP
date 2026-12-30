"""Run original GAME's class-3 missile-to-brush segment and activation."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX,
                               UC_X86_REG_EDI, UC_X86_REG_EDX, UC_X86_REG_EIP,
                               UC_X86_REG_ESP, UC_X86_REG_ESI, UC_X86_REG_FPCW)

SEGMENT=0x200442d0
ACTIVATE=0x20043eb0
QUEUE=0x20043810
CLASS=79
DAMAGE_EVENT=84
CAPACITY=2048
TRIGGER_MASK=0x400000

def load(path):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location("retail",path)
    ref=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    return ref

def verify(game,evidence):
    ref=load(evidence/"iteration-0339/verify_retail_actor_grenade_reference.py")
    raw=game.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ref.GAME_SHA256
    push_integer=ref.SHIM+0x40
    start_p,end_p=ref.OTHER+0x600,ref.OTHER+0x610

    class Fixture(ref.Fixture):
        def __init__(self,start,end,rows,damage,draw=0):
            super().__init__(raw,draw=draw)
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.put(0x200e997c,push_integer)
            self.cpu.mem_write(0x202e064a,struct.pack("<H",CLASS))
            self.cpu.mem_write(0x202e0594,struct.pack("<H",DAMAGE_EVENT))
            self.vector(start_p,start)
            self.vector(end_p,end)
            self.rows=rows
            self.damage=damage
            self.calls=[]
            self.draw=draw
            for slot,shape in rows.items():
                ent=ref.ENTITIES+slot*0x2c8
                self.cpu.mem_write(ent+6,struct.pack("<H",slot))
                self.cpu.mem_write(ent+0x12e,struct.pack("<H",shape.get("class",CLASS)))
                self.put(ent+0x130,shape.get("flags",0))
                self.put(ent+0x134,0x40000 if shape.get("marked",True) else 0)
                self.put(ent+0x1d8,shape.get("health",100))
                self.put(ent+0x1a4,shape.get("deadline",0))
                self.put(ent+0x1a8,shape.get("think",0))
                self.put(ent+0x1f8,shape.get("accumulate",0))
                self.put(ent+0x250,shape.get("threshold",0))
                self.cpu.mem_write(ent+0x210,struct.pack("<ff",shape.get("wait",0),shape.get("random",0)))

        def observe(self,cpu,ip,size,context):
            sp=cpu.reg_read(UC_X86_REG_ESP)
            if ip==ref.TRAP:
                cmd=self.get(sp+4)
                if cmd==0x44:
                    mins,maxs,slots,capacity,mask=[self.get(sp+o) for o in (8,12,16,20,24)]
                    assert capacity==CAPACITY and mask==TRIGGER_MASK
                    self.calls.append(["area",self.vector(mins),self.vector(maxs),mask,list(self.rows)])
                    for i,slot in enumerate(self.rows):
                        self.put(slots+4*i,slot)
                    self.stop_after_call(result=len(self.rows))
                else:
                    assert cmd==0x36
                    start,mins,maxs,end,slot,mask=[self.get(sp+o) for o in (8,12,16,20,24,28)]
                    assert start==start_p and end==end_p and mins==maxs and self.vector(mins)==(0,0,0)
                    assert mask==0xffffffff
                    self.calls.append(["contact",slot])
                    self.stop_after_call(result=self.rows[slot].get("contact",1))
            elif ip==ref.ARG_ENTITY:
                assert self.get(sp+4)==99 and self.get(sp+8)==0
                self.calls.append(["push_source",self.get(sp+4)])
                self.stop_after_call()
            elif ip==push_integer:
                self.calls.append(["push_damage",self.get(sp+4)])
                self.stop_after_call()
            elif ip==ref.NOTIFY:
                assert self.get(sp+8)==0 and self.get(sp+12)==DAMAGE_EVENT and self.get(sp+16)==2
                self.calls.append(["damage",self.get(sp+4)])
                self.stop_after_call()
            elif ip==ACTIVATE:
                assert cpu.reg_read(UC_X86_REG_EAX)==ref.SHOT and cpu.reg_read(UC_X86_REG_EBX)==3
                assert cpu.reg_read(UC_X86_REG_ECX)==self.damage
                self.calls.append(["activate",(cpu.reg_read(UC_X86_REG_EDX)-ref.ENTITIES)//0x2c8])
            elif ip==QUEUE:
                self.calls.append(["queue",cpu.reg_read(UC_X86_REG_EDI),cpu.reg_read(UC_X86_REG_ESI)])
                self.stop_after_call()
            elif ip==ref.DRAW:
                self.calls.append(["rng",self.draw])
                self.stop_after_call(result=self.draw)
            else:
                return super().observe(cpu,ip,size,context)

        def run(self):
            stack=ref.STACK+0xf000
            for i,value in enumerate((ref.STOP,ref.SHOT,end_p,self.damage,3)):
                self.put(stack+i*4,value)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.reg_write(UC_X86_REG_EDI,start_p)
            self.cpu.emu_start(SEGMENT,ref.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP
            result={}
            for slot in self.rows:
                ent=ref.ENTITIES+slot*0x2c8
                result[slot]={k:self.get(ent+off) for k,off in (("deadline",0x1a4),("think",0x1a8),("health",0x1d8))}
            calls=[["queue",(record[1]-ref.ENTITIES)//0x2c8,99] if record[0]=="queue" else record
                   for record in self.calls]
            assert all(record[2]==ref.SHOT for record in self.calls if record[0]=="queue")
            return {"calls":calls,"receivers":result}

    start=(30,5,-11)
    end=(3,21,-4)
    rows={
        "empty":{},
        "ordered":{125:{},122:{"class":CLASS+1},123:{"marked":False},124:{"contact":0},121:{"wait":.25}},
        "filter_threshold_and_pending":{125:{"flags":4},124:{"threshold":251},123:{"deadline":999,"think":9},
                                        122:{"deadline":701,"think":15},121:{"threshold":250}},
        "retains_special_think25":{125:{"deadline":701,"think":25}},
        "accumulated_health":{125:{"accumulate":30000,"health":100},124:{"accumulate":30000,"health":3000}},
        "random_delay":{125:{"wait":.5,"random":.125}},
    }
    output={name:Fixture(start,end,cases,250,draw=8192).run() for name,cases in rows.items()}
    for value in output.values():
        assert value["calls"][0][1:3]==[(3,5,-11),(30,21,-4)]
    events=lambda name,event:[row[1:] for row in output[name]["calls"] if row[0]==event]
    assert events("ordered","contact")==[[125],[124],[121]]
    assert events("ordered","damage")==[[125],[121]]
    assert events("ordered","queue")==[[125,99],[121,99]]
    assert events("filter_threshold_and_pending","damage")==[[125],[124],[123],[122],[121]]
    assert events("filter_threshold_and_pending","queue")==[[121,99]]
    assert events("retains_special_think25","queue")==[[125,99]]
    assert events("accumulated_health","queue")==[[125,99]]
    assert output["ordered"]["receivers"][125]=={"deadline":650,"think":9,"health":32000}
    assert output["ordered"]["receivers"][121]["think"]==15
    return {"original_game_sha256":ref.GAME_SHA256,"cases":output}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("evidence",type=Path)
    print(json.dumps(verify(**vars(parser.parse_args())),indent=2))
