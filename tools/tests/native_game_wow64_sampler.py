"""Read-only WOW64 diagnostics for a process owned by the calling supervisor.

Bind a live subprocess.Popen first. A PID alone is deliberately insufficient.
Only EIP/ESP/EBP and bounded EBP-chain addresses are published, never memory
payloads. Every recorded successful SuspendThread return has ResumeThread first in finally.
Python cannot promise cleanup after supervisor death or an asynchronous signal
between the native API return and its Python result assignment.
The read-loop budget is <=100 ms; actual pauses are measured and an overrun
fails after resumption. Windows scheduling/API latency has no hard time bound.
No target memory writes, debugger attachment, Game code or native build here.
"""
from __future__ import annotations

import bisect
import ctypes as C
from ctypes import wintypes as W
from dataclasses import dataclass, field
import hashlib
import os
from pathlib import Path
import re
import struct
import subprocess
import time

_TOKEN = object()
_KERNEL = None
_INVALID = C.c_void_p(-1).value
_UINT32 = (1 << 32) - 1


def _counters():
    return {'suspend_attempts': 0, 'successful_suspends': 0,
            'resume_attempts': 0, 'successful_resumes': 0}


class SamplerError(RuntimeError):
    def __init__(self, message, receipt=None):
        super().__init__(message)
        self.receipt = receipt if receipt is not None else {
            'schema': 1, 'status': 'refused', 'reason': message,
            'counters': _counters(), 'balanced_suspends': True,
            'all_threads_resumed': True, 'memory_writes': 0, 'samples': []}


class _ThreadEntry(C.Structure):
    _fields_ = [('dwSize', W.DWORD), ('cntUsage', W.DWORD),
                ('th32ThreadID', W.DWORD), ('th32OwnerProcessID', W.DWORD),
                ('tpBasePri', W.LONG), ('tpDeltaPri', W.LONG), ('dwFlags', W.DWORD)]


class _ModuleEntry(C.Structure):
    _fields_ = [('dwSize', W.DWORD), ('th32ModuleID', W.DWORD),
                ('th32ProcessID', W.DWORD), ('GlblcntUsage', W.DWORD),
                ('ProccntUsage', W.DWORD), ('modBaseAddr', C.c_void_p),
                ('modBaseSize', W.DWORD), ('hModule', W.HMODULE),
                ('szModule', W.WCHAR * 256), ('szExePath', W.WCHAR * 260)]


class _FloatingSave(C.Structure):
    _fields_ = [(name, W.DWORD) for name in (
        'ControlWord', 'StatusWord', 'TagWord', 'ErrorOffset', 'ErrorSelector',
        'DataOffset', 'DataSelector')] + [('RegisterArea', C.c_ubyte * 80),
                                        ('Cr0NpxState', W.DWORD)]


class _Context(C.Structure):
    _fields_ = [('ContextFlags', W.DWORD)] + [(name, W.DWORD) for name in (
        'Dr0', 'Dr1', 'Dr2', 'Dr3', 'Dr6', 'Dr7')] + [('FloatSave', _FloatingSave)] + [
        (name, W.DWORD) for name in ('SegGs', 'SegFs', 'SegEs', 'SegDs', 'Edi',
        'Esi', 'Ebx', 'Edx', 'Ecx', 'Eax', 'Ebp', 'Eip', 'SegCs', 'EFlags',
        'Esp', 'SegSs')] + [('ExtendedRegisters', C.c_ubyte * 512)]


