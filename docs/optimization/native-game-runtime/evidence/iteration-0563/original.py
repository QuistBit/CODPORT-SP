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
w=Path('build/native-game-runtime/iteration-0563')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

p=d/'iteration-0562/original.py'
preserved=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(preserved).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
exec(preserved.decode('utf-8-sig').replace('iteration-0562','iteration-0563'),{'__name__':'sources'})
assert [get(0x20089264+i)for i in(4,8,12,16)]==[0x18,3,0x20074230,0]
assert textat(get(0x20089264))=='goalradius'
assert [get(i)for i in (0x200e9980,0x200e9948,0x200e9a18,0x200892c8,0x2009a1bc)]==[0x46a5a0,0x469e10,0x45fba0,0x40800000,0]
seen=[]
def observe(cpu,pc,n,d):
    if pc==0x469e10:
        assert arg(1)==0;seen.append('number');return
    if pc==0x20074230:
        assert arg(1)==rowptr and arg(2)==5;seen.append('set');return
    if pc==0x45fba0:
        assert arg(1)==3;seen.append((textat(arg(2)),arg(3)))
    elif pc==0x469b20:
        assert arg(1)==0;seen.append('integer');return
    elif pc==0x46a580:seen.append(('int',arg(1)))
    else:
        assert pc==0x46a5a0;seen.append(('float',arg(1)))
    sp=reg(SP);m.reg_write(PC,get(sp));m.reg_write(SP,sp+4)
for pc in [0x46a5a0,0x469e10,0x20074230,0x45fba0,0x469b20,0x46a580]:m.hook_add(UC_HOOK_CODE,observe,begin=pc,end=pc)
def call(pc):
    fp();seen.clear();m.reg_write(SP,stack);put(stack,end)
    m.emu_start(pc,end,count=20000)
    assert reg(PC)==end and reg(SP)==stack+4,(hex(reg(PC)),hex(reg(SP)))
    return seen.copy()
m.reg_write(BX,3);registeredS=call(0x200742e0)
m.reg_write(BX,3);registeredA=call(0x2005c600)
assert len(registeredS)==9 and dict(registeredS)['goalradius']==0x4005 and all(k!='goalradius' for k,_ in registeredA)
assert get(0x200e993c)==0x469b20 and get(0x200e997c)==0x46a580
assert get(0x2009a1b0)==bits(180.)
def field(slot,index,write=False):
    m.reg_write(AX,0x4000+index);m.reg_write(CX,slot)
    return call(0x20041750 if write else 0x20041a50)
def simple(slot,index,tag,raw):
    global rowptr
    init(count=0,argc=1,kind=tag,raw=raw)
    p=ent(slot)
    rowptr=heap+0x80000
    m.mem_write(p,bytes(712));w16(p+6,slot);put(p+0x118,1)
    put(p+0x10c,rowptr)
    m.mem_write(rowptr,bytes([0x3f])*128);put(rowptr,p)
    row=0x20089200+index*20
    off=get(row+4)
    name='int'if index==1 else'float'
    assert off=={1:0x28,2:0x2c,6:0x24}[index]
    assert get(row+8)==(0 if index==1 else 3)
    assert get(row+12)==(0x200742a0 if index==6 else 0)and get(row+16)==0
    before=rd(rowptr,128);body=rd(p,712)
    assert field(slot,index)==[(name,0x3f3f3f3f)] and rd(rowptr,128)==before
    events=field(slot,index,True)
    assert events==['integer'if index==1 else'number'],events
    after=rd(rowptr,128)
    assert rd(p,712)==body and before[:off]==after[:off] and before[off+4:]==after[off+4:]
    a=get(rowptr+off)
    assert field(slot,index)==[(name,a)] and rd(rowptr,128)==after
    return [slot,index,tag,raw,a]

assert dict(registeredS)['threatbias']==0x4001 and 'threatbias' not in dict(registeredA)
import re,zipfile,math
literal=rb'\.\s*threatbias\s*=\s*([+-]?\d+(?:\.\d+)?)\s*;'
with zipfile.ZipFile(Path(sys.argv[3])/'pak4.pk3') as z:
 hits=[(k,i,v[1].decode())for k in sorted(z.namelist())if k.lower().endswith('.gsc')for i,l in enumerate(z.read(k).splitlines(),1) if(v:=re.search(literal,l.split(b'//')[0],re.I))]
 sources={k:hashlib.sha256(z.read(k)).hexdigest()for k,_,_ in hits}
