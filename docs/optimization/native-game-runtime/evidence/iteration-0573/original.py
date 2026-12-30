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
w=Path('build/native-game-runtime/iteration-0573')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

from random import Random
from unicorn.x86_const import UC_X86_REG_EBX
assert rd(0x2006afcd,2)==b'\x6a\x01'
assert [fl(get(p)) for p in (0x2009a2fc,0x200894a4,0x2009a1c0,0x2009a448)]==[2000.0,fl(bits(.00125)),-100.0,5.0]
assert get(0x200e9aa0)==0x45ccc0
params=[]
for field,key,value in zip(range(0x200a5470,0x200a54cf,24),
    ('ai_playerNearAccuracy','ai_playerNearRange','ai_playerFarAccuracy','ai_playerFarRange'),
    ('0.5','800','0.1','2000')):
    assert textat(get(field+4))==key and textat(get(field+8))==value and vec(field+12,3)==[0,0,0]
    params.append((get(field)+8,key,value))
for field,key,offset in [(0x200a6f38,'aiEffectiveRange',0x3cc),(0x200a6f44,'aiMissRange',0x3d0)]:
    assert textat(get(field))==key and vec(field+4,2)==[offset,6]
actor=heap+0x80000
pool=heap+0x82000
table=heap+0x85000
meta=heap+0x86000
s_name=heap+0x88000
def entity(i):return ent(0 if i==1 else 144 if not i else 143+i)
def owner(i):return actor if i==0 else heap+0xa0000+i*0x1400
def ref(i):return pool+i*0x60
def obs(i):return actor+0x7f8+64*i
ids=[]
put(0x2012564c,3,table)
for i in range(4):
    name='probe_'+str(i)
    ids.append(intern(name))
    p=meta+0x400*i
    put(table+i*4,p);put(p+4,s_name+32*i)
    m.mem_write(s_name+32*i,name.upper().encode()+b'\0')
