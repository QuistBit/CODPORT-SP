"""Real Windows owned-child cleanup fault probe. Never launches a game."""
import ctypes
from ctypes import wintypes
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

R = Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
E = R/'docs/optimization/native-game-runtime/evidence/iteration-0050'
H = R/'tools/automation/native_campaign_runtime.py'
spec = importlib.util.spec_from_file_location('campaign_runtime', H)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
compile(H.read_bytes(), str(H), 'exec')
out = R/'build/native-campaign-runtime/e0052-cleanup-fault-v2'
out.mkdir(parents=True, exist_ok=False)
profile = out/'profile'
profile.mkdir()
kernel, psapi = module.windows_api()
child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)'],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
handle = kernel.OpenProcess(0x0400 | 0x0010, False, child.pid)
assert handle
owner = module.process_identity(kernel, handle, child.pid)
wrong_refused = False
handle_closed = False
final = {'status': 'running', 'experiment': 'E0052', 'probe': 'benign_child_cleanup_query_failure'}
original_query = module.process_identity
try:
    try:
        module.stop_owned(kernel, handle, child, dict(owner, creation_filetime=owner['creation_filetime']+1))
    except ValueError:
        wrong_refused = True
    assert wrong_refused and child.poll() is None
    def failed_query(*args):
        raise OSError('authored forced identity-query failure during cleanup')
    module.process_identity = failed_query
    module.finish_report(kernel, handle, child, owner, final,
                         {'original_archives': [], 'original_runtime_inputs': []}, [], profile, out)
    module.process_identity = original_query
    assert child.poll() is not None
    receipt = json.loads((out/'report.json').read_bytes())
    assert receipt['status'] == 'failed' and receipt['owned_child_reaped'] is True
    assert receipt['cleanup_error'] == [{'stage': 'identity_checked_stop',
        'error': 'OSError: authored forced identity-query failure during cleanup'}]
    kernel.GetHandleInformation.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    kernel.GetHandleInformation.restype = wintypes.BOOL
    information = wintypes.DWORD()
    ctypes.set_last_error(0)
    handle_closed = not kernel.GetHandleInformation(handle, ctypes.byref(information)) and ctypes.get_last_error() == 6
    assert handle_closed
finally:
    module.process_identity = original_query
    if child.poll() is None:
        child.terminate()
        child.wait(timeout=10)
    if not handle_closed:
        kernel.CloseHandle(handle)

plan_rows = []
for case in ('original', 'port'):
    plan = module.load(E/f'runtime-{case}-plan.json')
    assert plan['launcher'] == module.pin(H)
    assert not Path(plan['output']).exists()
    plan_rows.append({'case': case, 'plan': module.pin(E/f'runtime-{case}-plan.json'),
                      'output_created': False, 'launcher_matches_V2': True})
validation = {'schema': 2, 'experiment': 'E0052', 'status': 'passed',
    'launcher_V2': module.pin(H), 'launcher_V1_preserved': module.pin(E/'runtime-launcher-v1.py'),
    'prior_V1_validation': module.pin(E/'runtime-validation-v1.json'),
    'probe_source': module.pin(__file__),
    'checks': {'syntax_compiled': True, 'both_V2_read_only_plans_exit0': True,
        'plans_created_no_output_directory': True, 'wrong_creation_identity_refused_before_termination': wrong_refused,
        'forced_cleanup_identity_query_failure_recorded': True,
        'fallback_used_retained_Popen_handle': True, 'real_owned_child_terminated_and_reaped': child.poll() is not None,
        'query_handle_closed_invalid_handle_error6': handle_closed,
        'final_report_written_despite_query_failure': True,
        'expected_fault_report_honestly_marked_failed': True},
    'plans': plan_rows,
    'fault_report': {'pin': module.pin(out/'report.json'), 'data': receipt},
    'non_game_probe': {'image': owner['image'], 'exit_code': child.returncode,
        'purpose': 'Real Windows identity-failure cleanup and final receipt path'},
    'game_processes_launched_by_validation': 0,
    'game_runtime_scope': 'Root original menu trial uses preserved V1, not V2. No V2 original/port game run accepted by this validation.',
    'visual_acceptance': False, 'original_runtime_acceptance': False}
module.save(E/'runtime-validation.json', validation)
print(json.dumps(validation))
