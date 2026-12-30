"""Read-only crash capture for a Popen child launched DEBUG_ONLY_THIS_PROCESS.

The creator thread must pump every native event. First-chance application
exceptions are not handled here; second chance is recorded and likewise left
unhandled. No attach, injection, target-memory writes or registry policy.
Full dumps/stack payloads are private local files, never publication inputs.
"""
import copy
import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools/tests'))
from native_game_wow64_sampler import _Context, _ModuleEntry

DEBUG_ONLY_THIS_PROCESS = 2
DBG_CONTINUE = 0x00010002
DBG_EXCEPTION_NOT_HANDLED = 0x80010001
EXCEPTION_DEBUG_EVENT = 1
CREATE_THREAD_DEBUG_EVENT = 2
CREATE_PROCESS_DEBUG_EVENT = 3
EXIT_THREAD_DEBUG_EVENT = 4
EXIT_PROCESS_DEBUG_EVENT = 5
LOAD_DLL_DEBUG_EVENT = 6


class ExceptionRecord(C.Structure):
    _fields_ = [('ExceptionCode', W.DWORD), ('ExceptionFlags', W.DWORD),
                ('ExceptionRecord', C.c_void_p), ('ExceptionAddress', C.c_void_p),
                ('NumberParameters', W.DWORD), ('ExceptionInformation', C.c_size_t*15)]


class ExceptionInfo(C.Structure):
    _fields_ = [('ExceptionRecord', ExceptionRecord), ('dwFirstChance', W.DWORD)]


class CreateProcess(C.Structure):
    _fields_ = [('hFile', W.HANDLE), ('hProcess', W.HANDLE), ('hThread', W.HANDLE),
                ('lpBaseOfImage', C.c_void_p), ('dwDebugInfoFileOffset', W.DWORD),
                ('nDebugInfoSize', W.DWORD), ('lpThreadLocalBase', C.c_void_p),
                ('lpStartAddress', C.c_void_p), ('lpImageName', C.c_void_p), ('fUnicode', W.WORD)]


class CreateThread(C.Structure):
    _fields_ = [('hThread', W.HANDLE), ('lpThreadLocalBase', C.c_void_p), ('lpStartAddress', C.c_void_p)]


class LoadDll(C.Structure):
    _fields_ = [('hFile', W.HANDLE), ('lpBaseOfDll', C.c_void_p),
                ('dwDebugInfoFileOffset', W.DWORD), ('nDebugInfoSize', W.DWORD),
                ('lpImageName', C.c_void_p), ('fUnicode', W.WORD)]


class EventUnion(C.Union):
    _fields_ = [('Exception', ExceptionInfo), ('CreateProcessInfo', CreateProcess),
                ('CreateThread', CreateThread), ('LoadDll', LoadDll), ('ExitCode', W.DWORD)]


class DebugEvent(C.Structure):
    _fields_ = [('dwDebugEventCode', W.DWORD), ('dwProcessId', W.DWORD),
                ('dwThreadId', W.DWORD), ('u', EventUnion)]


class ExceptionPointers(C.Structure):
    _fields_ = [('ExceptionRecord', C.POINTER(ExceptionRecord)), ('ContextRecord', C.c_void_p)]


class DumpException(C.Structure):
    # minidumpapiset.h is enclosed in pshpack4.h, unlike winnt debug events.
    _pack_ = 4
    _fields_ = [('ThreadId', W.DWORD), ('ExceptionPointers', C.POINTER(ExceptionPointers)),
                ('ClientPointers', W.BOOL)]


def pin(path):
    path = Path(path).resolve()
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    return {'path': str(path), 'bytes': path.stat().st_size, 'sha256': digest}


def save(path, data):
    Path(path).write_bytes((json.dumps(data, indent=2, allow_nan=False)+'\n').encode())


