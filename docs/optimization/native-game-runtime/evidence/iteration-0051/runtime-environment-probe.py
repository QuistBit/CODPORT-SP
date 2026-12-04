"""Verify child-only Steam PATH planning without launching either game."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
SOURCE = ROOT/'tools/automation/native_campaign_runtime.py'
EVIDENCE = Path(__file__).resolve().parent
STEAM = Path(r'C:/Program Files (x86)/Steam')
spec = importlib.util.spec_from_file_location('campaign_runtime', SOURCE)
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)


def main():
    compile(SOURCE.read_bytes(), str(SOURCE), 'exec')
    inherited_path = os.environ.get('PATH', '')
    plans = []
    for case in ('original', 'port'):
        out = ROOT/'build/native-campaign-runtime'/('e0053-plan-'+case+'-environment')
        assert not out.exists()
        command = [sys.executable, str(SOURCE), '--plan', '--case', case, '--menu',
                   '--experiment', 'E0053', '--seconds', '180', '--out', str(out)]
        if case == 'original':
            command.extend(['--steam-dir', str(STEAM)])
        completed = subprocess.run(command, cwd=ROOT, capture_output=True, check=True)
        assert not completed.stderr
        plan = json.loads(completed.stdout)
        assert plan['experiment'] == 'E0053' and not out.exists()
        assert all('Steam' not in row['name'] for row in plan['staging_inputs'])
        runtime.save(EVIDENCE/('runtime-'+case+'-environment-plan.json'), plan)
        plans.append(plan)
    original, port = plans
    assert original['steam_environment']['directory'] == str(STEAM.resolve())
    assert len(original['steam_environment']['inputs']) == 2
    assert original['steam_environment']['client_PE'] == {'machine': 34404, 'optional_magic': 523}
    assert original['steam_environment']['bridge_PE'] == {'machine': 332, 'optional_magic': 267}
    assert port['steam_environment'] is None and runtime.child_environment(port) is None
    environment = runtime.child_environment(original)
    assert environment is not os.environ
    assert environment['PATH'] == str(STEAM.resolve())+os.pathsep+inherited_path
    assert {key for key in environment if environment[key] != os.environ.get(key)} == {'PATH'}
    # A real benign child receives the selected prefix while the supervisor's
    # environment remains unchanged. It neither loads Steam nor starts a game.
    result = subprocess.run([sys.executable, '-c',
        'import os,sys; p=os.environ["PATH"]; '
        'assert p.startswith(sys.argv[1]+os.pathsep); print("child-only PATH PASS")',
        str(STEAM.resolve())], env=environment, capture_output=True, check=True)
    assert result.stdout.strip() == b'child-only PATH PASS' and not result.stderr
    assert os.environ.get('PATH', '') == inherited_path
    bad_out = ROOT/'build/native-campaign-runtime/e0053-rejected-port-steam-environment'
    rejected = subprocess.run([sys.executable, str(SOURCE), '--plan', '--case', 'port',
        '--menu', '--out', str(bad_out), '--steam-dir', str(STEAM)], cwd=ROOT,
        capture_output=True)
    assert rejected.returncode != 0 and b'--steam-dir is original-only' in rejected.stderr
    assert not bad_out.exists()
    receipt = {'schema': 1, 'experiment': 'E0053', 'status': 'passed',
               'launcher_V3': runtime.pin(SOURCE),
               'launcher_V2_preserved': runtime.pin(EVIDENCE/'runtime-launcher-v2.py'),
               'prior_preflight_refusal': {
                   'source': runtime.pin(EVIDENCE/'runtime-launcher-v3-preflight-refused.py'),
                   'error': 'Windows x86 PE32 input',
                   'cause': 'Incorrectly required Steam.exe client to share x86 game bridge architecture; actual installed Steam.exe is x64, Steam.dll x86.',
                   'game_process_launched': False,
                   'correction': 'Allow PE32 or PE32+ for Steam.exe only; retain strict PE32 for Steam.dll and all game modules.'},
               'probe_source': runtime.pin(__file__),
               'checks': {'syntax': True, 'both_readonly_plans': True,
                          'no_plan_output_directories_created': True,
                          'steam_client_x64_and_bridge_x86_headers_pinned': True,
                          'original_child_PATH_only_changed': True,
                          'real_benign_child_received_PATH_prefix': True,
                          'parent_environment_unchanged': True,
                          'port_inherits_environment_without_prefix': True,
                          'port_with_steam_dir_rejected': True,
                          'no_steam_binary_copy_or_app_id_change': True},
               'plan_pins': [runtime.pin(EVIDENCE/('runtime-'+case+'-environment-plan.json'))
                             for case in ('original', 'port')],
               'game_processes_launched': 0,
               'scope': 'Plan and child environment transport only; no original startup or Steam authentication acceptance.'}
    runtime.save(EVIDENCE/'runtime-environment-validation.json', receipt)
    print(json.dumps({'status': 'passed', 'launcher': receipt['launcher_V3'],
                      'game_processes_launched': 0}))


if __name__ == '__main__':
    main()
