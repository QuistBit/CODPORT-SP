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
m78=verify_worker(motion,'motion-m78','3c8e02d492ffe486200528dc780eb2e7c8c6eed1',2)
m79=verify_worker(motion,'motion-m79','cb863203ba803509022807e2ee0027fd1b01401a',4)
m80=verify_worker(motion,'motion-m80','4aec0648421e9a53b4d8fadb12a24e18a05fbe58',3)
component=motion/'build/worker/m79/gamma'
cp=component.parent.parent/'checkpoint-history/fbae4dfeefdd38d241464ed969dd44dadb5319943cc427a7ac6f1170ddb4e846.json'
assert seal(cp)['sha256']=='fbae4dfeefdd38d241464ed969dd44dadb5319943cc427a7ac6f1170ddb4e846'
prior_cp=read(cp)
assert prior_cp['head_sha']==m79['commit'] and prior_cp['last_operation']['exit_code']==0
artifacts={}
for row in prior_cp['artifacts']:
    if row['path'].startswith('build/worker/m79/gamma/'):
        f=motion/row['path']
        assert f.resolve(strict=True).is_relative_to(component.resolve())
        h=seal(f)
        assert all(row[k]==v for k,v in h.items()),f
        assert f.parent==component and f.name not in artifacts
        artifacts[f.name]=h
logs={}
for row in prior_cp['checks']:
    if type(row)!=dict or 'logs/m79-' not in str(row.get('log','')):continue
    entry=row['log']
    p=motion/entry['path']
    assert p.resolve(strict=True).is_relative_to((component.parent.parent/'logs').resolve())
    h=seal(p)
    assert all(entry[k]==v for k,v in h.items())
    logs[row['name']]=dict(exit_code=row['exit_code'],log=h)
    if row['name']=='run_gamma':raw=p.read_bytes()
assert all(logs[k]['exit_code']==0 for k in ('gamma','run_gamma','pins','record','commit'))
receipt=read(w/'motion-m79/receipt.json')
assert receipt['compiler_rc']==receipt['test_rc']==0
assert receipt['exe'].encode() in raw and receipt['output'].encode() in raw
for name,k in [('m79.exe','exe'),('cl.log','compiler_log'),('run.log','stdout')]:
    assert seal(component/name)['sha256']==receipt[k]==artifacts[name]['sha256']
assert (component/'run.log').read_bytes().decode().strip()==receipt['output']
assert receipt['output']=='M79 x86 schedules=25 cursors=22 runners=7 steps=8 controlled_note=1 bucket=1 early_delete=1 same_skip=1 refusals=11'
for k,h in receipt['headers_lf'].items():assert pin(lf((root/k).read_bytes()))['sha256']==h,k
for k,h in receipt['fragments'].items():assert seal(component/k)['sha256']==artifacts[k]['sha256']==h
assert receipt['parent']==rev(parent+'^')
for k,h in receipt['inputs'].items():
    b=(prev/k).read_bytes() if k=='CHANGE.json' else lf((root/k).read_bytes())
    assert pin(b)['sha256']==h,k
assert (component/'g_cod1_entity_host.h').read_bytes()==lf((w/'ordinary-src/src/game/g_cod1_entity_host.h').read_bytes())
proof=read(w/'COMPONENT.json')
correction=read(w/'motion-m80/correction.json')
assert seal(w/'motion-m80/correction.json')['sha256']=='d8c168c9a688736b8d6d7ccafbac3aed21f3547a9851e7523318c2de1d9cb74e'
for row in correction['authoritative']:
    f=motion/row['path']
    assert f.resolve(strict=True).parent==motion/'build/worker/m75/final'
    h=seal(f)
    assert h==proof['M75']['artifacts'][f.name] and all(row[k]==v for k,v in h.items())
assert proof['src']==source_tree==read(w/'candidate/ENTRY.json')['src']
m79.update(checkpoint=seal(cp),logs=logs,artifacts=artifacts,output=receipt['output'],fragments=len(receipt['fragments']),
            headers=len(receipt['headers_lf']),schedules=25,refusals=11,controlled_services=True)
write(w/'CURSOR.json',dict(M78=m78,M79=m79,M80=m80,src_tree=source_tree,unchanged_after_observation=True))
print('M79',len(artifacts),'pins,',len(logs),'logs,',m79['output'])
print('M80',len(correction['authoritative']),'final artifacts resolved by full paths')
