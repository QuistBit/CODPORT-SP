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
assert candidate['dll']['sha256']=='6028b81be64c637499903df177b3017f8332554e40711454f18e58c8da64bdbd'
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
