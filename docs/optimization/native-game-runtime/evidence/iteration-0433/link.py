"""Observe demand from the two GAME link helpers, before animation commands."""
from pathlib import Path
import sys,json
d=Path(__file__).parent
fixture=(d/'original.py').read_text(encoding="utf-8-sig").split("\ngeometry()\n")[0]
args=sys.argv[:3]
def trial(implicit,record,kind):
    sys.argv=args+['joined']
    scope={}
    exec(fixture,scope)
    exec(body,scope|dict(implicit=implicit,record=record,kind=kind,results=results))
body=r"""
from unicorn.x86_const import UC_X86_REG_ESI as SI
execute('attach',bind,[145,89,94,92])
t=field()
geometry()
calls.clear()
p=obj(server_id())
child=0x2012fa80
assert child!=ent
m.mem_write(child,bytes(712))
name,vectors,link,aux,out=0x70015000,0x70015100,0x70015200,0x70015300,0x70015400
put(child+0x29c,aux if record else 0)
m.mem_write(name,{'tag':b'TAG_player','root':b'','absent':b'unknown_tag'}[kind]+b'\0')
m.mem_write(vectors,bytes(24))
put(ns['ACTIVE_VM'],ns['VM'])
put(0x200a4834,ns['SYSCALL'])
getters=[];allocated=[];steps=[]
def watch(cpu,ip,n,_):
    s=reg(SP)
    if ip==0x51b3dd:
        c=get(s+4)
        assert c<128
        return ret(bytes([c]).lower()[0])
    if ip==0x45cdc0:
        label=bytes(m.mem_read(get(s+4),32)).split(b'\0')[0]
        getters.append(label)
        assert label in (b'tag_player',b'unknown_tag')
        return ret(203 if label==b'tag_player' else 555)
    if ip==0x70016000:
        assert get(s+4)==112 and get(s+8)==16
        allocated.append(112)
        return ret(link)
    if ip==0x70016100:
        assert get(s+4)==name and get(s+8)==0
        return ret(203)
    steps.append(hex(ip))
put(0x200e9ac8,0x70016000);put(0x200e9aa8,0x70016100)
for k in (0x51b3dd,0x45cdc0,0x70016000,0x70016100,0x20044d70,0x20045130,0x20045280,0x20045a90):
    m.hook_add(UC_HOOK_CODE,watch,begin=k,end=k)
def run(ip,*argv):
    put(stack,end,*argv)
    m.reg_write(SP,stack)
    try:m.emu_start(ip,end,count=500000)
    except Exception:
        print(hex(reg(IP)),calls,steps,getters,allocated)
        raise
    assert reg(IP)==end
m.reg_write(AX,ent)
m.reg_write(CX,child)
m.reg_write(SI,child)
run(0x20044cb0 if implicit else 0x20044ce0,name,vectors,vectors+12)
ok=kind!='absent'
assert reg(AX)==ok and allocated==([112] if ok else [])
assert get(child+0x294)==(link if ok else 0) and get(ent+0x298)==(child if ok else 0)
expected=[93,131] if kind!='root' else []
cold=[120,124,125,126,132];warm=[120,132]
demand=(implicit+record) if kind=='tag' else 0
assert calls==expected+(cold if demand else [])+(warm if demand==2 else []),(steps,calls)
assert bool(get(p+4))==bool(demand)
assert steps.count('0x20045130')==((implicit+record) if ok else 0)
assert steps.count('0x20045a90')==demand
data=dict(implicit=bool(implicit),receiver_record=bool(record),target=kind,success=ok,
          calls=list(calls),steps=list(steps),pose_ready=bool(get(p+4)))
if ok:
    assert get(link)==ent and get(link+12)==(tag if kind=='tag' else 0xffffffff)
    if not implicit:
        assert struct.unpack('<12f',m.mem_read(link+16,48))==(1,0,0,0,1,0,0,0,1,0,0,0)
    calls.clear()
    m.reg_write(AX,child)
    run(0x20045130,out)
    assert calls==((warm if demand else cold) if kind=='tag' else []),calls
    data['subsequent_parent_query']=list(calls)
results.append(data)
"""
results=[]
try:
    for implicit in (0,1):
        for record in (0,1):
            for kind in ('tag','root','absent'):
                trial(implicit,record,kind)
finally:sys.argv=args
assert len(results)==12
(Path('build/native-game-runtime/iteration-0433')/'links.json').write_bytes((json.dumps(results,indent=2)+'\n').encode())
print('PASS',len(results))