def read_dump_exception(path):
    """Inspect emitted minidump header/directory and x86 exception context."""
    with Path(path).open('rb') as f:
        head = f.read(32)
        if len(head) != 32 or head[:4] != b'MDMP':
            raise RuntimeError('Minidump header')
        count, directory = struct.unpack_from('<II', head, 8)
        if not 1 <= count <= 128:
            raise RuntimeError('Minidump stream count')
        f.seek(directory)
        streams = [struct.unpack('<III', f.read(12)) for _ in range(count)]
        contexts = []
        threads = next((x for x in streams if x[0] == 3), None)
        if threads:
            f.seek(threads[2])
            thread_count = struct.unpack('<I', f.read(4))[0]
            if thread_count > 4096:
                raise RuntimeError('Minidump thread count')
            rows = [f.read(48) for _ in range(thread_count)]
            for row in rows:
                tid = struct.unpack_from('<I', row)[0]
                csize, crva = struct.unpack_from('<II', row, 40)
                f.seek(crva)
                c = f.read(min(csize, 1232))
                if len(c) >= 204 and struct.unpack_from('<I', c)[0] & 0x10000:
                    contexts.append({'thread_id': tid, 'context_bytes': csize,
                        **{name: struct.unpack_from('<I', c, off)[0] for name, off in
                           [('Ebp', 180), ('Eip', 184), ('Esp', 196)]}})
        exception = next((x for x in streams if x[0] == 6), None)
        if exception is None:
            return {'stream_types': [x[0] for x in streams], 'exception_stream': False,
                    'thread_contexts': contexts}
        _, size, rva = exception
        if size < 168:
            raise RuntimeError('Minidump exception stream length')
        f.seek(rva)
        data = f.read(168)
        tid = struct.unpack_from('<I', data)[0]
        code = struct.unpack_from('<I', data, 8)[0]
        address = struct.unpack_from('<Q', data, 24)[0]
        n = struct.unpack_from('<I', data, 32)[0]
        params = list(struct.unpack_from('<15Q', data, 40))[:min(n, 15)]
        context_size, context_rva = struct.unpack_from('<II', data, 160)
        f.seek(context_rva)
        context = f.read(context_size)
        result = {'stream_types': [x[0] for x in streams], 'exception_stream': True,
                  'thread_id': tid, 'code': code, 'address': address, 'parameters': params,
                  'context_bytes': context_size, 'thread_contexts': contexts}
        if len(context) >= 204 and struct.unpack_from('<I', context)[0] & 0x10000:
            result['wow64'] = {name: struct.unpack_from('<I', context, offset)[0]
                               for name, offset in [('Ebp', 180), ('Eip', 184), ('Esp', 196)]}
        return result


def emergency_reap_owned(child, timeout_seconds=10):
    """Drain termination events if construction failed after owned Popen.

    Only the retained Popen handle is terminated. No PID-based process is
    opened; no target data is captured, and application faults stay unhandled.
    """
    if not isinstance(child, subprocess.Popen) or not 0 < timeout_seconds <= 10:
        raise RuntimeError('Actual Popen child and bounded emergency cleanup required')
    k = C.WinDLL('kernel32', use_last_error=True)
    k.WaitForDebugEvent.argtypes = [C.POINTER(DebugEvent), W.DWORD]
    k.WaitForDebugEvent.restype = W.BOOL
    k.ContinueDebugEvent.argtypes = [W.DWORD, W.DWORD, W.DWORD]
    k.ContinueDebugEvent.restype = W.BOOL
    k.CloseHandle.argtypes = [W.HANDLE]
    k.GetProcessId.argtypes = [W.HANDLE]
    k.GetProcessId.restype = W.DWORD
    if k.GetProcessId(W.HANDLE(child._handle)) != child.pid:
        raise RuntimeError('Emergency cleanup Popen identity mismatch')
    if child.poll() is None:
        child.terminate()
    handles = []
    start = time.monotonic()
    exit_seen = False
    try:
        while time.monotonic()-start < timeout_seconds:
            event = DebugEvent()
            if k.WaitForDebugEvent(C.byref(event), 50):
                status = DBG_EXCEPTION_NOT_HANDLED if event.dwDebugEventCode == 1 else DBG_CONTINUE
                try:
                    if event.dwProcessId != child.pid:
                        raise RuntimeError('Unexpected PID in emergency debugger event')
                    if event.dwDebugEventCode == CREATE_PROCESS_DEBUG_EVENT:
                        handles.extend([event.u.CreateProcessInfo.hFile, event.u.CreateProcessInfo.hProcess,
                                        event.u.CreateProcessInfo.hThread])
                    elif event.dwDebugEventCode == CREATE_THREAD_DEBUG_EVENT:
                        handles.append(event.u.CreateThread.hThread)
                    elif event.dwDebugEventCode == LOAD_DLL_DEBUG_EVENT:
                        handles.append(event.u.LoadDll.hFile)
                    elif event.dwDebugEventCode == EXIT_PROCESS_DEBUG_EVENT:
                        exit_seen = True
                finally:
                    if not k.ContinueDebugEvent(event.dwProcessId, event.dwThreadId, status):
                        raise C.WinError(C.get_last_error())
            if child.poll() is not None and exit_seen:
                break
        child.wait(timeout=1)
        return {'owned_child_reaped': True, 'exit_event_seen': exit_seen,
                'wall_seconds': time.monotonic()-start, 'target_reads': 0}
    finally:
        for handle in set(x for x in handles if x):
            k.CloseHandle(handle)


