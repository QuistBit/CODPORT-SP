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


assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
assert not git('status','--porcelain')
plan=read(w/'INTEGRATION.json')
assert plan['parent']==parent and plan['src_tree']=='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
assert plan['tools_tree']=='64114127239f95ea5791c6d63b043c0b4ff78b53'
paths=set(paths)
assert set(plan['files'])==paths
pending={}
for k,m in plan['files'].items():
    dest=root/k
    src=w/m['origin']
    assert dest.resolve(strict=True)==dest and src.resolve(strict=True).is_relative_to(w)
    assert seal(dest)==m['input'] and rev(parent+':'+k)==m['old_blob']==blob(lf(dest.read_bytes()))
    assert seal(src)==m['result'] and blob(lf(src.read_bytes()))==m['new_blob']
    tmp=w/'pending'/Path(k).name
    put(tmp,src.read_bytes())
    assert seal(tmp)==m['result']
    pending[k]=tmp
assert not git('status','--porcelain')
done={}
for k in sorted(paths):
    m=plan['files'][k]
    dest=root/k
    assert seal(dest)==m['input']
    os.replace(pending[k],dest)
    done[k]=seal(dest)
    assert done[k]==m['result']
    print(k,m['new_blob'],flush=True)
assert set(git('diff','--name-only').decode().splitlines())==paths
assert not git('diff','--cached','--name-only')
assert not git('diff','--check')
write(w/'APPLIED.json',dict(plan=seal(w/'INTEGRATION.json'),tracked=done))
