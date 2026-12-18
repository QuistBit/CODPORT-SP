"""Emit three exact GAME inputs in an absent destination. No writes in the source."""
from pathlib import Path
import hashlib
import json
import sys

if not __debug__:
    raise RuntimeError("assertions required")
HERE = Path(__file__).parent
FILES = {
    'src/game/gsc_host/g_cod1_vm_profile53.h': 'dfe2bee6acd2d9c9f6c43e7421f5112abfe547493af36097b89c36490c9ad15c',
    'src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc': 'c8c92baade491bafbada7c12994224b17acd909bfcbe0c8a97887a7ba379cfd2',
    'src/game/cod1_gsc/gsc_fixture.c': '0e9ae57afe7bb35eba3b4b6e9086b816f9e4d16401076e70e94d6b9eb2202778',
}


def once(s, key, value):
    assert s.count(key) == 1, key
    return s.replace(key, value)


def inc(name):
    return (HERE/(name+'.inc')).read_text(encoding='ascii')


def host(s):
    k = 'static void A43Flush(void){\n'
    s = once(s, k, inc('shared')+inc('observer')+k+' A52Flush();\n')
    k = 'source_breakdown=source_breakdown;start=GscProfileClock53();'
    s = once(s, k, 'source_breakdown=source_breakdown;\n'
             ' int a52bound=c1fp35.enabled&&lane==GSC53_CURRENT&&a43.early&&A52Bind(&p,now,generation);\n'
             ' start=GscProfileClock53();')
    k = ' end=GscProfileClock53();\n if(!start'
    return once(s, k, ' end=GscProfileClock53();\n if(a52bound)A52Unbind(&p,ok);\n if(!start')


def dispatch(s):
    k = ('    t=r237_profile_begin53(p);\n    ok=run_selected_task(r,chosen,budget);\n'
         '    r237_profile_end53(p,GSC53_SOURCE,t);')
    return once(s, k, '    A52Token a52token;\n'
                '    int a52open=p&&A52Data.profile==p&&A52Open(&a52token,p,r,chosen,*budget);\n'
                +k+'\n    if(a52open)A52Close(&a52token,p,*budget,ok);')


def fixture(s):
    k = 'static int run_selected_task(GscRuntime *r, Task *task, int *budget) {\n'
    s = once(s, k, '#include "gsc_r237_profile53.h"\n'+inc('shared')+inc('scope')+k+'    A52Enter();\n')
    k = '    return ok;\n}\n\nint gsc_runtime_select_stack_vm'
    return once(s, k, '    A52Leave(ok);\n'+k)


def build(root, dest):
    assert not dest.exists() and root.resolve() not in dest.resolve().parents
    inputs = json.loads((root.parent/'game-inputs.json').read_bytes())
    staged = {}
    manifest = {}
    for (name, pin), edit in zip(FILES.items(), (host, dispatch, fixture)):
        raw = (root/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == pin == inputs[name]['sha256']
        eol = '\r\n' if b'\r\n' in raw else '\n'
        s = raw.decode('latin1').replace(eol, '\n')
        assert s.replace('\n', eol).encode('latin1') == raw
        t = edit(s)
        for k in ('run_selected_task(', 'GscProfileClock53()', 'r237_profile_begin53(',
                  'r237_profile_end53(', 'run_task_stack(', 'run_task_results(', 'run_task('):
            assert s.count(k) == t.count(k)
        b = staged[name] = t.replace('\n', eol).encode('latin1')
        manifest[name] = dict(before=pin, after=hashlib.sha256(b).hexdigest())
    dest.mkdir(parents=True)
    for name, b in staged.items():
        p = dest/name
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open('xb') as f:
            f.write(b)
    return manifest


if __name__ == '__main__':
    print(json.dumps(build(*map(Path, sys.argv[1:]))))
