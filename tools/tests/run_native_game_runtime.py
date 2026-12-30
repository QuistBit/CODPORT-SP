"""Build and measure existing GAME components without a graphics client.

Run from an MSVC x86 developer environment. Measurements cover each direct
child process, including its initialization and all harness checks. The GSC
control/stack pair checks the two existing executors on one source revision.
Measurements apply to the selected production component harnesses.
"""

import argparse
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import struct
import subprocess
import sys
import time

from native_game_resource_suites import RESOURCE_SUITES


ROOT = Path(__file__).resolve().parents[2]
GSC = ROOT / "src/game/cod1_gsc"
SUITES = ("gsc-compare", "gsc-value", "gsc-storage", "gsc-frame",
          "xanim-clock", "xanim-pose", "actor-float-query", "actor-eye-query",
          "dobj-bone-query", "actor-bone-provider", "actor-face-owner", "actor-controller-storage",
          "actor-resource-storage")


class MemoryCounters(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t)]


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def measure(command, directory, label, api, *, cwd=None):
    """Keep a query handle open until final process accounting is collected."""
    kernel, psapi = api
    cwd = directory if cwd is None else cwd
    stdout = directory / (label + ".stdout.log")
    stderr = directory / (label + ".stderr.log")
    with stdout.open("xb") as out, stderr.open("xb") as err:
        start = time.perf_counter()
        process = subprocess.Popen(command, cwd=cwd, stdout=out, stderr=err)
        handle = kernel.OpenProcess(0x0400 | 0x0010, False, process.pid)
        try:
            if not handle:
                raise ctypes.WinError(ctypes.get_last_error())
            exit_code = process.wait()
            wall = time.perf_counter() - start
            created, exited, kernel_time, user_time = (wintypes.FILETIME() for _ in range(4))
            if not kernel.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited),
                                          ctypes.byref(kernel_time), ctypes.byref(user_time)):
                raise ctypes.WinError(ctypes.get_last_error())
            memory = MemoryCounters()
            memory.cb = ctypes.sizeof(memory)
            if not psapi.GetProcessMemoryInfo(handle, ctypes.byref(memory), memory.cb):
                raise ctypes.WinError(ctypes.get_last_error())
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            if handle:
                kernel.CloseHandle(handle)

    def seconds(value):
        return ((value.dwHighDateTime << 32) | value.dwLowDateTime) / 10_000_000

    user, system = seconds(user_time), seconds(kernel_time)
    return {"command": command, "cwd": str(cwd), "log_directory": str(directory), "exit_code": exit_code,
            "wall_seconds": wall, "user_cpu_seconds": user,
            "kernel_cpu_seconds": system, "cpu_seconds": user + system,
            "peak_working_set_bytes": memory.PeakWorkingSetSize,
            "peak_pagefile_bytes": memory.PeakPagefileUsage,
            "stdout": str(stdout), "stderr": str(stderr)}


def windows_api():
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
    kernel.GetProcessTimes.restype = wintypes.BOOL
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(MemoryCounters),
                                         wintypes.DWORD]
    psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
    return kernel, psapi


