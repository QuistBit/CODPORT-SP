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
repo=Path(sys.argv[1]).resolve()
kit=repo/'build/worker/a38/set01'
raw68=repo/'build/worker/a68/set01/overlay'
bundle=w/'a68-verified'
local=read(w/'base-local.json')
report=read(w/'BASE.json')
workers=read(w/'WORKERS.json')
assert workers['base']==seal(w/'BASE.json')
assert aggregate(local['units'])==report['inputs'] and report['artifacts']==pair['artifacts']
for n,h in workers['files'].items():assert seal(w/n)==h,n
v=runpy.run_path(str(w/'audio-a77/verify.py'))
a68=v['A68']
deps,flags=a68['provenance'](pristine)
put(bundle/'flags.rsp',flags)
put(bundle/'host'/v['H'],(pristine/v['H']).read_bytes())
files=[f for f in raw68.rglob('*') if f.is_file()]
assert len(files)==6
for f in files:put(bundle/'overlay'/f.relative_to(raw68),f.read_bytes())
combined=v['main'](base,bundle)
assert combined['inputs']['sha256']=='20548483d879820e9e9e842e2e1695c5ff2dfbe75dfe5f17a0cb251e904b06d1'
assert combined['max_extra_lf']==9015186 and combined['max_extra_lines']==18226
inputs=read(base/'game-inputs.json')
over={f.relative_to(raw68).as_posix():f.read_bytes() for f in files}
over.update({p.as_posix():b for p,b in v['A76']['generate'](pristine).items()})
assert {k:pin(b)['sha256']for k,b in over.items()}==combined['manifest']
keys=report['targets']
assert len(over)==8 and set(keys.values())==set(combined['affected'])
definitions={k:pin(b)for k,b in over.items()}
merged={**inputs,**definitions}
assert aggregate(merged)==combined['inputs']
units={k:set(g) for k,g in local['units'].items()}
assert set(units)=={r for r in units if r in inputs} and len(units)==60
assert {k for k in units if units[k]&over.keys()}==set(keys.values())
units[v['MAIN']].remove(v['PROFILE'])
units[v['MAIN']].add(v['PRIVATE'])
assert {k for k in units if v['PROFILE'] in units[k]}=={v['H']}
assert set.union(*units.values())==merged.keys()
affected={k:sorted(units[k])for k in keys.values()}
needed=set.union(*(units[k] for k in affected))
for k in sorted(needed):
    b=over[k] if k in over else (pristine/k).read_bytes()
    assert pin(b)==merged[k]
    put(stage/k,b)
assert scan(stage)=={k:merged[k]for k in needed}
assert set(over)<=needed
snapshot=scan(pristine)
assert aggregate(snapshot)==meta['after']
assert all(snapshot.get(k)!=definitions[k] for k in definitions)
projected=aggregate({**snapshot,**definitions})
c38=w.parent/'iteration-0656'
assert seal(c38/'audio-a38/RESULT.json')==pair['audio']['provenance']['drivers']['audio-a38/RESULT.json']
def invoke(*args):
    print(' '.join(Path(arg).name for arg in args),flush=True)
    subprocess.run([sys.executable,'-I','-B',*map(str,args)],check=True)
if not (client/'manifest.json').exists():
    invoke(w/'x79/stage.py',previous_run,kit,c38,client)
x=read(client/'manifest.json')
assert x==read(w/'x79/manifest.json')
assert scan(client/'inputs')==x['inputs'] and x['objects']==workers['order']
assert aggregate(x['inputs'])==x['output_manifest'] and x['output_manifest']['sha256']=='3f980dbf955f7cdf8ca0d170d74c9cefc65f40512ab5abc4a4aa5f25b4ad725a'
cprior=read(c38/'audio-a38/RESULT.json')['inputs']
delta={k:h for k,h in x['inputs'].items()if h!=cprior[k]}
assert set(delta)=={'src/cgame/cg_cod1_'+s+'.inc' for s in ('face_unmounted_actor','turret_actor')}
assert not needed&delta.keys() and not set(over)&x['inputs'].keys()
assert all((kit/f).read_text('utf16').replace(str(kit),str(client))==(client/f).read_text('utf16')for f in ('cl.rsp','link.rsp'))
for name in ['audio-a77/transport.py']:
    negative=json.loads(subprocess.check_output([sys.executable,'-I','-B',w/name]))
    assert negative['negative']==8
assert combined['max_rest_lf']+combined['max_extra_lf']==16*1024*1024
assert 9015186+18226<16*1024*1024
projection=dict(experiment='E0665',parent=parent,base=report['base'],game=combined,after=projected,before=meta['after'],
    changes=definitions,merged_sources=len(snapshot)+1,game_inputs=len(merged),compiled={k:len(n)for k,n in affected.items()},
    short_set=aggregate({k:merged[k]for k in sorted(needed)}),client=x['output_manifest'],client_delta=delta,
    peer=workers['cgame'],reused=[57,32],negative=negative,workers=seal(w/'WORKERS.json'),targets=keys,revision_headers=meta['revision_headers'])
write(w/'profile-source.json',projection)
write(w/'game-inputs.json',merged)
write(w/'affected.json',affected)
print('GAME',len(needed),len(merged),projected,'CGAME',len(x['inputs']),len(delta),negative)
