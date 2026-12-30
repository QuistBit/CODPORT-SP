from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0660'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='21261380a0a5f9ffd073d6816bad47887ae8cafd'
original='136ba3d3267c61b9bd5e00014de171c0ce730218'
host='src/game/gsc_host/g_cod1_entity_host.c'
aim,weight='src/game/gsc_host/g_cod1_actor_aim_at_pos.inc','src/qcommon/cod1_actor_aim_weight14.h'
test='tools/tests/xanim_commands_test.c'
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def put(p,b):
    if p.exists():assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
def write(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())

prev=w.parent/'iteration-0659'
prior_ev=ev/'iteration-0659'
active='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
tools='9e010f493cc7c59cb460b787ce3d5fddffbe8698'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
check_base()
audio,animation=map(Path,sys.argv[1:3])
def verify_worker(rootdir,tag,sha,expected):
    git('-C',str(rootdir),'merge-base','--is-ancestor',sha,'HEAD')
    prefix='docs/coordination/work/'+tag
    files={}
    for k in git('-C',str(rootdir),'ls-tree','-r','--name-only',sha,'--',prefix).decode().splitlines():
        p=Path(k)
        assert p.parent.as_posix()==prefix
        b=git('-C',str(rootdir),'show',sha+':'+k)
        assert b==lf((rootdir/k).read_bytes())
        put(w/tag/p.name,b)
        files[p.name]=pin(b)
    assert len(files)==expected
    return dict(commit=sha,files=files)
a=audio/'build/worker/a61'
x=animation/'build/worker/x64'
av=verify_worker(audio,'audio-a61','b637d49dbcb15d2fd7a03fca0d971862bd025a2f',6)
xv=verify_worker(animation,'x64','c5ccb615540cb4cfc4ada543219501e5a7b8468d',7)
x65=verify_worker(animation,'x65','80409e957d482e6fc290198af9b74b349c89e1ff',3)
cp=read(a/'CHECKPOINT.json')
assert seal(a/'CHECKPOINT.json')['sha256']=='eb9ea9d30b4980f021ac32e268afa8a2a9c200451f5bf600f9b6231e8cc5fe43'
assert cp['head_sha']==av['commit'] and cp['last_operation']['exit_code']==0
artifacts={}
for row in cp['artifacts']:
    if not row['path'].startswith('build/worker/a61/'):continue
    p=audio/row['path']
    assert p.resolve(strict=True).is_relative_to(a.resolve())
    data=seal(p)
    assert all(row[k]==v for k,v in data.items())
    artifacts[row['path']]=data
assert len(artifacts)==30
def step(name,*args):
    v=subprocess.run([sys.executable,'-I','-B',w/name/'verify.py',*args],capture_output=True,timeout=60)
    assert v.returncode==0 and not v.stderr,(v.returncode,v.stderr[-360:])
    return dict(returncode=v.returncode,stdout=pin(v.stdout),stderr=pin(v.stderr))
av.update(checkpoint=seal(a/'CHECKPOINT.json'),artifacts=aggregate(artifacts),verification=step('audio-a61',a))
xv['verification']=step('x64',*(x/k for k in ('tree','replay','base','current1','legacy1','eye6','previous')))
raw=(a/'logs/runp3.log').read_bytes()
assert b'early time=1000 tree=950 pose=1000 rev=3' in raw and b'early time=1050 tree=1000 pose=1000 rev=6' in raw
assert b'step time=1050 tree=1050 pose=1000 rev=8' in raw
assert b'refused time=1050 tree=1050 pose=1000 rev=8' in raw
assert b'frame2 time=1050 tree=1050 pose=1050 rev=9' in raw
av.update(control=seal(a/'logs/runp2.log'),counter=pin(raw),rows=[l.decode() for l in raw.splitlines() if b' time=' in l])
for k in ('current_eye','previous_eye'):
    v=read(w/'x64/receipt.json')[k]
    assert (v['body_count'],v['compile'],v['functional'],v['failure_line'])==(37,0,1,52)
xv['receipt']=read(w/'x64/receipt.json')
assert xv['receipt']['current_phase']==read(w/'WORKERS.json')['x63']['core']
assert lf((root/'tools/tests/actor_eye_face_benchmark_test.c').read_bytes())==git('show',parent+':tools/tests/actor_eye_face_benchmark_test.c')
assert b'ActorLookTagMatrix(&c,"BIP01 HEAD",matrix)' in (root/'src/game/gsc_host/g_cod1_actor_look_host.inc').read_bytes()
write(w/'SUPPLEMENT.json',dict(A61=av,X64=xv,X65=x65,eye_benchmark_passed=False,phase_compilation_only=True))
print('A61 two real clock steps, X64 both compiles, same early Eye failure, X65 sources preserved')
