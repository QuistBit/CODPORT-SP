"""Plan and supervise bounded original/port software-GL campaign processes.

No input injection or screenshot implementation is provided here: use the
computer-use skill for observed Windows input/capture. Retail uses real private
copies, not links, and never uses the original installation as working directory.
The private layout is not a security sandbox or a retail filesystem proof.
All game payloads and raw logs stay in the local ignored build directory.
"""
import argparse
import ctypes
from ctypes import wintypes
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import queue
import re
import shutil
import struct
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools/tests'))
from run_native_game_runtime import MemoryCounters, windows_api


def need(condition, message):
    if not condition:
        raise ValueError(message)


def extended_deadline(deadline, elapsed, command):
    """Explicit supervisor extension; never shorten or disable the watchdog."""
    parts = command.split()
    if len(parts) != 2 or parts[0] != 'extend':
        return None
    try:
        seconds = int(parts[1])
        result = float(max(deadline, elapsed)) + seconds
    except (ValueError, OverflowError):
        return None
    if seconds <= 0 or not math.isfinite(result):
        return None
    return result


def pin(path):
    path = Path(path).resolve()
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return {'path': str(path), 'bytes': path.stat().st_size, 'sha256': digest}


TEST_MOUSE_CONTROLS = (    '// Optional all-map actuator profile; original default.cfg remains unchanged.\n'
    '// Wheel ON/OFF is latched command state, not a physical held key.\n'
    '// Always send OFF and verify a stationary view before focus loss.\n'
    'set codport_test_scores_on "+scores; set codport_test_scores vstr codport_test_scores_off"\n'
    'set codport_test_scores_off "-scores; set codport_test_scores vstr codport_test_scores_on"\n'
    'set codport_test_scores "vstr codport_test_scores_on"\n'
    'bind MOUSE2 "vstr codport_test_scores"\n'
    'bind MOUSE3 "viewpos"\n'
    'bind MWHEELUP "echo CODPORT_TEST_FORWARD_ON; +forward"\n'
    'bind MWHEELDOWN "echo CODPORT_TEST_FORWARD_OFF; -forward"\n'
    'echo CODPORT_TEST_CONTROLS_READY\n'
)


TEST_MOUSE_STANCE_CONTROLS = TEST_MOUSE_CONTROLS + (
    'set codport_test_stance_crouch "echo CODPORT_TEST_STANCE_CROUCH; gocrouch; set codport_test_stance vstr codport_test_stance_prone"\n'
    'set codport_test_stance_prone "echo CODPORT_TEST_STANCE_PRONE; goprone; set codport_test_stance vstr codport_test_stance_crouch"\n'
    'set codport_test_stance "vstr codport_test_stance_crouch"\n'
    'bind MOUSE2 "vstr codport_test_stance"\n'
    'bind MOUSE1 "+gostand"\n'
)


TEST_MOUSE_STANCE_TRACE_CONTROLS = TEST_MOUSE_STANCE_CONTROLS + (
    'set cp_trace_on "viewpos; r241_trace start; set cp_trace_cmd vstr cp_trace_off"\n'
    'set cp_trace_off "viewpos; r241_trace stop; set cp_trace_cmd vstr cp_trace_on"\n'
    'set cp_trace_cmd "vstr cp_trace_on"\n'
    'bind MOUSE3 "vstr cp_trace_cmd"\n'
)


def mouse_controls_profile(preset='basic'):
    need(type(preset) is str and preset in ('basic', 'stance', 'stance-trace'), 'Fixed test mouse preset required')
    content = {'basic': TEST_MOUSE_CONTROLS, 'stance': TEST_MOUSE_STANCE_CONTROLS,
               'stance-trace': TEST_MOUSE_STANCE_TRACE_CONTROLS}[preset]
    data = content.encode('ascii')
    profile = {'name': 'codport_test_controls.cfg', 'content': content,
            'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(),
            'scope': 'Explicit optional all-map controls-only test; normal bind/vstr/forward/scores/viewpos. No mission, original CFG or GSC changes.',
            'latched_forward_requires_explicit_off': True,
            'physical_hold_or_focus_loss_release_claim': False}
    if preset != 'basic':
        profile.update(preset=preset, scope='Explicit optional all-map controls-only test; normal bind/vstr/forward/viewpos, stance cycle and single +gostand binding. No mission, original CFG or GSC changes.')
    if preset == 'stance-trace':
        profile['scope'] += ' Port-only existing r241_trace start/stop; predicted and snapshot flags witness, not authoritative server state.'
    return profile


