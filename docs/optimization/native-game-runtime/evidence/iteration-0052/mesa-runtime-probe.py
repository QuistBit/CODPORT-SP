"""Validate private Mesa plans and child environment without executing game/DLLs."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
SOURCE = ROOT/'tools/automation/native_campaign_runtime.py'
EVIDENCE = Path(__file__).resolve().parent
MANIFEST = ROOT/'build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json'
STEAM = Path(r'C:/Program Files (x86)/Steam')
spec = importlib.util.spec_from_file_location('mesa_campaign_runtime', SOURCE)
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)


def main():
    compile(SOURCE.read_bytes(), str(SOURCE), 'exec')
    inherited = dict(os.environ)
    plans = []
    lengths = []
    for case in ('original', 'port'):
        out = ROOT/'build/native-campaign-runtime'/('e0054-'+case+'-mesa-menu')
        assert not out.exists()
        command = [sys.executable, str(SOURCE), '--plan', '--experiment', 'E0054',
                   '--case', case, '--menu', '--seconds', '240', '--out', str(out),
                   '--mesa-manifest', str(MANIFEST)]
        if case == 'original':
            command.extend(['--steam-dir', str(STEAM)])
        completed = subprocess.run(command, cwd=ROOT, capture_output=True, check=True)
        assert not completed.stderr
        plan = json.loads(completed.stdout)
        assert plan['experiment'] == 'E0054' and not out.exists()
        mesa = plan['mesa_environment']
        assert mesa['gallium_driver'] == 'llvmpipe'
        assert {row['name'].lower() for row in mesa['files']} == {'opengl32.dll', 'libgallium_wgl.dll'}
        assert Path(plan['settings']['r_glDriver']) == out/'runtime/opengl32.dll'
        assert len({row['name'].casefold() for row in plan['staging_inputs']}) == len(plan['staging_inputs'])
        count = len(subprocess.list2cmdline(plan['command'][1:]).encode('mbcs'))
        assert count < 1024
        lengths.append({'case': case, 'WinMain_argument_bytes': count})
        runtime.save(EVIDENCE/('mesa-runtime-'+case+'-plan.json'), plan)
        plans.append(plan)
    original, port = plans
    child_env = runtime.child_environment(original)
    code = ('import os,json,sys;print(json.dumps({"gallium_driver":os.environ.get("GALLIUM_DRIVER"),'
            '"Steam_prefix":os.environ.get("PATH","").startswith(sys.argv[1]+os.pathsep)}))')
    child = subprocess.run([sys.executable, '-c', code, str(STEAM.resolve())],
                           capture_output=True, check=True, env=child_env)
    observed = json.loads(child.stdout)
    assert observed == {'gallium_driver': 'llvmpipe', 'Steam_prefix': True}
    assert runtime.child_environment(port)['GALLIUM_DRIVER'] == 'llvmpipe'
    assert runtime.child_environment({'case': 'port', 'steam_environment': None,
                                      'mesa_environment': None}) is None
    assert dict(os.environ) == inherited

    # Fault input stays in memory; no package, manifest or DLL is modified.
    actual_load = runtime.load
    bad = copy.deepcopy(actual_load(MANIFEST))
    bad['files'][0]['sha256'] = '0'*64
    runtime.load = lambda path: bad if Path(path) == MANIFEST else actual_load(path)
    try:
        try:
            runtime.mesa_selection(MANIFEST)
        except ValueError as error:
            assert str(error) == 'Exact selected Mesa DLL'
        else:
            raise AssertionError('Tampered Mesa file pin was accepted')
    finally:
        runtime.load = actual_load
    for key in ('MESA_EXTENSION_MAX_YEAR', 'MESA_NO_ERROR'):
        old = os.environ.get(key)
        os.environ[key] = '2003' if key.endswith('YEAR') else '1'
        try:
            try:
                runtime.mesa_selection(MANIFEST)
            except ValueError as error:
                assert str(error) == 'No inherited GL/GLSL/extension caps or disabled error checks for Mesa trial'
            else:
                raise AssertionError('Inherited cap/check bypass was accepted')
        finally:
            if old is None:
                del os.environ[key]
            else:
                os.environ[key] = old
    assert dict(os.environ) == inherited
    validation = {
        'schema': 1, 'experiment': 'E0054', 'status': 'passed',
        'launcher': runtime.pin(SOURCE), 'previous_launcher': runtime.pin(EVIDENCE/'mesa-runtime-launcher-before.py'),
        'manifest': runtime.pin(MANIFEST), 'probe_source': runtime.pin(__file__),
        'checks': {'syntax_compiled': True, 'both_readonly_plans_exit0': True,
                   'plans_created_no_output_dirs': True, 'actual_pinned_PE32_pair_admitted': True,
                   'absolute_private_r_glDriver': True, 'copy_targets_no_collisions': True,
                   'actual_WinMain_capacity_checked': True, 'child_only_llvmpipe_and_Steam_prefix': True,
                   'parent_environment_unchanged': True, 'no_Mesa_no_Steam_inherits_environment': True,
                   'tampered_file_pin_refused_without_file_mutation': True,
                   'inherited_extension_cap_and_no_error_refused': True},
        'command_lengths': lengths, 'benign_child': observed,
        'games_launched': 0, 'Mesa_DLLs_executed': 0,
        'scope': 'Planning, metadata admission and benign Python child environment only. Actual game/Mesa loading and visual acceptance belong to root runtime trial.'
    }
    runtime.save(EVIDENCE/'mesa-runtime-validation.json', validation)
    print(json.dumps({'status': 'passed', 'launcher': validation['launcher'], 'command_lengths': lengths}))


if __name__ == '__main__':
    main()
