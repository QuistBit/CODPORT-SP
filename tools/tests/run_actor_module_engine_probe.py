"""Bound one general-profile Burnville launch with E29 ENGINE and fresh GAME.

This records execution, not startup/graph/campaign acceptance. Original resources
remain read-only. Raw console streams require review before publication because
an existing script diagnostic may contain original resource snippets.
"""
from console_log import console_log_path
import argparse
import base64
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import time
import zlib

from run_native_game_runtime import MemoryCounters, require_x86, windows_api

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "build/native-game-runtime/iteration-0027/windows-x86/bin/WolfSP.exe"
ENGINE_SHA = "aaefc5c664582f00ec45a274bbf694e73d73eb4d925a4e2fac20c1b9d14ea75e"
GENERAL = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0033/settings.json"
GENERAL_SHA = "d9cc353f215e0b3a109bc469631d802508816e2f9776fc21fa0a26752a00df8b"
CENSUS = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0036/campaign-module-metadata.json"
HELPER = ROOT / "tools/tests/run_native_game_runtime.py"
ORIGINAL_REFERENCE = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0034/live-capture-01.json"
ORIGINAL_REFERENCE_SHA = "b8cec9edc9961bc130be265cf59c2457f7a63c52bacdf4739b4a52b7a9ec5358"
SEALED_REPORT_SHA = "8c284b8469cb67b721fc19ce10213832470cfa9ba57ccdbd125c1b668c5e2af6"
CONTROL_SRC = "5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a"
OWNED = {
    "src/game/g_cod1_actor_module_name.h",
    "src/game/gsc_host/g_cod1_actor_bootstrap_host.inc",
    "src/game/gsc_host/g_cod1_actor_aitype_resources.inc",
    "src/game/gsc_host/g_cod1_actor_entity_hooks.inc",
    "src/game/gsc_host/g_cod1_actor_bsp_construction.inc",
}
MARKERS = ("NGR_MODULE_BEFORE_MAP", "NGR_MODULE_AFTER_MAP", "NGR_MODULE_COMPLETED")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def file_pin(path):
    path = Path(path).resolve()
    return {"path": str(path), "bytes": path.stat().st_size, "sha256": sha(path)}


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def source_binding(build_path, dll):
    build = load(build_path)
    require(build["status"] == "passed" and build["production_changed"] is True,
            "A passed fresh candidate full-build manifest is required")
    require(build["control_src_tree"] == CONTROL_SRC, "Unexpected accepted source baseline")
    require(set(build["changed_production_files"]) == OWNED, "Exact private source scope required")
    source_descriptor = build["candidate_source_receipt"]
    candidate_path = Path(source_descriptor["path"]).resolve()
    require(file_pin(candidate_path) == source_descriptor, "Refrozen candidate source receipt changed")
    candidate = load(candidate_path)
    require(candidate["source_parent"] == build["source_parent"]
            and candidate["parent_src_tree"] == CONTROL_SRC
            and candidate["candidate_src_tree"] == build["production_src_tree"]
            and candidate["candidate_full_tree_source_only"] == build["candidate_source_root_tree"]
            and set(candidate["source_paths"]) == OWNED, "Candidate/full-build source identity mismatch")
    binary = [row for row in build["binaries"] if row["name"] == "qagamex86.dll"]
    require(len(binary) == 1, "Exactly one compiled GAME output required")
    binary = binary[0]
    require(dll == Path(binary["path"]).resolve() and dll.stat().st_size == binary["bytes"]
            and sha(dll) == binary["sha256"], "GAME DLL does not match the fresh full build")
    current = {row["path"]: row for row in build["production_inputs"]}
    source_rows = {row["file"]: row for row in candidate["files"]}
    require(set(current) == OWNED and set(source_rows) == OWNED, "Five private source byte pins required")
    for relative in sorted(OWNED):
        path = ROOT / relative
        require(path.stat().st_size == source_rows[relative]["raw_bytes"]
                and sha(path) == current[relative]["sha256"] == source_rows[relative]["raw_sha256"],
                "Current source differs from compiled private input: " + relative)
    require(git("rev-parse", "HEAD:src") in (CONTROL_SRC, build["production_src_tree"]),
            "Current HEAD source is unrelated to the built candidate")
    require(set(git("diff", "--name-only", "HEAD", "--", "src").splitlines()) <= OWNED
            and set(git("ls-files", "--others", "--exclude-standard", "--", "src").splitlines()) <= OWNED,
            "Undeclared production worktree changes")
    dependency = build["actual_compiler_dependencies"]
    require(dependency["critical_GAME_inputs_verified"] == 5,
            "Full build must bind five actual GAME compiler Include inputs")
    for row in build["configuration"]:
        require(sha(ROOT / row["path"]) == row["sha256"], "Full-build recipe input changed")
    recipe = load(ROOT / "tools/windows-x86.json")["game"]
    flags = [str(flag) for group in recipe["compile"] for flag in group["flags"]] + recipe["link"]
    require(not any("fsanitize" in flag.lower() for flag in flags), "This probe requires the plain GAME recipe")
    return {"source_head": git("rev-parse", "HEAD"), "source_parent": build["source_parent"],
            "production_src_tree": build["production_src_tree"],
            "candidate_source_receipt": file_pin(candidate_path), "compiled_private_inputs": current,
            "GAME_binary": binary}


