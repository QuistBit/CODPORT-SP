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
w=Path('build/native-game-runtime/iteration-0561')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

# Exercise original insertion, head selection, unlink, and slot release.
# Use an isolated non-colliding free ring. Leave stack dispatch outside
# the slice. Restore only the parent reference held by the drain caller.
def execute_bucket(count):
    owner=700;parent=0x9a8e68+12*owner
    def cell(n):return 0x9a8e68+12*n
    def link(n):return 0x968e68+4*n
    def word(addr):return struct.unpack('<H',rd(addr,2))[0]
    ids=list(range(1000,1000+count))
    keys=[0x10000+n for n in ids]
    buckets=[(owner*31+k)%65535+1 for k in keys]
    assert len(set(buckets))==count and not(set(buckets)&set([0,owner,*ids]))
    for key in [0,owner,*ids,*buckets]:
        put(cell(key),0,0,0);put(link(key),key)
    put(cell(owner),7,0x0f,owner+65536*owner)
    w16(link(owner)+2,owner)
    for n in ids:put(cell(n),4,0x11,n+65536*n)
    ring=[0,*buckets,0]
    for i,k in enumerate(ring[:-1]):
        w16(cell(k)+8,ring[i+1]);w16(cell(ring[i+1]),k)
    for ix,(key,bucket)in enumerate(zip(keys,buckets),1):
        m.reg_write(SP,stack);put(stack,end,owner,key)
        m.emu_start(0x45dfa0,end,count=10000)
        assert reg(PC)==end and reg(AX)&0xffff==bucket and word(parent+10)==bucket,(hex(reg(PC)),hex(reg(AX)),bucket,word(parent+10))
        assert get(cell(bucket)+4)>>8==key and word(parent+2)==ix
        assert word(cell(key&65535))==5
    order=[]
    for n in range(count):
        m.reg_write(SP,stack);put(stack,end,owner)
        m.emu_start(0x468bb0,0x468c64,count=10000)
        assert reg(PC)==0x468c64,(hex(reg(PC)),n)
        chosen=reg(BP)&0xffff
        order.append(chosen)
        assert chosen==ids[-1-n] and word(cell(chosen))==4 and word(parent+2)==count-n-1,(n,chosen,word(cell(chosen)),word(parent+2))
        w16(parent,7)
    assert word(parent+10)==owner
    return order

sizes=[1,3,7,49,92,127,128,129,141,255,256,257,300,384,385,512,1024]
observations=[execute_bucket(n)for n in sizes]
assert all(out==list(reversed(range(1000,1000+n)))for n,out in zip(sizes,observations))
evidence=json.loads((d/'iteration-0560/ENTRY.json').read_bytes())
assert evidence['effect']['spawner_task_limit'] and evidence['effect']['spawner_declared_bsp_fields']==69
report=dict(engine=hashlib.sha256(image).hexdigest(),inserts=sum(sizes),dispatch_heads=sum(sizes),sizes=sizes,
    order_sha256=hashlib.sha256(json.dumps(observations,separators=(',',':')).encode()).hexdigest(),
    scope='Controlled, non-colliding keys in an isolated 0F bucket with synthetic thread rows. Original 45DFA0 and 468BB0 through removal and free to 468C64. No stack execution, total VM capacity, clock latency or event ordering inferred.')
p=w/'ORIGINAL.json'
data=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
if not p.exists():p.write_bytes(data)
assert p.read_bytes()==data
print(len(sizes),sum(sizes),hashlib.sha256(data).hexdigest())
