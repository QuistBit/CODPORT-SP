from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0508')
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
from collections import Counter
import itertools
image=Path(sys.argv[2]).read_bytes()
api=Path(sys.argv[2]).with_name('script-api.bin').read_bytes()
fixed=json.loads((ev/'iteration-0079/original-getfloat-contract.json').read_bytes())
assert sha(image)==fixed['decoder_PE']['sha256']
assert sha(api)==fixed['actual_API']['table_sha256'] and len(api)==408
m.mem_map(0x400000,len(image));m.mem_write(0x400000,image)
m.mem_write(0x200e9938,api)
assert get(0x200e9938)==0x469a70 and get(0x200e9964)==0x46a280
actor=heap+0x400000; slot=144
entity=0x2012fa80+slot*712
put(entity+0x108,actor);put(actor,entity)
custom=0x20069ac0;push=0x20069db0
var=actor+0x3000; strings=var+0x200;tls=var+0x600;locale=tls+0x200;ctype=locale+0x100
program=heap+0x20000
put(0xa6cf90,var);put(0x13f9d78,program);put(0x8d8bf8,strings)
put(tls+0x64,locale);put(0x563404,locale);put(locale+0x28,1);put(locale+0x48,ctype)
for v in [9,10,11,12,13,32]:w16(ctype+v*2,8)
assert rd(0x20093f38,9)==b'<custom>\0'
w16(0x202e0672,371)
assert get(0x55b584)==0
bound=[]
def observe(uc,pc,length,data):
 if pc==0x51f7a9:ret(tls)
 elif pc in (0x469a70,0x46a280):
    assert arg(1)==0;events.append('bool' if pc==0x469a70 else 'function')
 elif pc==get(0x200e9a90):
    assert arg(1)==actor+0x248 and arg(2)==371 and get(actor+0x244)==offset
    assert writes[-1]==[0x244,4,offset]
    w16(arg(1),arg(2));events.append('set-string');ret()
 elif pc==get(0x200e99f8):
    assert arg(1)==0x2008d258;events.append('object-error');m.reg_write(PC,end)
 elif pc==0x45d530:
    assert arg(1)&0xffff==1;events.append('release');ret()
 elif pc==0x45ccc0:ret(strings+12)
 elif pc==0x440940:ret(arg(1))
 elif pc in (0x462ec0,0x469ac6,0x46a2c4):
    events.append('argument-error');m.reg_write(PC,end)
 elif pc==0x2004e060:
    events.append('queue')
    assert m.reg_read(SI)==actor and m.reg_read(DI)==state
 elif pc in (0x2004df20,0x2004df80,0x2004dea0):events.append({0x2004df20:'admit',0x2004df80:'prune',0x2004dea0:'reduce'}[pc])
def store(uc,t,a,n,v,d):
 if actor<=a<actor+0x122c:writes.append([a-actor,n,v])
for pc in [0x51f7a9,0x469a70,0x46a280,get(0x200e9a90),get(0x200e99f8),0x45d530,0x45ccc0,0x440940,0x462ec0,0x469ac6,0x46a2c4,0x2004e060,0x2004df20,0x2004df80,0x2004dea0]:
 m.hook_add(UC_HOOK_CODE,observe,begin=pc,end=pc)
m.hook_add(UC_HOOK_MEM_WRITE,store,begin=actor,end=actor+0x122c-1)
def start(n=1,t=5,value=0):
 global events,writes
 events=[];writes=[];put(0xa6cef8,n);put(var,value,t)
def invoke(pc,who=slot):
 go(pc,who)
 if not events[-1].endswith('error'):assert m.reg_read(SP)==stack+4,(events,m.reg_read(SP))
for pc in (push,custom):
 for who in [0,2048,0xffffffff]:
    start(0);invoke(pc,who);assert events==['object-error'] and not writes
def asfloat(x):return struct.unpack('<I',struct.pack('<f',x))[0]
cases=[(5,0,0),(5,1,1),(5,0x80000000,1),(5,0xffffffff,1),
       (4,asfloat(-0.0),0),(4,asfloat(0),0),(4,asfloat(1.25),1),(4,asfloat(-0.01),1)]
cases+=[(1,s,v) for s,v in [('5',1),('-1',1),('+0',0),('  1234xyz',1),('  -.0tail',0),('0.12',0),
 ('-00000',0),('000123',1),('4294967297',1),('4294967296',None),('.5',None),(' ',None),('',None),
 ('false',None),('true',None),(' +1',1),('  -0',0),('-.1',None),('00q',0),('0x15',0)]]
