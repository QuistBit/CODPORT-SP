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
w=Path('build/native-game-runtime/iteration-0546')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
# Original phase window around entity hooks, late owners and cached main.
client=heap+0x440000
phase=0x202db248
invoke=0x202dc138
services={get(0x200e9a3c):'setup',get(0x200e9a38):'flag',get(0x200e9a40):'prepare',
          0x2002ede0:'init',0x2004d8b0:'actors',0x2006fad0:'late',get(0x200e99e0):'call',
          get(0x200e9a84):'release',0x2001e5e0:'fallback',0x20044600:'model'}
assert len(services)==10
def observe(cpu,pc,n,d):
    k=services[pc]
    events.append([k,get(phase),get(invoke),get(client+0xac)])
    if k=='call':
        assert arg(1)==handle and not arg(2)
        if assign>=0:put(client+0xac,assign)
        return ret(43)
    if k=='release':assert arg(1)==43
    if k=='flag':assert arg(1)==int(len(events)==2)
    if k=='model':
        assert textat(reg(DI))=='xmodel/viewmodel_hands_us'
        return ret(36)
    return ret()
for k in services:m.hook_add(UC_HOOK_CODE,observe,begin=k,end=k)
rows=[]
for mode,handle,entry,assign in product([0,1],[0,71],[0,21],[-1,0,9]):
    if not handle and assign!=-1:continue
    events=[]
    put(phase,0);put(invoke,0);put(0x202dfa20,handle)
    put(0x202db224,ent(0));put(ent(0)+0x104,client);put(client+0xac,entry)
    fp();m.reg_write(SP,stack);put(stack,end,mode)
    m.emu_start(0x2001ed30,0x2001fb10,count=2000)
    assert reg(PC)==0x2001fb10 and reg(SP)==stack
    assert not get(phase) and not get(invoke)
    active=assign if handle and assign>=0 else entry
    assert get(client+0xac)==(active or 36)
    assert [v[0]for v in events]==['setup','flag','prepare','init','actors','late']+(['call','release'] if handle else [])+['flag']+([] if active else ['fallback','model'])
    assert all(v[1]==1 and v[2]==(mode+1 if v[0]in ('call','release') else 0)for v in events)
    rows.append(dict(mode=mode,handle=handle,initial=entry,assignment=assign,events=events,final=get(client+0xac)))
doc=dict(game=sha(game),engine=sha(image),api=sha(api),rows=rows)
data=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'ORIGINAL.json').write_bytes(data)
print(sha(data),len(rows),sum(int(r['final']==36)for r in rows))
