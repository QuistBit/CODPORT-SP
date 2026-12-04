"""Finite private loopback probe. Password enters stdin only and is never persisted.

This does not create accounts, change RDP policies, or log off a session.
The externally built, pinned FreeRDP sample supplies real protocol/decode code.
"""
import argparse
import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from native_owned_job import KillOnCloseJob


SESSION_ENV = 'CODPORT_RDP_SESSION_SECONDS'
DEFAULT_SESSION_SECONDS = 180
SESSION_CONTRACT = {'kind': 'environment', 'name': SESSION_ENV,
                    'minimum': 60, 'maximum': 7200, 'default': DEFAULT_SESSION_SECONDS}


def session_seconds(value):
    """One canonical finite duration, never an inherited environment override."""
    if not isinstance(value, str) or re.fullmatch(r'[1-9][0-9]{1,3}', value) is None:
        raise argparse.ArgumentTypeError('Session seconds must be canonical ASCII decimal60..7200')
    seconds = int(value)
    if not 60 <= seconds <= 7200:
        raise argparse.ArgumentTypeError('Session seconds must be60..7200')
    return seconds


def session_policy(profile, seconds):
    if type(seconds) is not int or not 60 <= seconds <= 7200:
        raise ValueError('Finite session duration required')
    capable = 'session_lifetime' in profile
    if capable:
        contract = profile['session_lifetime']
        if (not isinstance(contract, dict) or contract != SESSION_CONTRACT or
                any(type(contract[key]) is not int for key in ('minimum', 'maximum', 'default'))):
            raise ValueError('Unsupported native session lifetime contract')
    elif seconds != DEFAULT_SESSION_SECONDS:
        raise ValueError('Legacy native client supports only180seconds')
    return {'requested_seconds': seconds, 'native_session_seconds': seconds,
            'supervisor_timeout_seconds': seconds + 45, 'guard_grace_seconds': 45,
            'capability': 'environment-v1' if capable else 'legacy-fixed180',
            'inherited_duration_ignored': True}