def sources_for(suite):
    if suite in RESOURCE_SUITES:
        name = "dobj_bone_query_test.c" if suite == "dobj-bone-witness" else "dobj_group_provider_test.c"
        return [ROOT / "tools/tests" / name]
    if suite == "actor-resource-storage":
        return [ROOT / path for path in (
            "tools/tests/actor_resource_storage_test.c", "tools/tests/run_actor_resource_storage_test.py",
            "tools/tests/actor_float_query_test.c", "tools/tests/run_actor_float_query_test.py",
            "src/game/gsc_host/g_cod1_actor_generic_host.inc", "src/game/gsc_host/g_cod1_actor_xanim.inc",
            "src/game/gsc_host/g_cod1_actor_notify_names.inc", "src/game/gsc_host/g_cod1_turret_host.inc",
            "src/game/gsc_host/g_cod1_turret_animation_bank.inc")]
    if suite == "actor-controller-storage":
        return [ROOT / path for path in (
            "tools/tests/actor_controller_storage_test.c", "tools/tests/run_actor_controller_storage_test.py",
            "tools/tests/actor_float_query_test.c", "tools/tests/run_actor_float_query_test.py",
            "tools/tests/run_actor_eye_query_test.py", "src/game/gsc_host/g_cod1_entity_host.c",
            "src/game/gsc_host/g_cod1_actor_scripted_controller.inc",
            "src/game/gsc_host/g_cod1_actor_notify_names.inc")]
    if suite == "actor-face-owner":
        return [ROOT / path for path in (
            "tools/tests/actor_face_owner_test.c", "tools/tests/run_actor_face_owner_test.py",
            "tools/tests/actor_float_query_test.c", "tools/tests/run_actor_float_query_test.py",
            "tools/tests/run_actor_eye_query_test.py", "src/game/gsc_host/g_cod1_actor_face_tags.inc",
            "src/game/gsc_host/g_cod1_actor_generic_host.inc", "src/game/gsc_host/g_cod1_actor_goal.inc")]
    if suite == "actor-bone-provider":
        return [ROOT / path for path in (
            "tools/tests/actor_bone_provider_test.c", "tools/tests/run_actor_bone_provider_test.py",
            "tools/tests/actor_float_query_test.c", "tools/tests/run_actor_float_query_test.py",
            "tools/tests/run_actor_eye_query_test.py", "src/game/gsc_host/g_cod1_actor_dobj_bones.h",
            "src/game/gsc_host/g_cod1_actor_group_bones.inc", "src/qcommon/cod1_dobj_bone_query.h")]
    if suite == "actor-eye-query":
        return [ROOT / path for path in (
            "tools/tests/actor_eye_query_test.c", "tools/tests/run_actor_eye_query_test.py",
            "tools/tests/actor_float_query_test.c", "tools/tests/run_actor_float_query_test.py",
            "src/game/gsc_host/g_cod1_actor_registry.inc", "src/game/gsc_host/g_cod1_entity_host.c",
            "src/game/gsc_host/g_cod1_actor_goal.inc", "src/game/gsc_host/g_cod1_actor_look_host.inc",
            "src/game/gsc_host/g_cod1_actor_face_tags.inc", "src/game/gsc_host/g_cod1_actor_unmounted_tags.inc",
            "src/game/gsc_host/g_cod1_turret_actor_tags.inc", "src/qcommon/cod1_actor_tags14.h")]
    if suite == "actor-float-query":
        return [ROOT / path for path in (
            "tools/tests/actor_float_query_test.c",
            "tools/tests/run_actor_float_query_test.py",
            "src/game/gsc_host/g_cod1_actor_float.inc",
            "src/game/gsc_host/g_cod1_actor_registry.inc",
            "src/game/gsc_host/g_cod1_ai_array_host.inc",
            "src/game/g_cod1_actor.h", "src/game/g_local.h")]
    if suite == "gsc-compare":
        return [ROOT / "tools/tests/gsc_stack_compare.c", GSC / "gsc_fixture.c",
                GSC / "gsc_session.c", GSC / "gsc_native_imports.c"]
    if suite.startswith("gsc-"):
        name = suite.removeprefix("gsc-")
        return [ROOT / f"tools/tests/gsc_stack_{name}_test.c",
                GSC / "gsc_native_imports.c", GSC / "gsc_session.c"]
    return [ROOT / ("tools/tests/" + suite.replace("-", "_") + "_test.c")]


def require_x86(path):
    with path.open("rb") as image:
        if image.read(2) != b"MZ":
            raise RuntimeError(f"Missing DOS header in {path}")
        image.seek(0x3C)
        image.seek(struct.unpack("<I", image.read(4))[0])
        if image.read(4) != b"PE\0\0" or image.read(2) != b"\x4c\x01":
            raise RuntimeError(f"Expected a Windows x86 PE image: {path}")


def git_bytes(*arguments):
    environment = os.environ.copy()
    # The PowerShell vcvars importer can omit empty injected values, such as
    # credential.helper. Preserve each configured key and its empty value.
    for index in range(int(environment.get("GIT_CONFIG_COUNT", "0"))):
        environment.setdefault(f"GIT_CONFIG_VALUE_{index}", "")
    return subprocess.check_output(["git", *arguments], cwd=ROOT, env=environment)


