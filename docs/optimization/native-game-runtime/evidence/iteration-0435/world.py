"""Observe the supplied x86 routines with controlled inputs. Keep all coordinates private."""
from pathlib import Path
import sys,struct,json,hashlib,math
from unicorn.x86_const import UC_X86_REG_ESI as SI
base=Path('docs/optimization/native-game-runtime/evidence/iteration-0433')
w=Path('build/native-game-runtime/iteration-0435')
fixture=(base/'original.py').read_text(encoding="utf-8-sig").split("\ngeometry()\n")[0]
src=(base/'link.py').read_text(encoding="utf-8-sig").split('body=r"""')[1]
prefix=src.split('m.reg_write(AX,ent)')[0]
prefix=prefix.replace("b'TAG_player'","labels[target]").replace("label in (b'tag_player',b'unknown_tag')","label==labels[target]").replace('203','201+target').replace("label==b'tag_player'","label==labels[target]")
suffix=src.split('m.reg_write(AX,ent)')[1].split('if ok:')[0]
inputs=sys.argv[:3]
binary=bytearray()
stats=[]
def trial(implicit,record,target):
    sys.argv=inputs+['joined']
    scope=dict(implicit=implicit,record=record,target=target,kind='tag' if target else 'root',
               binary=binary,stats=stats,math=math)
    exec(fixture,scope)
    exec(prefix,scope)
    exec(setup,scope)
    try:exec("m.reg_write(AX,ent)"+suffix,scope)
    except Exception:
        print(implicit,record,target,scope['calls'],scope['allocated'],scope['steps']);raise
    exec(body,scope)