def original_pins(game):
    members = sorted((game / "Main").glob("*.pk3"), key=lambda p: p.name.lower())
    census = load(CENSUS)
    require(len(members) == 16 and {p.name for p in members} == {x["name"] for x in census["archives"]},
            "The installed original 16-PK3 Main inventory is required")
    require(sha(ORIGINAL_REFERENCE) == ORIGINAL_REFERENCE_SHA, "Published original-resource reference changed")
    records = [row["raw"] for row in load(ORIGINAL_REFERENCE) if row["role"] == "actual sealed capture report"]
    require(len(records) == 1, "Exactly one published sealed resource-reference report required")
    record = records[0]
    require(record["encoding"] == "zlib+base64" and record["bytes"] == 17040
            and record["sha256"] == SEALED_REPORT_SHA, "Pinned sealed resource-reference descriptor")
    raw = zlib.decompress(base64.b64decode(record["content"], validate=True))
    require(len(raw) == record["bytes"] and hashlib.sha256(raw).hexdigest() == SEALED_REPORT_SHA,
            "Exact published sealed resource-reference bytes")
    expected = json.loads(raw)["original_pk3"]
    require(len(expected) == 16 and len({row["name"] for row in expected}) == 16,
            "Complete unique original resource-reference inventory")
    expected = {row["name"]: row for row in expected}
    actual = [{"name": p.name, **file_pin(p)} for p in members]
    require(all(row["bytes"] == expected[row["name"]]["bytes"]
                and row["sha256"] == expected[row["name"]]["sha256"] for row in actual),
            "Original PK3 content differs from published 16-archive snapshot")
    return actual


def configuration(settings):
    require(isinstance(settings, dict) and all(isinstance(k, str) and k.replace("_", "").isalnum()
            and k.isascii() and isinstance(v, str) and v.isascii() and not any(c.isspace() for c in v)
            for k, v in settings.items()), "Frozen general profile tokens required")
    lines = ["set " + k + " " + v for k, v in settings.items()]
    lines += ["set g_cod1GscTestScript maps/burnville.gsc", "echo " + MARKERS[0],
              "spmap burnville", "echo " + MARKERS[1], "echo " + MARKERS[2], "quit"]
    return "\n".join(lines) + "\n"


def process_api():
    kernel, psapi = windows_api()
    kernel.GetProcessId.argtypes = [wintypes.HANDLE]
    kernel.GetProcessId.restype = wintypes.DWORD
    kernel.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD,
                                                wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
    kernel.QueryFullProcessImageNameW.restype = wintypes.BOOL
    return kernel, psapi


def ticks(value):
    return (value.dwHighDateTime << 32) | value.dwLowDateTime


def times(kernel, handle):
    created, exited, system, user = (wintypes.FILETIME() for _ in range(4))
    if not kernel.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited),
                                  ctypes.byref(system), ctypes.byref(user)):
        raise ctypes.WinError(ctypes.get_last_error())
    return {"creation_time_100ns": ticks(created), "exit_time_100ns": ticks(exited),
            "kernel_cpu_seconds": ticks(system) / 1e7, "user_cpu_seconds": ticks(user) / 1e7}


def identity(kernel, process, handle):
    size = wintypes.DWORD(32768)
    image = ctypes.create_unicode_buffer(size.value)
    if not kernel.QueryFullProcessImageNameW(handle, 0, image, ctypes.byref(size)):
        raise ctypes.WinError(ctypes.get_last_error())
    result = {"pid": int(kernel.GetProcessId(handle)), "image": str(Path(image.value).resolve()),
              "creation_time_100ns": times(kernel, handle)["creation_time_100ns"]}
    require(result["pid"] == process.pid and result["creation_time_100ns"] > 0, "Exact live Popen identity")
    return result


