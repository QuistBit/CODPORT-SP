"""Run the retail state-4 locomotion dispatch for controlled native inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_EDI, UC_X86_REG_EIP, UC_X86_REG_ESP


def run(image):
    expected="36a492e2c176bfb27e200f5a81f6e66803148fa4109eff6521bb9606165263f9"
    assert hashlib.sha256(image).hexdigest()==expected
    assert struct.unpack_from("<3I",image,0x898dc)==(0x2008da88,0x754,3)
    assert image[0x8da88:0x8da91].lower()==b"walkdist\x00"
    scripts={}
    for i in (0x2ff14,0x2ff32,0x2ff50):
        assert image[i]==0x68 and image[i+5]==0xbb
        dest,name=struct.unpack_from("<I",image,i+1)[0],struct.unpack_from("<I",image,i+6)[0]
        scripts[dest]=image[name-0x20000000:].split(b"\0",1)[0].decode("ascii")
    state=0x70004000
    entity=0x70008000
    stack=0x7001e000
    cpu=Uc(UC_ARCH_X86,UC_MODE_32)
    cpu.mem_map(0x20000000,(len(image)+4095)&~4095)
    cpu.mem_write(0x20000000,image)
    cpu.mem_map(0x70000000,0x20000)
    def word(a):return struct.unpack("<I",cpu.mem_read(a,4))[0]
    def setword(a,v):cpu.mem_write(a,struct.pack("<I",v))
    def putfloat(a,v):cpu.mem_write(a,struct.pack("<f",v))
    setword(state,entity)
    setword(state+0x6f4,1)
    setword(0x202db258,1000)
    clock_decision=[]
    def hook(machine,at,size,user):
        if at==0x20053500:
            # The separate path classifier is a controlled input. The real function uses ret 8.
            sp=cpu.reg_read(UC_X86_REG_ESP)
            cpu.reg_write(UC_X86_REG_EAX,mode)
            cpu.reg_write(UC_X86_REG_ESP,sp+12)
            cpu.reg_write(UC_X86_REG_EIP,word(sp))
        elif at==0x2006550c:
            clock_decision.append(cpu.reg_read(UC_X86_REG_EAX))
    cpu.hook_add(UC_HOOK_CODE,hook)
    rows=[]
    for distance,threshold,mode,deadline,wanted in [
        (30,16,0,0,"run"),(16,16,0,0,"run"),(15,16,0,0,"walk"),
        (90,128,0,0,"walk"),(90,16,0,0,"run"),(90,16,2,0,"walk"),
        (90,16,0,1199,"stop"),(90,16,0,1200,"run"),(8,16,0,1199,"stop")]:
        putfloat(state+0x700,distance);putfloat(state+0x754,threshold)
        setword(state+0x748,deadline);setword(state+0x11d0,0);setword(state+0x240,0)
        cpu.reg_write(UC_X86_REG_ESP,stack)
        cpu.reg_write(UC_X86_REG_EDI,state)
        cpu.emu_start(0x20065482,0x20065530,count=700)
        assert cpu.reg_read(UC_X86_REG_EIP)==0x20065530
        observed=scripts[word(state+0x240)]
        assert observed==wanted,(distance,threshold,mode,deadline,observed)
        rows.append(dict(distance=distance,walkdist=threshold,classifier_input=mode,
                         remaining_ms=deadline-1000 if deadline else None,compare_flag=clock_decision[-1],
                         selected=observed))
    return dict(image_sha256=expected,untested_inputs="ground/path classifier result, paired movement, other states",
                now_ms=1000,cases=rows)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("game_image",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args(); result=run(a.game_image.read_bytes())
    a.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(len(result["cases"]),"native state-4 selector cases verified.")