def seen(em,pc,sz,user):
    if pc==0x2006b6b0:
        at=get(reg(SP)+8)
        assert get(reg(SP))==0x2006bb99 and get(reg(SP)+4)==actor
        called.append((at-pool)//0x60)
    if pc==0x2006bb99:values.append(reg(AX))
    if pc==0x20056f80:curves.append((reg(DI)-pool)//0x60)
    if pc==0x2006b910:diffs.append(get(reg(SP)+0x10))
    if pc==0x20059790:raise AssertionError('unexpected event')
    if pc==0x2001e640:raise AssertionError('unexpected output')
for pc in [0x2006b6b0,0x2006bb99,0x20056f80,0x2006b910,0x20059790,0x2001e640]:
    m.hook_add(UC_HOOK_CODE,seen,begin=pc,end=pc)
def invoke():
    fp()
    m.reg_write(SP,stack);m.reg_write(UC_X86_REG_EBX,actor);put(stack,end,1)
    m.emu_start(0x2006ba60,end,count=65000)
    assert reg(PC)==end and reg(SP)==stack+8
def xyz(p):return [bits(t) for t in p]
def signed(x):return x-(1<<32) if x>>31 else x
def plus(a,b):return (a+b)&0xffffffff
rnd=Random(0x6ba60);data=bytearray();records=[];samples=[];total=Counter()
for k in range(2700):
    team=1+(k%2);now=(0,1150,6000,19004,0x7ffffff0)[(k//2)%5]
    count=1 if k<600 else 2 if k<1200 else 3
    if k%31==30:count=0
    use=(k//12)%5==4
    wait=rnd.choice([100,3000,20000,0]) if use else 20000
    pacifist=(1 if k%2 else 0xffffffff) if use else 0
    pref=rnd.randint(0,count) if k%4==0 else 0
    threat=rnd.choice([0,2,9,0xffffffff])
    timer=rnd.choice([0,500,0x7fffffff,plus(now,1),plus(now,2000)])
    cv=xyz([.5,800,.1,2000] if k%3 else [rnd.uniform(-.75,2),rnd.uniform(0,512),rnd.uniform(-2,1.5),rnd.uniform(513,4000)])
    near=rnd.choice([100,256.75,4096,0])
    far=near+rnd.choice([16,500,800,4000])
    scale=bits(rnd.choice([1,.3,2,100,-.5,0]))
    start=xyz([rnd.uniform(-3000,3000) for _ in range(3)] if k%3==1 else [0]*3)
    tie=k%19==0 and count>=3
    if tie:pacifist=0;pref=0;now=17050
    setup=[team,now,count,pacifist,wait,pref,threat,timer]+cv+[bits(near),bits(far),scale]+start
    assert len(setup)==18
    m.mem_write(actor,bytes(0x1300));m.mem_write(pool,bytes(0x60*36))
    put(0x202db238,pool);put(0x202db258,now)
    for (p,key,v),u in zip(params,cv):put(p,u)
    for i in range(count+1,36):put(ref(i)+0x5c,0xffffffff)
    observer=entity(0);m.mem_write(observer,bytes(712));w16(observer+6,144)
    put(observer+0xe0,*start);put(observer+0x108,actor,pool);put(pool,observer,team)
    put(pool+0x2c,scale);put(actor,observer,pool);put(actor+0x34,timer)
    put(actor+0x798,pacifist,wait);put(actor+0x7c8,threat)
    put(actor+0x10f8,ref(pref) if pref else 0)
    w16(actor+0xee,ids[0]);put(meta+0x3cc,bits(near),bits(far))
    rows=[];entered=[];expected_curves=[];retired=[];last=[]
    for i in range(1,count+1):
        p=entity(i);member=ref(i);t=obs(i)
        m.mem_write(p,bytes(712));w16(p+6,0 if i==1 else 143+i)
        put(p+0x108,0 if i==1 else owner(i),member);put(member,p,3-team)
        if i!=1:
            m.mem_write(owner(i),bytes(0x1300));put(owner(i),p,member);w16(owner(i)+0xee,ids[i])
        off=2 if k%17==i else 0
        ignore=1 if k%23==i else 0
        stamp=rnd.choice([0,0x80000000]) if k%13==i else rnd.choice([max(now,1),1,100,plus(now,-4999),plus(now,-5000),plus(now,1)])
        action=rnd.choice([0,now,1,plus(now,-wait),plus(now,-wait+1)])
        defer=rnd.choice([0,now,plus(now,1),plus(now,-1)])
        visible=rnd.randint(0,1)
        bias=rnd.choice([0,250,0xffffffff,0xffffff00,0x7ffffffe,0x80000000,4000])
        others=rnd.choice([0,1,3,4,5,10,20])
        mult=bits(rnd.choice([.25,.875,1,2,-1]))
        lo=rnd.choice([0,200,1024,1800])
        hi=lo+rnd.choice([300,2000,3100])
        if k%3==1:target=xyz([rnd.uniform(-1860,1860) for _ in range(3)])
        else:target=xyz([rnd.choice([0,100,200,256.75,500,800,1000,1234.125,1999.125,2000,2000.375,3000,4096]),0,0])
        if tie:
            off=ignore=action=bias=others=defer=0
            visible=0;stamp=1;target=xyz([800,0,0])
        row=[off,ignore,stamp,action,defer,visible,bias,others,mult,bits(lo),bits(hi)]+target
        assert len(row)==14
        rows.append(row)
        put(meta+0x400*i+0x3cc,bits(lo),bits(hi))
        put(p+0x134,off);put(member+0x28,bias,mult,ignore);put(member+0x3c,others)
        put(t,0x13231300|visible);put(t+0x14,action,stamp,defer,*target)
        if signed(stamp)>0 and not off and not ignore:entered.append(i)
    called=[];values=[];curves=[];diffs=[]
    invoke()
    assert len(values)==len(called)
    best=0;previous=-2147483647;flag=1
    checked=[]
    for i in entered:
        row=rows[i-1]
        if signed(row[4])>signed(now) and not flag:
            total.update(skipped_deferred=1)
            continue
        checked.append(i)
        ok=not pacifist or (row[3]!=0 and signed(plus(now,-row[3]))<signed(wait))
        value=values[called.index(i)]
        if not ok:
            assert value==0x80000000
            total.update(pacifist=1)
        else:
            if row[5] or signed(plus(now,-row[2]))<5000:expected_curves.extend([0,i])
            else:total.update(historical=1)
        if value==0x80000000:continue
        delayed=signed(row[4])>signed(now)
        # 6BA60 can skip a delayed later entry before 6B6B0.
        if signed(value)>previous or (flag and not delayed) or pref==i:
            best=i;previous=2147483646 if i==pref else signed(value);flag=delayed
    assert called==checked and curves==expected_curves,(k,entered,checked,called,curves,expected_curves)
    expected=[best,plus(now,1000) if best else 0,0 if best else threat,
              plus(now,500) if team==2 and best and signed(timer)<signed(plus(now,500)) else timer]
    actual=get(pool+0x34)
    assert not actual or 1<=(actual-pool)//0x60<=count
    result=[(actual-pool)//0x60 if actual else 0,get(pool+0x38),get(actor+0x7c8),get(actor+0x34)]
    assert result==expected,(k,result,expected,values,called)
    assert all(get(ref(i)+0x3c)==rows[i-1][7]+int(i==best) for i in range(1,count+1))
    total.update(rows=1,candidates=count,ranked=len(called),ignored=count-len(called),
         curves=len(curves)//2,selected=int(best!=0),players=int(best==1),actors=int(best>1),
         preferred=int(best==pref!=0),null=int(not best),ties=int(tie),timers=int(timer!=result[3]),
         wrap=int(best!=0 and result[1]>0x7fffffff))
    nums=setup+sum(rows,[])+result+[len(called)]+called+values+[len(diffs)]+diffs
    data+=struct.pack('<%dI'%len(nums),*nums)
    records.append([k,called,values,diffs,result])
    if k in (0,10,20,600,1024,1800,2040,2699):samples.append(records[-1])
    if best:
        which=best if k%4<2 else 0
        preserved=vec(obs(best)+4,15)
        m.reg_write(AX,ref(which))
        fp();go(0x20072f60)
        assert not get(pool+0x34) and not get(pool+0x38)
        assert get(ref(best)+0x3c)==rows[best-1][7] and get(actor+0x34)==expected[3]
        if which:
            assert not get(obs(best)) and vec(obs(best)+4,15)==preserved
            if pref==best:assert get(actor+0x10f8)==0
        total.update(retire_target=int(bool(which)),retire_observer=int(not which))
def sha(data):return hashlib.sha256(data).hexdigest()
summary=dict(game=sha(game),engine=sha(image),counts=total,parameters=params,inputs='controlled map and registry metadata',
    samples=samples,transcript=sha(json.dumps(records,separators=(',',':')).encode()),vectors=dict(bytes=len(data),sha256=sha(data)))
print(dict(total),summary['vectors'])
for key,blob in [('rank.bin',data),('RANK.json',(json.dumps(summary,indent=1)+'\n').encode())]:
    dest=w/key
    if not dest.exists():dest.write_bytes(blob)
    assert dest.read_bytes()==blob
