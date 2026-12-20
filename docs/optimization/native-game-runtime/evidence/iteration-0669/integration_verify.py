from pathlib import Path
import sys, hashlib, subprocess, json, os, re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0669'
base=w.parent/'iteration-0658/baseline'
pristine=base/'profile-src'
last=w.parent/'iteration-0663'
where=Path(__file__).resolve().parent
active='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
parent='ac1e34c646884d38b09a506803e1b15213ea0c71'
historical='de7e0f8b1960eb413ae8cfbe9f4e4ffd847c3f49'
proof_src='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
stage=w/'compile-game'
gfields=w/'game-fields'
kit=w/'kit'
def git(*args):return subprocess.check_output(['git',*args])
def value(*args):return git(*args).decode().strip()
def rev(item):return value('rev-parse',item)
def hashbytes(data):return hashlib.sha256(data).hexdigest()
def pin(data):return dict(bytes=len(data),sha256=hashbytes(data))
def seal(path):return pin(path.read_bytes())
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def lf(data):return data.replace(b'\r\n',b'\n')
def read(path):return json.loads(path.read_bytes())
def put(path,data):
    if path.exists():assert path.read_bytes()==data,path
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:f.write(data)
def write(path,record):put(path,(json.dumps(record,indent=2,sort_keys=True)+'\n').encode())
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert value('branch','--show-current')=='optimization/native-game-runtime'
    assert not git('status','--porcelain')
def historic(n,name):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/name).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][name],name
    return json.loads(data)

def scan(folder):return {p.relative_to(folder).as_posix():seal(p) for p in folder.rglob('*') if p.is_file()}
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())

edits=["src/game/gsc_host/g_cod1_actor_observation.inc","src/game/gsc_host/g_cod1_actor_registry.inc"]
additions=["tools/tests/actor_retirement_links_test.c","tools/tests/run_actor_retirement_links_test.py"]
proposal='dcc17d5ce92a5a5c0fa4021db9c4eee4188646ec'
target_tools='d9507c8fd58f6b60dd0bab4bd22b90f9028bf961'
program='5fe8f957e6008ed52c44d6f6485fc1a694a03ae3ad8266f8c3420dbc1231fc89'
observer='4b2f5a91d91c3ca13eb27e560bac6f28fc61b80259fbd011ea96ebed176e472f'
unit='src/game/gsc_host/g_cod1_entity_host.c'
def head():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert value('branch','--show-current')=='optimization/native-game-runtime'
def require(plan):
    assert plan['iteration']==669 and plan['experiment']=='E0671'
    assert plan['parent']==parent and plan['before']==active and plan['before_tools']==tools
    assert plan['src_tree']==proposal and plan['tools_tree']==target_tools
    assert plan['game']['sha256']==program and plan['modules']['qagamex86.dll']['sha256']==observer
    assert sorted(plan['files'])==edits and sorted(plan['added'])==additions
    return {**plan['files'],**plan['added']}
import runpy
plan=read(w/'INTEGRATION.json')
entries=require(plan)
v=read(w/'APPLIED.json')
assert v['plan']==seal(w/'INTEGRATION.json')
assert v['tracked']=={k:m['result'] for k,m in plan['files'].items()}
assert v['added']=={k:m['result'] for k,m in plan['added'].items()}
code=runpy.run_path(str(w/'integration.py'))
confirmed,cases=code['review'](True)
assert confirmed==plan and cases==read(w/'M75.json')
receipts={p:seal(w/p)for p in ('INTEGRATION.json','APPLIED.json','M75.json','D04.json','GAME.json','CHANGE.json','REUSE.json','ABI.json','GAME_LINKED.json','candidate/PAIR.json','candidate/ENTRY.json','DIRECT_ENTRY.json','R47.json')}
write(w/'BUILD_INPUTS.json',dict(**plan,integrated=True,receipts=receipts))
print('exact inputs, SHA256 and complete dependency comparison',len(entries),plan['game'],plan['abi'])
