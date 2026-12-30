from pathlib import Path
import hashlib,sys,json,struct
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0534/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def signal(')[0])
from unicorn.x86_const import UC_X86_REG_EBP as BP,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW as CW,UC_X86_REG_FPSW as SW
from collections import Counter
import math
w=Path('build/native-game-runtime/iteration-0549')
slot=heap+0x800000
code=slot+0x100
frame=slot+0x2000
def reg(k):return m.reg_read(k)
assert get(0x467640+4*0x31)==0x4657b0
for caller in (0x4657b0,0x469b3f):
    assert rd(caller,1)==b'\xe8' and (get(caller+1)+caller+5)&0xffffffff==0x463040
assert rd(0x46305b,1)==b'\xe8' and get(0x46305c)+0x463060==0x52e218
def signed(q):return struct.unpack('<i',struct.pack('<I',q))[0]
def as_float(q):return struct.unpack('<f',struct.pack('<I',q))[0]
def check(kind,payload,cw=0x27f):
    m.reg_write(CW,cw)
    put(slot-8,0x13572468,5,payload,kind,0x24681357,5)
    put(code,0x31);put(frame+12,code)
    m.reg_write(SP,stack);m.reg_write(BP,frame);m.reg_write(SI,slot)
    before=reg(SW)&0x3800
    m.emu_start(0x463887,0x4657b5,count=200)
    assert get(frame+12)==code+1
    assert reg(PC)==0x4657b5 and reg(SI)==slot and reg(SP)==stack and reg(AX)&0xff==1
    assert reg(CW)==cw and reg(SW)&0x3800==before
    assert get(slot-8)==0x13572468 and get(slot+8)==0x24681357 and get(slot+4)==5
    output=get(slot)
    put(slot,payload,kind)
    put(0xa6cef8,2);put(0xa6cf90,slot+8)
    go(0x469b20,1)
    assert reg(AX)==output and get(slot)==output and get(slot+4)==5
    assert get(slot-8)==0x13572468 and get(slot+8)==0x24681357
    assert reg(CW)==cw and reg(SW)&0x3800==before
    return signed(output)
fp()
values=set()
for exponent in range(152):
    for mantissa in (0,1,0x3fffff,0x400000,0x400001,0x7ffffe,0x7fffff):
        b=(exponent<<23)+mantissa
        if b<=0x4b800000:values.update([b,b|0x80000000])
for number in (0.25,0.5,1.0,1.5,2.0,5.25,23.5,24.0,24.5,48.0,90.,1000.25,65536.0,8388607.5):
    for b in range(bits(number)-2,bits(number)+3):values.update([b,b|0x80000000])
integers={0,1,2,23,24,25,48,100,0x00ffffff,0x01000000,0x01000001,0x23456789,0x7fffffff,0x80000000}
integers.update({(-b)&0xffffffff for b in integers})
cases=[(4,b)for b in sorted(values)]+[(5,b)for b in sorted(integers)]
def batch(cw):
    out=bytearray()
    for kind,b in cases:
        got=check(kind,b,cw)
        expect=signed(b) if kind==5 else int(as_float(b))
        assert got==expect,(kind,hex(b),got,expect,hex(cw))
        out+=struct.pack('<IIi',kind,b,got)
    return bytes(out)
profiles={}
for p in (0x000,0x200,0x300):
    for rc in (0,0x400,0x800,0xc00):
        cw=0x7f+p+rc
        blob=batch(cw)
        profiles[hex(cw)]=sha(blob)
assert len(set(profiles.values()))==1
summary=dict(engine=sha(image),game=sha(game),api=sha(api),opcode=0x31,profiles=profiles,
    floats=len(values),integers=len(integers),per_path=len(cases)*len(profiles),
    records=dict(bytes=len(blob),sha256=sha(blob)),
    scope='ENGINE opcode dispatch to numeric int cast and independent argument reader with index one. Compare tag, payload, result and neighboring values. Controlled VM frame and FPU inputs. No string conversion or NaN semantics.')
raw=(json.dumps(summary,indent=2,sort_keys=True)+'\n').encode()
(w/'numeric.bin').write_bytes(blob)
(w/'ORIGINAL.json').write_bytes(raw)
print(sha(raw),len(values),len(integers),summary['per_path'],sha(blob))
