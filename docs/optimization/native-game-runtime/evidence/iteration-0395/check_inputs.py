"""Verify E0397 compiler inputs, movement and VM controls."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0395')
e=Path('docs/optimization/native-game-runtime/evidence')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(name,obj):
    (w/name).write_bytes((json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
stage=w/'candidate-src'
files={p.relative_to(stage).as_posix():pin(p.read_bytes()) for p in (stage/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1907
assert aggregate(files)==source['source_hash_set']
assert len(source['changed'])==5
assert source['source_hash_set']['sha256']=='e85db1752ff96765c33e41dd94738f4b6068f3366d4bae093e1f6029f23d5a4a'
game=w/'game-verified'
root=(game/'obj/inputs').resolve()
inputs=set()
deps=list((game/'obj/game/dependencies').glob('*.json'))
assert len(deps)==60
for p in deps:
    data=json.loads(p.read_bytes())['Data']
    inputs.update(Path(k) for k in [data['Source'],*data['Includes']] if Path(k).is_relative_to(root))
used={p.relative_to(root).as_posix():pin(p.read_bytes()) for p in inputs}
assert all(used[k]==v==files[k] for k,v in source['changed'].items())
logs=list((game/'obj/game').glob('*.log'))
lines=[line for p in logs for line in p.read_bytes().splitlines() if b'warning C' in line]
assert not any(b'C4013' in line for line in lines)
plain=(w/'PLAIN.txt').read_bytes()
assert plain==(w/'ASAN.txt').read_bytes()
assert b'PASS configured GAME ABI=78' in (w/'ABI_CHECKED.txt').read_bytes()
assert b'PASS typed LerpPosition reserve, restore, live and refusal' in plain
assert plain.count(b'callbacks=2 suspended=1 failure=0 settled=1')==2
for backend in (0,1):
    for control in range(7):
        assert plain.count(f'backend={backend} control={control} '.encode())==1
for suffix,count in [('requires nophysics',2),('owner changed',6),('state changed',4)]:
    assert plain.count(('expected_refusal=LerpPosition '+suffix).encode())==count
assert plain.count(b'failure=1 settled=0')==12
prior=w.parent/'iteration-0394'
assert (w/'PREVIOUS.txt').read_bytes()==(w/'SAN_PREVIOUS.txt').read_bytes()==(prior/'PLAIN.txt').read_bytes()
assert (w/'PHYSICS.txt').read_bytes()==(w/'SAN_PHYSICS.txt').read_bytes()
assert b'matched=9 traces=8 bytes=2376' in (w/'PHYSICS.txt').read_bytes()
orig=json.loads((w/'ORIGINAL.json').read_bytes())
assert pin((w/'physics.local').read_bytes())['sha256']==orig['physics_sha256']
assert orig['lerp_orientation']==[347.8765869140625,95.11962890625,95.11962890625]
assert [r['mode'] for r in orig['cases']]==[0,4,4,6,5,2,6,3,7]
for j,r in enumerate(orig['cases']):
    assert r['movement'][0]==[2,2,2,4,3,2,4,1,1][j]
    assert r['order']==['prepare']+['root']*(r['mode']!=7)+['movement','physics']+['trace']*r['trace_count']+['publish']+['ground_change']*(j==1)+['prepare_dobj']
headers={}
for f in (prior/'candidate-src/src/game').glob('bg_cod1_actor_*.h'):
    name=f.relative_to(prior/'candidate-src').as_posix()
    if name.endswith(('actor_move.h','actor_move_api.h','actor_physics.h','actor_slide.h','actor_step.h')):
        headers[name]=pin(f.read_bytes())
        assert headers[name]==files[name]
assert len(headers)==5
source['physics_headers']=headers
source.update({"parent":"922213a007a7d4bed697881d73fdf4cc75d9c411","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-verified/bin/qagamex86.dll','plain/frame.exe',
                       'asan/frame.exe','plain/prior.exe','asan/prior.exe','plain/physics.exe','asan/physics.exe',
                       'PLAIN.txt','ASAN.txt','PREVIOUS.txt','SAN_PREVIOUS.txt','PHYSICS.txt','SAN_PHYSICS.txt',
                       'physics.local','physics.c','prior_frame.c','prior_session.c','frame_bodies.inc','frame_probe.c','session_probe.c','../iteration-0386/location_abi_probe.exe']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-verified/bin/qagamex86.dll'])
