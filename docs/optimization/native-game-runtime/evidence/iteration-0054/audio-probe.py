"""Bounded real WinMM playback probe; writes metadata only, never installs devices."""
import argparse
import ctypes as C
from ctypes import wintypes as W
import json
import math
import struct
import sys
import time


class Format(C.Structure):
    _pack_ = 2
    _fields_ = [("tag", W.WORD), ("channels", W.WORD), ("rate", W.DWORD),
                ("bytes_rate", W.DWORD), ("align", W.WORD),
                ("bits", W.WORD), ("extra", W.WORD)]


class Header(C.Structure):
    _fields_ = [("data", C.c_void_p), ("length", W.DWORD),
                ("recorded", W.DWORD), ("user", C.c_size_t),
                ("flags", W.DWORD), ("loops", W.DWORD),
                ("next", C.c_void_p), ("reserved", C.c_size_t)]


class Caps(C.Structure):
    _fields_ = [("mid", W.WORD), ("pid", W.WORD), ("version", W.DWORD),
                ("name", W.WCHAR * 32), ("formats", W.DWORD),
                ("channels", W.WORD), ("reserved", W.WORD), ("support", W.DWORD)]


parser = argparse.ArgumentParser()
parser.add_argument("--device-index", type=int, default=-1)
args = parser.parse_args()
mm = C.WinDLL("winmm", use_last_error=True)
mm.waveOutGetNumDevs.restype = W.UINT
mm.waveOutGetDevCapsW.argtypes = [C.c_size_t, C.POINTER(Caps), W.UINT]
mm.waveOutOpen.argtypes = [C.POINTER(C.c_void_p), W.UINT, C.POINTER(Format),
                           C.c_size_t, C.c_size_t, W.DWORD]
for operation in ("PrepareHeader", "Write", "UnprepareHeader"):
    getattr(mm, "waveOut" + operation).argtypes = [C.c_void_p, C.POINTER(Header), W.UINT]
mm.waveOutReset.argtypes = [C.c_void_p]
mm.waveOutClose.argtypes = [C.c_void_p]
result = {"probe": "real_winmm_pcm", "device_index": args.device_index,
          "out_count": mm.waveOutGetNumDevs(),
          "input_count": mm.waveInGetNumDevs(), "devices": [], "calls": {}}
kernel = C.WinDLL("kernel32", use_last_error=True)
wts = C.WinDLL("wtsapi32", use_last_error=True)
wts.WTSQuerySessionInformationW.argtypes = [C.c_void_p, W.DWORD, C.c_int,
                                           C.POINTER(C.c_void_p), C.POINTER(W.DWORD)]
wts.WTSFreeMemory.argtypes = [C.c_void_p]
session = W.DWORD()
if kernel.ProcessIdToSessionId(kernel.GetCurrentProcessId(), C.byref(session)):
    result["session_id"] = session.value
    ptr, size = C.c_void_p(), W.DWORD()
    if wts.WTSQuerySessionInformationW(None, session.value, 8, C.byref(ptr), C.byref(size)):
        try:
            if size.value >= C.sizeof(W.DWORD):
                result["wts_connect_state"] = C.cast(ptr, C.POINTER(W.DWORD)).contents.value
        finally:
            wts.WTSFreeMemory(ptr)
for index in range(result["out_count"]):
    caps = Caps()
    code = mm.waveOutGetDevCapsW(index, C.byref(caps), C.sizeof(caps))
    result["devices"].append({"index": index, "code": code, "name": caps.name,
                              "channels": caps.channels, "formats": caps.formats})
handle = C.c_void_p()
fmt = Format(1, 2, 44100, 176400, 4, 16, 0)
pcm = b"".join(struct.pack("<hh", *([int(1200 * math.sin(2 * math.pi * 440 * n / 44100))] * 2))
               for n in range(4410))
buffer = C.create_string_buffer(pcm)
header = Header(C.addressof(buffer), len(pcm))
prepared = False
completed = False
try:
    code = result["calls"]["open"] = mm.waveOutOpen(C.byref(handle), args.device_index & 0xFFFFFFFF, C.byref(fmt), 0, 0, 0)
    if code == 0:
        code = result["calls"]["prepare"] = mm.waveOutPrepareHeader(handle, C.byref(header), C.sizeof(header))
        prepared = code == 0
        if prepared:
            code = result["calls"]["write"] = mm.waveOutWrite(handle, C.byref(header), C.sizeof(header))
            deadline = time.monotonic() + 5
            while code == 0 and not (header.flags & 1) and time.monotonic() < deadline:
                time.sleep(0.01)
            completed = code == 0 and bool(header.flags & 1)
finally:
    if handle.value:
        if not completed:
            result["calls"]["reset"] = mm.waveOutReset(handle)
        if prepared:
            result["calls"]["unprepare"] = mm.waveOutUnprepareHeader(handle, C.byref(header), C.sizeof(header))
        result["calls"]["close"] = mm.waveOutClose(handle)
result.update(completed=completed, format={"rate": 44100, "bits": 16, "channels": 2},
              frames=4410, header_size=C.sizeof(Header), format_size=C.sizeof(Format))
result["passed"] = completed and all(code == 0 for code in result["calls"].values())
print(json.dumps(result, indent=2))
sys.exit(0 if result["passed"] else 1)