def _api():
    global _KERNEL
    if os.name != 'nt' or C.sizeof(C.c_void_p) != 8:
        raise SamplerError('Requires a 64-bit Windows Python supervisor')
    if C.sizeof(_Context) != 716 or _Context.Eip.offset != 184 or _Context.Esp.offset != 196:
        raise SamplerError('Unexpected WOW64 context layout')
    if _KERNEL is None:
        k = C.WinDLL('kernel32', use_last_error=True)
        declarations = {
            'OpenProcess': ([W.DWORD, W.BOOL, W.DWORD], W.HANDLE),
            'OpenThread': ([W.DWORD, W.BOOL, W.DWORD], W.HANDLE),
            'CloseHandle': ([W.HANDLE], W.BOOL),
            'QueryFullProcessImageNameW': ([W.HANDLE, W.DWORD, W.LPWSTR, C.POINTER(W.DWORD)], W.BOOL),
            'GetProcessTimes': ([W.HANDLE, *([C.POINTER(W.FILETIME)] * 4)], W.BOOL),
            'GetThreadTimes': ([W.HANDLE, *([C.POINTER(W.FILETIME)] * 4)], W.BOOL),
            'GetProcessIdOfThread': ([W.HANDLE], W.DWORD),
            'CreateToolhelp32Snapshot': ([W.DWORD, W.DWORD], W.HANDLE),
            'Thread32First': ([W.HANDLE, C.POINTER(_ThreadEntry)], W.BOOL),
            'Thread32Next': ([W.HANDLE, C.POINTER(_ThreadEntry)], W.BOOL),
            'Module32FirstW': ([W.HANDLE, C.POINTER(_ModuleEntry)], W.BOOL),
            'Module32NextW': ([W.HANDLE, C.POINTER(_ModuleEntry)], W.BOOL),
            'SuspendThread': ([W.HANDLE], W.DWORD),
            'ResumeThread': ([W.HANDLE], W.DWORD),
            'Wow64GetThreadContext': ([W.HANDLE, C.POINTER(_Context)], W.BOOL),
            'ReadProcessMemory': ([W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t,
                                   C.POINTER(C.c_size_t)], W.BOOL),
        }
        for name, (args, result) in declarations.items():
            function = getattr(k, name)
            function.argtypes, function.restype = args, result
        _KERNEL = k
    return _KERNEL


def _check(value, message):
    if not value:
        raise SamplerError(message)


def _win_error(message):
    return SamplerError(f'{message}: Win32 error {C.get_last_error()}')


def _ft(value):
    return (value.dwHighDateTime << 32) | value.dwLowDateTime


def _times(handle, process):
    values = [W.FILETIME() for _ in range(4)]
    method = _api().GetProcessTimes if process else _api().GetThreadTimes
    if not method(handle, *(C.byref(value) for value in values)):
        raise _win_error('GetProcessTimes' if process else 'GetThreadTimes')
    return {'creation_time': _ft(values[0]), 'exit_time': _ft(values[1]),
            'kernel_100ns': _ft(values[2]), 'user_100ns': _ft(values[3]),
            'cpu_seconds': (_ft(values[2]) + _ft(values[3])) / 10_000_000}


def _image(handle):
    name = C.create_unicode_buffer(32768)
    length = W.DWORD(len(name))
    if not _api().QueryFullProcessImageNameW(handle, 0, name, C.byref(length)):
        raise _win_error('QueryFullProcessImageNameW')
    return str(Path(name.value).resolve())


def _same_path(left, right):
    return os.path.normcase(str(Path(left).resolve())) == os.path.normcase(str(Path(right).resolve()))