setup=r"""
def floats(addr,values):
    m.mem_write(addr,struct.pack('<%df'%len(values),*values))
def read(addr,n=3):
    vals=struct.unpack('<%df'%n,m.mem_read(addr,4*n))
    assert all(map(math.isfinite,vals))
    return vals
def pack(*vs):
    for v in vs:binary.extend(struct.pack('<%df'%len(v),*v))
client=0x72000000
m.mem_map(client,0x8000)
published=[];retired=[]
def monitor(cpu,ip,n,_):
    sp=reg(SP)
    if ip==ns['DISPATCH']:
        args=get(sp+4)
        if get(args)==66:
            assert get(args+4)==child
            published.append(1)
            ret()
    elif ip==0x70016200:
        assert get(sp+4)==link+8 and not get(child+0x294)
        retired.append(1)
        put(link+8,0);ret()
    else:
        assert get(sp+4)==link and get(sp+8)==112 and not get(child+0x294)
        retired.append(2);ret()
put(0x200e9a90,0x70016200);put(0x200e9acc,0x70016300)
for k in (ns['DISPATCH'],0x70016200,0x70016300):
    m.hook_add(UC_HOOK_CODE,monitor,begin=k,end=k)
identity=(1,0,0,0,1,0,0,0,1,0,0,0)
assert read(0x2009a1bc,1)==(0,)
initial=(-12.25,44.5,83,17,-112,132.5)
offset=(5.25,-8.5,11.75,-13.5,69,-37)
parents=[(17.5,12.25,-61.75,23,-34,11),(42.5,-17,58,-32,145,28),
         (42.5,-17,58,-32,145,28),(-10,5,17,51.25,350.75,-139.5)]
floats(vectors,offset);floats(ent+0xe0,parents[0]);floats(child+0xe0,initial)
floats(aux,identity+(1,2,-3,9,-12,37))
height=(60,39.5,39.5,0)
coeff=(0.25,0.5,-0.75)
floats(client+0x74bc,(187,350,-88))
floats(client+0x74c8,coeff)
floats(client+0x364,(10,20,30))
put(client+0xe4,100)
"""
body=r"""
assert get(link)==ent and get(link+12)==(target if target else 0xffffffff)
local=read(link+16,12);inverse=read(link+64,12)
if not record:assert not any(inverse)
assert allocated==[112]
cases=[];last=None
for i,parent in enumerate(parents):
    if i==2:put(stamp,get(stamp)+1)
    floats(ent+0xe0,parent)
    calls.clear()
    m.reg_write(AX,child)
    run(0x20045130,out)
    assert calls==((cold if (not i and not demand) or i==2 else warm) if target else []),calls
    basis=read(out,12)
    model=identity
    if target:
        full=read(get(p+4)+48+64*target,16)
        model=tuple(x for j,x in enumerate(full) if j%4!=3)
    current=dict(cold=124 in calls,stamp=get(stamp),parent_changed=last!=basis)
    assert (last!=basis)==(i!=2)
    last=basis
    if record:
        m.reg_write(AX,child)
        run(0x20045250,out)
    delta=read(out,12) if record else identity
    calls.clear()
    put(child+0x104,0)
    m.reg_write(SI,child)
    run(0x20045670)
    assert calls==(warm if target else [])+[66],calls
    normal=read(child+0xe0,6)
    assert normal[:3]==read(child+0x20) and normal[3:]==read(child+0x44)
    assert get(child+0x14)==get(child+0x38)==1
    put(child+0x104,client)
    floats(child+0xe0,initial)
    put(child+0x38,9)
    floats(client+0xc0,[height[i]])
    prev=read(client+0x74bc);accum=read(client+0x364)
    calls.clear()
    m.reg_write(SI,child)
    put(stack,end)
    m.reg_write(SP,stack)
    m.emu_start(0x20012acc,0x20012b4c,count=500000)
    assert reg(IP)==0x20012b4c and calls==(warm if target else [])+[66],calls
    position=read(child+0xe0)
    assert position==read(client+0x14)==read(child+0x20)
    assert read(child+0xec)==initial[3:] and get(child+0x38)==9
    angles=read(client+0x74bc);final=read(client+0x364)
    assert angles==normal[3:] and read(link+16,12)==local and read(link+64,12)==inverse
    if i==2:assert prev==angles and final==accum
    if i==3:assert position==normal[:3]
    current['position_adjusted']=position!=normal[:3]
    current['angle_accumulator_changed']=accum!=final
    cases.append(current)
    pack((target,implicit,record,i,height[i]),initial,offset,parent,model,inverse,local,basis,delta,
         normal,prev,accum,coeff,position,angles,final)
# Re-evaluate orientation only. A changed child position must not replace the translation.
floats(child+0xe0,(171,-92,90,-17,77,11))
run(0x20045280,child,1)
rot=read(link+16,12)
assert local[9:]==rot[9:] and local[:9]!=rot[:9]
pack(rot)
put(child+0x104,0)
m.reg_write(SI,child)
run(0x20044d70)
assert retired==[1,2] and not get(child+0x294) and not get(ent+0x298)
assert get(child+0x29c)==(aux if record else 0)
pack(read(aux,15))
assert len(published)==8
assert walk.count(0x4766e0)==(2 if target else 0)
stats.append(dict(tag=target,implicit=implicit,record=record,observations=cases,
    parent_reads=steps.count('0x20045130'),pose_requests=steps.count('0x20045a90'),
    compositions=walk.count(0x4766e0),published=len(published),rotation_only=True,detached=True))
"""
for target in (0,2,7):
    for implicit in (0,1):
        for record in (0,1):
            trial(implicit,record,target)
sys.argv=inputs
def sha(data):return hashlib.sha256(data).hexdigest()
pins={k:sha(Path(v).read_bytes()) for k,v in zip(('game','engine'),inputs[1:])}
receipt=dict(**pins,private_bytes=len(binary),private_sha256=sha(binary),runs=stats)
(w/'samples.bin').write_bytes(binary)
(w/'WORLD.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
print(len(stats),len(binary),{k:sum(r[k] for r in stats) for k in ('parent_reads','pose_requests','compositions','published')})