def session_state():
    kernel = C.WinDLL('kernel32', use_last_error=True)
    api = C.WinDLL('wtsapi32', use_last_error=True)
    api.WTSQuerySessionInformationW.argtypes = [C.c_void_p, W.DWORD, C.c_int,
                                               C.POINTER(C.c_void_p), C.POINTER(W.DWORD)]
    api.WTSFreeMemory.argtypes = [C.c_void_p]
    sid, ptr, size = W.DWORD(), C.c_void_p(), W.DWORD()
    result = {}
    if kernel.ProcessIdToSessionId(kernel.GetCurrentProcessId(), C.byref(sid)):
        result['session_id'] = sid.value
        if api.WTSQuerySessionInformationW(None, sid.value, 8, C.byref(ptr), C.byref(size)):
            try:
                if size.value >= 4:
                    result['connect_state'] = C.cast(ptr, C.POINTER(W.DWORD)).contents.value
            finally:
                api.WTSFreeMemory(ptr)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--session-seconds', type=session_seconds, default='180',
                        help='Finite connected-session lifetime60..7200; nondefault requires qualified native profile')
    args = parser.parse_args()
    profile = json.loads(args.profile.read_text(encoding='utf-8-sig'))
    client = Path(profile['client']).resolve(strict=True)
    if hashlib.sha256(client.read_bytes()).hexdigest() != profile['client_sha256']:
        raise ValueError('Client hash mismatch')
    lifetime = session_policy(profile, args.session_seconds)
    pin = profile['certificate_sha256'].lower()
    if len(pin) != 64 or any(c not in '0123456789abcdef' for c in pin):
        raise ValueError('Invalid certificate fingerprint')
    domain = profile['domain']
    if not domain or not all(c.isalnum() or c in '-_.' for c in domain):
        raise ValueError('Invalid local domain')
    out = args.out.resolve()
    expected_root = Path(__file__).resolve().parents[2] / 'build/native-campaign-runtime'
    if not out.is_relative_to(expected_root.resolve()) or out.exists():
        raise ValueError('Output must be a fresh private build directory')
    before_session = session_state()
    if before_session.get('connect_state') != 4:
        # Refuse before even reading the credential. An ordinary same-user
        # loopback must not deliberately displace an active external user.
        out.mkdir(parents=True)
        refusal = {'experiment':'E0057', 'status':'refused',
                   'session_lifetime':lifetime,
                   'reason':'supervisor_session_not_disconnected',
                   'supervisor_session_before':before_session,
                   'credential_input_read':False, 'credential_write_phase_started':False,
                   'pre_credential_job_barrier':False, 'owned_child_created':False,
                   'system_policy_changed':False, 'user_session_logoff':False}
        (out/'report.json').write_text(json.dumps(refusal, indent=2)+'\n', encoding='utf-8')
        raise RuntimeError('Supervisor session must be WTSDisconnected before this trial')
    secret = sys.stdin.buffer.readline(4097).rstrip(b'\r\n')
    if not secret or len(secret) > 4096 or b'\x00' in secret:
        raise ValueError('No valid credential supplied on stdin')
    wide_secret = secret.decode('utf-8').encode('utf-16-le')
    # Never strip punctuation, print, hash, save, or put the credential in argv/env.
    out.mkdir(parents=True)
    for subdir in ('config', 'frames'):
        (out / subdir).mkdir()
    env = os.environ.copy()
    # An ambient value must never extend a legacy or explicitly bounded trial.
    env.pop(SESSION_ENV, None)
    if lifetime['capability'] == 'environment-v1':
        env[SESSION_ENV] = str(args.session_seconds)
    env['CODPORT_RDP_CONFIG_DIR'] = str(out / 'config')
    env['CODPORT_RDP_CAPTURE_DIR'] = str(out / 'frames')
    env['CODPORT_RDP_CAPTURE_GATE'] = str(out / 'capture-approved')
    if profile.get('dll_dirs'):
        env['PATH'] = os.pathsep.join(profile['dll_dirs']) + os.pathsep + env.get('PATH', '')
    command = [str(client), '/v:127.0.0.1:3389', '/u:Administrator', '/d:' + domain,
               '/from-stdin:force', '/cert:deny,fingerprint:sha256:' + pin,
               '/audio-mode:server', '/size:1280x720', '/gdi:sw', '/log-level:WARN']
    report = {'experiment':'E0057', 'status':'prepared', 'command':command,
              'session_lifetime':lifetime,
              'client_sha256':profile['client_sha256'], 'supervisor_session_before':before_session,
              'credential_input_read':True,
              'target_session_verified':False,
              'capture_gate_initially_absent':not (out/'capture-approved').exists(),
              'credential_transport':'stdin pipe only; never argv/env/file',
              'user_session_logoff':False, 'system_policy_changed':False}
    report_file = out / 'report.json'
    def save():
        report_file.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    save()
    proc = None
    job = None
    report['pre_credential_job_barrier'] = False
    report['credential_write_phase_started'] = False
    started = time.monotonic()
    def require_disconnected(key):
        current = session_state()
        report[key] = current
        if (current.get('connect_state') != 4 or
                current.get('session_id') != before_session.get('session_id')):
            report['session_guard_refused'] = True
            raise RuntimeError('Supervisor session is no longer disconnected; input refused')
    try:
        require_disconnected('supervisor_session_before_spawn')
        job = KillOnCloseJob()
        proc = subprocess.Popen(command, cwd=client.parent, env=env, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        # The exact pinned FreeRDP /from-stdin:force client waits for its input
        # before connecting. Release no input until its retained handle is in
        # the verified, noninheritable kill-on-close job. Failure is closed.
        membership = job.assign(proc._handle)
        report.update(status='launched', owned_pid=proc.pid,
                      owned_job={**job.settings, **membership},
                      pre_credential_job_barrier=True)
        save()
        try:
            require_disconnected('supervisor_session_before_credentials')
            report['credential_write_phase_started'] = True
            save()
            stdout, stderr = proc.communicate(input=secret+b'\n',
                                               timeout=lifetime['supervisor_timeout_seconds'])
            report['owned_timeout'] = False
        except subprocess.TimeoutExpired:
            # Closing the job terminates its owned process tree, including
            # descendants which could otherwise retain the stdout pipe.
            job.close()
            stdout, stderr = proc.communicate(timeout=10)
            report['owned_timeout'] = True
        report.update(status='finished', exit_code=proc.returncode, owned_child_reaped=True,
                      wall_seconds=time.monotonic()-started, supervisor_session_after=session_state())
        redactions = 0
        for name, data in (('stdout.txt', stdout), ('stderr.txt', stderr)):
            redactions += data.count(secret)
            data = data.replace(secret, b'[REDACTED]')
            # Guard UTF-16 diagnostic output as well; do not retain raw pre-redaction bytes.
            redactions += data.count(wide_secret)
            data = data.replace(wide_secret, '[REDACTED]'.encode('utf-16-le'))
            (out/name).write_bytes(data)
        report['credential_redactions'] = redactions
        save()
    except BaseException as error:
        # Do not print exception arguments or persist child output on an early
        # failure. Error type/code are sufficient for the job/credential gate.
        report.update(status='failed', failure_type=type(error).__name__,
                      failure_winerror=getattr(error, 'winerror', None))
        raise
    finally:
        secret = b''
        wide_secret = b''
        try:
            if job:
                job.close()
                report['owned_job_closed'] = True
        finally:
            if proc:
                # Covers assignment refusal before the process joined our job.
                if proc.poll() is None:
                    proc.kill()
                proc.wait(timeout=10)
                report['owned_child_reaped'] = True
                report['exit_code'] = proc.returncode
            report['wall_seconds'] = time.monotonic()-started
            save()
    print(json.dumps({key:report[key] for key in ('status','exit_code','owned_child_reaped',
                     'owned_timeout','wall_seconds','credential_redactions')}), flush=True)


if __name__ == '__main__':
    main()
