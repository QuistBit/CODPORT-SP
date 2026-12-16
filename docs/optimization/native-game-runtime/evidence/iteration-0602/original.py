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
w=Path('build/native-game-runtime/iteration-0602')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
from unicorn import UC_HOOK_MEM_WRITE
actor=heap+0x80000
assert get(0x20089d90+4*36)==0x20065270
assert rd(0x2004d87e,6)==bytes.fromhex('ff15849a0e20')
def record(em,kind,a,size,value,u):
    if actor<=a<actor+0x1000 or p<=a<p+712:
        writes.append(['a' if a>=actor else 'e',a-(actor if a>=actor else p),size,value])
def enter(em,pc,size,u):
    assert reg(CX)==actor and reg(DX)==0 and get(actor+8)==4
    trace.append(pc)
m.hook_add(UC_HOOK_MEM_WRITE,record)
m.hook_add(UC_HOOK_CODE,enter,begin=0x20065270,end=0x20065270)
rows=[]
for slot,now,low,block in product((144,536,941),(0,1,50,17050,0x7fffffff-2000,1150),(0,0x1042,0xffff),(0,1,0x100,0x80000000)):
    p=ent(slot)
    m.mem_write(p,bytes(712));m.mem_write(actor,bytes(0x1000))
    put(actor,p,sentient,4);put(p+0x108,actor,sentient)
    put(actor+0x6f8,low);put(actor+0x774,block)
    put(p+0x1a4,0xabcd,0xdeaf)
    put(0x202db258,now)
    # Enter the original caller just after its second script handle release.
    # Supply its five spent arguments and the saved ESI. No row4 stub.
    put(stack,0,0,0,0,0,0x609271,end);m.reg_write(SP,stack)
    m.reg_write(DI,actor);m.reg_write(SI,p)
    trace=[];writes=[]
    m.emu_start(0x2004d884,end,count=1000)
    assert reg(PC)==end and reg(SI)==0x609271 and trace==[0x20065270]
    assert writes==[['a',0x6f4,2,0],['a',0x6f6,2,0],['a',0x774,4,0],['a',40,4,500],
        ['a',44,4,now+50],['a',52,4,now+550],['a',52,4,now+2000],
        ['e',420,4,now],['e',424,4,2]],writes
    result=[get(actor+i) for i in [40,44,52,0x6f4,0x6f8,0x774]]+[get(p+420),get(p+424)]
    assert result==[500,now+50,now+2000,0,low,0,now,2]
    rows.append([slot,now,low,block,result,writes])
out=dict(game=hashlib.sha256(game).hexdigest(),engine=hashlib.sha256(image).hexdigest(),
    samples=[r for r in rows if r[0]==144 and r[2:4]==[0x1042,1]],count=len(rows),start='4D884',state=4,
    transcript=hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest())
data=(json.dumps(out,indent=1)+'\n').encode()
print(len(rows),hashlib.sha256(data).hexdigest())
if not (w/'ROW4.json').exists():(w/'ROW4.json').write_bytes(data)
assert (w/'ROW4.json').read_bytes()==data
