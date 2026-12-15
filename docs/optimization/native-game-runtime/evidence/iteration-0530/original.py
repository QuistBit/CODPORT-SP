from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0526/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def native_fields()')[0])
w=Path('build/native-game-runtime/iteration-0530')

method=get(0x2008aa9c)
assert tag(get(0x2008aa98))=='getstance' and method==0x20031ce0
assert get(0x200e999c)==0x46a7a0 and get(0x200e99ec)==0x46a960
labels=[(0x2002f49e,0x2002f4a8,0x2002f4b7,0x202e0606,19,'prone'),(0x2002f012,0x2002f01c,0x2002f02e,0x202e0590,22,'crouch'),(0x2002f649,0x2002f653,0x2002f662,0x202e0632,28,'stand')]
strings=heap+0x240000
put(0x8d8bf8,strings)
def short(a,v):m.mem_write(a,struct.pack('<H',v))
def half(a):return struct.unpack('<H',rd(a,2))[0]
def init_strings():
    for src,call,dest,field,i,name in labels:
        assert tag(get(src))==name and get(dest)==field
        assert rd(call,6)==bytes.fromhex('ff15949a0e20'),rd(call,6).hex()
        short(field,i);short(strings+8*i,40)
        m.mem_write(strings+8*i+4,name.encode()+b'\0')
def witness(uc,pc,length,data):
    if pc==0x46a7a0:state.append(('add',arg(1)))
    if pc==0x46a960:
        assert arg(1)==0x2009351c and tag(arg(1))=='GetStance is only defined for players.'
        stop('player')
m.hook_add(UC_HOOK_CODE,witness)

from unicorn import UC_HOOK_MEM_READ
events=[]
client=heap+0x230000
def access(u,op,addr,size,value,data):events.append([addr-client,size])
m.hook_add(UC_HOOK_MEM_READ,access,begin=client,end=client+0x7fff)
def call(slot,flags,n):
    reset();init_strings();clearvm(n,4,5)
    put(client+12,flags)
    if n==2:put(var-8,0x42000000,4)
    events.clear()
    go(method,slot)
    assert not get(0xa6cf94) and get(client+12)==flags
    if slot:
        assert errors==['player' if slot<2048 else 'receiver'] and not events and not state
        assert get(0xa6cf90)==var and get(0xa6cef8)==n and get(0xa6cfd4)==0
        return dict(slot=slot,args=n,error=errors[0])
    assert not errors and events==[[12,4]]
    dest=get(0xa6cf90)
    assert dest==var+8*(1-n) and get(0xa6cef8)==0 and get(0xa6cfd4)==1 and get(dest+4)==1
    i=half(dest)
    assert state==[('add',i)] and [half(strings+8*r[4])for r in labels]==[40+(i==r[4])for r in labels]
    name=tag(strings+8*i+4)
    assert name==('prone' if flags&1 else 'crouch' if flags&2 else 'stand')
    return dict(flags=flags,args=n,id=i,value=name)
rows=[call(0,k+hi,(k//4+j)%3)for j,hi in enumerate([0,0xffffff00])for k in range(256)]
bad=[call(s,3,n)for s in (144,145,2048,65536)for n in range(3)]
counts=dict(values=collections.Counter(t['value']for t in rows),argc=collections.Counter(t['args']for t in rows),bad=len(bad))
print(counts)
out=dict(game=sha(game),engine=sha(image),api=sha(api),method=method,constants=labels,rows=rows,bad=bad,counts=counts,
    scope='Controlled player pointer, fields, integer and float arguments, pre-interned IDs. Real GAME getstance, ENGINE AddConstString and stack. Error paths stop at the player or entity diagnostic.')
(w/'ORIGINAL.json').write_bytes((json.dumps(out,separators=(',',':'))+'\n').encode())
