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
w=Path('build/native-game-runtime/iteration-0574')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
import zipfile,subprocess
with zipfile.ZipFile(Path(sys.argv[3])/'pak0.pk3') as z:
 asset=z.read('xmodel/chessgame_animnode')
 parts=z.read('xmodelparts/chessgame_animnode1')
def sha(data):return hashlib.sha256(data).hexdigest()
assert sha(asset)=='db464bedf5c719e3431989a042c2a00595b2e06fc73bafd10bfe24409b19337e'
assert sha(parts)=='64754fc31c8de220f6415bf7d2b9d283c32435518af768ca4608fdbc43821da4'
real=subprocess.run([str(w/'pose.exe')],input=asset+parts,stdout=subprocess.PIPE,check=True)
actual=struct.unpack('<16f',real.stdout)

assert textat(get(0x2008aac0))=='gettagorigin' and get(0x2008aac4)==0x200324a0
assert textat(get(0x2008aac8))=='gettagangles' and get(0x2008aacc)==0x200324c0
syscall=get(0x200a4834)
assert [get(k)for k in (0x200e9950,0x200e994c,0x200e9a90,0x200e99a0,0x200e99f4,0x200e99f8)]==[0x469eb0,0x469f50,0x45d5b0,0x46a7d0,0x46aa40,0x46aa90]
firstToken,otherToken,modelToken=map(intern,('TAG_crate','part_b','script_model'))
pose=heap+0x80000
label=heap+0x85000
m.mem_write(label,b'TAG_crate\0')
tag=firstToken
def finish(kind):
    calls.append(kind)
    m.reg_write(PC,end);m.emu_stop()
def reader(cpu,pc,n,d):
    if pc==syscall:
        code=arg(1);calls.append(code)
        if code==47:
            assert arg(2)==31+107
            return ret(label)
        assert arg(2)==slot
        if code==93:return ret(have)
        if code==131:
            assert arg(3)==label
            return ret(bone&0xffffffff)
        if code==120:
            assert arg(3)==bone
            return ret(1)
        if code==132:return ret(pose)
        if code==119:return ret()
        raise AssertionError(code)
    if pc==0x469eb0:
        assert arg(1)==0
        calls.append('token');return ret(tag)
    if pc==0x469f50:
        assert arg(1)==0
        calls.append('name');return ret(label)
    if pc==0x45d5b0:
        assert arg(1)==0x202dc178 and arg(2)&65535==tag
        w16(arg(1),tag);calls.append('retain');return ret()
    if pc==0x46a7d0:
        vectors.append(vec(arg(1),3))
        return finish('add')
    if pc==0x2004ad70:
        assert arg(1)==(0x20093200 if have else 0x20093244)
        return ret(label)
    if pc==0x46aa40:
        assert arg(1)==0
        return finish('parameter error')
    if pc==0x46aa90:return finish('object error')
for where in (syscall,0x469eb0,0x469f50,0x45d5b0,0x46a7d0,0x2004ad70,0x46aa40,0x46aa90):
    m.hook_add(UC_HOOK_CODE,reader,begin=where,end=where)
def query(angles,which=firstToken):
    global calls,vectors,tag
    calls=[];vectors=[];tag=which
    fp();go(0x200324c0 if angles else 0x200324a0,slot)
    return list(calls),list(vectors)
def assign(i,time,k,position,angles,matrix):
    global slot,bone,have
    slot=i;bone=k;have=1
    put(0x202db258,time)
    e=ent(i);m.mem_write(e,bytes(712));w16(e+6,i);w16(e+0x12e,modelToken)
    m.mem_write(e+0x12d,bytes([107]))
    put(e+0xe0,*binary(position),*binary(angles))
    if k>=0:put(pose+k*64,*map(bits,matrix))
identity=[1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,3.5,-4.,11.,0.]

