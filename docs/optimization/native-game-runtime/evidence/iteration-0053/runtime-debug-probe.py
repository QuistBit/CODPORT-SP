"""Exercise the complete supervisor using only an authored native fixture.

No retail or port executable is launched by this probe. Raw dumps/contexts stay
in the ignored build tree. This tests lifecycle/capture, not game correctness.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
SOURCE = ROOT/'tools/automation/native_campaign_runtime.py'
DEBUG_SOURCE = ROOT/'tools/automation/native_campaign_debug.py'
sys.path.insert(0, str(SOURCE.parent))
spec = importlib.util.spec_from_file_location('runtime_debug_probe_subject', SOURCE)
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    fixture = args.fixture.resolve(strict=True)
    out = args.out.resolve()
    runtime.need(fixture.is_relative_to(ROOT/'build/native-campaign-runtime')
                 and 'fixture' in fixture.name.lower() and fixture.suffix.lower() == '.exe',
                 'Only the private authored fixture is allowed')
    runtime.pe32(fixture)
    runtime.need(out.is_relative_to(ROOT/'build/native-campaign-runtime') and not out.exists(),
                 'Fresh private probe output')
    out.mkdir(parents=True)
    compile(SOURCE.read_bytes(), str(SOURCE), 'exec')
    compile(DEBUG_SOURCE.read_bytes(), str(DEBUG_SOURCE), 'exec')
    cases = []
    for name, mode, enabled, deadline in (
            ('nondebug-clean', 'h', False, 10),
            ('debug-crash', 'c', True, 20),
            ('debug-owned-timeout', 's', True, 3)):
        case_out = out/name
        target = case_out/'runtime'/fixture.name
        plan = {'schema': 1, 'experiment': 'E0055', 'case': 'authored_probe',
                'source_head': runtime.git('rev-parse', 'HEAD'),
                'production_src_tree': runtime.git('rev-parse', 'HEAD:src'),
                'launcher': runtime.pin(SOURCE), 'output': str(case_out),
                'runtime': str(case_out/'runtime'), 'profile': str(case_out/'profile'),
                'cwd': str(case_out/'runtime'), 'command': [str(target), mode],
                'deadline_seconds': deadline, 'original_archives': [],
                'original_runtime_inputs': [], 'steam_environment': None,
                'mesa_environment': None,
                'staging_inputs': [{**runtime.pin(fixture), 'name': fixture.name}],
                'debug_capture_plan': ({'enabled': True, 'module': runtime.pin(DEBUG_SOURCE),
                                        'creation_flags': 2, 'mode': 'DEBUG_ONLY_THIS_PROCESS'}
                                       if enabled else None),
                'scope': 'Authored benign native fixture only; short probe deadlines bypass no production admission because no game plan is executed.'}
        runtime.run(plan)
        report = runtime.load(case_out/'report.json')
        runtime.need(report['status'] == 'executed' and report['owned_child_reaped']
                     and report['runtime_unchanged'], 'Complete probe receipt and immutable fixture')
        cases.append({'name': name, 'report_pin': runtime.pin(case_out/'report.json'),
                      'process': report['process'], 'process_outcome': report['process_outcome'],
                      'debug_capture_outcome': report.get('debug_capture_outcome'),
                      'debug_capture': report.get('debug_capture')})
    clean, crash, timeout = cases
    runtime.need(clean['process']['exit_code'] == 0
                 and clean['process_outcome'] == 'natural_clean_exit'
                 and clean['debug_capture'] is None, 'Default non-debug path preserved')
    runtime.need(crash['process']['exit_code'] == 0xe06d7363
                 and crash['process_outcome'] == 'natural_nonzero_exit'
                 and crash['debug_capture_outcome'] == 'second_chance_dump_and_context_captured',
                 'Natural exception is not supervisor success or owned stop')
    captures = crash['debug_capture']['second_chance']
    runtime.need(len(captures) == 1 and captures[0]['code'] == 0xe06d7363
                 and captures[0]['dump_exception_context_validated']
                 and captures[0]['private_dump']['writer_succeeded'],
                 'Actual x86 second-chance metadata and dump exception/context agree')
    runtime.need(timeout['process']['terminated']
                 and timeout['process_outcome'] == 'owned_termination'
                 and timeout['debug_capture_outcome'] == 'no_second_chance_observed',
                 'Own deadline terminates and reaps a debug child without inventing a crash')
    runtime.need(all(case['debug_capture']['closed']
                     and case['debug_capture']['exit_event_seen']
                     and not case['debug_capture']['errors'] for case in (crash, timeout)),
                 'Debug event pump drained and native handles closed')
    # An authored constructor fault occurs after CreateProcess(DEBUG_ONLY) but
    # before the session can pump. The emergency path must still reap only the
    # retained Popen child and persist the honest failed receipt.
    import native_campaign_debug as debug_api
    actual_factory = debug_api.OwnDebugSession
    def refuse_constructor(*unused):
        raise RuntimeError('authored debug session constructor failure')
    fault_out = out/'debug-constructor-fault'
    fault_plan = dict(plan, output=str(fault_out), runtime=str(fault_out/'runtime'),
                      profile=str(fault_out/'profile'), cwd=str(fault_out/'runtime'),
                      command=[str(fault_out/'runtime'/fixture.name), 's'], deadline_seconds=10)
    debug_api.OwnDebugSession = refuse_constructor
    try:
        try:
            runtime.run(fault_plan)
        except RuntimeError as error:
            runtime.need(str(error) == 'authored debug session constructor failure',
                         'Only the injected constructor failure is expected')
        else:
            raise RuntimeError('Injected constructor failure did not propagate')
    finally:
        debug_api.OwnDebugSession = actual_factory
    fault = runtime.load(fault_out/'report.json')
    runtime.need(fault['status'] == 'failed' and fault['owned_child_reaped']
                 and isinstance(fault.get('debug_constructor_cleanup'), dict)
                 and fault['runtime_unchanged'] and not fault.get('cleanup_error'),
                 'Constructor fault reaped the owned child and wrote an honest failed receipt')
    constructor_receipt = {'report_pin': runtime.pin(fault_out/'report.json'),
                           'status': fault['status'], 'owned_child_reaped': fault['owned_child_reaped'],
                           'cleanup': fault['debug_constructor_cleanup']}
    result = {'schema': 1, 'experiment': 'E0055', 'status': 'passed',
              'launcher': runtime.pin(SOURCE), 'debug_module': runtime.pin(DEBUG_SOURCE),
              'probe_source': runtime.pin(__file__), 'fixture': runtime.pin(fixture),
              'checks': ['default_non_debug_clean_exit', 'actual_native_x86_second_chance',
                         'exception_and_WOW64_context_validated_in_private_dump',
                         'natural_nonzero_exit_distinct_from_owned_termination',
                         'debug_deadline_pumps_reaps_and_closes',
                         'constructor_failure_emergency_reaps_and_preserves_failed_receipt',
                         'fixture_copy_unchanged'],
              'game_processes_launched': 0, 'raw_payloads_private': True,
              'scope': 'Actual authored fixture lifecycle/capture only; no retail/port/game acceptance.',
              'cases': cases, 'constructor_fault': constructor_receipt}
    runtime.save(out/'validation.json', result)
    print(json.dumps({'status': 'passed', 'report': runtime.pin(out/'validation.json')}))


if __name__ == '__main__':
    main()
