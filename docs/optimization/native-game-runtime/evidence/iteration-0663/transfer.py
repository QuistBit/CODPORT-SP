from pathlib import Path
import os,json,sys,hashlib,runpy,subprocess,re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0663'
previous_run=w.parent/'iteration-0658'
base=previous_run/'baseline'
pristine=base/'profile-src'
stage=w/'compile-game'
gfields=w/'game-fields'
client=w/'x71-fields'
work=Path(__file__).parent.resolve()
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
parent='6927cfd6169014ab6d7ad53c81a262b08c1dcc2c'
def read(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def old(n,f):
    p=ev/f'iteration-{n:04d}'
    b=lf((p/f).read_bytes())
    assert pin(b)==read(p/'MANIFEST.json')['files'][f],f
    return b
def previous(n,f):return json.loads(old(n,f))
def put(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def write(p,m):put(p,(json.dumps(m,sort_keys=True,indent=2)+'\n').encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():seal(p)for p in (folder/'src').rglob('*') if p.is_file()}
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')

def baseline():
    meta=previous(658,'baseline/profile-source.json')
    assert read(base/'profile-source.json')==meta and meta['after']['sha256']=='7d0147ce7e2e3d82a6985e30930aa7138eae6034c14489edf645600e80ff2d4b'
    pair=previous(658,'baseline/PAIR.json')
    assert pair==read(base/'PAIR.json')==read(base/'BUILD_INPUTS.json')
    assert pair['candidate']==meta['after']['sha256'] and pair['experiment']=='E0660' and pair['side']=='baseline'
    assert pair['game']==previous(658,'baseline/GAME.json')==read(base/'GAME.json')
    assert pair['abi']==[86,61] and pair['protocol']==61
    return meta,pair

check_base()
meta,pair=baseline()
repos=dict(zip(('audio','animation'),[Path(p).resolve() for p in sys.argv[1:]],strict=True))
revs={"audio":"091724566f23dc9865e987c344e4fc6337441e87","animation":"1ce8cd9adff5d78795351af80ff7b898ad5864ab"}
paths=["audio-a52/manifest.json","audio-a52/observer.inc","audio-a52/scope.inc","audio-a52/shared.inc","audio-a52/stage.py","audio-a54/manifest.json","audio-a54/sink.inc","audio-a54/stage.py","audio-a64/hooks.inc","audio-a64/manifest.json","audio-a64/pins.json","audio-a64/sink.inc","audio-a64/stage.py","audio-a43/verify43.py","audio-a49/analyze.py","audio-a52/read52.py","audio-a54/read54.py","audio-a60/audit.py","audio-a60/pins.json","audio-a64/read.py","x70/join.py","audio-a68/pins.json","audio-a68/project.py","audio-a68/README.md","audio-a68/source.py","audio-a69/course.py","audio-a69/pins.json","audio-a69/README.md","audio-a72/pins.json","audio-a72/README.md","audio-a72/volume.py","audio-a76/capture.inc","audio-a76/pins.json","audio-a76/README.md","audio-a76/stage.py","audio-a76/windows.py","x71/controls.py","x71/inspect71.py","x71/observer.inc","x71/overlay.py","x71/README.md","x72/controls.py","x72/gates.py","x72/README.md","x73/clock73.py","x73/continuity.py","x73/controls.py","x73/README.md","audio-a77/pins.json","audio-a77/README.md","audio-a77/transport.py","audio-a77/verify.py","x79/controls.py","x79/manifest.json","x79/README.md","x79/stage.py"]
inputs={}
for role,repo in repos.items():
    git('-C',str(repo),'merge-base','--is-ancestor',revs[role],'HEAD')
for name in paths:
    role='animation' if name.startswith('x') else 'audio'
    repo=repos[role]
    p='docs/coordination/work/'+name
    data=git('-C',str(repo),'show',revs[role]+':'+p)
    assert lf((repo/p).read_bytes())==data==lf(data),name
    inputs[name]=pin(data)
    put(w/name,data)
for k,v in read(w/'audio-a68/pins.json')['tools'].items():
    assert seal(w/k)['sha256']==v,k
a38=previous(656,'audio-a38/RESULT.json')
a09=previous(647,'audio-a09/CLOSURE.json')
a10=previous(647,'audio-a10/RESULT.json')
assert pin(old(647,'audio-a09/CLOSURE.json'))==a10['closure']
kit=repos['audio']/'build/worker/a38/set01'
oldcg=w.parent/'iteration-0656/observer/bin/cgamex86.dll'
assert a38['dll']==pair['artifacts'][oldcg.name]==seal(oldcg)==seal(kit/'bin/cgamex86.dll')
assert a38['object']==seal(kit/'obj/cg_ents.obj') and a38['dependencies']==seal(kit/'obj/cg_ents.json')
for k,h in a38['source']['rsp'].items():assert seal(kit/(k+'.rsp'))==h
assert a38['inputs']==scan(kit/'inputs')
flags=(kit/'link.rsp').read_text('utf16').split()
cgpaths=[Path(f) for f in flags if f.endswith('.obj')]
assert len(cgpaths)==33 and len(set(p.name for p in cgpaths))==33
assert cgpaths.count(kit/'obj/cg_ents.obj')==1
clobj={}
for f in cgpaths:
    if f.name=='cg_ents.obj':continue
    if f.is_relative_to(w.parent):
        ref=a09['reuse']['cgame']['objects'][f.relative_to(w.parent).as_posix()]
        origin='0624'
    else:
        assert f.parent==(repos['audio']/'build/worker/a09/rsp01/new/cgame')
        ref=a10['objects'][f.name]
        origin='A10'
    assert seal(f)==ref,f
    clobj[f.name]=dict(origin=origin,**ref)
assert len(clobj)==32 and sum(p['origin']=='A10' for p in clobj.values())==3
define,=[Path(s[5:])for s in flags if s.startswith('/DEF:')]
assert seal(define)==read(w/'x79/manifest.json')['definition']
assert a38['source']['closure']==aggregate(a38['inputs'])
assert pin(old(656,'audio-a38/RESULT.json'))==pair['audio']['provenance']['drivers']['audio-a38/RESULT.json']
proof=dict(parent=parent,base=seal(w/'BASE.json'),commits=revs,files=inputs,cgame=a38['source']['closure'],
           previous_module=a38['dll'],reuse=clobj,order=[p.name for p in cgpaths],cgame_def=seal(define))
write(w/'WORKERS.json',proof)
print('WORKERS',len(inputs),len(clobj),proof['cgame'])
