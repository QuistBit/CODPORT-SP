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
w=Path('build/native-game-runtime/iteration-0572')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
from random import Random
actor=heap+0x80000
pool=heap+0x82000
opponent=pool+0x60
def stamp(i):return actor+0x800+64*i
enginecall=get(0x200a4834)
assert textat(0x2008e164)=='BIP01 HEAD'
assert get(0x2009a2b8)==0x3c8efa35
def trap(em,pc,size,u):
    sp=reg(SP)
    if pc==0x2006a420:
        assert reg(AX)==actor and get(sp)==actor+0x7f8+64+16 and get(sp+12)==0
        assert get(sp+4)==fov and get(sp+8)==limit
        actual.extend(vec(reg(SI),3)+vec(reg(BX),3)+vec(actor+0x1b4,3))
        return
    if pc==0x20045b40:
        assert get(sp+4)==observer and get(sp+8)==3
        put(get(sp+12),*matrix)
        events.append('matrix')
    elif get(sp+4)==0x83:
        assert get(sp+8)==144 and textat(get(sp+12))=='BIP01 HEAD'
        events.append('head');em.reg_write(AX,3)
    else:
        assert get(sp+4)==0x34 and vec(get(sp+12),3)==actual[:3] and vec(get(sp+24),3)==actual[3:6]
        assert vec(get(sp+16),3)==vec(get(sp+20),3)==[0]*3
        assert vec(sp+28,3)==[144,0,0x0280d003]
        assert get(actor+0xf0)==((counter+1)&0xffffffff)
        put(get(sp+8),block);events.append('query');em.reg_write(AX,0)
    em.reg_write(PC,get(sp));em.reg_write(SP,sp+4)
for pc in [enginecall,0x20045b40,0x2006a420]:m.hook_add(UC_HOOK_CODE,trap,begin=pc,end=pc)
rnd=Random(0x6a2b0)
def setup(k):
    now=(1,50,1150,4003,0x7ffff000)[k%5]
    start=(0,7,0xffffffff)[k%3]
    block=(0,0,23,31)[k%4]
    threshold=(.5,0,1,1.25)[(k//13)%4]
    fov=(.01,0,.2,.5,.75,1)[(k//4)%6]
    limit=(8192*8192,0,10000,9999,10001)[(k//9)%5]
    fog=(225000000,10000,9999,10001,64)[(k//17)%5]
    eye=(100,203,72)
    direction=(1,0,0)
    lean=yaw=0
    z=60
    if k<640:
        delta=[(100,0,0),(-100,0,0),(0,100,0),(0,0,0),(60,80,0),(80,0,60),
            (0,-1,0),(0,0,100),(99.99998,0,0),(100.00002,0,0)][(k//4)%10]
    else:
        delta=[rnd.uniform(-250,250) for _ in range(3)]
        direction=[rnd.uniform(-1,1) for _ in range(3)]
        eye=[rnd.uniform(-4096,4096) for _ in range(3)]
        lean=rnd.choice([-.5,.125,1,-1,.37,-.841,0])
        yaw=rnd.uniform(-359,359)
        z=rnd.choice([18,37,60,63.125])
    xyz=[eye[j]+delta[j]-(z if j==2 else 0)for j in range(3)]
    inputs=[now,start,block,bits(threshold),bits(fov),bits(limit),bits(fog)]
    inputs+=binary([eye[0]+2,eye[1]+4,eye[2]-55])+binary(xyz)+binary([z,yaw,lean])+binary(eye)+binary(direction)
    return inputs
observer=ent(144)
raw=bytearray();total=Counter();lines=[];samples=[];cached=0
for k in range(1664):
    inputs=setup(k)
    now,counter,block,threshold,fov,limit,fog=inputs[:7]
    m.mem_write(actor,bytes(0x1300));m.mem_write(pool,bytes(0x60*36))
    for p in (observer,player):m.mem_write(p,bytes(712))
    put(0x202db238,pool);put(0x202db258,now);put(0x202dc11c,fog)
    put(actor,observer,pool);put(actor+0xf0,counter);put(actor+0x7d4,threshold,fov,limit)
    put(pool,observer,1);put(opponent,player,2)
    for i in range(2,36):put(pool+i*0x60+0x5c,0xffffffff)
    put(opponent+0x54,13,0x3456ab71)
    w16(observer+6,144);put(observer+0xe0,*inputs[7:10]);put(observer+0x108,actor,pool)
    put(player+0xe0,*inputs[10:13]);put(player+0x104,client,0,opponent)
    put(client+0xc0,inputs[13]);put(client+0xb4,inputs[14]);put(client+0x40,inputs[15])
    matrix=[0]*16;matrix[4:7]=inputs[19:22];matrix[12:15]=inputs[16:19]
    row=actor+0x7f8+64
    initrow=[0x21343000+i for i in range(16)];initrow[2]=0
    put(row,*initrow)
    fp();events=[];actual=[]
    go(0x2006aa70,actor)
    assert len(actual)==9 and actual[:3]==inputs[16:19] and get(actor+0x1a4)==now
    assert events[:2]==['head','matrix'] and len(events) in (2,3)
    placed=int('query'in events)
    result=vec(row,16)
    changed=(counter+placed)&0xffffffff
    assert get(actor+0xf0)==changed
    visible=int(bool(placed and not block));passed=int(visible>=fl(threshold))
    expected=initrow[:]
    expected[0]=(expected[0]&0xffffff00)|passed
    expected[1]=bits(float(visible));expected[2]=now
    if placed:expected[4]=block
    if passed:
        expected[3]=now;expected[7]=0;expected[6]=now;expected[8:11]=inputs[10:13]
        expected[11:13]=[13,0x71];expected[13:16]=inputs[7:10]
    assert result==expected,(k,events,result,expected)
    proof=inputs+actual+[placed,changed]+result
    assert len(proof)==49
    raw+=struct.pack('<49I',*proof)
    total.update(rows=1,query=placed,success=visible,visible=passed,lean=int(inputs[15]!=0),
       blocked=placed-visible,wrap=int(changed<counter),rejected=1-placed)
    if k in (0,1,2,4,8,16,24,128,640,833,1652):samples.append([k,proof])
    lines.append([k,proof])
    if not k%7:
        events=[];matrix[12]^=0x10000
        m.reg_write(DI,actor);go(0x2004faa0)
        assert not events and vec(actor+0x1a8,3)==actual[:3] and vec(actor+0x1b4,3)==actual[6:]
        put(0x202db258,now+1)
        m.reg_write(DI,actor);go(0x2004faa0)
        assert events==['head','matrix']and vec(actor+0x1a8,3)==matrix[12:15]
        cached+=1
def sha(data):return hashlib.sha256(data).hexdigest()
summary=dict(game=sha(game),engine=sha(image),counts=total,cache=cached,
    provider='controlled model matrix and ENGINE output only',samples=samples,
    transcript=sha(json.dumps(lines,separators=(',',':')).encode()),vectors=dict(bytes=len(raw),sha256=sha(raw)))
print(dict(total),cached,summary['vectors'])
for key,data in [('sight.bin',raw),('SIGHT.json',(json.dumps(summary,indent=1)+'\n').encode())]:
    dest=w/key
    if not dest.exists():dest.write_bytes(data)
    assert dest.read_bytes()==data
