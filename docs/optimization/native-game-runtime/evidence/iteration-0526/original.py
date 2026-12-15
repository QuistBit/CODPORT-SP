from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0517/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('\nmethods={}')[0])
w=Path('build/native-game-runtime/iteration-0526')

import math,collections
from unicorn.x86_const import UC_X86_REG_EBX as BX
from unicorn.x86_const import UC_X86_REG_EDX as DX
def num(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def fl(x):return struct.unpack('<f',struct.pack('<I',x))[0]
def signed(n):return struct.unpack('<i',struct.pack('<I',n))[0]
def bits(x):return x&0xffffffff
def ent(i):return 0x2012fa80+712*i
def sent(i):return pool+i*96
def remember(i):return actor+0x7f8+i*64
def tag(a):return rd(a,40).split(b'\0')[0].decode('ascii')
actor=heap+0x220000
pool=actor+0x3000
var=actor+0x5000
body=ent(144)
assert tag(get(0x200892a0))=='ignoreme' and vec(0x200892a4,4)==[48,0,0,0]
assert tag(get(0x200891f8))=='getclosestenemysqdist' and get(0x200891fc)==0x200745f0
assert get(0x200e993c)==0x469b20 and get(0x200e997c)==0x46a580 and get(0x200e9980)==0x46a5a0
assert tag(0x200967a0)=='notarget' and get(0x2001811e)==0x200967a0
def clearvm(n=0,val=0,kind=0):
    m.reg_write(UC_X86_REG_FPCW,0x27f)
    m.reg_write(UC_X86_REG_FPTAG,0xffff)
    m.reg_write(UC_X86_REG_MXCSR,0x1f80)
    put(0xa6cf90,var);put(0xa6cef8,n);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0);put(0xa68e68,var+0x1000)
    put(var,val,kind,0xdeadbeef,0x77)
    trace.clear();errors.clear();written.clear();walk.clear();state.clear()
def stop(tag):
    errors.append(tag);m.reg_write(PC,end);m.emu_stop()
