from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0521/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def trace(')[0])
w=Path('build/native-game-runtime/iteration-0534')

from unicorn.x86_const import UC_X86_REG_EDX as DX
from collections import Counter
import math
strings=get(0x8d8bf8)
def us(a):return struct.unpack('<H',rd(a,2))[0]
def textat(a):return rd(a,60).split(b'\0')[0].decode('ascii')
def intern(value):
    raw=value.encode()+b'\0'
    fp();m.mem_write(point,raw);go(0x45cfa0,point,0,len(raw),6)
    key=m.reg_read(AX)&0xffff
    assert key and textat(strings+key*8+4)==value
    return key
def bits(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def fl(x):return struct.unpack('<f',struct.pack('<I',x))[0]

from unicorn.x86_const import UC_X86_REG_EBP as BP
spawn=ent(144)
player=ent(0)
body=ent(17)
new=ent(145)
client=heap+0x20000
sentient=heap+0x30000
sourceType=intern('actor_spawner')
viewerType=intern('player')
target=intern('alpha')
assert textat(get(0x2008a8e8))=='dospawn' and get(0x2008a8ec)==0x20031a40
assert textat(get(0x2008a8f0))=='stalingradspawn' and get(0x2008a8f4)==0x20031b30
assert [get(a)for a in (0x200e9950,0x200e9974,0x200e998c,0x200e9a98)]==[0x469eb0,0x46a550,0x46a630,0x468640]
assert [fl(q) for q in vec(0x200a5b7c,6)]==[-15,-15,0,15,15,72]
assert rd(0x200a5b7c,24)==rd(0x20089d78,24)
assert rd(0x4609a9,3)==b'\x83\xf8\x01'
def init(now=5000,previous=0,count=1,argc=0,kind=1,raw=0,disable=0,initial=0,pm=0,hp=100,fog=1e7,origin=(103,62,12),eye=(14,48,66)):
    for t,s in ((spawn,712),(player,712),(body,712),(new,712),(client,0x1000),(sentient,0x100)):
        m.mem_write(t,bytes(s))
    for obj,slot in ((spawn,144),(body,17),(player,0),(new,145)):
        w16(obj+6,slot);put(obj+0x118,1)
    w16(spawn,12);w16(spawn+0x12e,sourceType);w16(spawn+0x182,target)
    put(spawn+0x178,previous);put(spawn+0x1f8,count&0xffffffff);put(spawn+0xe0,*binary(origin))
    put(0x202db258,now);put(0x202db22c,146);put(0x20297bcc,disable);put(0x202dc138,initial)
    put(0x202dc11c,bits(fog))
    w16(0x202e0602,viewerType);w16(player+0x12e,viewerType);put(player+0x104,client,0,sentient);put(sentient,player)
    put(client+4,pm&0xffffffff);put(client+0xc0,bits(60))
    put(player+0xe0,*binary((eye[0],eye[1],eye[2]-60)))
    put(body+0x108,heap+0x33000);put(body+0x1d8,hp&0xffffffff)
    put(0xa6cf90,var);put(0xa6cef8,argc);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0);put(0xa68e68,var+0x1000)
    if kind==1:raw=target
    elif kind==3:
        put(point-4,2);put(point,*binary(raw));raw=point
    put(var-16,9,5,4,5,raw&0xffffffff,kind,0,0)
    fp()

from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from itertools import product
assert get(0x200e99e0)==0x469380
assert get(0x2008a8ec)==0x20031a40 and get(0x2008a8f4)==0x20031b30
def signed(v):return (v^0x80000000)-0x80000000
def stop(status):
    rec['decision']=status
    m.reg_write(PC,end);m.emu_stop()
def signal(s):rec['order'].append(s)
def observe(cpu,pc,n,d):
    if pc in (0x46aa90,0x46a960,0x463267):
        stop({0x46aa90:'class',0x46a960:'not-spawner',0x463267:'getter'}[pc])
    elif pc==0x2004ad70:return ret(heap+0x200)
    elif pc==0x46a550:signal('argc')
    elif pc==0x469eb0:signal('getter')
    elif pc==0x2006ad50:
        assert arg(1)==spawn and arg(3)==rec['forced']
        signal('factory')
        key=arg(2)&65535
        rec['target']=textat(strings+key*8+4)if key else None
        assert (rec['argc']==1)==bool(key)
    elif pc==0x2001e640:
        assert arg(1)==0x2008c650;signal('disable');return ret()
    elif pc==0x2001d010:
        signal({0x2008c614:'occupied',0x2008c5d8:'visible'}[arg(1)]);return ret()
    elif pc==service:
        if arg(1)==68:
            assert arg(5)==2048 and arg(6)==0x200c000
            signal('area')
            rec['bounds']=vec(arg(2),3)+vec(arg(3),3)
            assert rec['bounds']==binary([x+v for x,v in zip(rec['origin'],[-15,-15,0])])+binary([x+v for x,v in zip(rec['origin'],[15,15,72])])
            put(arg(4),*rec['members']);return ret(len(rec['members']))
        assert arg(1)==52 and not arg(4) and not arg(5)
        assert [arg(i)for i in [7,8,9]]==[0,144,1]
        assert vec(arg(3),3)==rec['eye']
        i=len(rec['probes'])
        assert i<11
        rec['probes'].append(vec(arg(6),3))
        signal('probe');put(arg(2),int(i!=rec['clear']));return ret()
    elif pc==0x20013fb0:
        slot=(cpu.reg_read(CX)-ent(0))//712
        rec['visited'].append(slot)
    elif pc==0x20045c70:
        signal('player')
        assert not cpu.reg_read(AX)and cpu.reg_read(DX)==0x12e and (cpu.reg_read(BX)&65535)==viewerType
    elif pc==0x200732f0:
        assert cpu.reg_read(AX)==sentient
        signal('eye')
    elif pc==0x2006ac50:
        signal('range')
        assert cpu.reg_read(DI)==spawn+0xe0 and [arg(1),arg(2)]==[0,144]
        rec['eye']=vec(cpu.reg_read(BX),3)
        assert rec['eye']==binary(rec['viewer'])
    elif pc==0x20045fa0:
        signal('allocate');stop('allocation-entry')
    elif pc==0x46a630:
        assert arg(1)==145 and arg(2)==0
        signal('payload'if not rec['order'] else'result')
        return ret()
    elif pc==0x468640:
        assert [arg(i)for i in range(1,5)]==[144,0,target,1]
        signal('notify');assert get(spawn+0x178)==0
        assert signed(get(spawn+0x1f8))==rec['before']
        put(spawn+0x1f8,rec['after_notify']&0xffffffff);put(0x202db258,rec['now'])
        return ret()
def access(cpu,kind,addr,size,value,data):
    if addr==spawn+0x1f8:
        signal('decrement' if m.reg_read(PC)==0x2006b00c else 'read-count')
    elif addr==spawn+0x178:
        signal('time' if m.reg_read(PC)in(0x20031b15,0x20031c05) else 'read-time')
    elif addr==0x202dc138:signal('initial')
for addr in (0x46aa90,0x46a960,0x463267,0x2004ad70,0x46a550,0x469eb0,0x2006ad50,0x2001e640,0x2001d010,
             service,0x20013fb0,0x20045c70,0x200732f0,0x2006ac50,0x20045fa0,0x46a630,0x468640):
    m.hook_add(UC_HOOK_CODE,observe,begin=addr,end=addr)
for addr in (spawn+0x1f8,spawn+0x178,0x202dc138):
    m.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,access,begin=addr,end=addr+3)
