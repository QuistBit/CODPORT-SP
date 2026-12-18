"""Compose A52 with three observed secondary entry sites. Write only to a new directory."""
from pathlib import Path
import hashlib
import json
import runpy
import sys

if not __debug__:
    raise RuntimeError("assertions required")
HERE = Path(__file__).parent
A = HERE.parent/'audio-a52'
M = runpy.run_path(str(A/'stage.py'))
V, B, F = M['FILES']
T = 'src/game/cod1_gsc/gsc_vm_r243_thread_start.inc'
E = 'src/game/cod1_gsc/gsc_vm_entity_entry.inc'
extra = {T: 'be6ff8dff16ca5283a532524718fddae4a586ac7a69e43c0b438504a66a83d3b',
         E: 'b9bb0d60e9a15c455f4722e1dbfb04fb9c28ae4aef2b05f5f411bb4877eeff87'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def wrap(task, kind):
    call = 'ok=run_selected_task(r,'+task+',r->execution_budget);'
    line = '(unsigned)line' if kind == 1 else '0'
    return ('{uint64_t a54start=0;unsigned a54id=A54Begin('+str(kind)+',fn,'+task+
            '->serial,'+line+',&a54start);\n '+call+'\n A54End(a54id,&a54start,ok);}')


def build(root, dest):
    assert not dest.exists() and root.resolve() not in dest.resolve().parents
    inputs = json.loads((root.parent/'game-inputs.json').read_bytes())
    original = json.loads((A/'manifest.json').read_bytes())
    manifest = M['build'](root, dest)
    assert manifest == original
    for name in (T, E, F, V):
        if name in extra:
            data = (root/name).read_bytes()
            assert sha(data) == extra[name] == inputs[name]['sha256']
        else:
            data = (dest/name).read_bytes()
            assert sha(data) == original[name]['after']
        nl = '\r\n' if b'\r\n' in data else '\n'
        src = data.decode('latin1').replace(nl, '\n')
        assert src.replace('\n', nl).encode('latin1') == data
        sub = M['once']
        if name == T:
            s = sub(src, 'ran=1;ok=run_selected_task(r,child,r->execution_budget);',
                    'ran=1;'+wrap('child', 1))
        elif name == E:
            k = 'ok=run_selected_task(r,task,r->execution_budget);'
            s = sub(src, '    '+k, '    '+wrap('task', 2))
            s = sub(s, 'else '+k, 'else '+wrap('task', 3))
        elif name == F:
            k = '#include "gsc_vm_r243_thread_start.inc"'
            s = sub(src, k, 'extern unsigned A54Begin(unsigned,int,uint64_t,unsigned,uint64_t*);\n'
                    'extern void A54End(unsigned,const uint64_t*,int);\n'+k)
        else:
            k = 'static void A43Flush(void){\n A52Flush();'
            s = sub(src, k, (HERE/'sink.inc').read_text('ascii')+
                    'static void A43Flush(void){\n A54Flush();\n A52Flush();')
        for k in ('run_selected_task(', 'r237_profile_begin53(', 'r237_profile_end53(', 'push_frame('):
            assert src.count(k) == s.count(k)
        new = s.replace('\n', nl).encode('latin1')
        (dest/name).write_bytes(new)
        manifest[name] = dict(before=inputs[name]['sha256'], after=sha(new))
    return manifest


if __name__ == '__main__':
    print(json.dumps(build(*map(Path, sys.argv[1:]))))
