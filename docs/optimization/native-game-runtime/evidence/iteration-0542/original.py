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
w=Path('build/native-game-runtime/iteration-0542')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
label='func_door_rotating'
assert textat(get(0x2008a500+11*8))==label and get(0x2008a504+11*8)==0x20029110
assert textat(get(0x2002f232))==label and get(0x2002f24b)==0x202e05c6
assert [get(0x200a5978+4*i)for i in [7,22,24]]==[0x20028630,0x20028610,0x200285e0]
door_id=intern(label);w16(0x202e05c6,door_id)
child=e+712
cm=heap+0x600000
def snap(p):
    def vec(x):return floats(p+x)
    def unit(x):return rd(p+x,1)[0]
    return dict(pos=vec(0xe0),angles=vec(0xec),base=vec(0x44),mins=vec(0xac),maxs=vec(0xb8),
        low=vec(0xc8),high=vec(0xd4),linked=get(p+0x9c),brush=get(p+0xa8),mask=get(p+0xc4),
        server=get(p+0xa0),flags=get(p+0x134),spawn=get(p+0x130),key=get(p+0x250),
        kind=unit(0),phase=unit(0x12c),damage=unit(0x129),next=get(p+0x1a4),handler=get(p+0x1a8),
        blocked=get(p+0x1b0),touch=get(p+0x1b4),use=get(p+0x1b8),parent=get(p+0x144)==e,
        wait=fl(get(p+0x210)),speed=fl(get(p+0x188)),angle=fl(get(p+0x17c)),axis=vec(0x228),duration=get(p+0x40))
def local(cpu,pc,n,d):
    global ctx,linking
    if pc==0x20076ccd:
        put(heap+0x44064,get(0x2009f0bc));return ret(heap+0x44000)
    if pc==0x20040d70:
        name=textat(arg(1))
        row['fields'].append([name,textat(arg(2))])
        put(arg(3),arg(2));return ret(0)
    if pc==0x200447d0:
        row['sounds']+=1
        return ret(row['sounds'])
    if pc==0x20045fa0:
        row['spawns']+=1
        m.mem_write(child,bytes(712));put(child+0x118,1);w16(child+6,145)
        return ret(child)
    if pc in (0x200725d0,0x200726c0):
        row['path'].append(pc-0x20000000)
        return ret()
    if pc==0x412ad0:
        assert reg(AX)==row['model']
        return ret(cm)
    if pc==0x44dd9c:
        p=reg(DI);assert p==linking
        put(p+0x9c,1)
        row['links'].append([int(p==child),get(p+0xc4),floats(p+0xc8),floats(p+0xd4)])
        m.context_restore(ctx);ctx=None
        return ret(0)
    assert pc==service
    op=arg(1);row['ops'].append(op)
    if op==64:
        assert arg(2)==e
        row['portals'].append(arg(3));return ret()
    assert op in (49,66),op
    linking=arg(2);assert linking in (e,child)
    ctx=m.context_save()
    m.reg_write(DI,linking);m.reg_write(AX,linking)
    m.reg_write(PC,0x449470 if op==49 else 0x44db30)
for a in [0x20076ccd,0x20040d70,0x200447d0,0x20045fa0,0x200725d0,0x200726c0,0x412ad0,0x44dd9c,service]:
    m.hook_add(UC_HOOK_CODE,local,begin=a,end=a)

def call(pc,*args):
    fp()
    m.reg_write(SP,stack);put(stack,end,*args)
    try:m.emu_start(pc,end,count=60000)
    except Exception:
        print(hex(reg(PC)),hex(arg(0)),row)
        raise
    assert reg(PC)==end and reg(SP)==stack+4,(hex(reg(PC)),reg(SP)-stack)
def sample(model,flags,origin,lo,hi):
    global row,ctx
    ctx=None
    row=dict(model=model,flags=flags,origin=origin,ops=[],links=[],fields=[],spawns=0,sounds=0,path=[],portals=[])
    m.mem_write(e,bytes(1424));w16(e+6,144);w16(e+12,model);w16(e+0x12e,door_id)
    put(e+0x118,1);put(e+0x130,flags);put(e+0xe0,*binary(origin));put(cm,*binary(lo),*binary(hi))
    put(0x14bd6e0,512);put(0x202db248,1);put(0x202db258,5000);put(0x202db26c,1)
    call(0x20029110,e)
    row['stage']=[snap(e)]
    for now in (5100,5200):
        put(0x202db258,now);put(e+0x1a4,0)
        call(get(0x200a5978+4*get(e+0x1a8)),e)
        row['stage'].append(snap(e))
    row['child']=snap(child)
    return row

assert fl(get(0x2009a55c))==120 and fl(get(0x55b580))==1
rows=[sample(*r) for r in json.loads((w/'MAPS.json').read_bytes())['samples']]
doc=dict(game=sha(game),engine=sha(image),api=sha(api),rows=rows)
payload=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'ORIGINAL.json').write_bytes(payload)
print(len(rows),len(payload),sha(payload))
