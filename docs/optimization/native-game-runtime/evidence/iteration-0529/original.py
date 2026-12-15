from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0526/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def native_fields()')[0])
w=Path('build/native-game-runtime/iteration-0529')


import random
from unicorn.x86_const import UC_X86_REG_ECX as CX
from unicorn import UC_HOOK_MEM_READ
addresses={}
for i in range(0x20089540,0x200898e0,8):
    a=get(i)
    if a and 0x20000000<=a<0x200cc000:
        name=rd(a,40).split(b'\0')[0].lower()
        if name in (b'getmotionangle',b'approxpathdist'):addresses[name.decode()]=[i,get(i+4)]
assert addresses['getmotionangle'][1]==0x20068f40 and addresses['approxpathdist'][1]==0x20068200
constants=[fl(get(k))for k in (0x2009a1b0,0x2009a1b8,0x2009a1bc,0x2009a298,0x2009a29c)]
pi=struct.unpack('<d',rd(0x2009a288,8))[0]
assert constants==[180.,1.,0.,360.,-180.]and pi==fl(num(math.pi))and struct.unpack('<d',rd(0x2009a290,8))[0]==180.
calls=[];reads=[]
def visit(uc,pc,length,data):
    if pc in (0x20063010,0x2000e6f0,0x20010680,0x2008452a,0x46a5a0):
        calls.append('%X'%pc)
def read(uc,access,addr,size,value,data):
    if actor+0x374<=addr<actor+0x74c:
        reads.append([addr-actor-0x374,size])
    if actor+0x278<=addr<actor+0x284:reads.append([addr-actor-0x374,size])
    if addr==body+0xf0:reads.append(['yaw',size])
m.hook_add(UC_HOOK_CODE,visit)
for lo,hi in ((actor,actor+0x74c),(body+0xf0,body+0xf4)):
    m.hook_add(UC_HOOK_MEM_READ,read,begin=lo,end=hi-1)
def f(x):return fl(num(x))
def heading(x,y,yaw,div=pi):
    value=f(math.atan2(y,x)*180./div) if (x or y) else 0.
    if value<0:value=f(value+360.)
    angle=f(value-yaw)
    while angle>180:angle=f(angle-360.)
    while angle< -180:angle=f(angle+360.)
    return angle
def native(kind,narg=0,cw=0x27f):
    clearvm(narg,5,5)
    m.reg_write(UC_X86_REG_FPCW,cw)
    calls.clear();reads.clear()
    go(addresses[kind][1],144)
    out=get(0xa6cf90)
    assert out==var+8*(1-narg) and not get(0xa6cef8) and get(0xa6cfd4)==1
    assert not errors and get(out+4)==4 and trace==['46A5A0']
    return get(out),list(calls),list(reads)
def run_motion(sample):
    count,direction,velocity,yaw,extra=sample
    x,y=map(f,direction)
    a,b,c=map(f,velocity);yaw=f(yaw)
    reset()
    put(actor+0x6f4,count&65535)
    put(actor+0x70c,num(x),num(y))
    put(actor+0x278,*map(num,(a,b,c)))
    put(body+0xf0,num(yaw))
    active=count>0 or a*a+b*b+c*c>1.
    if count<=0:x,y=a,b
    expected=num(heading(x,y,yaw)) if active else 0
    alternate=num(heading(x,y,yaw,math.pi))if active else 0
    result,order,seen=native('getmotionangle',extra)
    expect=['2000E6F0']+['2008452A']*int(bool(x or y))+['20010680']if active else []
    assert order==expect+['46A5A0'],(sample,order)
    assert result==expected,(sample,hex(expected),hex(result),fl(result),seen)
    return dict(count=count,xy=list(map(num,direction)),v=list(map(num,velocity)),yaw=num(yaw),args=extra,
        result=result,pi64=alternate,order=order,read=seen)
