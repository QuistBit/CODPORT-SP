"""Read the supplied GAME's current and published pose states in isolation."""
import hashlib,sys,json,struct
from pathlib import Path
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX as AX,UC_X86_REG_ESP as SP,UC_X86_REG_EIP as PC
w=Path('build/native-game-runtime/iteration-0500')
ev=Path('docs/optimization/native-game-runtime/evidence')
def sha(b):return hashlib.sha256(b).hexdigest()
def pinned(i,f):
    p=ev/f'iteration-{i:04d}'/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert sha(d)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return d
ref=json.loads(pinned(475,'REFERENCE.json'))
later=json.loads(pinned(477,'REFERENCE.json'))
game=Path(sys.argv[1]).read_bytes()
assert sha(game)==ref['game']==later['game']
src=pinned(420,'compiler.py').decode()
exec(src[src.index('heap,source,stack,end='):src.index('def hook(')])
exec(src[src.index('def run('):src.index('def parse(')])
exec(src[src.index('def game_symbols('):src.index('def full(')])
m=Uc(UC_ARCH_X86,UC_MODE_32)
m.mem_map(heap,0x1500000)
game_symbols()
table=vec(0x2001cf4c,25)
read,commit,clock=[table.index(pc) for pc in (0x2001ceb9,0x2001cf37,0x2001cee1)]
print('ops',read,commit,clock)
actor=heap+0x400000; other=actor+0x80000
entities=0x2012fa80
bodies=0x202dfd70
published=0x202defd4
indices=0x202de7d4
dispatch=0x2001cd70
def vm(op,*args):return run(dispatch,op,*args)
def entity(n):
    e=entities+n*712
    m.mem_write(e+6,struct.pack('<H',n))
    return e
def init():
    put(0x202db23c,actor);put(0x202db240,other)
    put(0x202dc140,0);put(0x202dc16c,0)
    for n in range(32):
        put(actor+0x122c*n+0x11ac,0xffffffff)
        put(other+0x218*n+0x154,2047)
    for n in range(64):put(bodies+32*n+4,0xffffffff)
    m.mem_write(indices,bytes([0xff])*2048)
    m.mem_write(published,bytes([0xcc])*96*24)
    put(0x202db258,17050);put(0x202db260,17000)
def live(n,slot,data):
    a=actor+slot*0x122c
    e=entity(n)
    put(a,e);put(a+0x11ac,1);put(a+0x18c,*data)
    put(e+0x108,a)
    return a+0x18c
def body(n,slot,data):
    e=entity(n)
    m.mem_write(e,b'\x0d')
    put(e+0x108,0)
    b=bodies+32*slot
    put(b,0x12340000+slot,n,*data)
    return b+8
def current(n):
    m.reg_write(AX,n)
    return run(0x2006d3e0)
def view(n):
    addr=vm(read,n)
    assert addr==published+24*(get(indices+n)&255)
    m.reg_write(AX,n)
    assert run(0x2006d440)==addr
    return addr
writes=[]
def write(u,access,a,n,value,d):
    writes.append((a,n))
m.hook_add(UC_HOOK_MEM_WRITE,write,begin=indices,end=published+96*24-1)
def transfer(keys):
    writes.clear()
    vm(commit)
    assert vm(clock)==get(0x202db258)
    expected=[]
    for slot,n in keys:
        expected.append((indices+n,1))
        expected.extend((published+24*slot+4*j,4) for j in range(6))
    assert writes==expected,(len(writes),writes[:10],expected[:10])
assert (read,commit,clock)==(17,24,19)
cases=[]
for row in ref['cases']:
    init()
    # E0477 provided actual samples, these two transfers straddle a
    # controlled change of owner. This is not a replay of the conversion.
    n=144;ai=7;bi=row['slot']
    before=row['input'];after=row['final'][2:]
    assert row['final'][1]==n and len(after)==len(before)==6
    a=live(n,ai,before)
    assert current(n)==a
    put(0x202db258,17000)
    transfer([(ai,n)])
    old=view(n)
    assert old==published+24*ai and vec(old,6)==before
    put(0x202db258,17050);put(actor+0x122c*ai+0x11ac,0xfffffff0)
    b=body(n,bi,after)
    assert current(n)==b and view(n)==old and vm(clock)==17000
    put(a,*(0xbad000+i for i in range(6)))
    assert vec(old,6)==before
    transfer([(32+bi,n)])
    new=view(n)
    assert new==published+24*(32+bi) and vec(new,6)==after==vec(b,6)
    assert vec(old,6)==before and vm(clock)==17050
    # Reuse the Actor index with a new entity. The previously returned
    # client pointer does not constitute a durable handle.
    laterdata=[0,17050,100,0,0,0]
    live(145,ai,laterdata)
    put(0x202db258,17100)
    transfer([(ai,145),(32+bi,n)])
    assert view(145)==old and vec(old,6)==laterdata
    assert view(n)==new and vec(new,6)==after and current(n)==b and vm(clock)==17100
    cases.append(dict(label=row['label'],actor=ai,body=bi,selector=32+bi,input=before,saved=row['saved'],published=after))