def _sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read_pe(path):
    """File metadata only; no executable code or memory payload is returned."""
    path = Path(path).resolve()
    with path.open('rb') as stream:
        head = stream.read(64)
        _check(len(head) == 64 and head[:2] == b'MZ', 'Expected PE DOS header')
        offset = struct.unpack_from('<I', head, 60)[0]
        _check(64 <= offset < 1 << 20, 'PE header offset bounds')
        stream.seek(offset)
        header = stream.read(24)
        _check(len(header) == 24 and header[:4] == b'PE\0\0', 'Expected PE signature')
        machine, count = struct.unpack_from('<HH', header, 4)
        optsize = struct.unpack_from('<H', header, 20)[0]
        _check(0 < count <= 96 and 64 <= optsize <= 4096, 'PE section/header bounds')
        optional = stream.read(optsize)
        _check(len(optional) == optsize, 'Truncated PE optional header')
        magic = struct.unpack_from('<H', optional)[0]
        _check(magic in (0x10b, 0x20b), 'PE optional-header kind')
        base = struct.unpack_from('<I' if magic == 0x10b else '<Q', optional,
                                  28 if magic == 0x10b else 24)[0]
        size = struct.unpack_from('<I', optional, 56)[0]
        sections = []
        for _ in range(count):
            section = stream.read(40)
            _check(len(section) == 40, 'Truncated PE section table')
            virtual, rva, raw = struct.unpack_from('<III', section, 8)
            flags = struct.unpack_from('<I', section, 36)[0]
            sections.append({'name': section[:8].split(b'\0')[0].decode('ascii', 'replace'),
                             'rva': rva, 'size': max(virtual, raw),
                             'executable': bool(flags & 0x20000000),
                             'code': bool(flags & 0x20), 'characteristics': flags})
    return {'path': str(path), 'machine': machine, 'optional_magic': magic,
            'preferred_base': base, 'size_of_image': size, 'sections': sections}


@dataclass(frozen=True)
class OwnedProcess:
    pid: int
    image: str
    creation_time: int
    image_sha256: str
    _process: subprocess.Popen = field(repr=False, compare=False)
    _token: object = field(repr=False, compare=False)


def _owned(owner):
    _check(isinstance(owner, OwnedProcess) and owner._token is _TOKEN,
           'A live Popen-bound OwnedProcess is required; a PID alone is insufficient')
    _check(owner._process.pid == owner.pid, 'Popen/PID binding changed')


def bind_owned_process(process, expected_image):
    """Bind only a live Popen handle, comparing its creation time to PID open."""
    k = _api()
    _check(isinstance(process, subprocess.Popen) and process.poll() is None,
           'Binding requires an owned live subprocess.Popen')
    _check(type(process.pid) is int and 0 < process.pid <= _UINT32, 'PID bounds')
    expected_image = str(Path(expected_image).resolve())
    _check(hasattr(process, '_handle'), 'Windows Popen process handle required')
    born = _times(W.HANDLE(int(process._handle)), True)
    _check(born['creation_time'] > 0 and not born['exit_time'], 'Owned process already exited')
    handle = k.OpenProcess(0x410, False, process.pid)  # QUERY_INFORMATION | VM_READ
    if not handle:
        raise _win_error('Open owned process')
    try:
        _check(_same_path(_image(handle), expected_image), 'Owned process image mismatch')
        opened = _times(handle, True)
        _check(opened['creation_time'] == born['creation_time'] and not opened['exit_time'],
               'PID reuse/creation-time mismatch')
        pe = read_pe(expected_image)
        _check(pe['machine'] == 0x14c and pe['optional_magic'] == 0x10b,
               'Owned target must be native PE32 i386')
        owner = OwnedProcess(process.pid, expected_image, born['creation_time'],
                             _sha(expected_image), process, _TOKEN)
        _revalidate(handle, owner)
        return owner
    finally:
        k.CloseHandle(handle)


def owner_receipt(owner):
    _owned(owner)
    return {'pid': owner.pid, 'image': owner.image, 'creation_time': owner.creation_time,
            'creation_time100ns': owner.creation_time, 'creation_time_unit': 'Windows FILETIME 100ns', 'image_sha256': owner.image_sha256,
            'machine': 0x14c, 'python_bitness': 64,
            'ownership': 'Exact live subprocess.Popen handle creation identity at bind'}


def _revalidate(handle, owner):
    _owned(owner)
    _check(owner._process.poll() is None, 'Owned process ended before sampling')
    info = _times(handle, True)
    _check(info['creation_time'] == owner.creation_time and not info['exit_time'],
           'Owned process creation/exited state changed')
    _check(_same_path(_image(handle), owner.image), 'Owned process image changed')


