"""Smoke-test Windows campaign profiling without launching the game.

Checks the real staging, per-object header resets and link recipes. By default
only the MSVC tools are omitted. --msvc additionally builds and links three
standalone x86 probes using the exact generated compile arguments.
"""
import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
PROFILE_SOURCE = "actor-profile/c1perf.c"
MODULES = {"wolf", "game", "cgame"}
SOUND = "src/game/bg_cod1_script_sound.h"


def load_builder(path):
    spec = importlib.util.spec_from_file_location("build_windows", path)
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    return builder


def check(ok, where):
    if not ok:
        raise AssertionError(where)


def check_flags(builder):
    for options in (["--actor-profile"], ["--campaign", "--actor-hot"],
                    ["--campaign", "--actor-no-memory"]):
        error = io.StringIO()
        with patch.object(sys, "argv", ["build_windows.py", *options]), contextlib.redirect_stderr(error):
            try:
                builder.main()
            except SystemExit as exc:
                check(exc.code == 2 and "--actor-profile" in error.getvalue(), str(options))
            else:
                raise AssertionError(f"accepted invalid options: {options}")


def native_probe(run, args, folder, inputs, name):
    """Compile the measured host and forwarders. No game source is linked."""
    run("cl.exe", args, folder, "compile-actor-probe")
    entry = folder / "test_profile_api.c"
    if name == "wolf":
        code = 'int main(void) { C1Perf_Close(); return 0; }\n'
        link = ["/SUBSYSTEM:CONSOLE", "/OUT:test_profile_api.exe"]
    else:
        code = '__declspec(dllexport) void test_profile_api(void) {\n' \
               '    C1Perf_Begin(0, -1); C1Perf_End();\n}\n'
        link = ["/DLL", "/OUT:test_profile_api.dll"]
    entry.write_text('#include "c1perf.h"\n' + code, encoding="ascii")
    run("cl.exe", ["/nologo", "/c", "/MT", "/TC", "/O2",
                   "/I" + str(inputs / "src/qcommon"), str(entry)], folder, "compile-test-api")
    run("link.exe", ["/nologo", "/MACHINE:X86", "/LTCG", *link,
                     "test_profile_api.obj", "c1perf.obj"], folder, "link-test-api")


def check_recipe(builder, build, options, msvc):
    measured = "--actor-profile" in options
    inputs = build / "obj/inputs"
    overlay = inputs / "actor-profile"
    compile_calls, link_calls, headers = [], [], set()
    real_run = builder.run
    recipe = json.loads((ROOT / "tools/windows-x86.json").read_text("utf8"))

    execute = builder.subprocess.run

    def trace_stage(command, *args, **kwargs):
        if str(ROOT / "tools/actor_benchmark/instrument.py") not in command:
            return execute(command, *args, **kwargs)
        check(command[command.index("--root") + 1] == str(inputs), "staged source root")
        result = execute(command, *args, **kwargs)
        table = json.loads((overlay / "profile.json").read_text("ascii"))
        for path, digest in table["inputs"].items():
            check(digest == hashlib.sha256((inputs / "src" / path).read_bytes()).hexdigest(), path)
        headers.add("inputs")
        return result

    def observe(tool, args, directory, label):
        name = directory.name
        if tool == "cl.exe":
            shim = str(inputs / PROFILE_SOURCE) in args
            check(("/DC1PERF_MODULE=1" in args) == (shim and name != "wolf"), (name, label))
            if shim:
                compile_calls.append(name)
                check(measured and name in MODULES, name)
                check(("/GL" in args) == (name == "game"), name + " optimization")
                if msvc:
                    native_probe(real_run, args, directory, inputs, name)
            if measured:
                if str(inputs / "src/qcommon/common.c") in args:
                    check(b"C1Perf_Frame(" in (inputs / "src/qcommon/common.c").read_bytes(), "frame")
                    headers.add("frame")
                if name == "wolf" and not shim:
                    group = recipe[name]["compile"][int(label.split("-")[-1])]
                    if group.get("headers") == "118C":
                        pinned = ROOT / "tools/source-revisions/118C/game/bg_cod1_script_sound.h"
                        check((inputs / SOUND).read_bytes() == pinned.read_bytes(), "pinned 118C")
                        headers.add("pinned")
                if name in ("game", "cgame") and not shim:
                    check((inputs / SOUND).read_bytes() == (overlay / SOUND).read_bytes(),
                          f"{name} must restore the instrumented sound header")
                    headers.add(name)
        else:
            count = args.count(str(directory / "c1perf.obj"))
            check(count == int(measured and name in MODULES), "link " + name)
            if count:
                link_calls.append(name)

    with contextlib.ExitStack() as stack:
        stack.enter_context(patch.object(builder, "run", observe))
        stack.enter_context(patch.object(builder.subprocess, "run", trace_stage))
        stack.enter_context(patch.object(sys, "argv", ["build_windows.py", "--campaign",
                                                       "--output", str(build), *options]))
        if not msvc:
            stack.enter_context(patch.dict(os.environ, {"VSCMD_ARG_TGT_ARCH": "x86"}))
            stack.enter_context(patch.object(builder.shutil, "which", lambda tool: tool))
        builder.main()
    modules = sorted(MODULES) if measured else []
    check(sorted(compile_calls) == modules == sorted(link_calls), "module coverage")
    check(overlay.exists() == measured, "overlay isolation")
    if not measured:
        check(not (inputs / "src/qcommon/c1perf.h").exists(), "unexpected profiler")
        return
    check(headers == {"inputs", "frame", "game", "cgame", "pinned"}, "header coverage")
    metadata = json.loads((overlay / "profile.json").read_text("ascii"))
    check(metadata["hot"] == ("--actor-hot" in options), "hot probes")
    check(metadata["memory"] == ("--actor-no-memory" not in options), "memory probes")
    table = (overlay / "table.h").read_text("ascii")
    check(table.startswith(f'#define C1_SITE_COUNT {len(metadata["sites"])}\n'), "site count")
    print("verified", len(metadata["inputs"]), "sources and", len(metadata["sites"]), "sites")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--msvc", action="store_true", help="Compile and link probes using x86 MSVC")
    args = parser.parse_args()
    builder = load_builder(ROOT / "tools/build_windows.py")
    check_flags(builder)
    for options in ([], ["--actor-profile"], ["--actor-profile", "--actor-hot", "--actor-no-memory"]):
        with tempfile.TemporaryDirectory() as output:
            check_recipe(builder, Path(output).resolve(), options, args.msvc)
    print("PASS actor profile Windows recipes")


if __name__ == "__main__":
    main()
