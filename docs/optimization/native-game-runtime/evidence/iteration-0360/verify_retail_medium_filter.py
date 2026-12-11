"""Execute the original masked medium import and actual entity collector."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
from unicorn.x86_const import (UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EIP,
                               UC_X86_REG_ESP,UC_X86_REG_FPCW)

def load(path):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location(path.stem,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def run(game,engine,evidence):
    ref=load(evidence/"iteration-0339/verify_retail_actor_grenade_reference.py")
    ret=load(evidence/"iteration-0341/verify_retail_grenade_engine_paths.py")
    game_bytes=game.read_bytes()
    engine_bytes=engine.read_bytes()
    assert hashlib.sha256(game_bytes).hexdigest()==ref.GAME_SHA256
    assert hashlib.sha256(engine_bytes).hexdigest()==ret.ENGINE_SHA256
    root,sv_entity,width=0x14bd768,0x14f5c54,0x6c
    arena=ref.STACK+0x80000
    point=arena+0x30
    arguments=arena+0x80
    child=arena+0x110
    slots=(19,20,21,22)

    class Fixture(ref.Fixture):
        def __init__(self,world,pass_slot,mask):
            super().__init__(game_bytes)
            ret.map_engine(self.cpu,engine_bytes)
            self.cpu.mem_map(arena,0x1000)
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.world,self.mask=world,mask
            self.events=[]
            self.vector(point,(1,0,0))
            self.put(0x152bc58,ref.ENTITIES)
            self.put(0x152bc5c,0x2c8)
            self.cpu.mem_write(root,bytes(0x28))
            self.put(root+0x0c,0x21)
            self.cpu.mem_write(root+0x10,struct.pack("<f",100))
            self.put(root+0x14,sv_entity+slots[0]*width)
            self.put(root+0x20,child)
            self.put(root+0x24,child)
            for i,slot in enumerate(slots):
                entity=ref.ENTITIES+slot*0x2c8
                self.put(entity+0xc4,1 if slot==20 else 0x20)
                low,high=(20,28) if slot==21 else (-4,4)
                self.vector(entity+0xc8,(low,)*3)
                self.vector(entity+0xd4,(high,)*3)
                self.put(sv_entity+slot*width+4,sv_entity+slots[i+1]*width if i+1<len(slots) else 0)
            self.cpu.mem_write(arguments,struct.pack("<4I",0x3c,point,pass_slot&0xffffffff,mask))

        def observe(self,cpu,ip,size,context):
            stack=cpu.reg_read(UC_X86_REG_ESP)
            if ip==0x41a730:
                assert cpu.reg_read(UC_X86_REG_ECX)==point
                self.events.append(["world",self.world])
                self.stop_after_call(result=self.world)
            elif ip==0x41f960 and self.get(stack+4)==root:
                collector=self.get(stack+8)
                assert [self.get(collector+o) for o in (4,8,0x18)]==[point,point,self.mask]
                self.events.append(["collector",self.mask])
            elif ip==0x44da80:
                base=cpu.reg_read(UC_X86_REG_ECX)-ref.ENTITIES
                assert not base%0x2c8
                slot=base//0x2c8
                self.events.append(["shape",slot])
                self.stop_after_call(result=slot)
            elif ip==0x41a820:
                slot=self.get(stack+4)
                self.events.append(["point",slot])
                self.stop_after_call(result={19:0x24,20:1,21:0x20,22:0}[slot])
            else:
                return super().observe(cpu,ip,size,context)

        def run(self):
            stack=ref.STACK+0xf000
            self.put(stack,ref.STOP)
            self.put(stack+4,arguments)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.emu_start(ret.DISPATCH,ref.STOP,count=10000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP
            result=self.cpu.reg_read(UC_X86_REG_EAX)
            return {"result":result,"events":self.events}

    args={"mask_water":(0,-1,0x20),"exact_entity_exclusion":(0,19,0x20),
          "world_water":(0x24,-1,0x20),"other_mask":(0,-1,1),"zero_mask":(0x21,-1,0)}
    results={name:Fixture(*values).run() for name,values in args.items()}
    for name,value,shapes in (("mask_water",32,[19,22]),("exact_entity_exclusion",0,[22]),
                              ("world_water",32,[19,22]),("other_mask",1,[20]),("zero_mask",0,[])):
        row=results[name]
        assert row["result"]==value and [v for k,v in row["events"] if k=="shape"]==shapes,(name,row)
    return {"game_sha256":ref.GAME_SHA256,"engine_sha256":ret.ENGINE_SHA256,
        "dispatch":"0x44A2F0","point_contents":"0x44EF60","collector":"0x41F960","cases":results}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("engine",type=Path)
    parser.add_argument("evidence",type=Path)
    print(json.dumps(run(**vars(parser.parse_args())),indent=2))
