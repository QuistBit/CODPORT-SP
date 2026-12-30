"""Anonymous Windows job for an explicitly owned Popen process.

No process lookup, attach, policy changes or inherited job handles. Call assign()
with Popen's actual retained process handle before releasing its stdin barrier.
Closing the last job handle also ends descendants assigned by normal creation.
"""
import ctypes as C
from ctypes import wintypes as W


JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000
JOB_OBJECT_EXTENDED_LIMIT_INFORMATION = 9
HANDLE_FLAG_INHERIT = 1


class BasicLimitInformation(C.Structure):
    _fields_ = [('PerProcessUserTimeLimit', C.c_longlong),
                ('PerJobUserTimeLimit', C.c_longlong), ('LimitFlags', W.DWORD),
                ('MinimumWorkingSetSize', C.c_size_t),
                ('MaximumWorkingSetSize', C.c_size_t), ('ActiveProcessLimit', W.DWORD),
                ('Affinity', C.c_size_t), ('PriorityClass', W.DWORD),
                ('SchedulingClass', W.DWORD)]


class IoCounters(C.Structure):
    _fields_ = [(name, C.c_ulonglong) for name in
                ('ReadOperationCount', 'WriteOperationCount', 'OtherOperationCount',
                 'ReadTransferCount', 'WriteTransferCount', 'OtherTransferCount')]


class ExtendedLimitInformation(C.Structure):
    _fields_ = [('BasicLimitInformation', BasicLimitInformation), ('IoInfo', IoCounters),
                ('ProcessMemoryLimit', C.c_size_t), ('JobMemoryLimit', C.c_size_t),
                ('PeakProcessMemoryUsed', C.c_size_t), ('PeakJobMemoryUsed', C.c_size_t)]


def layout():
    return {'pointer_bytes': C.sizeof(C.c_void_p),
            'basic_size': C.sizeof(BasicLimitInformation),
            'io_size': C.sizeof(IoCounters), 'extended_size': C.sizeof(ExtendedLimitInformation),
            'basic_limit_flags_offset': BasicLimitInformation.LimitFlags.offset,
            'io_offset': ExtendedLimitInformation.IoInfo.offset,
            'process_memory_offset': ExtendedLimitInformation.ProcessMemoryLimit.offset}


class KillOnCloseJob:
    def __init__(self):
        self.handle = None
        self.api = C.WinDLL('kernel32', use_last_error=True)
        declarations = {
            'CreateJobObjectW': ([C.c_void_p, W.LPCWSTR], W.HANDLE),
            'SetInformationJobObject': ([W.HANDLE, C.c_int, C.c_void_p, W.DWORD], W.BOOL),
            'QueryInformationJobObject': ([W.HANDLE, C.c_int, C.c_void_p, W.DWORD,
                                          C.POINTER(W.DWORD)], W.BOOL),
            'AssignProcessToJobObject': ([W.HANDLE, W.HANDLE], W.BOOL),
            'IsProcessInJob': ([W.HANDLE, W.HANDLE, C.POINTER(W.BOOL)], W.BOOL),
            'SetHandleInformation': ([W.HANDLE, W.DWORD, W.DWORD], W.BOOL),
            'GetHandleInformation': ([W.HANDLE, C.POINTER(W.DWORD)], W.BOOL),
            'CloseHandle': ([W.HANDLE], W.BOOL),
        }
        for name, (arguments, result) in declarations.items():
            function = getattr(self.api, name)
            function.argtypes, function.restype = arguments, result
        # NULL SECURITY_ATTRIBUTES creates a noninheritable, anonymous handle.
        self.handle = self.api.CreateJobObjectW(None, None)
        if not self.handle:
            raise C.WinError(C.get_last_error())
        try:
            self._need(self.api.SetHandleInformation(self.handle, HANDLE_FLAG_INHERIT, 0))
            info = ExtendedLimitInformation()
            info.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            self._need(self.api.SetInformationJobObject(
                self.handle, JOB_OBJECT_EXTENDED_LIMIT_INFORMATION, C.byref(info), C.sizeof(info)))
            self.settings = self.query()
            if self.settings['inheritable'] or not self.settings['kill_on_job_close']:
                raise RuntimeError('Owned job limits/handle verification failed')
        except BaseException:
            self.close()
            raise

    @staticmethod
    def _need(result):
        if not result:
            raise C.WinError(C.get_last_error())

    def query(self):
        if not self.handle:
            raise RuntimeError('Owned job is closed')
        flags, info, returned = W.DWORD(), ExtendedLimitInformation(), W.DWORD()
        self._need(self.api.GetHandleInformation(self.handle, C.byref(flags)))
        self._need(self.api.QueryInformationJobObject(
            self.handle, JOB_OBJECT_EXTENDED_LIMIT_INFORMATION, C.byref(info),
            C.sizeof(info), C.byref(returned)))
        if returned.value != C.sizeof(info):
            raise RuntimeError('Owned job information size mismatch')
        limits = info.BasicLimitInformation.LimitFlags
        return {'anonymous': True, 'inheritable': bool(flags.value & HANDLE_FLAG_INHERIT),
                'limit_flags': limits,
                'kill_on_job_close': bool(limits & JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE),
                'extended_info_bytes': returned.value}

    def assign(self, process_handle):
        if not self.handle:
            raise RuntimeError('Owned job is closed')
        actual = W.HANDLE(int(process_handle))
        before, after = W.BOOL(), W.BOOL()
        self._need(self.api.IsProcessInJob(actual, None, C.byref(before)))
        self._need(self.api.AssignProcessToJobObject(self.handle, actual))
        self._need(self.api.IsProcessInJob(actual, self.handle, C.byref(after)))
        if not after.value:
            raise RuntimeError('Owned process job membership was not established')
        return {'in_any_job_before': bool(before.value), 'in_owned_job': bool(after.value),
                'assignment_api': 'AssignProcessToJobObject(Popen retained handle)',
                'membership_api': 'IsProcessInJob(actual process, exact owned job)'}

    def close(self):
        if self.handle:
            self._need(self.api.CloseHandle(self.handle))
            self.handle = None
