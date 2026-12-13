"""Hash exact compiler inputs and outputs, without copying private binaries to evidence."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0448').resolve()
s=w.parent/'iteration-0447/candidate-src'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def raw(p):return pin(p.read_bytes())
record={'experiment':'E0450','source_head':'fe4f9aea789943d5568909e1da8a66705f267505','base':'E0449','source_set':'f927c56cef8583659a79f6912c889ff37794e2bebd8e9c599d0dafad920e7e77',
        'exact_inputs':{},'targets':{}}
import runpy
e=Path(__file__).parent
runpy.run_path(str(e/'prepare.py'),run_name='verify')
runpy.run_path(str(e/'compare.py'))
d=Path('docs/optimization/native-game-runtime/evidence')
for rel in ('iteration-0442/original.py','iteration-0442/coupled.py','iteration-0441/original.py'):
    record.setdefault('drivers_lf',{})[rel]=pin((d/rel).read_bytes().replace(b'\r\n',b'\n'))
for name in ['g_cod1_player_lifetime.inc','bg_pmove.c','q_math.c','bg_misc.c']:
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
assert all(p in record['exact_inputs'] for p in ('probe.c','movement.inc','mode.inc','cases.inc','bg_cod1_link_cmd.h','linked.inc','add.inc','bg_cod1_prone_turn.h','bg_cod1_posture_state.h','src/game/bg_cod1_stance_move.h'))
(w/'BUILD_INPUTS.json').write_bytes((json.dumps(record,indent=2)+'\n').encode())
print(len(record['exact_inputs']),[(k,v['count'],v['system']) for k,v in record['targets'].items()])
