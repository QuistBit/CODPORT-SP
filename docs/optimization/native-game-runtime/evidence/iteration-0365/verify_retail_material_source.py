"""Run original CGAME's source-dependent continuation for a material hit."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from unicorn import Uc, UC_ARCH_X86, UC_HOOK_CODE, UC_MODE_32
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBX, UC_X86_REG_ECX,
                               UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP)

IMAGE=0x30000000
CGAME_SHA256="6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b"
SOURCE=99
CURRENT=0x3012adc0+SOURCE*0x178
TRACER_CHANCE=0x30108a68
REACTION=0x3002d200
SYSCALL=0x40000100
STACK=0x40002800
POSITION=0x40003000
SNAPSHOT=0x40004000
STOP=0x40005000

def compare(cgame):
    binary=cgame.read_bytes()
    assert hashlib.sha256(binary).hexdigest()==CGAME_SHA256
    pe,=struct.unpack_from("<I",binary,0x3c)
    sections,=struct.unpack_from("<H",binary,pe+6)
    optional_size,=struct.unpack_from("<H",binary,pe+20)
    optional=pe+24
    image_size,=struct.unpack_from("<I",binary,optional+56)

    def case(chance,dobj,draw=0,tag=False,kind=3):
        cpu=Uc(UC_ARCH_X86,UC_MODE_32)
        cpu.mem_map(IMAGE,image_size)
        section=optional+optional_size
        for index in range(sections):
            va,size,offset=struct.unpack_from("<III",binary,section+index*40+12)
            if size:
                cpu.mem_write(IMAGE+va,binary[offset:offset+size])
        cpu.mem_map(0x40000000,0x8000)

        def put(address,value):
            cpu.mem_write(address,struct.pack("<I",value))
        def get(address):
            return struct.unpack("<I",cpu.mem_read(address,4))[0]
        def vec(address):
            return list(struct.unpack("<3f",cpu.mem_read(address,12)))
        def returned(sp,value=0):
            cpu.reg_write(UC_X86_REG_EAX,value)
            cpu.reg_write(UC_X86_REG_ESP,sp+4)
            cpu.reg_write(UC_X86_REG_EIP,get(sp))

        put(0x300657e8,SYSCALL)
        put(0x3010b8a8,SNAPSHOT)
        put(SNAPSHOT+0xa4,0)
        put(STACK,STOP)
        put(STACK+4,20)
        put(STACK+8,0x863)
        cpu.mem_write(POSITION,struct.pack("<3f",10,20,30))
        cpu.mem_write(CURRENT,bytes([kind]))
        cpu.mem_write(CURRENT+6,struct.pack("<H",SOURCE))
        cpu.mem_write(CURRENT+0x20,struct.pack("<3f",4,5,6))
        cpu.mem_write(TRACER_CHANCE,struct.pack("<f",chance))
        calls=[]

        def observe(uc,ip,_size,_context):
            sp=uc.reg_read(UC_X86_REG_ESP)
            eax=uc.reg_read(UC_X86_REG_EAX)
            ebx=uc.reg_read(UC_X86_REG_EBX)
            ecx=uc.reg_read(UC_X86_REG_ECX)
            if ip==SYSCALL:
                assert get(sp+4)==0xa2 and get(sp+8)==SOURCE
                calls.append(["get_dobj",SOURCE])
                returned(sp,dobj)
            elif ip==0x30014f80:
                assert eax==0x863 and get(sp+4)==CURRENT
                calls.append(["read_tag",bool(tag)])
                if tag:
                    uc.mem_write(get(sp+8)+0x30,struct.pack("<3f",7,8,9))
                returned(sp,int(tag))
            elif ip==0x3003da92:
                calls.append(["draw",draw])
                returned(sp,draw)
            elif ip==0x3002cba0:
                calls.append(["moving_tracer",vec(ecx),vec(eax)])
                returned(sp)
            elif ip==0x3002ca30:
                calls.append(["near_pass_reaction",vec(ebx),vec(eax)])
                returned(sp)

        cpu.hook_add(UC_HOOK_CODE,observe)
        cpu.reg_write(UC_X86_REG_ESP,STACK)
        cpu.reg_write(UC_X86_REG_ESI,POSITION)
        cpu.reg_write(UC_X86_REG_EAX,SOURCE)
        cpu.emu_start(REACTION,STOP,count=1000)
        assert cpu.reg_read(UC_X86_REG_EIP)==STOP
        return calls

    outputs={
        "chance_off":case(0,0),
        "missile_dobj_absent":case(.4,0),
        "missile_tag_missing_low_draw":case(.4,1),
        "missile_tag_missing_high_draw":case(.4,1,32767),
        "missile_tag_present":case(.4,1,tag=True),
        "player_type":case(.4,1,tag=True,kind=1),
        "actor_type":case(.4,1,tag=True,kind=14),
    }
    assert outputs["chance_off"]==[] and outputs["missile_dobj_absent"]==[["get_dobj",SOURCE]]
    fallback=[4,5,6]
    tagged=[7,8,9]
    impact=[10,20,30]
    assert outputs["missile_tag_missing_low_draw"]==[
        ["get_dobj",SOURCE],["read_tag",False],["draw",0],
        ["moving_tracer",fallback,impact],["near_pass_reaction",fallback,impact]]
    assert outputs["missile_tag_missing_high_draw"]==[
        ["get_dobj",SOURCE],["read_tag",False],["draw",32767],["near_pass_reaction",fallback,impact]]
    assert outputs["missile_tag_present"][-2:]==[["moving_tracer",tagged,impact],["near_pass_reaction",tagged,impact]]
    for key in ("player_type","actor_type"):
        assert outputs[key]==[["get_dobj",SOURCE],["read_tag",True],["near_pass_reaction",tagged,impact]]
    return {"original_cgame_sha256":CGAME_SHA256,"trigger":"cg_tracerchance",
            "source_slot":SOURCE,"controlled":"snapshot slot, DObj and tag results, RNG. Terminal tracer and near-pass calls observed at entry.",
            "cases":outputs}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cgame",type=Path)
    print(json.dumps(compare(**vars(parser.parse_args())),indent=2))
