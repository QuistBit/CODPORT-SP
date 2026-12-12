"""Verify E0399 preparation, root intervals and paired motion records."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0397')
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
assert len(source['changed'])==1
assert source['source_hash_set']['sha256']=='e3cb460f415f4fcd1d50f6ec690a36ed6796dfe69052d23697fd5dee58f94095'
game=w/'game-final'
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
assert plain.count(b'PASS 14 staged motion plans')==1
assert plain.count(b'steps=3 wake=1 suspended=1 failure=0 settled=1')==2
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.561200023 cursor=1')==2
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.589999974 cursor=1')==2
actual=(w/'plain.local').read_bytes()
assert actual==(w/'asan.local').read_bytes()
match=json.loads((w/'MATCH.json').read_bytes())
assert len(actual)==14*128 and match['identical'] and match['plans']==14 and match['output_cells_per_plan']==27
assert match['actual_vectors_sha256']==pin(actual)['sha256']=='0f82be61ead83a5528ffa687cd67ef7faa88bd808dcb538570996957064a0182'
orig=json.loads((w/'ORIGINAL.json').read_bytes())
assert orig['game']==match['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert len(orig['cases'])==9
for r in orig['cases']:
    stages=['prepare']+['root_goal']*(r['mode']!=7)+['offset']*(r['yaw']!=0)+['target','body','look','movement']+['rotate']*(r['physics']!=1)+['physics']
    assert r['events'][:len(stages)]==stages
    assert r['desired']==r['alt' if r['override'] else 'base'][2] and r['body'][1]!=r['desired']
assert pin((w/'input.local').read_bytes())['sha256']=='19e41e232ce5ebe5178b7b64f07c35c885a00f66c2478b0b6fbbe66e296fa704'
assert pin((w/'turn.local').read_bytes())['sha256']=='c2dd0a2b4186257e2d999d3a148cb5f52bd9c27e3735e22835ef400532b082f3'
source.update({"parent":"e86b276c302b52f8c0a435ac61f8660eebeca522","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-final/bin/qagamex86.dll','plain/frame.exe',
                       'asan/frame.exe','PLAIN.txt','ASAN.txt','input.local','turn.local','plain.local','asan.local','frame_bodies.inc','frame_probe.c','session_probe.c','../iteration-0386/location_abi_probe.exe']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-final/bin/qagamex86.dll'])
