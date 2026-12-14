from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0510')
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

from unicorn.x86_const import UC_X86_REG_EBX as BX
def bits(v):return int.from_bytes(struct.pack('<f',v),'little')
def v3(*xyz):return list(map(bits,xyz))
def b8(p):return rd(p,1)[0]
def byte(p,v):m.mem_write(p,bytes([v]))
service=heap+0x1e000
put(0x200a4834,service)
assert get(0x200e9aa0)==0x45ccc0 and get(0x2009a34c)==bits(64)
assert get(0x20294fec)==0
ability=actor+0x5000
catalog=actor+0x6000
target=0x2012fa80+145*712
foe=actor+0x9000
result=actor+0xa000
sentient=actor+0xd000
put(0x2012564c,1,catalog)
put(catalog,ability,ability+0x500)
put(ability+4,strings+0x10);put(ability+0x504,strings+0x30);put(ability+0x500+0x1c4,73)
m.mem_write(strings+0x10,b'none\0');m.mem_write(strings+0x30,b'sample\0')
put(actor+4,sentient);put(sentient,entity,2);put(entity+0x10c,sentient)
w16(entity+6,144);w16(target+6,145);put(foe,target,1)
w16(actor+0xee,632)
put(actor+0xfc,*v3(1.,0.,0.),*v3(0.,-1.,0.),*v3(0.,0.,1.))
focus=v3(5,11,13);flash=v3(-5,-6,-7)
facing=v3(1,0,0)
origin=v3(5,11,13)
contact=v3(12,10,14)
allocations=[]
def fresh(t):
 global row
 row={'order':[]}
 put(0x202db23c,actor);put(0x202db258,t);put(actor+0x11ac,0xffffffff)
 before=get(actor+0xe8)
 go(0x2004c490)
 assert m.reg_read(AX)==actor and get(actor+0x11ac)==t
 assert get(actor+0xe8)==get(actor+0x1a4)==get(actor+0x1c0)==0
 assert row['order']==[['time',0]]
 allocations.append([t,before,get(actor+0xe8)])
 put(actor,entity,sentient);w16(actor+0xee,632)
 put(actor+0xfc,*v3(1.,0.,0.),*v3(0.,-1.,0.),*v3(0.,0.,1.))
 put(sentient+0x34,0);byte(entity+3,4)
def log(*entry):row['order'].append(list(entry))
def stores(uc,t,a,n,v,d):
 if a==actor+0xe8 or a==entity+3: log('time' if a==actor+0xe8 else 'publication',int(v))
def observe(uc,pc,length,data):
 if pc==0x45ccc0:
    assert arg(1)==632 and get(actor+0xe8)==now
    log('asset');ret(strings+0x30)
 elif pc==0x2000af90:log('index')
 elif pc==0x20056120:
    if row['label']=='nested' and 'nested' not in row:
        row['nested']=True
        here=m.reg_read(SP)-8;row['saved_sp']=here+8;row['saved_ax']=m.reg_read(AX)
        put(here,service+0x100,144);m.reg_write(SP,here);m.reg_write(PC,0x20066c80)
        log('nested-enter')
        return
    if row['label']=='nested':
        assert m.reg_read(AX)==actor
        log('nested-return')
    log('prepare')
 elif pc==0x2004fc20:log('flash')
 elif pc==0x2004faa0:log('eye')
 elif pc==0x20045b40:
    assert arg(1)==entity and arg(2) in (7,8)
    key=arg(2)
    log('matrix',key)
    put(arg(3),*v3(0,1,0),0,*v3(1,0,0),0,*v3(0,0,-1),0,*(focus if key==7 else flash),bits(1.))
    ret()
 elif pc==0x200732f0:
    assert m.reg_read(AX)==foe
    log('foe');put(m.reg_read(SI),*enemy);ret()
 elif pc==0x20048900:
    assert b8(entity+3)==1 and m.reg_read(BX)==entity
    log('world')
    row['frame']=vec(arg(1),15)
 elif pc==service+0x100:
    assert m.reg_read(SP)+4==row['saved_sp']
    m.reg_write(SP,row.pop('saved_sp'));m.reg_write(AX,row.pop('saved_ax'));m.reg_write(PC,0x20056120)
 elif pc==service:
    op=arg(1)
    if op==131:
        assert arg(2)==144
        if arg(3)==0x200901d8:
            log('tag',8);ret(8 if tag else 0xffffffff)
        else:
            assert arg(3)==0x2008e164
            log('tag',7);ret(7)
    elif op==59:
        assert arg(5)==144 and arg(6)==0x280e031 and arg(7)==0x200a5aec
        log('trace')
        row['trace']=[vec(arg(3),3),vec(arg(4),3),arg(5),arg(6)]
        frac=bits(1.0 if hit==2047 else 0.25)
        xyz=vec(arg(4),3) if hit==2047 else contact
        put(arg(2),frac,*xyz,*v3(0,0,1),flags,contents,0,hit|(part<<16),0)
        ret()
    elif op==68:
        assert arg(6)==0x400000 and arg(5)==2048
        log('area')
        row['area']=[vec(arg(2),3),vec(arg(3),3),arg(5),arg(6)]
        ret(0)
    else:raise AssertionError((hex(pc),hex(op),hex(arg(0))))
 elif pc==0x20044170:
    assert m.reg_read(DI) and arg(1)==entity and arg(3)==73 and arg(4)==7
    log('segment')
    row['segment']=[vec(m.reg_read(DI),3),vec(arg(2),3),arg(3),arg(4)]
 elif pc==0x20046530:
    log('event',arg(1));m.mem_write(result,bytes(712));ret(result)
 elif pc==0x20074d05:
    log('random');ret(37)
 elif pc==0x20018800:
    log('damage')
    assert arg(1)==target and arg(2)==arg(3)==entity
    row['damage']=[vec(arg(4),3),vec(arg(5),3),*[arg(k) for k in range(6,10)]]
    ret()
 elif pc==get(0x200e99f8):
    assert arg(1)==0x2008d258;log('receiver-error');m.reg_write(PC,end)
 elif pc==0x20056cf4:
    log('shoot-body-boundary');m.reg_write(PC,end)
 else:raise AssertionError(hex(pc))
