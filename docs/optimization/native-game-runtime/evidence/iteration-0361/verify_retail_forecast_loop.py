"""Run the original 100 ms forecast with explicit independent trace replies."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
from unicorn.x86_const import (UC_X86_REG_EAX,UC_X86_REG_EIP,UC_X86_REG_ESP,
                               UC_X86_REG_EDI,UC_X86_REG_FPCW,UC_X86_REG_ESI)

def load(path):
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location(path.stem,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def run(game,evidence):
    ref=load(evidence/"iteration-0339/verify_retail_actor_grenade_reference.py")
    raw=game.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==ref.GAME_SHA256
    clear=(1.,(0.,0.,0.),0,False)
    wall=(.5,(-1.,0.,0.),0,False)
    floor=(.5,(0.,0.,1.),0,False)
    noimpact=(.5,(-1.,0.,0.),0x10,False)
    solid=(0.,(-1.,0.,0.),0,True)
    cases={
        "clear_no_bounce":(250,0,100,()),
        "clear_bounce":(250,1,100,()),
        "deadline_100":(100,0,100,()),
        "deadline_101":(101,0,100,()),
        "primary_startsolid":(250,0,100,(solid,)),
        "wall_noimpact":(250,0,100,(noimpact,)),
        "wall_no_bounce":(250,0,100,(wall,)),
        "wall_bounce":(250,1,100,(wall,)),
        "gravity_wall_bounce":(250,1,100,(wall,),True),
        "wall_signed_fraction":(250,1,100,((-.03,(-1.,0.,0.),0,False),)),
        "floor_without_support":(250,0,100,(floor,clear)),
        "floor_with_support":(250,0,100,(floor,floor)),
        "floor_support_noimpact":(250,0,100,(floor,(.5,(0.,0.,1.),0x10,False))),
        "floor_support_startsolid":(250,0,100,(floor,(0.,(0.,0.,1.),0,True))),
        "floor_bounce_below_20":(250,2,39.9,(floor,floor)),
        "floor_bounce_equal_20":(250,2,40,(floor,floor)),
        "floor_normal_equal_point7":(250,0,100,((.5,(0.,0.,.7),0,False),)),
    }
    class Fixture(ref.Fixture):
        def __init__(self,duration,bounce,velocity,rules,gravity=False):
            super().__init__(raw)
            self.rays=[]
            self.bounces=[]
            self.rules=rules
            self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
            self.put(ref.SHOT+0x14,5 if gravity else 2)
            self.put(ref.SHOT+0x18,ref.TICK)
            self.put(ref.SHOT+0x10,(0,0x1000000,0x2000000)[bounce])
            self.vector(ref.SHOT+0x20,(10,20,30))
            self.vector(ref.SHOT+0x2c,(velocity,0,0))
            self.vector(ref.SHOT+0xe0,(90,60,30))
            self.put(ref.SHOT+0xf8,43)
            self.put(ref.SHOT+0x13c,0x0280e091)
            self.put(ref.SHOT+0x1a4,ref.TICK+duration)
        def observe(self,cpu,ip,size,context):
            stack=cpu.reg_read(UC_X86_REG_ESP)
            if ip==ref.ESTIMATE:
                return
            if ip==ref.TRAP:
                cmd,out,start,end,owner,mask,table=[self.get(stack+off) for off in range(4,32,4)]
                assert (cmd,owner,mask,table)==(0x3b,43,0x00802091,0x200a5aec)
                source,target=self.vector(start),self.vector(end)
                rule=self.rules[len(self.rays)] if len(self.rays)<len(self.rules) else clear
                fraction,normal,flags,startsolid=rule
                self.rays.append({"start":source,"end":target,"mask":mask})
                cpu.mem_write(out,bytes(48))
                cpu.mem_write(out,struct.pack("<f",fraction))
                self.vector(out+4,tuple(a+(b-a)*fraction for a,b in zip(source,target,strict=True)))
                self.vector(out+0x10,normal)
                self.put(out+0x1c,flags)
                cpu.mem_write(out+0x28,struct.pack("<H",2047 if fraction==1 else 19))
                if startsolid:
                    cpu.mem_write(out+0x2f,b"\x01")
                self.stop_after_call()
            elif ip==0x20024de0:
                self.bounces.append(cpu.reg_read(UC_X86_REG_EDI))
            else:
                return super().observe(cpu,ip,size,context)
        def run(self):
            before=bytes(self.cpu.mem_read(ref.SHOT,0x2c8))
            stack=ref.STACK+0xf000
            self.put(stack,ref.STOP)
            self.cpu.reg_write(UC_X86_REG_ESP,stack)
            self.cpu.reg_write(UC_X86_REG_ESI,ref.SHOT)
            self.cpu.emu_start(ref.ESTIMATE,ref.STOP,count=15000)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==ref.STOP
            after=bytes(self.cpu.mem_read(ref.SHOT,0x2c8))
            assert before[:0x150]==after[:0x150] and before[0x15c:0x274]==after[0x15c:0x274]
            assert before[0x27c:]==after[0x27c:]
            return {"origin":self.vector(ref.SHOT+0x150),"return_time":self.get(ref.SHOT+0x274),
                    "sample_time":self.get(ref.SHOT+0x278),"rays":self.rays,"bounce_times":self.bounces}
    rows={name:{"input":args,"output":Fixture(*args).run()} for name,args in cases.items()}
    for name in "primary_startsolid","wall_noimpact","floor_support_noimpact":
        assert rows[name]["output"]["return_time"]==0 and rows[name]["output"]["sample_time"]==ref.TICK,(name,rows[name])
    assert rows["wall_bounce"]["output"]["bounce_times"]==[600]
    assert rows["floor_bounce_below_20"]["output"]["sample_time"]==650
    assert rows["floor_bounce_equal_20"]["output"]["sample_time"]==800
    assert len(rows["floor_normal_equal_point7"]["output"]["rays"])==1
    return {"original_game_sha256":ref.GAME_SHA256,"forecast_entry":"0x20024F40","cases":rows}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("game",type=Path)
    parser.add_argument("evidence",type=Path)
    print(json.dumps(run(**vars(parser.parse_args())),indent=2))
