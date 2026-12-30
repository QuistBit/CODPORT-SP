"""E0095 preparation boundary with actual Look scope/fence and GenericFrame.

Reuses the existing full-tree fixture; does not execute GetEye's downstream
matrix/resource sampler, a Session frame, or a full GAME tick.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil

import run_actor_look_phase_test as base
from native_game_setanim_assets import prepare_setanim_assets
from run_native_game_runtime import measure, windows_api

ROOT, HOST = base.ROOT, base.HOST


def build(d, asan):
    command, ancestor = base.build(d, asan, 1)
    fixture_path = ROOT / 'tools/tests/actor_look_phase_test.c'
    fixture = fixture_path.read_text()
    before, after = 'int main(int argc,char**argv){', 'int EyePhaseUnusedMain(int argc,char**argv){'
    assert fixture.count(before) == 1
    renamed = fixture.replace(before, after)
    assert renamed.replace(after, before) == fixture
    (d/'eye_phase_fixture.inc').write_text(renamed, encoding='utf-8')
    generic_path = HOST / 'g_cod1_actor_generic_host.inc'
    look_path = HOST / 'g_cod1_actor_look_host.inc'
    generic, look = generic_path.read_text(), look_path.read_text()
    body = '#include "g_cod1_actor_look.h"\n'
    # Explicit fixture leaf. This is not a substitute for the real GAME map
    # authority, whose independent production implementation is not run here.
    body += ('static int TurretAnimationMapCurrent(uint64_t r){return '
             'saResourceReady&&r==cod1TurretAnimationReceipt&&cod1EntityEpoch==77;}\n')
    body += look[look.index('static struct {int busy,cancelled;'):
                 look.index('static int ActorLookScope(')]
    proof = []
    for path, text, signatures in (
        (generic_path, generic, ('int G_Cod1ActorGenericPresent(',
                                'static int ActorGenericNoChange(',
                                'int G_Cod1ActorGenericFrame(')),
        (look_path, look, tuple('static int '+n+'(' for n in
                              ('ActorLookScope', 'ActorLookFence',
                               'ActorLookPreparePose', 'ActorLookBegin'))),
    ):
        for signature in signatures:
            actual = base.base.base.function(text, signature)
            body += actual + '\n'
            proof.append({'source': str(path.relative_to(ROOT)),
                          'signature': signature, 'actual_body': actual})
    (d / 'eye_phase_owner.inc').write_text(body, encoding='utf-8')
    source = ROOT / 'tools/tests/actor_eye_phase_test.c'
    command[command.index(str(ROOT / 'tools/tests/actor_look_phase_test.c'))] = str(source)
    command[command.index('/Fe:'+str(d/'phase.exe'))] = '/Fe:'+str(d/'eye-phase.exe')
    return command, {'ancestor': ancestor, 'exact_actual_functions': proof,
                     'fixture': base.pin(fixture_path), 'fixture_main_reverse_exact': True,
                     'generic': base.pin(generic_path), 'look': base.pin(look_path)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build-dir', type=Path, required=True)
    p.add_argument('--main', type=Path, required=True)
    p.add_argument('--original-game', type=Path, required=True)
    p.add_argument('--asan', action='store_true')
    a = p.parse_args(); d = a.build_dir.resolve()
    if (os.environ.get('VSCMD_ARG_TGT_ARCH', '').lower() != 'x86' or
            not d.is_relative_to(ROOT/'build/native-game-runtime') or
            (d.exists() and any(d.iterdir()))):
        p.error('Fresh private build directory and MSVC x86 required')
    d.mkdir(parents=True, exist_ok=True)
    report = {'status': 'running', 'steps': [], 'resource_inputs': [],
              'whole_GAME': False, 'production_changed': False,
              'source': base.pin(Path(__file__).with_name('actor_eye_phase_test.c')),
              'runner': base.pin(__file__), 'asan': a.asan,
              'original_GAME': base.pin(a.original_game)}
    assert report['original_GAME']['sha256'] == '27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
    try:
        command, report['proof'] = build(d, a.asan)
        report['commands'] = [command]
        step = measure(command, d, 'compile', windows_api())
        report['steps'].append(step); assert step['exit_code'] == 0
        if a.asan:
            shutil.copy2(Path(shutil.which('cl')).parent/'clang_rt.asan_dynamic-i386.dll',
                         d/'clang_rt.asan_dynamic-i386.dll')
        with prepare_setanim_assets(a.main, d, report) as cwd:
            step = measure([str(d/'eye-phase.exe'), str(a.original_game.resolve())], d, 'run', windows_api(), cwd=cwd)
            report['steps'].append(step)
            assert step['exit_code'] == 0 and not Path(step['stderr']).read_bytes()
        output = Path(step['stdout']).read_text()
        assert re.fullmatch(r'EYE_PHASE_RESULT cases=18 original_cache_cases=4 prior_selected_refused=1 '
                            r'current_selected_accepted=1 real_callback=1 '
                            r'unchanged_tree_clock=1\s*', output)
        report.update(status='passed', output=output, binary=base.pin(d/'eye-phase.exe'),
                      dependencies=json.loads((d/'dependencies.json').read_text(encoding='utf-8-sig')),
                      generated=[base.pin(q) for q in sorted(d.glob('*.inc'))])
        assert base.pin(a.original_game) == report['original_GAME']
        print(output, end='')
    finally:
        (d/'report.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
