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
w=Path('build/native-game-runtime/iteration-0543')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
from unicorn import UC_HOOK_MEM_WRITE
nodes=0x200ea5d0
count=0x200ea5c8
slots=[0,1,2,3,4,5,6]
# Door, two scripted brushes, ordinary brush, inactive, helper, ordinary.
flags=[0x1000,0x3000,0,0x2000,0x3000,0,0x8000]
masks=[0xffffffff,1,1,1,0x17,0x1c0000,0x40000000]
def cell(i):return ent(i)+0xc4
def state():return [get(cell(i))for i in slots]
def hit(cpu,pc,n,d):
    if pc==0x2001cfb0:
        item['warnings']+=1
        return ret()
    if pc==0x200726c0:
        i=(arg(1)-ent(0))//712
        assert arg(1)==ent(i)
        item['disconnect'].append([i,state()])
        return ret()
    if pc==0x2006d9f0:
        assert reg(SI)==nodes+116*len(item['entry'])
        item['entry'].append(state());return
    assert pc==service and arg(1)==0x33
    i=len(item['entry'])-1
    assert reg(SI)==nodes+116*i
    p=arg(2)
    a,lo,hi,b=[floats(arg(j)) for j in (3,4,5,6)]
    assert arg(7)==0x7ff and arg(8)==0x00820011
    tall=hi[2]==72
    assert lo==[-15,-15,0] and hi==[15,15,72 if tall else 30]
    item['traces'].append([i,a,lo,hi,b,state()])
    z=10+i
    result=[a[0],a[1],z-8 if not tall else z-7]
    outcome=(item['start']+i)%5
    m.mem_write(p,bytes(48))
    put(p,bits(1 if (not tall and outcome==1) else .5),*map(bits,result))
    if (tall and outcome==4) or (not tall and outcome in (2,3)):
        m.mem_write(p+46+(outcome==3),b'\x01')
    if item['edit'] and len(item['traces'])==1:
        put(cell(0),0xa0);put(cell(2),0xa2);put(cell(4),0xa4)
    return ret()
for a in [0x2006d9f0,0x2001cfb0,0x200726c0,service]:
    m.hook_add(UC_HOOK_CODE,hit,begin=a,end=a)
def write(cpu,kind,addr,size,val,d):
    if addr>=cell(0) and (addr-cell(0))%712==0:
        item['stores'].append([hex(reg(PC)),(addr-cell(0))//712,val&0xffffffff])
m.hook_add(UC_HOOK_MEM_WRITE,write,begin=cell(0),end=cell(6)+3)
def one(n,start,edit):
    global item
    items=[x for x in slots if x!=4]
    item=dict(n=n,start=start,edit=edit,traces=[],entry=[],stores=[],warnings=0,disconnect=[])
    put(0x202db224,ent(0));put(0x202db22c,len(slots));put(count,n)
    for i in slots:
        put(ent(i)+0x118,int(i in items));put(ent(i)+0x134,flags[i]);put(cell(i),masks[i])
    for i in range(n):
        p=nodes+116*i
        m.mem_write(p,bytes(116));put(p+0x24,1+i);put(p+0x38,*map(bits,(100+i,20-i,10+i)))
    item['stores'].clear();fp()
    go(0x2006dbb0)
    item['final']=state()
    item['nodes']=[[get(nodes+116*i+0x24),floats(nodes+116*i+0x38)]for i in range(n)]
    go(0x2006fad0)
    assert item['final']==[0xa4 if i==4 and edit and n else masks[i] for i in slots]
    assert item['disconnect']==[[1,item['final']]]
    return item
rows=[one(0,0,False)]+[one(n,start,edit) for n,start,edit in product([1,3],[0,1,2,3,4],[False,True])]
doc=dict(game=sha(game),engine=sha(image),api=sha(api),flags=flags,masks=masks,rows=rows)
payload=(json.dumps(doc,separators=(',',':'))+'\n').encode()
(w/'ORIGINAL.json').write_bytes(payload)
print(len(rows),len(payload),sha(payload),sum(len(r['traces']) for r in rows),rows[0]['stores'])