rows=[]
def sample(forced=0,now=5000,previous=0,count=1,argc=0,kind=1,raw=0,disable=0,initial=0,
           members=(),pm=0,hp=100,fog=1e7,origin=(103,62,12),eye=(14,48,66),clear=0,bad=0):
    global rec
    rec=dict(forced=forced,now=now,previous=previous,count=count,argc=argc,kind=kind,raw=raw,disable=disable,initial=initial,
        members=list(members),pm=pm,hp=hp,fog=bits(fog),origin=list(origin),viewer=list(eye),clear=clear,bad=bad,
        order=[],probes=[],visited=[])
    init(now,previous,count,argc,kind,raw,disable,initial,pm,hp,fog,origin,eye)
    if bad==1:w16(spawn,1)
    if kind==1 and raw:put(var,intern(''if raw==1 else'Alt_Name'),1)
    pc=0x20031b30 if forced else 0x20031a40
    run(pc,144|(0x10000 if bad==2 else 0))
    assert get(spawn+0x178)==previous and signed(get(spawn+0x1f8))==count
    rec.setdefault('decision','undefined')
    order=[];expect='undefined';visited=[];probes=0
    if bad:expect='class'if bad==2 else'not-spawner'
    else:
        order=['read-time']
        if previous<now:
            order+=['argc']+['getter']*(argc==1)
            if argc==1 and kind not in (1,3,4,5):expect='getter'
            else:
                order+=['factory']
                if disable:order+=['disable']
                else:
                    order+=['read-count']
                    if count:
                        may=True
                        if not forced:
                            order+=['area']
                            for slot in members:
                                visited.append(slot)
                                if (not slot and pm<4)or (slot==17 and hp>0):
                                    order+=['occupied'];may=False;break
                            if may:
                                order+=['initial']
                                if not initial:
                                    order+=['player','eye','range']
                                    if sum((a-b)**2 for a,b in zip(origin,eye))*fl(get(0x2009a300))<=fl(bits(fog)):
                                        probes=clear+1 if 0<=clear<11 else 11
                                        order+=['probe']*probes
                                        if 0<=clear<11:order+=['visible'];may=False
                        if may:order+=['allocate'];expect='allocation-entry'
    assert expect==rec['decision'] and order==rec['order'] and rec['visited']==visited and len(rec['probes'])==probes,(rec,order,expect)
    rows.append(rec)

