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
w=Path('build/native-game-runtime/iteration-0548')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
from geometry import take
anchor=heap+0x800000
models=anchor+0x1000
indices=anchor+0x20000
block=anchor+0x30000
extra=anchor+0x31000
cvar=anchor+0x32000
m.mem_write(anchor,bytes(0x33000))
put(0x14bd6e0,510,models)
put(0x14bd6d4,indices);put(0x14bd6ec,block)
put(0x14bd64c,cvar)
put(indices,0);put(0x200a4834,anchor)
assert get(0x2008a914)==0x20032630 and textat(get(0x2008a910))=='istouching'
assert get(0x2008a5e4)==0x20039850 and textat(get(0x2008a5e0))=='script_origin'
assert get(0x2008a8fc)==0x20031c20 and textat(get(0x2008a8f8))=='getorigin'
m.mem_write(anchor+0x50,b'\xd9\x05'+struct.pack('<I',anchor+0x48)+b'\xc3')
a,b=165,221
org,trigger=ent(a),ent(b)
def set3(p,v):m.mem_write(p,struct.pack('<fff',*v))
def set16(p,v):m.mem_write(p,struct.pack('<H',v))
def vector(p):return tuple(get(p+i*4)for i in range(3))
def f32(n):return struct.unpack('<f',struct.pack('<f',n))[0]
def vecbits(f):return tuple(bits(v)for v in f)
def setup(idx,meta,brush,at=(0.,0.,0.)):
    global initialized
    contents,bounds,planes=brush
    assert contents and len(planes)<=16
    m.mem_write(block,bytes(52))
    put(block,contents,*[bits(v)for v in bounds],len(planes),extra)
    for i,plane in enumerate(planes):
        address=extra+0x100+32*i
        put(extra+i*8,address,0)
        put(address,*[bits(v)for v in plane])
        m.mem_write(address+16,bytes([3,sum(1<<j for j in range(3)if plane[j]<0)]))
    put(models+40*idx,*[bits(v)for v in meta[:6]],0,0,1,0)
    for e in (org,trigger):
        m.mem_write(e,bytes(0x2c8))
    set16(trigger+6,b);set16(trigger+0xc,idx)
    set16(org+6,a)
    put(trigger+0xa8,1)
    set3(trigger+0xe0,at)
    low=[f32(meta[j]+at[j]-1)for j in range(3)]
    high=[f32(meta[j+3]+at[j]+1)for j in range(3)]
    set3(trigger+0xc8,low);set3(trigger+0xd4,high)
    fp();initialized=0
    go(0x20039850,org)
    assert initialized==1 and get(org+0xa0)==0x81 and not get(org+0xa8)
    assert not any(rd(org+0xac,24)) and not get(org+0xc4)
    go(0x20031c20,b)
    assert list(center)==[f32((low[k]+high[k])*0.5)for k in range(3)]
    return list(center)
calls=Counter()
services={0x20040d70:'key',0x200750ab:'atof',0x20074e51:'parse',anchor:'game',
   get(0x200e9970):'entity',get(0x200e997c):'int',get(0x200e99a0):'vector',
   0x4497e0:'contact',0x41d3b0:'transform',0x41ae60:'brush',0x41b020:'leaf'}
def hook(cpu,pc,n,d):
    global initialized,center,result
    op=services[pc];calls[op]+=1
    if op=='key':
        assert textat(arg(1))in ('light','color')
        put(arg(3),arg(2));return ret(0)
    if op=='atof':
        put(anchor+0x48,bits(float(textat(arg(1)))))
        m.reg_write(PC,anchor+0x50);return
    if op=='parse':return ret(3)
    if op=='entity':
        assert arg(1)==0;put(arg(2),0);return ret(peer)
    if op=='vector':
        center=floats(arg(1));return ret()
    if op=='int':
        assert arg(1)in (0,1)
        result=arg(1);return ret()
    if op=='game':
        if arg(1)==66:
            assert arg(2)==org and get(org+0xa0)==0x80
            initialized+=1;return ret()
        assert arg(1)==69 and arg(4)==trigger
        assert vector(arg(2))==vector(arg(3))==vector(org+0xe0)
        assert get(0x44b310+arg(1)*4)==0x44a67b
        # The real indexed dispatcher epilogue pops four saved registers.
        sp=reg(SP)
        put(sp-16,reg(DI),reg(SI),reg(BP),reg(BX))
        m.reg_write(BP,sp+4);m.reg_write(SP,sp-16);m.reg_write(PC,0x44a67b)
    if op=='contact':
        assert reg(AX)==trigger and arg(3)==0 and vector(arg(1))==vector(arg(2))==vector(org+0xe0)
    if op=='transform':
        assert arg(4)==u16(trigger+0xc) and arg(5)==0xffffffff and arg(6)==trigger+0xe0 and not arg(7)
        assert arg(2)==arg(3)==0x537e54 and reg(DX)==trigger+0xec
    if op=='leaf':assert arg(1)==models+u16(trigger+0xc)*40+24
    if op=='brush':assert arg(1)==block
