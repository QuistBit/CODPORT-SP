from pathlib import Path
import sys,hashlib,json,struct
from unicorn.x86_const import UC_X86_REG_EDI as DI,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0500/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(src.decode().split('table=vec(')[0])
w=Path('build/native-game-runtime/iteration-0521')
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

from unicorn.x86_const import UC_X86_REG_ECX as CX,UC_X86_REG_EBX as BX
prior=json.loads(pinned(519,'ORIGINAL.json'))
assert prior['game']==sha(game) and prior['engine']==sha(image) and prior['api']==sha(api)
tables=[0x2008a660,0x2008a668,0x2008a690,0x2008a698,0x2008a6a0]
names=['startenginesound','stopenginesound','setturrettargetvec','setturrettargetent','clearturrettarget']
methods={}
for a,n in zip(tables,names):
    label,pc=vec(a,2)
    assert rd(label,32).split(b'\0')[0].decode('ascii').lower()==n
    methods[n]=[hex(a),hex(pc)]
    if n in prior['methods']:assert methods[n]==prior['methods'][n]
assert get(0x2009a1bc)==0
ent=lambda i:0x2012fa80+712*i
row=lambda n:0x200b9abc-0x154+n*0x218
assert row(0)+0x1c4==0x200b9b2c and row(32)+0x1c4==0x200bde2c
var=heap+0x200000
point=var+0x200
service=heap+0x880
e=ent(144)
r=row(0)
put(0x200a4834,service)
triples=[(1,2,-3),(-0.25,2.5,65535.5),(0,0,0)]
def binary(v):return list(struct.unpack('<III',struct.pack('<fff',*v)))
def fp():
    m.reg_write(UC_X86_REG_FPCW,0x27f);m.reg_write(UC_X86_REG_FPTAG,0xffff);m.reg_write(UC_X86_REG_MXCSR,0x1f80)
