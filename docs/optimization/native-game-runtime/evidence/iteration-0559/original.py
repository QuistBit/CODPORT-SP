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
w=Path('build/native-game-runtime/iteration-0559')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
basefile=d/'iteration-0558/original.py'
preserved=basefile.read_bytes().replace(b'\r\n',b'\n')
assert pin(preserved)==json.loads((basefile.parent/'MANIFEST.json').read_bytes())['files']['original.py']
env={'__name__':'previous'}
exec(preserved.decode('utf-8-sig').replace('iteration-0558','iteration-0559'),env)
assert (w/'ORIGINAL.json').read_bytes()==(basefile.parent/'ORIGINAL.json').read_bytes().replace(b'\r\n',b'\n')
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
    else:
        assert pc==0x46a5a0;seen.append(('float',arg(1)))
    sp=reg(SP);m.reg_write(PC,get(sp));m.reg_write(SP,sp+4)
for pc in [0x46a5a0,0x469e10,0x20074230,0x45fba0]:m.hook_add(UC_HOOK_CODE,observe,begin=pc,end=pc)
def call(pc):
    fp();seen.clear();m.reg_write(SP,stack);put(stack,end)
    m.emu_start(pc,end,count=20000)
    assert reg(PC)==end and reg(SP)==stack+4,(hex(reg(PC)),hex(reg(SP)))
    return seen.copy()
m.reg_write(BX,3);registeredS=call(0x200742e0)
m.reg_write(BX,3);registeredA=call(0x2005c600)
assert len(registeredS)==9 and dict(registeredS)['goalradius']==0x4005 and all(k!='goalradius' for k,_ in registeredA)
def field(slot,write=False):
    m.reg_write(AX,0x4005);m.reg_write(CX,slot)
    return call(0x20041750 if write else 0x20041a50)
def radius(slot,tag,raw):
    global rowptr
    init(count=0,argc=1,kind=tag,raw=raw)
    p=ent(slot)
    rowptr=heap+0x80000
    m.mem_write(p,bytes(712));w16(p+6,slot);put(p+0x118,1)
    put(p+0x10c,rowptr)
    m.mem_write(rowptr,bytes([0x3f])*128);put(rowptr,p);put(rowptr+24,bits(7.5),bits(56.25))
    before=rd(rowptr,128);body=rd(p,712)
    assert field(slot)==[('float',bits(7.5))] and rd(rowptr,128)==before
    events=field(slot,True)
    assert events in (['set','number'],['set','number','number'])
    after=rd(rowptr,128)
    assert rd(p,712)==body and before[:24]==after[:24] and before[32:]==after[32:]
    a,b=get(rowptr+24),get(rowptr+28)
    assert field(slot)==[('float',a)] and rd(rowptr,128)==after
    return [slot,tag,raw,a,b,len(events)-1]

def pack(a):return pin(json.dumps(a,separators=(',',':')).encode())
authored=[(j,i,int(e['script_radius']),int(e.get('spawnflags')or'0')&1)
    for j in range(len(env['sp'])) for i,e in enumerate(env['entities'](j))
    if e.get('classname','').startswith('actor_') and 'script_radius'in e]
assert len(authored)==199 and sum(v[3]for v in authored)==181 and not any(v[0]==12 for v in authored)
assert len(registeredA)==43
rows=[radius(143,5,v) for j,i,v,f in authored]
i32=[-2147483648,-65537,-1,0,1,3,4,5,16,128,512,1000001,16777215,16777216,16777217,16777219,2147483647]
f32=[bits(v)for v in [-512.,-3.5,-0.,0.,.5,2.,3.75,4.,4.25,8.,16.,31.875,32.,123.806,128.,511.75,512.,10000.,1000016.,1e22]]
f32.extend([1,0x80000001,0x407fffff,0x40800001,0x5f7fffff,0x5f800000,0x7f7fffff,0xff7fffff])
for slot in [0,143,319,941]:
    rows.extend(radius(slot,5,v&0xffffffff) for v in i32)
    rows.extend(radius(slot,4,b) for b in f32)
def f(x):return struct.unpack('<f',struct.pack('<I',x))[0]
def check(rec):
    slot,tag,raw,r,s,n=rec
    val=f(raw)if tag==4 else struct.unpack('<i',struct.pack('<I',raw))[0]
    v=max(4.,f(bits(float(val))))
    try:square=bits(v*v)
    except OverflowError:square=0x7f800000
    assert (r,s,n)==(bits(v),square,1+(val>=0)),(rec,val,v,square)
for rec in rows:check(rec)
assert len(rows)==379
report=dict(registered_actor=len(registeredA),registered_sentient=len(registeredS),field=dict(registeredS)['goalradius'],
    registration=pack([registeredS,registeredA]),authored=pack(authored),maps=len(env['sp']),overrides=len(authored),
    placed=18,spawn_points=181,zero=sum(r[2]==0 for r in authored),pathfinder=0,transactions=len(rows),
    overflow=sum(r[4]==0x7f800000 for r in rows),trace=pack(rows),game=hashlib.sha256(game).hexdigest(),
    engine=hashlib.sha256(image).hexdigest(),scope='Actual GAME registration, native getter and setter 4005 with ENGINE 469E10. Capture registrations and AddFloat at call boundaries. Isolated Sentient rows without Actor pointer. BSP integers replayed as numeric cases, not inferred mission execution.')
env['keep']('RADIUS.json',(json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
env['keep']('radius.bin',b''.join(struct.pack('<6I',*rec)for rec in rows))
print(len(rows),report['overflow'],pin((w/'RADIUS.json').read_bytes()))