first=[93,'name',131,120,132,'token','retain','add']
def verify():
    pos=(31,7,0);a=(19,83,44)
    assign(109,1200,2,pos,a,identity)
    order,value=query(0);assert order==first and len(value)==1
    assign(109,1200,2,(1,-2,4),a,identity)
    order,hits=query(0);assert order==['token','add'] and hits==value
    order,_=query(1);assert order==['token','add']
    order,alt=query(0,otherToken);assert order==['token']+first and alt!=value
    order,_=query(1,otherToken);assert order==['token','add']
    assign(110,1200,2,pos,a,identity)
    assert query(0,otherToken)[0]==first
    assign(110,1250,2,pos,a,identity)
    assert query(1,otherToken)[0]==first
    for angle in (0,1):
        for i in (0,109,2046):
            assign(i,1300,-1,pos,a,identity)
            assert query(angle)==([93,'name',131,119,'name',47,'parameter error'],[])
            global have
            have=0
            assert query(angle)==([93,'object error'],[])
            have=1
verify()
from random import Random
rng=Random(576)
def random_row():
    q=[rng.uniform(-1,1) for i in range(4)]
    norm=math.sqrt(sum(v*v for v in q))
    x,y,z,t=[v/norm for v in q]
    return [1-2*(y*y+z*z),2*(x*y+t*z),2*(x*z-t*y),0.,
        2*(x*y-t*z),1-2*(x*x+z*z),2*(y*z+t*x),0.,
        2*(x*z+t*y),2*(y*z-t*x),1-2*(x*x+y*y),0.,
        rng.uniform(-1024,1024),rng.uniform(-1024,1024),rng.uniform(-1024,1024),0.]
data=bytearray();n=2048;cache=0
for k in range(n):
    pos=[rng.uniform(-16384,16384)for _ in range(3)]
    a=[rng.uniform(-3550,3550)for _ in range(3)]
    local=random_row()
    if k==0:pos=[-1058,4745,20];a=[0,225,0];local=actual
    elif k<=16:
        pos=[0.,-0.,0.]
        a=[0.,0.,0.]
        local=identity[:]
        if k%4==0:local[0]=0.;local[2]=1.;local[8]=-1.;local[10]=0.
        if k%4==1:local[0]=0.;local[2]=-1.;local[8]=1.;local[10]=0.
        if k%4==2:local[0]=local[5]=-1.
        if k>=9:local[5]=-local[5];local[8]=-local[8];local[10]=-local[10]
        if k>4 and k<=8 or k>12:a[1]=90.
    elif k%4==0:local=actual
    elif k%4==1:local=identity
    elif k%4==2:a=[0.,0.,0.]
    assign((0,144,505,2046)[k%4],17050+50*k,(2,0,1,126)[k%4],pos,a,local)
    result=[]
    for j in (0,1):
        angle=j^(k&1)
        order,v=query(angle)
        assert order==(['token','add'] if j else first) and len(v)==1
        cache+=j
        if angle:angles=v[0]
        else:origin=v[0]
    matrix=vec(0x202dc17c,16)
    assert matrix[12:15]==origin
    words=binary(pos)+binary(a)+[bits(v) for v in local]+matrix+angles
    assert len(words)==41
    data+=struct.pack('<41I',*words)
    if not k:sample=dict(origin=origin,angles=angles)
summary=dict(game=sha(game),engine=sha(image),calls=2*n,rows=n,hits=cache,
    parameter_errors=6,object_errors=6,extra_cache_checks=7,
    model=sha(asset),parts=sha(parts),pose=sha(real.stdout),
    note='Controlled DObj replies. First row uses a candidate bind row and the BSP transform. GAME PC53 from the method through vector hand-off.',
    first=first,sample=sample,vectors=dict(bytes=len(data),sha256=sha(data)))
print(n,summary['vectors'],sample)
for key,blob in [('tags.bin',data),('TAGS.json',(json.dumps(summary,indent=1)+'\n').encode())]:
    dest=w/key
    if not dest.exists():dest.write_bytes(blob)
    assert dest.read_bytes()==blob
