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
w=Path('build/native-game-runtime/iteration-0582')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

# Exercise original model construction separately from origin construction.
# The light and color fields are absent. Engine model assets and VM object
# numbers are synthetic, local to the service callbacks.
for a,n,pc in [(0x2008a5d8,'script_model',0x200397f0),(0x2008a5e0,'script_origin',0x20039850)]:
    assert textat(get(a))==n and get(a+4)==pc
service=get(0x200a4834)
model=heap+0x80000
put(0x200bdc78+4,model)
def observe(cpu,pc,n,d):
    if pc==service:
        op=arg(1)
        if op==66:
            assert arg(2)==owner and get(owner+0x134)==flags|0x8000
            assert get(owner+0xc4)==(0x2080 if kind else 0)
            events.append('link');return ret()
        if op==94:
            assert arg(2)==slot and arg(3)==0;events.append('release');return ret()
        if op==92:
            assert arg(3)==1 and get(arg(2))==model and not get(arg(2)+4)
            assert arg(5)==slot and arg(6)==0x10
            events.append('compose');return ret()
        raise AssertionError(op)
    if pc==0x45fd60:
        assert arg(1)==slot and arg(2)==0
        events.append('object');return ret(0x10)
    if pc==0x20040d70:
        events.append(textat(arg(1)));put(arg(3),arg(2));return ret(0)
    if pc==0x200750ab:
        assert textat(arg(1))=='100'
        return ret()
    if pc==0x20074e51:
        assert textat(arg(1))=='1 1 1'
        for i in range(3):put(arg(i+3),0x3f800000)
        return ret(3)
    if pc==0x200450c0:
        assert reg(AX)==owner and arg(1)==base
        events.append('children')
for address in (service,0x45fd60,0x20040d70,0x200750ab,0x20074e51,0x200450c0):
    m.hook_add(UC_HOOK_CODE,observe,begin=address,end=address)
records=[]
for slot,flags,mode in product([72,174,511],[0,0x1000,0x4000],['empty','assigned','origin']):
    kind=mode!='origin';base=int(mode=='assigned')
    owner=ent(slot)
    m.mem_write(owner,bytes(712));w16(owner+6,slot)
    w16(owner+0x12e,intern('script_model' if kind else 'script_origin'))
    m.mem_write(owner+0x12d,bytes([base]));put(owner+0x134,flags)
    for i in range(6):put(owner+0xe0+i*4,0x3f800000+i*0x200000)
    events=[];fp();go(0x200397f0 if kind else 0x20039850,owner)
    assert us(owner+6)==slot and rd(owner,1)==b'\x07'
    assert rd(owner+0xe0,12)==rd(owner+0x20,12) and rd(owner+0xec,12)==rd(owner+0x44,12)
    assert get(owner+0x134)==flags|(0x28000 if kind else 0x8000)
    assert get(owner+0x1ac)==2
    assert events[-3:]==['light','color','link']
    if kind:assert get(owner+0x1c4)==2
    if mode=='origin':assert len(events)==3
    if base:assert 'compose' in events
    else:assert 'compose' not in events
    records.append(dict(mode=mode,slot=slot,flags=flags,final=get(owner+0x134),calls=events))
summary=dict(game=sha(game),engine=sha(image),records=records,
    boundary='Original constructor and model update with controlled engine imports, light and color defaults and a captured link. No VM scheduling or path interpretation in this witness.')
blob=(json.dumps(summary,indent=2)+'\n').encode();out=w/'ORIGINAL.json'
if not out.exists():out.write_bytes(blob)
assert out.read_bytes()==blob
print(records[:3])
