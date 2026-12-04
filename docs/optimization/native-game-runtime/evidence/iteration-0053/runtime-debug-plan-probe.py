"""Validate opt-in crash plans without launching any game process."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
EVIDENCE = Path(__file__).resolve().parent
SOURCE = ROOT/'tools/automation/native_campaign_runtime.py'
sys.path.insert(0, str(SOURCE.parent))
import native_campaign_runtime as runtime


def main():
    compile(SOURCE.read_bytes(), str(SOURCE), 'exec')
    plans = []
    for label, case, enabled in (('original-normal', 'original', False),
                                 ('original-capture', 'original', True),
                                 ('port-capture', 'port', True)):
        out = ROOT/'build/native-campaign-runtime'/('e0055-plan-'+label)
        command = [sys.executable, str(SOURCE), '--plan', '--experiment', 'E0055',
                   '--case', case, '--mesa-manifest',
                   str(ROOT/'build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json'),
                   '--menu', '--seconds', '240', '--out', str(out)]
        if case == 'original':
            command.extend(['--steam-dir', r'C:\Program Files (x86)\Steam'])
        if enabled:
            command.append('--capture-crash')
        completed = subprocess.run(command, cwd=ROOT, capture_output=True, check=True)
        runtime.need(not completed.stderr and not out.exists(), 'Read-only plans create no output')
        plan = json.loads(completed.stdout)
        runtime.need(plan['status'] == 'planned'
                     and bool(plan['debug_capture_plan']) == enabled, 'Crash capture is explicit opt-in')
        if enabled:
            runtime.need(plan['debug_capture_plan']['creation_flags'] == 2,
                         'Only the created direct process is debugged')
        target = EVIDENCE/('runtime-debug-'+label+'-plan.json')
        target.write_bytes(completed.stdout)
        plans.append({'label': label, 'plan': plan, 'pin': runtime.pin(target),
                      'out': str(out), 'output_created': out.exists()})
    normal, capture, port = plans
    normalize = lambda row: [token.replace(row['out'], '<OUT>') for token in row['plan']['command']]
    runtime.need(normalize(normal) == normalize(capture),
                 'Capture changes debugger state only, not original target command/configuration')
    integrated = ROOT/'build/native-campaign-runtime/e0055-runtime-integration-v2/validation.json'
    data = runtime.load(integrated)
    runtime.need(data['status'] == 'passed'
                 and data['launcher'] == runtime.pin(SOURCE)
                 and data['debug_module'] == runtime.pin(SOURCE.with_name('native_campaign_debug.py')),
                 'Current integrated native fixture validation matches exact final sources')
    copied = EVIDENCE/'runtime-debug-integration.json'
    copied.write_bytes(integrated.read_bytes())
    result = {'schema': 1, 'experiment': 'E0055', 'status': 'passed',
              'launcher': runtime.pin(SOURCE),
              'debug_module': runtime.pin(SOURCE.with_name('native_campaign_debug.py')),
              'probe_source': runtime.pin(__file__),
              'checks': ['python_syntax', 'original_capture_and_noncapture_plans',
                         'port_capture_plan', 'no_readonly_output_directory_created',
                         'capture_flag_changes_no_target_command_or_cvar',
                         'real_fixture_default_crash_timeout_and_constructor_failure'],
              'plans': [{'label': row['label'], 'pin': row['pin'],
                         'output_created': row['output_created']} for row in plans],
              'integrated_validation': runtime.pin(copied),
              'game_processes_launched': 0,
              'scope': 'Plans and authored fixture lifecycle only; debug mode changes target debugger state/timing and requires separate actual-game acceptance.'}
    runtime.save(EVIDENCE/'runtime-debug-validation.json', result)
    print(json.dumps({'status': 'passed', 'launcher': result['launcher'],
                      'debug_module': result['debug_module']}))


if __name__ == '__main__':
    main()
