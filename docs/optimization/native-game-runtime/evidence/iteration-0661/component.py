"""Join the original consumer and the recent real deletion producer to the linked E0663 sources."""
from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0661'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='5219a9106bc75feee7bd23c6887a3732bbeb7c91'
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

prev=w.parent/'iteration-0660'
prior_ev=ev/'iteration-0660'
active='9d66bea94e061e91efea75827a624a7f76b5706e'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
retained=w.parent/'iteration-0659'
historical=ev/'iteration-0334'
prior=read(prior_ev/'BUILD_INPUTS.json')
source_tree='5ce825f4a3a0d8ca2055551ee51560e830866e92'
def historical_bytes(k):
    file=historical/k
    data=lf(file.read_bytes())
    assert pin(data)==read(historical/'MANIFEST.json')['files'][k]
    return data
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
check_base()
import runpy,io,contextlib
motion=Path(sys.argv[1])
m68=verify_worker(motion,'motion-m68','54f06f3c5bbc24a79b29b11d5e73158fcf6345b5',3)
m74=verify_worker(motion,'motion-m74','8d8885714cc3d5716f8552ee73417e7952f11989',2)
m75=verify_worker(motion,'motion-m75','a0c7edfcdc1bf6028653fc64a6e7c5297a4c57e2',4)
component=motion/'build/worker/m75/final'
cp=component.parent.parent/'checkpoint-history/26a5d039894abcb69f7e545a8a15c93998b99445e908e099205a1af4dd983f0e.json'
assert seal(cp)['sha256']=='26a5d039894abcb69f7e545a8a15c93998b99445e908e099205a1af4dd983f0e'
prior_cp=read(cp)
assert prior_cp['head_sha']==m75['commit'] and prior_cp['last_operation']['exit_code']==0
artifacts={}
for row in prior_cp['artifacts']:
    if row['path'].startswith('build/worker/m75/final/'):
        f=motion/row['path']
        assert f.resolve(strict=True).is_relative_to(component.resolve())
        h=seal(f)
        assert all(row[k]==v for k,v in h.items()),f
        assert f.parent==component and f.name not in artifacts
        artifacts[f.name]=h
logs={}
for row in prior_cp['checks']:
    if type(row)!=dict or 'logs/m75-' not in str(row.get('log','')):continue
    entry=row['log']
    p=motion/entry['path']
    assert p.resolve(strict=True).is_relative_to((component.parent.parent/'logs').resolve())
    h=seal(p)
    assert all(entry[k]==v for k,v in h.items())
    logs[row['name']]=dict(exit_code=row['exit_code'],log=h)
    if row['name']=='final_run':raw=p.read_bytes()
assert all(logs[k]['exit_code']==0 for k in ('final_sources','final_x86','final_run','review','commit'))
receipt=read(w/'motion-m75/receipt.json')
assert receipt['compiler_rc']==receipt['test_rc']==0
out=lf(raw.split(b'\n',1)[1].split(b' \r\n')[0])
assert pin(out)['sha256']==receipt['test_stdout']
assert b'failure=1 notifications=1 unlinks=0 live=1 failed=1 no_replay=1' in out
assert b'failure=3 notifications=1 unlinks=1 live=1 failed=1 no_replay=1' in out
assert b'success x86=1 real_free=1 real_commit=1 stale_epoch_generation=refused peer=unchanged' in out
assert b'/WX' in (component/'x86.cmd').read_bytes()
assert artifacts['m75.exe']['sha256']==receipt['executable']
assert receipt['fragments']==read(component/'sources.json')['fragments']
for k,h in receipt['fragments'].items():assert seal(component/k)['sha256']==artifacts[k]['sha256']==h
assert receipt['parent']==rev(parent+'^')
for k,h in receipt['inputs'].items():
    b=(prev/k).read_bytes() if k=='CHANGE.json' else lf((root/k).read_bytes())
    assert pin(b)['sha256']==h,k
for k,h in receipt['headers'].items():
    assert seal(root/k)['sha256']==seal(prev/'ordinary-src'/k)['sha256']==h
assert len(receipt['headers'])==33
assert (component/'g_cod1_entity_host.h').read_bytes()==lf((w/'ordinary-src/src/game/g_cod1_entity_host.h').read_bytes())
sys.argv=[str(w/'motion-m74/audit.py'),str(prev)]
with contextlib.redirect_stdout(io.StringIO()):
    review=runpy.run_path(sys.argv[0])
delta=read(w/'CHANGE.json')
assert set(review['after'])==set(delta['files'])
for k,b in review['after'].items():assert lf((w/'ordinary-src'/k).read_bytes())==b
game=read(w/'GAME.json')
assert game['src_tree']==source_tree and game['dll']==read(w/'ABI.json')['inputs']['qagamex86.dll']
assert all(k in game['consumers'] for k in ('src/game/g_spawn.c','src/game/g_utils.c',host,'src/game/gsc_host/g_cod1_gsc_test.c'))
program=json.loads(historical_bytes('COURSE_RETIREMENT.json'))
assert rev(program['source_parent']+':src')==program['production_src_tree']
previous_paths=git('diff','--name-only',program['source_parent'],parent,'--','src/game','src/qcommon').decode().splitlines()
assert sorted(previous_paths)==sorted(read(prior_ev/'CHANGE.json')['cumulative_game'])
assert not set(receipt['headers']).intersection(previous_paths)
assert not set(delta['files']).intersection(previous_paths)
for name in ('course_retirement_test.c','run_course_component.py'):
    assert historical_bytes(name)==git('show',parent+':'+(historical/name).relative_to(root).as_posix())
evidence=[]
for folder,proof in zip(('component-plain-final','component-asan-final'),program['plain_and_asan'],strict=True):
    path=w.parent/'iteration-0334'/folder
    assert proof==read(path/'report.json') and proof['status']=='passed'
    assert proof['asan']==('asan'in folder)
    assert proof['output']=='COURSE_RETIREMENT_RESULT cases=12 producer=controlled receipt_and_cursor=actual'
    assert proof['components']==review['fragments']=={k:seal(path/k)for k in proof['components']}
    assert seal(path/'course_retirement.exe')==proof['executable']
    assert (path/'run.log').read_bytes().strip()==proof['output'].encode()
    evidence.append(dict(**proof,logs={k:seal(path/k)for k in ('compile.log','run.log')}))
m75.update(checkpoint=seal(cp),logs=logs,output=out.decode().splitlines(),artifacts=artifacts,headers=33)
write(w/'COMPONENT.json',dict(M68=m68,M74=m74,M75=m75,consumer=evidence,previous_paths=previous_paths,
    src=source_tree,compiled_units=len(game['consumers']),cases_per_mode=12,selected_fragments=len(review['sel']),
    independent_producer=True,early_only=True,actual_map=False,engine_and_vm_controlled=True))
print('12 cases per historical mode,',len(review['fragments']),'identical fragments, M75',len(artifacts),'pins, 33 header matches')
print(out.decode().strip())
