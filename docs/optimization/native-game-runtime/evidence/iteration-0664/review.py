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

assert os.environ['VSCMD_ARG_TGT_ARCH']=='x86'
assert not any(os.environ.get(k) for k in ('CL','_CL_','LINK','_LINK_'))
check_base()
census=read(w/'CENSUS.json')
out=w/'paired'
out.mkdir(exist_ok=True)
cl=Path(shutil.which('cl.exe'))
tools={name:seal(cl.parent/name) for name in ('cl.exe','c1.dll','c2.dll','link.exe')}
def run(d,name,command):
    args=aggregate(list(map(str,command)))
    f=d/(name+'.json')
    log=d/(name+'.log')
    if f.exists():
        r=read(f)
        assert r['exit_code']==0 and r['args']==args and r['log']==seal(log)
    else:
        p=subprocess.run(command,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=80)
        put(log,p.stdout)
        r=dict(exit_code=p.returncode,args=args,log=seal(log))
        write(f,r)
        if p.returncode:print(p.stdout[-820:])
    assert not r['exit_code']
    return r
result={}
for key,info in census['pairs'].items():
    here=out/key
    here.mkdir(exist_ok=True)
    source=w/('review-'+key)/info['label']
    assert seal(source)['sha256']==info['sha256']
    exe=here/(source.stem+'.exe')
    flags=['/nologo','/TC','/std:c11','/W3','/WX','/wd4505','/O2','/MT','/MP1']
    c=run(here,'compile',[cl,*flags,'/sourceDependencies',here/'deps.json','/Fe'+str(exe),source])
    assert b'warning C' not in (here/'compile.log').read_bytes()
    x=seal(exe)
    r=run(here,'compare',[exe])
    assert x==seal(exe)
    msg=lf((here/'compare.log').read_bytes()).decode('ascii').strip()
    print(key,msg,flush=True)
    result[key]=dict(flags=flags,source=seal(source),compiled=c,binary=x,ran=r,output=msg)
    if key=='89':assert 'matched=36 ' in msg and 'sizes=680/40' in msg
    if key=='90':assert msg=='matched=52 ordinary_reads=2 completion_pause=1 errors=1 order=1'

# Inspect the actual in-tree runner before selecting the narrowest fix.
import traceback
probe=out/'runner'
probe.mkdir(exist_ok=True)
sys.path.insert(0,str(root/'tools/tests'))
import run_actor_pose_read_test as impl
try:
    args,exe,proof=impl.build(probe,'phase',False)
except (ValueError,AssertionError,KeyError) as err:
    details=traceback.extract_tb(err.__traceback__)
    failure=[(Path(t.filename).name,t.lineno,t.line)for t in details]
    print('original runner failure',failure[-2:])
    old=dict(available=False,scope='command generation',error=type(err).__name__,frames=failure)
else:
    assert str(root/ctest) in args and (probe/'read_phase_actual.inc').is_file()
    old=dict(available=True,scope='command generation',inc=seal(probe/'read_phase_actual.inc'))
    print('original runner generated',old)
write(w/'PAIRED.json',dict(parent=parent,base=active,compiler=tools,review=census['pairs'],comparisons=result,original_runner=old))
