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
w=Path('build/native-game-runtime/iteration-0627')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))
from pathlib import Path
import struct,hashlib,sys,json,zipfile,math,re
from collections import Counter
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
d=Path("docs/optimization/native-game-runtime/evidence")
def source(i,f):
    p=d/('iteration-%04d'%i)/f
    b=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f],f
    return p
sys.dont_write_bytecode=True
argv=sys.argv[:]
sys.argv=[argv[0],argv[2]]
sys.path[:0]=[str(source(622,'world_model.py').parent),str(source(623,'original.py').parent)]
from world_model import Retail,base,AX,CX,DX,SP,CW,IP,IN,B,pack,UC_HOOK_CODE
from original import Scene,probe
del sys.path[:2]
sys.argv=argv
class Contact(Retail):
    def observe(self,c,ip,sz,ctx):
        if ip==base.MODEL_LOOKUP:
            assert c.reg_read(AX)==self.handle
        elif ip==base.MEMSET:
            sp=c.reg_read(SP)
            assert self.word(sp+12)<=0x1000 and self.word(sp+8)==0
        elif ip==0x41d3b0:
            s=c.reg_read(SP)
            assert self.word(s+16)==self.handle and self.word(s+20)==0xffffffff and self.word(s+28)==1
            self.called+=1
    def overlap(self,h,lo,hi,origin=(0,0,0),angles=(0,0,0)):
        self.handle=h
        c=self.cpu
        c.mem_write(B,bytes(712))
        self.put(B+0xc,h);self.put(B+0xa8,1)
        c.mem_write(B+0xe0,pack('<6f',*origin,*angles))
        c.mem_write(IN,pack('<6f',*lo,*hi))
        c.mem_write(base.STACK,pack('<4I',base.CALL_END,IN,IN+12,1))
        c.reg_write(AX,B);c.reg_write(SP,base.STACK);c.reg_write(CW,0x027f)
        self.called=0
        try:c.emu_start(0x4497e0,base.CALL_END,count=600000)
        except Exception as e:raise AssertionError((e,hex(c.reg_read(IP))))from e
        assert c.reg_read(IP)==base.CALL_END and self.called==1,hex(c.reg_read(IP))
        result=c.reg_read(AX)
        assert result in (0,1)
        return result
raw_shape=probe('plain','pathfinder','geometry')
scene=Scene(raw_shape)
engine_contact=Contact(scene)
engine_contact.cpu.hook_add(UC_HOOK_CODE,engine_contact.observe,begin=0x41d3b0,end=0x41d3b0)
from unicorn.x86_const import UC_X86_REG_EBX as BX
assert get(0x44b310+0x44*4)==0x44a65d and get(0x44b310+0x4b*4)==0x44a695
assert rd(0x44a69b,2)==bytes([106,1])
assert get(0x200e99d4)==0x469a60 and get(0x200a59fc)==0x2004e7d0 and get(0x20089da8+36*9)==0x2005c760
assert textat(0x20094040)=='touch'
name=intern('touch')
w16(0x202e0644,name)
actor=heap+0x440000
who=ent(144)
friend=ent(141)
extent=[40,40,52]
pt=[]
def watchContact(c,pc,size,user):
    if pc==service:
        if arg(1)==0x44:
            mask=arg(6)
            assert arg(5)==2048 and mask==([0x40000,0x80000,0x100000][team-1] if not pt else 0x800000)
            values=floats(arg(2))+floats(arg(3))
            assert values==[p+sign*h for sign in (-1,1) for p,h in zip(start_here,extent)],values
            pt.append(['area',mask])
            if mask!=0x800000 and supplied:
                put(arg(4),141)
                return ret(1)
            return ret(0)
        assert arg(1)==0x4b and arg(4)==friend
        lo,hi=floats(arg(2)),floats(arg(3))
        assert lo+hi==[v+j for v,j in zip(list(start_here)*2,[-15,-15,0,15,15,72])]
        hit=engine_contact.overlap(33,lo,hi)
        pt.append(['capsule',hit])
        return ret(hit)
    if pc==0x469a60:
        assert arg(1)==1
        pt.append(['script',enabled])
    elif pc==0x46a630:
        assert arg(2)==0
        pt.append(['payload',arg(1)]);return ret()
    elif pc==0x468640:
        assert [arg(i)for i in range(2,5)]==[0,name,1]
        pt.append(['touch',arg(1)]);return ret()
    elif pc==0x2004e7d0:
        assert [arg(i) for i in range(1,4)]==[who,friend,1]
        pt.append(['actor',1])
    elif pc==0x2005c760:
        assert reg(CX)==actor and reg(DX)==friend
        pt.append(['state',9])
    elif pc==0x2005f2e0:
        raise AssertionError('unexpected path')
