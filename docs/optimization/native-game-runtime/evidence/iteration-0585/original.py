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
w=Path('build/native-game-runtime/iteration-0585')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

# Real post-placement scan and link bookkeeping. Small generated nodes,
# synthetic actor-return, map entry and target-only sight services.
def rel(a):
    assert rd(a,1)==b'\xe8'
    return a+5+struct.unpack('<i',rd(a+1,4))[0]
assert [rel(a) for a in (0x2001ed5f,0x2001ed64,0x2006fb03)]==[0x2004d8b0,0x2006fad0,0x200726c0]
assert get(0x200e99e0)==0x469380 and get(0x200e9a84)==0x469560
for addr,name,fun in [(0x2008a990,'disconnectpaths',0x20033170),(0x2008a998,'connectpaths',0x20033200)]:
    assert textat(get(addr))==name and get(addr+4)==fun
nodes=0x200ea5d0
pool=heap+0x80000
links=heap+0x90000
service=get(0x200a4834)
def coords(i):return (float(i+10),float(10*i+1),float(3*i+2))
def selected(mode,i,j,slot):
    if mode==0:return False
    if mode==1:return i==0 and j==1 and slot==145
    if mode==2:return True
    if mode==3:return (i+j)%3==1
    return (3*i+7*j+5*slot)%8<3
def trap(cpu,pc,n,d):
    if pc==0x2004d8b0:order.append('placement');return ret()
    if pc==0x469380:
        assert arg(1)==0x1357 and arg(2)==0 and len(calls)==45
        order.append('root');return ret(0x2468)
    if pc==0x469560:
        assert arg(1)==0x2468
        order.append('returned');return ret()
    assert pc==service and arg(1)==0x36 and arg(7)==0x02820011
    start,lo,hi,dest=map(lambda a:floats(arg(a)),(2,3,4,5))
    i,j=int(start[0]-10),int(dest[0]-10);slot=arg(6)
    assert 0<=i<5 and 0<=j<5 and start==list(coords(i)) and dest==list(coords(j))
    assert lo==[-15,-15,18] and hi==[15,15,72] and 145<=slot<=147
    if not calls:order.append('first_sight')
    hit=selected(mode,i,j,slot)
    calls.append((slot,i,j,int(hit)))
    return ret(0xffffffff if hit else 0)
for a in (0x2004d8b0,0x469380,0x469560,service):m.hook_add(UC_HOOK_CODE,trap,begin=a,end=a)
def initialize():
    put(0x202db224,ent(0));put(0x202db22c,151);put(0x202db258,17050);put(0x202dfa20,0x1357)
    put(0x200ea5c8,5);put(0x202dc1c0,pool)
    m.mem_write(ent(0),bytes(712*151));m.mem_write(nodes,bytes(116*5))
    m.mem_write(pool,b''.join(struct.pack('<HHHH',0,0,(i-1)%2048,(i+1)%2048)for i in range(2048)))
    for i,flags in enumerate([0x3000,0x3000,0x3000,0x1000,0x2000,0x3000],145):
        e=ent(i);w16(e+6,i);put(e+0x134,flags)
        if i!=150:m.mem_write(e+0x118,b'\1')
    for i in range(5):
        row=nodes+116*i;w16(row+0x20,3);w16(row+0x56,3)
        m.mem_write(row+0x38,struct.pack('<3f',*coords(i)));put(row+0x58,links+36*i)
        for k in range(3):
            m.mem_write(links+36*i+12*k,struct.pack('<HBBII',(i+k+1)%5,0,9+k,0x871000+i,0xa10000+k))
def sample():
    state=bytearray()
    for i in range(5):
        state+=rd(nodes+i*116+0x20,2)
    state+=rd(links,180)+rd(pool,16384)
    for i in range(145,150):
        e=ent(i);state+=struct.pack('<IHHI',get(e+0x134),us(e+0x2b6),i,get(e+0x2b8))
    return state
events=[];states=bytearray()
for mode in range(5):
    initialize();calls=[];order=[]
    fp();m.reg_write(SP,stack);put(stack+8,0)
    m.emu_start(0x2001ed5f,0x2001ed97,count=100000)
    assert reg(PC)==0x2001ed97 and order==['placement','first_sight','root','returned']
    assert [s for s,*_ in calls]==[s for s in range(145,148)for k in range(15)]
    for i in range(145,148):assert get(ent(i)+0x2b8)==17050
    for i in range(148,151):assert get(ent(i)+0x2b8)==0
    states+=sample()
    for k,i in enumerate((146,146,145,-145,147,145)):
        put(0x202db258,17100+50*k);fp();go(0x20033170 if i<0 else 0x20033200,abs(i))
        states+=sample()
    assert len(calls)==60 and all(us(ent(i)+0x2b6)==0 for i in range(145,148))
    assert all(us(nodes+116*i+0x20)==3 for i in range(5))
    events.append(dict(order=order,initial_hits=sum(c[-1] for c in calls[:45]),trace=sha(bytes(v for row in calls for v in row))))
out=dict(game=sha(game),engine=sha(image),series=events,states=35,trace_calls=300,entry=[0x2001ed5f,0x2001ed97],
    snapshot=dict(bytes=len(states),sha256=sha(bytes(states))),
    scope='Controlled world and root services. Actual GAME scan, trace argument construction, ordered links and record lists. No inference of map geometry or actor state.')
data=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode()
p=w/'ORIGINAL.json'
if not p.exists():p.write_bytes(data)
assert p.read_bytes()==data
if __name__!='verify':
    q=w/'expected.bin'
    if not q.exists():q.write_bytes(states)
    assert q.read_bytes()==states
print([r['initial_hits']for r in events],out['snapshot'])
