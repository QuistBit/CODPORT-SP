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

assert rev('HEAD')==parent
ix=read(w/'INDEX.json')
assert git('write-tree').decode().strip()==ix['source_index']
assert not git('diff','--name-only')
assert os.environ.get('VSCMD_ARG_TGT_ARCH')=='x86'
for program in ['cl','link']:
    p=Path(shutil.which(program)).resolve()
    assert p.parent.name.lower()=='x86'
argv=['python','-B','tools/tests/run_xanim_commands_test.py']
proc=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
put(w/'stock.log',proc.stdout)
print(proc.stdout.decode(errors='replace'),flush=True)
assert proc.returncode==0
result=lf(proc.stdout)
assert read(w/'DISPATCH.json')['result'].strip().encode() in result
assert b'1296' in result and b'12960' in result
write(w/'STOCK.json',dict(parent=parent,index=ix,argv=argv,exit_code=proc.returncode,output=pin(proc.stdout),results=result.decode().strip().splitlines(),retail=False))
