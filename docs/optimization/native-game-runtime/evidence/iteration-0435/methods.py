"""Separate script methods on the same controlled player allocation."""
from pathlib import Path
import sys,json
w=Path('build/native-game-runtime/iteration-0435')
exec((Path(__file__).parent/'world.py').read_text(encoding="utf-8-sig").split('for target in (0,2,7):')[0])
body2=r"""
def slot(e):
    index,remain=divmod(e-0x2012fa80,712)
    assert remain==0 and 0<=index<2048,(hex(e),index,remain)
    return index
assert slot(child)==0
put(child+0x104,client)
put(child+0x134,0x8000)
assert get(0x2008a8cc)==0x20031560 and get(0x2008a8d4)==0x20031780
assert bytes(m.mem_read(get(0x2008a8c8),7))==b'linkto\0'
assert bytes(m.mem_read(get(0x2008a8d0),13))==b'playerlinkto\0'
vec=[]
def getter(cpu,ip,n,_):
    s=reg(SP)
    code=ip-0x70016400
    if code==0x74:return ret(argc)
    k=get(s+4)
    if code==0x4c:
        assert k==1
        return ret(name)
    if code==0x60:
        assert k in (2,3)
        vec.append(k)
        floats(get(s+8),coeff if player else offset[3*(k-2):3*(k-1)])
        return ret()
    assert k==0
    if code==0x68:return ret(7)
    if code==0x6c:return ret(13)
    assert code==0x70
    put(get(s+8),0)
    return ret(slot(ent))
for code in (0x4c,0x60,0x68,0x6c,0x70,0x74):
    addr=0x70016400+code
    put(0x200e9900+code,addr)
    m.hook_add(UC_HOOK_CODE,getter,begin=addr,end=addr)
if player and argc>=3:floats(client+0x74c8,(9,9,9))
prev=read(client+0x74bc)
prior=read(client+0x364)
run(0x20031780 if player else 0x20031560,slot(child))
assert get(child+0x294)==link and get(link)==ent and get(link+12)==(target if target else 0xffffffff)
assert vec==([2] if player else [2,3]) if argc>2 else not vec
scale=read(client+0x74c8)
assert scale==((0,0,0) if player and argc<3 else coeff)
assert read(client+0x74bc)==prev and read(client+0x364)==prior
assert steps.count('0x20045280')==int(player or argc<3)
if not player and argc>2:assert read(link+16+36)==offset[:3]
attach_calls=list(calls)
calls.clear()
floats(ent+0xe0,parents[1])
floats(client+0xc0,[60])
m.reg_write(SI,child)
put(stack,end)
m.reg_write(SP,stack)
m.emu_start(0x20012acc,0x20012b4c,count=500000)
assert reg(IP)==0x20012b4c and published==[1]
assert prev!=read(client+0x74bc)
changed=read(client+0x364)!=prior
assert changed==any(scale)
results.append(dict(method='playerlinkto' if player else 'linkto',argc=argc,vector_parameters=vec,
                    scale='cleared' if not any(scale) else 'supplied' if player else 'retained',
                    relative='0x20045280' in steps,history_changed=True,accumulator_changed=changed,
                    attach_calls=attach_calls,update_calls=list(calls)))
"""
results=[]
for player,argc in [(0,1),(0,2),(0,4),(1,1),(1,2),(1,3)]:
    target=2 if argc>1 else 0
    sys.argv=inputs+['joined']
    scope=dict(player=player,argc=argc,target=target,implicit=int(player or argc<3),record=0,
               kind='tag' if target else 'root',results=results,math=math)
    for code in (fixture,prefix,setup,body2):exec(code,scope)
sys.argv=inputs
(w/'METHODS.json').write_bytes((json.dumps(results,indent=2)+'\n').encode())
print('PASS',len(results))
