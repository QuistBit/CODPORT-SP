"""Change observations in memory. Recompute the digest before testing the audio parser."""
import runpy,hashlib,json
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).parent
root=Path('build/native-game-runtime/iteration-0653')
def sha(b):return hashlib.sha256(b).hexdigest()
raw=Path('build/native-campaign-runtime/e0655-first-visitor/profile/main/console.log').read_bytes()
assert sha(raw)=='aa20f929240bc366545eda19441a8c02b77f0ad058d5d6a1d257fdb2d6a68c93'
d=json.loads((here/'ENTRY.json').read_bytes())['pathfinder']
motion=runpy.run_path(str(here/'measures.py'))['check']
play=runpy.run_path(str(here/'sound.py'))['verify']
assert motion(raw)==d['first_observation']
assert play(raw,sha(raw))==d['loop_retirement']
def changed(data,start,k,new,index=0):
    a=data.splitlines(True)
    ids=[i for i,line in enumerate(a)if line.startswith(('['+start+'] ').encode())]
    n=ids[index]
    b=next(s for s in a[n].split() if s.startswith((k+'=').encode()))
    u=(k+'='+new).encode()
    assert b!=u and a[n].count(b)==1
    a[n]=a[n].replace(b,u,1)
    return b''.join(a)
def deny(fn,b,*args):
    assert b!=raw
    try:fn(b,*args)
    except AssertionError:return
    raise AssertionError('modified evidence unexpectedly accepted')
controls=[]
for item in (
 'pose live 3','pose equal 0','pose leaves 1,1','pose weights 3f800000,00000000',
 'body match 1','body head -1 1','body bones 109 1','body cache 1,1200,1 1',
 'sample serial 3','sample life 0','sample ti 0','sample f0 0,1','sample same 0,1,1,1,1',
 'eye forward -0.406680763,-0.913570285,0','eye end -981.588501,-162.496033,-167.971283',
 'rank fog 8','rank issued 1','rank threshold 0','rank chosen 2','rank stamp 1150',
 'suppression post58 1','shadow grant 1','shadow conditionalStop 0','shadow peers 1',
 'clock host 0','clock stable 0','entity ai 0 1','entity next 1150 3','entity handler 1',
 'motion ground 2047,1,1023','angles copy 42840000','visit duplicate 1','visit prior 18,1,0',
 'entry same 0','refused resumed 0','refused due 24800','refused state 9'):
    name,key,value,*idx=item.split()
    prefix='M33 ' if name in ('visit','entry') else 'M31 ' if name in ('suppression','shadow') else 'E0655 '
    deny(motion,changed(raw,prefix+name,key,value,int(idx[0])if idx else 0))
    controls.append(item)
def swap(label):
    a=raw.splitlines(True)
    z=[i for i,line in enumerate(a)if line.startswith(label.encode())]
    i,j=z[0],z[1]
    a[i],a[j]=a[j],a[i]
    return b''.join(a)
deny(motion,swap('[E0655 entity] '))
other=[]
for name,key,value,index in (('G','lost','1',0),('G','n','12',1),('G','s','9',-1),('G','c','0',-1),
        ('CG','f','224',-2),('CG','x','9',-2),('CG','c','0',-1),('CG','s','6',-1),
        ('CG','j','1',-1),('CG','inc','2',-3),('CG','live','0',-4)):
    b=changed(raw,'A06 '+name,key,value,index)
    deny(play,b,sha(b))
    other.append([name,key,value,index])
for label,k,v in [('E0607 STOP','ok','0'),('E0607 RETIRE','active','1')]:
    b=changed(raw,label,k,v)
    deny(play,b,sha(b))
    other.append([label,k,v,0])
b=swap('[A06 CG] ')
deny(play,b,sha(b))
result=dict(fields=controls,sound=other,order=['entity','CGAME'],rejected=len(controls)+len(other)+2)
target=root/'CHECKS.json'
if here.resolve()==root.resolve() and not target.exists():
    target.write_bytes((json.dumps(result,indent=2,sort_keys=True)+'\n').encode())
assert json.loads((here/'CHECKS.json').read_bytes())==result==json.loads(target.read_bytes())
print('observations',len(controls)+1,'sound',len(other)+1,'total',result['rejected'])