for addr in (0x45ccc0,0x2000af90,0x20056120,0x2004fc20,0x2004faa0,0x20045b40,0x200732f0,0x20048900,service,service+0x100,0x20044170,0x20046530,0x20074d05,0x20018800,get(0x200e99f8),0x20056cf4):
 m.hook_add(UC_HOOK_CODE,observe,begin=addr,end=addr)
for addr in (actor+0xe8,entity+3):m.hook_add(UC_HOOK_MEM_WRITE,stores,begin=addr,end=addr)
rows=[]
def case(label,t,which='melee',slot=144,tagged=True,to=None,collide=2047,surface=0,body=0,kind=0,hurt=False):
 global now,row,tag,enemy,hit,flags,contents,part
 now=t;tag=tagged;enemy=to;hit=collide;flags=surface;contents=body;part=9
 put(0x202db258,t);put(sentient+0x34,foe if enemy else 0)
 put(target+0x104,foe if kind==1 else 0,foe if kind==2 else 0)
 byte(target+0x129,int(hurt))
 row=dict(label=label,time=t,method=which,previous=get(actor+0xe8),order=[],target=to,hit=collide,surface=surface,contents=body,kind=kind,hurt=hurt)
 if which=='melee':go(0x20066c80,slot,918)
 else:go(0x20056cc0,actor)
 row['after']=get(actor+0xe8)
 if any(k[0]=='event' for k in row['order']):
    row['emitted']=[b8(result+3),b8(result+4),u16(result+8)]
 rows.append(row)
fresh(0)
case('zero',0)
case('first',50)
case('second',50)
case('cross',50,'shoot')
case('shoot',100,'shoot')
case('blocked',100)
case('later',150)
case('invalid',150,slot=2048)
case('vacant',150,slot=131)
fresh(150)
case('tagless',150,tagged=False)
case('target',200,to=v3(8,15,13))
case('coincident',250,to=focus)
case('surface',300,collide=2046,surface=16)
case('contents',350,collide=2046,body=16)
case('world',400,collide=2046)
case('object',450,collide=145)
case('actor',500,collide=145,kind=2,hurt=True)
case('client',550,collide=145,kind=1,hurt=True)

case('nested',600)
put(actor+0x1a4,650,*focus,*v3(1,0,0));put(actor+0x1c0,650,*flash,*v3(0,1,0))
case('cached',650)
case('clear',700,to=v3(-17,-18.5,-25))
a={k['label']:k for k in rows}
assert all(not a[key]['order'] for key in ('zero','second','cross','blocked'))
assert allocations==[[0,0,0],[150,150,0]]
assert a['shoot']['order']==[['time',100],['shoot-body-boundary']]
assert a['vacant']['order']==a['invalid']['order']==[['receiver-error']]
def sequence(k):return [item[0] for item in k['order']]
enters=[k for k in rows if 'trace' in k]
assert len(enters)==14
for k in enters:
 order=sequence(k)
 assert order[:3]==['time','asset','index'] and order.count('time')==1
 assert order[order.index('publication'):][:5]==['publication','world','trace','segment','area']
 assert k['frame'][9:12]==k['trace'][0]==focus==k['segment'][0]
 assert k['frame'][:3]==facing if k['target'] is None else True
 assert k['segment'][1]==(contact if k['hit']!=2047 else k['trace'][1])
 assert k['trace'][2:]==[144,0x0280e031]
 assert k['area'][2:]==[2048,0x400000]
 assert ('event' in order)==(k['hit']!=2047 and not k['surface']&16)
 if 'event' in order:
    assert ['event',166 if k['kind'] else 167] in k['order']
    assert k['emitted'][0]==1
 assert ('damage' in order)==k['hurt']
 if k['hurt']:assert k['damage']==[facing,contact,75,0,7,0]
assert sequence(a['tagless']).count('eye')==2 and sequence(a['tagless']).count('matrix')==1
assert sequence(a['cached']).count('matrix')==0 and a['cached']['trace']==a['first']['trace']
assert a['coincident']['frame'][:3]==[0]*3
assert sequence(a['nested'])[3:6]==['nested-enter','nested-return','prepare']
assert sequence(a['nested']).count('world')==1
counts=dict(Counter(x for r in rows for x in sequence(r)))
save('REFERENCE.json',dict(game=sha(game),engine=sha(image),api=sha(api),allocations=allocations,rows=rows,counts=counts,
    controlled=['identity and table payload, script string lookup','time and poses, enemy sample',
       'point and area results, event allocator, random, damage callback','shoot path stopped at first post-stamp instruction']))
print(len(rows),counts)
