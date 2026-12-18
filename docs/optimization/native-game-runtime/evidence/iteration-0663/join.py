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

assets=Path(sys.argv[1])
links={"x80":["487962f3214609e7ef03274197f95b9c2ab12487",["partial.py","README.md"]],"audio-a78":["25cf75603cbcb34518626182f02aefb6cd42aaf9",["calls.py","pins.json","scripts.json","README.md"]],"motion-m88":["8ece3b349cb43c2b0e674bdaf29bfb6c2adbb3ec",["audit.py","README.md"]]}

supplied={}
for (folder,(commit,files)),wd in zip(links.items(),sys.argv[2:] or [None]*len(links),strict=True):
    for f in files:
        name=folder+'/'+f
        if wd is not None:
            prefix=Path(wd).resolve()
            assert prefix.name==folder and prefix.parent.name=='work'
            repo=prefix.parents[3]
            key=(prefix/f).relative_to(repo).as_posix()
            data=git('-C',str(repo),'show',commit+':'+key)
            assert lf((prefix/f).read_bytes())==lf(data)==data,name
            put(w/name,data)
        data=lf((work/name).read_bytes())
        supplied[name]=dict(commit=commit,**pin(data))
def invoke(name,*argv):
    return subprocess.check_output([sys.executable,'-I','-B',str(work/name),*map(str,argv)])
log=root/'build/native-campaign-runtime/e0665-training-cadence/profile/main/console.log'
raw=log.read_bytes()
assert pin(raw)==read(w/'INTERVAL.json') and pin(raw)['sha256']=='51e14faa61491bdbeab5d7d177b044d42095e5eb64aeab9ae5d354f79ce7a919'
pins=read(w/'WORKERS.json')['files']
for f,h in pins.items():
    if f.startswith(('audio-','x7')):
        assert pin(lf((work/f).read_bytes()))==h,f
pack=previous_run/'profile46-v2.pyz'
assert seal(pack)==read(w/'PAIR.json')['profile46']

assert len(supplied)==8
pivots={}
for tool in ('x71/inspect71.py','x72/gates.py','x73/clock73.py'):
    test=subprocess.run([sys.executable,'-I','-B',work/tool,log,pin(raw)['sha256']],capture_output=True)
    err=test.stderr.decode('utf-8','replace')
    if not (test.returncode==1 and not test.stdout and 'inspect71.py", line 49, in inputs' in err and err.strip().endswith('AssertionError')):
        print(tool,err[-450:])
        raise AssertionError('unexpected verdict')
    pivots[tool]=dict(exit_code=1,assertion='inspect71.py line 49 in inputs',full_coverage=False)
x=lf(invoke('x80/partial.py',log))
assert x.startswith(b'FULL=FAIL missing (141, 1, 63350) bracket=63300/63400 render=63361')
assert len(x.splitlines())==9
m=lf(invoke('motion-m88/audit.py',w,log))
oid=hashlib.sha1(b'blob '+str(len(m)).encode()+b'\0'+m).hexdigest()
assert oid=='d35b31812c0f799873f9637f4e23270b9f3ddf21' and len(m)==3017
a=json.loads(invoke('audio-a78/calls.py',w,pack,log,assets/'pak5.pk3'))
assert a['early']==read(w/'full46.json')['A43']['total']['early']
assert a['roots'][0][0]=='431' and a['roots'][1][0]=='94' and a['npc94']['combined'][0]==1330
assert a['431']['owner']['199/228'][1]==59398154
assert a['94']['direct']==25843639 and a['roots'][1][1][2]==71916200
put(w/'X80.txt',x)
put(w/'M88.txt',m)
write(w/'A78.json',a)
write(w/'JOIN.json',dict(inputs=supplied,interval=pin(raw),strict=pivots,m88=pin(m),x80=pin(x),a78=seal(w/'A78.json')))
print('full coverage refused as required',pivots.keys())
print('M88 Git blob',oid,'A78 top roots',a['roots'][:2])
print(x.decode().splitlines()[0])
