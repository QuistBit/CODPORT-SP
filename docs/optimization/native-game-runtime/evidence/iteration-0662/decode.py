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

log=root/'build/native-campaign-runtime/e0664-first-contact/profile/main/console.log'
raw=log.read_bytes()
assert pin(raw)['sha256']=='07f867e5488041c1563bbcb8fdc224222e1a4294cb65861ec4e8a360e4ab40c6'
lines=raw.decode('utf8','replace').splitlines()
decoder=w/'pm-reader'
for name,pair in read(w/'NUMBERING.json')['pinned_readers'].items():assert seal(decoder/name)['sha256']==pair['new']
M=runpy.run_path(str(decoder/'motion-m81/verify.py'))
out=M['inspect'](lines)
assert out['complete']
records=[x for x in raw.splitlines(keepends=True) if x.startswith(b'[M67] ')]
events=[x for x in records if x.startswith(b'[M67] i=')]
cuts=[x for x in records if x.startswith(b'[M67] end=')]
assert len(events)+len(cuts)==len(records) and len(events)<=128 and len(cuts)==2
assert sum(map(len,records))<=45730 and max(map(len,events))<=355 and max(map(len,cuts))<=145
out.update(console=pin(raw),stream=pin(b''.join(records)),events=len(events),cuts=[x.decode().strip()for x in cuts])
write(w/'MOTION.json',out)
print(len(events),out['player'],out['visit']['status'])
for k,d in out['windows'].items():
    print(k,'commands',d['commands'],'PM',len(d['moves']),'actor matches',len(d['slot_events']),'capacity',d['full_lists'])
