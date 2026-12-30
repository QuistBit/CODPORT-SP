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
w=Path('build/native-game-runtime/iteration-0566')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
p=d/'iteration-0563/original.py'
preserved=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(preserved).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(preserved.decode('utf-8-sig').replace('iteration-0563','iteration-0566'),{'__name__':'sources'})
seen=[]
def observe(cpu,pc,n,d):
    assert pc==0x45fba0 and arg(1)==3
    seen.append((textat(arg(2)),arg(3)))
    sp=reg(SP);m.reg_write(PC,get(sp));m.reg_write(SP,sp+4)
m.hook_add(UC_HOOK_CODE,observe,begin=0x45fba0,end=0x45fba0)
def call(pc):
    fp();seen.clear();m.reg_write(SP,stack);put(stack,end)
    m.emu_start(pc,end,count=20000)
    assert reg(PC)==end and reg(SP)==stack+4,(hex(reg(PC)),hex(reg(SP)))
    return seen.copy()
m.reg_write(BX,3);registeredA=call(0x2005c600)
assert dict(registeredA)['anim_pose']==0x802a
table=0x20089760+42*20
assert textat(get(table))=='anim_pose'
assert [get(table+i)for i in [4,8,12,16]]==[0x178,4,0x2005b990,0]
assert get(0x20041c60+16)==0x20041b73
assert [get(i)for i in [0x200e9950,0x200e9a90,0x200e9aa0,0x200e99f0,0x200e999c]]==[0x469eb0,0x45d5b0,0x45ccc0,0x46a9a0,0x46a7a0]
labels=['stand','prone','crouch','Prone','PRONE','','x'*127]
def symbol(v):
    raw=v.encode()+b'\0'
    fp();m.mem_write(point,raw);go(0x45cfa0,point,0,len(raw),6)
    key=reg(AX)&65535
    assert key and rd(strings+key*8+4,len(raw))==raw
    return key
ids=[0]+[symbol(v)for v in labels]
pool=strings
assert len(set(ids))==8 and pool==get(0x8d8bf8)
rowptr=heap+0x80000
def word(where):return struct.unpack('<H',rd(where,2))[0]
def capture(cpu,pc,n,d):
    if pc==0x2005b990:
        assert arg(1)==rowptr;seen.append('pose');return
    if pc==0x469eb0:
        assert arg(1)==0;seen.append('param');return
    if pc==0x45d5b0:
        assert arg(1)==rowptr+0x178;seen.append(('assign',arg(2)&65535));return
    if pc==0x46a7a0:seen.append(('output',arg(1)&65535))
    elif pc==0x45ccc0:
        seen.append(('format',arg(1)&65535));m.reg_write(AX,0x2008d978)
    elif pc==0x2004ad70:
        assert arg(1)==0x2008d860 and arg(2)==slot
        seen.append(textat(arg(5)));m.reg_write(AX,0x2008d978)
    else:
        assert pc==0x46a9a0;seen.append('error')
    sp=reg(SP);m.reg_write(PC,get(sp));m.reg_write(SP,sp+4)
for pc in [0x2005b990,0x469eb0,0x45d5b0,0x46a7a0,0x45ccc0,0x2004ad70,0x46a9a0]:m.hook_add(UC_HOOK_CODE,capture,begin=pc,end=pc)
slot=178
def pose(write):
    m.reg_write(AX,0x802a);m.reg_write(CX,slot)
    return call(0x20041750 if write else 0x20041a50)
def trial(a,b,c,prior,wanted):
    old,target=ids[prior],ids[wanted]
    init(count=0,argc=1,kind=1,raw=target)
    put(var,target,1)
    p=ent(slot)
    m.mem_write(p,bytes(712));w16(p+6,slot);put(p+0x108,rowptr)
    m.mem_write(rowptr,bytes([0xa3])*512);put(rowptr,p)
    w16(0x202e0606,ids[2])
    for k in ids[1:]:w16(pool+8*k,10)
    w16(rowptr+0x178,old)
    for off,value in [(0x18c,a),(0x190,b),(0x194,c)]:put(rowptr+off,value&0xffffffff)
    before=rd(rowptr,512)
    initial=pose(False);assert initial==([('output',old)]if old else []),initial
    assert rd(rowptr,512)==before
    active=b!=0 and a==0 and c>=0
    ok=(target==ids[2])==active
    value=target if ok else old
    written=pose(True)
    expected=['pose','param']+([('assign',target)]if ok else [('format',old),('format',target),'ExitProne' if active else 'EnterProne','error'])
    assert written==expected,(written,expected)
    assert rd(rowptr,512)==before[:0x178]+struct.pack('<H',value)+before[0x17a:]
    counts=[word(pool+8*k)for k in ids[1:]]
    assert counts==[10+int(ok and k==target)-int(ok and k==old) for k in ids[1:]],counts
    assert pose(False)==([('output',value)]if value else [])
    return [a,b,c,prior,wanted,int(ok),ids.index(value)]
seq=list(product((-1,0,1),(-1,0,1),(-2147483648,-1,0,1,2147483647),(0,1,2),range(1,8)))
rows=[trial(*x)for x in seq]
assert len(rows)==945
def digest(b):return hashlib.sha256(b).hexdigest()
raw=b''.join(struct.pack('<7i',*q)for q in rows)
def frozen(name,data):
    dest=w/name
    if not dest.exists():dest.write_bytes(data)
    assert dest.read_bytes()==data
frozen('pose.bin',raw)
report=dict(game=digest(game),engine=digest(image),field=0x802a,offset=0x178,ids=ids,labels=labels[:-1]+['x times 127'],
    checks=len(rows),accepted=sum(r[5]for r in rows),undefined_before=sum(not r[3]for r in rows),
    undefined_after=sum(not r[6]for r in rows),rows=digest(raw),
    scope='Controlled Actor and entity. Real GAME registration, getter/setter, ENGINE interning, parameter and assignment with seeded refcounts. Capture AddString and the error path at output boundaries. The test sets the global prone symbol, without initializing motion.')
payload=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
frozen('POSE.json',payload)
print(report['accepted'],report['undefined_before'],report['undefined_after'],report['rows'],digest(payload))
