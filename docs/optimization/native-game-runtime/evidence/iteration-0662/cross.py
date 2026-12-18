from pathlib import Path
import os,json,sys,hashlib,runpy,subprocess,re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0662'
base=w.parent/'iteration-0657'
pristine=base/'candidate-src'
stage=w/'candidate-src'
work=Path(__file__).parent.resolve()
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
parent='f8d9b19797d97bb1bfe781534aa82006f28d86dc'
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
def confirmed():
    meta=previous(657,'source.json')
    assert read(base/'source.json')==meta and meta['after']['sha256']=='d2d0c8b59b33f7e9411f63bffa87b0c249a6ef9cbf80b46ec490dd4b57b74741'
    pair=previous(657,'BUILD_INPUTS.json')
    assert pair==read(base/'PAIR.json')==read(base/'BUILD_INPUTS.json')
    assert pair['candidate']==meta['after']['sha256'] and pair['experiment']=='E0659'
    assert pair['game']==previous(657,'GAME.json')==read(base/'GAME.json')
    assert pair['abi']==[86,61] and pair['protocol']==61
    return meta,pair

links={"audio-a75":["ad1be590740416b480c157034367654e33d33dc9",["pins.json","verify.py","README.md"]],"x77":["27f534e1326547dcabf8f1b3dd121d3f5d643a28",["check.py","README.md"]],"motion-m85":["e899daff4c278be32c3e859f08c49f1ba1b7b8f1",["audit.py","README.md","receipt.json"]],"audio-a73":["49bf1ea0963cb27d2d15bd254498ec855a86dedc",["path.py","pins.json"]],"x76":["27ce1b8bd19107fc02d79510ce71989f9aa56f87",["verify.py"]]}
supplied={}
for (folder,(commit,files)),wd in zip(links.items(),sys.argv[1:] or [None]*len(links),strict=True):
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
log=root/'build/native-campaign-runtime/e0664-first-contact/profile/main/console.log'
# X76 pins the original worker's CRLF bytes, M81 pins the LF Git blob.
receipt=w/'x76-m67-original.json'
put(receipt,lf((work/'motion-m67/receipt.json').read_bytes()).replace(b'\n',b'\r\n'))
if len(sys.argv)>1:
    assert receipt.read_bytes()==(Path(sys.argv[3]).parent/'motion-m67/receipt.json').read_bytes()
assert seal(log)==read(w/'MOTION.json')['console']
a=json.loads(invoke('audio-a75/verify.py',root/'build'))
assert a['rejected']==12 and a['observed']['events']==22
m=json.loads(invoke('motion-m85/audit.py',base,w/'overlay',log))
assert m==read(work/'motion-m85/receipt.json') and m['world_attempts']==4 and m['negative']==4
x=runpy.run_path(str(work/'x77/check.py'))
n=x['source'](pristine/'src/game',w/'overlay',receipt)
lines=x['read'](log,m['log'])
eye=x['sample'](lines)
checks=x['controls'](lines)
assert n==12 and checks==(32768,34)
assert a['observed']['refusal']==a['baseline']['refusal']
write(w/'JOINS.json',dict(inputs=supplied,audio=a,motion=m,eye=eye,timers=list(checks),eye_negative=6))
print('A75',a['rejected'],'M85',m['negative'],'X77',n,checks,eye)
