"""Create normal-input/generative cases and compare GAME63010 to the saved x86 driver."""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_ESP

SENTINEL=0x7fc01234


def archived(logs):
    cases={}
    provenance={}
    pat=re.compile(rb'\[566 path\] tick=(\d+) assignment=(\d+) offset=(\d+) bytes=(\d+) ([0-9a-f]+)')
    for path in logs:
        data=path.read_bytes()
        name=path.parents[2].name
        provenance[name]=hashlib.sha256(data).hexdigest()
        groups=defaultdict(dict)
        for m in pat.finditer(data):
            t,goal,off,n=map(int,m.groups()[:4]);raw=bytes.fromhex(m[5].decode())
            assert len(raw)==n
            assert groups[t,goal].setdefault(off,raw)==raw
        for (t,goal),parts in groups.items():
            assert sorted(parts)==[0,256,512,768]
            raw=b''.join(parts[i] for i in sorted(parts))
            assert len(raw)==984
            cases[f'{name} tick {t} goal {goal}']=(raw,True)
    assert cases
    return cases,provenance


def saved_inputs(fixture):
    with gzip.open(fixture, "rt", encoding="utf8") as f:
        doc=json.load(f)
    cases={}
    for row in doc["paths"]:
        raw=bytes.fromhex(row["hex"])
        assert len(raw)==984 and hashlib.sha256(raw).hexdigest()==row["sha256"]
        assert row["key"] not in cases
        cases[row["key"]]=(raw,True)
    return cases,doc["archives"]


def write_fixture(name,cases,provenance):
    doc={"layout":"GAME actor+0x374, 984 bytes", "archives":provenance,"paths":[
        {"key":key,"sha256":hashlib.sha256(raw).hexdigest(),"hex":raw.hex()}
        for key,(raw,_) in cases.items()]}
    data=(json.dumps(doc,separators=(",",":"))+"\n").encode("utf8")
    name.write_bytes(gzip.compress(data,mtime=0))


def controlled(base):
    def path(count,lower,upper,partial,look,tail,segments):
        p=bytearray(base)
        struct.pack_into('<h',p,0x380,count)
        struct.pack_into('<hh',p,0x386,lower,upper)
        for at,v in ((0x3b4,partial),(0x3ac,look),(0x3c4,tail)):
            struct.pack_into('<f',p,at,v)
        for i,v in enumerate(segments):struct.pack_into('<f',p,i*28+20,v)
        return bytes(p)
    nan=float("nan")
    return {
        "empty leaves unrelated data unread":(path(0,-3,-8,nan,nan,nan,[nan]),True),
        "direct leaves unused tail unread":(path(1,0,0,3,7,nan,[nan]),True),
        "cursor mid list":(path(5,0,3,1.5,21.75,nan,[1,32,11,nan]),True),
        "last segment comes from tail":(path(5,1,4,4,10,29,[80,5,10,nan]),True),
        "maximum count descending":(path(32,0,31,3,8,33,[.5*i for i in range(32)]),True),
        "single rounding after accumulation":(path(5,0,3,32,16777216,nan,[.5,.75,.5]),True),
        "reject invalid upper":(path(5,0,5,3,7,6,[]),False),
        "reject inverted range":(path(4,3,1,1,1,1,[]),False),
        "reject oversize record count":(path(33,0,0,0,0,0,[]),False),
        "reject required nonfinite amount":(path(3,0,2,1,1,nan,[2,nan]),False)}


def original(binary):
    data=binary.read_bytes()
    assert hashlib.sha256(data).hexdigest()=="36a492e2c176bfb27e200f5a81f6e66803148fa4109eff6521bb9606165263f9"
    c=Uc(UC_ARCH_X86,UC_MODE_32)
    b=0x20000000;s=0x70000000
    c.mem_map(b,(len(data)+4095)&~4095);c.mem_write(b,data)
    c.mem_map(s,0x10000)
    # Match the original ABI's FLOAT store after the native helper returns.
    wrapper=b'\xd9\x2d'+struct.pack('<I',s+0x100)+b'\xe8'+struct.pack('<i',0x20063010-(s+11))
    wrapper+=b'\xd9\x1d'+struct.pack('<I',s+0x104)
    c.mem_write(s,wrapper);c.mem_write(s+0x100,struct.pack('<H',0x027f))
    def evaluate(raw):
        c.mem_write(s+0x1000,raw)
        c.reg_write(UC_X86_REG_ECX,s+0x1000)
        c.reg_write(UC_X86_REG_ESP,s+0xe000)
        c.emu_start(s,s+len(wrapper),count=300)
        assert c.reg_read(UC_X86_REG_EIP)==s+len(wrapper)
        return struct.unpack('<I',c.mem_read(s+0x104,4))[0]
    return evaluate


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("binary",type=Path)
    p.add_argument("output",type=Path);p.add_argument("logs",nargs="*",type=Path)
    p.add_argument("--write-fixture",type=Path)
    p.add_argument("--driver",type=Path);a=p.parse_args()
    if a.logs:
        cases,provenance=archived(a.logs)
        if a.write_fixture:write_fixture(a.write_fixture,cases,provenance)
    else:
        assert not a.write_fixture,"Reading the archived fixture, no source logs supplied"
        cases,provenance=saved_inputs(Path(__file__).with_name("path-inputs.json.gz"))
    archived_count=len(cases)
    cases.update(controlled(next(iter(cases.values()))[0]))
    cpu=original(a.binary); expected=[]
    rows=[]
    for name,(path,valid) in cases.items():
        bits=cpu(path) if valid else SENTINEL
        expected.append(f'{int(valid)} {bits:08x}')
        rows.append(dict(case=name,valid=valid,count=struct.unpack_from('<h',path,0x380)[0],
                         result_bits=f'{bits:08x}',path_sha256=hashlib.sha256(path).hexdigest()))
    if a.driver:
        with tempfile.TemporaryDirectory() as work:
            pin=Path(work)/"paths.bin"
            pin.write_bytes(b"".join(s[0] for s in cases.values()))
            observed=subprocess.check_output([str(a.driver.resolve()),str(pin)],text=True).splitlines()
        assert expected==observed,(expected,observed)
    report=dict(archives=provenance,archived_rows=archived_count,
                native_image_sha256=hashlib.sha256(a.binary.read_bytes()).hexdigest(),
                driver_sha256=hashlib.sha256(a.driver.read_bytes()).hexdigest() if a.driver else None,
                compared_against_x86_driver=bool(a.driver),cases=rows)
    a.output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    print(f"{archived_count} archived paths and {len(rows)-archived_count} controlled cases; x86 comparison = {bool(a.driver)}.")


if __name__=="__main__":main()