rng=random.Random(1440346)
angles=[]
for v in [(0,0,0),(1,0,0),(-1,0,0),(0,0,1.0001),(0,0,1),(0,0,-1.001),
          (1,1e-4,0),(1,1e-8,0),(1,1e-6,0),(-0.,-2.,0),(3,4,0),(-5,6,0),(-1.,-0.,0),(7,-11,2)]:
    for count in (-1,0,1,32):
        for yaw in (-180.,0.,180.,359.875):
            angles.append((count,(-4.,2.)if count<32 else (0.,0.),v,yaw,len(angles)%2))
for k in range(128):
    angles.append((k%3,[rng.uniform(-1,1)for _ in range(2)],[rng.uniform(-100,100)for _ in range(3)],rng.uniform(-360,360),k%2))
motion=[run_motion(s) for s in angles]
print('angle',len(motion),'pi',sum(t['result']!=t['pi64'] for t in motion))
def route(count,lower,upper,full,base,remain,tail,lengths,extra):
    reset()
    block=actor+0x374
    def short(off,x):m.mem_write(block+off,struct.pack('<h',x))
    short(0x380,count);short(0x382,full);short(0x386,lower);short(0x388,upper)
    for k,x in enumerate(lengths):put(block+k*28+20,num(x))
    for k,x in ((0x3ac,base),(0x3b4,remain),(0x3c4,tail)):put(block+k,num(x))
    result,order,seen=native('approxpathdist',extra)
    expect=[(0x380,2)]
    parts=[]
    if count!=0:
        expect.extend([(0x388,2),(0x3b4,4),(0x386,2),(0x3ac,4)])
        parts=[remain,base]
        if upper!=lower:
            j=upper-1
            if j==count-2:
                parts.append(tail);expect.append((0x3c4,4));j-=1
            for k in range(j,lower-1,-1):parts.append(lengths[k]);expect.append((k*28+20,4))
    total=single=0.
    for x in parts:
        total+=f(x);single=f(single+f(x))
    assert order==['20063010','46A5A0'] and seen==[list(t)for t in expect],(seen,expect)
    assert result==num(total),(count,lower,upper,fl(result),num(total),seen)
    return dict(count=count,lower=lower,upper=upper,full=full,base=num(base),remain=num(remain),tail=num(tail),
        edges=[num(x)for x in lengths],result=result,rounded_each=num(single),read=seen,args=extra)
paths=[]
for count in (0,1,2,3,7,17,32):
    for lower in sorted({0,max(0,count//3),max(0,count-2),max(0,count-1)}):
        for upper in sorted({lower,max(0,count-1),max(lower,count-2),(lower+max(0,count-1))//2}):
            for variant in range(3):
                lengths=[(j+1)*11.25 for j in range(count)]
                if variant: lengths=[rng.uniform(1,1800)for k in range(count)]
                path=route(count,lower,upper,count if not variant else 32,10.5 if not variant else 8.505,
                    1.25 if not variant else 0.0000357,2.25 if not variant else 0.00785,lengths,variant%2)
                paths.append(path)
print('distance',len(paths),'rounded mismatch',sum(t['result']!=t['rounded_each']for t in paths))

bad=[]
for method,(_,pc) in addresses.items():
    for k in (0,187,2048,65536):
        reset();clearvm();go(pc,k)
        assert errors==['receiver']and not trace
        bad.append([method,k])
summary=dict(path=len(paths),angles=len(motion),args=sum(x['args']for x in motion+paths),errors=len(bad),
    pi64=sum(t['result']!=t['pi64']for t in motion),
    rounded=sum(t['result']!=t['rounded_each']for t in paths),
    positive=sum(t['count']>0 for t in motion),heading=sum('2000E6F0'in t['order']for t in motion),
    edge_reads=sum(sum(off<0x380 for off,size in t['read'])for t in paths))
print(summary)
out=dict(game=sha(game),engine=sha(image),api=sha(api),addresses=addresses,pi=pi,scalars=constants,
     motion=motion,paths=paths,bad_receiver=bad,counts=summary,
     scope='Controlled actor allocation, physical fields, origin and yaw. Original method and imports, FPCW 027f, no AI or graph producer, receiver error stopped at 46AA90.')
(w/'ORIGINAL.json').write_bytes((json.dumps(out,separators=(',',':'))+'\n').encode())
