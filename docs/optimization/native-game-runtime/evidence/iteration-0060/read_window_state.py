"""One query-only window snapshot, bound to a private launcher's exact owner.

Original and port are supported. No process memory reads, inputs, debugger,
window text, screenshots, authentication, process launch, or session changes.
"""
import argparse
import ctypes as C
from ctypes import wintypes as W
import hashlib
import importlib.util
import json
from pathlib import Path
import time

REPO = Path(__file__).resolve().parents[3]
PRIVATE = REPO/'build/native-campaign-runtime'
OBSERVER = REPO.parent/'CODPORT-SP-window-capture-test/tools/automation/observe_window_capture_trial.py'
OBSERVER_SHA256 = 'bccb54f11e7a5854c834279fb68281826ba6b1ed7de34115581e58afb92d7037'


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pin(path):
    path = Path(path).resolve(strict=True)
    return {'path': str(path), 'bytes': path.stat().st_size,
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def actual_identity(api, handle, pid):
    times = [W.FILETIME() for _ in range(4)]
    need(api.GetProcessTimes(handle, *(C.byref(value) for value in times)), 'Owned creation identity query failed')
    image = C.create_unicode_buffer(32768)
    length = W.DWORD(len(image))
    need(api.QueryFullProcessImageNameW(handle, 0, image, C.byref(length)), 'Owned image identity query failed')
    return {'pid': pid, 'creation_filetime': (times[0].dwHighDateTime << 32)|times[0].dwLowDateTime,
            'image': str(Path(image.value).resolve())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--hwnd', type=lambda value: int(value, 0), required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    report_path, out = args.report.resolve(strict=True), args.out.resolve()
    need(report_path.is_relative_to(PRIVATE) and report_path.name == 'report.json', 'Private launcher report required')
    need(out.is_relative_to(PRIVATE/'e0062') and not out.exists(), 'Fresh E0062 metadata output required')
    need(args.hwnd > 0, 'Actual observed target HWND required')
    report_bytes = report_path.read_bytes()
    report = json.loads(report_bytes.decode('utf-8-sig'))
    report_pin = {'path': str(report_path), 'bytes': len(report_bytes),
                  'sha256': hashlib.sha256(report_bytes).hexdigest()}
    need(report['case'] in ('original', 'port') and report.get('status') == 'running', 'Running original/port launcher report required')
    owner = report['owner']
    need(type(owner['pid']) is int and owner['pid'] > 0 and type(owner['creation_filetime']) is int,
         'Exact launcher-owned PID and creation identity required')
    expected_name = 'CoDSP.exe' if report['case'] == 'original' else 'WolfSP.exe'
    image = Path(owner['image']).resolve(strict=True)
    need(image.name.casefold() == expected_name.casefold(), 'Case/image name mismatch')
    need(image == Path(report['command'][0]).resolve() and image.parent == Path(report['cwd']).resolve()
         and image.parent == report_path.parent/'runtime', 'Actual private runtime image binding')
    copies = [row for row in report['runtime_copies'] if Path(row['path']).resolve() == image]
    sources = [row for row in report['staging_inputs'] if row['name'].casefold() == expected_name.casefold()]
    need(len(copies) == 1 and len(sources) == 1, 'Unique source/runtime engine receipts required')
    actual_image = pin(image)
    need(all(actual_image[key] == copies[0][key] for key in ('path', 'bytes', 'sha256')),
         'Actual private engine file changed')
    need(all(actual_image[key] == sources[0][key] for key in ('bytes', 'sha256')),
         'Runtime copy does not match staged original/candidate engine')
    observer_pin = pin(OBSERVER)
    need(observer_pin['sha256'] == OBSERVER_SHA256, 'Qualified query-only observer source changed')
    spec = importlib.util.spec_from_file_location('qualified_capture_window_queries', OBSERVER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    api = C.WinDLL('kernel32', use_last_error=True)
    for name, arguments, result in [
        ('OpenProcess', [W.DWORD, W.BOOL, W.DWORD], W.HANDLE),
        ('CloseHandle', [W.HANDLE], W.BOOL),
        ('GetProcessTimes', [W.HANDLE]+[C.POINTER(W.FILETIME)]*4, W.BOOL),
        ('QueryFullProcessImageNameW', [W.HANDLE, W.DWORD, W.LPWSTR, C.POINTER(W.DWORD)], W.BOOL)]:
        function = getattr(api, name)
        function.argtypes, function.restype = arguments, result
    # Query-limited information only: PROCESS_VM_READ is deliberately absent.
    handle = api.OpenProcess(0x1000, False, owner['pid'])
    if not handle:
        raise C.WinError(C.get_last_error())
    started = time.monotonic()
    try:
        need(actual_identity(api, handle, owner['pid']) == owner, 'Launcher-owned process identity mismatch')
        observer = module.WindowsObserver(args.hwnd, owner)
        window = observer.sample()
        need(actual_identity(api, handle, owner['pid']) == owner, 'Owned process changed during window query')
        need(pin(image) == actual_image, 'Actual engine image changed during window query')
        output = {'schema': 1, 'experiment': 'E0062', 'case': report['case'],
                  'launcher_report': report_pin, 'owner': owner, 'actual_image': actual_image,
                  'observer_source': observer_pin, 'helper_source': pin(__file__),
                  'window': window, 'query_wall_seconds': time.monotonic()-started,
                  'read_only': True, 'process_open_rights': 0x1000, 'process_memory_read': False,
                  'process_writes': False, 'input_sent': False, 'debug_attach': False,
                  'window_text_read': False, 'strings_or_payloads_exported': False,
                  'atomic_snapshot_claim': False}
        module.finite(output)
        encoded = json.dumps(output, indent=2, allow_nan=False)+'\n'
        with out.open('x', encoding='utf-8') as stream:
            stream.write(encoded)
    finally:
        api.CloseHandle(handle)
    print(json.dumps({'case': report['case'], 'target_hwnd': args.hwnd,
                      'out': str(out), 'process_memory_read': False, 'read_only': True}))


if __name__ == '__main__':
    main()
