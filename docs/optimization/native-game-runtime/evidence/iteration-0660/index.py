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
assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
plan=read(w/'INTEGRATION.json')
applied=read(w/'APPLIED.json')
paths=sorted(["src/game/gsc_host/g_cod1_actor_active_prone.inc","src/game/gsc_host/g_cod1_actor_aim_at_pos.inc","src/game/gsc_host/g_cod1_actor_generic_host.inc","src/game/gsc_host/g_cod1_actor_immediate_host.inc","tools/tests/actor_setanim_transaction_test.c","tools/tests/run_actor_look_phase_test.py","tools/tests/run_actor_setanim_transaction_test.py"])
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
