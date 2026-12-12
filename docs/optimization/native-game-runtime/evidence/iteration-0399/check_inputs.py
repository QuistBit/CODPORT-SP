"""Verify E0401 graph reads and VM boundaries."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0399')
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
assert len(source['changed'])==7
assert source['source_hash_set']['sha256']=='67420153668633e050a1aa033e61b88a7da1dd26efad4352f81133126c5a2208'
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
assert plain.count(b'PASS private graph reads')==1
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.561200023 cursor=1')==34
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.589999974 cursor=1')==34
for k in range(17):
    line=f'case={k} plan={int(k<3 or k==14)} traces={0 if k==15 else 3 if k else 2} resource={int(k not in (0,4,5,6,15))} private=1'
    assert plain.count(line.encode())==2
for k in range(2):
    assert plain.count(f'backend={k} stop_before_publish=1 partial_resume=1'.encode())==17
assert plain.count(b'expected_refusal=probe ended before publication')==34
actual=(w/'plain.local').read_bytes()
assert actual==(w/'asan.local').read_bytes()
assert len(actual)==8*264 and actual[:1056]==actual[1056:]
import struct
assert [struct.unpack_from('<f',actual,k*264+8)[0] for k in range(4)]==[6,12,7,12]
assert [k for k in range(264) if actual[264+k]!=actual[792+k]]==[0x38]
assert actual[264+0x38]==1 and actual[792+0x38]==0
orig=json.loads((w/'CELL.json').read_bytes())
assert orig["game"]=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert len(orig['samples'])==4
for k in (0,2):
    a,b=orig['samples'][k:k+2]
    assert a['cell']==1 and dict(a,cell=0)==b and a['result']==(1 if k==0 else 0)
assert b'"predictoriginandangles"' not in (stage/'src/game/cod1_gsc/gsc_fixture.c').read_bytes().lower()
assert pin((w/'input.local').read_bytes())['sha256']=='19e41e232ce5ebe5178b7b64f07c35c885a00f66c2478b0b6fbbe66e296fa704'
source.update({"parent":"c1613e562cdc6c024e3d0d4b874c308e87c420b7","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-verified/bin/qagamex86.dll','plain/frame.exe',
                       'asan/frame.exe','PLAIN.txt','ASAN.txt','input.local','vm_probe.c','graph_bodies.inc','plain.local','asan.local','frame_bodies.inc','frame_probe.c','session_probe.c','../iteration-0386/location_abi_probe.exe']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-verified/bin/qagamex86.dll'])
