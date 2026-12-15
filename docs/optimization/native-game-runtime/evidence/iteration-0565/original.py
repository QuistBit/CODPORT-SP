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
w=Path('build/native-game-runtime/iteration-0565')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

def nativeArrays(count):
    def cell(n):return 0x9a8e68+12*n
    def link(n):return 0x968e68+4*n
    def word(addr):return struct.unpack('<H',rd(addr,2))[0]
    def invoke(pc,*args):
        fp();m.reg_write(SP,stack);put(stack,end,*args)
        m.emu_start(pc,end,count=2500000)
        assert reg(PC)==end and reg(SP)==stack+4,(hex(reg(PC)),hex(pc))
        return reg(AX)&0xffff
    src,dst=700,2000
    leaves=list(range(3800,3800+count))
    copies=list(range(7800,7800+count))
    keys=[0x800000+n for n in range(count)]
    left=[(src*31+k)%65535+1 for k in keys]
    right=[(dst*31+k)%65535+1 for k in keys]
    ring=[0,src,dst,*leaves,*left,*copies,*right,0]
    assert len(set(ring))==len(ring)-1
    for j,k in enumerate(ring[:-1]):
        put(cell(k),0,0,0);put(link(k),k)
        w16(cell(k)+8,ring[j+1]);w16(cell(k),ring[j-1])
    for key in [src,dst,*leaves]:
        assert invoke(0x45ea40)==key
        assert get(cell(key)+4)==0x6f and get(cell(key))==0
    for ix,(k,b,l)in enumerate(zip(keys,left,leaves),1):
        assert invoke(0x45dfa0,src,k)==b
        assert word(link(b))==b and get(cell(b)+4)>>8==k
        assert word(cell(src)+2)==ix
        w16(cell(b),l);put(cell(b)+4,get(cell(b)+4)|7)
    before=[rd(cell(n),12)for n in [src,*leaves,*left]]
    invoke(0x45f1d0,src,dst)
    assert before==[rd(cell(n),12)for n in [src,*leaves,*left]]
    assert word(cell(dst)+2)==count
    out=[]
    for k,b in zip(keys,right):
        assert word(link(b))==b
        assert get(cell(b)+4)>>8==k and get(cell(b)+4)&31==7
        idx=word(cell(b));out.append(idx)
        assert get(cell(idx)+4)==0x6f and get(cell(idx))==0
    assert out==list(reversed(copies)),(out[:4],out[-4:])
    assert word(cell(0)+8)==0
    return out

sizes=[1,3,78,127,128,255,256,257,511,512,1024,2048]
checks=[nativeArrays(n) for n in sizes]
sha=hashlib.sha256(json.dumps(checks,separators=(',',':')).encode()).hexdigest()
assert sha=='25a820ea24ec1932a5a825e7e33639138f04b1434a31940811ac9a328c5a85c8'
report=dict(engine=hashlib.sha256(image).hexdigest(),cases=len(sizes),sizes=sizes,nested=sum(sizes),max_simultaneous=2*max(sizes)+2,trace=sha,
    scope='Controlled, noncolliding free rings. ENGINE 45EA40 allocates arrays, 45DFA0 inserts actual numeric keys, values refer to empty children. 45F1D0 recursively copies the whole graph. No native limit, allocator latency, full VM semantics or host collection size inferred.')
data=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
p=w/'ORIGINAL.json'
if not p.exists():p.write_bytes(data)
assert p.read_bytes()==data
print(len(checks),sum(sizes),hashlib.sha256(data).hexdigest())