for pc in [service,0x469a60,0x46a630,0x468640,0x2004e7d0,0x2005c760,0x2005f2e0]:
    m.hook_add(UC_HOOK_CODE,watchContact,begin=pc,end=pc)
def example(origin,side=1,selected=1,callback=1,present=1,match=0):
    global start_here,team,enabled,supplied
    pt.clear()
    start_here=origin;team=side;enabled=selected;supplied=present
    m.mem_write(actor,bytes(0x122c))
    m.mem_write(who,bytes(712));m.mem_write(friend,bytes(712));m.mem_write(sentient,bytes(96))
    put(0x202db224,ent(0));put(0x202db22c,146)
    put(who+0xe0,*binary(origin));put(who+0x108,actor,sentient)
    put(who+0xac,*binary([-15,-15,0]),*binary([15,15,72]))
    put(sentient,who,side);put(actor,who,sentient,4,9);put(actor+0x20,1)
    w16(who+6,144);w16(friend+6,141);put(friend+0xa8,1);w16(friend+12,33);put(friend+0xc4,0x405c0008)
    put(actor+0x35c,141 if match else 0);put(who+0x1b4,callback)
    w16(0x13f9d4c,selected)
    initial=[rd(a,size)for a,size in [(actor,0x122c),(who,712),(friend,712)]]
    m.reg_write(BX,who);m.reg_write(CX,who+0xe0)
    go(0x20011e10)
    m.reg_write(DI,who);m.reg_write(CX,who+0xe0)
    go(0x20011c10)
    assert initial==[rd(a,size)for a,size in [(actor,0x122c),(who,712),(friend,712)]]
    return list(pt)

from pathlib import Path
import struct,hashlib,sys,json,zipfile,math,re
from collections import Counter
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def contactBsp():
    with zipfile.ZipFile(Path(sys.argv[3])/'pak4.pk3') as z:
        path,=[k for k in z.namelist()if k.replace('\\','/').lower()=='maps/pathfinder.bsp']
        data=z.read(path)
    digest=pin(data)
    assert digest==dict(bytes=12537132,sha256='64afbf1369e174745630af4688548558838302af2c68151b6bedebade6e125c0')
    assert data[:8]==b'IBSP'+struct.pack('<I',59)
    n,start=struct.unpack_from('<ii',data,8+29*8)
    blocks=re.findall(r'\{([^}]*)\}',data[start:start+n].decode('cp1252'))
    rows=[dict(re.findall(r'"([^"]*)"\s*"([^"]*)"',x))for x in blocks]
    assert len(rows)==4480 and rows[0]['classname']=='worldspawn'
    assert all(r.get('classname') and 'notsingle' not in r and 'notfree' not in r for r in rows)
    inline=[r for r in rows if r.get('model','').startswith('*')]
    assert all(r in inline for r in rows if r['classname'].startswith('trigger_'))
    assert Counter(r['classname']for r in inline)=={'script_brushmodel':74,'trigger_damage':51,'trigger_multiple':41,
      'trigger_use':8,'trigger_friendlychain':4,'func_door_rotating':2,'script_vehicle_collmap':2}
    for r in inline:
        if r['classname']=='trigger_friendlychain':
            assert not 'spawnflags'in r and r['target'] and len([t for t in rows if t.get('targetname')==r['target']])==1
    assert Counter(int(r.get('spawnflags','0'))for r in inline if r['classname']=='trigger_multiple')=={0:31,2:5,10:3,24:1,3:1}
    return data,rows,inline,digest
data,rows,inline,digest=contactBsp()

length,bspBase=struct.unpack_from('<ii',data,8+27*8)
assert length==183*48
def model(i):return struct.unpack_from('<6f6i',data,bspBase+48*i)
def bounds(r):return model(int(r['model'][1:]))[:6]
def gap(box,org):
 return tuple(round(max(box[j]-org[j],org[j]-box[3+j],0),2)for j in range(3))
node,=[r for r in rows if r.get('targetname')=='chess']
targets=[r for r in rows if r.get('targetname')==node['target']]
def loc(r):return tuple(float(v)for v in r['origin'].split())
start=loc(node)