def git_output(*arguments):
    return git_bytes(*arguments).decode("utf-8").strip()


def run_suites(options, compiler, report, api):
    selected = options.suite or (*SUITES, *(RESOURCE_SUITES if options.main else ()))
    executables = {}
    for suite in selected:
        directory = options.build_dir / suite
        directory.mkdir()
        executable = directory / (suite + ".exe")
        sources = sources_for(suite)
        if suite == "actor-eye-query":
            from run_actor_eye_query_test import build_command
            command = build_command(directory)
        elif suite == "actor-float-query":
            from run_actor_float_query_test import build_command
            command = build_command(directory)
        elif suite == "actor-bone-provider":
            from run_actor_bone_provider_test import build_command
            command = build_command(directory)
        elif suite == "actor-face-owner":
            from run_actor_face_owner_test import build_command
            command = build_command(directory)
        elif suite == "actor-controller-storage":
            from run_actor_controller_storage_test import build_command
            command = build_command(directory)
        elif suite == "actor-resource-storage":
            from run_actor_resource_storage_test import build_command
            command = build_command(directory)
        else:
            command = [compiler, "/nologo", "/std:c11", "/O2", "/Gy", "/fp:precise",
                       "/D_CRT_SECURE_NO_WARNINGS", "/I" + str(ROOT / "src/qcommon"),
                       *map(str, sources), "/Fe:" + str(executable),
                       "/link", "/OPT:REF", "/STACK:8388608"]
            if suite == "dobj-bone-query" or suite in RESOURCE_SUITES:
                command[command.index("/link"):command.index("/link")] = [
                    "/sourceDependencies", str(directory / "dobj-bone-includes.json")]
        build = measure(command, directory, "compile", api)
        build.update(suite=suite, phase="compile")
        report["steps"].append(build)
        if build["exit_code"]:
            raise RuntimeError(f"Compilation failed for {suite}; see {build['stdout']}")
        require_x86(executable)
        report["binaries"].append({"suite": suite, "path": str(executable),
                                   "sha256": sha256(executable),
                                   "sources": [{"path": str(path.relative_to(ROOT)),
                                                "sha256": sha256(path)} for path in sources]})
        executables[suite] = executable
    with ExitStack() as resources:
        run_compiled_suites(options, report, api, selected, executables, resources)


