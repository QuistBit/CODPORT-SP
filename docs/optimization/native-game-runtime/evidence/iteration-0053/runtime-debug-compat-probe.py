"""Qualify explicit legacy Mesa extension reporting without running a game."""
import ast
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
EVIDENCE = Path(__file__).resolve().parent
SOURCE = ROOT/'tools/automation/native_campaign_runtime.py'
sys.path.insert(0, str(SOURCE.parent))
import native_campaign_runtime as runtime


def cli(label, *, year=None, mesa=True, expected_success=True):
    out = ROOT/'build/native-campaign-runtime'/('e0055-compat-plan-'+label)
    command = [sys.executable, str(SOURCE), '--plan', '--experiment', 'E0055',
               '--case', 'original', '--steam-dir', r'C:\Program Files (x86)\Steam',
               '--menu', '--seconds', '240', '--out', str(out)]
    if mesa:
        command.extend(['--mesa-manifest', str(ROOT/'build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json')])
    if year is not None:
        command.extend(['--mesa-extension-max-year', str(year)])
    completed = subprocess.run(command, cwd=ROOT, capture_output=True)
    runtime.need(not out.exists(), 'Read-only plans never create output')
    if expected_success:
        runtime.need(completed.returncode == 0 and not completed.stderr, 'Expected valid compatibility plan')
        plan = json.loads(completed.stdout)
        target = EVIDENCE/('runtime-debug-compat-'+label+'-plan.json')
        target.write_bytes(completed.stdout)
        return {'plan': plan, 'pin': runtime.pin(target), 'output_created': False}
    runtime.need(completed.returncode != 0 and not completed.stdout,
                 'Invalid compatibility request refused before execution/output')
    return {'label': label, 'returncode': completed.returncode, 'output_created': False,
            'reason_class': 'requires Mesa manifest' if not mesa else 'year outside bounded2000..2026'}


def main():
    compile(SOURCE.read_bytes(), str(SOURCE), 'exec')
    inherited = dict(os.environ)
    normal = cli('default')
    explicit = cli('year2005', year=2005)
    normal_mesa = normal['plan']['mesa_environment']
    explicit_mesa = explicit['plan']['mesa_environment']
    runtime.need('extension_max_year' not in normal_mesa
                 and explicit_mesa['extension_max_year'] == 2005,
                 'No default cap; reporting compatibility requires explicit opt-in')
    normal_env = runtime.child_environment(normal['plan'])
    compat_env = runtime.child_environment(explicit['plan'])
    runtime.need('MESA_EXTENSION_MAX_YEAR' not in normal_env
                 and compat_env['MESA_EXTENSION_MAX_YEAR'] == '2005', 'Child-only selected year')
    keys = ('MESA_EXTENSION_MAX_YEAR', 'GALLIUM_DRIVER', 'MESA_GL_VERSION_OVERRIDE',
            'MESA_GLSL_VERSION_OVERRIDE', 'MESA_EXTENSION_OVERRIDE', 'MESA_NO_ERROR')
    completed = subprocess.run([sys.executable, '-c',
        'import json,os;print(json.dumps({key:os.environ.get(key) for key in '+repr(keys)+'}))'],
        env=compat_env, capture_output=True, check=True)
    actual = json.loads(completed.stdout)
    runtime.need(actual['MESA_EXTENSION_MAX_YEAR'] == '2005'
                 and actual['GALLIUM_DRIVER'] == 'llvmpipe'
                 and all(actual[key] is None for key in keys[2:]),
                 'Actual benign child receives year/CPU driver, no version spoof or no-error setting')
    rejected = [cli('without-mesa', year=2005, mesa=False, expected_success=False),
                cli('year1999', year=1999, expected_success=False),
                cli('year2027', year=2027, expected_success=False)]
    inherited_guards = []
    manifest = Path(normal_mesa['manifest']['path'])
    for key in ('MESA_GL_VERSION_OVERRIDE', 'MESA_GLSL_VERSION_OVERRIDE',
                'MESA_EXTENSION_OVERRIDE', 'MESA_EXTENSION_MAX_YEAR', 'MESA_NO_ERROR'):
        try:
            os.environ[key] = '2005' if key == 'MESA_EXTENSION_MAX_YEAR' else '1'
            try:
                runtime.mesa_selection(manifest)
            except ValueError as error:
                runtime.need('No inherited' in str(error), 'Expected original inherited-policy guard')
                inherited_guards.append(key)
            else:
                raise RuntimeError('Inherited setting unexpectedly admitted: '+key)
        finally:
            if key in inherited:
                os.environ[key] = inherited[key]
            else:
                os.environ.pop(key, None)
    runtime.need(dict(os.environ) == inherited, 'Parent environment unchanged')
    before = EVIDENCE/'runtime-debug-launcher-before-compat.py'
    old_ast = ast.parse(before.read_text(encoding='utf-8'))
    new_ast = ast.parse(SOURCE.read_text(encoding='utf-8'))
    bodies = lambda tree: {node.name: ast.dump(node, include_attributes=False)
                           for node in tree.body if isinstance(node, ast.FunctionDef)}
    old_bodies, new_bodies = bodies(old_ast), bodies(new_ast)
    unchanged = ('run', 'wait_owned', 'stop_owned', 'finish_report', 'mesa_selection')
    runtime.need(all(old_bodies[name] == new_bodies[name] for name in unchanged),
                 'Execution/debug/cleanup and inherited guard bodies unchanged by compatibility flag')
    normalize = lambda row: [token.replace(row['plan']['output'], '<OUT>')
                             for token in row['plan']['command']]
    runtime.need(normalize(normal) == normalize(explicit),
                 'Compatibility flag changes no target command/cvar/required-feature gate')
    result = {'schema': 1, 'experiment': 'E0055', 'status': 'passed',
              'launcher': runtime.pin(SOURCE), 'before_compat': runtime.pin(before),
              'probe_source': runtime.pin(__file__),
              'primary_source': 'https://docs.mesa3d.org/envvars.html#mesa-extension-max-year',
              'scope': 'Only authored plan/environment/guard qualification. Actual old-game buffer hypothesis and menu outcome require separate runtime evidence.',
              'checks': ['python_syntax', 'default_no_extension_year', 'explicit_year2005_plan',
                         'Mesa_manifest_required', 'year2000_through2026_bounds',
                         'actual_benign_child_environment', 'parent_environment_unchanged',
                         'all_prior_inherited_guards_refuse',
                         'debug_execution_cleanup_and_inherited_guard_function_bodies_unchanged',
                         'no_target_command_or_cvar_change'],
              'plans': {'default': normal['pin'], 'year2005': explicit['pin']},
              'actual_selected_child_values': actual, 'rejected': rejected,
              'inherited_guards_tested': inherited_guards,
              'game_processes_launched': 0, 'old_debug_validation': runtime.pin(EVIDENCE/'runtime-debug-validation-before-compat.json')}
    runtime.save(EVIDENCE/'runtime-debug-compat-validation.json', result)
    print(json.dumps({'status': 'passed', 'launcher': result['launcher']}))


if __name__ == '__main__':
    main()
