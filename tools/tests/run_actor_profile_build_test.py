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
                    ["--campaign", "--actor-no-memory"], ["--campaign", "--campaign-route"],
                    ["--voice-trace"]):
        error = io.StringIO()
        with patch.object(sys, "argv", ["build_windows.py", *options]), contextlib.redirect_stderr(error):
            try:
                builder.main()
            except SystemExit as exc:
                required = "--campaign" if "--voice-trace" in options else "--actor-profile"
                check(exc.code == 2 and required in error.getvalue(), str(options))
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


def check_recipe(builder, build, options, msvc, *, campaign=True):
    measured = "--actor-profile" in options
    inputs = build / "obj/inputs"
    overlay = inputs / "actor-profile"
    compile_calls, link_calls, headers = [], [], set()
    renderer_groups = set()
    renderer_sources = set()
    tr_header = "src/renderer/tr_local.h"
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
            tracing = "--voice-trace" in options and name in MODULES
            check(args.count("/DCOD1_VOICE_TRACE=1") == int(tracing), ("trace flag", name, label))
            # A different group must never restore a shorter command
            # ring, a displaced client_t, or a stale public game API.
            for rel in ("src/client/client.h", "src/server/server.h", "src/qcommon/qcommon.h",
                        "src/game/cod1_precache.h", "src/game/g_cod1_gsc_test.h",
                        "src/game/q_shared.h", "src/game/bg_cod1_entity_limits.h",
                        "src/game/bg_cod1_script_sound.h", "src/game/bg_cod1_script_sound_packet.h",
                        "src/game/bg_cod1_sound_notify.h"):
                live = ROOT / "tools/source-revisions/campaign" / rel
                wanted = live if live.is_file() else ROOT / rel
                if measured and (overlay / rel).is_file():
                    wanted = overlay / rel
                check((inputs / rel).read_bytes() == wanted.read_bytes(), (rel, name, label))
            # Both launchers use one actor and renderer ABI. Missing either
            # file used to leave a successful campaign build but break Training.
            for rel in ("src/cgame/cg_cod1_render_test.h", "src/game/g_public.h"):
                if not measured:
                    check((inputs / rel).read_bytes() == (ROOT / "tools/source-revisions/campaign" / rel).read_bytes(),
                          ("shared module sources", campaign, rel, label))
            if name == "renderer":
                index = int(label.split("-")[-1])
                renderer_groups.add(index)
                renderer_sources.update(Path(arg).name for arg in args if arg.endswith(".c"))
                selected = ROOT / tr_header
                candidate = ROOT / "tools/source-revisions/campaign" / tr_header
                if candidate.is_file():
                    selected = candidate
                if measured and (overlay / tr_header).is_file():
                    selected = overlay / tr_header
                check((inputs / tr_header).read_bytes() == selected.read_bytes(),
                      ("renderer sort and surface ABI", campaign, label))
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
                        check((inputs / SOUND).read_bytes() == (overlay / SOUND).read_bytes(),
                              "118C must not discard the selected campaign sound header")
                        headers.add("shared")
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
        profile_flags = ["--campaign"] if campaign else []
        stack.enter_context(patch.object(sys, "argv", ["build_windows.py", *profile_flags,
                                                       "--output", str(build), *options]))
        if not msvc:
            stack.enter_context(patch.dict(os.environ, {"VSCMD_ARG_TGT_ARCH": "x86"}))
            stack.enter_context(patch.object(builder.shutil, "which", lambda tool: tool))
        builder.main()
    arena = build / "bin/main/maps"
    launcher = build / "Play-Actor-Benchmark.cmd"
    check(launcher.is_file() == campaign, "campaign-only launcher")
    check((arena / "actor_benchmark.bsp").is_file() == campaign, "campaign-only arena")
    check((arena / "actor_benchmark.gsc").is_file() == campaign, "campaign-only scenario")
    if campaign:
        raw = (ROOT / "tools/actor_benchmark/actor_benchmark.gsc").read_bytes()
        check((arena / "actor_benchmark.gsc").read_bytes() == raw.replace(b"\r\n", b"\n"), "scenario revision")
        text = launcher.read_text("ascii")
        check("+spmap actor_benchmark" in text and "+set ab_exit 0" in text and
              "+set ab_batch 0" in text and "ui_e0337ClickPregame" not in text, "manual benchmark controls")
        check("ui_e0337ClickPregame" not in (build / "Play-Pathfinder.cmd").read_text("ascii"),
              "no private UI dependency")
    check(renderer_groups == set(range(len(recipe["renderer"]["compile"]))), "renderer groups")
    check({"tr_main.c", "tr_shader.c", "tr_surface.c", "tr_backend.c"} <= renderer_sources,
          "renderer sort and surface users")
    modules = sorted(MODULES) if measured else []
    check(sorted(compile_calls) == modules == sorted(link_calls), "module coverage")
    check(overlay.exists() == measured, "overlay isolation")
    if not measured:
        check(not (inputs / "src/qcommon/c1perf.h").exists(), "unexpected profiler")
        return
    check(headers == {"inputs", "frame", "game", "cgame", "shared"}, "header coverage")
    metadata = json.loads((overlay / "profile.json").read_text("ascii"))
    check(metadata["hot"] == ("--actor-hot" in options), "hot probes")
    check(metadata["memory"] == ("--actor-no-memory" not in options), "memory probes")
    route = "--campaign-route" in options
    check(("campaign_input" in metadata) == route, "campaign route metadata")
    for path, marker in (("client/cl_input.c", b"C1RouteClient(cmd);"),
                         ("server/sv_client.c", b"C1RouteAccepted(cl,cmd);"),
                         ("game/g_main.c", b"(unsigned)randomSeed!=g_profileMapSeed")):
        check(((inputs / "src" / path).read_bytes().count(marker)) == int(route), path)
        if route:
            check(path in metadata["inputs"], ("missing input", path))
    table = (overlay / "table.h").read_text("ascii")
    check(table.startswith(f'#define C1_SITE_COUNT {len(metadata["sites"])}\n'), "site count")
    print("verified", len(metadata["inputs"]), "sources and", len(metadata["sites"]), "sites")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--msvc", action="store_true", help="Compile and link probes using x86 MSVC")
    args = parser.parse_args()
    builder = load_builder(ROOT / "tools/build_windows.py")
    check_flags(builder)
    with tempfile.TemporaryDirectory() as output:
        check_recipe(builder, Path(output).resolve(), [], args.msvc, campaign=False)
    for options in ([], ["--actor-profile"], ["--actor-profile", "--actor-hot", "--actor-no-memory"],
                    ["--actor-profile", "--campaign-route"], ["--voice-trace"]):
        with tempfile.TemporaryDirectory() as output:
            check_recipe(builder, Path(output).resolve(), options, args.msvc)
    print("PASS actor profile Windows recipes")


if __name__ == "__main__":
    main()
