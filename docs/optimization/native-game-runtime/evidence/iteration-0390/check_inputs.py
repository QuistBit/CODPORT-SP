"""Check the staged tree, changed compiler inputs and the two component runs."""
from pathlib import Path
import hashlib,json,sys
b=Path("build/native-game-runtime")
w=b/"iteration-0390"
e=Path("docs/optimization/native-game-runtime/evidence")
parent=json.loads((e/"iteration-0388/BUILD_INPUTS.json").read_bytes())
def sha(data):
    return {"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return sha(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def sources(base):
    return {p.relative_to(base).as_posix():sha(p.read_bytes()) for p in (base/"src").rglob("*") if p.is_file()}
old=sources(b/'iteration-0388/candidate-src')
assert aggregate(old)==parent["exact_candidate_source_hash_set"]
new=sources(w/'candidate-src')
changed={k:v for k,v in new.items() if old.get(k)!=v}
assert set(changed)=={'src/game/gsc_host/g_cod1_actor_'+n+'.inc' for n in ('reserve','xanim','generic_host','face_frame')}
assert not old.keys()-new.keys()
out={"parent":"23805febec718f551a52946cf29680716f7536bc","source_count":len(new),
     "source_hash_set":aggregate(new),"changed":changed,
     "basis":"Raw compiler files. Aggregate over sorted compact ASCII JSON of relative POSIX path to bytes and sha256."}
if "--source" in sys.argv:
    expected=json.loads((e/"iteration-0390/BUILD_INPUTS.json").read_bytes())
    assert all(v==expected[k] for k,v in out.items())
    print('PASS exact staged source set',len(new))
    sys.exit()
game=w/'game-final'
root=(game/'obj/inputs').resolve()
inputs=set()
deps=list((game/'obj/game/dependencies').glob('*.json'))
assert len(deps)==60
for p in deps:
    data=json.loads(p.read_bytes())['Data']
    inputs.update(Path(k) for k in [data['Source'],*data['Includes']] if Path(k).is_relative_to(root))
used={p.relative_to(root).as_posix():sha(p.read_bytes()) for p in inputs}
assert all(used[k]==v for k,v in changed.items())
logs=list((game/'obj/game').glob('*.log'))
lines=[line for p in logs for line in p.read_bytes().splitlines() if b'warning C' in line]
assert not any(b'C4013' in line for line in lines)
assert (w/'PLAIN.txt').read_bytes()==(w/'ASAN.txt').read_bytes()
assert b'PASS sparse reserve' in (w/'PLAIN.txt').read_bytes()
assert b'PASS configured GAME ABI=78' in (w/'GAME_ABI.txt').read_bytes()
out.update({"translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,
            "logs":{p.name:sha(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:sha((w/k).read_bytes()) for k in ['game-final/bin/qagamex86.dll','plain/reserve.exe',
                       'asan/reserve.exe','reserve_bodies.inc','reserve_probe.c','../iteration-0386/location_abi_probe.exe']}})
print(json.dumps(out,indent=2))
(w/'BUILD_INPUTS.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8',newline='\n')
