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
w=Path('build/native-game-runtime/iteration-0544')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
source=(w/'scan.py').read_text(encoding="utf-8-sig")
old=sys.argv[:];sys.argv=[old[0],old[3]]
try:
    census={}
    exec(source.split('maps={}')[0],census)
finally:sys.argv=old
info=json.loads((w/'MAPS.json').read_bytes())
assert ent(0)==0x2012fa80
pool=heap+0x440000
names=[intern('actor_probe%02d'%i)for i in range(32)]
strings_base=[strings+i*8+4 for i in names]
for i,p in enumerate(strings_base):assert textat(p)=='actor_probe%02d'%i
handlers={get(k):k for k in (0x200e99e0,0x200e99e4,0x200e9a84)}
assert len(handlers)==3
def signal(cpu,pc,n,d):
    k=(reg(SI)-ent(128))//712
    typ,r=source_rows[k]
    assert reg(SI)==ent(128+k)
    if pc==service:
        assert arg(1)==0x97 and textat(arg(2))=='aitype' and textat(arg(4))=='.gsc'
        assert arg(3)==strings_base[r]+6
        return ret(pool+r*12)
    if handlers[pc]==0x200e9a84:
        assert arg(1)==7000+len(calls)
        released.append(len(calls));return ret()
    if handlers[pc]==0x200e99e4:
        assert typ and [arg(i)for i in range(1,5)]==[128+k,0,3000+r,0]
        calls.append(('spawner',k,r))
    else:
        assert [arg(1),arg(2)]==[2000+r,0]
        calls.append(('precache',k,r))
    return ret(7000+len(calls))
for p in [*handlers,service]:
    m.hook_add(UC_HOOK_CODE,signal,begin=p,end=p)
def run(rows,nr):
    global source_rows,calls,released
    source_rows=rows;calls=[];released=[]
    m.mem_write(ent(0),bytes(712*(len(rows)+128)))
    for i in range(nr):put(pool+12*i,1000+i,2000+i,3000+i)
    for k,(sp,r)in enumerate(rows):
        p=ent(128+k);put(p,12 if sp else 11);w16(p+6,128+k)
        put(p+0x118,1);w16(p+0x12e,names[r])
    # Off-type in-use slot and inactive typed slot must be ignored.
    put(ent(6),11);put(ent(7),4);put(ent(7)+0x118,1)
    put(0x202db22c,len(rows)+128);put(0x202db224,ent(0))
    fp();m.reg_write(SP,stack);put(stack,end)
    try:m.emu_start(0x2004d8b0,0x2004d96a,count=500000)
    except Exception:
        print(hex(reg(PC)),hex(arg(0)),len(calls),len(rows));raise
    assert reg(PC)==0x2004d96a and reg(SP)==stack-12
    assert released==list(range(1,len(calls)+1))
    assert all([get(pool+12*i+j)for j in (0,4,8)]==[1000+i,0,3000+i]for i in range(nr))
    return dict(count=len(calls),release=len(released),sha256=sha(json.dumps(calls,separators=(',',':')).encode()))
maps={}
for name,rows in census['records'].items():
    order=[];unique=[]
    for e in rows:
        key=e.get('classname','').lower()
        if not key.startswith('actor_'):continue
        if key not in unique:unique.append(key)
        order.append((int(e.get('spawnflags','0'))&1,unique.index(key)))
    maps[name]=run(order,len(unique));actual=info['maps'][name]
    assert maps[name]['count']==actual['hooks'] and maps[name]['sha256']==actual['order_hash']
extremes={str(n):run([(1,k%32) for k in range(n)],min(32,n))for n in [1,32,33,64,65,894]}
doc=dict(game=sha(game),engine=sha(image),api=sha(api),maps=maps,extremes=extremes)
data=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'ORIGINAL.json').write_bytes(data)
print(sha(data),len(maps),sum(r['count']for r in maps.values()),maps[info['pathfinder']],extremes['894'])
