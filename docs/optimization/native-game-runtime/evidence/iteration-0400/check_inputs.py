"""Verify E0402 ground event publication and VM boundaries."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0400')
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
assert len(source['changed'])==9
assert source['source_hash_set']['sha256']=='a8d2a49bb15487845e72e10d30c7c51933d4f43e01a1201112f9f93016017fe1'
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
assert plain.count(b'PASS movement and ground notification')==1
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.561200023 cursor=1')==18
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.589999974 cursor=1')==18
assert plain.count(b'ordinal=273 old=0.529999971 phase=0.589999974 cursor=0')==10
for b in (0,1):
    for k in (0,1,2,8,13,14,17,18,19):
        ok=k in (0,1,2,14,18)
        line=f'backend={b} case={k} published={int(ok)} ground={int(ok and k>0)} note=1 callback={int(k not in (0,8,13))} partial=1'
        assert plain.count(line.encode())==1
assert plain.count(b'expected_refusal=PredictOriginAndAngles publication refused')==8
actual=(w/'plain.local').read_bytes()
assert actual==(w/'asan.local').read_bytes()
assert len(actual)==10*264 and actual[:1320]==actual[1320:]
import struct
assert [struct.unpack_from('<f',actual,k*264+8)[0] for k in range(5)]==[6,12,7,12,12]
assert [k for k in range(264) if actual[264+k]!=actual[792+k]]==[0x38]
assert actual[264+0x38]==1 and actual[792+0x38]==0
assert actual[264:528]==actual[1056:1320]
orig=json.loads((w/'GROUND.json').read_bytes())
assert orig["game"]=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert orig["engine"]=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
assert len(orig['cases'])==5 and orig['token']=='groundEntChanged'
for i,c in enumerate(orig['cases']):
    a,b=c['before'],c['after']
    assert [r[0] for r in c['events']]==['notify']*(i in (0,2,4))+['dispatch']
    assert c['prepared']==([0,1] if i<4 else [])
    assert (a['actor']!=b['actor'])==(i in (0,2,4))
    assert c['end']['actor']==a['actor'] and c['end']['entity']==b['entity']
assert b'"predictoriginandangles"' in (stage/'src/game/cod1_gsc/gsc_fixture.c').read_bytes().lower()
assert pin((w/'input.local').read_bytes())['sha256']=='19e41e232ce5ebe5178b7b64f07c35c885a00f66c2478b0b6fbbe66e296fa704'
source.update({"parent":"361fcee0758cfa3d896c5bde5722baf7fc5d5056","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-verified/bin/qagamex86.dll','plain/frame.exe',
                       'asan/frame.exe','PLAIN.txt','ASAN.txt','input.local','GROUND.json','graph_bodies.inc','plain.local','asan.local','frame_bodies.inc','frame_probe.c','session_probe.c','../iteration-0386/location_abi_probe.exe']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-verified/bin/qagamex86.dll'])
