"""Capture an ordinary, interactive Training run in an isolated Windows profile."""
import argparse
import ctypes as c
from ctypes import wintypes as w
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import time
import zipfile

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from console_log import console_log_path

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = ROOT / "docs/optimization/evidence/native-actor-runtime/stage-1"
MARKERS = {"training": b"server: training", "diary": b"openpregamemenu",
           "here": b"z:        here.", "m1": b"z:        got2carbine",
           "intro": b"server: us_intro", "voice": b"alias=us_introbrief_foley1"}


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def launch_settings(profile, assets, actor_events, native_anim, native_dobj=None, shared_dobj=None,
                    shared_compare=None, shared_render=None, frame_smoothing=None):
    spec = json.loads((EVIDENCE / "control.json").read_text())
    command = {"fs_basepath": profile, "fs_homepath": profile, "fs_cdpath": assets,
               **spec["settings"]}
    config = dict(spec["runtime_settings"])
    if frame_smoothing is not None:
        command["sv_framerate_smoothing"] = frame_smoothing
    if actor_events:
        config.update(g_debugMove=int(actor_events), cg_debugAnim=1)
    if native_dobj is not None:
        if native_dobj and native_anim == 0:
            raise ValueError("Native server DObj queries require the native animation tree")
        if native_dobj:
            native_anim = 1
        config["g_cod1NativeDObj"] = native_dobj
    if native_anim is not None:
        command["g_cod1NativeAnimTree"] = native_anim
    if shared_dobj is not None:
        config["g_cod1SharedDObj"] = shared_dobj
    if shared_render is not None:
        config["cg_cod1SharedDObjRender"] = shared_render
    if shared_compare is not None:
        if "g_cod1NativeAnimTree" in command:
            config["g_cod1NativeAnimTree"] = command.pop("g_cod1NativeAnimTree")
        command["cg_cod1SharedDObjCompare"] = shared_compare
    # The engine reserves the first of 32 command slots for text before '+'.
    # Keep +spmap in its own slot even with native-tree diagnostics enabled.
    config["cg_debugEvents"] = command.pop("cg_debugEvents")
    return command, config


class MemoryCounters(c.Structure):
    _fields_ = [("cb", w.DWORD), ("faults", w.DWORD)] + [
        (name, c.c_size_t) for name in ("peak_ws", "ws", "peak_pool", "pool",
        "peak_np", "np", "commit", "peak_commit", "private")]


class ProcessEntry(c.Structure):
    _fields_ = [("size", w.DWORD), ("usage", w.DWORD), ("pid", w.DWORD),
                ("heap", c.c_size_t), ("module", w.DWORD), ("threads", w.DWORD),
                ("parent", w.DWORD), ("priority", w.LONG), ("flags", w.DWORD),
                ("exe", w.WCHAR * 260)]


def function(dll, name, result, *args):
    fn = getattr(dll, name)
    fn.restype, fn.argtypes = result, args
    return fn


