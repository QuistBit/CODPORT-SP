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
import runpy
assert not git('diff','--name-only')
assert git('write-tree').decode().strip()==read(w/'INDEX.json')['source_index']
audio=Path(sys.argv[1])
av=verify_worker(audio,'audio-a66','3c66509c2b3f33e434a312c59498cf4854716b75',3)
path=audio/'build/worker/a66/CHECKPOINT.json'
assert seal(path)['sha256']=='bb7cc27063e99e67d17adbb92905baf441a91e3a60599dc46f11e5e0f743c724'
cp=read(path)
assert cp['head_sha']==av['commit'] and cp['last_operation']['exit_code']==0
av['checkpoint']=seal(path)
plan=read(w/'BUILD_INPUTS.json')
ordinary=read(w/'ordinary-inputs.json')
stage=ordinary['overlay']
game=ordinary['game']
assert aggregate(game)==plan['game_inputs'] and len(game)==1011
assert all(seal(root/k)==v for k,v in game.items())
audited={k for k in stage if k.startswith(('src/game/','src/qcommon/'))}
assert len(audited)==468 and len(audited.intersection(game))==389
assert all(stage[k]==game[k]for k in stage.keys()&game.keys())
assert all(seal(w/'ordinary-src'/k)==stage[k] for k in audited)
extra=game.keys()-audited
markers=['C1GARecord','cod1GenericActors','c1atl14Node_t','C1ClockWriteNode(','C1ATL14_SetGoal','C1AAW14_','C1AGT14_','C1XAnim','currentWeight','goalWeight']
for k in extra:
    source=(root/k).read_bytes()
    assert not any(token.encode()in source for token in markers),k
trace=read(w/'TRACE_GAME.json')
overlay={p.relative_to(w/'trace-src').as_posix():seal(p)for p in (w/'trace-src').rglob('*') if p.is_file()}
assert aggregate(overlay)==trace['consumed']
ob=read(w/'OBSERVER.json')
assert {k:v for k,v in overlay.items()if stage[k]!=v}==ob['delta']
assert trace['dll']==plan['trials']['observer']['modules']['qagamex86.dll']
assert read(w/'BOUNDARY.json')['A65']['choices']==[0,56,56,56,56,0]
module=runpy.run_path(str(w/'audio-a66/audit.py'))
pak=Path(sys.argv[2])
log=root/'build/native-campaign-runtime/e0662-weights-observer/profile/main/console.log'
assert seal(log)==plan['trials']['observer']['console']
assert module['catalog'](pak)==(50,1397,1446)
fp=module['fingerprint'](w/'ordinary-src')
assert fp[:2]==(468,'68af14e32fac351f8705dda33dca53b3c29c94e6978c6c038f582da408199323')
rows=module['receipts'](log.read_bytes())
assert len(rows)==28
assert module['bits'](module['f'](module['EPS'])**2)==module['TINY']
requests={}
eps=module['EPS']
for n in range(3):
    key=rows[0][22+n]
    vals=[r[25+n] for r in rows]
    requests[key]=[vals.count(0),sum(0<v<eps for v in vals),sum(v>=eps for v in vals)]
assert requests=={283:[7,14,7],255:[0,0,28],281:[21,0,7]}
for r in rows:
    assert r[20:25]==(282,284,283,255,281)
    assert r[28:31]==(0x3f800000,0x3dcccccd,0x3f800000)
    assert all(r[j]>0 and r[j+1]==0x3f800000 for j in (55,63,67,71))
# A65's arbitrary valid rows remain counterexamples if the origin of the
# common ancestor is unknown. The argument for GAME is inductive.
result=dict(A66=av,source_index=read(w/'INDEX.json')['source_index'],audited=fp,direct_matches=389,
    remainder=len(extra),markers=markers,receipt=seal(log),observer_source_delta=ob['delta'],
    model='Fresh dense owner, ordinary writer closure, nearest binary32 stores, no arbitrary imported rows.',
    argument='See audio-a66/README.md. Derived from transitions, not a branch counter. No client conclusions.',
    summaries=['zero','positive below epsilon','effective'],requests=requests,
    calls=len(rows)*2,inferred_inactive_resets=0,actual_branch_counter=False,weight_results=len(rows)*3)
write(w/'INVARIANT.json',result)
print('A66',fp[:2],len(extra),'additional inputs, groups',requests)
