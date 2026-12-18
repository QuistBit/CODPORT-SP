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
meta,before=baseline()
cfg=read(w/'BASE.json')
assert cfg['question']==pin(lf((w/'QUESTION.txt').read_bytes()))
peer=w.parent/'iteration-0656'
abi=w.parent/'iteration-0624'
earlier=previous(624,'REBUILT.json')
assert earlier==read(abi/'REBUILT.json')
game=read(w/'GAME.json')
cg=read(w/'CGAME.json')
src=read(w/'profile-source.json')
assert game['source']==src and game['experiment']==cg['experiment']=='E0665'
assert game['local_inputs']==1118 and game['linked_old_objects']==57 and len(game['compiled'])==3
assert src['before']==meta['after'] and game['revision_aware_inputs']==aggregate(read(w/'game-inputs.json'))
assert cg['source']==src['client']==aggregate(scan(client/'inputs')) and cg['linked_old_objects']==32
assert game['exports']==cg['exports']==['dllEntry','vmMain']
assert game['reused']==aggregate(read(w/'reused.json'))
assert src['workers']==seal(w/'WORKERS.json') and src['parent']==parent
files={'qagamex86.dll':gfields/'bin/qagamex86.dll','cgamex86.dll':client/'bin/cgamex86.dll'}
for k in ('WolfSP.exe','uix86.dll'):files[k]=peer/'observer/bin'/k
artifacts={k:seal(f)for k,f in files.items()}
assert {k for k,h in before['artifacts'].items()if artifacts[k]!=h}=={'qagamex86.dll','cgamex86.dll'}
assert artifacts['qagamex86.dll']==game['dll'] and artifacts['cgamex86.dll']==cg['dll']
assert cg['dll']['sha256']=='d002f86a6fa9458252fc1737a37965f805990123bfc3a205cd72dd00e7eb5b65' and game['dll']['sha256']=='c6ea700943f89f29ca5a59db378698924cfdd1daddd013b5d4f69237a2998b81'
assert artifacts['WolfSP.exe']==before['engine']['diagnostic']['exe']
tr=before['audio']['provenance']
assert tr['codec']['words']==190 and tr['codec']['source']==seal(w.parent/'iteration-0653/candidate-src/src/qcommon/msg.c')
assert before['profile46']==seal(previous_run/'profile46-v2.pyz')
assert before['controls']['locked']==runpy.run_path(str(w/'controls.py'))['inputs']
assert old(658,'controls.py').rstrip()==lf((w/'controls.py').read_bytes()).rstrip()
original=base/'game-fields/bin/cgamex86.dll'
assert seal(original)==before['game']['artifacts'][original.name]
tests={}
for label,driver,extra in [('GAME','abi.exe',[]),('PAIR','pair.exe',[original]),('OBSERVER','pair.exe',[files['cgamex86.dll']])]:
    key='PAIR' if label=='OBSERVER'else label
    report=earlier['tests'][key]
    assert seal(abi/driver)==report['driver']
    target=w/f'ABI_{label}.txt'
    args=[abi/driver,files['qagamex86.dll'],*extra]
    task=dict(driver=seal(abi/driver),modules=[seal(k) for k in args[1:]],result=report['stdout'])
    leaf=w/f'probe-{label}.json'
    if leaf.exists():
        r=read(leaf)
        assert r['inputs']==task and r['exit_code']==0 and r['output']==seal(target)
    else:
        p=subprocess.run(args,cwd=w,capture_output=True,timeout=60)
        assert p.returncode==0 and not p.stderr,(p.stdout[-140:],p.stderr[-140:])
        put(target,p.stdout)
        r=dict(inputs=task,exit_code=p.returncode,output=pin(p.stdout))
        write(leaf,r)
    text=target.read_bytes().strip()
    assert text==report['stdout'].encode()==(base/target.name).read_bytes().strip()
    print(label,text,flush=True)
    tests[label]=r
assert tests['OBSERVER']['output']==tests['PAIR']['output']==before['observer_abi']
trial='e0665-training-cadence'
scene=read(w/'audio-a72/pins.json')['settings']
locked=runpy.run_path(str(w/'controls.py'))
target=w.parent/trial/'controls'
if not target.exists():
    target.parent.mkdir(exist_ok=True)
    locked['export'](target,trial)
active_commands=locked['compose'](trial)
controls=read(target/'inputs.json')
assert controls['trial']==trial and controls['locked']==locked['inputs']
assert controls['generated']=={k:pin(v)['sha256'] for k,v in active_commands.items()}
assert all((target/k).read_bytes()==v for k,v in active_commands.items())
prior=w.parent/before['trial']/'controls'
for k,b in active_commands.items():
    raw=(prior/k).read_bytes()
    assert before['controls']['generated'][k]==pin(raw)['sha256']
    assert raw.replace(before['trial'].encode(),trial.encode())==b
r=dict(experiment='E0665',parent=parent,side='cadence',source=meta,observed_source=src,game=game,client=cg,
    engine=before['engine'],abi=game['abi'],protocol=61,production_src_tree=active,previous=before['candidate'],
    game_iteration=w.name,observer_iteration=peer.name,trial=trial,artifacts=artifacts,candidate=src['after']['sha256'],
    audio=before['audio'],profile46=before['profile46'],controls=controls,observer_abi=tests['OBSERVER']['output'],
    tests=tests,expected_settings=scene,question=pin(lf((w/'LIVE_QUESTION.txt').read_bytes())),reuse=seal(base/'PAIR.json'))
write(w/'PAIR.json',r)
write(w/'BUILD_INPUTS.json',r)
live=runpy.run_path(str(w/'live.py'),run_name='review',init_globals={'which':'cadence'})
assert live['work']==w and live['observe']==peer and live['b']==r
for k in ('g_cod1VmProfile','g_cod1AnimProfile','g_cod1FrameProfile'):
    assert live['a'].count(k)==1 and scene[k]=='1'
for name in ('timeline.py','launch_local.py'):compile((w/name).read_bytes(),name,'exec')
print(r['experiment'],r['candidate'],r['trial'],len(active_commands))
