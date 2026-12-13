"""Hash exact compiler inputs and outputs, without copying private binaries to evidence."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0444').resolve()
s=w.parent/'iteration-0443/candidate-src'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(p):return pin(p.read_bytes())
record={'experiment':'E0446','source_head':'816641a5f6ba46f8eefa0505bfc377348fcb2c79','base':'E0445','source_set':'354de97ba087c10c261e06a4d4f7cfe95f7a2a60d8ed977d6801ed42546687d8',
        'exact_inputs':{},'targets':{}}
for name in ['g_cod1_player_lifetime.inc','bg_pmove.c','q_math.c','bg_cod1_posture_state.h']:
    record['exact_inputs']['src/game/'+name]=raw(s/'src/game'/name)
for name in ['plain','cgame','asan']:
    out=w/name
    deps=json.loads((out/'deps/probe.c.json').read_text(encoding="utf-8-sig"))['Data']
    files=[Path(n).resolve() for n in [deps['Source']]+deps['Includes']]
    system=[]
    for p in files:
        if p.is_relative_to(w):path=p.relative_to(w).as_posix()
        elif p.is_relative_to(s):path=p.relative_to(s).as_posix()
        else:
            system.append([p.name,raw(p)])
            continue
        assert record['exact_inputs'].setdefault(path,raw(p))==raw(p)
    assert (w/(name+'.txt')).read_bytes()==(w/'plain.txt').read_bytes()
    log=(out/'compile.log').read_bytes()
    assert b'C4013' not in log and b'error' not in log and b'warning' not in log
    record['targets'][name]=dict(count=len(files),system=len(system),
        system_inputs=pin(json.dumps(system,separators=(',',':')).encode()),
        executable=raw(out/'test.exe'),compiler_output=raw(out/'compile.log'),observations=raw(w/(name+'.txt')))
assert all(p in record['exact_inputs'] for p in ('probe.c','movement.inc','mode.inc','cases.inc','held.inc','bg_cod1_link_cmd.h','bg_cod1_link_stance.h','bg_cod1_posture_state.h','src/game/bg_cod1_posture_state.h'))
(w/'BUILD_INPUTS.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
print(len(record['exact_inputs']),[(k,v['count'],v['system']) for k,v in record['targets'].items()])
