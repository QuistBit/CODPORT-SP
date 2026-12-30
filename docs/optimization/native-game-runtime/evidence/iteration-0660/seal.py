"""Cross-check retained receipts for the VM admission and standalone SETANIM consumer."""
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
worker_pins={"audio-a58":["d654970411b27ce2aebd9238b69d9cab0b76c4f2","334696557d7eb13328339c28420d9385e3ba2a7f9969ecae767720487e2b74a4",6,641],"audio-a59":["2a072f734d4b50060d944d513a3debf9993113b9","b562c60c92b76d8e364f8e5dc317e6662c726cb696106032f273d578d68e762f",7,658],"x61":["2569fe9cf81fe8c7132b6a83c448f65d1aeff7e6","e42b054e284b4075241aeaa1b701eb352200d921169d82c5146eb1a69cd88be9",4,0],"x63":["c55535424e51cfa4f1eba6fee1c0e66520a4a6ae","b0a9a00631291380a3ef99875a1520fe45c05ff966d997bc2a8f14e44feae0b6",5,0]}
audio,animation=map(Path,sys.argv[1:3])
def pinp(b):return pin(lf(b))
def verify_audio(worker):
    pins={"58":["d654970411b27ce2aebd9238b69d9cab0b76c4f2","334696557d7eb13328339c28420d9385e3ba2a7f9969ecae767720487e2b74a4",6,641],"59":["2a072f734d4b50060d944d513a3debf9993113b9","b562c60c92b76d8e364f8e5dc317e6662c726cb696106032f273d578d68e762f",7,658]}
    write=put

    def git(*args):
        return subprocess.check_output(['git','-C',str(worker),*args])
    rows={}
    assert git('branch','--show-current').strip()==b'optimization/sp-audio-loop'
    assert subprocess.check_output(['git','rev-parse','HEAD']).strip()==b'21261380a0a5f9ffd073d6816bad47887ae8cafd'
    for n,(sha,digest,ndocs,nlocal) in pins.items():
        cp=worker/f'build/worker/a{n}/CHECKPOINT.json'
        assert pin(cp.read_bytes())['sha256']==digest
        c=json.loads(cp.read_bytes())
        assert c['head_sha']==sha and c['last_operation']['exit_code']==0 and c['last_operation']['status']=='passed'
        git('merge-base','--is-ancestor',sha,pins['59'][0])
        base='docs/coordination/work/audio-a'+n
        proof={}
        for name in git('ls-tree','-r','--name-only',sha,'--',base).decode().splitlines():
            assert Path(name).parent==Path(base)
            data=git('show',sha+':'+name)
            local=(worker/name).read_bytes().replace(b'\r\n',b'\n')
            assert local==data and b'\r' not in local,name
            proof[Path(name).name]=pin(data)
            write(w/('audio-a'+n)/Path(name).name,data)
        assert len(proof)==ndocs
        local={}
        count=0
        for a in c['artifacts']:
            name=a['path']
            if not name.startswith(f'build/worker/a{n}/'):continue
            p=worker/name
            assert p.resolve().is_relative_to(cp.resolve().parent)
            ref=pin(p.read_bytes())
            assert all(ref[k]==a[k] for k in ref),name
            count+=1
            assert name not in local
            local[name]=ref
        assert count==nlocal and len(local)==count
        rows[n]=dict(commit=sha,checkpoint=digest,files=proof,verified=len(local),entries=count,artifacts=aggregate(local))
        print(n,sha[:12],len(proof),len(local),'passed')

    return rows
checks=verify_audio(audio)
deltas={}
for key in ('x61','x63'):
    commit,digest,n,_=worker_pins[key]
    prefix='docs/coordination/work/'+key
    def repo(*args):return git('-C',str(animation),*args)
    assert repo('branch','--show-current').strip()==b'optimization/sp-xanim-events'
    repo('merge-base','--is-ancestor',commit,'HEAD')
    reference={}
    for name in repo('ls-tree','-r','--name-only',commit,'--',prefix).decode().splitlines():
        p=Path(name)
        assert p.parent.as_posix()==prefix
        b=repo('show',commit+':'+name)
        assert b==lf((animation/p).read_bytes()) and b'\r' not in b and b'\0' not in b
        reference[p.name]=pin(b)
        if p.suffix=='.patch':
            assert pin(b)['sha256']==digest
            deltas[key]=b.decode('utf-8')
        put(w/key/p.name,b)
    assert len(reference)==n
    checks[key]=dict(commit=commit,files=reference)
    print(key,n,commit[:12],flush=True)

file=ev/'iteration-0331/prone-command.patch'
published=git('show',parent+':'+file.relative_to(root).as_posix())
assert lf(file.read_bytes())==published
assert pin(published)==read(file.parent/'MANIFEST.json')['files'][file.name]
assert pin(published)['sha256']==read(w/'x61/receipt.json')['inputs']['3783b4f6:docs/optimization/native-game-runtime/evidence/iteration-0331/prone-command.patch']
deltas['E0333']=published.decode()
assert read(w/'x61/receipt.json')['delta']==pin(deltas['x61'].encode())['sha256']
assert read(w/'x63/receipt.json')['patch']==pin(deltas['x63'].encode())['sha256']
a58=audio/'build/worker/a58'
a59=audio/'build/worker/a59'
steps={}
for directory,keys in [(a58,['clc1','clp2','runc1','runp2']),(a59,['prior','prepset5','clset5','runset5'])]:
    for k in keys:
        d=directory/'logs'
        rec=read(d/(k+'.json'))
        assert rec.get('actual',rec.get('rc'))==0
        assert seal(d/(k+'.log'))['sha256']==rec['log']['sha256']
        steps[k]=dict(exit_code=0,log=seal(d/(k+'.log')),record=seal(d/(k+'.json')))