def run_owned(command, runtime, output, timeout, state):
    kernel, psapi = process_api()
    stdout, stderr = output / "stdout.log", output / "stderr.log"
    process = None
    owner = None
    timed_out = False
    started = time.perf_counter()
    state.update(command=command, cwd=str(runtime), spawned=False, reaped=False)
    with stdout.open("xb") as out, stderr.open("xb") as err:
        try:
            process = subprocess.Popen(command, cwd=runtime, stdin=subprocess.DEVNULL,
                                       stdout=out, stderr=err, creationflags=subprocess.CREATE_NO_WINDOW)
            state.update(spawned=True, pid=process.pid)
            # Keep the actual CreateProcess/Popen handle, not a later PID lookup.
            handle = wintypes.HANDLE(int(process._handle))
            owner = identity(kernel, process, handle)
            state["owner"] = owner
            require(os.path.normcase(owner["image"]) == os.path.normcase(str((runtime / "WolfSP.exe").resolve())),
                    "Owned child image mismatch")
            deadline = started + timeout
            try:
                process.wait(timeout=max(0.001, deadline - time.perf_counter()))
            except subprocess.TimeoutExpired:
                timed_out = True
                require(identity(kernel, process, handle) == owner, "Owned child identity changed before watchdog")
                process.kill()  # TerminateProcess on the exact retained Popen handle.
                process.wait(timeout=5)
            accounting = times(kernel, handle)
            require(accounting["creation_time_100ns"] == owner["creation_time_100ns"], "Accounting owner birth changed")
            memory = MemoryCounters()
            memory.cb = ctypes.sizeof(memory)
            if not psapi.GetProcessMemoryInfo(handle, ctypes.byref(memory), memory.cb):
                raise ctypes.WinError(ctypes.get_last_error())
            state.update({"owner": owner, "exit_code": process.returncode, "timed_out": timed_out,
                    "reaped": process.poll() is not None, "termination_via_owned_Popen_handle": timed_out,
                    "stop_reason": "watchdog_deadline" if timed_out else "process_exit",
                    "wall_seconds": time.perf_counter() - started, **accounting,
                    "cpu_seconds": accounting["user_cpu_seconds"] + accounting["kernel_cpu_seconds"],
                    "peak_working_set_bytes": memory.PeakWorkingSetSize,
                    "peak_pagefile_bytes": memory.PeakPagefileUsage,
                    "stdout": str(stdout), "stderr": str(stderr),
                    "measurement_scope": "Whole owned ENGINE process; startup/resource/GAME/refusal/shutdown or kill, not per-tick CPU or a performance comparison"})
            return state
        finally:
            if process is not None and process.poll() is None:
                # Even a failed identity/accounting check must not orphan our child.
                process.kill()
                process.wait(timeout=5)
                state.update(stop_reason="cleanup_after_exception", termination_via_owned_Popen_handle=True)
            state["wall_seconds"] = time.perf_counter() - started
            state["timed_out"] = timed_out
            if process is not None:
                state.update(exit_code=process.returncode, reaped=process.poll() is not None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-game", required=True, type=Path, help="installation root containing Main/*.pk3")
    parser.add_argument("--game-dll", required=True, type=Path)
    parser.add_argument("--build-manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path, help="new private run directory")
    parser.add_argument("--timeout", type=float, default=60)
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("Windows x86 ENGINE launcher only")
    if not math.isfinite(args.timeout) or not 1 <= args.timeout <= 60:
        parser.error("timeout must be finite and between 1 and 60 seconds")
    game, dll, manifest, output = (p.resolve() for p in
                                   (args.original_game, args.game_dll, args.build_manifest, args.output))
    try:
        require(not output.exists(), "Preserve existing run directory")
        for protected in (game, dll.parent, ENGINE.parent, ROOT / "src", ROOT / ".git"):
            require(not output.is_relative_to(protected) and not protected.is_relative_to(output),
                    "Output overlaps protected inputs: " + str(protected))
        require(sha(ENGINE) == ENGINE_SHA and sha(GENERAL) == GENERAL_SHA, "Frozen ENGINE/general profile changed")
        require_x86(ENGINE)
        require_x86(dll)
        binding = source_binding(manifest, dll)
        assets = original_pins(game)
        settings = load(GENERAL)
        config_text = configuration(settings)
        static_pins = [file_pin(p) for p in
                       (ENGINE, dll, manifest, GENERAL, CENSUS, ORIGINAL_REFERENCE, Path(__file__), HELPER)]
        runtime, profile = output / "runtime", output / "profile"
        config = profile / "main/ngr_module_probe.cfg"
        launch = {"dedicated": "1", "fs_basepath": str(profile), "fs_homepath": str(profile),
                  "fs_cdpath": str(game), "fs_game": "main", "vm_game": "0", "logfile": "2", "com_introplayed": "1"}
        command = [str(runtime / "WolfSP.exe")]
        for key, value in launch.items():
            command.extend(("+set", key, value))
        command.extend(("+exec", config.name))
        line_bytes = subprocess.list2cmdline(command[1:]).encode("mbcs", errors="strict")
        require(len(line_bytes) < 1024, "WinMain command line would be truncated")
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        parser.error(str(error))

    output.mkdir(parents=True, exist_ok=False)
    runtime.mkdir()
    (profile / "main").mkdir(parents=True)
    for name, source in (("WolfSP.exe", ENGINE), ("qagamex86.dll", dll)):
        shutil.copyfile(source, runtime / name)
        require(sha(source) == sha(runtime / name), "Private runtime copy mismatch")
    (profile / "main/wolfconfig.cfg").write_text("// New isolated E0038 profile.\n", encoding="ascii")
    config.write_text(config_text, encoding="ascii", newline="\n")
    report_path = output / "report.json"
    report = {"schema": 1, "started_utc": datetime.now(timezone.utc).isoformat(), "status": "PREPARED",
              "source_binding": binding, "production_src_tree": binding["production_src_tree"],
              "production_changed": True, "performance_claim": False, "startup_acceptance": False,
              "full_campaign_acceptance": False, "full_game_tick_acceptance": False,
              "graph_completion_claim": False, "ASan_graph_acceptance": False,
              "post_input_verification": False,
              "source_pins": static_pins, "original_PK3_before": assets,
              "original_resource_reference": {**file_pin(ORIGINAL_REFERENCE),
                                              "sealed_report_sha256": SEALED_REPORT_SHA,
                                              "scope": "Published original 16-PK3 byte identities only; no graph completion acceptance reused"},
              "runtime": [file_pin(runtime / name) for name in ("WolfSP.exe", "qagamex86.dll")],
              "general_settings": {"path": str(GENERAL), "sha256": GENERAL_SHA, "values": settings},
              "map": "burnville", "root_script": "maps/burnville.gsc",
              "command": command, "command_line_bytes": len(line_bytes), "cwd": str(runtime),
              "timeout_seconds": args.timeout, "config": {**file_pin(config), "text": config_text},
              "runtime_dependencies": "Uninstrumented dedicated ENGINE + plain GAME; no OpenAL or ASan runtime copied",
              "publication_requires_raw_log_review": True,
              "raw_log_review_reason": "Existing diagnostics may contain original GSC snippets; no raw console is embedded or automatically declared publishable"}
    save(report_path, report)
    exit_code = 1
    try:
        report["process"] = {}
        report["process"] = run_owned(command, runtime, output, args.timeout, report["process"])
        report["status"] = "TIMED_OUT" if report["process"]["timed_out"] else "EXECUTED"
        report["post_source_binding"] = source_binding(manifest, dll)
        require(report["post_source_binding"] == binding, "Build/source identity changed during execution")
        require([file_pin(Path(pin["path"])) for pin in static_pins] == static_pins, "Frozen probe input changed")
        report["original_PK3_after"] = original_pins(game)
        require(report["original_PK3_after"] == assets, "Original PK3 files changed")
        require(report["runtime"] == [file_pin(runtime / name) for name in ("WolfSP.exe", "qagamex86.dll")],
                "Private runtime changed")
        require(file_pin(config) == {k: v for k, v in report["config"].items() if k != "text"}, "Profile changed")
        report["post_input_verification"] = True
        if not report["process"]["timed_out"] and report["process"]["exit_code"] == 0:
            exit_code = 0
    except BaseException as error:
        report.update(status="FAILED", failure=type(error).__name__ + ": " + str(error))
    finally:
        log_paths = [output / "stdout.log", output / "stderr.log", console_log_path(profile)]
        report["raw_logs"] = [{**file_pin(p), "requires_original_snippet_review_before_publication": True}
                              for p in log_paths if p.is_file()]
        console = console_log_path(profile)
        text = console.read_bytes() if console.is_file() else b""
        report["test_command_markers"] = {mark: mark.encode("ascii") in text for mark in MARKERS}
        report["qualification_scope"] = "Raw execution/timeout only; root must source-qualify any later refusal. Marker presence or absence is not startup acceptance."
        save(report_path, report)
    print(json.dumps({"status": report["status"], "output": str(output),
                      "process_exit_code": report.get("process", {}).get("exit_code"),
                      "startup_acceptance": False, "publication_requires_raw_log_review": True}))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