mask_cases=[]
for t,v,want in cases:
 for mask in [0,0x02820011,0xfedcba98,0xffffffff]:
    if t==1:m.mem_write(strings+12,v.encode('ascii')+b'\0')
    start(2,t,1 if t==1 else v);put(actor+0x2d0,mask)
    invoke(push);ok=want!=None
    assert events==['bool']+(['release'] if t==1 else [])+([] if ok else ['argument-error']),(t,v,events)
    final=mask if not ok else (mask&0xfdffffff if want else mask|0x02000000)
    assert get(actor+0x2d0)==final and writes==([[0x2d0,4,final]] if ok else []),(v,mask,hex(final),writes)
    mask_cases.append([t,v,want,mask,final,events])
for pc in (push,custom):
 start(0);invoke(pc);assert events[-1]=='argument-error' and not writes
state=10
start(1,5,111);invoke(custom);assert events==['function','argument-error'] and not writes
print('masks',len(mask_cases))
def load_state(base_rows,queue,alive):
 data=[i for pair in queue for i in pair]
 data+=[0x1234]*(26-len(data))
 put(actor+56,*data,len(queue),*base_rows,*([0xcd]*(6-len(base_rows))),(len(base_rows)-1)&0xffffffff)
 put(actor+0x2a4,alive)
def sample():return rd(actor+56,34*4)+rd(actor+0x2a4,4)
def direct(k):
 m.reg_write(DI,k);m.reg_write(SI,actor);go(0x2004e060)
 assert m.reg_read(SP)==stack+4 and m.reg_read(AX) in [0,1]
 return m.reg_read(AX)
stats={};raw=bytearray();ok_custom=[];rows=[]
prefix=[[],[(1,4)],[(2,8)],[(3,0)],[(1,4),(2,9)]]
for state in range(7,12):
 admission=vec(0x20089f80+20*(state-7),5);prune=vec(0x20089fe8+20*(state-7),5)
 rows.append([state,admission,prune])
 summary=Counter()
 # Root is intentionally not searched. Include every pair above root.
 stacks=[[],[4]]+[[4,i] for i in range(12)]+[[4,i,j] for i,j in itertools.product(range(12),repeat=2)]
 stacks+=[[9,1,7,10,8],[11,8,7,9,10],[4,4,8,1,9,7],[9,9,8,10,8,7],[4,8,10,8,10,8]]
 for st in stacks:
  for q in prefix:
   for alive in [0,1]:
    blocked=any(x in admission for x in st[1:])
    first=next((k for k,x in enumerate(st[1:],1) if x in prune),len(st))
    if first==6 and not blocked:continue
    load_state(st,q,alive);start()
    before=sample()
    answer=direct(state)
    assert answer==int(not blocked)
    after=sample()
    calls=events[:];stores=writes[:]
    assert calls==['queue','admit']+([] if blocked else ['prune']+['reduce']*(len(st)-first+1))
    top=first if answer else len(st)-1
    assert get(actor+0xbc)==(top&0xffffffff) and get(actor+0xa0)<=13
    if not answer:assert before==after and not stores
    else:assert get(actor+0xa4+4*top)==state
    raw+=struct.pack('<2I',state,answer)+before+after
    summary['admitted' if answer else 'blocked']+=1
    summary['pruned']+=0 if blocked else len(st)-first
    summary['reductions']+=calls.count('reduce')
    if state!=10:continue
    offset=(len(raw)//288)*19
    load_state(st,q,alive);put(actor+0x244,123,456)
    start(2,9,program+offset);invoke(custom)
    assert events==['function']+calls+(['set-string'] if answer else [])
    assert writes==stores+([[0x244,4,offset]] if answer else []) and sample()==after
    assert get(actor+0x244)==(offset if answer else 123) and u16(actor+0x248)==(371 if answer else 456)
    if not q and alive and (len(st)<=1 or len(st)==2 or len(st)>3):
        ok_custom.append(dict(input=st,accepted=answer,events=events,stores=stores,commands=vec(actor+56,2*get(actor+0xa0)),stack=vec(actor+0xa4,top+1)))
 stats[state]=dict(summary)
assert len(raw)%288==0
(w/'states.bin').write_bytes(raw)
save('REFERENCE.json',dict(game=sha(game),engine=sha(image),api=sha(api),custom_alias='<custom>',states=rows,
    direct=stats,pairs=len(raw)//288,inputs=sig(raw),receiver_errors=6,missing=2,wrong_function=1,mask=mask_cases,custom_subset=ok_custom,
    controlled=['object and argument error exits','ASCII ctype TLS','string releases and string assignment','virtual program and preexisting state']))
print('samples',len(raw)//288,'custom',len(ok_custom),stats)
