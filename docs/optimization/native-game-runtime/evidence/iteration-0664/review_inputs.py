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
assert prior==read(prev/'BUILD_INPUTS.json')
assert prior['src_tree']==active and prior['tools_tree']==tools

import runpy
assert __debug__
verified={}
files=read(where/'REVIEW_INPUTS.json')
assert {k:v['commit'] for k,v in files.items()}=={"motion-m83/audit.py":"d8e5dc564a1dae8ad12e57c86d6fcc5ffbe48fdd","motion-m91/progress.py":"8437bddd0d6bb1e189e7ec256a5782fd4bd5bae8","motion-m92/boundary.py":"c4e27c64a440cd0430403ee083886ebbec15f67b","motion-m93/README.md":"d51272d64dc157cad906784999c791f839addf6e","audio-a83/reply.py":"972fd5d8e321056a7535145711ffb7d4731ff164","audio-a74/map.py":"595a9f9e51dfeaf1fb1e0b1e4f4a21c47d927309","audio-a67/audio.py":"b1d775b349833f890ed64ae9071652e1bf2fc20b","audio-a74/pins.json":"595a9f9e51dfeaf1fb1e0b1e4f4a21c47d927309","audio-a67/pins.json":"b1d775b349833f890ed64ae9071652e1bf2fc20b"}
if where==w:
    check_base()
for name,info in files.items():
    if where==w:
        key=info['commit']+':docs/coordination/work/'+name
        data=git('show',key)
        assert info['blob']==blob(data)==rev(key) and pin(data)==dict(bytes=info['bytes'],sha256=info['sha256'])
        put(w/name,data)
    data=lf((where/name).read_bytes())
    assert info==dict(blob=blob(data),commit=info['commit'],**pin(data))
    verified[name]=pin(data)
print("Review",len(verified),aggregate(verified))