class OwnDebugSession:
    def __init__(self, child, out):
        if os.name != 'nt' or C.sizeof(C.c_void_p) != 8 or not isinstance(child, subprocess.Popen):
            raise RuntimeError('64-bit Windows supervisor and actual Popen child required')
        if (C.sizeof(DebugEvent) != 176 or C.sizeof(ExceptionRecord) != 152 or C.sizeof(_Context) != 716
                or C.sizeof(DumpException) != 16 or DumpException.ExceptionPointers.offset != 4):
            raise RuntimeError('Native debug/WOW64 structure layout')
        self.child = child
        self.thread = threading.get_ident()
        self.out = Path(out).resolve()/'debug'
        self.out.mkdir(parents=True, exist_ok=False)
        self.k = C.WinDLL('kernel32', use_last_error=True)
        declarations = {
            'WaitForDebugEvent': ([C.POINTER(DebugEvent), W.DWORD], W.BOOL),
            'ContinueDebugEvent': ([W.DWORD, W.DWORD, W.DWORD], W.BOOL),
            'CloseHandle': ([W.HANDLE], W.BOOL),
            'OpenThread': ([W.DWORD, W.BOOL, W.DWORD], W.HANDLE),
            'Wow64GetThreadContext': ([W.HANDLE, C.POINTER(_Context)], W.BOOL),
            'ReadProcessMemory': ([W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)], W.BOOL),
            'CreateToolhelp32Snapshot': ([W.DWORD, W.DWORD], W.HANDLE),
            'Module32FirstW': ([W.HANDLE, C.POINTER(_ModuleEntry)], W.BOOL),
            'Module32NextW': ([W.HANDLE, C.POINTER(_ModuleEntry)], W.BOOL),
            'GetProcessId': ([W.HANDLE], W.DWORD),
            'GetProcessTimes': ([W.HANDLE]+[C.POINTER(W.FILETIME)]*4, W.BOOL),
            'CheckRemoteDebuggerPresent': ([W.HANDLE, C.POINTER(W.BOOL)], W.BOOL),
        }
        for name, (args, ret) in declarations.items():
            getattr(self.k, name).argtypes = args
            getattr(self.k, name).restype = ret
        if self.k.GetProcessId(W.HANDLE(child._handle)) != child.pid:
            raise RuntimeError('Popen native handle/PID identity')
        debugged = W.BOOL()
        if not self.k.CheckRemoteDebuggerPresent(W.HANDLE(child._handle), C.byref(debugged)) or not debugged.value:
            raise RuntimeError('Child was not launched under a debugger')
        values = [W.FILETIME() for _ in range(4)]
        if not self.k.GetProcessTimes(W.HANDLE(child._handle), *(C.byref(x) for x in values)):
            raise C.WinError(C.get_last_error())
        self.handles = {}
        self.process_handle = None
        self.initial_breakpoints = set()
        self.closed = False
        self.receipt = {'schema': 1, 'mode': 'DEBUG_ONLY_THIS_PROCESS', 'pid': child.pid,
                        'creation_filetime': (values[0].dwHighDateTime << 32)|values[0].dwLowDateTime,
                        'memory_writes': 0, 'attach_calls': 0, 'events': 0, 'initial_breakpoints': [],
                        'application_first_chance': [], 'second_chance': [], 'errors': [],
                        'exit_event_seen': False, 'private_payloads': True}

    def _thread_check(self):
        if self.closed or threading.get_ident() != self.thread:
            raise RuntimeError('Debug pump must run on live creator thread')

    def _close_handle(self, handle):
        if handle:
            self.k.CloseHandle(handle)

    def modules(self):
        snapshot = self.k.CreateToolhelp32Snapshot(8|16, self.child.pid)
        if snapshot == C.c_void_p(-1).value:
            return {'error': C.get_last_error(), 'modules': []}
        found = []
        try:
            entry = _ModuleEntry()
            entry.dwSize = C.sizeof(entry)
            valid = self.k.Module32FirstW(snapshot, C.byref(entry))
            while valid:
                found.append({'path': entry.szExePath, 'name': entry.szModule,
                              'base': int(entry.modBaseAddr or 0), 'size': entry.modBaseSize})
                valid = self.k.Module32NextW(snapshot, C.byref(entry))
        finally:
            self._close_handle(snapshot)
        return {'modules': found}

    def _read(self, address, size):
        size = min(size, 128*1024)
        buf = C.create_string_buffer(size)
        actual = C.c_size_t()
        ok = self.k.ReadProcessMemory(W.HANDLE(self.child._handle), C.c_void_p(address), buf,
                                     size, C.byref(actual))
        return buf.raw[:actual.value], bool(ok), C.get_last_error() if not ok else 0

    def capture(self, event):
        number = len(self.receipt['second_chance'])+1
        er = ExceptionRecord.from_buffer_copy(event.u.Exception.ExceptionRecord)
        record = {'thread_id': event.dwThreadId, 'code': er.ExceptionCode,
                  'flags': er.ExceptionFlags, 'address': int(er.ExceptionAddress or 0),
                  'parameters': list(er.ExceptionInformation)[:min(er.NumberParameters, 15)],
                  'first_chance': False, 'modules': self.modules()['modules']}
        handle = self.handles.get(event.dwThreadId)
        temporary = None
        if not handle:
            temporary = self.k.OpenThread(0x0008|0x0040, False, event.dwThreadId)
            handle = temporary
        context = _Context()
        context.ContextFlags = 0x00010007
        try:
            if not handle or not self.k.Wow64GetThreadContext(handle, C.byref(context)):
                record['context_error'] = C.get_last_error()
            else:
                record['context'] = {name: int(getattr(context, name)) for name in (
                    'Eip', 'Esp', 'Ebp', 'Eax', 'Ebx', 'Ecx', 'Edx', 'Esi', 'Edi', 'EFlags')}
                cp = self.out/f'wow64-context-{number:03d}.bin'
                cp.write_bytes(bytes(context))
                record['private_context'] = pin(cp)
                stack, ok, error = self._read(context.Esp, 128*1024)
                sp = self.out/f'stack-{number:03d}.bin'
                sp.write_bytes(stack)
                record['private_stack'] = {**pin(sp), 'base': context.Esp,
                                           'read_complete': ok, 'read_error': error}
                chain, at = [], context.Ebp
                for _ in range(64):
                    if not context.Esp <= at <= context.Esp+128*1024-8 or at & 3:
                        break
                    data, _, _ = self._read(at, 8)
                    if len(data) != 8:
                        break
                    following, ret = struct.unpack('<II', data)
                    chain.append({'frame': at, 'return_address': ret})
                    if following <= at:
                        break
                    at = following
                record['ebp_chain_witness'] = chain
                record['unwind_scope'] = 'Bounded raw EBP-chain witness only; optimized/FPO frames may be absent, not a complete stack walk.'
                dump = self.out/f'process-{number:03d}.dmp'
                dbg = C.WinDLL('dbghelp', use_last_error=True)
                dbg.MiniDumpWriteDump.argtypes = [W.HANDLE, W.DWORD, W.HANDLE, W.DWORD,
                                                 C.POINTER(DumpException), C.c_void_p, C.c_void_p]
                dbg.MiniDumpWriteDump.restype = W.BOOL
                ep = ExceptionPointers(C.pointer(er), C.cast(C.pointer(context), C.c_void_p))
                info = DumpException(event.dwThreadId, C.pointer(ep), False)
                import msvcrt
                with dump.open('xb') as f:
                    ok = dbg.MiniDumpWriteDump(W.HANDLE(self.child._handle), self.child.pid,
                                              W.HANDLE(msvcrt.get_osfhandle(f.fileno())), 0x1822,
                                              C.byref(info), None, None)
                    dump_error = C.get_last_error() if not ok else 0
                if not ok:
                    record['exception_pointer_dump_attempt'] = {
                        **pin(dump), 'writer_error': dump_error,
                        'scope': '64-bit DbgHelp rejected local WOW64 exception pointers; preserve native event/context separately.'}
                    dump = self.out/f'process-{number:03d}-full-memory.dmp'
                    with dump.open('xb') as f:
                        ok = dbg.MiniDumpWriteDump(W.HANDLE(self.child._handle), self.child.pid,
                            W.HANDLE(msvcrt.get_osfhandle(f.fileno())), 0x1822, None, None, None)
                        dump_error = C.get_last_error() if not ok else 0
                    record['dump_exception_scope'] = 'Unmodified OS full-memory dump without ExceptionStream; exact native debug exception and WOW64 context are separate private captures. No stream patching.'
                record['private_dump'] = {**pin(dump), 'writer_succeeded': bool(ok), 'writer_error': dump_error}
                if ok:
                    inspection = read_dump_exception(dump)
                    record['dump_inspection'] = inspection
                    record['dump_exception_context_validated'] = (
                        inspection.get('thread_id') == event.dwThreadId and inspection.get('code') == er.ExceptionCode
                        and inspection.get('parameters') == record['parameters']
                        and inspection.get('wow64', {}).get('Eip') == context.Eip)
                    record['dump_thread_context_validated'] = any(
                        x['thread_id'] == event.dwThreadId and x['Eip'] == context.Eip
                        and x['Esp'] == context.Esp and x['Ebp'] == context.Ebp
                        for x in inspection.get('thread_contexts', []))
        finally:
            self._close_handle(temporary)
        record['metadata_path'] = str(self.out/f'exception-{number:03d}.json')
        save(record['metadata_path'], record)
        self.receipt['second_chance'].append(record)

    def pump(self, timeout_ms=0):
        self._thread_check()
        if not 0 <= timeout_ms <= 100:
            raise ValueError('Debug pump wait bound0..100ms')
        count = 0
        for _ in range(1024):
            event = DebugEvent()
            if not self.k.WaitForDebugEvent(C.byref(event), timeout_ms if count == 0 else 0):
                error = C.get_last_error()
                if error in (121, 258):
                    break
                # After the final process exit there may no longer be a port.
                if self.receipt['exit_event_seen'] and error in (6, 87):
                    break
                raise C.WinError(error)
            count += 1
            self.receipt['events'] += 1
            status = DBG_CONTINUE
            try:
                if event.dwProcessId != self.child.pid:
                    status = DBG_EXCEPTION_NOT_HANDLED if event.dwDebugEventCode == 1 else DBG_CONTINUE
                    raise RuntimeError('Unexpected debug event for another process; no memory read or termination')
                kind = event.dwDebugEventCode
                if kind == CREATE_PROCESS_DEBUG_EVENT:
                    info = event.u.CreateProcessInfo
                    self._close_handle(info.hFile)
                    self.process_handle = info.hProcess
                    self.handles[event.dwThreadId] = info.hThread
                elif kind == CREATE_THREAD_DEBUG_EVENT:
                    self.handles[event.dwThreadId] = event.u.CreateThread.hThread
                elif kind == EXIT_THREAD_DEBUG_EVENT:
                    self._close_handle(self.handles.pop(event.dwThreadId, None))
                elif kind == EXIT_PROCESS_DEBUG_EVENT:
                    self.receipt['exit_event_seen'] = True
                    self.receipt['exit_code'] = event.u.ExitCode
                elif kind == LOAD_DLL_DEBUG_EVENT:
                    self._close_handle(event.u.LoadDll.hFile)
                elif kind == EXCEPTION_DEBUG_EVENT:
                    info = event.u.Exception
                    er = info.ExceptionRecord
                    if info.dwFirstChance and er.ExceptionCode in (0x80000003, 0x4000001f) and er.ExceptionCode not in self.initial_breakpoints:
                        self.initial_breakpoints.add(er.ExceptionCode)
                        self.receipt['initial_breakpoints'].append({'code': er.ExceptionCode,
                                                                  'address': int(er.ExceptionAddress or 0)})
                    else:
                        status = DBG_EXCEPTION_NOT_HANDLED
                        if info.dwFirstChance:
                            if len(self.receipt['application_first_chance']) < 256:
                                self.receipt['application_first_chance'].append({'code': er.ExceptionCode,
                                    'thread_id': event.dwThreadId, 'address': int(er.ExceptionAddress or 0)})
                        else:
                            self.capture(event)
            except BaseException as error:
                self.receipt['errors'].append(type(error).__name__+': '+str(error))
                raise
            finally:
                if not self.k.ContinueDebugEvent(event.dwProcessId, event.dwThreadId, status):
                    raise C.WinError(C.get_last_error())
            if self.receipt['exit_event_seen']:
                break
        save(self.out/'session.json', self.receipt)
        return count

    def snapshot(self):
        return copy.deepcopy(self.receipt)

    def close(self):
        if self.closed:
            return
        self._thread_check()
        if self.child.poll() is None:
            raise RuntimeError('Reap owned debug child before closing session')
        try:
            if not self.receipt['exit_event_seen']:
                self.pump(0)
        finally:
            for handle in self.handles.values():
                self._close_handle(handle)
            self.handles.clear()
            self._close_handle(self.process_handle)
            self.process_handle = None
            self.closed = True
            self.receipt['closed'] = True
            save(self.out/'session.json', self.receipt)
