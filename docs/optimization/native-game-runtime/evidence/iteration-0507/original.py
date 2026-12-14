from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0507')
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
from unicorn import UC_HOOK_MEM_READ
from unicorn.x86_const import UC_X86_REG_ECX as CX
from itertools import product
slot=144;entity=0x2012fa80+712*slot
actor=heap+0x400000;sent=actor+0x4000;other=sent+0x1000
add,error=heap+0x600000,heap+0x600010
bits=add+0x1000
put(0x200e997c,add);put(0x200e99f8,error)
put(entity+0x108,actor);put(actor,entity,sent)
put(sent,entity);put(other,0x2012fa80)
put(0x202db258,17050)
put(naddr,9)
def node(p):return base+116*p if p>=0 else 0
def index(n):
 if not n:return -1
 i,r=divmod(n-base,116)
 assert 0<=i<9 and not r
 return i
def octet(p,x):m.mem_write(p,bytes([x]))
for i in range(9):w16(node(i)+0x20,int(i!=8))
for i,e in enumerate([entity,0x2012fa80]):put(e+0xe0,101+100*i,102+100*i,103+100*i)
def cache(s,p,valid,fallback):
 put(s+0x54,node(p));octet(s+0x58,valid);octet(s+0x59,fallback)
def pop(x,n):
 ret(x);m.reg_write(SP,m.reg_read(SP)+n)
def hooks(uc,pc,length,data):
 global answer,tries
 if pc==error:
  assert arg(1)==0x2008d258;events.append('error');m.reg_write(PC,end)
 elif pc==add:
  assert answer is None and arg(1) in (0,1)
  answer=arg(1);events.append('integer');ret()
 elif pc==0x2001d010:
  assert arg(1)==0x2008cfc8;events.append('warning');ret()
 elif pc==0x20058e10:
  assert m.reg_read(AX)==actor;events.append('command')
 elif pc==0x20051b70:
  assert m.reg_read(AX)==0x1ffc and m.reg_read(SI)==node(1)
  assert [arg(i) for i in range(1,6)]==[sent+12,get(sent+24),0x42a00000,0x20051d90,0x20058190]
  events.append('search')
  put(actor+0x7c8,attempts);pop(0,20)
 elif pc==0x200586d0:
  assert m.reg_read(AX)==actor and not m.reg_read(CX) and get(actor+0x7c8)
  tries+=1;assert tries<=attempts
  events.append('try')
  put(actor+0x7c8,attempts-tries)
  if tries==take:put(sent+0x40,node(final))
  ret(int(tries==take))
 elif pc==0x20052270:
  assert [arg(i) for i in range(1,5)]==[node(final),0,0,1]
  assert m.reg_read(AX)==node(final)
  events.append('new');pop(update,16)
 elif pc==0x20057f40:
  assert m.reg_read(DI)==actor and arg(1)==node(1)
  events.append('old');pop(0,4)
 elif pc==0x2004e020:
  assert m.reg_read(AX)==actor and m.reg_read(SI)==2
  events.append('state2');ret()
 elif pc==0x200735d0:
  assert not any(arg(i) for i in range(1,4))
  assert m.reg_read(DI) in (sent,other)
  events.append('own' if m.reg_read(DI)==sent else 'enemy')
 elif pc==0x20071240:
  i=int(m.reg_read(DI)==other)
  assert m.reg_read(AX)==0xfffffffe and m.reg_read(CX)==64
  assert arg(2)==0x43400000 and not any(arg(i) for i in range(3,6))
  assert vec(m.reg_read(SI),3)==[101+i*100,102+i*100,103+i*100]
  found,geometric=queries[i]
  events.append('query'+str(i));put(arg(6),int(geometric>=0));put(arg(1),node(geometric));ret(node(found))
 elif pc==0x20071180:events.append('matrix')
def reads(uc,t,a,n,v,d):
 if actor+0x10fc<=a<actor+0x115c:
  assert n==4;seen.append(a-actor-0x10fc)
def writes(uc,t,a,n,v,d):
 if actor<=a<actor+0x122c or sent<=a<sent+0x200 or other<=a<other+0x200:
  owner,origin=('A',actor) if a<sent else (('S',sent) if a<other else ('E',other))
  stores.append([owner,a-origin,n,index(v) if owner!='A' and a-origin==84 else v])
m.hook_add(UC_HOOK_CODE,hooks)
m.hook_add(UC_HOOK_MEM_READ,reads)
m.hook_add(UC_HOOK_MEM_WRITE,writes)
cant,supp,can=0x20067840,0x20068540,0x20069b30
def invoke(pc,who=slot):
 global events,answer,seen,stores,tries
 events=[];answer=None;seen=[];stores=[];tries=0
 go(pc,who)
 if who==slot:assert answer in (0,1) and m.reg_read(SP)==stack+4
 else:assert answer is None and events==['error'] and not stores
