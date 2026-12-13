"""Same physical stamp through actual model-first GAME/ENGINE calls. Aggregate observations only."""
from pathlib import Path
import sys
ev=Path('docs/optimization/native-game-runtime/evidence')
src=(ev/'iteration-0413/original.py').read_text(encoding="utf-8-sig")
exec(src.split('if separated:')[0])
work=Path('build/native-game-runtime/iteration-0433')
sys.path.insert(0,str(ev/'iteration-0431'))
from animated import setup,sources
from unicorn.x86_const import UC_X86_REG_FPCW
game=Path(sys.argv[1])
sys.argv=sys.argv[:3]
_,rig,_=sources(game.parent/'main')
template,ns,labels,tag=setup(game.parent,rig)
assert tag==2 and len(labels)==48
arena=ns['ARENA']
m.mem_map(arena,0x14000)
m.mem_write(arena,bytes(template.cpu.mem_read(arena,0x14000)))
m.reg_write(UC_X86_REG_FPCW,0x027f)
stamp=ns['STAMP']
for k in (0x13F9E38,0x885E64,0x885E78,0x885E8C,0x885E90,0x8D8BF8,stamp):
    put(k,template.get(k))
put(0x13f9d34,1) # duplicate table ID for this single-model geometry
put(0x152bc58,0x2012fa80)
put(0x152bc5c,712)
def geometry():
    p=obj(server_id())
    assert not get(p+4) and not get(p+8)
    m.mem_write(p+20,bytes(template.cpu.mem_read(ns['DOBJ']+20,68)))
# Controlled root and two inactive leaves use one tag and one absent channel.
leaf1,leaf2=0x70003000,0x70003100
put(definition+8,2,1<<16,0,leaf1,0,leaf2)
for i,x in enumerate((leaf1,leaf2)):
    put(x+4,x+32)
    put(x+44,x+64)
    put(x+64,1+((203 if i==0 else 555)<<16))
walk=[]
def visit(cpu,ip,n,_):
    walk.append(ip)
for ip in (0x47bd40,0x478fc0,0x4766e0):
    m.hook_add(UC_HOOK_CODE,visit,begin=ip,end=ip)
calls=[]
def tap(cpu,ip,n,_):
    calls.append(get(get(reg(SP)+4)))
m.hook_add(UC_HOOK_CODE,tap,begin=ns['DISPATCH'],end=ns['DISPATCH'])
reads=[];alloc=[];values=[]
def query(label,cold):
    p=obj(server_id())
    before=get(p+4)
    assert bool(before)!=cold and get(stamp)==12
    calls.clear();walk.clear()
    saved=m.context_save()
    prev=get(ns['ACTIVE_VM'])
    put(ns['ACTIVE_VM'],ns['VM'])
    put(0x200a4834,ns['SYSCALL'])
    put(stack,end)
    m.reg_write(SP,stack);m.reg_write(AX,tag);m.reg_write(CX,ent)
    try:m.emu_start(ns['TAG_BONE'],end,count=500000)
    except Exception:
        print(hex(reg(IP)),calls,hex(p),get(p+4),get(p+8))
        raise
    addr=reg(AX)
    bone=get(p+4)
    assert reg(IP)==end and addr==bone+0x30+64*tag and get(p+8)==12,(hex(reg(IP)),hex(addr),hex(bone),calls)
    assert get(bone+32)==5
    assert calls==([120,124,125,126,132] if cold else [120,132]),calls
    assert walk==(([0x47bd40] if field() else [])+[0x4766e0] if cold else []),walk
    if cold:
        assert bone not in alloc
        alloc.append(bone)
    else:assert bone==before==alloc[-1]
    row=struct.unpack('<16f',m.mem_read(addr,64))
    values.append(tuple(x for j,x in enumerate(row) if j%4!=3))
    reads.append(dict(stage=label,server=server_id(),client=client_id(),tree=bool(field()),stamp=get(stamp),storage=len(alloc),mask=get(bone+32),calls=list(calls),tree_visits=walk.count(0x47bd40),compose=walk.count(0x4766e0)))
    put(ns['ACTIVE_VM'],prev);put(0x200a4834,dispatch)
    m.context_restore(saved)
geometry()
query('model',True)
query('repeat',False)
if separated:
    publish('model-only transfer',[])
    assert client_id()==a and mask(a)==3
    query('after model transfer',False)
execute('attach',bind,[145,89,94,92])
t=field();b=server_id()
assert t and b and tree(b)==t and get(obj(b)+12)==t+14
assert len(constructed)==2 and destroyed==([] if separated else [a])
geometry()
query('attach',True)
execute('repeat selection',bind,[145,95])
assert server_id()==b and field()==t
query('same definition',False)
publish('transfer',[])
query('after tree transfer',False)
setmodel('same model',3)
geometry()
query('replace model',True)
execute('detach',detach,[94,92])
assert not field() and server_id() and not tree(server_id())
t=0
geometry()
query('detach',True)
publish('transfer detached',[105,90])
query('after detach transfer',False)
setmodel('clear model without tree',0)
publish('dispose',[])
assert not get(owned) and not get(external) and reclaimed==list(allocations)
assert not server_id() and not client_id() and len(constructed)==len(destroyed)==4
assert len(alloc)==4 and len(set(values))==1
fingerprint=hashlib.sha256(struct.pack('<12f',*values[0])).hexdigest()
result=dict(game=hashlib.sha256(raw).hexdigest(),engine=ref['ENGINE_SHA256'],nodes=3,events=rows,row_sha256=fingerprint,
    reads=reads,created=constructed,disposed=destroyed,unique_rows=len(set(values)),allocations=len(alloc),
    controlled='VM inputs, definition, allocator, inactive leaves, duplicate table ID, model geometry after bank selection, link boundary, fixed physical stamp. No animation commands.')
key='separated' if separated else 'joined'
(work/(key+'.json')).write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(key,len(reads),len(alloc),constructed,destroyed)
