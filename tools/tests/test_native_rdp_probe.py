"""Authored offline wrapper admission/order/privacy tests; no clients or network.

Popen, Windows session state, and owned jobs are replaced by strict local fakes.
The credential-shaped bytes below are a public authored marker, never a secret.
"""
import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys

REPO = Path(__file__).resolve().parents[2]
CAPABILITY = {'kind': 'environment', 'name': 'CODPORT_RDP_SESSION_SECONDS',
              'minimum': 60, 'maximum': 7200, 'default': 180}
MARKER = b'AUTHORED-E0061-NONCREDENTIAL-!@#$%^&*()-+=;:,.?'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run_case(probe, out, case):
    directory = out/case['name']
    directory.mkdir()
    spec = importlib.util.spec_from_file_location('offline_probe_'+case['name'].replace('-', '_'), probe)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(probe.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    client = Path(sys.executable).resolve()
    profile = {'client': str(client), 'client_sha256': sha(client),
               'certificate_sha256': '0'*64, 'domain': 'AUTHOR_TEST'}
    if not case.get('legacy'):
        profile['session_lifetime'] = case.get('capability', dict(CAPABILITY))
    profile_path = directory/'profile.json'
    profile_path.write_text(json.dumps(profile, indent=2)+'\n')
    events, children, jobs, communicates, child_envs = [], [], [], [], []
    states = case.get('states', [{'session_id': 2, 'connect_state': 4}])
    state_index = 0

    def session_state():
        nonlocal state_index
        events.append('session_state')
        state = states[min(state_index, len(states)-1)]
        state_index += 1
        return dict(state)

    class Input:
        @property
        def buffer(self):
            if case.get('no_read'):
                raise AssertionError('Admission refusal touched credential input')
            events.append('credential_read')
            return self

        def readline(self, limit):
            assert limit == 4097
            return MARKER+b'\n'

    class FakeProcess:
        pid = 61001
        _handle = 61002

        def __init__(self):
            self.returncode = None
            self.attempts = 0

        def communicate(self, input=None, timeout=None):
            events.append('communicate_input' if input is not None else 'communicate_drain')
            communicates.append({'input_supplied': input is not None, 'timeout': timeout})
            if input is not None:
                assert input == MARKER+b'\n', 'Punctuation/credential transport changed'
                assert 'job_assign' in events
                assert events.index('job_assign') < events.index('communicate_input')
                assert jobs and jobs[0].assigned
                assert events[-2] == 'session_state', 'No last session guard before credential delivery'
            self.attempts += 1
            if case.get('timeout') and self.attempts == 1:
                raise subprocess.TimeoutExpired('AUTHORED_NO_NETWORK_CLIENT', timeout)
            if input is None and case.get('timeout'):
                assert 'job_close' in events and self.returncode is not None
                if case.get('drain_failure'):
                    raise subprocess.TimeoutExpired('AUTHORED_NO_NETWORK_DRAIN', timeout)
            if self.returncode is None:
                self.returncode = 0
            return MARKER+b'\n', MARKER.decode().encode('utf-16-le')

        def poll(self):
            return self.returncode

        def kill(self):
            events.append('owned_kill')
            self.returncode = 99

        def wait(self, timeout=None):
            events.append('owned_wait')
            assert self.returncode is not None, 'Unreaped authored process'
            return self.returncode

    def popen(command, **kwargs):
        assert not case.get('forbid_spawn'), 'Admission refusal created child'
        events.append('spawn')
        env = kwargs['env']
        assert MARKER.decode() not in '\n'.join(command)
        assert all(MARKER.decode() not in str(value) for value in env.values())
        child_envs.append(dict(env))
        child = FakeProcess()
        children.append(child)
        return child

    class FakeJob:
        settings = {'anonymous': True, 'inheritable': False, 'kill_on_job_close': True}

        def __init__(self):
            events.append('job_setup')
            if case.get('job_setup_refusal'):
                raise OSError('AUTHORED_JOB_SETUP_REFUSAL')
            self.assigned = False
            self.closed = False
            jobs.append(self)

        def assign(self, handle):
            events.append('job_assign')
            assert handle == FakeProcess._handle
            if case.get('assign_refusal'):
                raise OSError('AUTHORED_JOB_ASSIGN_REFUSAL')
            self.assigned = True
            return {'in_owned_job': True}

        def close(self):
            if not self.closed:
                events.append('job_close')
                self.closed = True
                for child in children:
                    if self.assigned and child.returncode is None:
                        child.returncode = 255

    module.session_state = session_state
    module.KillOnCloseJob = FakeJob
    old_popen = module.subprocess.Popen
    old_argv, old_stdin = sys.argv, sys.stdin
    old_env = os.environ.get('CODPORT_RDP_SESSION_SECONDS')
    os.environ['CODPORT_RDP_SESSION_SECONDS'] = 'INHERITED_POISON_7200'
    module.subprocess.Popen = popen
    sys.stdin = Input()
    sys.argv = ['native_rdp_probe.py', '--profile', str(profile_path), '--out', str(directory/'probe')]
    if 'value' in case:
        sys.argv += ['--session-seconds', str(case['value'])]
    caught = None
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            try:
                module.main()
            except BaseException as error:
                caught = type(error).__name__
                if isinstance(error, AssertionError):
                    raise
    finally:
        module.subprocess.Popen = old_popen
        sys.argv, sys.stdin = old_argv, old_stdin
        if old_env is None:
            os.environ.pop('CODPORT_RDP_SESSION_SECONDS', None)
        else:
            os.environ['CODPORT_RDP_SESSION_SECONDS'] = old_env
    expected_refusal = case.get('refused', False)
    assert bool(caught) == expected_refusal, (case['name'], caught)
    if case.get('no_read'):
        assert 'credential_read' not in events
    if case.get('forbid_spawn'):
        assert not children
    probe_out = directory/'probe'
    report_file = probe_out/'report.json'
    report = json.loads(report_file.read_text()) if report_file.exists() else None
    if case.get('drain_failure'):
        assert communicates[0] == {'input_supplied': True, 'timeout': int(case['value'])+45}
        assert communicates[1] == {'input_supplied': False, 'timeout': 10}
        assert events.index('job_close') < events.index('communicate_drain')
        assert report['status'] == 'failed' and report['failure_type'] == 'TimeoutExpired'
        assert report['owned_job_closed'] and report['owned_child_reaped']
        assert not (probe_out/'stdout.txt').exists() and not (probe_out/'stderr.txt').exists()
    elif expected_refusal:
        assert not any(row['input_supplied'] for row in communicates)
        if report:
            assert not report.get('credential_write_phase_started', False)
    else:
        duration = int(case.get('value', 180))
        assert communicates[0]['timeout'] == duration+45
        assert child_envs
        if case.get('legacy'):
            assert 'CODPORT_RDP_SESSION_SECONDS' not in child_envs[0]
        else:
            assert child_envs[0]['CODPORT_RDP_SESSION_SECONDS'] == str(duration)
        assert report['credential_redactions'] == 2
        assert report['pre_credential_job_barrier'] and report['owned_job_closed'] and report['owned_child_reaped']
        assert report['owned_timeout'] is bool(case.get('timeout'))
        if case.get('timeout'):
            assert events.index('job_close') < events.index('communicate_drain')
    assert all(child.returncode is not None for child in children)
    assert all(job.closed for job in jobs)
    if probe_out.exists():
        for path in probe_out.rglob('*'):
            if path.is_file():
                data = path.read_bytes()
                assert MARKER not in data and MARKER.decode().encode('utf-16-le') not in data, 'Authored marker leaked'
    return {'case': case['name'], 'passed': True, 'caught_type': caught, 'events': events,
            'children_created': len(children), 'communicate_calls': communicates,
            'effective_child_duration': child_envs[0].get('CODPORT_RDP_SESSION_SECONDS') if child_envs else None,
            'report_status': report.get('status') if report else None,
            'no_real_credential_client_network_or_windows_session_calls': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--probe', type=Path, default=REPO/'tools/automation/native_rdp_probe.py')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    assert out.is_relative_to(REPO/'build/native-campaign-runtime/e0061') and not out.exists()
    out.mkdir(parents=True)
    refuse = {'refused': True, 'no_read': True, 'forbid_spawn': True}
    cases = [
        {'name': 'new-default'}, {'name': 'new-minimum', 'value': 60},
        {'name': 'new-maximum', 'value': 7200}, {'name': 'new-explicit-600', 'value': 600},
        {'name': 'legacy-default', 'legacy': True}, {'name': 'legacy-explicit-180', 'legacy': True, 'value': 180},
        {'name': 'legacy-other-refused', 'legacy': True, 'value': 60, **refuse},
        {'name': 'low-refused', 'value': 59, **refuse}, {'name': 'high-refused', 'value': 7201, **refuse},
        {'name': 'negative-refused', 'value': -1, **refuse}, {'name': 'fraction-refused', 'value': '60.5', **refuse},
        {'name': 'text-refused', 'value': 'abc', **refuse},
        {'name': 'empty-refused', 'value': '', **refuse},
        {'name': 'leading-zero-refused', 'value': '060', **refuse},
        {'name': 'leading-plus-refused', 'value': '+60', **refuse},
        {'name': 'leading-space-refused', 'value': ' 60', **refuse},
        {'name': 'trailing-space-refused', 'value': '60 ', **refuse},
        {'name': 'exponent-refused', 'value': '6e1', **refuse},
        {'name': 'unicode-digits-refused', 'value': '\uff16\uff10', **refuse},
        {'name': 'oversized-integer-refused', 'value': '9'*10000, **refuse},
        {'name': 'malformed-null-capability', 'capability': None, **refuse},
        {'name': 'malformed-name', 'capability': {**CAPABILITY, 'name': 'OTHER_ENV'}, **refuse},
        {'name': 'malformed-minimum', 'capability': {**CAPABILITY, 'minimum': 59}, **refuse},
        {'name': 'malformed-maximum', 'capability': {**CAPABILITY, 'maximum': 7201}, **refuse},
        {'name': 'malformed-default', 'capability': {**CAPABILITY, 'default': '180'}, **refuse},
        {'name': 'malformed-kind', 'capability': {**CAPABILITY, 'kind': 'argv'}, **refuse},
        {'name': 'extra-capability-field', 'capability': {**CAPABILITY, 'extra': True}, **refuse},
        {'name': 'float-capability-default', 'capability': {**CAPABILITY, 'default': 180.0}, **refuse},
        {'name': 'float-capability-maximum', 'capability': {**CAPABILITY, 'maximum': 7200.0}, **refuse},
        {'name': 'partial-capability', 'capability': {'kind': 'environment'}, **refuse},
        {'name': 'active-session-refusal', 'states': [{'session_id': 2, 'connect_state': 0}], **refuse},
        {'name': 'active-before-spawn', 'states': [{'session_id': 2, 'connect_state': 4}, {'session_id': 2, 'connect_state': 0}], 'refused': True, 'forbid_spawn': True},
        {'name': 'active-before-credential-write', 'states': [{'session_id': 2, 'connect_state': 4}, {'session_id': 2, 'connect_state': 4}, {'session_id': 2, 'connect_state': 0}], 'refused': True},
        {'name': 'session-id-changed-before-write', 'states': [{'session_id': 2, 'connect_state': 4}, {'session_id': 2, 'connect_state': 4}, {'session_id': 3, 'connect_state': 4}], 'refused': True},
        {'name': 'job-setup-refusal', 'job_setup_refusal': True, 'refused': True, 'forbid_spawn': True},
        {'name': 'job-assign-refusal', 'assign_refusal': True, 'refused': True},
        {'name': 'outer-timeout-cleanup', 'value': 60, 'timeout': True},
        {'name': 'bounded-drain-failure-cleanup', 'value': 60, 'timeout': True, 'drain_failure': True, 'refused': True},
    ]
    rows = []
    result = {'schema': 1, 'experiment': 'E0061', 'probe': {'path': str(args.probe.resolve()), 'sha256': sha(args.probe)},
              'fixture': {'path': str(Path(__file__).resolve()), 'sha256': sha(__file__)},
              'no_authentication_game_client_or_network_launches': True,
              'prior_actual_job_proof': str(REPO/'build/native-campaign-runtime/e0057-job-validation/run-03/result.json'),
              'cases': rows, 'passed': False}
    try:
        for case in cases:
            rows.append(run_case(args.probe.resolve(), out, case))
            print(case['name'], 'PASS', flush=True)
        result['passed'] = True
    finally:
        (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps({'passed': True, 'cases': len(rows), 'result': str(out/'result.json')}))


if __name__ == '__main__':
    main()
