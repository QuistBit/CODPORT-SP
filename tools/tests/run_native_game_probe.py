"""Bound the existing dedicated graph probe; never create a player or alter GSC.

Windows x86 ENGINE/GAME are supplied by --runtime. Original PK3 stay in --game;
all generated files go into a new --output directory. A stage receipt is separate
from process exit status and does not attest a full campaign or GAME tick.
"""

from console_log import console_log_path
import argparse
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from run_native_game_runtime import (MemoryCounters, ROOT, git_output, require_x86,
                                     sha256, windows_api)


def stages(text):
    publication = re.search(
        r"pre-player graph published receipt=(\d+) nodes=(\d+) links=(\d+) BeginRefs=(\d+)", text)
    check_pattern = r"graph after continuation nodes=(\d+) links=(\d+) BeginRefs=(\d+) target_status=(-?\d+)"
    before_continue, separator, after_continue = text.partition("NGR_PROBE_BEFORE_CONTINUE")
    checks = lambda part: [dict(zip(("nodes", "links", "begin_refs", "target_status"), map(int, row)))
                           for row in re.findall(check_pattern, part)]
    return {
        "early_program_compiled": "program compiled before BSP allocation" in text,
        "native_constructors_complete": "native constructors complete" in text,
        "graph_publication": (dict(zip(("receipt", "nodes", "links", "begin_refs"),
                                       map(int, publication.groups()))) if publication else None),
        "session_started": bool(re.search(r"\[GSC R77\] started at game time \d+ms", text)),
        "continuation_invoked": bool(separator),
        "continuation_refused": bool(separator and re.search(r"\[GSC R77\] start failed:", after_continue)),
        "graph_checks_before_continue": checks(before_continue),
        "graph_checks_after_continue": checks(after_continue),
        "commands_completed": "NGR_PROBE_COMPLETED" in after_continue,
        "refusals": [line for line in text.splitlines()
                     if "[GSC" in line and re.search(r"refus|failed|skipped|stopped|missing", line, re.I)],
        "diagnostics": [line for line in text.splitlines()
                        if re.search(r"refus|failed|fatal|error|can't open|unavailable", line, re.I)],
        "full_campaign_acceptance": False,
        "full_game_tick_acceptance": False,
    }