assert len(hits)==25 and len(sources)==6 and ('maps/pathfinder.gsc',11,'-150')in hits
values=[(4,bits(float(t))) if '.' in t else (5,int(t)&0xffffffff) for _,_,t in hits]
extra=[(5,v&0xffffffff)for v in [0,1,-1,2147483647,-2147483648,16777217,-16777217,1065353216,-150]]
extra.extend((4,bits(v))for v in [0.,-0.,.75,-.75,-150.875,150.875,16777217.,2147483520.,-2147483648.,-2147483520.])
extra.extend((4,x)for x in [1,0x80000001,0x3f7fffff,0xbf7fffff])
rows=[]
for slot in (0,143,178,560,941):
    for tag,raw in values+extra:
        rec=simple(slot,1,tag,raw)
        expected=raw if tag==5 else int(struct.unpack('<f',struct.pack('<I',raw))[0])&0xffffffff
        assert rec[-1]==expected
        rows.append(rec)
assert len(rows)==240
data=b''.join(struct.pack('<5I',*rec)for rec in rows)
def digest(b):return hashlib.sha256(b).hexdigest()
def compact(items):return digest(json.dumps(items,separators=(',',':')).encode())
report=dict(game=digest(game),engine=digest(image),sources=sources,literal_count=len(hits),literal_set=compact(hits),
    registration=compact([registeredS,registeredA]),field=0x4001,offset=0x28,transactions=len(rows),trace=compact(rows),private=digest(data),
    scope='GAME registration 200742E0, 20041750, 20041A50, actual ENGINE 469B20 and capture at AddInt. One synthetic sentient layout per slot, no AI decisions. Values from literal text matches supply numeric inputs only. No path execution inferred.')
for name,body in [('bias.bin',data),('BIAS.json',(json.dumps(report,indent=2,sort_keys=True)+'\n').encode())]:
    dest=w/name
    if not dest.exists():dest.write_bytes(body)
    assert dest.read_bytes()==body
print(len(rows),report['literal_count'],digest(body))


from unicorn.x86_const import UC_X86_REG_ESI as SI,UC_X86_REG_EDI as DI
def check_birth(index):
    pool=heap+0x80000
    put(0x202db238,pool);put(0x202db258,5000)
    m.mem_write(pool,b'\x41'*(36*96))
    for j in range(36):put(pool+j*96+92,0xffffffff if j==index else 8+j)
    before=rd(pool,36*96);p=ent(0);client=heap+0x30000
    m.mem_write(p,bytes(712));w16(p+6,0)
    fp();m.reg_write(SP,stack);m.reg_write(SI,p);m.reg_write(BX,client)
    m.emu_start(0x2001486b,0x200148b0,count=4000)
    assert reg(PC)==0x200148b0 and reg(SP)==stack
    address=pool+index*96
    assert reg(DI)==address==get(p+0x10c) and get(p+0x104)==client
    after=rd(pool,36*96)
    assert before[:index*96]==after[:index*96] and before[(index+1)*96:]==after[(index+1)*96:]
    expected=bytearray(96)
    for off,value in [(0,p),(4,2),(0x2c,bits(1.)),(0x5c,5000)]:struct.pack_into('<I',expected,off,value)
    assert rd(address,96)==expected
    assert field(0,1)==[('int',0)] and field(0,2)==[('float',bits(1.))]
    assert rd(address,96)==expected
    return [index,get(address+4),get(address+0x28),get(address+0x2c)]
births=[check_birth(i)for i in range(36)]
birth_report=dict(game=report['game'],allocated=36,team=2,threatbias=0,scariness=bits(1.0),observations=compact(births),
    scope='GAME 2001486B to 200148B0 includes the entire 20072E90 Sentient allocator. One free nonzero-filled row among 36, slot zero. Compare all 96 bytes, check both getters, no further spawn behavior implied.')
dest=w/'BIRTH.json'
birth_body=(json.dumps(birth_report,indent=2,sort_keys=True)+'\n').encode()
if not dest.exists():dest.write_bytes(birth_body)
assert dest.read_bytes()==birth_body
print(birth_report['allocated'],digest(birth_body))