def load(path):
    return json.loads(Path(path).read_bytes())


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def pe32(path):
    data = Path(path).read_bytes()
    need(len(data) >= 64 and data[:2] == b'MZ', 'PE DOS header')
    offset = struct.unpack_from('<I', data, 60)[0]
    need(offset+26 <= len(data) and data[offset:offset+4] == b'PE\0\0'
         and struct.unpack_from('<H', data, offset+4)[0] == 332
         and struct.unpack_from('<H', data, offset+24)[0] == 267, 'Windows x86 PE32 input')


def steam_client_pe(path):
    """The running Steam client can be x86 or x64; its game bridge must be x86."""
    data = Path(path).read_bytes()
    need(len(data) >= 64 and data[:2] == b'MZ', 'Steam client PE DOS header')
    offset = struct.unpack_from('<I', data, 60)[0]
    need(offset+26 <= len(data) and data[offset:offset+4] == b'PE\0\0', 'Steam client PE header')
    machine = struct.unpack_from('<H', data, offset+4)[0]
    magic = struct.unpack_from('<H', data, offset+24)[0]
    need((machine, magic) in ((332, 267), (34404, 523)), 'Steam client x86/x64 PE input')
    return {'machine': machine, 'optional_magic': magic}


class Module(ctypes.Structure):
    _fields_ = [('size', wintypes.DWORD), ('module_id', wintypes.DWORD),
                ('pid', wintypes.DWORD), ('global_usage', wintypes.DWORD),
                ('process_usage', wintypes.DWORD), ('base', ctypes.POINTER(ctypes.c_byte)),
                ('base_size', wintypes.DWORD), ('handle', wintypes.HMODULE),
                ('name', wintypes.WCHAR*256), ('path', wintypes.WCHAR*260)]


def loaded_modules(kernel, pid, extra_names=()):
    kernel.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
    kernel.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    kernel.Module32FirstW.argtypes = [wintypes.HANDLE, ctypes.POINTER(Module)]
    kernel.Module32FirstW.restype = wintypes.BOOL
    kernel.Module32NextW.argtypes = kernel.Module32FirstW.argtypes
    kernel.Module32NextW.restype = wintypes.BOOL
    snapshot = kernel.CreateToolhelp32Snapshot(8 | 16, pid)
    if snapshot == ctypes.c_void_p(-1).value:
        return {'error': ctypes.get_last_error(), 'modules': []}
    found = []
    extra_names = {name.casefold() for name in extra_names}
    try:
        entry = Module()
        entry.size = ctypes.sizeof(entry)
        valid = kernel.Module32FirstW(snapshot, ctypes.byref(entry))
        while valid:
            name = entry.name.casefold()
            if (any(part in name for part in ('opengl', 'glu32', 'gallium', 'glapi', 'llvm'))
                    or name in extra_names
                    or name in ('qagamex86.dll', 'gamex86.dll', 'cgamex86.dll', 'uix86.dll',
                                'steam.dll', 'steamclient.dll', 'steamclient64.dll', 'steam_api.dll')):
                found.append({**pin(entry.path), 'module': entry.name})
            valid = kernel.Module32NextW(snapshot, ctypes.byref(entry))
    finally:
        kernel.CloseHandle(snapshot)
    return {'modules': found}


def gl_facts(profile):
    facts = []
    for path in (profile/'main').glob('*.log'):
        data = path.read_bytes()
        for tag in ('GL_VENDOR', 'GL_RENDERER', 'GL_VERSION'):
            facts.extend(match.decode('ascii', 'replace')[:512] for match in
                         re.findall(rb'^'+tag.encode()+rb'[^\r\n]*', data, re.M))
    return list(dict.fromkeys(facts))


def process_identity(kernel, handle, pid):
    created, exited, system, user = (wintypes.FILETIME() for _ in range(4))
    need(kernel.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited),
                                ctypes.byref(system), ctypes.byref(user)), 'Owned creation identity')
    kernel.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD,
                                               wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
    kernel.QueryFullProcessImageNameW.restype = wintypes.BOOL
    image = ctypes.create_unicode_buffer(32768)
    length = wintypes.DWORD(len(image))
    need(kernel.QueryFullProcessImageNameW(handle, 0, image, ctypes.byref(length)),
         'Owned image identity')
    return {'pid': pid, 'creation_filetime': (created.dwHighDateTime << 32) | created.dwLowDateTime,
            'image': str(Path(image.value).resolve())}


def wait_owned(child, debug=None, timeout=10):
    """Keep the creating debugger thread pumping until its child is reaped."""
    if debug is None:
        return child.wait(timeout=timeout)
    deadline = time.monotonic()+timeout
    while child.poll() is None:
        if time.monotonic() >= deadline:
            raise subprocess.TimeoutExpired(child.args, timeout)
        debug.pump(timeout_ms=25)
    # EXIT_PROCESS can still be queued when the retained process handle signals.
    debug.pump(timeout_ms=0)
    return child.wait(timeout=0)