assert cases[0]['published']==later['cases'][0]['pose']
# Full actor and body arrays, including a hole in both, last-slot checks.
def batch(skipa,skipb):
    init()
    expected=[];cells={}
    for i in range(96):
        if i in (skipa,skipb):continue
        n=200+i
        cells[n]=[i&1,17000+i,500,0x40000000+i,0,0]
        address=live(n,i,cells[n]) if i<32 else body(n,i-32,cells[n])
        assert current(n)==address
        expected.append((i,n))
    transfer(expected)
    for i,n in expected:
        assert view(n)==published+24*i and vec(view(n),6)==cells[n]
    for i in (skipa,skipb):
        if i<0:continue
        assert get(indices+200+i)&255==255 and vec(published+24*i,6)==[0xcccccccc]*6
    return dict(copies=len(expected),selector_bytes=len(expected),pose_bytes=len(expected)*24)
work=[batch(-1,-1),batch(0,32),batch(13,79)]
# Counterexample to using the original lookup as a proof of ownership.
init()
body(144,0,[1]*6);body(145,63,[2]*6)
transfer([(32,144),(95,145)])
lost=view(145)
put(bodies+32*63+4,0xffffffff)
transfer([(32,144)])
assert current(145)==bodies+8 and view(145)==lost and vec(lost,6)==[2]*6
body(146,63,[3]*6)
transfer([(32,144),(95,146)])
assert view(145)==view(146)==lost and vec(lost,6)==[3]*6
# Invalid table with simultaneous mappings. The two readers need not agree.
init()
b=body(144,3,[4]*6)
a=live(144,2,[5]*6)
transfer([(2,144),(35,144)])
assert current(144)==a and view(144)==published+35*24 and vec(view(144),6)==[4]*6
print('cases',len(cases),work)
result=dict(game=sha(game),source='E0477/E0479',ops=[read,commit,clock],cases=cases,work=work,
            controls=dict(missing_current_fallback=0,stale_selector=95,reused_selector=95,conflicting_current=2,conflicting_published=35))
from unicorn.x86_const import UC_X86_REG_EDX as DX,UC_X86_REG_FPCW
image=Path(sys.argv[2]).read_bytes()
cg=Path(sys.argv[3]).read_bytes()
assert sha(image)==ref['fixed_engine'] and sha(cg)=='6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b'
m.mem_map(0x400000,len(image));m.mem_write(0x400000,image)
pe=struct.unpack_from('<I',cg,60)[0]
count,size=struct.unpack_from('<H12xH',cg,pe+6)
assert struct.unpack_from('<I',cg,pe+24+28)[0]==heap
for j in range(count):
    addr,length,start=struct.unpack_from('<III',cg,pe+24+size+40*j+12)
    assert addr+length<0x400000
    if length:m.mem_write(heap+addr,cg[start:start+length])
m.reg_write(UC_X86_REG_FPCW,0x27f)
def hook(a,f):
    m.hook_add(UC_HOOK_CODE,lambda u,p,n,d:f(p),begin=a,end=a)