for k,r in read(w/'audio-a58/expected.json').items():
    if k not in ('c1','p2'):continue
    for name,val in r['sources'].items():assert pinp((a58/k/name).read_bytes())['sha256']==val,name
    assert seal(a58/(k+'.log'))['sha256']==r['log']
log0=(a58/'c1.log').read_bytes()
log1=(a58/'p2.log').read_bytes()
assert b'generic core line=85' in log0
assert log1.count(b'prone dt=')==18 and log1.count(b'aim previous=')==2
s=(a59/'logs/runset5.log').read_bytes()
assert pin(s)['sha256']=='9c6603c9fc4b0e621347a2666069d20ba8ba4830767e79e517a1273faea2ffd0'
assert b'A59 PASS' in s and b'child_exit 0' in s and b'C4013' not in (a59/'logs/clset5.log').read_bytes()
rows=[list(map(int,t)) for t in re.findall(rb'aim=(\d+) step=(\d+) fault=(\d+) ok=(\d+) core=(\d+) calls=(\d+) alloc=(\d+) released=(\d+) bytes=(\d+)',s)]
assert len(rows)==20 and sum(t[3]for t in rows)==12
for i,(mode,step,fault,ok,core,calls,alloc,freed,data)in enumerate(rows):
    assert core==1 and (mode,step)==divmod(i,10)
    assert fault==[0,0,1,0,2,0,3,0,4,0][step]
    assert calls==alloc and freed==(3 if not fault or fault==4 else fault-1)
    assert ok==(not fault) and data==64*freed
    if not ok:assert rows[i+1][3]==1
tree=animation/'build/worker/x63/tree'
b=tree.parent/'t4'
here=w/'x63'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def norm(p):return sha(p.read_bytes().replace(b'\r\n',b'\n'))
def data(p):return json.loads(p.read_bytes())
def closure(d):return {p.relative_to(d).as_posix():norm(p) for p in d.rglob('*') if p.is_file()}
report=data(b/'report.json')
compiler,run=report['steps']
assert report['status']=='passed' and compiler['exit_code']==run['exit_code']==0
assert '/DSETANIM_STANDALONE_LOOK=1' in compiler['command']
m=data(b/'actor-setanim-source-manifest.json')
assert m['all_body_matches'] and m['configuration']=='counted' and m['target_arch']=='x86'
assert all(rec['exact_match'] for rec in m['body_proofs'].values())
for a in m['sources']:assert sha((tree/a['path']).read_bytes())==a['sha256']
for a in m['fragments']:assert sha((b/a['path']).read_bytes())==a['sha256']
proof=m['core_body_proof']
core=(b/'setanim_ActorGenericTransactionCore.inc').read_text()
for a in reversed(proof['anchors']):
 assert core.count(a['generated'])==a['matches']
 core=core.replace(a['generated'],a['source'])
assert sha(core.encode())==proof['source_sha256']==proof['stripped_sha256']
assert core in (tree/'src/game/gsc_host/g_cod1_actor_generic_host.inc').read_text()
assert (b/'setanim_look.inc').read_text().strip() in (tree/'src/game/gsc_host/g_cod1_actor_look_host.inc').read_text()
assert Path(run['stdout']).resolve()==(b/'functional.stdout.log').resolve()
assert report['binary_sha256']==sha((b/'actor-setanim-transaction.exe').read_bytes())
dep=b/'actor-setanim-includes.json'
assert sha(dep.read_bytes())==report['dependencies_sha256']
includes={Path(s) for s in data(dep)['Data']['Includes']}
required={tree/'src/game/bg_cod1_actor_look14.h',b/'setanim_look.inc',b/'setanim_ActorGenericTransactionCore.inc',b/'setanim_ActorGenericTransaction.inc'}
assert required<=includes
r=report['resource_inputs'][0]
assert len(r['resources'])==6 and r['temporary_assets_removed'] and not r['commercial_bytes_in_build_directory']
stdout=Path(run['stdout']).read_text()
assert 'PASS actor setanim transaction cases=193' in stdout
assert 'original_ordinals=2078 target=1691 branch=1614 callbacks_per_operation=2' in stdout
assert data(here.parent/'x61/receipt.json')['ordinary'].items()<=closure(tree).items()
assert closure(tree)==closure(tree.parent/'replay')
summary=dict(sources=sha(json.dumps(closure(tree),sort_keys=True).encode()),patch=norm(here/'standalone.patch'),
             core=proof['source_sha256'],look=norm(b/'setanim_look.inc'),inputs=len(r['resources']),
             expected_cases=193,actual_configuration=m['configuration'],stage_exit=[compiler['exit_code'],run['exit_code']])
assert summary==read(here/'receipt.json')
sources=closure(tree)
write(w/'PATCHES.json',deltas)
write(w/'WORKERS.json',dict(inputs=checks,previous_pin=pin(published),steps=steps,cases=rows,
     x63=dict(report=seal(b/'report.json'),manifest=seal(b/'actor-setanim-source-manifest.json'),dependencies=seal(dep),
              output=seal(b/'functional.stdout.log'),source_count=len(sources),changed={k:sources[k] for k in sources if k in ('tools/tests/actor_setanim_transaction_test.c','tools/tests/run_actor_look_phase_test.py','tools/tests/run_actor_setanim_transaction_test.py')},**summary)))
print('PASS A58 / A59 and X61 / X63',len(sources),'retained test inputs, 193 SETANIM cases')
