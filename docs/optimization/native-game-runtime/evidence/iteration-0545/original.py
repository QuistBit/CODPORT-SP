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
w=Path('build/native-game-runtime/iteration-0545')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
# Entity field table. Confirm the type, native offset and whether a setter exists.
for field,name,offset,setter in [(15,'health',0x1d8,0x20038aa0),(36,'maxhealth',0x1dc,0)]:
    p=0x2008a200+16*field
    assert textat(get(p))==name and [get(p+4*i)for i in (1,2,3)]==[offset,0,setter]
readback=get(0x200e997c)
numeric=get(0x200e993c)
fail=get(0x200e99ec)
def signal(cpu,pc,n,d):
    if pc==readback:
        results.append(signed(arg(1)));return ret()
    if pc==numeric:
        assert arg(1)==0;events.append('int');return ret(desired&0xffffffff)
    if pc==0x2001d010:
        assert arg(1)==0x200903d0 and signed(arg(2))==hp and signed(arg(3))==mx and arg(4)==slot
        events.append('warn');return ret()
    if pc==0x2004ad70:
        assert arg(1)==0x20090420 and signed(arg(2))==desired and arg(3)==slot
        events.append('format');return ret(heap+0x200)
    assert pc==fail and arg(1)==heap+0x200
    events.append('error');m.emu_stop()
for pc in [readback,numeric,0x2001d010,0x2004ad70,fail]:
    m.hook_add(UC_HOOK_CODE,signal,begin=pc,end=pc)
def store(cpu,kind,addr,size,value,d):
    assert size==4 and addr-half in [0,4]
    writes.append((addr-half,signed(value&0xffffffff)))
for i in (0,143):
    m.hook_add(UC_HOOK_MEM_WRITE,store,begin=ent(i)+0x1d8,end=ent(i)+0x1df)
def invoke(pc,field):
    fp();m.reg_write(SP,stack);put(stack,end)
    m.reg_write(AX,field);m.reg_write(CX,slot)
    m.emu_start(pc,end,count=5000)
    if reg(PC)!=fail:assert reg(PC)==end and reg(SP)==stack+4
def readfields():
    n=len(results)
    for k in (15,36):invoke(0x20041a50,k)
    assert results[n:]==[signed(get(half)),signed(get(half+4))]
rows=[]
client=heap+0x420000
for slot in [0,143]:
    for hp,mx in [(33,160),(1,-1),(0,0),(-5,0),(0,30),(-1,-30)]:
        for field in [15,36]:
            for desired in [0,-19,1,207,2147483647,-2147483648]:
                p=ent(slot);half=p+0x1d8
                m.mem_write(p,bytes(712));w16(p+6,slot);put(p+0x118,1)
                put(p+0x104,client if not slot else 0,client+0x8000 if slot else 0);put(client+0x7440,789)
                put(half,hp&0xffffffff,mx&0xffffffff)
                before=rd(p,712);results=[];events=[];writes=[]
                readfields();invoke(0x20041750,field)
                stopped=reg(PC)==fail
                assert stopped==(field==15 and desired<=0)
                readfields()
                expected=[hp,mx]
                if field==36:
                    expected[1]=desired;assert writes==[(4,desired)] and events==['int']
                elif desired<=0:assert not writes and events==['int','format','error']
                elif hp<=0 and mx!=0:assert not writes and events==['int','warn']
                else:
                    expected=[desired]*2;assert writes==[(4,desired),(0,desired)] and events==['int']
                assert expected==results[2:] and get(client+0x7440)==789
                after=rd(p,712)
                assert before[:0x1d8]==after[:0x1d8] and before[0x1e0:]==after[0x1e0:]
                rows.append(dict(slot=slot,field=field,before=results[:2],desired=desired,after=results[2:],events=events,writes=writes))
doc=dict(game=sha(game),engine=sha(image),api=sha(api),rows=rows)
data=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'ORIGINAL.json').write_bytes(data)
print(sha(data),len(rows),Counter(r['events'][-1] for r in rows))
