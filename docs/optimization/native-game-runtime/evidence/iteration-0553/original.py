from pathlib import Path
import hashlib,sys,json,struct
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0534/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def signal(')[0])
go(0x20078b38)
assert get(0x2009f598)==0x2007f279
m.mem_map(0,4096);put(0,0xffffffff)
from unicorn import UC_HOOK_CODE
from itertools import product
from collections import Counter
w=Path('build/native-game-runtime/iteration-0553')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
addr=0x2008a200+16*2
assert textat(get(addr))=='model'
assert [get(addr+i*4) for i in [1,2,3]]==[0x12d,12,0x20040e80]
assert get(0x20041c60+12*4)==0x20041c42
enginecall=get(0x200a4834)
add=get(0x200e9994)
assert add==0x46a700
buf=heap+0x800000
def trap(emu,pc,size,user):
    sp=reg(SP)
    if pc==enginecall:
        assert get(sp+4)==47 and get(sp+8)==31+index
        trace.append(get(sp+8))
        emu.reg_write(AX,buf)
    else:
        assert pc==add and get(sp+4)==buf
        trace.append(textat(buf))
    emu.reg_write(PC,get(sp));emu.reg_write(SP,sp+4)
for pc in [enginecall,add]:m.hook_add(UC_HOOK_CODE,trap,begin=pc,end=pc)
rows=[]
for slot,index in product((0,156,941),range(256)):
    p=ent(slot)
    # Different bytes on both sides. A live Actor pointer is unnecessary.
    put(p+0x108,0,0)
    m.mem_write(p+0x12c,bytes([237,index,41,20]))
    text=('xmodel/Case%03d'%index) if index else ''
    m.mem_write(buf,text.encode()+b'\0')
    before=rd(p,712);trace=[]
    m.reg_write(SP,stack);put(stack,end)
    m.reg_write(AX,2);m.reg_write(CX,slot)
    m.emu_start(0x20041a50,end,count=100)
    assert reg(PC)==end and reg(SP)==stack+4 and rd(p,712)==before
    assert trace==[31+index,text]
    rows.append([slot,index]+trace)
out=dict(game=hashlib.sha256(game).hexdigest(),engine=hashlib.sha256(image).hexdigest(),
    samples=[r for r in rows if r[1] in (0,1,127,128,255)],count=len(rows),start=31,field=2,
    transcript=hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest())
data=(json.dumps(out,indent=1)+'\n').encode()
print(len(rows),hashlib.sha256(data).hexdigest())
if not (w/'ORIGINAL.json').exists():(w/'ORIGINAL.json').write_bytes(data)
assert (w/'ORIGINAL.json').read_bytes()==data
