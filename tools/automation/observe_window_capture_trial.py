"""Read-only bounded UI/window sampling of one launcher-owned capture trial.

No input, process writes, debugger, suspension, injection, strings, or payloads.
Candidate engine symbols come from that candidate's own pinned link MAP.
"""
import argparse
import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
import math
from pathlib import Path
import re
import shlex
import struct
import sys
import time


def need(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pinned(runtime, entry):
    actual = runtime.pin(entry['path'])
    need(all(actual[k] == entry[k] for k in ('path', 'bytes', 'sha256')), 'Pinned input changed')
    return actual


def finite(value):
    if isinstance(value, float):
        need(math.isfinite(value), 'Nonfinite numeric sample rejected')
    elif isinstance(value, dict):
        for item in value.values():
            finite(item)
    elif isinstance(value, (tuple, list)):
        for item in value:
            finite(item)


def pe32(path):
    data = Path(path).read_bytes()
    need(data[:2] == b'MZ' and len(data) >= 64, 'PE DOS header')
    p = struct.unpack_from('<I', data, 60)[0]
    need(p+24+96 <= len(data) and data[p:p+4] == b'PE\0\0', 'PE header')
    need(struct.unpack_from('<H', data, p+4)[0] == 332, 'x86 machine')
    optional = p+24
    need(struct.unpack_from('<H', data, optional)[0] == 267, 'PE32 optional header')
    return {'preferred_base': struct.unpack_from('<I', data, optional+28)[0],
            'image_size': struct.unpack_from('<I', data, optional+56)[0]}


def map_symbol(map_path, image, name):
    text = Path(map_path).read_text(errors='replace')
    bases = re.findall(r'Preferred load address is\s+([0-9A-Fa-f]+)', text)
    need(len(bases) == 1 and int(bases[0], 16) == image['preferred_base'], 'MAP/PE preferred base mismatch')
    matches = re.findall(r'^\s*[0-9A-Fa-f]{4}:[0-9A-Fa-f]{8}\s+'
                         + re.escape(name)+r'\s+([0-9A-Fa-f]{8})\s', text, re.M)
    need(len(matches) == 1, 'Required candidate MAP symbol must be unique')
    rva = int(matches[0], 16)-image['preferred_base']
    need(0 <= rva <= image['image_size']-8, 'Candidate MAP RVA outside image')
    return {'rva': rva, 'rva_hex': hex(rva)}


class GUIThreadInfo(C.Structure):
    _fields_ = [('cbSize', W.DWORD), ('flags', W.DWORD),
                ('hwndActive', W.HWND), ('hwndFocus', W.HWND),
                ('hwndCapture', W.HWND), ('hwndMenuOwner', W.HWND),
                ('hwndMoveSize', W.HWND), ('hwndCaret', W.HWND), ('rcCaret', W.RECT)]


def rect(value):
    return [int(value.left), int(value.top), int(value.right), int(value.bottom)]


class WindowsObserver:
    def __init__(self, hwnd, owner):
        self.api = C.WinDLL('user32', use_last_error=True)
        for name, args, rest in [
            ('IsWindow', [W.HWND], W.BOOL),
            ('GetWindowThreadProcessId', [W.HWND, C.POINTER(W.DWORD)], W.DWORD),
            ('GetGUIThreadInfo', [W.DWORD, C.POINTER(GUIThreadInfo)], W.BOOL),
            ('GetClipCursor', [C.POINTER(W.RECT)], W.BOOL),
            ('GetClientRect', [W.HWND, C.POINTER(W.RECT)], W.BOOL),
            ('ClientToScreen', [W.HWND, C.POINTER(W.POINT)], W.BOOL),
            ('GetForegroundWindow', [], W.HWND),
            ('GetCursorPos', [C.POINTER(W.POINT)], W.BOOL),
            ('IsIconic', [W.HWND], W.BOOL)]:
            f = getattr(self.api, name)
            f.argtypes, f.restype = args, rest
        self.hwnd, self.owner = hwnd, owner
        self.thread = self.bind()

    def bind(self):
        need(self.api.IsWindow(self.hwnd), 'Target HWND no longer exists')
        pid = W.DWORD()
        thread = int(self.api.GetWindowThreadProcessId(self.hwnd, C.byref(pid)))
        need(thread != 0 and pid.value == self.owner['pid'], 'Actual target HWND belongs to another process')
        return thread

    def sample(self):
        need(self.bind() == self.thread, 'Actual target HWND owner/thread changed')
        info = GUIThreadInfo()
        info.cbSize = C.sizeof(info)
        need(self.api.GetGUIThreadInfo(self.thread, C.byref(info)), 'GetGUIThreadInfo failed')
        clip, client = W.RECT(), W.RECT()
        cursor = W.POINT()
        need(self.api.GetClipCursor(C.byref(clip)), 'GetClipCursor failed')
        need(self.api.GetClientRect(self.hwnd, C.byref(client)), 'GetClientRect failed')
        first, last = W.POINT(client.left, client.top), W.POINT(client.right, client.bottom)
        need(self.api.ClientToScreen(self.hwnd, C.byref(first)), 'ClientToScreen origin failed')
        need(self.api.ClientToScreen(self.hwnd, C.byref(last)), 'ClientToScreen extent failed')
        need(self.api.GetCursorPos(C.byref(cursor)), 'GetCursorPos failed')
        screen = [first.x, first.y, last.x, last.y]
        foreground = int(self.api.GetForegroundWindow() or 0)
        capture = int(info.hwndCapture or 0)
        need(self.bind() == self.thread, 'Actual target HWND changed during read')
        return {'hwnd': self.hwnd, 'pid': self.owner['pid'], 'thread_id': self.thread,
                'gui_flags': int(info.flags), 'thread_active_hwnd': int(info.hwndActive or 0),
                'thread_focus_hwnd': int(info.hwndFocus or 0), 'capture_hwnd': capture,
                'capture_matches_target': capture == self.hwnd, 'clip_rect_screen': rect(clip),
                'client_rect_local': rect(client), 'client_rect_screen': screen,
                'clip_matches_client': rect(clip) == screen,
                'foreground_hwnd': foreground, 'foreground_matches_target': foreground == self.hwnd,
                'cursor_screen': [int(cursor.x), int(cursor.y)],
                'target_minimized': bool(self.api.IsIconic(self.hwnd)),
                'atomic_snapshot_claim': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('server-repo', 'manifest', 'report', 'out'):
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--hwnd', type=lambda value: int(value, 0), required=True)
    parser.add_argument('--seconds', type=int, default=60)
    parser.add_argument('--interval-ms', type=int, default=100)
    args = parser.parse_args()
    need(1 <= args.seconds <= 120 and 20 <= args.interval_ms <= 1000, 'Bounded sampling interval')
    need(args.hwnd > 0 and not args.out.exists(), 'Positive actual HWND and fresh output required')
    server = args.server_repo.resolve()
    sys.path.insert(0, str(server/'tools/automation'))
    import native_campaign_runtime as runtime
    import sample_native_ui_state as baseline

    manifest = load(args.manifest)
    worktree = Path(__file__).resolve().parents[2]
    need(Path(manifest['worktree']).resolve() == worktree, 'Candidate must belong to this isolated worktree')
    need(manifest['base_head'] == 'ae049ddaeda25079b37085de655cd2eaf5af64fd', 'Agreed candidate base')
    need(manifest['base_src_tree'] == '0fe962e5eb7495f8727f177ddc42b0a228895658', 'Accepted source base')
    need(manifest['compile_macro'] == 'CODPORT_TEST_MOUSE_CAPTURE'
         and manifest['existing_inputs_unchanged'] is True, 'Authorized isolated capture candidate')
    pins = {key: pinned(runtime, manifest[key]) for key in ('candidate', 'changed_source', 'map', 'source_patch')}
    need(Path(pins['candidate']['path']).is_relative_to(worktree/'build/native-campaign-runtime'), 'Private candidate only')
    need(Path(pins['changed_source']['path']) == worktree/'src/win32/win_input.c', 'Expected changed source')
    response_pin = pinned(runtime, manifest['link_response'])
    need(manifest['link_returncode'] == 0, 'Candidate/MAP direct link must have succeeded')
    command = manifest['link_command']
    need(len(command) == 2 and Path(command[0]).name.casefold() == 'link.exe'
         and Path(command[0]).is_absolute() and command[1] == '@'+response_pin['path'],
         'Candidate/MAP must share one pinned LINK response invocation')
    response_bytes = Path(response_pin['path']).read_bytes()
    response_text = response_bytes.decode('utf-16') if response_bytes[:2] in (b'\xff\xfe', b'\xfe\xff') else response_bytes.decode('utf-8-sig')
    response_args = [token.strip('"') for token in shlex.split(response_text, posix=False)]
    for switch, entry in (('/OUT:', pins['candidate']), ('/MAP:', pins['map'])):
        values = [token[len(switch):].strip('"') for token in response_args
                  if token.upper().startswith(switch)]
        need(len(values) == 1 and Path(values[0]).resolve() == Path(entry['path']).resolve(),
             'Candidate/MAP output not qualified by the same LINK invocation')
    image = pe32(pins['candidate']['path'])
    cls = map_symbol(pins['map']['path'], image, '_cls')

    symbols_path = server/'build/native-campaign-runtime/e0059-symbols/proven-rvas.json'
    need(digest(symbols_path) == '57b79f8649df304f9c638d83a92ad9057615d39248e12594e9b953205ad3f147', 'Preserved baseline symbol receipt')
    symbols = load(symbols_path)
    need(digest(symbols['mapping_proof']) == symbols['mapping_proof_sha256'], 'Accepted UI mapping proof hash')
    proof = load(symbols['mapping_proof'])
    need(proof['passed'] and proof['modules']['ui']['inputs_unchanged']
         and proof['modules']['ui']['comparison']['passed']
         and proof['modules']['ui']['comparison']['unexplained_difference_count'] == 0, 'Accepted UI mapping proof')
    need(digest(symbols['modules']['ui']['map']) == symbols['modules']['ui']['map_sha256'], 'Accepted UI MAP hash')
    layout_path = server/'build/native-campaign-runtime/e0059-layout/layout.json'
    need(digest(layout_path) == '26ea65d8b589242177bfe7d8e0f0d6318c1a27e3e5bb1ffa8ce0cbcecf71748f', 'Actual accepted x86 header layouts')
    layout = load(layout_path)
    need(layout['pointer_bytes'] == 4 and layout['client']['offsetof']['clientStatic_t.keyCatchers'] == 4, 'x86 scalar layout')
    spec = {'wolf': {'accepted_path': pins['candidate']['path'], 'accepted_sha256': pins['candidate']['sha256'],
                     'symbols': {'_cls': cls}}, 'ui': symbols['modules']['ui']}

    report = load(args.report)
    need(report['case'] == 'port' and report['diagnostic_engine']['production_acceptance'] is False,
         'Explicit diagnostic port launcher report')
    need(report['diagnostic_engine']['manifest']['sha256'] == digest(args.manifest), 'Launcher candidate manifest binding')
    need(report['diagnostic_engine']['derivation']['candidate']['sha256'] == pins['candidate']['sha256'],
         'Launcher candidate image binding')
    owner = report['owner']
    need(runtime.pin(owner['image'])['sha256'] == pins['candidate']['sha256'], 'Owned process image pin')
    reader = baseline.Reader(owner)
    records = []
    output = {'schema': 1, 'read_only': True, 'process_writes': False, 'input_events_sent': False,
              'debug_attach': False, 'strings_or_payloads_exported': False, 'atomic_snapshot_claim': False,
              'owner': owner, 'target_hwnd': args.hwnd, 'manifest': runtime.pin(args.manifest),
              'candidate': pins['candidate'], 'candidate_map': pins['map'], 'candidate_cls': cls,
              'candidate_link_response': response_pin, 'candidate_link_command': command,
              'ui_symbols_sha256': digest(symbols_path), 'layout_sha256': digest(layout_path),
              'records': records, 'completed': False}
    started = time.monotonic()
    error = None
    first_write = True

    def save():
        nonlocal first_write
        finite(output)
        encoded = json.dumps(output, indent=2, allow_nan=False)+'\n'
        with args.out.open('x' if first_write else 'w', encoding='utf-8') as stream:
            stream.write(encoded)
        first_write = False

    try:
        windows = WindowsObserver(args.hwnd, owner)
        modules = reader.modules(spec)
        need(set(modules) == {'wolf', 'ui'}, 'Qualified candidate and accepted UI must be loaded')
        need(modules['wolf']['image_bytes'] == image['image_size'], 'Candidate loaded image size')
        output['loaded_modules'] = modules
        output['target_thread_id'] = windows.thread
        save()
        while time.monotonic()-started < args.seconds:
            need(runtime.process_identity(reader.api, reader.handle, owner['pid']) == owner, 'Owned process changed')
            record = {'t_seconds': time.monotonic()-started,
                      'ui': baseline.sample(reader, modules, spec, layout), 'window': windows.sample()}
            finite(record)
            records.append(record)
            output['wall_seconds'] = time.monotonic()-started
            save()
            time.sleep(args.interval_ms/1000)
        output['completed'] = True
    except Exception as exc:
        error = exc
        output['error_type'] = type(exc).__name__
        # A fixed local message only: no memory contents or arbitrary exception payload.
        output['error'] = 'Observer stopped; invalid/read-failed sample was not appended.'
    finally:
        reader.close()
        output['wall_seconds'] = time.monotonic()-started
        save()
    print(json.dumps({'samples': len(records), 'completed': output['completed'], 'read_only': True}))
    if error is not None:
        raise error


if __name__ == '__main__':
    main()