def stop_owned(kernel, handle, child, owner, debug=None):
    """Use the Popen-owned process handle, after checking identity again."""
    if child.poll() is None:
        need(process_identity(kernel, handle, child.pid) == owner,
             'Refuse termination after owned identity mismatch')
        child.terminate()
    return wait_owned(child, debug, timeout=10)


def child_environment(plan):
    """Select child-only Steam discovery and actual software driver.

    The unmodified inherited environment is never serialized. No app ID,
    account state, Steam binaries or global environment are changed here.
    """
    selected = plan.get('steam_environment')
    mesa = plan.get('mesa_environment')
    if selected is None and mesa is None:
        return None
    environment = os.environ.copy()
    if selected is not None:
        need(plan['case'] == 'original', 'Steam PATH is original-only')
        environment['PATH'] = selected['path_prefix']+os.pathsep+environment.get('PATH', '')
    if mesa is not None:
        need(mesa['gallium_driver'] == 'llvmpipe', 'Select actual CPU driver')
        environment['GALLIUM_DRIVER'] = 'llvmpipe'
        year = mesa.get('extension_max_year')
        if year is not None:
            need(type(year) is int and 2000 <= year <= 2026,
                 'Explicit Mesa extension report year must be 2000..2026')
            environment['MESA_EXTENSION_MAX_YEAR'] = str(year)
    return environment


def mesa_selection(manifest_path):
    """Admit pinned PE32 package DLLs for a fresh app-local runtime only."""
    path = manifest_path.resolve(strict=True)
    need(path.is_relative_to(ROOT/'build/native-campaign-runtime/dependencies'),
         'Mesa manifest must be in private dependency cache')
    manifest = load(path)
    need(manifest.get('schema') == 1 and manifest.get('status') == 'verified'
         and manifest.get('kind') == 'mesa-wgl-x86', 'Verified x86 Mesa WGL manifest')
    files = manifest.get('files')
    need(isinstance(files, list) and 2 <= len(files) <= 64, 'Bounded pinned Mesa DLL list')
    names = set()
    selected = []
    for row in files:
        name = row.get('name', '')
        need(re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*\.dll', name, re.I) is not None,
             'Mesa package destination must be one DLL basename')
        need(name.casefold() not in names, 'Unique Mesa DLL basenames')
        names.add(name.casefold())
        source = Path(row['path']).resolve(strict=True)
        need(source.is_relative_to(path.parent), 'Mesa DLL source remains in selected private package')
        need(pin(source) == {key: row[key] for key in ('path', 'bytes', 'sha256')},
             'Exact selected Mesa DLL')
        pe32(source)
        selected.append({**pin(source), 'name': name})
    need({'opengl32.dll', 'libgallium_wgl.dll'} <= names, 'Mesa WGL loader and megadriver required')
    need(not any(os.environ.get(key) for key in ('MESA_GL_VERSION_OVERRIDE',
             'MESA_GLSL_VERSION_OVERRIDE', 'MESA_EXTENSION_OVERRIDE',
             'MESA_EXTENSION_MAX_YEAR', 'MESA_NO_ERROR')),
         'No inherited GL/GLSL/extension caps or disabled error checks for Mesa trial')
    return {'manifest': pin(path), 'files': selected, 'gallium_driver': 'llvmpipe',
            'scope': 'Pinned app-local PE32 copies and child GALLIUM_DRIVER only; no system driver, registry or feature override.'}