def _snapshot(flag, pid):
    k = _api()
    for _ in range(3):
        handle = k.CreateToolhelp32Snapshot(flag, pid)
        if handle != _INVALID:
            return handle
        if C.get_last_error() != 24:  # ERROR_BAD_LENGTH: documented retry case
            break
    raise _win_error('Toolhelp snapshot')


def _modules(pid):
    k = _api(); handle = _snapshot(8 | 16, pid)
    try:
        entry = _ModuleEntry(); entry.dwSize = C.sizeof(entry)
        more = k.Module32FirstW(handle, C.byref(entry)); result = []
        if not more:
            raise _win_error('Module32FirstW')
        while more:
            result.append({'name': entry.szModule, 'path': entry.szExePath,
                           'base': entry.modBaseAddr, 'size': entry.modBaseSize})
            more = k.Module32NextW(handle, C.byref(entry))
        _check(C.get_last_error() == 18, 'Module enumeration did not finish normally')
        # A 64-bit MODULE|MODULE32 snapshot may enumerate one WOW64 image twice.
        # Collapse only exactly identical mappings; basename collisions at other
        # paths/bases/sizes remain genuinely ambiguous and are refused by callers.
        unique = {}
        for row in result:
            key = (row['name'].casefold(), os.path.normcase(str(Path(row['path']).resolve())),
                   row['base'], row['size'])
            if key not in unique:
                unique[key] = {**row, 'enumeration_duplicates': 0}
            else:
                unique[key]['enumeration_duplicates'] += 1
        return list(unique.values())
    finally:
        k.CloseHandle(handle)


def _thread_times(pid):
    k = _api(); snapshot = _snapshot(4, 0); result = []
    try:
        entry = _ThreadEntry(); entry.dwSize = C.sizeof(entry)
        more = k.Thread32First(snapshot, C.byref(entry))
        if not more:
            raise _win_error('Thread32First')
        tids = []
        while more:
            if entry.th32OwnerProcessID == pid:
                tids.append(entry.th32ThreadID)
            more = k.Thread32Next(snapshot, C.byref(entry))
        _check(C.get_last_error() == 18, 'Thread enumeration did not finish normally')
        for tid in tids:
            handle = k.OpenThread(0x40, False, tid)
            if not handle:
                continue  # An owned thread may have exited after enumeration.
            try:
                if k.GetProcessIdOfThread(handle) == pid:
                    result.append({'tid': tid, **_times(handle, False)})
            finally:
                k.CloseHandle(handle)
        return sorted(result, key=lambda row: (-row['cpu_seconds'], row['tid']))
    finally:
        k.CloseHandle(snapshot)


def _exec_section(pe, rva):
    return next((row for row in pe['sections'] if row['code'] and row['executable']
                 and row['rva'] <= rva < row['rva'] + row['size']), None)


