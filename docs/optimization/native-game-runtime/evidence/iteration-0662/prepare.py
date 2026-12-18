from pathlib import Path
import os,json,sys,hashlib,runpy,subprocess,re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0662'
base=w.parent/'iteration-0657'
pristine=base/'candidate-src'
stage=w/'candidate-src'
work=Path(__file__).parent.resolve()
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
parent='f8d9b19797d97bb1bfe781534aa82006f28d86dc'
def read(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def old(n,f):
    p=ev/f'iteration-{n:04d}'
    b=lf((p/f).read_bytes())
    assert pin(b)==read(p/'MANIFEST.json')['files'][f],f
    return b
def previous(n,f):return json.loads(old(n,f))
def put(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def write(p,m):put(p,(json.dumps(m,sort_keys=True,indent=2)+'\n').encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():seal(p)for p in (folder/'src').rglob('*') if p.is_file()}
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def confirmed():
    meta=previous(657,'source.json')
    assert read(base/'source.json')==meta and meta['after']['sha256']=='d2d0c8b59b33f7e9411f63bffa87b0c249a6ef9cbf80b46ec490dd4b57b74741'
    pair=previous(657,'BUILD_INPUTS.json')
    assert pair==read(base/'PAIR.json')==read(base/'BUILD_INPUTS.json')
    assert pair['candidate']==meta['after']['sha256'] and pair['experiment']=='E0659'
    assert pair['game']==previous(657,'GAME.json')==read(base/'GAME.json')
    assert pair['abi']==[86,61] and pair['protocol']==61
    return meta,pair
check_base()
meta,pair=confirmed()
t=read(w/'TRANSFER.json')
assert t['parent']==parent and t['previous_candidate']==meta['after']
assert len(t['worker_inputs'])==66
for k,h in t['worker_inputs'].items():assert seal(w/k)==h,k
prior=scan(pristine)
assert len(prior)==1999 and aggregate(prior)==meta['after']
game=pristine/'src/game'
overlay=w/'overlay'
files=runpy.run_path(str(w/'motion-m67/stage.py'))['candidate'](game,w)
assert {k:pin(s.encode())['sha256']for k,s in files.items()}==t['game_overlay']
from collections import Counter
inc=re.compile(r'^[ \t]*#[ \t]*include[ \t]+[^\n]+',re.M)
changed={};diffs={};fresh=prior.copy()
for name,text in files.items():
    k='src/game/'+name
    data=text.encode()
    assert pin(data)!=prior[k] and b'\r'not in data
    put(overlay/name,data)
    oldsrc=(game/name).read_text('utf-8-sig')
    a,b=Counter(inc.findall(oldsrc)),Counter(inc.findall(text))
    if a!=b:diffs[k]=dict(added=sorted((b-a).elements()),removed=sorted((a-b).elements()))
    fresh[k]=changed[k]=pin(data)
assert len(changed)==12
assert {p.relative_to(overlay).as_posix()for p in overlay.rglob('*')if p.is_file()}==set(files)
proof=runpy.run_path(str(w/'motion-m81/verify.py'))
preflight=proof['preflight'](game,w,overlay)
assert preflight['staged_bytes_checked']
assert preflight['volumes']==(355,145,45730)
scripts={}
for n in (70,81):
    f=w/f'motion-m{n}'/'tests.py'
    r=subprocess.run([sys.executable,'-B',f],capture_output=True,timeout=30)
    print(n,r.returncode,r.stdout[-180:],r.stderr[-640:],flush=True)
    assert r.returncode==0 and not r.stderr
    scripts[str(n)]=dict(code=r.returncode,output=pin(r.stdout),lines=lf(r.stdout).decode().splitlines()[-8:])
assert '15 refusals passed'in scripts['81']['lines'][-1]
cg=read(base/'cgame-inputs.json')
shared=sorted(set(cg)&set(changed))
assert shared==['src/game/'+k for k in ('bg_cod1_step.h','bg_pmove.c','bg_slidemove.c','cod_step.c')]
for k in shared:assert prior[k]==cg[k] and prior[k]!=changed[k]
for k in ('wolf','renderer','ui','botlib','splines'):assert not set(changed)&set(read(base/(k+'-inputs.json')))
assert not set(changed)&set(t['ordinary_changes'])
print('source: only new GAME projection against E0659',aggregate(fresh),diffs,flush=True)
m=dict(before=meta['after'],after=aggregate(fresh),changes=changed,revision_headers=meta['revision_headers'],
       paired_parent=pair['parent'],shared_cgame_on_previous=shared,include_edits=diffs,preflight=preflight,fixtures=scripts,
       diagnostic_scope='GAME only. CGAME remains the E0649 observer with its original shared PM inputs.')
write(w/'source.json',m)