def finish_report(kernel, handle, child, owner, report, plan, copied, profile, out, debug=None):
    """Reap through the retained Popen handle even if a diagnostic query fails.

    A query-handle error must not bypass termination, CloseHandle or the final
    receipt. The fallback never resolves or opens another process by PID.
    """
    cleanup_errors = []
    try:
        if (debug is None and plan.get('debug_capture_plan')
                and child is not None and child.poll() is None):
            try:
                from native_campaign_debug import emergency_reap_owned
                report['debug_constructor_cleanup'] = emergency_reap_owned(child, timeout_seconds=10)
            except BaseException as error:
                cleanup_errors.append({'stage': 'debug_constructor_emergency_cleanup',
                                       'error': type(error).__name__+': '+str(error)})
        if child is not None and child.poll() is None:
            try:
                need(handle is not None and owner is not None, 'Owned query identity unavailable')
                stop_owned(kernel, handle, child, owner, debug)
            except BaseException as error:
                cleanup_errors.append({'stage': 'identity_checked_stop',
                                       'error': type(error).__name__+': '+str(error)})
                try:
                    # Popen retains the original native handle. A failed image
                    # or FILETIME query cannot redirect this to a reused PID.
                    if child.poll() is None:
                        child.terminate()
                    wait_owned(child, debug, timeout=10)
                except BaseException as fallback_error:
                    cleanup_errors.append({'stage': 'retained_handle_stop',
                                           'error': type(fallback_error).__name__+': '+str(fallback_error)})
        if child is not None:
            try:
                wait_owned(child, debug, timeout=10)
            except BaseException as error:
                cleanup_errors.append({'stage': 'final_wait',
                                       'error': type(error).__name__+': '+str(error)})
    finally:
        try:
            if debug is not None:
                try:
                    report['debug_capture'] = debug.snapshot()
                    debug.close()
                    report['debug_capture'] = debug.snapshot()
                    captured = report['debug_capture'].get('second_chance', [])
                    report['debug_capture_outcome'] = (
                        'no_second_chance_observed' if not captured else
                        'second_chance_dump_and_context_captured' if all(
                            row.get('private_dump', {}).get('writer_succeeded')
                            and row.get('dump_exception_context_validated') for row in captured) else
                        'second_chance_capture_incomplete')
                    if report['debug_capture_outcome'] == 'second_chance_capture_incomplete':
                        cleanup_errors.append({'stage': 'second_chance_capture',
                                               'error': 'Private dump or its exception/context validation incomplete'})
                except BaseException as error:
                    cleanup_errors.append({'stage': 'debug_session_close',
                                           'error': type(error).__name__+': '+str(error)})
            if handle and not kernel.CloseHandle(handle):
                cleanup_errors.append({'stage': 'query_handle_close',
                                       'error': 'CloseHandle returned false'})
        except BaseException as error:
            cleanup_errors.append({'stage': 'query_handle_close',
                                   'error': type(error).__name__+': '+str(error)})
        finally:
            try:
                report['owned_child_reaped'] = child is not None and child.poll() is not None
            except BaseException as error:
                report['owned_child_reaped'] = False
                cleanup_errors.append({'stage': 'final_child_state',
                                       'error': type(error).__name__+': '+str(error)})
            if cleanup_errors:
                report['cleanup_error'] = cleanup_errors
                report['status'] = 'failed'
            if child is not None and not report['owned_child_reaped']:
                report['status'] = 'failed'
            try:
                report['original_archives_after'] = [pin(row['path']) for row in plan['original_archives']]
                report['original_assets_unchanged'] = report['original_archives_after'] == plan['original_archives']
                report['original_runtime_after'] = [pin(row['path']) for row in plan['original_runtime_inputs']]
                report['original_runtime_unchanged'] = report['original_runtime_after'] == [
                    {key: row[key] for key in ('path', 'bytes', 'sha256')}
                    for row in plan['original_runtime_inputs']]
                report['runtime_unchanged'] = [pin(row['path']) for row in copied] == copied
                selected = plan.get('steam_environment')
                report['steam_inputs_after'] = ([pin(row['path']) for row in selected['inputs']]
                                                if selected else [])
                report['steam_inputs_unchanged'] = (report['steam_inputs_after'] == selected['inputs']
                                                    if selected else True)
                mesa = plan.get('mesa_environment')
                report['mesa_inputs_after'] = ([pin(row['path']) for row in mesa['files']]
                                               if mesa else [])
                report['mesa_inputs_unchanged'] = (report['mesa_inputs_after'] == [
                    {key: row[key] for key in ('path', 'bytes', 'sha256')}
                    for row in mesa['files']] if mesa else True)
                report['private_raw_logs'] = [pin(path) for path in sorted(out.rglob('*.log'))]
                report['private_configs_after'] = [pin(path) for path in sorted(profile.rglob('*.cfg'))]
            except BaseException as error:
                report['status'] = 'failed'
                report['final_verification_error'] = type(error).__name__+': '+str(error)
            finally:
                save(out/'report.json', report)


