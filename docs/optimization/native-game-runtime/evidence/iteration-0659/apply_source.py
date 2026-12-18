"""Apply the three individually verified inputs. The Git index is a separate step."""
from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0659'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='3783b4f67fa11f67f9269726a6442b6203378b70'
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

assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
assert not git('status','--porcelain')
plan=read(w/'INTEGRATION.json')
assert plan['parent']==parent and plan['src_tree']=='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
assert plan['tools_tree']=='9e010f493cc7c59cb460b787ce3d5fddffbe8698'
paths={aim,weight,'tools/tests/xanim_game_command_test.c'}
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