for pc in services:m.hook_add(UC_HOOK_CODE,hook,begin=pc,end=pc)
def touch(point,reverse=0):
    global result,peer
    peer=a if reverse else b
    set3(org+0xe0,point)
    result=None
    go(0x20032630,b if reverse else a)
    assert result in (0,1)
    return result
def adjacent(v,toward):
    val=bits(v)
    if not v:val=1 if toward>0 else 0x80000001
    else:val+=1 if (v>0)==(toward>0)else -1
    return struct.unpack('<f',struct.pack('<I',val))[0]
def samples(o,bounds,planes):
    yield 0,o
    for axis in range(3):
        at=list(o)
        for k in range(1,1024):
            at[axis]=f32(o[axis]+k)
            yield 1+axis,list(at)
            if at[axis]>bounds[axis+3]:break
        else:raise ValueError('unbounded brush')
        for side in range(2):
            x=bounds[axis+side*3]
            for t in (x,adjacent(x,1),adjacent(x,-1),f32(x-1),f32(x+1)):
                at=list(o);at[axis]=t;yield 4,at
    for factors in product([0.,.25,.75,1.],repeat=3):
        yield 5,[f32(bounds[i]+(bounds[i+3]-bounds[i])*factors[i])for i in range(3)]
    for plane in planes:
        axis=max(range(3),key=lambda j:abs(plane[j]))
        for du in (0,-1,1):
            t=list(o);t[(axis+1)%3]+=du
            x=f32((plane[3]-sum(plane[j]*t[j]for j in range(3)if j!=axis))/plane[axis])
            for v in (x,adjacent(x,-1),adjacent(x,1)):
                t[axis]=v;yield 6,list(t)
def pin_bytes(data):return dict(bytes=len(data),sha256=sha(data))
stats=Counter();groups=Counter();inputs={}
data=bytearray()
for j,rec,idx,meta,brushes,fields,stamp in take(sys.argv[3]):
    assert len(brushes)==1 and meta[-3]==0 and not(fields.get('origin')or fields.get('angles'))
    inputs[j]=stamp
    contents,bounds,planes=brushes[0]
    assert contents and len(planes)in [0,2]
    stats['models']+=1;stats['inclined']+=int(bool(planes))
    o=setup(idx,meta,brushes[0])
    rows=bytearray()
    for kind,pt in samples(o,bounds,planes):
        value=touch(pt)
        assert touch(pt,1)==value
        if not kind:assert value==1
        stats['points']+=1;stats['inside']+=value
        if not value and all(bounds[k]<=pt[k]<=bounds[k+3]for k in range(3)):stats['box_only']+=1
        groups[str(kind) + ('_hit' if value else '_miss')]+=1
        rows+=struct.pack('<3fii',*pt,value,kind)
    data+=struct.pack('<4I3f',j,idx,len(planes),len(rows)//20,*o)+rows
assert stats['models']==100 and stats['inclined']==14
assert len(inputs)==6 and stats['box_only']>0
for key in ['int','entity','contact','transform','leaf','brush']:assert calls[key]==stats['points']*2
assert calls['vector']==100
doc=dict(game=sha(game),engine=sha(image),api=sha(api),inputs=inputs,
    stats=stats,groups=groups,calls=calls,records=pin_bytes(data),
    scope='GAME constructor and origin method, both isTouching orders through ENGINE inline-model contact, transform, leaf and brush. Controlled imports, table layout, linked bounds and authored geometry. No full map scheduling or event assertion.')
(w/'contacts.bin').write_bytes(data)
raw=(json.dumps(doc,indent=2,sort_keys=True)+'\n').encode()
(w/'ORIGINAL.json').write_bytes(raw)
print(sha(raw),stats,groups,calls)
