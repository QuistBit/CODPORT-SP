"""X12. Candidate source checks. Rendering is in memory only."""
import json
import re
import sys
from pathlib import Path
from hashlib import sha256

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / 'pins.json').read_bytes())
VM = 'cod1_gsc/gsc_fixture.c'
ANCHOR = b'G_Printf("[X10] unavailable\\n");'
EXTRA = (HERE / 'strict.inc').read_bytes()


def require(value, reason):
    if not value:
        raise ValueError(reason)


def render(data):
    require(sha256(data).hexdigest() == PINS['0645'][VM], 'foreign fixture')
    require(data.count(ANCHOR) == 1, 'X10 anchor')
    nl = b'\r\n' if b'\r\n' in data else b'\n'
    return data.replace(ANCHOR, ANCHOR+nl+nl.join(EXTRA.splitlines()))


def read(num, path):
    result = {}
    for key, digest in PINS[num].items():
        blob = (Path(path)/'src/game'/key).read_bytes()
        require(sha256(blob).hexdigest() == digest, key)
        result[key.split('/')[-1]] = blob.decode('latin1')
    return result


def check(old, new):
    a = read('0644', old)
    b = read('0645', new)
    require([k for k in a if a[k] != b[k]] == ['gsc_fixture.c'], 'unexpected delta')
    src = b['gsc_fixture.c'].encode('latin1')
    before = src.splitlines()
    require(before[:7781]+before[7828:] == a['gsc_fixture.c'].encode('latin1').splitlines(), 'fixture delta')
    out = render(src)
    require(out.splitlines() == before[:7793] + EXTRA.splitlines() + before[7793:], 'placement')
    for foreign in [a['gsc_fixture.c'].encode('latin1'), out, src+b' ']:
        try:
            render(foreign)
        except ValueError:
            continue
        raise ValueError('accepted foreign input')
    checks = {
        'g_cod1_campaign_entry47.h': ['C1CP47_PATHFINDER,"pathfinder","maps/pathfinder.gsc"'],
        'g_cod1_gsc_test.c': ['gscTestEntityMode!=43||gscTestTurret.selected',
                              'if(gscTestTurret.selected&&!GscTestTurretSelect',
                              'if(!GscMapAnimationNamespace(', 'if(!gsc_session_select_script_roots('],
        'g_cod1_training_turret_host.inc': ['gsc_session_select_r232_function_admission('],
        'g_cod1_map_animation_namespace.inc': ['if(!GscMapDeveloperSelect('],
        'g_cod1_map_developer.inc': ['gsc_session_select_map_developer_script('],
        'gsc_session_modules.inc': ['s->function_admission_selected&&!gsc_program_select_r232_function_admission',
                                    's->map_developer_selected?gsc_program_select_map_developer_script'],
        'gsc_r232_developer.inc': ['g->function_admission_selected||g->turret_animations_selected',
                                   'g->developer_selected=g->map_developer_selected=1'],
        'gsc_r232_function_admission.inc': ['program_link_strict(&staged,NULL,entry',
                                            'if(!r->program->function_admission_selected)return 1;'],
        'gsc_fixture.c': ['if(!program||!program->function_admission_selected)return runtime_new_computed_randomint_common_strict',
                          'if(!runtime_admission_preflight(program,NULL,', 'if(r->program->function_admission_selected){'],
        'gsc_session_script_roots.inc': ['functions[n]=gsc_program_script_function_handle', 'if(!functions[n])'],
        'gsc_program_function_cache.inc': ['return (uint32_t)f+1;'],
        'gsc_vm_locomotion_main.inc': ['source==1?"animscripts/stop":"animscripts/run"', 'owner->ordinary_source!=1&&owner->ordinary_source!=2'],
    }
    for name, markers in checks.items():
        for marker in markers:
            require(marker in b[name], name+' '+marker)
    names = re.findall(r'"(\w+)"', b['gsc_script_roots.h'])
    require(len(names)==21 and [names[k] for k in (16,18,20)]==['run','stop','walk'], 'roots')
    calls = set(re.findall(rb'\b(\w+)\s*\(', EXTRA))
    require(calls == {b'if', b'for', b'G_Printf', b'gsc_program_identity',
                      b'gsc_program_script_function_handle', b'function_admission_runtime_current'}, calls)
    require(not re.search(rb'->\w+\s*=(?!=)', EXTRA), 'unexpected field assignment')
    print('34 source pins, 3 rejected fixtures, strict branch anchors OK')
    print('rendered sha256', sha256(out).hexdigest())


if __name__ == '__main__':
    check(*sys.argv[1:])
