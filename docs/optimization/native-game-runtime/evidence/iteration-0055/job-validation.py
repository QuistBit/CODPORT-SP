"""Real Windows owned-job proof; authored processes only, no RDP/credentials."""
import contextlib
import ctypes as C
from ctypes import wintypes as W
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO/'tools/automation'))
from native_owned_job import KillOnCloseJob, layout

K = C.WinDLL('kernel32', use_last_error=True)
K.GetCurrentProcess.restype = W.HANDLE
K.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]
K.OpenProcess.restype = W.HANDLE
K.GetProcessTimes.argtypes = [W.HANDLE] + [C.POINTER(W.FILETIME)]*4
K.WaitForSingleObject.argtypes = [W.HANDLE, W.DWORD]
K.WaitForSingleObject.restype = W.DWORD
K.GetExitCodeProcess.argtypes = [W.HANDLE, C.POINTER(W.DWORD)]
K.TerminateProcess.argtypes = [W.HANDLE, W.UINT]
K.CloseHandle.argtypes = [W.HANDLE]


def created(handle):
    values = [W.FILETIME() for _ in range(4)]
    if not K.GetProcessTimes(handle, *(C.byref(value) for value in values)):
        raise C.WinError(C.get_last_error())
    return (values[0].dwHighDateTime << 32) | values[0].dwLowDateTime


def identity():
    return {'pid': os.getpid(), 'creation_filetime': created(K.GetCurrentProcess())}


def write(path, value):
    path = Path(path)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')
    tmp.replace(path)


def read_when_ready(path, seconds=10):
    deadline = time.monotonic()+seconds
    while time.monotonic() < deadline:
        if path.exists():
            return json.loads(path.read_text(encoding='utf-8'))
        time.sleep(.02)
    raise TimeoutError('Authored fixture receipt deadline')


