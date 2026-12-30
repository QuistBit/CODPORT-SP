from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0517')
base=0x200ea5d0
mapped=0x201245d0
naddr=0x200ea5c8
def go(pc,*args):
 m.reg_write(SP,stack);put(stack,end,*args)
 try:m.emu_start(pc,end,count=5000)
 except Exception:
    print('stop',hex(m.reg_read(PC)),hex(arg(0)));raise
 assert m.reg_read(PC)==end,hex(m.reg_read(PC))
def w16(a,t):m.mem_write(a,struct.pack('<H',t&65535))
def u16(a):return struct.unpack('<H',rd(a,2))[0]
def sig(d):return {'bytes':len(d),'sha256':sha(d)}
def save(name,v):(w/name).write_bytes((json.dumps(v,indent=2)+'\n').encode())
from unicorn.x86_const import UC_X86_REG_FPTAG,UC_X86_REG_MXCSR
image=Path(sys.argv[2]).read_bytes()
api=Path(sys.argv[2]).with_name('script-api.bin').read_bytes()
fixed=json.loads((ev/'iteration-0079/original-getfloat-contract.json').read_bytes())
assert sha(image)==fixed['decoder_PE']['sha256']
assert sha(api)==fixed['actual_API']['table_sha256'] and len(api)==408
m.mem_map(0x400000,len(image));m.mem_write(0x400000,image)
m.mem_write(0x200e9938,api)
from unicorn.x86_const import UC_X86_REG_EAX as AX,UC_X86_REG_ECX as CX
methods={}
for i,name,record,entry in [(1,'setmode',0x2008a9b8,0x200333f0),(4,'settargetentity',0x2008a9c8,0x20033550),
                           (5,'useturret',0x20089648,0x20068a00),(6,'getturret',0x20089688,0x20069080),
                           (9,'cleartargetentity',0x2008a9d0,0x20033600),(10,'stopuseturret',0x20089650,0x20068ac0)]:
    tag,pc=vec(record,2)
    assert rd(tag,24).split(b'\0')[0].decode('ascii')==name and entry==pc
    methods[i]=[name,pc]
actor=heap+0x200000
sentient=actor+0x2000
obj=actor+0x3000
var=actor+0x5000
pool=actor+0x8000
def ent(i):return 0x2012fa80+712*i
def slot(x):
    if not x:return -1
    assert (x-ent(0))%712==0
    return (x-ent(0))//712
strings=['auto_ai','auto_nonai','manual','manual_ai','AUTO_AI','none']
modes=[3,2,0,1,-1,-1]
put(0x8d8bf8,pool)
for j,label in enumerate(strings):
    if j<4:
        start=(0x2002f7dd,0x2002f7f0,0x2002f806,0x2002f819)[j]
        pc=(0x2002f7f5,0x2002f80b,0x2002f81e,0x2002f831)[j]
        assert rd(start,1)==b'\x68' and rd(get(start+1),20).split(b'\0')[0].decode()==label
        assert rd(pc,2)==b'\x66\xa3' and get(pc+2)==0x202e065c+2*j
        w16(get(pc+2),16+j*4)
    m.mem_write(pool+(16+j*4)*8+4,label.encode()+b'\0')
def stop(error):
    errors.append(error);m.reg_write(PC,end);m.emu_stop()
def trace(uc,pc,size,u):
    if pc in (0x469eb0,0x46a310,0x46a560,0x46a630,0x20022d60,0x20022cd0,0x20022a60,0x2006be40):
        calls.append('%X'%pc)
    if pc==0x46a630:reply.append([arg(1),arg(2)]);ret(0)
    if pc==0x2006be40:stop('downstream')
    if pc==0x2004ad70 or pc==get(0x200e9aa0):ret(heap+0x400)
    if pc==0x46a960:stop('method')
    if pc==0x46aa40:stop('argument')
    if pc==0x46aa90:stop('receiver')
    if pc in (0x462ec0,0x440940):stop('value')
def write(uc,ty,address,size,value,u):
    if address==actor+0x11b0 or obj<=address<obj+0xb0:
        assert size==4
        stores.append([len(calls),-1 if address==actor+0x11b0 else address-obj,value&0xffffffff])
m.hook_add(UC_HOOK_CODE,trace)
m.hook_add(UC_HOOK_MEM_WRITE,write,begin=actor,end=obj+0xb0)
def state():
    return [slot(get(actor+0x11b0)),get(obj+8),slot(get(obj+0x10)),slot(get(obj+0x14)),get(obj+0x24)]
def install(prior,occupied,mode,target,active,now=17050):
    m.mem_write(actor,bytes(0x3400))
    for j in (0,144,145,146,147):
        m.mem_write(ent(j),bytes(712));w16(ent(j)+6,j)
    put(actor,ent(144),sentient)
    put(ent(144)+0x108,actor);put(ent(145)+0x114,obj)
    put(ent(145)+0xf8,occupied if occupied>=0 else 2047)
    m.mem_write(ent(145)+0x12a,bytes([int(occupied>=0)]))
    put(actor+0x11b0,ent(prior) if prior>=0 else 0)
    put(obj+8,0x548|mode)
    put(obj+0x10,ent(target) if target>=0 else 0)
    put(obj+0x14,ent(active) if active>=0 else 0)
    put(obj+0x24,1230)
    put(0x202db258,now)