def make_plan(args):
    need(os.name == 'nt', 'This launcher requires Windows')
    need(re.fullmatch(r'E[0-9]{4}', args.experiment) is not None, 'Canonical experiment identifier')
    need(args.seconds > 0 and args.seconds <= sys.float_info.max,
         'Deadline must be a positive finite number of seconds')
    need(re.fullmatch(r'[a-z0-9_]+', args.map) is not None, 'Canonical map identifier')
    extension_year = getattr(args, 'mesa_extension_max_year', None)
    if extension_year is not None:
        need(type(extension_year) is int and 2000 <= extension_year <= 2026,
             'Explicit Mesa extension report year must be 2000..2026')
        need(args.mesa_manifest is not None, '--mesa-extension-max-year requires --mesa-manifest')
    out = args.out.resolve()
    need(out.is_relative_to(ROOT/'build/native-campaign-runtime') and not out.exists(),
         'Fresh output must be under build/native-campaign-runtime; original install is never output')
    need(git('branch', '--show-current') == 'optimization/native-game-runtime', 'Owned server branch')
    need(not git('diff', '--name-only', 'HEAD', '--', 'src')
         and not git('ls-files', '--others', '--exclude-standard', '--', 'src'),
         'No uncommitted production source')
    debug_capture = None
    if getattr(args, 'capture_crash', False):
        need(ctypes.sizeof(ctypes.c_void_p) == 8, 'Crash capture requires 64-bit Windows supervisor')
        debug_module = Path(__file__).with_name('native_campaign_debug.py')
        need(debug_module.is_file(), 'Owned crash capture module available')
        debug_capture = {'enabled': True, 'module': pin(debug_module),
                         'creation_flags': 2, 'mode': 'DEBUG_ONLY_THIS_PROCESS',
                         'scope': 'Only the process created by this supervisor. Second-chance exception metadata and private dump; no attach, binary or registry changes.',
                         'limitation': 'Debug creation changes process debugger state and event timing; compare with the non-debug baseline separately. Raw dump and memory payloads stay private.'}
    build = load(args.build_manifest)
    need(build['status'] == 'passed' and len(build['binaries']) == 4
         and build['production_src_tree'] == git('rev-parse', 'HEAD:src'),
         'Build source must match current production source tree')
    expected_names = {'WolfSP.exe', 'qagamex86.dll', 'cgamex86.dll', 'uix86.dll'}
    need({row['name'] for row in build['binaries']} == expected_names, 'Current port four-module ABI')
    for row in build['binaries']:
        need(pin(row['path']) == {key: row[key] for key in ('path', 'bytes', 'sha256')},
             'Exact pinned build module')
        pe32(row['path'])
    accepted = load(args.assets_manifest)
    originals = accepted['original_archives_after']
    need(accepted['original_assets_unchanged'] and len(originals) == 16, 'Accepted sixteen PK3 inputs')
    install = Path(originals[0]['path']).resolve().parent.parent
    need(all(Path(row['path']).resolve().parent == install/'Main' for row in originals),
         'One exact original archive directory')
    need(len({row['path'] for row in originals}) == 16, 'Unique original archive inputs')
    steam_environment = None
    if args.steam_dir is not None:
        need(args.case == 'original', '--steam-dir is original-only')
        steam_dir = args.steam_dir.resolve(strict=True)
        need(steam_dir.is_dir() and os.pathsep not in str(steam_dir), 'One actual Steam directory')
        steam_inputs = [pin(steam_dir/name) for name in ('Steam.exe', 'Steam.dll')]
        client_pe = steam_client_pe(steam_inputs[0]['path'])
        pe32(steam_inputs[1]['path'])
        steam_environment = {'directory': str(steam_dir), 'path_prefix': str(steam_dir),
                             'inputs': steam_inputs, 'client_PE': client_pe,
                             'bridge_PE': {'machine': 332, 'optional_magic': 267},
                             'scope': 'Only child PATH prefix; no global environment or Steam account/app state changes.'}
    original_names = ('CoDSP.exe', 'gamex86.dll', 'cgamex86.dll', 'uix86.dll',
                      'mss32.dll', 'EaxMan.dll', 'validatekey.dll', 'cod.bmp', 'localization.txt')
    original_inputs = [{**pin(install/name), 'name': name} for name in original_names]
    original_inputs.extend({**pin(path), 'name': path.relative_to(install).as_posix()}
                           for path in sorted((install/'miles').rglob('*')) if path.is_file())
    for name in original_names[:4]:
        pe32(install/name)
    runtime = out/'runtime'
    profile = out/'profile' if args.case == 'port' else runtime
    mesa_environment = mesa_selection(args.mesa_manifest) if args.mesa_manifest is not None else None
    if mesa_environment is not None and extension_year is not None:
        mesa_environment['extension_max_year'] = extension_year
        mesa_environment['scope'] = ('Pinned app-local PE32 copies, child llvmpipe and explicit legacy '
                                     'extension reporting limit; no system driver, registry, GL/GLSL '
                                     'version spoofing or disabled error checks.')
        mesa_environment['extension_reporting_compatibility'] = {
            'requested_explicitly': True,
            'source': 'https://docs.mesa3d.org/envvars.html#mesa-extension-max-year',
            'scope': 'Documented driver extension-string reporting limit for legacy fixed-buffer compatibility; child-only. GL/GLSL versions and error checks unchanged. Required-feature checks and actual startup must still pass.'}
    settings = {'dedicated': '0', 'fs_basepath': str(profile), 'fs_homepath': str(profile),
                'fs_cdpath': str(install), 'fs_game': 'main', 'vm_game': '0', 'vm_cgame': '0',
                'vm_ui': '0', 'logfile': '2', 'com_introplayed': '1', 'r_allowSoftwareGL': '1',
                'r_glDriver': 'opengl32', 'r_fullscreen': '0', 'r_mode': '3',
                'r_ignorehwgamma': '1', 'r_picmip': '2', 'sv_fps': '20', 'g_skill': '1'}
    if args.case == 'original':
        # A complete private resource layout removes the dependency on retail
        # recognizing fs_cdpath/homepath. It still is not an OS write sandbox.
        settings = {key: value for key, value in settings.items()
                    if key not in ('vm_game', 'vm_cgame', 'vm_ui', 'fs_game')}
        settings['fs_cdpath'] = ''
    if mesa_environment:
        settings['r_glDriver'] = str(runtime/'opengl32.dll')
    record_events = bool(getattr(args, 'record_events', False))
    need(not record_events or args.case == 'port',
         'Event journal format is qualified for the port only; retail recording refused')
    if record_events:
        settings['journal'] = '1'
    command = [str(runtime/('WolfSP.exe' if args.case == 'port' else 'CoDSP.exe'))]
    for key, value in settings.items():
        command.extend(['+set', key, value])
    test_controls = getattr(args, 'test_mouse_controls', False)
    need(type(test_controls) is bool, 'Explicit boolean test controls opt-in required')
    test_preset = getattr(args, 'test_mouse_preset', 'basic')
    selected_controls = mouse_controls_profile(test_preset)
    need(test_controls or test_preset == 'basic', 'Non-basic mouse preset requires --test-mouse-controls')
    need(test_preset != 'stance-trace' or args.case == 'port', 'Stance trace preset is port-only')
    controls = selected_controls if test_controls else None
    if controls:
        command.extend(['+exec', controls['name']])
    if not args.menu:
        command.extend(['+spmap', args.map])
    need(len(subprocess.list2cmdline(command[1:]).encode('mbcs')) < 1024,
         'Port WinMain bounded command capacity')
    staging = build['binaries'] if args.case == 'port' else original_inputs+[
        {**row, 'name': 'Main/'+Path(row['path']).name} for row in originals]
    if mesa_environment:
        staging = [*staging, *mesa_environment['files']]
    need(len({row['name'].casefold() for row in staging}) == len(staging),
         'No runtime copy target collisions')
    if args.case == 'original':
        need(shutil.disk_usage(ROOT).free > sum(row['bytes'] for row in staging)+256*1024*1024,
             'Enough disk for full private original copies plus reserve')
    return {'schema': 2, 'experiment': args.experiment, 'status': 'planned', 'case': args.case,
            'source_head': git('rev-parse', 'HEAD'), 'production_src_tree': build['production_src_tree'],
            'launcher': pin(__file__), 'build_manifest': pin(args.build_manifest),
            'assets_manifest': pin(args.assets_manifest), 'runtime_inputs': build['binaries'],
            'staging_inputs': staging,
            'steam_environment': steam_environment,
            'mesa_environment': mesa_environment,
            'debug_capture_plan': debug_capture,
            'test_controls_profile': controls,
            'original_runtime_inputs': original_inputs, 'original_archives': originals,
            'original_assets_verified_at_plan': False, 'output': str(out), 'runtime': str(runtime),
            'profile': str(profile), 'settings': settings, 'command': command, 'cwd': str(runtime),
            'deadline_seconds': args.seconds, 'map': None if args.menu else args.map,
            'execution_allowed': True,
            'original_command_status': 'PRIVATE_COPY_DIAGNOSTIC_NOT_YET_RUNTIME_VERIFIED',
            'original_layout': 'Real copies of exact root EXE/DLLs/cod.bmp/localization.txt, miles files and sixteen Main PK3. No user configs/saves, links or original-directory CWD. Not a security sandbox; external retail write behavior remains unverified.',
            'acceptance': {'launch': False, 'visual': False, 'campaign': False,
                           'reproducible_input': False, 'screenshots': False, 'GAME_tick_performance': False},
            'capture_and_input': 'Use computer-use skill on returned unique game window; checkpoint capture/input orchestration pending.',
            'event_journal': {'enabled': record_events, 'raw_private_only': True,
                              'port_PE32_header_bytes': 24,
                              'timing': 'Instrumented functional run: synchronous journal I/O and disabled local smoothing; no performance comparison' if record_events else 'default unchanged'},
            'raw_logs_private': True, 'commercial_payload_publication': False,
            'measurement_scope': 'Whole direct process including startup/loading, GAME and CPU renderer; not GAME tick/FPS benchmark.'}


