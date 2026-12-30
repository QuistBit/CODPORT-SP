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
assert seal(w/'helpers662.json')['sha256']=='46708ba28e638dfb4ad2c7a28e9370e6338e7261a6955e3ddab872c43fb52f67' and read(w/'helpers662.json')['sha662']==parent
meta,pair=baseline()
assert previous(658,'BUILD_INPUTS.json')['baseline']==pair
assert old(658,'game.py').rstrip()==lf((previous_run/'game.py').read_bytes()).rstrip()
v=runpy.run_path(str(ev/'iteration-0658/game.py'),init_globals=dict(which='baseline'),run_name='verify')
assert v['record']==pair['game']
bgame=v['record']
assert bgame['side']=='baseline' and bgame['artifacts']['qagamex86.dll']==pair['artifacts']['qagamex86.dll']
assert v['updated']==read(base/'game-inputs.json')
units={k:sorted(names)for k,names in v['individual'].items()}
assert len(units)==60 and len(set.union(*(set(g)for g in units.values())))==1117
objs={Path(f).name:Path(f) for f in v['flags'] if f.lower().endswith('.obj')}
pins={**v['reused'],**bgame['rebuilt']}
assert {k:seal(f)for k,f in objs.items()}==pins and len(pins)==60
assert seal(pristine/'src/game/game.def')==seal(w.parent/'iteration-0624/candidate-src/src/game/game.def')
fixture='src/game/cod1_gsc/gsc_fixture.c'
targets=dict(fixture=fixture,test='src/game/gsc_host/g_cod1_gsc_test.c',main='src/game/g_main.c')
assert [len(units[k])for k in targets.values()]==[253,280,53]
assert set(targets.values())<=set(v['group']['sources'])
for name,key in targets.items():
    obj=objs[Path(key).stem+'.obj']
    path=obj.parent/'dependencies'/(obj.stem+'.c.json')
    deps=read(path)['Data']
    tree=Path(deps['Source']).resolve().parents[len(Path(key).parts)-1]
    ref,names=v['local'](path,tree)
    assert ref==key and sorted(names)==units[ref]
    before=v['compiler'](tree)+[str(path.parent),str(tree/key)]
    v['rsp'](obj.parent/(name+'.rsp'),before)
    assert all(v['updated'][k]==seal(tree/k) for k in names),name
for name,r in pair['artifacts'].items():
    p=base/'game-fields/bin'/name if name=='qagamex86.dll' else w.parent/'iteration-0656/observer/bin'/name
    assert seal(p)==r,name
def rel(t):return t.relative_to(root).as_posix()
stock={k:dict(path=rel(p),**pins[k])for k,p in objs.items()}
private=dict(objects=stock,compiler=v['compiler'](stage),link=v['flags'],units=units)
write(w/'base-local.json',private)
report=dict(parent=parent,experiment='E0665',previous='E0660',side='baseline',active=active,tools=tools,
            question=pin(lf((w/'QUESTION.txt').read_bytes())),base=meta['after'],game=bgame['revision_aware_inputs'],
            objects=aggregate(pins),inputs=aggregate(units),targets=targets,order=list(objs),artifacts=pair['artifacts'])
write(w/'BASE.json',report)
print('GAME',len(objs),report['game'],targets,flush=True)
