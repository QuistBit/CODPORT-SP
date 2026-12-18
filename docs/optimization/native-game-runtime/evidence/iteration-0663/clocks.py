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

log=root/'build/native-campaign-runtime/e0665-training-cadence/profile/main/console.log'
raw=log.read_bytes()
assert pin(raw)==read(w/'INTERVAL.json') and pin(raw)['sha256']=='51e14faa61491bdbeab5d7d177b044d42095e5eb64aeab9ae5d354f79ce7a919'
pins=read(w/'WORKERS.json')['files']
for f,h in pins.items():
    if f.startswith('audio-'):
        assert pin(lf((work/f).read_bytes()))==h,f
pack=previous_run/'profile46-v2.pyz'
assert seal(pack)==read(w/'PAIR.json')['profile46']
a77=runpy.run_path(str(work/'audio-a77/transport.py'))
a76=a77['A76']
a69=a76['A69']
a68=a69['A68']
verified=a77['actual'](w,log)
write(w/'TRANSPORT.json',verified)
print(verified,flush=True)
d=read(w/'full46.json')
assert seal(w/'full46.json')==read(w/'read46.json')['output']==read(w/'ENTRY.json')['private_hashes']['full46.json']
assert d['interval']==pin(raw)['sha256']
c=read(w/'COST.json')
hz=d['hz']
ticks=a76['decode'](raw,hz,1,d['records']['game'])
assert len(ticks)==verified['host_ticks']
r=a68['M']['prior']['decode'](raw,1,d['A43'])
children=a68['M']['decode'](raw,1,hz,len(r))
frames=a68['m']['decode'](raw,1,hz,len(r))
evs=a68['m']['reconcile'](d['A43'],r,children,frames,d['A46']['epoch'],d['A46']['generations'])
a68['edges'](evs,{x['tick']:x['generation']for x in d['A43']['rows']})
assert len(evs)==len(r)+len(children)==len(frames)
for e in evs:assert e['tick'] in ticks
write(w/'events.json',evs)
write(w/'ticks.json',ticks)
print('GAME',len(ticks),'roots',len(r),'children',len(children),flush=True)
p=subprocess.run([sys.executable,'-I','-B',work/'audio-a76/windows.py','--require-keys',w,pack,log],capture_output=True)
if p.stderr:print(p.stderr.decode('utf8','replace')[-1450:])
assert p.returncode==0 and not p.stderr
timing=json.loads(p.stdout)
assert timing['exact_keys'] and timing['interval']==pin(raw)['sha256'] and timing['hz']==hz==10000000
write(w/'KEYS.json',timing)
for area,rows in timing['areas'].items():
    assert [row['bin']for row in rows]==c['inside'][area] and rows
    print(area,len(rows),[(x['tick'],x['game'],x['source'])for row in rows for x in row['exact']])
