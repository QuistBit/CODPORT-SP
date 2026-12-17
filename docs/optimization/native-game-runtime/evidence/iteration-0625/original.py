"""Observe the supplied local GAME with a selected target through the full team event."""
from pathlib import Path
import json,sys,hashlib,struct
source=Path('docs/optimization/native-game-runtime/evidence/iteration-0573/original.py')
data=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(data).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files']['original.py']['sha256']
earlier=data.decode()
exec(earlier.split('def seen(')[0])
w=Path('build/native-game-runtime/iteration-0625')
from unicorn.x86_const import UC_X86_REG_ECX as CX
assert get(0x20059dbc+2*4)==0x20059cf6
assert [fl(get(p)) for p in (0x200894a0,0x20089c6c)]==[4096.,1048576.]
actor=heap+0x440000
stride=0x122c
def owner(i):return actor+(i-1 if i else 0)*stride
def trace(em,pc,sz,user):
    sp=reg(SP)
    if pc==0x2006b6b0:
        assert get(sp)==0x2006bb99 and get(sp+4)==actor
        called.append((get(sp+8)-pool)//0x60)
        delays.append(reg(SI))
    if pc==0x2006bb99:values.append(reg(AX))
    if pc==0x20056f80:curves.append((reg(DI)-pool)//0x60)
    if pc==0x2006b910:diffs.append(get(sp+0x10))
    if pc==0x20059790:
        assert vec(sp+4,4)==[observer,4,observer+0xe0,0] and reg(AX)==1<<team
        assert get(pool+0x34)==ref(old) and get(pool+0x38)==deadline
        assert get(ref(old)+0x3c)==rows[old-1][3]
        events.append([get(sp),get(actor+0x7c8)])
    if pc==0x20059a80:
        assert reg(AX)==pool
        recipients.append((reg(CX)-actor)//stride)
    if pc==0x200735d0:nearest.append((reg(DI)-pool)//0x60)
    if pc in (0x2001e640,0x20071240):raise AssertionError(hex(pc))
for pc in [0x2006b6b0,0x2006bb99,0x20056f80,0x2006b910,0x20059790,0x20059a80,0x200735d0,0x2001e640,0x20071240]:
    m.hook_add(UC_HOOK_CODE,trace,begin=pc,end=pc)
exec(earlier[earlier.index('def invoke('):earlier.index('rnd=Random(')])
def words(start,n):return list(struct.unpack('<%dI'%n,rd(start,4*n)))
def fill(t,r):m.mem_write(t,struct.pack('<%dI'%len(r),*r))
def digest(b):return hashlib.sha256(b).hexdigest()
def address(i,j):return owner(i)+0x7f8+j*64
def row(i,j):return words(address(i,j),16)
def origin(i):return words(entity(i)+0xe0,3)
def triple(x,y=0,z=0):return xyz((x,y,z))
def around(x,offset):return fl(bits(x)+offset)
boundary=[triple(0),triple(1024),triple(around(1024,1)),triple(around(1024,-1)),
    triple(0,-100,0),triple(0,0,1800)]
actors=[0,2,3,4,5,6,7,8]
total=Counter();blob=bytearray();summary=[];examples=[]
def scenarios():
    # Physical order matters, including a prior enemy after the first candidate.
    for team in (1,2):
        for old in (1,2):
            for deadline in (0,19999,20000,20001):
                for mode in range(22):
                    yield team,old,20000,deadline,mode
    for team in (1,2):
        for old in (1,2):
            for mode in (0,1,7,9,10,14):
                yield team,old,0x7ffffff0,0x80000020,mode
                yield team,old,1200,2150,mode
for k,(team,old,now,deadline,mode) in enumerate(scenarios()):
    alt=3-old
    preferred=(old if mode==14 else alt if mode==15 else 0)
    threat=33+k;timer=now-5 if k%3 else plus(now,1700)
    cv=xyz([.5,800,.1,2000])
    near=bits(500);far=bits(1800);scale=bits(1.0)
    pacifist=int(mode==16);wait=100
    setup=[team,old,now,deadline,mode,threat,timer,preferred,pacifist,wait]
    m.mem_write(actor,bytes(stride*32));m.mem_write(pool,bytes(0x60*36))
    put(0x202db238,pool,actor);put(0x202db258,now)
    for (p,key,v),u in zip(params,cv):put(p,u)
    for j in range(len(actors),32):put(actor+j*stride+0x11ac,0xffffffff)
    for i in range(9,36):put(ref(i)+0x5c,0xffffffff)
    for i in range(9):
        p=entity(i);member=ref(i);a=owner(i)if i!=1 else 0
        m.mem_write(p,bytes(712));w16(p+6,0 if i==1 else 144 if not i else 143+i)
        put(p+0x108,a,member)
        put(member,p,3-team if i in (1,2) else team)
        put(member+0x2c,scale)
        if a:
            put(a,p,member);w16(a+0xee,ids[min(i,3)])
            put(meta+0x400*min(i,3)+0x3cc,near,far)
        if i>=3:put(p+0xe0,*boundary[i-3])
    observer=entity(0)
    put(pool+0x34,ref(old),deadline)
    put(actor+0x34,timer);put(actor+0x798,pacifist,wait);put(actor+0x7c8,threat)
    put(actor+0x10f8,ref(preferred) if preferred else 0)
    rows=[]
    for i in (1,2):
        same=i==old
        age={1:1,2:4999,3:5000,4:9999,5:10000,19:10000,20:10000,21:10000}.get(mode,1)
        stamp=max(now-age,1) if same else now-2
        visible=int((not same) or mode in (0,6,7,8,9,10,11,12,13,14,15,16,17,18))
        action=now-101 if same and pacifist else now-10
        ignore=int(same and mode==8)
        off=2 if same and mode in (7,9) else 0
        if not same and mode not in (6,7,8,10,11,12,13,14,15,16,17,18):off=2
        delay=plus(now,1) if same and mode in (10,11,12,13,17,18) else now
        other=[0,1,4,5,13][(mode+i)%5]+int(same)
        bias=(0 if mode not in (6,14) else 3000) if not same else (2000 if mode in (10,11,12,13,15,17,18) else 0)
        if same and mode==18:stamp=0
        seen=triple(512)
        current=triple({19:512,20:576,21:around(576,-1)}.get(mode,768)) if same else triple(512)
        last=triple({10:0,11:64,12:around(64,-1),13:around(64,1),17:640}.get(mode,100))
        words0=[0x13231300|visible,bits(float(visible)),now-1,now-90,0xffffffff,
                action,stamp,delay]+seen+[102+i,1]+last
        rows.append([off,ignore,bias,other]+current+words0)
        put(entity(i)+0xe0,*current);put(entity(i)+0x134,off)
        put(ref(i)+0x28,bias,scale,ignore);put(ref(i)+0x3c,other)
        fill(address(0,i),words0)
    if team==2 and mode in (19,21):
        # Both endpoints have a valid retained node at the same address.
        n=heap+0x880000;w16(n+32,1)
        for i in (0,old):put(ref(i)+0x54,n,1)
    stored=row(0,old)
    before=[]
    for i in range(3,9):
        r=[0x12003000+100*i+j for j in range(16)]
        r[6]=(stored[6]-1)&0xffffffff
        if i==7:r[6]=stored[6]
        if i==8:r[6]=stored[6]+1
        fill(address(i,old),r);before.append(r)
    called=[];delays=[];values=[];curves=[];diffs=[];events=[];recipients=[];nearest=[]
    invoke()
    final=get(pool+0x34)
    assert final in (0,ref(1),ref(2))
    winner=(final-pool)//0x60 if final else 0
    changing=old!=winner
    expired=deadline!=0 and signed(now)>=signed(deadline)
    emit=expired or (changing and deadline!=0)
    state=[winner,get(pool+0x38),get(actor+0x7c8),get(actor+0x34),get(ref(1)+0x3c),get(ref(2)+0x3c)]
    expected=[winner,(plus(now,1000) if winner else 0)if changing else (0 if expired else deadline),
             0 if changing else threat,plus(now,500) if team==2 and changing and signed(timer)<signed(plus(now,500)) else timer,
             rows[0][3]+int(winner==1)-int(old==1),rows[1][3]+int(winner==2)-int(old==2)]
    assert state==expected,(k,mode,state,expected)
    assert events==([[0x2006bc2e if expired else 0x2006bc68,state[2]]] if emit else []),(k,mode,events,state)
    assert recipients==([0,2,3,5,6]if emit else []),(k,mode,recipients,events)
    assert nearest==([0,old]if team==2 and mode in (19,21)else []),(k,mode,nearest)
    assert all(row(0,i)==rows[i-1][7:]for i in (1,2))
    mask=0
    for i in range(3,9):
        result=row(i,old)
        touched=emit and i-1 in recipients and signed(before[i-3][6])<signed(stored[6])
        a=list(before[i-3])
        if touched:
            a[5]=a[7]=0;a[6]=stored[6];a[8:]=stored[8:];mask|=1<<(i-3)
        assert a==result,(k,i,result,a)
        assert row(i,alt)==[0]*16
    assert len(called)==len(values)==len(delays) and len(diffs)<=len(values)
    assert len(curves)%2==0 and all(curves[i]==0 and curves[i+1]in called for i in range(0,len(curves),2))
    result=state+[mask,len(called)]+called+values+delays+[len(diffs)]+diffs+[len(nearest)]
    total.update(trials=1,calls=len(called),comparisons=len(diffs),curves=len(curves)//2,
        retained=int(not changing),changed=int(changing and winner!=0),cleared=int(not winner),
        events=len(events),expired=int(expired),on_change=int(emit and not expired),
        delivered=len(recipients),updated=mask.bit_count(),nearest=len(nearest),
        deferred=sum(delays),exact=int(deadline==now),wrap=int(bool(deadline>>31)))
    summary.append([k,setup,result,events,recipients,nearest])
    if k in (0,1,7,9,44,68,99,108,148,174,181,223):examples.append(summary[-1])
    payload=setup+sum(rows,[])+sum(boundary,[])+sum(before,[])+result
    blob+=struct.pack('<%dI'%len(payload),*payload)
result=dict(game=digest(game),engine=digest(image),counts=total,examples=examples,
    inputs='controlled currently selected Sentient, registry, bodies and observation rows',
    transcript=digest(json.dumps(summary,separators=(',',':')).encode()),vectors=dict(bytes=len(blob),sha256=digest(blob)))
print(total,result['vectors'])
for f,b in [('current.bin',blob),('CURRENT.json',(json.dumps(result,indent=2,sort_keys=True)+'\n').encode())]:
    dest=w/f
    if __name__!='verify' and not dest.exists():dest.write_bytes(b)
    assert dest.read_bytes()==b