def trace(uc,pc,size,u):
    if pc==service:
        assert arg(1)==66
        calls.append('link'+str((arg(2)-ent(0))//712));return ret()
    if pc in (0x46a310,0x46a1b0):
        calls.append(('ref' if pc==0x46a310 else 'vec')+str(arg(1)));return
    if pc in (0x440940,0x2004ad70):return ret(heap+0x300)
    failure={0x46a960:'receiver',0x46aa40:'class',0x46a3ed:'missing_entity',0x46a33a:'type_entity',
             0x46a20c:'missing_vector',0x46a1d6:'type_vector',0x46a394:'nonentity_object'}[pc]
    calls.append(failure);m.reg_write(PC,end);m.emu_stop()
for pc in [service,0x46a310,0x46a1b0,0x440940,0x2004ad70,0x46a960,0x46aa40,0x46a3ed,0x46a33a,0x46a20c,0x46a1d6,0x46a394]:
    m.hook_add(UC_HOOK_CODE,trace,begin=pc,end=pc)
def written(uc,kind,addr,size,value,u):
    if active:
        assert size==4 and not ((addr-r)&3)
        stores.append((addr-r)//4)
m.hook_add(UC_HOOK_MEM_WRITE,written,begin=r,end=row(32)-1)
active=False
def snapshot():
    return vec(r+0x188,8)+[get(r+0x1c0)]
def case(kind,health=0,target=145,vector=0,mode='',speaker=144,extra=0,alternate=None):
    global calls,stores,active
    f=kind-7
    name=names[f]
    n=2 if kind==10 else 1 if kind==9 else 0
    inputs=triples[vector]
    m.mem_write(e,bytes(712));m.mem_write(r,bytes(0x218))
    w16(e+6,144);w16(e+0x12e,2 if mode=='class' else 1);w16(0x202e061c,1)
    put(e+0x110,0 if mode=='absent' else r);put(e+0x1d8,health&0xffffffff)
    put(r+0x154,144);put(r+0x188,0,2047,*binary((11,12,13)),*binary((14,15,16)))
    put(r+0x1c0,int(kind!=7),146,147)
    start=snapshot()
    if target!=144 and target<2048:w16(ent(target)+6,alternate if alternate is not None else target)
    obj=15;table=0x9a8e68+12*obj
    w16(table+2,target);put(table+4,(14 if mode=='object' else 13)|(3<<8 if mode=='node' else 0))
    if mode=='argc':n=0
    if mode=='short':n=1
    put(0xa6cf90,var);put(0xa6cef8,n+extra);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0)
    put(point,*binary(inputs));put(var-24,0,6,0,6,point,6 if mode=='number' else 3)
    if kind==10:put(var,obj,6 if mode=='wrong' else 7)
    else:put(var,point,6 if mode=='number' else 3)
    fp();calls=[];stores=[];active=True
    go(int(methods[name][1],16),speaker)
    active=False
    accepted=not calls or calls[-1] in ('vec0','vec1')
    final=snapshot()
    if kind<=8:assert final[:8]==start[:8] and final[8]==(kind==7 if accepted else start[8])
    if kind==11:assert final==([0,2047]+6*[0]+[1] if accepted else start)
    if kind in (9,10):
        if accepted:
            assert final==[1,2047 if kind==9 else alternate if alternate is not None else target]+(binary(inputs)+[0]*3 if kind==9 else [0]*3+binary(inputs))+[1]
        elif 'vec0' in calls or 'vec1' in calls:assert final==[1,2047 if kind==9 else target]+start[2:]
        else:assert final==start
    return dict(kind=kind,health=health,target=target,vector=vector,mode=mode,extra=extra,speaker=speaker,
        alternate=alternate,accepted=int(accepted),calls=calls,stores=stores,after=final)
cases=[]
for k in range(7,12):
    for h in (-1,0,1,2147483647):
        for extra in (0,2):cases.append(case(k,h,extra=extra))
    for mode in ('class','absent'):cases.append(case(k,9,mode=mode))
    cases.append(case(k,9,speaker=2048))
for k in [9,10]:
    for v in [1,2]:cases.append(case(k,7,vector=v))
    for mode in ['argc','number']+(['short','node','object','wrong'] if k==10 else []):cases.append(case(k,7,mode=mode))
    cases.append(case(k,0,mode='argc'))
for target in [0,144,1021,2046,2047,2048,65535]:cases.append(case(10,9,target=target))
cases.append(case(10,9,alternate=149))
print(len(cases),sum(a['accepted'] for a in cases),[(i,a['calls']) for i,a in enumerate(cases) if i>=58])

from unicorn import UC_HOOK_MEM_READ
def read_ref(uc,kind,addr,size,value,u):
    if active:
        assert size==4 and not ((addr-r)&3)
        reads.append((addr-r)//4)
m.hook_add(UC_HOOK_MEM_READ,read_ref,begin=r,end=row(32)-1)
retirement=[]
for vacancy in (0x0,0x55555555,0xffffffff):
    for target in (0,145,2046,147):
        w16(ent(145)+6,target)
        expected=[]
        for i in range(32):
            a=row(i);m.mem_write(a,bytes(0x218))
            used=not (vacancy>>i&1)
            put(a+0x154,144+i if used else 2047)
            put(a+0x188,1,target if i%2 else 1,*binary((1,2,3)),*binary((4,5,6)))
            put(a+0x1c4,target if i%3 else 2,target if i%5 else 3)
            for off in (0x1c4,0x1c8,0x18c):
                if used and get(a+off)==target:expected.append((a-r+off)//4)
        control=bytearray(rd(r,32*0x218))
        for idx in expected:struct.pack_into('<I',control,4*idx,2047)
        reads=[];stores=[];calls=[];active=True;m.reg_write(CX,ent(145))
        go(0x2003e940);active=False
        assert stores==expected and bytes(control)==rd(r,32*0x218)
        assert len(reads)==32+3*(32-vacancy.bit_count())
        retirement.append(dict(vacancy=vacancy,target=target,reads=len(reads),stores=len(stores),target_changes=sum(i%134==99 for i in stores)))
print('retire',[(q['reads'],q['stores'],q['target_changes']) for q in retirement[::4]])
sound=[]
for h in (-1,0,1,7):
    for on in (0,1):
        for mask in range(4):
            m.mem_write(e,bytes(712));m.mem_write(r,bytes(0x218));fp()
            w16(e+6,144);put(e+0x110,r);put(e+0x1d8,h&0xffffffff)
            put(r+0x154,144);w16(r+0x158,0)
            m.mem_write(0x200b4f40,bytes(range(11,17)))
            put(r+0x1c0,on,146 if mask&1 else 2047,147 if mask&2 else 2047,*binary((0.375,0.625,0)))
            for slot in (146,147):
                w16(ent(slot)+4,0x3333);put(ent(slot)+0x90,0x44444444)
            calls=[];stores=[];m.reg_write(BX,e)
            go(0x2003d4f0)
            assert calls==['link'+str(146+i) for i in range(2) if mask>>i&1]
            children=[[u16(ent(slot)+4),get(ent(slot)+0x90)] for slot in (146,147)]
            for i,(pair,ratio) in enumerate(children):
                assert [pair,ratio]==(([0xc0b+514*i,get(r+0x1cc+i*4)] if h>0 and on else [0,0]) if mask>>i&1 else [0x3333,0x44444444])
            sound.append(dict(health=h,enabled=on,mask=mask,calls=calls,children=children))
report={'game':sha(game),'engine':sha(image),'api':sha(api),'methods':methods,'cases':cases,'retirement':retirement,'helpers':sound}
save('ORIGINAL.json',report)
print('helpers',len(sound),sum(len(s['calls']) for s in sound))
