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
w=Path('build/native-game-runtime/iteration-0584')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

# Supplied GAME. Only two method entries, their entity flags and the
# non-client frame projection. The regular frame would continue at EF9C.
entries={'show':(0x2008a978,0x20033070),'hide':(0x2008a980,0x200330c0)}
for k,(a,f)in entries.items():assert textat(get(a))==k and get(a+4)==f
assert get(0x200e99f8)==0x46aa90 and ent(0)==0x2012fa80
def object_error(cpu,pc,n,d):
    assert arg(1)==0x20093ce0
    faults.append(call_slot)
    m.reg_write(PC,end);m.emu_stop()
m.hook_add(UC_HOOK_CODE,object_error,begin=0x46aa90,end=0x46aa90)
def projection(a):
    fp();m.reg_write(SI,a);m.reg_write(SP,stack)
    put(stack,0xf5f55a5a)
    m.emu_start(0x2001ef74,0x2001ef9c,count=15)
    assert reg(PC)==0x2001ef9c and reg(DI)==0xf5f55a5a and reg(SP)==stack+4
def frame(template):
    output=bytearray(template)
    if not struct.unpack_from('<I',template,0x104)[0]:
        server=struct.unpack_from('<I',template,0x134)[0]
        network=struct.unpack_from('<I',template,0x10)[0]
        network=(network&~0x100)|((server&0x400)>>2)
        struct.pack_into('<I',output,0x10,network)
    return bytes(output)
faults=[];results=[];counts=Counter()
sequences=[('show','show'),('hide','hide'),('show','hide'),('hide','show')]
for call_slot,owner,flags,eFlags,sequence in product((0,1,64,145,336,1023,2047),(0,heap+0x100),(0,0x400,0x95008008,0xffffffff),(0,0x100,0x84208001,0xffffffff),sequences):
    a=ent(call_slot)
    m.mem_write(a,b'\xa7'*712)
    w16(a+6,call_slot);put(a+0x104,owner);put(a+0x134,flags);put(a+0x10,eFlags)
    trace=[]
    expected=bytearray(rd(a,712))
    for k in sequence:
        fp();go(entries[k][1],call_slot)
        flags=(flags&~0x400) if k=='show' else (flags|0x400)
        struct.pack_into('<I',expected,0x134,flags)
        assert rd(a,712)==bytes(expected)
        counts[k]+=1
        trace.append((get(a+0x134),get(a+0x10)))
        projection(a)
        expected=bytearray(frame(expected))
        assert rd(a,712)==bytes(expected)
        counts['client_held' if owner else 'projected']+=1
        trace.append((get(a+0x134),get(a+0x10)))
    results.append([call_slot,int(bool(owner)),sequence,trace])
assert not faults
for call_slot in [0x800,0x10000,0xffffffff]:
    for _,f in entries.values():
        fp();go(f,call_slot)
assert faults==[0x800]*2+[0x10000]*2+[0xffffffff]*2
out=dict(game=sha(game),engine=sha(image),entries=entries,counts=counts,series=len(results),rejected=len(faults),
    trace=sha(json.dumps(results,separators=(',',':')).encode()),
    scope='Controlled entity buffers, object error and a bounded frame fragment. No type resolution, client state simulation, whole frame or rendering in this probe.')
data=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode()
p=w/'ORIGINAL.json'
if not p.exists():p.write_bytes(data)
assert p.read_bytes()==data
print(out)
