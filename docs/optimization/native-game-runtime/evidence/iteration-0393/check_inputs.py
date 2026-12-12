"""Verify E0395 production compiler files, coupled component output and paired Actor methods."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0393')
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
assert len(source['changed'])==10
assert source['source_hash_set']['sha256']=='53f22a26d202a86f625600d62070f6cebd00f925dd5878c56e11fbf7857a7149'
game=w/'game-checked'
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
assert plain==(w/'ASAN.txt').read_bytes() and plain.count(b'origin_checks_per_clock=1')==8
assert b'PASS configured GAME ABI=78' in (w/'ABI_CHECKED.txt').read_bytes()
assert b'PASS typed prediction pair through VM Session GAME and Actor' in plain
for backend in (0,1):
    for control in range(7):
        assert plain.count(f'backend={backend} control={control} '.encode())==1
assert plain.count(b'begin_fences=2 end_fences=2 suspended=1 failure=0 boundaries=0 settled=1')==2
for message in ('nested BeginPrediction','EndPrediction without matching BeginPrediction',
                'BeginPrediction snapshot refused','EndPrediction restore refused'):
    assert plain.count(b'expected_refusal='+message.encode())==2
assert plain.count(b'boundaries=2 settled=0')==4
source.update({"parent":"e6435399a49ed5d61c03d96706191018512325ed","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-checked/bin/qagamex86.dll','plain/frame.exe',
                       'asan/frame.exe','frame_bodies.inc','frame_probe.c','session_probe.c','../iteration-0386/location_abi_probe.exe']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-checked/bin/qagamex86.dll'])
