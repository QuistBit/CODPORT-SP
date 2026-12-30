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


assert rev('HEAD')==parent
ix=read(w/'INDEX.json')
plan=read(w/'INTEGRATION.json')
assert git('write-tree').decode().strip()==ix['source_index']
for k in paths:assert seal(root/k)==plan['files'][k]['result']
out=w/'phase-asan'
assert not out.exists()
assert os.environ['VSCMD_ARG_TGT_ARCH'].lower()=='x86'
args=[sys.executable,'-E','-s','-B',ptest,'--suite','phase','--asan','--build-dir',str(out.relative_to(root))]
r=subprocess.run(args,cwd=root,capture_output=True,timeout=160)
put(w/'asan.out',r.stdout)
put(w/'asan.err',r.stderr)
print(r.returncode,r.stdout[-180:],r.stderr[-460:])
assert not r.returncode and not r.stderr
data=read(out/'report.json')
assert data['status']=='passed' and data['suite']=='phase' and data['asan'] and len(data['steps'])==2
guards=read(w/'GUARDS.json')['after']
assert lf(r.stdout).strip().decode()==data['output'].strip()==guards['output']
assert b'gsc_session_timing' in (out/'read_phase_actual.inc').read_bytes()
assert lf((out/'read_phase_actual.inc').read_bytes())==lf((w/'phase-after/read_phase_actual.inc').read_bytes())
assert '/fsanitize=address' in data['command'] and '/Od' in data['command']
for k,p in ((data['runner'],ptest),(data['proof']['primary'],ctest),(data['proof']['phase_source'],frame)):
    assert all(v==k[key] for key,v in seal(root/p).items())
steps=[]
for row in data['steps']:
    assert row['exit_code']==0 and not Path(row['stderr']).read_bytes()
    steps.append(dict(exit_code=0,out=seal(Path(row['stdout'])),err=seal(Path(row['stderr']))))
write(w/'ASAN.json',dict(inputs={k:seal(root/k)for k in paths},steps=steps,runner_exit=0,
        output=data['output'].strip(),generated=seal(out/'read_phase_actual.inc'),binary=seal(out/'actor-eye-query.exe'),
        runtime=seal(out/'clang_rt.asan_dynamic-i386.dll'),report=seal(out/'report.json'),compiler=seal(Path(shutil.which('cl')))))
