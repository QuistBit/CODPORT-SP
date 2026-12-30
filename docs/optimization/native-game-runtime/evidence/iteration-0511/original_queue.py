from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0511')
base=0x200ea5d0
mapped=0x201245d0
naddr=0x200ea5c8
def go(pc,*args):
 m.reg_write(SP,stack);put(stack,end,*args)
 try:m.emu_start(pc,end,count=100000000)
 except Exception:
    print('stop',hex(m.reg_read(PC)),hex(arg(0)));raise
 assert m.reg_read(PC)==end
def w16(a,t):m.mem_write(a,struct.pack('<H',t&65535))
def u16(a):return struct.unpack('<H',rd(a,2))[0]
def sig(d):return {'bytes':len(d),'sha256':sha(d)}
def save(name,v):(w/name).write_bytes((json.dumps(v,indent=2)+'\n').encode())
import math,random
table=0x202dbc80
base=0x2012fa80
def addr(i):return base+(150+i)*712
def pack(x):return struct.pack('<f',x)
def f(x):return struct.unpack('<f',pack(x))[0]
def bits(x):return struct.unpack('<I',pack(x))[0]
def xyz(r):return list(map(bits,r))
def dist(v,player,old=False):
 x,y,z=[f(a-b) for a,b in zip(v,player)]
 sum2=z*z+y*y+x*x
 return f(math.sqrt(f(sum2) if old else sum2))
m.reg_write(UC_X86_REG_FPCW,0x027f)
rng=random.Random(511)
rows=[]
def sample(p,x,y,tail,opening=-1,stale=-1):
 positions=[x,y]+[tail]*30
 put(base+0xe0,*xyz(p));put(0x202db258,17050)
 for i,v in enumerate(positions):
    ent=addr(i)
    put(table+4*i,0 if i==opening else 150+i)
    put(ent+0x118,int(i!=stale))
    put(ent+0xe0,*xyz(v))
    put(ent+0x1a4,0,0)
 def index(old):
    for i in range(32):
        if i in (opening,stale):return i
    return max(range(32),key=lambda i:dist(positions[i],p,old))
 go(0x2001b880)
 a=m.reg_read(AX)
 assert a==index(False),(a,index(False),positions[:2])
 evict=0 if a in (opening,stale) else 150+a
 stamp=get(addr(a)+0x1a4)
 think=get(addr(a)+0x1a8)
 assert (stamp,think)==((17051,9) if evict else (0,0))
 for j in range(32):
    assert get(table+4*j)==(0 if j==opening or j==a==stale else j+150)
    if a!=j:assert not get(addr(j)+0x1a4) and not get(addr(j)+0x1a8)
 rows.append(dict(player=xyz(p),one=xyz(x),two=xyz(y),rest=xyz(tail),opening=opening,stale=stale,original=a,early_round=index(True),evict=evict,stamp=stamp,think=think,clear=int(a==stale)))
z=(0,0,0)
sample(z,z,z,z)
for i in [0,1,7,31]:
 sample(z,(4096,0,0),z,z,i)
 sample(z,(4096,0,0),z,z,-1,i)
sample(z,z,z,z,15,12);sample(z,z,z,z,5,12)
sample(z,(4,6,44),(4,6,44),(4,6,44))
sample((2,3,200),(1,3,201),(3,3,201),(4,5,197))
for i in range(50):
 def v():return tuple(f(rng.uniform(-9000,9000)) for k in range(3))
 sample(v(),v(),v(),v())
near=0
while near<50:
 b=tuple(rng.randint(-4000,4000) for k in range(3))
 old=dist(b,z,True);candidate=dist(b,z)
 if old==candidate:continue
 a=(min(old,candidate),0,0)
 sample(z,a,b,z);sample(z,b,a,z)
 near+=1
assert len(rows)==163
wrong=sum(r['original']!=r['early_round'] for r in rows)
assert wrong==50
print(len(rows),wrong,next(r for r in rows if r['original']!=r['early_round']))
save('QUEUE.json',dict(game=sha(game),fpcw=0x027f,cases=rows,early_round_changes=wrong))
