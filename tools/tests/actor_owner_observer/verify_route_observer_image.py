"""Replay the assembled private V3 instrumentation on the exact quiet-observer PE; no game is launched."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EBP,UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EDI,UC_X86_REG_ESI,UC_X86_REG_EAX

IMAGE="656a42e5a65a31ab37e1fcd08846ac4cd0cd767f2111434bebd88115fd836591"
TRACE,PUB,FULL,STEP,NEXT=0x489610,0x465490,0x4656e0,0x465040,0x465a00
TIME,RES,PROFILE=0x1395e24,0x12621f8,0xc17170
STACK=0x70010000
BASE=0x400000

BLOCKS = {
    (0x42c162,0x42c1ed): "24b420d787cc218c86a0b550982b7fbb7e09c75973dad66c964234e42194ecb6",
    (0x463738,0x4637e0): "af4af50aa3bf99e28bed18c760f1388c4e6349c3c2c56cbf4026557987b24670",
    (0x489610,0x48964a): "41da08315d2b447733d0e558a4cb811b31319a7e5b9700c251f894cdea58ab82",
    (0x590bac,0x590bd4): "bef7c9e7cc4dc9a3e2f8eaab5c77a8fb99521918984a4972e88939df2c9bc021",
}

def verified_layout(image):
    """Allow variable link timestamps when the measured instructions/addresses agree."""
    nt=struct.unpack_from("<I",image,60)[0]
    optional=nt+24
    assert struct.unpack_from("<I",image,optional+28)[0]==BASE
    count=struct.unpack_from("<H",image,nt+6)[0]
    sections=optional+struct.unpack_from("<H",image,nt+20)[0]
    for (start,end),expected in BLOCKS.items():
        for i in range(count):
            address,size,offset=struct.unpack_from("<III",image,sections+40*i+12)
            if BASE+address<=start and end<=BASE+address+size:
                data=image[offset+start-BASE-address:offset+end-BASE-address]
                assert hashlib.sha256(data).hexdigest()==expected,hex(start)
                break
        else:
            raise ValueError(f"missing private observer section at {start:#x}")

def cpu_for(image):
    cpu=Uc(UC_ARCH_X86,UC_MODE_32)
    nt=struct.unpack_from("<I",image,0x3c)[0];opt=nt+24
    count=struct.unpack_from("<H",image,nt+6)[0]
    sections=opt+struct.unpack_from("<H",image,nt+20)[0]
    for i in range(count):
        head=sections+i*40
        virt,size,off=struct.unpack_from("<III",image,head+12)
        for a in (0x42c000,0x463000,0x590000):
            if virt<=a-BASE<virt+size:
                cpu.mem_map(a,4096)
                start=off+a-BASE-virt
                cpu.mem_write(a,image[start:start+4096])
    for page in sorted({x&~4095 for x in (TRACE,PUB,FULL,STEP,NEXT,TIME,RES,PROFILE,0x4652b0,0x465d20)}):
        cpu.mem_map(page,4096)
    cpu.mem_map(STACK-0x4000,0x8000)
    cpu.reg_write(UC_X86_REG_EBP,STACK)
    cpu.reg_write(UC_X86_REG_ESP,STACK-0x3000)
    return cpu

def word(cpu,p):return struct.unpack("<i",cpu.mem_read(p,4))[0]
def put(cpu,p,v):cpu.mem_write(p,struct.pack("<i",v))
def ret(cpu):
    sp=cpu.reg_read(UC_X86_REG_ESP)
    cpu.reg_write(UC_X86_REG_EIP,word(cpu,sp))
    cpu.reg_write(UC_X86_REG_ESP,sp+4)

def marks(image,txt):
    cpu=cpu_for(image);events=[]
    cpu.mem_write(STACK-0x1004,txt.encode()+b"\0")
    def hook(c,at,size,unused):
        if at==TRACE:
            sp=c.reg_read(UC_X86_REG_ESP)
            events.append([word(c,sp+4),word(c,sp+8)]);ret(c)
    cpu.hook_add(UC_HOOK_CODE,hook)
    # First real instruction after the formatter/terminator; stop before the
    # first unmodified instruction that begins ordinary printing/redirect.
    cpu.emu_start(0x42c166,0x42c1ed,count=500)
    assert cpu.reg_read(UC_X86_REG_EIP)==0x42c1ed
    return events

def finish(image,res,steps,partial):
    cpu=cpu_for(image)
    put(cpu,TIME,1000);put(cpu,RES,res);put(cpu,STACK-12,int(res>=50))
    cpu.reg_write(UC_X86_REG_EDI,int(partial));cpu.reg_write(UC_X86_REG_ESI,50)
    events=[];quanta=iter(steps)
    def hook(c,at,size,unused):
        if at not in (TRACE,PUB,FULL,STEP,NEXT,0x4652b0,0x465d20):return
        sp=c.reg_read(UC_X86_REG_ESP)
        if at==TRACE:
            events.append(["mark",word(c,sp+4),word(c,sp+8)])
        elif at==PUB:events.append(["publish",word(c,sp+4)])
        elif at==FULL:events.append(["due",word(c,TIME)])
        elif at==STEP:c.reg_write(UC_X86_REG_EAX,next(quanta))
        elif at==0x4652b0:events.append(["open"])
        elif at==0x465d20:events.append(["yield"])
        ret(c)
    cpu.hook_add(UC_HOOK_CODE,hook)
    cpu.emu_start(0x463738,0x4637e0,count=700)
    assert cpu.reg_read(UC_X86_REG_EIP)==0x4637e0
    assert next(quanta,None) is None
    return events

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("wolf",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args();im=a.wolf.read_bytes();verified_layout(im)
    prints=[]
    for msg,expected in [("z:        here.",1),("z:        got2carbine",2),("\n",0),
                         ("z:        got2carbine\n",0),("z:        here.x",0),("[GSC_TICK] x",0)]:
        got=marks(im,msg);assert got==([[29,expected]] if expected else []),(msg,got)
        prints.append([msg,got])
    tests=[
        (10,[],1,[["open"],["yield"]]),
        (10,[],0,[["publish",0]]),
        (50,[50],0,[["due",1050],["publish",1],["mark",28,1050]]),
        (151,[50,50,50],0,[["due",1050],["mark",28,1050],["due",1100],["mark",28,1100],["due",1150],["publish",1],["mark",28,1150]]),
        (95,[20,40],0,[["due",1050],["mark",28,1050],["due",1070],["publish",1],["mark",28,1070]])]
    ticks=[]
    for residual,quanta,partial,expected in tests:
        got=finish(im,residual,quanta,partial);assert got==expected,(residual,got,expected)
        ticks.append(dict(residual=residual,quanta=quanta,partial=partial,events=got))
    a.output.write_text(json.dumps(dict(sha256=hashlib.sha256(im).hexdigest(),printf=prints,ticks=ticks),indent=2)+"\n")
    print(f"{len(prints)} x86 print boundary and {len(ticks)} x86 due/publication cases passed")
if __name__=="__main__":main()
