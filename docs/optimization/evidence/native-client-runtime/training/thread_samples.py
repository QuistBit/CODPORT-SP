"""Read primary-thread CPU counters and PID-filtered GPU engine counters of a private Windows test process."""
import ctypes as C
from ctypes import wintypes as W
import json
import time


class Value(C.Structure):
    _fields_ = [("status", W.DWORD), ("number", C.c_double)]


class GpuCounter:
    def __init__(self, pid):
        self.pdh = C.WinDLL("pdh")
        self.query = W.HANDLE()
        self.handles = []
        self.paths = []
        self.status = []
        self.pid = pid
        rc = self.pdh.PdhOpenQueryW(None, None, C.byref(self.query))
        if rc:
            self.status.append(("open", rc))

    def discover(self):
        if not self.query or self.handles:
            return
        pattern = f"\\GPU Engine(pid_{self.pid}_*)\\Utilization Percentage"
        n = W.DWORD(0)
        expand = self.pdh.PdhExpandWildCardPathW
        rc = expand(None, pattern, None, C.byref(n), 0)
        if n.value == 0 or n.value > 131072:
            self.status.append(("expand", int(rc)))
            return
        buf = C.create_unicode_buffer(n.value)
        rc = expand(None, pattern, buf, C.byref(n), 0)
        if rc:
            self.status.append(("expand", int(rc)))
            return
        for path in buf[:].split("\0"):
            if not path:
                continue
            counter = W.HANDLE()
            rc = self.pdh.PdhAddCounterW(self.query, path, None, C.byref(counter))
            if not rc:
                self.handles.append(counter)
                self.paths.append(path)
            else:
                self.status.append(("add", int(rc)))

    def sample(self):
        if not self.handles or self.pdh.PdhCollectQueryData(self.query):
            return None
        values = []
        for pointer in self.handles:
            val = Value()
            rc = self.pdh.PdhGetFormattedCounterValue(pointer, 0x200, None, C.byref(val))
            values.append(round(val.number, 3) if not rc and val.status in (0, 1) else None)
        return values

    def close(self):
        if self.query:
            self.pdh.PdhCloseQuery(self.query)


def capture(pid, tid, output, stop, period=.05):
    k = C.WinDLL("kernel32", use_last_error=True)
    k.OpenThread.restype = W.HANDLE
    thread = k.OpenThread(0x0800, False, tid)
    if not thread:
        raise C.WinError(C.get_last_error())
    values = [C.c_ulonglong() for _ in range(5)]
    create, end, kernel, user, cycles = values
    gpu_rows = []
    gpu = GpuCounter(pid)
    next_gpu = time.perf_counter_ns() + 6_000_000_000
    try:
        with (output / "thread-times.jsonl").open("w", buffering=8192) as f:
            while not stop.is_set():
                q = time.perf_counter_ns()
                if not (k.GetThreadTimes(W.HANDLE(thread), *(C.byref(v) for v in values[:4]))
                        and k.QueryThreadCycleTime(W.HANDLE(thread), C.byref(cycles))):
                    break
                f.write(json.dumps([q, kernel.value, user.value, cycles.value])+"\n")
                if q >= next_gpu:
                    gpu.discover()
                    gpu_rows.append([q, gpu.sample(), time.perf_counter_ns()])
                    next_gpu = q + 1_000_000_000
                stop.wait(period)
    finally:
        gpu.close()
        k.CloseHandle(W.HANDLE(thread))
        (output / "gpu.json").write_text(json.dumps({"pid": pid, "tid": tid,
            "method":"PDH GPU Engine PID matched instances, percent / instance",
            "paths":gpu.paths,"errors":gpu.status, "samples":gpu_rows}), encoding="utf8")