def run_compiled_suites(options, report, api, selected, executables, resources):
    from native_game_resource_suites import prepare_resources, verify_output
    prepared = {}
    for suite in selected:
        if suite in RESOURCE_SUITES:
            executable = executables[suite]
            prepared[suite] = resources.enter_context(prepare_resources(
                suite, options.main, executable, executable.parent, report, measure, api))
    for suite in selected:
        executable = executables[suite]
        directory = executable.parent
        for round_index in range(options.rounds):
            backends = ("control", "stack") if round_index % 2 == 0 else ("stack", "control")
            if suite != "gsc-compare":
                backends = (None,)
            for backend in backends:
                label = f"run-{round_index + 1:02d}" + ("-" + backend if backend else "")
                arguments = prepared[suite]["arguments"] if suite in prepared else ([backend] if backend else [])
                run = measure([str(executable), *arguments], directory, label, api,
                              cwd=prepared[suite]["cwd"] if suite in prepared else directory)
                run.update(suite=suite, phase="run", round=round_index + 1, backend=backend)
                report["steps"].append(run)
                if run["exit_code"]:
                    raise RuntimeError(f"Regression failed for {suite}; see {run['stderr']}")
                if suite in prepared:
                    try:
                        run["acceptance"] = verify_output(suite, Path(run["stdout"]).read_text(encoding="utf-8"))
                    except Exception as error:
                        run["acceptance"] = {"passed": False, "error": str(error)}
                        raise
        print(f"PASS {suite}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, default=ROOT / "build/native-game-runtime",
                        help="new or empty directory for retained binaries and logs")
    parser.add_argument("--output", type=Path, help="JSON report path; default BUILD_DIR/report.json")
    parser.add_argument("--rounds", type=int, default=4,
                        help="positive repetitions per component; alternate GSC pair order")
    parser.add_argument("--main", type=Path, help="original Main with PK3; adds two resource suites to the default set")
    parser.add_argument("--suite", action="append", choices=SUITES + RESOURCE_SUITES,
                        help="select a component; repeat to select several (default 13, or 15 with --main)")
    options = parser.parse_args()
    if options.rounds < 1:
        parser.error("--rounds must be positive")
    if options.suite and len(set(options.suite)) != len(options.suite):
        parser.error("--suite entries must be distinct")
    if options.suite and any(suite in RESOURCE_SUITES for suite in options.suite) and options.main is None:
        parser.error("original-resource suites require explicit --main")
    if options.main is not None:
        from native_game_resource_suites import validate_main
        try:
            options.main = validate_main(options.main)
        except ValueError as error:
            parser.error(str(error))
    if os.name != "nt" or os.environ.get("VSCMD_ARG_TGT_ARCH") != "x86":
        parser.error("use an MSVC x86 developer environment on Windows")
    compiler = shutil.which("cl")
    if not compiler:
        parser.error("MSVC cl.exe was not found")
    options.build_dir = options.build_dir.resolve()
    if options.build_dir == ROOT or options.build_dir in ROOT.parents:
        parser.error("--build-dir must not be the repository or one of its parents")
    if options.build_dir.is_relative_to(ROOT / ".git"):
        parser.error("--build-dir must not be inside .git")
    if options.build_dir.exists() and (not options.build_dir.is_dir() or any(options.build_dir.iterdir())):
        parser.error("--build-dir must be new or empty; existing files are kept")
    options.output = (options.output or options.build_dir / "report.json").resolve()
    if options.main is not None:
        installation = options.main.parent if options.main.name.lower() == "main" else options.main
        if any(path == installation or path.is_relative_to(installation) for path in (options.build_dir, options.output)):
            parser.error("build/output paths must stay outside the original game installation")
    if options.output.exists():
        parser.error("--output already exists; choose a new report path")
    report = {"schema_version": 2, "status": "running",
              "started_utc": datetime.now(timezone.utc).isoformat(),
              "source_sha": git_output("rev-parse", "HEAD"),
              "source_status": git_output("status", "--porcelain"),
              "source_diff_sha256": hashlib.sha256(
                  git_bytes("diff", "--binary", "HEAD", "--", "src", "tools/tests")).hexdigest(),
              "source_diff_scope": "tracked changes under src and tools/tests",
              "driver_sha256": sha256(Path(__file__)),
              "resource_helper_sha256": sha256(Path(__file__).with_name("native_game_resource_suites.py")),
              "main": str(options.main) if options.main else None,
              "environment": {"os": platform.platform(), "cpu": platform.processor(),
                              "logical_cpu_count": os.cpu_count(), "python": sys.version,
                              "compiler": compiler, "target": "x86",
                              "msvc_version": os.environ.get("VCToolsVersion"),
                              "windows_sdk": os.environ.get("WindowsSDKVersion")},
              "rounds": options.rounds, "steps": [], "binaries": [], "resource_inputs": [],
              "measurement_scope": "direct child process, including initialization and all checks",
              "limitations": ["Component runs do not execute a complete GAME server tick.",
                              "Compiler/linker descendants are excluded from compile CPU accounting.",
                              "GSC control/stack are existing executors on the same source revision.",
                              "VPS scheduling can increase wall time without increasing process CPU."]}
    options.build_dir.mkdir(parents=True, exist_ok=True)
    try:
        run_suites(options, compiler, report, windows_api())
        report["status"] = "passed"
    except (Exception, KeyboardInterrupt) as error:
        report["status"] = "failed"
        report["error"] = f"{type(error).__name__}: {error}"
        print(report["error"], file=sys.stderr)
    finally:
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        options.output.parent.mkdir(parents=True, exist_ok=True)
        with options.output.open("x", encoding="utf-8") as destination:
            json.dump(report, destination, indent=2)
            destination.write("\n")
        print(f"{report['status'].upper()} {options.output}", flush=True)
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