near=[r for r in inline if r['classname']=='trigger_damage'and all(x<=d for x,d in zip(gap(bounds(r),start),extent))]
actors=[r for r in targets if r['classname'].startswith('actor_')]
assert len(near)==1 and len(actors)==2 and near[0]['model']=='*33'
damages=[r for r in inline if r['classname']=='trigger_damage']
assert all(model(int(r['model'][1:]))[-1]==1 and 'angles'not in r and 'spawnflags'not in r and 'origin'not in r for r in damages)
scenePoints=[start,*map(loc,actors)]
assert all(sum(all(x<=d for x,d in zip(gap(bounds(r),o),extent))for r in damages)==1 for o in scenePoints)
def game():
    seq=[]
    detail=Counter()
    for pos,side,active,handler,present,match in product(scenePoints+[(-1384,4745,20),(-754,4745,20)],(1,2,3),(0,1),(0,1),(0,1),(0,1)):
        actual=example(pos,side,active,handler,present,match)
        expected=[['area',0x40000<<(side-1)]]
        assert all(x<=d for x,d in zip(gap(bounds(near[0]),pos),extent))
        if handler and present:
            expected.append(['capsule',int(pos in scenePoints)])
            if pos in scenePoints:
                expected.append(['script',active])
                if active:expected.extend([['payload',144],['touch',141],['payload',141],['touch',144]])
                expected.extend([['actor',1],['state',9]])
        expected.append(['area',0x800000])
        assert actual==expected,(pos,side,active,handler,present,match,actual,expected)
        seq.append(actual)
        detail.update(a for a,b in actual)
    return dict(cases=len(seq),counts=detail,sequence=pin(json.dumps(seq,separators=(',',':')).encode()))
gameResult=game()
import subprocess
def as32(x):return struct.unpack('<f',pack('<f',x))[0]
def buildCases():
    for spot in scenePoints:
        yield 'stage',(33,*[c+d for c,d in zip(spot*2,(-15,-15,0,15,15,72))],0,0,0,0,0,0)
    for row in damages:
        h=int(row['model'][1:])
        b=bounds(row)
        center=[as32(.5*(b[k]+b[k+3]))for k in range(3)]
        for label,radius,height in [('stand',15,72),('low',15,34),('wide',20,52)]:
            s=[radius,radius,height/2]
            def case(org,translate=(0,0,0),yaw=0):
                return (h,*[as32(p+d+sign*v) for sign in (-1,1) for p,d,v in zip(org,translate,s)],*translate,0,yaw,0)
            yield label,case(center)
            for i,j in product(range(3),(-1,1)):
                for shift in (-1,-.125,-.015625,0,.015625,.125,1,18):
                    p=center[:]
                    p[i]=b[i+(3 if j==1 else 0)]+j*(s[i]+shift)
                    yield label,case(p)
            yield label,case(center,(32,88,-100))
            yield label,case([-center[1],center[0],center[2]],(16,24,32),90)
            for i,j in product((-1,1),repeat=2):
                for inset in (0,-2,-5,-9):
                    org=[b[k+(3 if sign>0 else 0)]+sign*(radius+inset)for k,sign in enumerate((i,j))]+[center[2]]
                    yield label,case(org)
cases=list(buildCases())
requests=b''.join(pack('<i12f',*c)for kind,c in cases)
def oracle(c):return engine_contact.overlap(c[0],c[1:4],c[4:7],c[7:10],c[10:13])
def actual(mode):
    p=subprocess.run([w/mode/'test.exe',w.parent/'iteration-0344/pathfinder.bsp'],input=requests,env=dep_env,capture_output=True,timeout=240)
    assert p.returncode==0 and not p.stderr,(mode,p.returncode,p.stderr[:600])
    assert len(p.stdout)==len(cases)*4
    return list(struct.unpack('<%di'%len(cases),p.stdout))

import os
vc=Path('C:/Program Files/Microsoft Visual Studio/18/Community/VC')
toolchain=vc/'Tools/MSVC'/(vc/'Auxiliary/Build/Microsoft.VCToolsVersion.default.txt').read_text().strip()/'bin/Hostx64/x86'
assert (toolchain/'clang_rt.asan_dynamic-i386.dll').is_file()
dep_env=dict(os.environ)
dep_env['PATH']=str(toolchain)+';'+dep_env['PATH']
expected=[oracle(c)for kind,c in cases]
assert len(expected)==10254 and expected[:3]==[1,1,1]and sum(expected)==6582
modes={}
for mode in ('plain','asan'):
    results=actual(mode)
    assert results==expected
    modes[mode]=pin(pack('<%di'%len(results),*results))
assert modes['plain']==modes['asan']
assert pin((w.parent/'iteration-0344/pathfinder.bsp').read_bytes())==digest
assert gameResult['counts']==dict(area=480,capsule=60,script=36,actor=36,state=36,payload=36,touch=36)
table=Counter(kind+'_'+str(hit)for(kind,q),hit in zip(cases,expected))
note=dict(map=digest,damage_models=len(damages),tested=table,inputs=pin(requests),server=modes,
          game=gameResult,original_game=pin(Path(sys.argv[1]).read_bytes()),original_engine=pin(Path(sys.argv[2]).read_bytes()),
          results=pin(pack('<%di'%len(expected),*expected)),retail_scene=pin(raw_shape))
out=w/'CONTACT.json'
encoded=(json.dumps(note,indent=2,sort_keys=True)+'\n').encode()
if __name__!='verify'and not out.exists():out.write_bytes(encoded)
assert out.read_bytes()==encoded
print('contact',gameResult['cases'],len(cases),sum(expected),modes['plain'])