def _map_symbols(spec, module):
    _check(type(spec) is dict and set(spec) == {'map_path', 'map_sha256', 'image_sha256'},
           'Map binding requires exact map_path/map_sha256/image_sha256')
    path = Path(spec['map_path']).resolve()
    _check(_sha(path) == spec['map_sha256'] and _sha(module['path']) == spec['image_sha256'],
           'Map or actual module image SHA mismatch')
    pe = read_pe(module['path'])
    _check(pe['machine'] == 0x14c and pe['optional_magic'] == 0x10b
           and pe['size_of_image'] == module['size'], 'Actual mapped PE32 image size/architecture')
    data = path.read_bytes()
    try:
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = data.decode('cp1252')
    match = re.search(r'Preferred load address is\s+([0-9a-fA-F]+)', text)
    _check(match and int(match[1], 16) == pe['preferred_base'], 'Map/PE preferred image base mismatch')
    symbols = []
    pattern = re.compile(r'^\s*([0-9a-fA-F]{4}):([0-9a-fA-F]+)\s+(\S+)\s+([0-9a-fA-F]{8,16})\s+(.+)$')
    for line in text.splitlines():
        row = pattern.match(line)
        if not row:
            continue
        tail = row[5].split()
        if 'f' not in tail:
            continue
        rva = int(row[4], 16) - pe['preferred_base']
        section = _exec_section(pe, rva)
        if section:
            symbols.append({'symbol': row[3], 'rva': rva, 'section': section['name'],
                            'owner': ' '.join(x for x in tail if x not in ('f', 'i'))})
    _check(symbols, 'Map contains no f-marked executable CODE symbols')
    symbols.sort(key=lambda row: (row['rva'], row['symbol'], row['owner']))
    return {'path': str(path), 'map_sha256': spec['map_sha256'],
            'image_sha256': spec['image_sha256'], 'enumeration_duplicates': module.get('enumeration_duplicates', 0), 'pe': pe, 'symbols': symbols,
            'rvas': [row['rva'] for row in symbols]}


def _resolve(address, kind, modules, maps):
    # Keep raw return addresses; subtract one only for explicitly labelled callsite lookup.
    lookup = address if kind == 'eip' else address - 1 if address else 0
    module = next((row for row in modules if row['base'] <= lookup < row['base'] + row['size']), None)
    result = {'address': address, 'kind': kind, 'lookup_address': lookup,
              'lookup_basis': 'current EIP unchanged' if kind == 'eip' else 'return-address-minus-one callsite estimate',
              'module': None, 'rva': None, 'symbol': None}
    if not module:
        return result
    rva = lookup - module['base']
    result.update(module=module['name'], module_path=module['path'],
                  module_base=module['base'], module_size=module['size'], rva=rva)
    binding = maps.get(module['name'].casefold())
    if binding:
        section = _exec_section(binding['pe'], rva)
        result['executable_CODE'] = bool(section)
        if section:
            index = bisect.bisect_right(binding['rvas'], rva) - 1
            if index >= 0:
                first = binding['rvas'][index]
                aliases = [row for row in binding['symbols'] if row['rva'] == first
                           and row['section'] == section['name']]
                if aliases:
                    result.update(symbol=aliases[0]['symbol'], symbol_rva=first,
                                  symbol_offset=rva-first, symbol_aliases=aliases,
                                  resolution='nearest preceding f-marked executable CODE map symbol; not function extent/source-line proof',
                                  map_sha256=binding['map_sha256'], image_sha256=binding['image_sha256'])
    return result


def _read_frame(process, address):
    # A single bounded eight-byte EBP link, never an arbitrary stack scan/payload dump.
    data = C.create_string_buffer(8); used = C.c_size_t()
    if not _api().ReadProcessMemory(process, address, data, 8, C.byref(used)) or used.value != 8:
        return None
    return struct.unpack('<II', data.raw)


