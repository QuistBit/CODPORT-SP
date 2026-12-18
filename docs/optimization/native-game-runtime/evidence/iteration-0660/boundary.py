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
index=read(w/'INDEX.json')
assert index['source_index']==git('write-tree').decode().strip() and not git('diff','--name-only')
av=verify_worker(audio,'audio-a65','e8a6e41d7a703ae1fb37c3f1213d449decaa11fd',6)
xv=verify_worker(animation,'x68','e822c2a382d04a3625cff580dcee343a58c66383',6)
a=audio/'build/worker/a65'
x=animation/'build/worker/x68'
def checkpoint(path,d,sha):
    h=seal(path)
    assert h['sha256']==sha
    d['checkpoint']=h
    cp=read(path)
    assert cp['head_sha']==d['commit'] and cp['last_operation']['exit_code']==0
    return cp
acp=checkpoint(a/'CHECKPOINT.json',av,'14ae27575eea3be282c80c8d3ecbb8734d2a8a3e95d757a290ce33fcfd23e4e8')
xcp=checkpoint(x.parent/'history/CHECKPOINT-0c4d88e7f45da3ab51ceaad83504c0f3b06ee65d08cca72fd8646133ef67861d.json',xv,'0c4d88e7f45da3ab51ceaad83504c0f3b06ee65d08cca72fd8646133ef67861d')
def verify_at(base,name,ref):
    p=base/name
    assert p.resolve(strict=True).is_relative_to(base.resolve())
    h=seal(p)
    assert all(ref[k]==v for k,v in h.items()),name
    return h
artifacts={}
for row in acp['artifacts']:
    if row['path'].startswith('build/worker/a65/'):
        p=row['path'].removeprefix('build/worker/a65/')
        artifacts[p]=verify_at(a,p,row)
assert all(f in artifacts for f in ('p1/test.c','p1/driver.exe','logs/reset.log','logs/reset.json'))
assert read(a/'logs/cl.json')['rc']==read(a/'logs/stage.json')['actual']==read(a/'logs/reset.json')['actual']==0
log=a/'logs/reset.log'
assert seal(log)['sha256']=='4a6c9320dd7353f8411ecf79a65595c05ca5c877feae1295713c8118106ed479'
assert b'child_exit 0 28 isolated inputs x 6 ancestor states x 2 old-time markers. Inactive leaf decisions 0 56 56 56 56 0. Identical recorded fields.' in log.read_bytes()
live=read(w/'observer/ENTRY.json')
inputs=read(w/'ordinary-inputs.json')['game']
catalog=read(w/'x68/receipt.json')
assert catalog['src_tree']==index['src'] and catalog['files']==387
assert catalog['parser_receipt']==read(w/'REUSE.json')[catalog['parser']]
assert catalog['atr']['sha256']==live['analysis']['resource']['asset']
for name,h in catalog['sources'].items():assert h==seal(root/name)==inputs[name]
for name,h in read(w/'audio-a65/pins.json').items():
    assert inputs[name]['sha256']==h==seal(root/name)['sha256']
    if name.endswith('.h'):assert seal(a/'p1'/Path(name).name)['sha256']==h
entry,=[v for v in read(a/'logs/reset.json')['inputs']if v['path'].endswith('/console.log')]
assert Path(entry['path']).resolve()==root/'build/native-campaign-runtime/e0662-weights-observer/profile/main/console.log'
assert seal(Path(entry['path']))==live['artifacts']['console.log']=={k:entry[k]for k in ('bytes','sha256')}
av.update(artifacts=aggregate(artifacts),inputs=len(artifacts),log=seal(log),replay=entry['sha256'],cases=336,choices=[0,56,56,56,56,0])
logs={}
for row in xcp['checks']:
    if type(row)!=dict or 'logs/x68-' not in str(row.get('log','')):continue
    f=row['log']
    recorded=verify_at(animation,f['path'],f)
    logs[row['name']]=dict(log=recorded,exit_code=row['exit_code'])
    if row['name']=='compare':
        lines=(animation/f['path']).read_bytes()
        for n,r in live['analysis']['resource']['rows'].items():
            assert (n+' '+str([r['parent'],r['flags'],r['children'],0])).encode() in lines
assert all(logs[k]['exit_code']==0 for k in ('compile11','compare','verify','verified','diff2'))
assert logs['compile']['exit_code']==2 and logs['diff']['exit_code']==2
assert b'ordinal' in lines
body=(x/'build-rows.inc').read_bytes()
assert lf(body) in lf((root/'src/game/gsc_host/g_cod1_actor_generic_host.inc').read_bytes())
xv.update(logs=logs,catalog=catalog['atr']['sha256'],native_build_block=pin(lf(body)),nodes=2078)
write(w/'BOUNDARY.json',dict(A65=av,X68=xv,source_index=index['source_index'],weight_resets=0,
    set_anim_reset_count=None,common=[254,5,4,0],unobserved='current zero with a positive goal, arbitrary admissible input only'))
print('X68 real catalog 2078, A65',len(artifacts),'pins, 336 cases. 84 SetWeight calls bypass reset, SetAnim underdetermined.')
