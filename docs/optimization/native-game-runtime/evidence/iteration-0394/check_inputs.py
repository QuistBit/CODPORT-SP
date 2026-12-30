"""Verify E0396 compiler inputs, PredictAnim and VM delivery."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0394')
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
assert source['source_hash_set']['sha256']=='cd0c6f86c1eaac87146bef3c2fb031aeec38fc8cd1f3f0a2421028d806d250b5'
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
clip=(w/'CLIP.txt').read_bytes()
assert clip==(w/'CLIP_ASAN.txt').read_bytes()
assert b'PASS configured GAME ABI=78' in (w/'ABI_CHECKED.txt').read_bytes()
for out in [plain,clip]:
    assert b'PASS typed PredictAnim VM waittill and post-End playback' in out
    assert out.count(b'steps=3 wake=1 suspended=1 failure=0 settled=1')==2
for backend in (0,1):
    for control in range(5):
        assert plain.count(f'backend={backend} control={control} '.encode())==1
assert plain.count(b'expected_refusal=PredictAnim clip resources changed')==2
assert plain.count(b'expected_refusal=PredictAnim step refused')==4
assert plain.count(b'failure=1 settled=0 phase=0.125 cursor=0')==6
assert clip.count(b'ordinal=273 old=0.529999971')==8
assert clip.count(b'phase=0.561200023 cursor=1')==2
assert clip.count(b'phase=0.589999974 cursor=1')==2
assert pin((w/'input.local').read_bytes())['sha256']=='19e41e232ce5ebe5178b7b64f07c35c885a00f66c2478b0b6fbbe66e296fa704'
(w/'FRAME.txt').write_bytes(plain.replace(b'\\n',b'\n').replace(b'\r\n',b'\n'))
source.update({"parent":"d11e90055908e991c46e9fe19fc6ddc8dbeeb330","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-final/bin/qagamex86.dll','plain/frame.exe',
                       'asan/frame.exe','leaf/frame.exe','sanleaf/frame.exe','input.local','PLAIN.txt','ASAN.txt','CLIP.txt','CLIP_ASAN.txt',
                       'frame_clip.c','session_clip.c','frame_bodies.inc','frame_probe.c','session_probe.c','../iteration-0386/location_abi_probe.exe']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-final/bin/qagamex86.dll'])
