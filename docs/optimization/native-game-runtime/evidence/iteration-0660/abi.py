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
check_base()
prior=read(prev/'PRIOR.json')
candidate=read(w/'GAME.json')
report=read(ev/'iteration-0301/GAME-build.json')
proof=read(ev/'iteration-0320/GAME-build.json')['abi_inputs']
a=read(ev/'iteration-0295/GAME_ACCEPTANCE.json')['loaded_modules']
ui,=[x for x in a if x['name']=='uix86.dll']
inputs={'abi.exe':proof['probe'],'cgamex86.dll':proof['CGAME'],'uix86.dll':{k:ui[k]for k in ('bytes','sha256')},'soft_oal.dll':proof['OpenAL']}
assert inputs=={k:v for k,v in prior['abi'].items()if k!='qagamex86.dll'}
args=[Path(k) for k in report['ABI']['command']]
args[1]=w/'ordinary/bin/qagamex86.dll'
assert candidate['dll']['sha256']=='98089d8cf91c9b2fb17f125ace432110f754c25bb153f9f2053364a9f0f689f9'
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