def original(k,value,mode=3,prior=-1,occupied=-1,target=-1,active=146,invalid='',extra=0):
    global calls,stores,errors,reply
    calls=[];stores=[];errors=[];reply=[]
    install(prior,occupied,mode,target,active)
    for j in range(len(strings)):w16(pool+(16+j*4)*8,50)
    n=int(k in (1,4,5))
    receiver=144 if k in (5,6,10) else 145
    if invalid=='receiver':receiver=147
    if invalid=='nonobject':put(ent(145)+0x114,0)
    if k==1:put(var,16+value*4,1)
    if k in (4,5):
        identifier=47
        put(var,identifier,7)
        w16(0x9a8e68+12*identifier,20)
        w16(0x9a8e6a+12*identifier,value)
        put(0x9a8e6c+12*identifier,13|(256 if invalid=='class' else 0))
    if invalid=='type':put(var,0,0)
    put(0xa6cf90,var);put(0xa6cef8,n+extra);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0)
    put(0xa68e68,var+0x400);put(var+8,0,0);put(var-8,777,5)
    before=state()
    go(methods[k][1],receiver)
    if k==5 and not errors:
        top=get(0xa6cf90);assert get(top+4)==5 and get(top) in (0,1)
        reply=[get(top)]
    return dict(method=k,argument=value,receiver=receiver,occupied=occupied,before=before,after=state(),invalid=invalid,extra=extra,
                calls=calls,stores=stores,errors=errors,result=reply)
rows=[]
def check(*args,**kwargs):
    r=original(*args,**kwargs)
    rows.append(r);return r
for mode in range(4):
    for j,bits in enumerate(modes):
        r=check(1,j,mode=mode,target=0)
        if bits<0:assert r['errors']==['method'] and not r['stores']
        else:assert r['stores']==[[1,8,0x548|bits]]
    for t in (0,144,145,146,147):
        r=check(4,t,mode=mode,target=147)
        assert r['stores']==[[1,16,ent(t)]] and r['after'][3:]==[146,1230] and not r['errors']
        r=check(9,0,mode=mode,target=t)
        assert r['stores']==[[0,16,0]] and r['after'][3:]==[146,1230] and not r['errors']
    for prior in (-1,145):
        for occupant in (-1,144,147):
            r=check(5,145,mode=mode,prior=prior,occupied=occupant)
            ok=occupant==-1 or (prior==145 and occupant==144)
            assert r['result']==[int(ok)] and r['after'][0]==(145 if ok else -1)
            assert r['stores']==[[len(r['calls'])-1,-1,ent(145) if ok else 0]]
            r=check(6,0,mode=mode,prior=prior,occupied=occupant)
            assert r['result']==([[145,0]] if prior==145 and occupant==144 else []) and not r['stores']
            r=check(10,0,mode=mode,prior=prior,occupied=occupant)
            if prior==145 and occupant==144:assert r['errors']==['downstream']
            else:assert not r['errors'] and r['stores']==[[0,-1,0]]
for k,v in [(1,0),(4,0),(5,145),(6,0),(9,0),(10,0)]:
    r=check(k,v,invalid='receiver');assert r['errors'] and not r['stores']
    r=check(k,v,extra=1);assert not r['errors']
    if k in (4,5):
        for why in ('class','type'):
            r=check(k,v,invalid=why);assert r['errors'] and not r['stores']
r=check(5,145,invalid='nonobject');assert r['errors'] and not r['stores']
later=[]
for prev in (-1,146):
    for nextslot in (146,147):
        for now in (17050,17100):
            install(-1,-1,0,nextslot,prev,now)
            stores=[];calls=[];errors=[];before=state()
            m.reg_write(AX,ent(145));m.reg_write(CX,ent(nextslot));m.reg_write(SP,stack);put(stack,end,1)
            m.emu_start(0x20021940,0x20021962,count=20)
            assert m.reg_read(PC)==0x20021962
            assert state()==[-1,0x548 if prev==nextslot else 0x540,nextslot,nextslot,1230 if prev==nextslot else now]
            later.append(dict(before=before,after=state(),now=now,stores=stores))
summary=dict(methods=len(rows),errors=sum(bool(x['errors']) for x in rows),later=len(later),stores=sum(len(x['stores']) for x in rows))
save('ORIGINAL.json',dict(game=sha(game),engine=sha(image),api=sha(api),methods=methods,strings=strings,summary=summary,rows=rows,later=later,
    controlled=['Actor, entities, Sentient without current enemy','object occupancy and initial cells','string and object records, reference counts','entity return boundary and terminal errors','stop before occupied state release','controller prefix through 20021962 only']))
print(summary)
