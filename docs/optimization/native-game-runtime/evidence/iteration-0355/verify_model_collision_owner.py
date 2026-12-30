"""Compare both server geometry owners with private original ENGINE and pak0."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBP,
    UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_FPCW)

MODELS = ("ammo_panzerfaust_box1", "artillery_flakvierling", "barrel_benzin",
    "bed_bunk", "crossfence", "character_Foley", "gear_US_Foley", "head_Foley")
BASE = 0x70000000
STOP, STACK, MODEL, RECORD = (BASE+n for n in (0x80,0xF000,0x10000,0x11000))
ALLOC, LONG, FLOAT = (BASE+n for n in (0x12100,0x12200,0x12300))
STREAM, HEAP, CEILING = (BASE+n for n in (0x20000,0x60000,0xB0000))

def sha(data):
    return hashlib.sha256(data).hexdigest()

def words(data):
    return struct.unpack("<"+"I"*(len(data)//4),data)

def packed(*args):
    return struct.pack("<"+"I"*len(args),*args)

def hexwords(seq):
    return " ".join(f"{n:08x}" for n in seq)

class Original:
    def __init__(self, path, evidence):
        sys.path.insert(0,str(evidence/"iteration-0341"))
        sys.dont_write_bytecode=True
        from verify_retail_grenade_engine_paths import ENGINE_SHA256, map_engine
        payload=path.read_bytes()
        self.engine_sha256=sha(payload)
        assert self.engine_sha256==ENGINE_SHA256
        self.cpu=Uc(UC_ARCH_X86,UC_MODE_32)
        map_engine(self.cpu,payload)
        self.cpu.mem_map(BASE,CEILING-BASE)
        self.cpu.mem_write(0x8C49A0,packed(LONG))
        self.cpu.mem_write(0x8CC6AC,packed(FLOAT))
        self.cpu.mem_write(LONG,b"\x8b\x44\x24\x04\xc3")
        self.cpu.mem_write(FLOAT,b"\xd9\x44\x24\x04\xc3")
        self.cpu.mem_write(ALLOC,b"\xc3")
        self.cpu.hook_add(UC_HOOK_CODE,self.allocate,begin=ALLOC,end=ALLOC)
        self.cpu.reg_write(UC_X86_REG_FPCW,0x027f)
        self.heap=HEAP

    def allocate(self,cpu,address,size,data):
        requested=words(cpu.mem_read(cpu.reg_read(UC_X86_REG_ESP)+4,4))[0]
        address=self.heap
        self.heap+=(requested+15)&~15
        assert self.heap<CEILING
        cpu.reg_write(UC_X86_REG_EAX,address)

    def geometry(self, section):
        self.heap=HEAP
        self.cpu.mem_write(MODEL,bytes(0x50))
        self.cpu.mem_write(STREAM,section)
        self.cpu.mem_write(STACK,packed(STOP,MODEL,ALLOC))
        self.cpu.reg_write(UC_X86_REG_ESP,STACK)
        self.cpu.reg_write(UC_X86_REG_EAX,STREAM)
        self.cpu.emu_start(0x480000,STOP,count=800000)
        assert self.cpu.reg_read(UC_X86_REG_EIP)==STOP
        assert self.cpu.reg_read(UC_X86_REG_EAX)==STREAM+len(section)
        table,count,contents=words(self.cpu.mem_read(MODEL+0x40,12))
        groups,primitives=[],[]
        for index in range(count):
            pointer,amount,*bounds,bone,mask,surface = words(self.cpu.mem_read(table+index*44,44))
            groups.append(f"GROUP {len(primitives)} {amount} {bone} "+hexwords((mask,surface,*bounds)))
            for entry in range(amount):
                primitives.append("PRIMITIVE "+hexwords(words(self.cpu.mem_read(pointer+entry*48,48))))
        assert count==words(section[:4])[0]
        return contents, groups, primitives

    def spheres(self, parts):
        version, children, roots = struct.unpack_from("<3H",parts)
        assert version==14 and roots
        position=6+children*19
        spheres=[]
        for _ in range(roots+children):
            position=parts.index(0,position)+1
            self.cpu.mem_write(RECORD,parts[position:position+24]+bytes(16))
            self.cpu.mem_write(STACK+0x28+0x24,packed(1))
            self.cpu.reg_write(UC_X86_REG_ESP,STACK)
            self.cpu.reg_write(UC_X86_REG_ESI,RECORD+0x20)
            self.cpu.reg_write(UC_X86_REG_EBP,0)
            self.cpu.emu_start(0x47FDDF,0x47FE5C,count=200)
            assert self.cpu.reg_read(UC_X86_REG_EIP)==0x47FE5C
            spheres.append("SPHERE "+hexwords(words(self.cpu.mem_read(RECORD+0x18,16))))
            position+=24
        assert len(parts)-position in (0,roots+children)
        return spheres

def model_parts(model):
    assert struct.unpack_from("<H",model)[0]==14
    position=26
    names=[]
    for _ in range(3):
        end=model.index(0,position+4)
        names.append(model[position+4:end].decode("ascii"))
        position=end+1
    start=position+4
    count,=struct.unpack_from("<I",model,start)
    end=start+4
    for _ in range(count):
        amount,=struct.unpack_from("<I",model,end)
        end+=40+48*amount
    return "xmodelparts/"+names[0],model[start:end]

def compare(engine,pack,evidence,executables):
    retail=Original(engine,evidence)
    resources={}
    with ZipFile(pack) as archive,tempfile.TemporaryDirectory(dir=executables[0].parent) as scratch:
        model_file,parts_file=(Path(scratch)/name for name in ("model.bin","parts.bin"))
        for tail in MODELS:
            path="xmodel/"+tail
            model=archive.read(path)
            part,section=model_parts(model)
            parts=archive.read(part)
            contents, groups, primitives=retail.geometry(section)
            spheres=retail.spheres(parts)
            expected=groups+primitives+spheres
            assert expected
            model_file.write_bytes(model)
            parts_file.write_bytes(parts)
            signatures=[]
            for executable in executables:
                proc=subprocess.run([executable,path,part,model_file,parts_file],
                    capture_output=True,text=True,encoding="utf-8")
                assert proc.returncode==0 and not proc.stderr,(path,executable,proc.returncode,proc.stderr)
                output=proc.stdout.splitlines()
                assert len(output)==2*(1+len(expected))+1,(path,len(output),len(expected))
                assert output[0]==output[len(expected)+1]
                for owner in (0,1):
                    position=owner*(len(expected)+1)+1
                    for observed,wanted in zip(output[position:position+len(expected)],expected,strict=True):
                        assert observed==wanted,(path,owner,observed,wanted)
                options=output[0].split()
                assert options[:5]==["MODEL",str(len(groups)),str(len(primitives)),str(len(spheres)),f"{contents:08x}"]
                assert options[6:]==["1","1"],(path,options)
                counts=output[-1].split()
                assert counts[0]=="LIFETIME" and counts[1]==counts[2],(path,counts)
                signatures.append((int(options[5]),int(counts[1]),sha(proc.stdout.encode())))
            assert signatures[0]==signatures[1],(path,signatures)
            allocated,allocations,receipt=signatures[0]
            resources[path]={
                "model_sha256":sha(model),"parts":part,"parts_sha256":sha(parts),
                "groups":len(groups),"primitives":len(primitives),"bone_spheres":len(spheres),
                "aggregate_contents":f"{contents:08x}","engine_candidate_geometry_bytes":allocated,
                "balanced_lifetime_allocations_per_build":allocations,"normalized_output_sha256":receipt,
            }
    return {"original_engine_sha256":retail.engine_sha256,"owners_per_resource":["registered","standalone"],
        "variants":["x86 MSVC","x86 MSVC ASan"],"resources":resources}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for name in ("engine","pack","evidence","ordinary","asan"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    print(json.dumps(compare(args.engine,args.pack,args.evidence,(args.ordinary.resolve(),args.asan.resolve())),indent=2))