def outcome(result, exit_code, timed_out):
    publication = result["graph_publication"]
    graph_ok = bool(result["early_program_compiled"] and result["native_constructors_complete"]
                    and publication and publication["receipt"] > 0 and publication["nodes"] > 0)
    completed = graph_ok and result["commands_completed"] and exit_code == 0 and not timed_out
    if timed_out:
        return "WATCHDOG_TERMINATED", False
    if not completed:
        return "STARTUP_INCOMPLETE", False
    if result["continuation_refused"]:
        return "GRAPH_PUBLISHED_CONTINUATION_REFUSED", True
    if result["session_started"]:
        return "GRAPH_PUBLISHED_SESSION_STARTED", True
    return "GRAPH_PUBLISHED_CONTINUATION_UNCONFIRMED", True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", required=True, type=Path, help="directory with WolfSP.exe and qagamex86.dll")
    parser.add_argument("--game", required=True, type=Path, help="original installation containing Main/*.pk3")
    parser.add_argument("--output", required=True, type=Path, help="new isolated run directory")
    parser.add_argument("--timeout", type=float, default=120, help="wall watchdog, seconds")
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("this launch harness requires Windows")
    if not 1 <= args.timeout <= 600:
        parser.error("timeout must be between 1 and 600 seconds")
    runtime, game, output = (p.resolve() for p in (args.runtime, args.game, args.output))
    if output.is_relative_to(game) or output.is_relative_to(runtime):
        parser.error("output must be outside the original installation and runtime directory")
    binaries = [runtime / name for name in ("WolfSP.exe", "qagamex86.dll")]
    for path in binaries:
        require_x86(path)
    pk3 = sorted((game / "Main").glob("*.pk3"))
    if not pk3 or not (game / "Main/pak0.pk3").is_file():
        parser.error("original Main/pak0.pk3 and PK3 resources are required")
    output.mkdir(parents=True, exist_ok=False)
    profile = output / "profile"
    (profile / "main").mkdir(parents=True)
    config = ROOT / "main/training_player.cfg"
    shutil.copyfile(config, profile / "main/training_player.cfg")
    probe_config = profile / "main/native_game_probe.cfg"
    probe_config.write_text(
        "exec training_player.cfg\n"
        "set logfile 2\nset developer_script 0\nset sv_fps 20\n"
        "set g_cod1CampaignProfile 0\nset g_cod1GscClientStartup 0\n"
        "set g_cod1GscGraphStartup 2\n"
        "spmap training\necho NGR_PROBE_BEFORE_PREPARE\n"
        "cod1_graph_prepare\ncod1_graph_check\necho NGR_PROBE_BEFORE_CONTINUE\n"
        "cod1_graph_continue\nwait 10\ncod1_graph_check\n"
        "echo NGR_PROBE_COMPLETED\nquit\n", encoding="ascii")
    settings = {"dedicated": "1", "fs_basepath": str(profile), "fs_homepath": str(profile),
                "fs_cdpath": str(game), "fs_game": "main", "vm_game": "0",
                "logfile": "2", "com_introplayed": "1"}
    command = [str(binaries[0])]
    for key, value in settings.items():
        command.extend(("+set", key, value))
    command.extend(("+exec", probe_config.name))
    # WinMain stores lpCmdLine in MAX_STRING_CHARS (1024), excluding the EXE.
    command_bytes = subprocess.list2cmdline(command[1:]).encode("mbcs")
    if len(command_bytes) >= 1024:
        parser.error("engine command line would be truncated (1024-byte WinMain buffer)")
    started = datetime.now(timezone.utc).isoformat()
    runner_hash = sha256(Path(__file__))
    binary_receipts = [{"path": str(p), "sha256": sha256(p)} for p in binaries]
    kernel, psapi = windows_api()
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = 0
    handle = None
    process = None
    timed_out = False
    begin = time.perf_counter()
    try:
        with (output / "stdout.log").open("xb") as out, (output / "stderr.log").open("xb") as err:
            process = subprocess.Popen(command, cwd=runtime, stdout=out, stderr=err,
                                       startupinfo=startup, creationflags=subprocess.CREATE_NO_WINDOW)
            handle = kernel.OpenProcess(0x0400 | 0x0010, False, process.pid)
            if not handle:
                raise ctypes.WinError(ctypes.get_last_error())
            try:
                process.wait(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                process.kill()
                process.wait()
            wall = time.perf_counter() - begin
            created, exited, system, user = (wintypes.FILETIME() for _ in range(4))
            if not kernel.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited),
                                          ctypes.byref(system), ctypes.byref(user)):
                raise ctypes.WinError(ctypes.get_last_error())
            memory = MemoryCounters()
            memory.cb = ctypes.sizeof(memory)
            if not psapi.GetProcessMemoryInfo(handle, ctypes.byref(memory), memory.cb):
                raise ctypes.WinError(ctypes.get_last_error())
    finally:
        if process and process.poll() is None:
            process.kill()
            process.wait()
        if handle:
            kernel.CloseHandle(handle)
    console = console_log_path(profile)
    text = console.read_text(encoding="utf-8", errors="replace") if console.exists() else ""
    result = stages(text)
    status, completed = outcome(result, process.returncode, timed_out)
    seconds = lambda ft: ((ft.dwHighDateTime << 32) | ft.dwLowDateTime) / 10_000_000
    report = {
        "schema": 1, "started_utc": started, "status": status,
        "scope": "existing dedicated graph probe; no player, full campaign, or full-tick acceptance",
        "source_head": git_output("rev-parse", "HEAD"),
        "source_tree": git_output("rev-parse", "HEAD:src"),
        "runner_sha256": runner_hash,
        "runtime": binary_receipts,
        "original_pk3": [{"name": p.name, "bytes": p.stat().st_size} for p in pk3],
        "configuration": [{"path": str(p), "sha256": sha256(p), "text": p.read_text()}
                          for p in (profile / "main/training_player.cfg", probe_config)],
        "process": {"command": command, "command_line_bytes": len(command_bytes), "cwd": str(runtime),
                    "pid": process.pid, "exit_code": process.returncode, "timed_out": timed_out,
                    "wall_seconds": wall, "user_cpu_seconds": seconds(user),
                    "kernel_cpu_seconds": seconds(system), "cpu_seconds": seconds(user) + seconds(system),
                    "peak_working_set_bytes": memory.PeakWorkingSetSize,
                    "peak_pagefile_bytes": memory.PeakPagefileUsage},
        "console": {"path": str(console), "sha256": sha256(console) if console.exists() else None,
                    "bytes": console.stat().st_size if console.exists() else 0},
        "stages": result,
    }
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": status, "exit_code": process.returncode, "stages": result,
                      "report": str(output / "report.json")}, indent=2))
    return 0 if completed else 1


if __name__ == "__main__":
    raise SystemExit(main())