tails=[]
def tail(forced,before,after,now):
    global rec
    rec=dict(forced=forced,before=before,after_notify=after,now=now,order=[])
    init(count=before)
    w16(0x202e0630,target)
    sp=stack-24
    put(sp,0x20031bf8 if forced else 0x20031b08,spawn,0,forced,0,0,end,144)
    put(sp-32,0,spawn,0,0)
    m.reg_write(BP,new);m.reg_write(SP,sp-32)
    m.emu_start(0x2006afd4,end,count=400)
    assert m.reg_read(PC)==end and m.reg_read(SP)==stack+4,hex(m.reg_read(PC))
    assert rec['order']==['payload','notify','read-count']+['decrement']*(after>0)+['time','result'],rec
    rec.update(remaining=signed(get(spawn+0x1f8)),last=get(spawn+0x178))
    assert rec['remaining']==after-(after>0) and rec['last']==now
    tails.append(rec)

for forced in (0,1):
    for bad in (1,2):sample(forced,argc=1,kind=0,bad=bad,previous=5050)
    for previous,kind in product((5000,5050),(0,1,3,4,5)):
        sample(forced,previous=previous,kind=kind,argc=1,raw=[2,2,2]if kind==3 else 0)
    for count,disable,argc in product((-2147483648,-2,-1,0,1,2,2147483647),(0,1),(0,1,2)):
        sample(forced,count=count,disable=disable,argc=argc,kind=5 if argc==2 else 1,initial=1,members=(0,))
    for kind,values in ((0,[0]),(2,[1]),(1,[0,1,2]),(5,[-2147483648,-1,0,13,2147483647]),
            (4,[0.,-0.,125.5,0.000002,-2.75,13.25,3000000.,1.005]),
            (3,[[0,0,0],[1.125,3,-4.75],[-360.,2.25,70.5]])):
        for raw in values:
            sample(forced,kind=kind,argc=1,raw=bits(raw)if kind==4 else raw,initial=1)
    for kind in (0,2):
        sample(forced,kind=kind,argc=1,raw=1,disable=1)
        sample(forced,kind=kind,argc=1,raw=1,count=0)
    for before,after in [(3,3),(-1,-1),(7,0),(1,8),(3,-1),(1,1),(1,2147483647),(1,-2147483648)]:
        tail(forced,before,after,5050 if after!=before else 5000)
for i in (0,1,2):
    for pm,hp,members in product((-1,0,1,2,3,4,5),(-1,0,100),((18,0,17),(17,0),(17,), (0,))):
        sample(pm=pm,hp=hp,initial=i,members=members,clear=11)
for n in range(12):
    for o in [(103,62,12),(-90,-30,0),(300.125,-116.75,15.25)]:
        sample(origin=o,clear=n)
for distance in (0,1,100,317):
    threshold=bits(distance**2*fl(get(0x2009a300)))
    for k in (0,1,-1):
        if threshold+k<0:continue
        sample(origin=(distance,0,0),eye=(0,0,0),fog=fl(threshold+k))
counts=dict(rows=len(rows),decisions=dict(Counter(r['decision']for r in rows)),
    order=dict(Counter(op for r in rows for op in r['order'])),visited=sum(len(r['visited'])for r in rows),
    tails=len(tails),post_decrements=sum('decrement'in t['order']for t in tails))
result=dict(game=sha(game),engine=sha(image),api=sha(api),counts=counts,rows=rows,tails=tails,
    scope='Real GAME wrappers through stops, real ENGINE parameter getter and formatting. Synthetic entity cells and typed eye, area and sample replies. Success tail separately entered with an authored newborn stack; output and notification services observed at their calls. No allocation, initialization or real VM delivery claim.')
data=(json.dumps(result,separators=(',',':'))+'\n').encode()
(w/'ORIGINAL.json').write_bytes(data)
print(counts,sha(data))
print([(r['kind'],r.get('target'))for r in rows[54:75]])
