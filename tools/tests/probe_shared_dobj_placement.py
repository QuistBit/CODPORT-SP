"""Evaluate retail world translation and angle interpolation for DObj presentation."""
import argparse
import json
from pathlib import Path
import struct

from probe_actor_snapshot_sp import CGAME_SHA, load_image, put, run
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_ESP


def measure(cgame):
    cpu=Uc(UC_ARCH_X86,UC_MODE_32)
    load_image(cpu,cgame,0x30000000,CGAME_SHA)
    scratch=0x4000000
    cpu.mem_map(scratch,0x50000)
    a,b,cent,sp,stop=(scratch+n for n in (0x20000,0x20100,0x30000,0x40000,0x41000))
    put(cpu,0x3010b8a8,a)
    put(cpu,0x3010b8ac,b)
    put(cpu,a+4,1000)
    put(cpu,b+4,1050)
    start=(4100.25,-5312.25,31.75,350.,10.,90.)
    end=(4101.75,-5300.5,28.,10.,350.,270.)
    results=[]
    for fraction in (0.,.25,.5,1.,1.125):
        for a_value,b_value in ((start,end),(end,start)):
            cpu.mem_write(cent,bytes(0x178))
            for offset,data in ((0x20,a_value[:3]),(0xbc,b_value[:3]),(0x44,a_value[3:]),(0xe0,b_value[3:])):
                cpu.mem_write(cent+offset,struct.pack("<3f",*data))
            cpu.mem_write(0x3011e098,struct.pack("<f",fraction))
            for fun in (0x30016340,0x300163c0):
                put(cpu,sp,stop)
                cpu.reg_write(UC_X86_REG_ESI,cent)
                cpu.reg_write(UC_X86_REG_ESP,sp)
                run(cpu,fun,stop)
            results.append(dict(a=a_value,b=b_value,fraction=fraction,
                placement=struct.unpack("<6f",cpu.mem_read(cent+0x150,24))))
    return dict(cgame_virtual_sha256=CGAME_SHA,functions=["0x30016340","0x300163c0","0x3002ff40"],cases=results)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cgame",type=Path)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--verify",type=Path)
    args=parser.parse_args()
    data=json.loads(json.dumps(measure(args.cgame)))
    if args.verify and data!=json.loads(args.verify.read_bytes()):
        raise SystemExit("Retail DObj placements differ")
    if args.output:
        args.output.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(f"Retail DObj placement: {len(data['cases'])} full world transforms")
