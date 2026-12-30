"""Verify E0398 compiler inputs, mode rollback and VM controls."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0396')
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
assert len(source['changed'])==4
assert source['source_hash_set']['sha256']=='249e6ac968c762059ec4044e706fb82f5f78e4a3c39ba0f1aec343de956dbbff'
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
assert b'PASS R232 map animMode, LerpPosition, reserve and owner fences' in plain
assert plain.count(b'x86_request_bytes=992')==1
for backend in (0,1):
    for control in range(10):
        prefix=f'backend={backend} control={control} '
        expected=f'modes=5 lerp={2-control} suspended=1 failure=0 settled=1' if control<2 else 'modes=2 lerp=0 suspended=0 failure=1 settled=0'
        assert plain.count((prefix+expected).encode())==1
assert plain.count(b'expected_refusal=invalid animMode')==2
assert plain.count(b'expected_refusal=actor animation host refused')==14
orig=json.loads((w/'ORIGINAL.json').read_bytes())
assert orig['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
x,y,z=orig['cases']
assert x['after']==[4,'0x4010200',[5,6,7]]
assert y['after']==[8,'0x4000200',[5,6,7]]
assert z['after']==None and z['during']==[8,'0x4000200',[5,6,7]] and z['events'][-1]=='script_error'
source.update({"parent":"81822836782f6db00f9203a30721d696637bc12c","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-final/bin/qagamex86.dll','plain/frame.exe',
                       'asan/frame.exe','PLAIN.txt','ASAN.txt','vm_probe.c','frame_bodies.inc','frame_probe.c','session_probe.c','../iteration-0386/location_abi_probe.exe']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-final/bin/qagamex86.dll'])