def run(plan):
    need([pin(row['path']) for row in plan['original_archives']] == plan['original_archives'],
         'Original archive hashes before launch')
    need(all(pin(row['path']) == {key: row[key] for key in ('path', 'bytes', 'sha256')}
             for row in plan['original_runtime_inputs']), 'Original executable/support inputs before launch')
    selected = plan.get('steam_environment')
    if selected:
        need([pin(row['path']) for row in selected['inputs']] == selected['inputs'],
             'Selected Steam inputs before launch')
    mesa = plan.get('mesa_environment')
    if mesa:
        need(pin(mesa['manifest']['path']) == mesa['manifest'], 'Selected Mesa manifest unchanged')
        need(all(pin(row['path']) == {key: row[key] for key in ('path', 'bytes', 'sha256')}
                 for row in mesa['files']), 'Selected Mesa inputs before launch')
    debug_plan = plan.get('debug_capture_plan')
    if debug_plan:
        need(pin(debug_plan['module']['path']) == debug_plan['module'],
             'Selected debugger module unchanged')
    out, runtime, profile = (Path(plan[key]) for key in ('output', 'runtime', 'profile'))
    out.mkdir(parents=True, exist_ok=False)
    runtime.mkdir()
    (profile/'main').mkdir(parents=True, exist_ok=True)
    copied = []
    for row in plan['staging_inputs']:
        target = runtime/row['name']
        need(target.resolve().is_relative_to(runtime), 'Private copy destination')
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(row['path'], target)
        need(pin(target)['sha256'] == row['sha256'], 'Copied exact module')
        copied.append(pin(target))
    # Port starts with the same empty personal-config seam as E0051. Retail
    # starts only from its private unchanged PK3 default.cfg, no guessed config name.
    config_before = None
    if plan['case'] == 'port':
        (profile/'main/wolfconfig.cfg').write_text('// Isolated CPU OpenGL campaign test.\n', encoding='ascii')
        config_before = pin(profile/'main/wolfconfig.cfg')
    controls = plan.get('test_controls_profile')
    controls_copy = None
    if controls is not None:
        need(type(controls) is dict, 'Exact authored controls-only profile metadata')
        need(controls == mouse_controls_profile(controls.get('preset', 'basic')), 'Exact authored controls-only profile')
        target = profile/'main'/controls['name']
        need(not target.exists(), 'Fresh controls profile cannot replace an existing config')
        target.write_bytes(controls['content'].encode('ascii'))
        controls_copy = pin(target)
        need(controls_copy['sha256'] == controls['sha256'], 'Exact private controls profile copy')
        copied.append(controls_copy)
    report = dict(plan, status='prepared', original_assets_verified_at_plan=True,
                  runtime_copies=copied, initial_private_config=config_before,
                  initial_test_controls=controls_copy,
                  started_utc=datetime.datetime.now(datetime.UTC).isoformat())
    kernel, psapi = windows_api()
    child = handle = owner = debug = None
    commands = queue.Queue()
    def read_commands():
        for line in sys.stdin:
            commands.put(line.strip())
    threading.Thread(target=read_commands, daemon=True).start()
    started = time.perf_counter()
    termination = None
    next_inventory = 0
    try:
        if debug_plan:
            from native_campaign_debug import OwnDebugSession
        with (out/'stdout.log').open('xb') as stdout, (out/'stderr.log').open('xb') as stderr:
            child = subprocess.Popen(plan['command'], cwd=runtime, stdin=subprocess.DEVNULL,
                                     stdout=stdout, stderr=stderr, env=child_environment(plan),
                                     creationflags=2 if debug_plan else 0)
            if debug_plan:
                debug = OwnDebugSession(child, out)
            handle = kernel.OpenProcess(0x0400 | 0x0010, False, child.pid)
            need(bool(handle), 'Owned query handle')
            owner = process_identity(kernel, handle, child.pid)
            need(Path(owner['image']) == Path(plan['command'][0]).resolve(), 'Actual owned image')
            report.update(owner=owner, status='running')
            save(out/'report.json', report)
            print(json.dumps({'status': 'launched', 'owner': owner, 'report': str(out/'report.json')}), flush=True)
            while child.poll() is None:
                if debug is not None:
                    debug.pump(timeout_ms=0)
                try:
                    command = commands.get(timeout=.025 if debug is not None else .25)
                except queue.Empty:
                    command = ''
                elapsed = time.perf_counter()-started
                extension = extended_deadline(plan['deadline_seconds'], elapsed, command)
                if extension is not None:
                    previous_deadline = plan['deadline_seconds']
                    plan['deadline_seconds'] = report['deadline_seconds'] = extension
                    report.setdefault('watchdog_extensions', []).append({
                        'elapsed_seconds': elapsed, 'previous_deadline_seconds': previous_deadline,
                        'deadline_seconds': extension})
                    save(out/'report.json', report)
                    print(json.dumps({'status': 'watchdog_extended',
                                      'deadline_seconds': extension, 'owner': owner}), flush=True)
                if elapsed >= next_inventory or command == 'status':
                    inventory = loaded_modules(kernel, child.pid,
                                               [row['name'] for row in mesa['files']] if mesa else ())
                    # Preserve the last successful inventory if an exit races the snapshot.
                    if inventory['modules']:
                        report['loaded_modules'] = inventory
                    report['GL_facts'] = gl_facts(profile)
                    if debug is not None:
                        report['debug_capture'] = debug.snapshot()
                    save(out/'report.json', report)
                    next_inventory = elapsed+5
                    if command == 'status':
                        print(json.dumps({'status': 'running', 'owner': owner,
                                          'elapsed_seconds': elapsed, 'GL_facts': report['GL_facts'],
                                          'loaded_modules': report.get('loaded_modules')}), flush=True)
                if command in ('stop', 'terminate') or elapsed >= plan['deadline_seconds']:
                    termination = ('owned supervisor request' if command in ('stop', 'terminate')
                                   else 'owned deadline')
                    stop_owned(kernel, handle, child, owner, debug)
                    break
            exit_code = wait_owned(child, debug, timeout=10)
            created, exited, system, user = (wintypes.FILETIME() for _ in range(4))
            need(kernel.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited),
                                        ctypes.byref(system), ctypes.byref(user)), 'Final owned CPU')
            memory = MemoryCounters()
            memory.cb = ctypes.sizeof(memory)
            need(psapi.GetProcessMemoryInfo(handle, ctypes.byref(memory), memory.cb), 'Final owned memory')
            seconds = lambda value: ((value.dwHighDateTime << 32) | value.dwLowDateTime)/10_000_000
            report.update(status='executed', termination_reason=termination,
                          process_outcome=('owned_termination' if termination is not None else
                                           'natural_clean_exit' if exit_code == 0 else
                                           'natural_nonzero_exit'),
                          process={'exit_code': exit_code, 'owned_child_reaped': True,
                                   'terminated': termination is not None,
                                   'wall_seconds': time.perf_counter()-started,
                                   'user_cpu_seconds': seconds(user), 'kernel_cpu_seconds': seconds(system),
                                   'cpu_seconds': seconds(user)+seconds(system),
                                   'peak_working_set_bytes': memory.PeakWorkingSetSize,
                                   'peak_pagefile_bytes': memory.PeakPagefileUsage},
                          GL_facts=gl_facts(profile))
    except BaseException as error:
        report.update(status='failed', error=type(error).__name__+': '+str(error))
        raise
    finally:
        finish_report(kernel, handle, child, owner, report, plan, copied, profile, out, debug)
    print(json.dumps({'status': report['status'], 'process': report.get('process'),
                      'original_assets_unchanged': report['original_assets_unchanged'],
                      'report': pin(out/'report.json')}), flush=True)
    need(report['original_assets_unchanged'] and report['original_runtime_unchanged']
         and report['runtime_unchanged'] and report['steam_inputs_unchanged']
         and report['mesa_inputs_unchanged'], 'Final immutable inputs')
    need(report['status'] == 'executed' and report['owned_child_reaped'],
         'Final execution/cleanup receipt must pass')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--plan', action='store_true', help='Read-only plan; no output creation or process launch')
    action.add_argument('--go', action='store_true', help='Explicitly execute an allowed case')
    parser.add_argument('--case', choices=('original', 'port'), required=True)
    parser.add_argument('--experiment', default='E0055', help='Evidence experiment identifier E####')
    parser.add_argument('--capture-crash', action='store_true',
                        help='Opt-in own-process debug events and private second-chance dump; changes debugger state/timing')
    parser.add_argument('--record-events', action='store_true',
                        help='Port-only existing +set journal 1; private functional event record, changes I/O and frame smoothing')
    parser.add_argument('--steam-dir', type=Path,
                        help='Original-only installed Steam directory to prepend to this child PATH')
    parser.add_argument('--mesa-manifest', type=Path,
                        help='Pinned x86 WGL package manifest for private app-local Mesa copies')
    parser.add_argument('--mesa-extension-max-year', type=int,
                        help='Explicit Mesa legacy extension-string reporting year2000..2026; requires --mesa-manifest, default unset')
    parser.add_argument('--test-mouse-controls', action='store_true',
                        help='Opt-in all-map controls-only mouse test profile; explicit wheel OFF required before focus loss')
    parser.add_argument('--test-mouse-preset', choices=('basic', 'stance', 'stance-trace'), default='basic',
                        help='Fixed test controls preset; stance requires --test-mouse-controls')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--map', default='training')
    parser.add_argument('--menu', action='store_true', help='Launch menu only; omit direct map command')
    parser.add_argument('--seconds', type=int, default=1200)
    parser.add_argument('--build-manifest', type=Path,
                        default=ROOT/'build/native-game-runtime/iteration-0048/build-manifest.json')
    parser.add_argument('--assets-manifest', type=Path,
                        default=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0049/map-process-report.json')
    args = parser.parse_args()
    plan = make_plan(args)
    if args.plan:
        print(json.dumps(plan, indent=2, allow_nan=False))
        return 0
    run(plan)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