class Sampler:
    def __init__(self):
        k = c.WinDLL("kernel32", use_last_error=True)
        ps = c.WinDLL("psapi", use_last_error=True)
        ptr = c.POINTER(c.c_longlong)
        self.clock = function(k, "QueryPerformanceCounter", w.BOOL, ptr)
        frequency = c.c_longlong()
        if not function(k, "QueryPerformanceFrequency", w.BOOL, ptr)(c.byref(frequency)):
            raise c.WinError(c.get_last_error())
        self.hz = frequency.value
        self.open_process = function(k, "OpenProcess", w.HANDLE, w.DWORD, w.BOOL, w.DWORD)
        self.close = function(k, "CloseHandle", w.BOOL, w.HANDLE)
        self.memory = function(ps, "GetProcessMemoryInfo", w.BOOL, w.HANDLE,
                               c.POINTER(MemoryCounters), w.DWORD)
        self.system_times = function(k, "GetSystemTimes", w.BOOL, ptr, ptr, ptr)
        self.process_times = function(k, "GetProcessTimes", w.BOOL, w.HANDLE, ptr, ptr, ptr, ptr)
        self.snapshot = function(k, "CreateToolhelp32Snapshot", w.HANDLE, w.DWORD, w.DWORD)
        self.first = function(k, "Process32FirstW", w.BOOL, w.HANDLE, c.POINTER(ProcessEntry))
        self.next = function(k, "Process32NextW", w.BOOL, w.HANDLE, c.POINTER(ProcessEntry))

    def now_ns(self):
        raw = c.c_longlong()
        if not self.clock(c.byref(raw)):
            raise c.WinError(c.get_last_error())
        return raw.value * 1_000_000_000 // self.hz

    def games(self):
        snapshot = self.snapshot(2, 0)  # TH32CS_SNAPPROCESS
        if snapshot == c.c_void_p(-1).value:
            raise c.WinError(c.get_last_error())
        entry, pids = ProcessEntry(), []
        entry.size = c.sizeof(entry)
        try:
            ok = self.first(snapshot, c.byref(entry))
            if not ok:
                raise c.WinError(c.get_last_error())
            while ok:
                if entry.exe.lower() == "wolfsp.exe":
                    pids.append(entry.pid)
                ok = self.next(snapshot, c.byref(entry))
            if c.get_last_error() != 18:  # ERROR_NO_MORE_FILES
                raise c.WinError(c.get_last_error())
            return pids
        finally:
            self.close(snapshot)

    def record(self, proc, output):
        cpu, mem, pids, markers = [], [], [], {}
        pending, offset = b"", 0
        log = console_log_path(output / "profile")
        h = self.open_process(0x410, False, proc.pid)  # QUERY_INFORMATION | VM_READ
        if not h:
            raise c.WinError(c.get_last_error())
        try:
            while proc.poll() is None:
                stamp = self.now_ns()
                if not pids or stamp - pids[-1][0] >= 2_000_000_000:
                    pids.append((stamp, self.games()))
                values = [c.c_longlong() for _ in range(7)]
                ptrs = [c.byref(v) for v in values]
                if self.system_times(*ptrs[:3]) and self.process_times(h, *ptrs[3:]):
                    cpu.append([stamp] + [values[i].value for i in (0, 1, 2, 5, 6)])
                counters = MemoryCounters()
                counters.cb = c.sizeof(counters)
                if self.memory(h, c.byref(counters), counters.cb):
                    mem.append([stamp, counters.ws, counters.peak_ws, counters.private,
                                counters.peak_commit])
                selected_log = console_log_path(output / "profile")
                if selected_log != log:
                    log, pending, offset = selected_log, b"", 0
                if log.exists():
                    with log.open("rb") as stream:
                        stream.seek(offset)
                        data = pending + stream.read()
                        offset = stream.tell()
                    lines = data.lower().split(b"\n")
                    pending = lines.pop()
                    for line in lines:
                        for name, token in MARKERS.items():
                            if name not in markers and token in line:
                                markers[name] = stamp
                time.sleep(.25)
        finally:
            self.close(h)
            save(output / "pid-observer.json", pids)
            save(output / "cpu.json", {"columns": ["qpc_ns", "system_idle",
                 "system_kernel_incl_idle", "system_user", "game_kernel", "game_user"],
                 "samples": cpu})
            save(output / "memory.json", {"columns": ["qpc_ns", "working_set", "peak_working_set",
                 "private_usage", "peak_commit"], "samples": mem, "markers": markers})
        if any(other != proc.pid for _, live in pids for other in live):
            raise ValueError("Two WolfSP processes overlapped during this measurement")
        if not cpu or not mem:
            raise ValueError("Windows did not provide process measurements")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--frame-smoothing", type=int, choices=(0, 1),
                    help="select the Stage 6 server scheduler for this process")
    ap.add_argument("--engine-bin", type=Path, required=True, help="observed build's bin directory")
    ap.add_argument("--game", type=Path, required=True, help="selected qagamex86.dll")
    ap.add_argument("--assets", type=Path, required=True, help="retail installation containing main/pak*.pk3")
    ap.add_argument("--output", type=Path, required=True, help="new run directory")
    ap.add_argument("--actor-events", type=int, nargs="?", const=1, default=0, choices=(1, 2),
                    help="log route and animation diagnostics; level 2 includes command details")
    ap.add_argument("--native-anim", type=int, choices=(0, 1),
                    help="select the campaign animation-tree implementation")
    ap.add_argument("--native-dobj", type=int, choices=(0, 1),
                    help="select the server bone query implementation (1 enables the native tree)")
    ap.add_argument("--shared-dobj", type=int, choices=(0, 1),
                    help="select the local SP shared DObj path before the level starts")
    ap.add_argument("--shared-compare", type=int, choices=(0, 1),
                    help="enable same-input numerical comparisons in the shared path")
    ap.add_argument("--shared-render", type=int, choices=(0, 1),
                    help="submit the independent local DObj pose for source and scripted actors")
    args = ap.parse_args()
    if args.native_dobj and args.native_anim == 0:
        ap.error("--native-dobj 1 requires --native-anim 1")
    if os.name != "nt":
        ap.error("Windows is required")
    sampler = Sampler()
    if sampler.games():
        ap.error("A WolfSP process is already running")
    assets, output = args.assets.resolve(), args.output.resolve()
    if output.exists():
        ap.error("Choose a new output directory")
    hashes = json.loads((EVIDENCE / "stock-script-hashes.json").read_text())
    for name, expected in hashes.items():
        archive, member = name.split("/", 1)
        with zipfile.ZipFile(assets / "main" / archive) as pk3:
            if hashlib.sha256(pk3.read(member)).hexdigest() != expected:
                ap.error("Retail script hash mismatch for " + name)
    modules = {name: args.engine_bin / name for name in ("WolfSP.exe", "cgamex86.dll", "uix86.dll")}
    modules["qagamex86.dll"] = args.game
    if (args.engine_bin / "soft_oal.dll").exists():
        modules["soft_oal.dll"] = args.engine_bin / "soft_oal.dll"
    for path in modules.values():
        if not path.is_file():
            ap.error("Missing module " + str(path))
    bin_dir, profile = output / "bin", output / "profile"
    bin_dir.mkdir(parents=True)
    main_dir = profile / "main"
    main_dir.mkdir(parents=True)
    for name, path in modules.items():
        shutil.copy2(path, bin_dir / name)
    save(output / "modules.json", {name: hashlib.sha256((bin_dir / name).read_bytes()).hexdigest()
                                   for name in modules})
    cfg = main_dir / "wolfconfig.cfg"
    shutil.copy2(ROOT / "packaging/windows/wolfconfig.cfg", cfg)
    settings, config = launch_settings(profile, assets, args.actor_events, args.native_anim,
                                      args.native_dobj, args.shared_dobj, args.shared_compare, args.shared_render,
                                      args.frame_smoothing)
    with cfg.open("a", encoding="ascii") as f:
        f.write('\nbind f "+activate"\nbind F9 "exec course_action.cfg"\n')
        for name, value in config.items():
            f.write(f"set {name} {value}\n")
        if args.shared_dobj is not None:
            f.write("g_cod1SharedDObj\n")
        if args.shared_render is not None:
            f.write("cg_cod1SharedDObjRender\n")
        if args.frame_smoothing is not None:
            f.write("sv_framerate_smoothing\ng_cod1GscStackVm\n")
        if args.shared_compare is not None:
            f.write("cg_cod1SharedDObjCompare\n")
    save(output / "profile-settings.json", config)
    argv = [str(bin_dir / "WolfSP.exe")]
    for name, value in settings.items():
        argv.extend(["+set", name, str(value)])
    argv.extend(["+spmap", "training"])
    save(output / "args.json", argv)
    trace = str(output / "timestamps.bin")
    if len(trace.encode("mbcs")) >= 260 or trace.encode("mbcs").decode("mbcs") != trace:
        ap.error("The recorder requires an ANSI-representable output path under MAX_PATH")
    env = dict(os.environ, CODPORT_ACTOR_TRACE=trace, ALSOFT_LOGFILE=str(output / "audio.log"))
    env.pop("COD1_PRIVATE_POINTER", None)  # real mouse input
    start = sampler.now_ns()
    with subprocess.Popen(argv, cwd=bin_dir, env=env) as proc:
        save(output / "launch.json", {"pid": proc.pid, "start_qpc_ns": start})
        print("Play Training, continue to us_intro, then quit normally.", flush=True)
        sampler.record(proc, output)
    if proc.returncode:
        raise SystemExit("Game exited with code " + str(proc.returncode))
    if not Path(trace).is_file():
        raise SystemExit("No timestamps.bin. Verify that this WolfSP.exe includes observer.patch.")


if __name__ == "__main__":
    main()
