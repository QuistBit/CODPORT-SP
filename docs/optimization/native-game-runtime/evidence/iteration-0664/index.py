from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0664'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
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


prev=w.parent/'iteration-0661'
retained=w.parent/'iteration-0659'
prior_ev=ev/'iteration-0661'
cadence=w.parent/'iteration-0663'
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
paths=["src/game/gsc_host/g_cod1_native_thread_frame.inc","tools/tests/actor_read_phase_test.c","tools/tests/run_actor_pose_read_test.py"]
frame,ctest,ptest=paths
where=Path(__file__).resolve().parent
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def previous(n,f):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/f).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][f],f
    return json.loads(data)
prior=previous(661,'BUILD_INPUTS.json')
if where==w:assert prior==read(prev/'BUILD_INPUTS.json')
assert prior['src_tree']==active and prior['tools_tree']==tools


assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
plan=read(w/'INTEGRATION.json')
applied=read(w/'APPLIED.json')
paths=sorted(paths)
assert applied['plan']==seal(w/'INTEGRATION.json')
assert sorted(plan['files'])==sorted(applied['tracked'])==paths
assert sorted(line[3:] for line in git('status','--porcelain').decode().splitlines())==paths
for k in paths:
    meta=plan['files'][k]
    assert seal(root/k)==applied['tracked'][k]==meta['result']
    assert meta['new_blob']==blob(lf((root/k).read_bytes()))
    assert meta['old_blob']==rev(parent+':'+k)
git('add','--',*paths)
assert not git('diff','--cached','--check')
assert not git('diff','--name-only')
assert sorted(git('diff','--cached','--name-only').decode().splitlines())==paths
snapshot=git('write-tree').decode().strip()
for folder in ('src','tools'):
    assert rev(snapshot+':'+folder)==plan[folder+'_tree']
for k in paths:assert rev(snapshot+':'+k)==plan['files'][k]['new_blob']
write(w/'INDEX.json',dict(parent=parent,src=plan['src_tree'],tools=plan['tools_tree'],files=paths,source_index=snapshot))
print(snapshot,paths)
