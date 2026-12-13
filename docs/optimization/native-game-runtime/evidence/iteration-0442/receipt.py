"""Hash exact compiler inputs and outputs, without copying private binaries to evidence."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0442').resolve()
s=w.parent/'iteration-0440/candidate-src'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(p):return pin(p.read_bytes())
record={'experiment':'E0444','source_head':'d75b9bab23818e16698e7afca09daaa8ca3e3a5a','base':'E0442','source_set':'73dbc9545ae7a6e6cd878efebef6f3e75ea3aa5c2673cab01f5b1abd5998c5a1',
        'exact_inputs':{},'targets':{}}
for name in ['g_cod1_player_lifetime.inc','bg_pmove.c','q_math.c']:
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
assert all(p in record['exact_inputs'] for p in ('probe.c','movement.inc','mode.inc','cases.inc','bg_cod1_link_cmd.h'))
(w/'BUILD_INPUTS.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
print(len(record['exact_inputs']),[(k,v['count'],v['system']) for k,v in record['targets'].items()])