services=[];calls=[];sent=[]
bridge=actor+0x100000;buf=bridge+0x100;vm_ptr=bridge+0x1000;mask=bridge+0x2000
put(vm_ptr+0x48,dispatch);put(0x13f9db8,vm_ptr);put(0x13f9db4,0)
put(0x300657e8,bridge)
def trap(pc):
    op=arg(1);services.append(op)
    if op==162:
        assert arg(2)==144
        ret(77)
    elif op==223:
        assert arg(2)==144
        # Original ENGINE dispatcher accepts a pointer to the argument array.
        put(bridge+0x40,op,arg(2))
        put(m.reg_read(SP)+4,bridge+0x40)
        m.reg_write(PC,0x401a50)
    elif op==174:
        assert arg(2)==77 and rd(arg(3),11)==b'tag_origin\0'
        ret(1)
    elif op==159:
        assert arg(2)==77 and arg(3)==mask and arg(4)==1
        ret(claim)
    elif op==158:
        assert arg(2)==77
        ret(buf)
    else:raise ValueError(op)
def game_call(pc):
    if get(0x13f9db4)==vm_ptr:calls.append(arg(1))
def send(pc):
    sent.append(1)
    ret()
hook(bridge,trap);hook(dispatch,game_call);hook(0x44d960,send)
m.ctl_flush_tb()
kinds=[10+i for i,v in enumerate(vec(0x30016514,6)) if v==0x30016507]
print('kinds',kinds)
def render(cells,now,allowed=1,kind=13):
    global claim
    init()
    claim=allowed
    p=live(144,3,cells) if kind==11 else body(144,3,cells)
    e=entity(144)
    a=published+(3 if kind==11 else 35)*24
    calls.clear();sent.clear();services.clear()
    run(0x44da50)
    assert calls==[24] and sent==[1] and not get(0x13f9db4),(calls,sent,hex(get(0x13f9db4)),hex(get(0x44da50)),hex(get(vm_ptr+0x48)))
    assert vec(a,6)==cells
    put(0x3011e0a4,now)
    put(buf+32,*([0xa5a5a5a5]*8))
    m.mem_write(e,bytes([kind]))
    m.reg_write(AX,e);m.reg_write(DX,mask)
    run(0x300164e0)
    assert vec(p,6)==cells and not get(0x13f9db4)
    assert calls==[24,17] and services[:2]==[162,223]
    assert services[2:] in ([],[174,159],[174,159,158])
    if not allowed or services[-1]!=158:assert vec(buf+32,8)==[0xa5a5a5a5]*8
    return dict(time=now,kind=kind,cells=cells,after=vec(a,6),calls=list(calls),services=list(services),output=vec(buf+32,8))

assert kinds==[11,13] and get(0x30059df4)==0x3c0efa35
support=json.loads(pinned(472,'REFERENCE.json'))
assert support['game']==sha(game)
samples=[]
def add(label,cells,now,kind):
    a=render(cells,now,1,kind)
    a.update(label=label)
    samples.append(a)
for c in cases:
    for now in [17050,17051]:
        add('body/'+c['label'],c['published'],now,13)
for i,c in enumerate(support['cases']):
    cells=c['after']['cells']
    add('actor/'+str(i),cells,17050,11)
slope=support['cases'][0]['after']['cells']
for now in (17000,17025,17050,17250,17499,17500,17501):
    add('support',slope,now,13)
ordinary=[0,17000,500,*slope[3:]]
for now in (17000,17025,17050,17250,17499,17500,17501):
    add('ordinary',ordinary,now,11)
    add('exit',[0,17000,2**32-500,*slope[3:]],now,13)
add('inactive',[0]*6,17050,13)
add('disabled_no_start',[1,0,500,*slope[3:]],17050,13)
denied=[render(v,17050,0) for v in (slope,ordinary)]
assert all(x['services']==[162,223,174,159] for x in denied)
# Same published row across two evaluations. The clock moves between them.
first=render(slope,17050)
put(0x3011e0a4,17075)
m.reg_write(AX,entity(144));m.reg_write(DX,mask)
run(0x300164e0)
second=vec(buf+32,8)
assert first['output']!=second and calls==[24,17,17] and vec(published+35*24,6)==slope
assert vec(bodies+3*32+8,6)==slope and vm(clock)==17050
pair=dict(first=first,later=second,later_time=17075,calls=calls.copy())
print('samples',len(samples),'selected',sum(x['services'][-1]==158 for x in samples),
      'mutations',sum(x['cells']!=x['after'] for x in samples),'pair',first['output'],second)
result.update(engine=sha(image),cgame=sha(cg),kinds=kinds,samples=samples,denied=denied,pair=pair)
if __name__=='verify':assert result==json.loads((w/'REFERENCE.json').read_bytes())
else:(w/'REFERENCE.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
