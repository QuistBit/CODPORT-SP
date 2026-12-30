"""Follow the same GAME record across useAnimTree on two valid nonempty definitions."""
from pathlib import Path
import json,hashlib
ev=Path('docs/optimization/native-game-runtime/evidence')
out=Path('build/native-game-runtime/iteration-0458')
prev=(ev/'iteration-0457/original.py').read_text(encoding='utf-8-sig')
exec(prev.split('stats=[];buf=bytearray()')[0])
setup=source.split('for off,ip in ((0x1c8')[0]
experiment=r"""
if warm:
    turn()
    assert events==[111,66] and word(rec+80)==1
held=rawat(rec,104)
old=t
first=server_id()
assert first==client_id() and mask(first)==3 and tree(first)==old
assert node(4) and word(strings+8*42)==1
# Nonempty replacement, changed definition and a different constant root track at leaf 4.
olddef=definition
setdef(6)
m.mem_write(definition+8,rawat(olddef+8,40))
put(definition+16,3,3<<16)
assert word(definition+8)==2 and word(definition+16)==3 and word(definition+22)==3
put(definition+8+5*8,1<<16,0x70003000+3*128)
a=0x70004000
m.mem_write(a,rawat(0x70003000+4*128,128))
put(a+4,a+32)
put(a+32+24,a+64)
put(a+32+20,a+76)
put(a+64,a+104,0)
floats(a+104,[13.,-2.,7.,1.])
put(definition+8+4*8,1<<16,a)
assert [word(definition+10+8*i) for i in range(6)]==[0,0,0,1,1,1]
put(0x8d84c8+4*(128+21),definition)
execute("replace",bind,[145,95,89,94,92])
t=field();second=server_id()
assert t!=old and get(t)==definition and get(old)==olddef
assert client_id()==first and mask(first)==1 and mask(second)==2 and get(owned+4)==old
assert tree(second)==t and not node(4)
assert get(ent+0x29c)==rec and held==rawat(rec,104)
assert word(strings+8*42)==1
if active:
    # Drive a nonempty leaf through the same ENGINE dispatch with a standalone
    # native weight command, without another GAME record constructor.
    p=0x70018000
    put(p,109,t,4,0x3f800000,0x3e4ccccd,0x3f800000,0,1)
    invoke(0x44a2f0,p)
    assert node(4)
    floats(addr(4)+40,[.625,.5])
    assert held==rawat(rec,104)
# Observe just before GAME crosses into the dispatcher.
actual=[]
def call(cpu,ip,n,_):
    s=reg(SP)
    op=get(s)
    if op in (111,134):
        assert get(s+4)==t and get(s+8)==4
        actual.append([op,get(s+8)])
    elif ip==0x2001388f:
        assert reg(BX)==get(s)==t and get(s+4)==(20<<16)+4
        actual.append([109,get(s+4)])
for ip in (0x200135d6,0x2001386a,0x2001388f):
    m.hook_add(UC_HOOK_CODE,call,begin=ip,end=ip)
note=0
first_tick=len(ticks)
turn()

assert events==([111,66] if not warm else [111,134,66] if active else [111,134,109,66])
assert get(ent+0x29c)==rec and tree(first)==old and server_id()==second
assert get(rec+80)==1 and bool(get(rec+72))==(active or not warm)
assert bool(node(4))==(active or warm)
publish('replace transfer',[105,90])
assert mask(first)==0 and not tree(first) and client_id()==second and mask(second)==3
assert not word(strings+8*42) and get(ent+0x29c)==rec
if not warm:
    turn()
    assert events==([111,134,66] if active else [111,134,109,66])

if active:
    floats(addr(4)+40,[1.,.625])
    turn()

    assert events==[111,134,109,66]
assert not get(rec+72) and get(ent+0x29c)==rec and node(4)
endstate=state(4)
assert all(x==((0.,1.,13.,7.,1.) if active else (0.,1.,0.,0.,0.)) for x in samples[int(warm):])
assert endstate[0]==0 and endstate[1]==65535 and endstate[7]==1 and endstate[9]==1
assert actual[-1]==[109,(20<<16)+4]
assert (not warm or samples[0]==(0.,1.,4.,-1.,2.))
turn()
assert not get(ent+0x29c) and events==['free',66]
stats.append(dict(warm=warm,active=active,ops=actual,ticks=ticks[first_tick:],
                  publication=publications[first_tick:],track=samples[-1],slot=node(4)!=0,terminal=endstate))
"""
stats=[]
for warm in (True,False):
    for active in (False,True):
        scope=dict(case=cases[0],implicit=0,mode='root',stats=stats,SI=SI,
                   err=err,mul=mul,frame=frame,inv=inv,warm=warm,active=active)
        exec(loader,scope)
        exec(setup,scope)
        exec(experiment,scope)
sha=lambda b:hashlib.sha256(b).hexdigest()
result=dict(game=sha(Path(sys.argv[1]).read_bytes()),engine=sha(Path(sys.argv[2]).read_bytes()),cases=stats)
(out/'ORIGINAL.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print('PASS',len(stats),[x['terminal'] for x in stats])