clearString=get(0x200e9a90)
def see(uc,pc,length,data):
    if pc in (0x469b20,0x463040,0x52e218,0x46a580,0x46a5a0,0x20073d90,0x20073dd0,
              0x2004d9d0,0x20072f60,0x20072e90,0x2004fd10):trace.append('%X'%pc)
    if pc==0x20040e90:stop('no Sentient')
    if pc==0x46aa90:stop('receiver')
    if pc==0x462ec0:stop('non integer')
    if pc==0x20046090:ret(0)
    if pc==clearString:ret(0)
    if pc==0x20016bf0:ret(1)
    if pc==0x2004ad70:ret(heap+0x1000)
    if pc==0x200175e6:state.append('feedback');stop('feedback')
    if pc in (0x20073da0,0x20073e00):
        a=m.reg_read(AX if pc==0x20073da0 else DX)
        walk.append((a-pool-4)//96)
    if pc in (0x200746ad,0x200746bb,0x200746c4,0x200746cb,0x2007471a):
        state.append(pc)
def changes(uc,access,addr,size,value,data):
    if pool<=addr<pool+96*36:written.append([addr-pool,size,value&0xffffffff])
trace=[];errors=[];written=[];walk=[];state=[]
m.hook_add(UC_HOOK_CODE,see)
m.hook_add(UC_HOOK_MEM_WRITE,changes,begin=pool,end=pool+96*36-1)
def field(n,getter):
    m.reg_write(AX,0x4008);m.reg_write(CX,n)
    go(0x20041a50 if getter else 0x20041750)
def setentity(index,slot,team,stamp=51):
    s=sent(index);e=ent(slot)
    m.mem_write(e,bytes(712));m.mem_write(s,bytes(96))
    put(s,e,team);put(s+92,bits(stamp));put(e+0x10c,s);put(e+0x1d8,100)
def reset():
    m.mem_write(actor,bytes(0x2000));m.mem_write(pool,bytes(36*96))
    put(0x202db238,pool);put(0x202db258,17050);put(0x20125608,0xffffffff);put(0x200ea5c8,0)
    for i in range(36):put(sent(i)+92,0xffffffff)
    setentity(0,144,1);setentity(1,0,2);setentity(2,145,2)
    put(actor,body,pool);put(body+0x108,actor);put(ent(0)+0x104,heap+0x230000)

def native_fields():
    records=[]
    # Actor, completed player layout, Sentient-only. No AI or player pointer is required by 4008.
    operands=[(5,bits(x)) for x in (0,1,-1,2,-13,0x7fffffff,-0x80000000,16777217,0)]+[
        (4,num(x)) for x in (0.0,-0.0,1.875,-1.875,0.999,-0.75,65535.75,-2147483648,2147483520)]+[(0,0)]
    for slot,i in [(144,0),(0,1),(145,2)]:
        reset()
        for k,x in operands:
            p=sent(i)+0x30;old=get(p)
            a=rd(actor,0x1400);e=rd(ent(slot),712);snap=rd(pool,36*96)
            clearvm(1,x,k);field(slot,False)
            y=x if k==5 else bits(int(fl(x))) if k==4 else old
            assert trace[:2]==['469B20','463040'] and ('52E218'in trace)==(k==4)
            assert errors==([] if k else ['non integer'])
            assert written==([[i*96+48,4,y]] if k else [])
            assert get(p)==y
            if k:assert vec(var,2)==[y,5]
            changed=bytearray(snap);struct.pack_into('<I',changed,i*96+48,y)
            assert bytes(changed)==rd(pool,36*96)
            clearvm();field(slot,True)
            assert trace==['46A580'] and not errors and not written and get(0xa6cfd4)==1 and vec(var+8,2)==[y,5]
            assert bytes(changed)==rd(pool,36*96) and rd(actor,0x1400)==a and rd(ent(slot),712)==e
            records.append(dict(slot=slot,index=i,kind=k,value=x,prior=signed(old),result=signed(y),changed=old!=y))
    for op in [0,1]:
        reset();clearvm(1,1,5);field(149,op)
        assert not trace and not written and errors==['no Sentient']
    reset()
    masks=[]
    for before in (0,1,2,3,0x28000,0xffffffff):
        clearvm();put(ent(0)+0x134,before)
        m.reg_write(AX,ent(0));go(0x200175b0)
        assert get(ent(0)+0x134)==before^2 and not written and errors==['feedback']
        masks.append([before,get(ent(0)+0x134)])
    return dict(cases=records,missing=2,toggle=masks)
fields=native_fields()
print('field',len(fields['cases']),collections.Counter(r['kind'] for r in fields['cases']),sum(r['changed'] for r in fields['cases']))

def observe(i,v,xyz):
    clearvm();put(0x202db258,bits(v));put(get(sent(i))+0xe0,*map(num,xyz))
    m.reg_write(SI,actor);m.reg_write(CX,sent(i));go(0x2004fd10)
    r=remember(i)
    assert not errors and not written and m.reg_read(AX)==r and get(r+24)==bits(v) and vec(r+32,3)==list(map(num,xyz))
def query(n=144):
    before=sha(rd(actor,0x1400)+rd(pool,96*36)+rd(ent(0),712*190))
    clearvm();go(0x200745f0,n)
    assert not written and before==sha(rd(actor,0x1400)+rd(pool,96*36)+rd(ent(0),712*190))
    if errors:
        assert not walk and not state and not get(0xa6cfd4) and errors==['receiver'] and not trace
        return dict(error=True)
    if not get(0xa6cfd4):
        assert not walk and not state and not trace and vec(var+8,2)==[0xdeadbeef,0x77]
        return dict(undefined=True)
    assert get(0xa6cfd4)==1 and get(var+12)==4 and walk==list(range(36))
    counts=[state.count(pc)for pc in (0x200746ad,0x200746bb,0x200746c4,0x200746cb,0x2007471a)]
    assert trace==['20073D90']+['20073DD0']*counts[0]+['46A5A0']
    return dict(result=get(var+8),visits=len(walk),observations=counts[0],flags=counts[1],ignore=counts[2],distances=counts[3],new_minima=counts[4])
def reuse():
    # Keep precisely one reusable member: all 36 physical slots start active.
    reset()
    for i in range(1,36):
        setentity(i,145+i,3)
    records=[]
    for i in (1,17,35):
        for v in (0,1,-1,125):
            put(sent(i)+4,2);put(remember(i),11)
            observe(i,v,(13,10,5));put(get(sent(i))+0xe0,*map(num,(3,4,0)))
            clearvm(1,1,5);field(145+i,False);assert get(sent(i)+48)==1
            q0=query()
            assert q0['result']==num(100000000) and q0['ignore']==(v>0)
            r=remember(i);tail=rd(r+4,60)
            clearvm();m.reg_write(DI,sent(i));go(0x20072f10)
            assert trace==['20072F60','20073D90','2004D9D0'] and not errors
            assert signed(get(sent(i)+92))<-1 and get(ent(145+i)+0x10c)==0
            assert get(r)==0 and rd(r+4,60)==tail
            none=query()
            assert none['result']==num(1e8) and not none['observations']
            clearvm();put(0x202db258,18100);go(0x20072e90)
            assert m.reg_read(AX)==sent(i) and rd(sent(i),92)==bytes(92) and get(sent(i)+92)==18100
            assert len(written)==25 and get(r)==0 and rd(r+4,60)==tail
            # Bind a different physical entity. No Observe after allocation.
            new=ent(183)
            put(sent(i),new,2);put(new+0x10c,sent(i));put(new+0xe0,*map(num,(3,4,12)))
            q=query()
            assert q['result']==num(169 if v>0 else 1e8) and q['distances']==(v>0)
            records.append(dict(row=i,stamp=v,marked=q0,retired=none,reused=q))
            put(new+0x10c,0);setentity(i,145+i,3)
    return records
retirements=reuse()
print('retirements',len(retirements))

import itertools
def measure(team,origin,targets):
    reset();put(pool+4,team)
    put(body+0xe0,*map(num,origin));m.mem_write(pool+96,bytes(96*35))
    for j in range(1,36):put(sent(j)+92,0xffffffff)
    data=[]
    for i,side,stamp,flags,ignore,position,life in targets:
        slot=0 if i==1 else 143+i
        setentity(i,slot,side,life)
        observe(i,stamp,(-99,77,13))
        put(ent(slot)+0xe0,*map(num,position));put(ent(slot)+0x134,flags)
        put(ent(slot)+0x1d8,0) # Deliberately zero health.
        if ignore:
            clearvm(1,bits(ignore),5);field(slot,False);assert get(sent(i)+48)==bits(ignore)
        data.append(dict(index=i,team=side,time=stamp,flags=flags,ignore=ignore,position=list(map(num,position)),activation=life))
    put(0x202db258,17050)
    q=query()
    if team in (1,2):
        eligible=[x for x in data if x['activation']>=0 and x['team']==3-team]
        assert q['observations']==len(eligible)
        eligible=[x for x in eligible if x['time']>0]
        assert q['flags']==len(eligible)
        eligible=[x for x in eligible if not x['flags']&2]
        assert q['ignore']==len(eligible)
        eligible=[x for x in eligible if not x['ignore']]
        assert q['distances']==len(eligible)
        def distance(z):
            dx,dy,dz=[fl(a)-fl(num(b))for a,b in zip(z['position'],origin)]
            dx=fl(num(dx))
            return (dz*dz+dy*dy)+dx*dx
        result=num(1e8);writes=0
        for x in sorted(eligible,key=lambda c:c['index']):
            v=distance(x)
            if v<fl(result):result=num(v);writes+=1
        assert q['result']==result and q['new_minima']==writes,(q,result,eligible)
    else:assert q==dict(undefined=True)
    return dict(team=team,origin=list(map(num,origin)),targets=data,**q)
rows=[measure(t,(0,0,0),[]) for t in range(5)]
for t,i,stamp,(flags,ignore) in itertools.product((1,2),(1,2,35),(-1,0,1,30000),[(0,0),(2,0),(1,0),(0,1),(3,-1),(0,-15)]):
    rows.append(measure(t,(10,0,-12),[(i,3-t,stamp,flags,ignore,(13,4,0),0)]))
for i in (1,2,17,35):
    for pos in [(0,0,0),(0,0,0.5),(9999,0,0),(10000,0,0),(10000.25,4,1),(-7,100,10),(0,32,1),(3.25,4.125,0)]:
        rows.append(measure(1,(0,0,0),[(i,2,9,0,0,pos,1)]))
for t in (1,2):
    for count in (1,2,7,31,32,35):
        rows.append(measure(t,(1,1,1),[(i,3-t,200,0,0,(160-i*4,2,9),9) for i in reversed(range(1,count+1))]))
        rows.append(measure(t,(0,0,0),[(i,3-t if i%4 else 3,i%5,2 if i%3==0 else 0,int(i%7==0),(i+1,0,7),-1 if i%11==0 else 0)for i in range(1,count+1)]))
    rows.append(measure(t,(2.25,7.5,10),[(i,3-t,200,0,0,(12,2,0),9) for i in (1,2,3)]))
reset()
extra=[]
# The early no-value return only needs a Sentient. No opponent avoids the Actor read in a player receiver.
put(sent(1)+4,3);extra.append(query(0));put(pool+4,2);put(sent(1)+4,2);extra.append(query(0))
for i in (190,2048,0xffff,0x10000):extra.append(query(i))
assert extra[0]['undefined'] and extra[1]['result']==num(1e8) and all(t['error']for t in extra[2:])
totals={k:sum(r.get(k,0) for r in rows) for k in ('visits','observations','flags','ignore','distances','new_minima')}
print('rows',len(rows),totals)
save('ORIGINAL.json',dict(game=sha(game),engine=sha(image),api=sha(api),fields=fields,
     observation_reuse=retirements,rows=rows,extra=extra,totals=totals,
     scope='Controlled argument stack, origin and roster, zero health, FPCW 027f, approved console prefix, feedback and script errors intercepted. Release side service 46090 and string reset controlled. No autonomous Think, navigation, full VM or game.'))
