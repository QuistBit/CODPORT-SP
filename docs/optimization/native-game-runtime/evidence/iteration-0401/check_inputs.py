"""Verify E0403 contact reads and VM boundaries."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0401')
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
assert source['source_hash_set']['sha256']=='8e0b5d957ce1f74d737f132708723fa6c7d054f8fd7d6bcbf7f18191a4477050'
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
assert plain.count(b'PASS Actor contact reads')==1
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.561200023 cursor=1')==22
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.589999974 cursor=1')==22
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.589999974 cursor=0')==14
for b in (0,1):
    for k in range(11):
        fail=k in (4,5,6,7)
        reads=[8,8,9,9,4,4,6,4,8,9,9][k]
        line=f'backend={b} case={k} reads={reads} marks={4 if k==6 else 1 if fail else 7} wake={int(k in (1,8))} refusal={int(fail)}'
        assert plain.count(line.encode())==1
assert plain.count(b'expected_refusal=Actor contact owner unavailable')==6
assert plain.count(b'expected_refusal=getHitYaw without a hit')==2
actual=(w/'plain.local').read_bytes()
assert actual==(w/'asan.local').read_bytes()
assert len(actual)==22*264 and actual[:2904]==actual[2904:]
import struct
assert [struct.unpack_from('<H',actual,k*264+24)[0] for k in range(11)]==[2047,2046]+[2047]*6+[145,2047,2047]
assert [struct.unpack_from('<I',actual,k*264+240)[0] for k in range(11)]==[2047,2047,145,145,145,145,2047,145,2047,145,2046]
orig=json.loads((w/'CONTACT.json').read_bytes())
assert orig["game"]=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert orig["engine"]=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
assert orig['deflected']==213 and orig['hit']==['obstacle','world']
assert [int(r[4:]) for r in plain.splitlines() if r.startswith(b'yaw=')]==[r[2] for r in orig['yaw']]
assert pin((w/'input.local').read_bytes())['sha256']=='19e41e232ce5ebe5178b7b64f07c35c885a00f66c2478b0b6fbbe66e296fa704'
source.update({"parent":"dc8ee1186e481bb6fe761b2dd44fe6f0b5cdfcc4","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-final/bin/qagamex86.dll','plain/frame.exe',
                       'asan/frame.exe','PLAIN.txt','ASAN.txt','input.local','CONTACT.json','graph_bodies.inc','plain.local','asan.local','frame_bodies.inc','frame_probe.c','session_probe.c','../iteration-0386/location_abi_probe.exe']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-final/bin/qagamex86.dll'])
