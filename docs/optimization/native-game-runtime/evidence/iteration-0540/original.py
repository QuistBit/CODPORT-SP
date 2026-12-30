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
w=Path('build/native-game-runtime/iteration-0540')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
def snap():
    return dict(wait=fl(get(e+0x210)),random=fl(get(e+0x214)),touch=get(e+0x1b4),use=get(e+0x1b8),
                contents=get(e+0xc4),server=get(e+0xa0),state=get(e+16),flags=get(e+0x134),
                angles=floats(e+0xec),dir=floats(e+0x190),think=get(e+0x1a8),next=get(e+0x1a4))
def local(cpu,pc,n,d):
    if pc==0x20076ccd:
        put(heap+0x44064,get(0x2009f0bc));return ret(heap+0x44000)
    if pc==0x20040d70:
        name=textat(arg(1))
        assert name in ('wait','random')
        row['fields'].append([name,textat(arg(2))])
        v=values.get(name)
        if v is not None:
            addr=heap+0x27000+32*len(row['fields'])
            m.mem_write(addr,v.encode()+b'\0');put(arg(3),addr);return ret(1)
        put(arg(3),arg(2));return ret(0)
    if pc==0x2001cfb0:
        row['warnings']+=1;return ret()
    assert pc==service
    op=arg(1)
    assert arg(2)==e and op in (49,66),op
    row['ops'].append(op)
    if op==49:put(e+0xc4,0xffffffff)
    else:row['link']=snap()
    return ret()
for a in [0x20076ccd,0x20040d70,0x2001cfb0,service]:
    m.hook_add(UC_HOOK_CODE,local,begin=a,end=a)
def call(pc,*args):
    fp()
    m.reg_write(SP,stack);put(stack,end,*args)
    try:m.emu_start(pc,end,count=60000)
    except Exception:
        print(hex(reg(PC)),hex(arg(0)),row)
        raise
    assert reg(PC)==end and reg(SP)==stack+4,(hex(reg(PC)),reg(SP)-stack)
def sample(flags,angles,pre,params):
    global row,values
    values=params
    row=dict(flags=flags,pre=pre,angles=angles,params=params,ops=[],fields=[],warnings=0)
    m.mem_write(e,bytes(712));w16(e+6,144)
    put(e+0x118,1);put(e+0x130,flags,pre);put(e+0xec,*binary(angles));put(e+0x10,0x40)
    put(0x202db248,1);put(0x202db258,5000);put(0x202db26c,1)
    call(0x20043a60,e)
    assert row['ops']==[49,66] and row['link']==snap()
    return row
other=e+712
def engine(cpu,pc,n,d):
    assert pc==0x469a60 and arg(1)==1
    return ret(1)
m.hook_add(UC_HOOK_CODE,engine,begin=0x469a60,end=0x469a60)
def touch(flag,params):
    r=sample(flag,(0,0,0),0,params)
    m.mem_write(other,bytes(712));w16(other+6,3)
    put(e+0x98,4);put(other+0x98,7);put(0x202dcdc8,0)
    call(0x20043a40,e,other,0)
    assert get(0x202dcdc8)==1 and get(e+0x204)==other
    entry=list(struct.unpack('<HHII',rd(0x202dc1c8,12)))
    assert entry==[144,3,4,7]
    r.update(contact=entry,after=snap())
    return r

rows=[]
for f,prior_flags in product(range(32),[0,0x7300]):
    for params,pose in [({},(0,0,0)),(dict(wait='-1'),(0,0,0)),(dict(wait='0.1'),(0,0,0)),(dict(wait='0'),(0,0,0)),(dict(wait='.1',random='.4'),(0,0,0)),*[(dict(wait=x),(0,0,0))for x in ('0.05','4','5','8','2')],({},(0,90,0))]:
        rows.append(sample(f,pose,prior_flags,params))
touches=[touch(f,params)for f in (0,2,3,10,24)for params in ({},dict(wait='-1'),dict(wait='0.1'))]
doc=dict(game=sha(game),engine=sha(image),api=sha(api),rows=rows,touches=touches)
payload=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'ORIGINAL.json').write_bytes(payload)
print(len(rows),len(touches),len(payload),sha(payload))