for pc in cant,supp,can:
 for who in 0,2048,0xffffffff:invoke(pc,who)
planes=[]
for code in range(81):
 u=code;expected=[];result=0
 for i in range(4):
  u,j=divmod(u,3);p=actor+0x10fc+i*24
  put(p,(0xfffffff0+i if j else 0));put(p+20,0xffffffff if j==1 else 0)
  if not result:
   expected.append(24*i)
   if j:expected.append(24*i+20)
   result=int(j==2)
 invoke(supp)
 assert result==answer and seen==expected and events==['integer'] and not stores
 planes.append([code,seen,answer])
commands=[]
put(sent+24,0x42800000)
for active,pending,claim,enemy in product([1,4,2],[1,4,2],[0,1],[0,1]):
 work=active==pending==claim==enemy==1
 for attempts,take,final,update,alt in ([(0,0,1,0,0),(0,0,1,0,1),(3,0,1,0,0),(3,1,1,0,1),
   (3,1,2,1,0),(3,2,2,0,0),(3,3,2,1,0),(3,2,-1,0,0)] if work else [(0,0,1,0,0)]):
  put(actor+8,active);put(actor+0xa4,pending)
  put(sent+0x40,node(1) if claim else 0);put(sent+0x34,other if enemy else 0)
  put(actor+0x7d0,alt);put(actor+0x28,17,18);put(actor+0x34,19)
  invoke(cant)
  expect=['command' if 1 in (active,pending) else 'warning']
  if work:
   expect+=['search']+['try']*(take or attempts)
   expect+=['new'] if final!=1 else ['old']+([] if alt else ['state2'])
  assert events==expect+['integer'] and answer==int(work and (final!=1 or alt))
  assert stores==([['A',40,4,100],['A',44,4,17100],['A',52,4,17600]] if update else [])
  commands.append([[active,pending,claim,enemy],[attempts,take,final,update,alt],events,answer,stores])
requests=[]
# initial node, valid flag, fallback byte, controlled search hit and candidate 0
cases=[(-1,0,0,-1,-1),(-1,1,1,-1,2),(1,1,0,-1,-1),(2,1,1,1,1),(3,0,1,-1,-1),
       (8,1,0,3,1),(8,1,0,-1,-1),(4,0,1,2,2),(4,0,0,-1,1)]
for own,enemy,visible in [(cases[0],None,0)]+list(product(cases,cases,[0,1,2])):
 put(sent+52,other if enemy else 0)
 for s,c in ((sent,own),(other,enemy or cases[0])):cache(s,*c[:3])
 queries=(own[3:],enemy[3:] if enemy else (-1,-1))
 put(0x202dc1c4,bits if visible else 0)
 m.mem_write(bits,bytes(12))
 expected=[];order=[];want=[];value=0
 if enemy:
  for i,(tag,c) in enumerate(zip('SE',(own,enemy))):
   expected.append('enemy' if i else 'own')
   p,v,f,hit,candidate=c
   if not v or p in (-1,8):
    expected.append('query'+str(i))
    if hit>=0 or candidate>=0:
     p=hit if hit>=0 else candidate
     order.append([tag,84,4,p])
    v=1;f=int(hit<0)
    order+=[[tag,89,1,f],[tag,88,1,v]]
   want.append([p,v,f])
  a,b=sorted([row[0] for row in want])
  if a>=0:
   if a==b:value=1
   else:
    expected.append('matrix');value=int(visible==2)
    bit=(a*9+b if visible==2 else b*9+a)
    octet(bits+bit//8,1<<(bit%8))
 invoke(can)
 assert events==expected+['integer'] and stores==order and answer==value,(events,expected,stores,order,answer,value)
 for s,row in zip([sent,other],want):assert [index(get(s+84)),*rd(s+88,2)]==row
 requests.append([[own,enemy,visible],events,answer,stores])
proof=dict(original=sha(game),controlled=['VM integer and object error','warning','search/try/new/old/state2 services','nearest geometric selector','fixture states, entities, nodes and matrix'],
    methods=[hex(a) for a in (cant,supp,can)],rejected=9,planes=planes,commands=commands,requests=requests)
save('REFERENCE.json',proof)
print('GAME',len(planes),len(commands),len(requests),'integer counts',sum(t[-1] for t in planes),sum(t[3] for t in commands),sum(t[2] for t in requests))