def worker(mode, directory):
    directory = Path(directory)
    if mode == 'leaf':
        write(directory/'leaf.json', identity())
        time.sleep(30)
        return
    if mode == 'member':
        if sys.stdin.buffer.readline() != b'START\n':
            raise RuntimeError('No authored stdin start')
        leaf_dir = directory/'grandchild'
        leaf_dir.mkdir()
        leaf = subprocess.Popen([sys.executable, __file__, 'leaf', str(leaf_dir)],
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        record = identity()
        record['descendant'] = read_when_ready(leaf_dir/'leaf.json')
        write(directory/'member.json', record)
        time.sleep(30)
        return
    if mode == 'supervisor':
        job = KillOnCloseJob()
        child = subprocess.Popen([sys.executable, __file__, 'member', str(directory)],
                                 stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL)
        try:
            membership = job.assign(child._handle)
            child.stdin.write(b'START\n')
            child.stdin.flush()
            record = read_when_ready(directory/'member.json')
            descendant = open_identity(record['descendant'])
            try:
                result = W.BOOL()
                if not job.api.IsProcessInJob(descendant, job.handle, C.byref(result)):
                    raise C.WinError(C.get_last_error())
                write(directory/'ready.json', {'supervisor': identity(), 'direct': record,
                      'job': job.settings, 'membership': membership,
                      'descendant_in_owned_job': bool(result.value)})
            finally:
                K.CloseHandle(descendant)
            action = sys.stdin.buffer.readline()
            if action == b'ABRUPT\n':
                os._exit(73)  # Deliberately skip finally/destructors/atexit.
            if action != b'CLOSE\n':
                raise RuntimeError('No authored close action')
            job.close()
            child.wait(timeout=5)
        finally:
            job.close()
            if child.poll() is None:
                child.kill()
            child.wait(timeout=5)
        return
    if mode in ('fake-client', 'fake-hang-client'):
        supplied = sys.stdin.buffer.readline()
        if supplied:
            write(directory/'received.json', {'bytes': len(supplied)})
            # Authored marker only: exercise both actual output encodings.
            sys.stdout.buffer.write(supplied)
            sys.stdout.buffer.flush()
            sys.stderr.buffer.write(supplied.decode('utf-8').encode('utf-16-le'))
            sys.stderr.buffer.flush()
            if mode == 'fake-hang-client':
                leaf_dir = directory/'timeout-descendant'
                leaf_dir.mkdir()
                leaf = subprocess.Popen([sys.executable, __file__, 'leaf', str(leaf_dir)],
                                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                        stderr=subprocess.DEVNULL)
                write(directory/'timeout-descendant.json', read_when_ready(leaf_dir/'leaf.json'))
                time.sleep(30)
        return
    raise ValueError('Unknown authored worker mode')


def open_identity(record):
    handle = K.OpenProcess(0x00100000 | 0x1000 | 1, False, record['pid'])
    if not handle:
        raise C.WinError(C.get_last_error())
    if created(handle) != record['creation_filetime']:
        K.CloseHandle(handle)
        raise RuntimeError('Authored process identity mismatch')
    return handle


def close_case(out, action):
    directory = out/action.lower()
    directory.mkdir()
    control_dir = directory/'unrelated-control'
    control_dir.mkdir()
    control = subprocess.Popen([sys.executable, __file__, 'leaf', str(control_dir)],
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
    supervisor = subprocess.Popen([sys.executable, __file__, 'supervisor', str(directory)],
                                  stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.PIPE)
    handles = []
    try:
        record = read_when_ready(directory/'ready.json')
        assert record['membership']['in_owned_job'] and record['descendant_in_owned_job']
        assert record['job']['kill_on_job_close'] and not record['job']['inheritable']
        handles = [open_identity(record['direct']), open_identity(record['direct']['descendant'])]
        supervisor.stdin.write((action+'\n').encode())
        supervisor.stdin.flush()
        supervisor.wait(timeout=5)
        assert supervisor.returncode == (73 if action == 'ABRUPT' else 0)
        exits = []
        for handle in handles:
            assert K.WaitForSingleObject(handle, 5000) == 0
            code = W.DWORD()
            assert K.GetExitCodeProcess(handle, C.byref(code))
            exits.append(code.value)
        assert control.poll() is None
        return {'case':action, 'supervisor_exit':supervisor.returncode,
                'direct_and_descendant_exit':exits, 'unrelated_control_survived':True,
                'receipt':record}
    finally:
        if supervisor.poll() is None:
            supervisor.kill()
        supervisor.wait(timeout=5)
        for handle in handles:
            if K.WaitForSingleObject(handle, 0) != 0:
                K.TerminateProcess(handle, 91)
                K.WaitForSingleObject(handle, 5000)
            K.CloseHandle(handle)
        if control.poll() is None:
            control.kill()
        control.wait(timeout=5)


def wrapper_case(out, kind):
    directory = out/kind
    directory.mkdir()
    spec = importlib.util.spec_from_file_location('rdp_job_probe', REPO/'tools/automation/native_rdp_probe.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    client = Path(sys.executable)
    profile = directory/'profile.json'
    write(profile, {'client':str(client), 'client_sha256':hashlib.sha256(client.read_bytes()).hexdigest(),
                    'certificate_sha256':'0'*64, 'domain':'AUTHOR_TEST'})
    actual_popen = subprocess.Popen
    launched = []
    class DeadlineProxy:
        def __init__(self, process):
            self.process = process
        def __getattr__(self, name):
            return getattr(self.process, name)
        def communicate(self, input=None, timeout=None):
            return self.process.communicate(input=input, timeout=min(timeout, 2) if input is not None else timeout)
    def factory(*args, **kwargs):
        mode = 'fake-hang-client' if kind == 'wrapper-timeout' else 'fake-client'
        process = actual_popen([sys.executable, __file__, mode, str(directory)], **kwargs)
        launched.append(process)
        return DeadlineProxy(process) if kind == 'wrapper-timeout' else process
    original_job = module.KillOnCloseJob
    class RefusedJob(original_job):
        def assign(self, process_handle):
            raise OSError('Authored assignment refusal')
    class FailedSetup:
        def __init__(self):
            raise OSError('Authored job setup refusal')
    if kind == 'assign-refusal':
        module.KillOnCloseJob = RefusedJob
    if kind == 'setup-refusal':
        module.KillOnCloseJob = FailedSetup
    if kind == 'active-session-refusal':
        module.session_state = lambda: {'session_id':2, 'connect_state':0}
    original_argv, original_stdin = sys.argv, sys.stdin
    marker = b'AUTHORED-NONCREDENTIAL-INPUT-57!'
    sys.argv = ['native_rdp_probe.py','--profile',str(profile),'--out',str(directory/'probe')]
    sys.stdin = io.TextIOWrapper(io.BytesIO(marker+b'\n'), encoding='utf-8')
    if kind == 'active-session-refusal':
        class NoCredentialRead:
            @property
            def buffer(self):
                raise AssertionError('Active-session guard read credential input')
        sys.stdin = NoCredentialRead()
    subprocess.Popen = factory
    caught = None
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                module.main()
            except (OSError, RuntimeError) as error:
                caught = type(error).__name__
    finally:
        subprocess.Popen = actual_popen
        sys.argv, sys.stdin = original_argv, original_stdin
    report = json.loads((directory/'probe/report.json').read_text(encoding='utf-8'))
    if kind in ('normal-wrapper', 'wrapper-timeout'):
        assert caught is None
        if kind == 'normal-wrapper':
            assert report['exit_code'] == 0 and not report['owned_timeout']
        else:
            assert report['owned_timeout']
            descendant = json.loads((directory/'timeout-descendant.json').read_text(encoding='utf-8'))
            handle = K.OpenProcess(0x00100000 | 0x1000, False, descendant['pid'])
            if handle:
                try:
                    assert created(handle) != descendant['creation_filetime'] or K.WaitForSingleObject(handle, 5000) == 0
                finally:
                    K.CloseHandle(handle)
            else:
                assert C.get_last_error() in (87, 1168)
        assert report['pre_credential_job_barrier'] and report['credential_write_phase_started']
        assert report['owned_job']['in_owned_job'] and report['owned_job_closed']
        assert report['credential_redactions'] == 2
        for name in ('stdout.txt','stderr.txt'):
            data = (directory/'probe'/name).read_bytes()
            assert marker not in data and marker.decode().encode('utf-16-le') not in data
    elif kind == 'active-session-refusal':
        assert caught == 'RuntimeError' and report['status'] == 'refused'
        assert report['supervisor_session_before']['connect_state'] == 0
        assert not report['credential_input_read'] and not report['credential_write_phase_started']
        assert not report['owned_child_created'] and not launched
        assert not (directory/'received.json').exists()
    else:
        assert caught and report['status'] == 'failed'
        assert not report['pre_credential_job_barrier'] and not report['credential_write_phase_started']
        assert not (directory/'received.json').exists()
        assert not (directory/'probe/stdout.txt').exists()
        assert len(launched) == (1 if kind == 'assign-refusal' else 0)
        assert all(process.poll() is not None for process in launched)
    return {'case':kind, 'caught':caught, 'launched_children':len(launched),
            'no_rdp_or_real_credential':True, 'report':report}


def validate(out):
    out.mkdir(parents=True, exist_ok=False)
    compiler = Path(r'C:\Program Files\Microsoft Visual Studio\18\Community\VC\Tools\MSVC\14.52.37025\bin\Hostx64\x64\cl.exe')
    vc = compiler.parents[3]
    sdk = Path(r'C:\Program Files (x86)\Windows Kits\10')
    version = '10.0.26100.0'
    env = os.environ.copy()
    env['PATH'] = str(compiler.parent)+os.pathsep+env['PATH']
    env['INCLUDE'] = ';'.join(str(path) for path in (vc/'include', sdk/'Include'/version/'ucrt', sdk/'Include'/version/'shared', sdk/'Include'/version/'um'))
    env['LIB'] = ';'.join(str(path) for path in (vc/'lib/x64', sdk/'Lib'/version/'ucrt/x64', sdk/'Lib'/version/'um/x64'))
    source = Path(__file__).with_name('job-layout.cpp')
    exe = out/'job-layout.exe'
    command = [str(compiler),'/nologo','/W4','/WX','/EHsc','/MT',str(source),
               '/Fo:'+str(out/'job-layout.obj'),'/Fe:'+str(exe),'/link','/INCREMENTAL:NO']
    build = subprocess.run(command, env=env, cwd=out, capture_output=True)
    (out/'build.stdout').write_bytes(build.stdout)
    (out/'build.stderr').write_bytes(build.stderr)
    if build.returncode:
        raise RuntimeError('SDK layout fixture compilation failed; inspect private build log')
    native = json.loads(subprocess.check_output([str(exe)]))
    assert native == layout(), (native,layout())
    rows = [close_case(out, 'CLOSE'), close_case(out, 'ABRUPT')]
    rows += [wrapper_case(out, kind) for kind in ('normal-wrapper','wrapper-timeout','assign-refusal','setup-refusal','active-session-refusal')]
    invalid_job = KillOnCloseJob()
    try:
        try:
            invalid_job.assign(0)
            raise AssertionError('Invalid native process handle unexpectedly accepted')
        except OSError as error:
            assert error.winerror == 6
            rows.append({'case':'native-invalid-handle', 'winerror':error.winerror,
                         'no_process_created':True, 'no_credential_supplied':True})
    finally:
        invalid_job.close()
    result = {'experiment':'E0057', 'passed':True, 'no_rdp_or_real_credentials':True,
              'sdk_layout':native, 'ctypes_layout':layout(),
              'layout_compiler':str(compiler), 'sdk_version':version,
              'layout_exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),
              'cases':rows}
    write(out/'result.json', result)
    print(json.dumps({'passed':True,'sdk_layout':native,'cases':[row['case'] for row in rows]}))


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] in ('leaf','member','supervisor','fake-client','fake-hang-client'):
        worker(sys.argv[1], sys.argv[2])
    else:
        validate(Path(sys.argv[1]).resolve())
