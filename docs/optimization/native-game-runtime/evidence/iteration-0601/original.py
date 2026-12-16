from pathlib import Path
import hashlib,sys,json,struct
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0534/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def signal(')[0])
from unicorn.x86_const import UC_X86_REG_EBP as BP,UC_X86_REG_ESI as SI,UC_X86_REG_FPCW as CW,UC_X86_REG_FPSW as SW
from collections import Counter
import math
w=Path('build/native-game-runtime/iteration-0601')
slot=heap+0x800000
code=slot+0x100
frame=slot+0x2000
def reg(k):return m.reg_read(k)
fp()
assert [get(0x467640+4*k) for k in (0x41,0x42)]==[0x465d64,0x465db4]
def compare(op,a,b):
    fp()
    stop=0x463500 if (a[1]==0)!=(b[1]==0) else 0x463887
    put(slot-8,0x13572468,5,*a,*b,0x24681357,5)
    put(frame+8,slot+8,code)
    put(0xa6cf94,0)
    m.reg_write(SP,stack);m.reg_write(BP,frame);m.reg_write(SI,slot+8)
    m.emu_start(get(0x467640+4*op),stop,count=500)
    assert reg(PC)==stop and reg(SI) in (slot,slot+8) and get(frame+8)==slot
    assert (get(slot-8),get(slot+16))==(0x13572468,0x24681357)
    if stop==0x463500:
        assert (get(0xa6cf84),get(0xa6cfc0))==(a[1],b[1])
        return 'type_error'
    assert reg(SP)==stack and get(slot+4)==5 and get(slot) in (0,1)
    return get(slot)
def operand(name):
    if name=='missing':return (0x40000000,0)
    if name=='t0':return (1150,5)
    if name=='old':return (0xffffffff,5)
    return (intern(name),1)
cases=[]
for left,right,expected in [('missing','missing',1),('missing','none',None),('none','missing',None),
                           ('t0','missing',None),('missing','t0',None),('none','right',0),
                           ('none','none',1),('old','t0',0),('t0','t0',1)]:
    result=[compare(op,operand(left),operand(right)) for op in (0x41,0x42)]
    assert result==(['type_error']*2 if expected is None else [expected,1-expected])
    cases.append(dict(a=left,b=right,eq=result[0],ne=result[1]))
from zipfile import ZipFile
def sha(data):return hashlib.sha256(data).hexdigest()
assets={}
for path,pack,expected,checks in [
    ('animscripts/init.gsc','pak5','29b7a46d29f5b052b3f21c194fb3a1beec1569ba376baf757631dd685d1479af',
     [(28,'main()'),(99,'self.anim_gunhand="none";'),(100,'self.anim_prevputguninhandtime=-1;'),(101,'shared::putguninhand("right")')]),
    ('animscripts/shared.gsc','pak5','f44705b1df96f7697cf589bcd2b766819d694fe733453cde8fb95784115ac1ef',
     [(13,'getweaponmodel('),(19,'isdefined(self.anim_guninhand)'),(21,'self.anim_guninhand="none"'),
      (24,'hand==self.anim_gunhand'),(24,'weaponmodel==self.anim_guninhand'),(31,'self.anim_prevputguninhandtime==time')]),
    ('maps/_anim.gsc','pak4','47ff164b8e5e3f65100129fd904058434bca13ec10eabc2f0216f5de07e879b7',
     [(586,'shared::putguninhand("none")')]),
    ('maps/pathfinder.gsc','pak4','7d42c29df4d94e5801984a5c0bf31f039bf31c03145d6e120b21a4164a36a984',
     [(1543,'wait(7)'),(1552,'gun_leave_behind(ai,')])]:
    for p in reversed(sorted(Path(sys.argv[3]).glob('pak*.pk3'))):
        with ZipFile(p) as z:
            names=[k for k in z.namelist() if k.lower().replace('\\','/')==path]
            if not names:continue
            assert len(names)==1 and p.stem.lower()==pack
            buf=z.read(names[0])
            assert sha(buf)==expected,(path,sha(buf))
            lines=buf.decode('cp1252').splitlines()
            for n,needle in checks:assert needle in ''.join(lines[n-1].lower().split()),(path,n)
            assets[path]=dict(sha256=expected,bytes=len(buf),lines=sorted(set(n for n,v in checks)))
            break
assert len(assets)==4
data=dict(game=sha(Path(sys.argv[1]).read_bytes()),engine=sha(Path(sys.argv[2]).read_bytes()),assets=assets,comparisons=cases)
out=(json.dumps(data,sort_keys=True,indent=2)+'\n').encode()
p=w/'ORIGINAL.json'
if not p.exists() and Path(__file__).parent.resolve()==w.resolve():p.write_bytes(out)
assert p.read_bytes()==out
print('comparisons',len(cases)*2,'sha256',sha(out))
