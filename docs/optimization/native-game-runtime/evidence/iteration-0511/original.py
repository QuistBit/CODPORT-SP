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
assert [get(a) for a in (0x200e994c,0x200e9950,0x200e9948)]==[0x469f50,0x469eb0,0x469e10]
assert rd(0x2009671c,5)==b'none\0'
assert rd(0x2008cf90,16)==b'tag_weapon_left\0' and rd(0x20095014,17)==b'tag_weapon_right\0'
asset=actor+0x8000;table=asset+0x1000;item=asset+0x2000
put(0x2012564c,1,table);put(table,asset,asset+0x500)
put(asset+4,strings+4);put(asset+0x504,strings+36)
tokens={'none':0,'NoNe':2,'sample':4,'SAMPLE':6,'left':8,'right':10,'LEFT':12,'other':14,'':16,'missing':18}
# Reserve a nonzero token for "none", too.
tokens['none']=20;put(asset+4,strings+164)
for key,tok in tokens.items():m.mem_write(strings+4+8*tok,key.encode()+b'\0')
w16(0x202e05e0,tokens['left']);w16(0x202e060e,tokens['right'])
put(0x202db258,17050);w16(entity+6,slot)
owner=v3(4.,6.,8.);point=v3(25.25,-8.5,26.)
put(entity+0xe0,*owner);put(entity+0xb4,0);put(entity+0xc0,bits(72))
def watch(uc,pc,length,data):
    if pc in (0x469eb0,0x469f50,0x469e10):
        row['order'].append([hex(pc),arg(1)]);return
    if pc==0x2000af90:
        row['order'].append(['lookup']);return
    if pc==0x2001bca0:
        assert m.reg_read(AX)==entity and arg(1)==1 and arg(2) in (0,0x2008cf90,0x20095014)
        row['order'].append(['item',arg(1),{0:'',0x2008cf90:'left',0x20095014:'right'}[arg(2)]])
        ret(item);return
    if pc==0x2001e640:
        row['order'].append(['warning']);ret();return
    if pc==0x2004ad70:ret(arg(1));return
    if pc in (0x200e99f8,get(0x200e99f8)):err='receiver'
    elif pc==get(0x200e99ec):err='registry'
    elif pc in (0x469ef4,0x469e80,0x462ec0,0x440940):err='argument'
    else: raise AssertionError(hex(pc))
    row['error']=err;m.reg_write(PC,end)
def writes(uc,kind,ptr,n,v,data):
    assert ptr-item in (0x18,0x2c,0x30,0x34)
    row['order'].append(['write',ptr-item])
for pc in [0x469eb0,0x469f50,0x469e10,0x2000af90,0x2001bca0,0x2001e640,0x2004ad70,get(0x200e99f8),get(0x200e99ec),0x469ef4,0x462ec0,0x440940]:
    m.hook_add(UC_HOOK_CODE,watch,begin=pc,end=pc)
m.hook_add(UC_HOOK_MEM_WRITE,writes,begin=item,end=item+711)
rows=[]
def case(key,hand='right',speed=0,kind=5,count=3,receiver=144):
    global row
    row=dict(key=key,hand=hand,speed=speed,kind=kind,count=count,receiver=receiver,order=[],error=None)
    m.mem_write(item,bytes(712));put(item+0xe0,*point)
    put(0xa6cef8,count);put(0xa6cf90,var);put(var,tokens[key],1)
    put(var-8,tokens[hand],1);put(var-16,(bits(speed) if kind==4 else speed&0xffffffff),kind)
    go(0x200678b0,receiver)
    row['velocity']=vec(item+0x2c,3);row['time']=get(item+0x18)
    rows.append(row)
case('none',count=1)
case('NoNe',count=2)
case('sample',count=1)
case('sample',count=2)
case('sample',receiver=145)
case('none',receiver=2048)
case('missing')
case('')
for hand in ('left','right','LEFT','other',''):
    for speed,kind in [(0,5),(-0.,4),(12,5),(-17,5),(47.25,4)]:
        case('sample',hand,speed,kind)
case('SAMPLE','left',9,5,4)

case('sample','other',speed=9,count=0)
case('none','',speed=5,count=4)
case('SAMPLE','other',speed=9.75,kind=4)
case('sample','right',speed=0.25,kind=4)
assert len(rows)==38
for row in rows:
    order=row['order']
    if row['receiver']!=144:
        assert row['error']=='receiver' and not order
        continue
    assert order[:2]==[['0x469f50',0],['0x469eb0',0]]
    if row['key'].lower()=='none':
        assert len(order)==2 and not row['error'] and not row['time']
        continue
    if row['count']<3:
        assert row['error']=='argument' and not row['time']
        continue
    assert order[2:5]==[['0x469eb0',1],['0x469e10',2],['lookup']]
    if row['key'] in ('missing',''):
        assert row['error']=='registry' and not row['time']
        continue
    tag=row['hand'] if row['hand'] in ('left','right') else ''
    assert order[5]==['item',1,tag]
    assert [a[1] for a in order[6:]]==([44,48,52,24] if row['speed'] else [52,48,44,24])
    assert row['time']==17050
counts=dict(Counter('row' if k['time'] else k['error'] or 'none' for k in rows))
assert counts==dict(row=28,receiver=2,argument=3,registry=2,none=3)
save('REFERENCE.json',dict(game=sha(game),engine=sha(image),api=sha(api),counts=counts,owner=owner,point=point,rows=rows,
    controlled=['string table and tokens','Actor and two-row registration','2001BCA0 result item location','warning and error exits']))
print(len(rows),counts)
