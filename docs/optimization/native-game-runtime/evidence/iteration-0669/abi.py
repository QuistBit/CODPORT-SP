from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0669'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='ac1e34c646884d38b09a506803e1b15213ea0c71'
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


active='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
branch='optimization/native-game-runtime'
d=ev.parent
opt=d.parent
team=root/'docs/coordination'
def check_base():
    assert rev('HEAD')==rev('origin/'+branch)==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==branch.encode()
    assert not git('status','--porcelain')
def save(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())
def previous(n,f):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/f).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][f],f
    return json.loads(data)

prev=w.parent/'iteration-0666'
accepted=w.parent/'iteration-0668'
prior_ev=ev/'iteration-0666'
retained=w.parent/'iteration-0659'
previous14=w.parent/'iteration-0661'
paths=["src/game/gsc_host/g_cod1_actor_observation.inc","src/game/gsc_host/g_cod1_actor_registry.inc"]
tests=["tools/tests/actor_retirement_links_test.c","tools/tests/run_actor_retirement_links_test.py"]
worker='a0c7edfcdc1bf6028653fc64a6e7c5297a4c57e2'
prior=previous(668,'BUILD_INPUTS.json')
assert active==prior['src_tree'] and tools==prior['tools_tree']
assert prior['game']==previous(666,'GAME.json')['dll']
where=Path(__file__).resolve().parent
if where==w:assert prior==read(accepted/'BUILD_INPUTS.json')

check_base()
prior=read(retained/'PRIOR.json')
candidate=read(w/'GAME.json')
report=read(ev/'iteration-0301/GAME-build.json')
proof=read(ev/'iteration-0320/GAME-build.json')['abi_inputs']
a=read(ev/'iteration-0295/GAME_ACCEPTANCE.json')['loaded_modules']
ui,=[x for x in a if x['name']=='uix86.dll']
inputs={'abi.exe':proof['probe'],'cgamex86.dll':proof['CGAME'],'uix86.dll':{k:ui[k]for k in ('bytes','sha256')},'soft_oal.dll':proof['OpenAL']}
assert inputs=={k:v for k,v in prior['abi'].items()if k!='qagamex86.dll'}
args=[Path(k) for k in report['ABI']['command']]
args[1]=w/'ordinary/bin/qagamex86.dll'
assert candidate['dll']['sha256']=='5fe8f957e6008ed52c44d6f6485fc1a694a03ae3ad8266f8c3420dbc1231fc89'
assert args[0]==companion/'abi/abi.exe'
assert all(k.parent==companion/'windows-x86/bin' for k in args[2:])
assert [k.name for k in args]==['abi.exe','qagamex86.dll','cgamex86.dll','uix86.dll','soft_oal.dll']
inputs[args[1].name]=candidate['dll']
assert {p.name:seal(p)for p in args}==inputs
r=subprocess.run(args,cwd=w,capture_output=True,timeout=30)
put(w/'ABI.out',r.stdout)
put(w/'ABI.err',r.stderr)
print(r.returncode,r.stdout.strip(),flush=True)
assert r.returncode==0 and not r.stderr and lf(r.stdout).decode()==report['ABI_result']==prior['prior_check']
write(w/'ABI.json',dict(inputs=inputs,result=r.stdout.decode().strip(),stdout=pin(r.stdout),stderr=pin(r.stderr),exit_code=r.returncode))
