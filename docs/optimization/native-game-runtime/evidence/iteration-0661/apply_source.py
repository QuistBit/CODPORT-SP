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

assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
assert not git('status','--porcelain')
plan=read(w/'INTEGRATION.json')
assert plan['parent']==parent and plan['src_tree']=='5ce825f4a3a0d8ca2055551ee51560e830866e92'
assert plan['tools_tree']=='e2aeb4adb7c33cf432dc95191586918807836693'
paths=set(["src/game/g_cod1_entity_host.h","src/game/gsc_host/g_cod1_actor_delete_receipts.inc","src/game/gsc_host/g_cod1_native_thread_frame.inc","src/game/gsc_host/g_cod1_training_turret_host.inc","src/game/gsc_host/g_cod1_turret_host.inc"])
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
