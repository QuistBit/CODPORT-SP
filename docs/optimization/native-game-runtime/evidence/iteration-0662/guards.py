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

M=runpy.run_path(str(w/'pm-reader/motion-m81/verify.py'))
log=root/'build/native-campaign-runtime/e0664-first-contact/profile/main/console.log'
record=read(w/'MOTION.json')
assert seal(log)==record['console']
data=log.read_bytes().decode('utf8','replace').splitlines()
rows=[l for l in data if l.startswith('[M67] ')]
assert len(rows)==24
check=M['geo']['verify']
assert check(rows)['appends']==0
def edited(src,idx,**fields):
    out=src[:]
    line=out[idx-1]
    for k,v in fields.items():
        line,n=re.subn(' '+k+'=[^ ]+',' '+k+'='+str(v),line)
        assert n==1
    out[idx-1]=line
    return out
bad={}
def reject(key,src,why):
    try:
        check(src)
    except ValueError as ex:
        assert str(ex)==why,(key,str(ex),why)
        bad[key]=why
    else:raise ValueError(key)
for i in [7,9,14,16]:
    reject('world counted '+str(i),edited(rows,i,n=1),'new count')
    reject('actor lost '+str(i),edited(rows,i,e='178,1,1,1,0'),'new count')
    reject('none discarded '+str(i),edited(rows,i,e='1023,0,0,0,0'),'new count')
reject('native id in PM',edited(rows,6,e='2046,0,0,0,0'),'PM id')
reject('wrong world generation',edited(rows,7,e='1022,1,0,0,0'),'PM sentinel')
reject('invented none contents',edited(rows,8,e='1023,0,0,0,10'),'PM sentinel')
reject('player lease changed',edited(rows,24,player=3),'owner or frame')
reject('second boundary missing',rows[:-1],'missing spawn or cut')
reject('incomplete command',rows[:6]+rows[7:],'order')
# Synthetic stream-only controls. No PM integration or player positions inferred.
case=edited(rows,6,k=22,e='-1,0,0,0,0')
case=edited(case,7,k=21)
case=edited(case,8,k=23,e='-1,0,0,0,0')
assert check(case)['appends']==0
reject('counted k21 world',edited(case,7,n=1),'native count')
reject('native range k21',edited(case,7,e='2046,0,0,0,0'),'PM id')
reject('spurious export',edited(case,9,k=17),'native export')
actor=edited(case,7,e='178,1,1,1,0',n=1)
actor=edited(actor,8,a=1)
actor=edited(actor,9,k=17,n=1,e='178,1,1,1,0')
actor=edited(actor,10,n=1)
assert check(actor)['appends']==1 and not check(actor)['delivered']
reject('wrong native generation',edited(actor,9,e='178,2,1,1,0'),'native identity')
reject('lost native export',edited(actor,9,k=18),'step end')
reject('lost core peer',edited(actor,7,n=0),'native count')
assert len(bad)==24
write(w/'GUARDS.json',dict(log=record['console'],mutations=bad,synthetic_cases=['k21 WORLD ignored','k21 actor exported and reset'],live_events=record['events']))
print('reader mutations rejected',len(bad))
