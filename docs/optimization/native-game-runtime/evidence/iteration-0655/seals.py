"""Verify the worker histories, unchanged compiler closures, binary calls and six-source reader locally."""
from pathlib import Path
import json,sys,hashlib,subprocess,zipfile
if not __debug__:raise RuntimeError('assertions required')
lead=Path.cwd().resolve()
w=lead/'build/native-game-runtime/iteration-0655'
root=Path(sys.argv[1]).resolve()
source=root/'docs/coordination/work'
worker=root/'build/worker'
sha='e2d48c85175c9bd5c114a2ec0f03f3e967aa2994'
def git(*a):return subprocess.check_output(['git','-C',root,*a])
assert git('merge-base','--is-ancestor',sha,'HEAD')==b''
assert git('rev-parse',sha).decode().strip()==sha
assert git('branch','--show-current').decode().strip()=='optimization/sp-audio-loop'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):return json.loads(p.read_bytes())
def provide(p,b):
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
raw={}
carried=["audio-a27/read27.py","audio-a28/join.py","audio-a29/read29.py","audio-a30/RESULT.json","audio-a30/read30.py","audio-a31/counts.py","audio-a31/prepare.py","audio-a31/verify.py","audio-a31/RESULT.json","audio-a32/sources.json","audio-a32/offline.py","audio-a32/pack.py","audio-a32/RESULT.json","audio-a33/prepare.py","audio-a33/verify.py","audio-a33/RESULT.json"]
for k in ["audio-a10/RESULT.json","audio-a23/RESULT.json","audio-a27/RESULT.json","audio-a27/read27.py","audio-a28/RESULT.json","audio-a28/join.py","audio-a29/pins.json","audio-a29/RESULT.json","audio-a29/review.py","audio-a29/read29.py","audio-a30/pins.json","audio-a30/RESULT.json","audio-a30/review.py","audio-a30/stage.py","audio-a30/read30.py","audio-a31/counts.py","audio-a31/single.cmd","audio-a31/prepare.py","audio-a31/verify.py","audio-a31/RESULT.json","audio-a32/sources.json","audio-a32/offline.py","audio-a32/pack.py","audio-a32/RESULT.json","audio-a33/prepare.py","audio-a33/verify.py","audio-a33/single.cmd","audio-a33/RESULT.json"]:
    blob=git('show',sha+':docs/coordination/work/'+k).replace(b'\r\n',b'\n')
    assert blob==(source/k).read_bytes().replace(b'\r\n',b'\n'),k
    raw[k]=blob
for k in carried:provide(w/k,raw[k])
assert set(read(w/'audio-a32/sources.json'))<=set(carried)
def check(folder,kit):
    code="""import runpy,sys,json
from pathlib import Path
d,root,kit=[Path(s).resolve() for s in sys.argv[1:]]
sys.path.insert(0,str(d))
api=runpy.run_path(str(d/'verify.py'),run_name='verify')
expected=json.loads((d/'RESULT.json').read_bytes())
found=api['full'](Path.cwd(),root,kit)
assert found==expected
print(d.name,'objects, source and link verified')
"""
    p=subprocess.run([sys.executable,'-I','-B','-c',code,folder,root,kit])
    assert p.returncode==0
    return p.returncode
binaries={}
codes={}
for case,filename in [(31,'cgamex86.dll'),(33,'WolfSP.exe')]:
    key='audio-a'+str(case)
    folder=source/key
    kit=worker/f'a{case}/set01'
    codes[key]=check(folder,kit)
    data=(kit/'bin'/filename).read_bytes()
    item=read(w/key/'RESULT.json')
    binaries[filename]=pin(data)
    assert pin(data)==(item['dll']if case==31 else item['diagnostic']['exe'])
    provide(w/'observer/bin'/filename,data)
    code=subprocess.run([sys.executable,'-B',w/key/'verify.py',w/'observer/bin'/filename])
    assert code.returncode==0
    codes[key+'-standalone']=code.returncode
assert binaries['cgamex86.dll']['sha256']=='4a92bd257e743fd1b78b07cffe27058b406e79824e5912d7d63af1a8c4c68a0d'
assert binaries['WolfSP.exe']['sha256']=='ba9da76f41f46e33202ceed1e41fcf36f769672753562d4eb04214a0e95aa7ff'
peer=read(lead/'build/native-game-runtime/iteration-0653/PAIR.json')
ui='uix86.dll'
data=(lead/'build/native-game-runtime/iteration-0647/audio/bin'/ui).read_bytes()
binaries[ui]=pin(data)
assert pin(data)==peer['artifacts'][ui]
provide(w/'observer/bin'/ui,data)
arc=worker/'a32/training32.pyz'
assert pin(arc.read_bytes())['sha256']=='2468592326d8095407d58b62bb0c612675c1e67163807d22b756ccd6f8bb4fea'
expected=read(w/'audio-a32/sources.json')
with zipfile.ZipFile(arc) as f:
    assert len(f.namelist())==len(expected)==6
    for name,value in expected.items():
        b=f.read('__main__.py' if name.endswith('offline.py')else Path(name).name)
        assert b==raw[name] and pin(b)['sha256']==value
provide(w/'training32.pyz',arc.read_bytes())
m=dict(commit=sha,git_lf={k:pin(b)for k,b in raw.items()},carried=carried,reader=pin(arc.read_bytes()),
       modules=binaries,codes=codes)
provide(w/'TRANSFER.json',(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
print('verified',len(raw),'texts',len(carried),'retained',binaries)
