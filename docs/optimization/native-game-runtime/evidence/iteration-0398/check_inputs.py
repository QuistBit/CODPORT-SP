"""Verify E0400 private physics, GAME recovery samples and VM boundaries."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0398')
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
assert source['source_hash_set']['sha256']=='f954afbe8feede754e9066473db46978082be1062f7151150b7b3355c36429d8'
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
assert plain.count(b'PASS private physics')==1
assert plain.count(b'steps=3 wake=1 suspended=1 failure=0 settled=1')==2
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.561200023 cursor=1')==2
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.589999974 cursor=1')==2
actual=(w/'plain.local').read_bytes()
assert actual==(w/'asan.local').read_bytes()
assert len(actual)==20*264 and actual[-528:]==actual[-1056:-528]
assert plain.count(b'refusals=24 direct_no_scan=1 stationary_no_scan=1 private_unchanged=1')==2
assert plain.count(b'stage=0 result=1 ground=2047 changed=0 queries=2 graph=0')==2
assert plain.count(b'stage=25 result=0 ground=2046 changed=1 queries=3 graph=1')==2
assert b'opened=48 closed=48' in plain and b'retail=16 traces=48 exact=4224 nodes=16' in plain
orig=json.loads((w/'ORIGINAL.json').read_bytes())
assert orig['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert len(orig['cases'])==16 and pin((w/'vectors.local').read_bytes())['sha256']==orig['vectors_sha256']
for r in orig['cases']:
    assert r['order']==['prepare','root','movement','physics','solid','solid','solid','nearby','publish','prepare_dobj']
assert [r['position'][2] for r in orig['cases']]==[7,15,15,14.75,7,7,7,7,7,-1,-1,11,12,8,10,8]
assert pin((w/'input.local').read_bytes())['sha256']=='19e41e232ce5ebe5178b7b64f07c35c885a00f66c2478b0b6fbbe66e296fa704'
source.update({"parent":"9c36c7f5d27dcb3613f56d1ed84dd5f949f0ee0a","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-final/bin/qagamex86.dll','plain/frame.exe',
                       'asan/frame.exe','PLAIN.txt','ASAN.txt','input.local','vectors.local','plain.local','asan.local','frame_bodies.inc','frame_probe.c','session_probe.c','../iteration-0386/location_abi_probe.exe']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-final/bin/qagamex86.dll'])
