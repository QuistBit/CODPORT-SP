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

check_base()
assert os.environ['VSCMD_ARG_TGT_ARCH']=='x86'
assert not any(os.environ.get(k) for k in ('CL','_CL_','LINK','_LINK_'))
change=read(w/'CHANGE.json')
ready=read(w/'PAIRED.json')
assert ready['original_runner']['available']
old={k:git('show',parent+':'+k) for k in paths}
new={k:(w/'ordinary-src'/k).read_bytes() for k in paths}
for k in paths:
    assert old[k]==(root/k).read_bytes()
    assert pin(new[k])==change['files'][k]['result']
sys.path.insert(0,str(root/'tools/tests'))
import run_actor_pose_read_test as impl
a=impl.abi
fn=lambda v:a.function(v.decode(),'int G_Cod1GscActorReadPhase(')
def build(label,updated):
    out=w/label
    out.mkdir(exist_ok=True)
    args,exe,proof=impl.build(out,'phase',False)
    generated=out/'read_phase_actual.inc'
    assert seal(generated)==ready['original_runner']['inc']
    contents=generated.read_text()
    assert contents.endswith(fn(old[frame]))
    source=out/'test.c'
    b=new[ctest]
    if not updated:
        # Keep identical assertions on both sides, change only the supplied leaf.
        i=b.index(b'int gsc_session_timing(')
        k=b.index(b'int gsc_session_r237_frame_view(',i)
        v=old[ctest]
        b=b[:i]+v[v.index(b'int gsc_session_snapshot('):v.index(b'int gsc_session_r237_frame_view(')]+b[k:]
    else:
        generated.write_text(contents[:-len(fn(old[frame]))]+fn(new[frame]),encoding='utf-8')
    put(source,b)
    args[args.index(str(root/ctest))]=str(source)
    assert args[0]==shutil.which('cl') and args.count('/O2')==1
    # Anchor the test's unchanged relative GAME includes to their original directory.
    args.insert(1,'/I'+str(root/'tools/tests'))
    r=subprocess.run(args,cwd=out,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=80)
    put(out/'build.log',r.stdout)
    if r.returncode:print(r.stdout[-750:])
    assert not r.returncode

    use=read(out/'pose-dependencies.json')['Data']
    assert Path(use['Source']).resolve()==source
    headers={Path(k).resolve() for k in use['Includes']}
    assert all(f in headers for f in (generated,root/'src/game/g_local.h',root/'src/game/g_cod1_actor_read_phase.h',root/'src/game/cod1_gsc/gsc_session.h'))
    exe_hash=seal(exe)
    p=subprocess.run([exe],cwd=out,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30)
    put(out/'run.log',p.stdout)
    assert p.returncode==0 and exe_hash==seal(exe),p.stdout
    result=lf(p.stdout).strip()
    assert result==b'ACTOR_READ_PHASE_RESULT cases=38 stages=10 rejected_output_unchanged=1 instance_identity=1'
    assert result in new[ptest] and result not in old[ptest]
    print(label,result)
    return dict(provider='timing' if updated else 'snapshot',generated=seal(generated),test=pin(b),
                inputs=aggregate(sorted((seal(f)for f in headers if f!=generated),key=lambda d:d['sha256'])),
                compile_exit=r.returncode,build_log=pin(r.stdout),binary=exe_hash,exit_code=p.returncode,output=result.decode(),log=pin(p.stdout))
before=build('phase-before',False)
after=build('phase-after',True)
assert before['output']==after['output'] and after['test']==pin(new[ctest])
assert before['inputs']==after['inputs'] and before['generated']!=after['generated']
write(w/'GUARDS.json',dict(before=before,after=after,stage_count=10,upper_reject=True,current_valid=True,
    null_output_reject=True,previous_negative_case_7_incorrect=True))