def sample_owned_process(owner, *, sample_count=5, interval_seconds=.15,
                         max_pause_seconds=.1, max_frames=40, thread_id=None,
                         module_maps=None, expected_pid=None, expected_image=None,
                         expected_creation_time=None):
    """Briefly sample an owned live x86 child; raises SamplerError with receipt.

    Source/map/file work and serialization happen only while target is resumed.
    CPU ranking uses actual cumulative thread times, not an asserted GAME TID.
    A foreign/missing explicit thread, wrong process identity or architecture is
    rejected before suspension. No process handle/Popen object is serialized.
    """
    receipt = {'schema': 1, 'status': 'sampling', 'counters': _counters(),
               'balanced_suspends': True, 'all_threads_resumed': True,
               'memory_writes': 0, 'samples': [], 'unwind_method': 'bounded EBP chain; not full debugger unwind',
               'not_performance_acceptance': True}
    process = thread = None
    k = None
    try:
        k = _api(); _owned(owner)
        _check(type(sample_count) is int and 1 <= sample_count <= 32, 'sample_count must be1..32')
        _check(type(max_frames) is int and 1 <= max_frames <= 64, 'max_frames must be1..64')
        _check(type(interval_seconds) in (int, float) and 0 <= interval_seconds <= 1,
               'interval_seconds must be finite0..1')
        _check(type(max_pause_seconds) in (int, float) and .001 <= max_pause_seconds <= .1,
               'pause budget must be1..100ms')
        _check(expected_pid is None or type(expected_pid) is int and expected_pid == owner.pid,
               'Expected owned PID mismatch')
        _check(expected_image is None or _same_path(expected_image, owner.image), 'Expected image mismatch')
        _check(expected_creation_time is None or type(expected_creation_time) is int
               and expected_creation_time == owner.creation_time, 'Expected creation-time mismatch')
        pe = read_pe(owner.image)
        _check(pe['machine'] == 0x14c and pe['optional_magic'] == 0x10b
               and _sha(owner.image) == owner.image_sha256, 'Owned image bytes/architecture changed')
        process = k.OpenProcess(0x410, False, owner.pid)
        if not process:
            raise _win_error('Open sampled owned process')
        _revalidate(process, owner)
        ranking = _thread_times(owner.pid)
        _check(ranking, 'No live owned thread with actual CPU times')
        if thread_id is None:
            tid = ranking[0]['tid']
        else:
            _check(type(thread_id) is int and 0 < thread_id <= _UINT32, 'Explicit thread ID bounds')
            tid = thread_id
        thread = k.OpenThread(0x40 | 8 | 2, False, tid)
        if not thread:
            raise _win_error('Open sampled thread')
        _check(k.GetProcessIdOfThread(thread) == owner.pid, 'Sampled thread is not owned by exact process')
        thread_born = _times(thread, False)
        _check(thread_born['creation_time'] >= owner.creation_time and not thread_born['exit_time'],
               'Owned thread creation/exited state mismatch')
        receipt.update(owner_receipt(owner), sampled_tid=tid, thread_times=ranking,
                       requested_sample_count=sample_count, max_pause_seconds=max_pause_seconds,
                       max_frame_read_bytes=8, module_maps=[])
        module_maps = {} if module_maps is None else module_maps
        _check(type(module_maps) is dict and all(type(name) is str and Path(name).name == name for name in module_maps),
               'module_maps must be keyed by module basename')
        module_specs = {name.casefold(): spec for name, spec in module_maps.items()}
        _check(len(module_specs) == len(module_maps), 'Duplicate case-folded module map binding')
        for index in range(sample_count):
            _revalidate(process, owner)
            _check(k.GetProcessIdOfThread(thread) == owner.pid
                   and _times(thread, False)['creation_time'] == thread_born['creation_time'],
                   'Thread ownership/creation changed before pause')
            modules = _modules(owner.pid)
            bindings = {}
            for name, spec in module_specs.items():
                found = [row for row in modules if row['name'].casefold() == name]
                _check(len(found) == 1, 'Mapped module is absent/ambiguous: ' + name)
                bindings[name] = _map_symbols(spec, found[0])
            _revalidate(process, owner)
            # Nothing below performs file IO, formatting, map lookup or callbacks while suspended.
            counts = receipt['counters']
            # Preallocate before suspension. The guard is established BEFORE the
            # API call, including failures in clock/bookkeeping/read operations.
            # Python cannot guarantee cleanup after supervisor death or the
            # asynchronous bytecode gap between an API return and result store.
            context = _Context(); frames = []; failure = None
            prior = resume = _UINT32; stop = 'frame_limit'
            start = time.perf_counter()
            try:
                counts['suspend_attempts'] += 1
                prior = k.SuspendThread(thread)
                if prior == _UINT32:
                    raise _win_error('SuspendThread')
                _check(prior == 0, 'Target thread was already suspended; restoring only this increment')
                context.ContextFlags = 0x10003  # WOW64_CONTEXT_CONTROL | INTEGER
                if not k.Wow64GetThreadContext(thread, C.byref(context)):
                    raise _win_error('Wow64GetThreadContext')
                _check(0 < context.Eip <= _UINT32 and 0 < context.Esp <= _UINT32, 'Invalid WOW64 control registers')
                frame = context.Ebp
                for _ in range(max_frames):
                    if time.perf_counter()-start >= max_pause_seconds:
                        stop = 'pause_read_budget'; break
                    if frame < context.Esp or frame > context.Esp + 16*1024*1024 or frame & 3:
                        stop = 'frame_pointer_bounds'; break
                    pair = _read_frame(process, frame)
                    if pair is None:
                        stop = 'unreadable_frame'; break
                    up, ret = pair
                    frames.append({'frame_pointer': frame, 'return_address': ret})
                    if up <= frame or up-frame > 1024*1024:
                        stop = 'nonmonotone_or_large_frame_link'; break
                    frame = up
            except BaseException as error:
                failure = error
            finally:
                if prior != _UINT32:
                    # Resume FIRST: no bookkeeping allocation, formatting or
                    # user callback may precede this cleanup after success.
                    resume = k.ResumeThread(thread)
                    counts['successful_suspends'] += 1
                    counts['resume_attempts'] += 1
                    if resume != _UINT32:
                        counts['successful_resumes'] += 1
                    receipt['balanced_suspends'] = counts['successful_suspends'] == counts['successful_resumes']
                    receipt['all_threads_resumed'] = receipt['all_threads_resumed'] and prior == 0 and resume == 1
            pause = time.perf_counter()-start
            receipt.update(last_pause_seconds=pause, last_suspend_return=prior, last_resume_return=resume)
            if prior == _UINT32:
                if failure is not None:
                    raise failure
                raise SamplerError('SuspendThread did not return a successful suspension')
            if resume == _UINT32:
                raise _win_error('ResumeThread failed; caller must retain/clean up owned child')
            _check(resume == prior+1, 'Concurrent suspend count changed; restored own increment only')
            if failure is not None:
                raise failure
            _check(pause < max_pause_seconds, 'Observed pause exceeded declared bound after safe resume')
            _revalidate(process, owner)
            after = _modules(owner.pid)
            live = {(row['base'], row['size'], os.path.normcase(row['path'])) for row in after}
            resolved = [_resolve(context.Eip, 'eip', modules, bindings)] + [
                _resolve(row['return_address'], 'return_address', modules, bindings) for row in frames]
            for row in resolved:
                row['module_snapshot_still_present'] = row['module'] is not None and (
                    row['module_base'], row['module_size'], os.path.normcase(row['module_path'])) in live
                if row['module'] is not None:
                    _check(row['module_snapshot_still_present'], 'Module mapping changed across pause')
            receipt['samples'].append({'index': index, 'eip': context.Eip, 'esp': context.Esp,
                'ebp': context.Ebp, 'frames': frames, 'stack': resolved, 'stop_reason': stop,
                'pause_seconds': pause, 'prior_suspend_count': prior, 'resume_return_count': resume,
                'resumed': True, 'context_flags': context.ContextFlags})
            receipt['module_maps'] = [{'module': name, 'map_path': value['path'],
                'map_sha256': value['map_sha256'], 'image_sha256': value['image_sha256'],
                'function_symbol_count': len(value['symbols']), 'enumeration_duplicates': value['enumeration_duplicates']} for name, value in bindings.items()]
            if index+1 < sample_count:
                time.sleep(interval_seconds)
        receipt['status'] = 'sampled'
        return receipt
    except BaseException as error:
        receipt.update(status='refused', reason=str(error))
        raise SamplerError(str(error), receipt) from error
    finally:
        if k is not None:
            if thread:
                k.CloseHandle(thread)
            if process:
                k.CloseHandle(process)
