"""Whole production stance adapter over full GAME fixture records.

Actual registry/lease, stance data and path selector are retained; VM/Session
admission and graph flags are controlled leaves. Snapshot assignments are not
reported as explicit memcpy traffic. No resource loading or full tick claim.
"""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import tempfile

import run_actor_float_query_test as base
from run_native_game_runtime import measure, windows_api, require_x86, git_output, git_bytes

ROOT = base.ROOT
# Standalone Win32 GAME. Four allocation-owned suppression planes add
# 4 * 40 bytes to the Actor and to the frame's embedded Actor snapshot.
ACTOR_BYTES = 13536
FRAME_BYTES = 17056


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_command(directory, timing=False, asan=False):
    directory = Path(directory).resolve()
    command = base.build_command(directory, timing)
    source = ROOT / "src/game/gsc_host/g_cod1_r243_stance.inc"
    body = source.read_text(encoding="utf-8")
    fragment = base.includes(body, source)
    restored = fragment
    for relative in re.findall(r'^#include "([^"]+)"', body, re.MULTILINE):
        full = str((source.parent / relative).resolve()).replace("\\", "/")
        restored = restored.replace('#include "' + full + '"', '#include "' + relative + '"')
    if restored != body:
        raise ValueError("Whole stance include reverse proof failed")
    (directory / "actor_stance_query.inc").write_text(fragment, encoding="utf-8")
    command[command.index(str(ROOT / "tools/tests/actor_float_query_test.c"))] = str(ROOT / "tools/tests/actor_stance_query_test.c")
    command[command.index("/sourceDependencies") + 1] = str(directory / "actor-stance-includes.json")
    command[command.index("/Fe:" + str(directory / "actor-float-query.exe"))] = "/Fe:" + str(directory / "actor-stance-query.exe")
    if asan:
        command = ["/Od" if flag == "/O2" else flag for flag in command]
        command[1:1] = ["/fsanitize=address", "/Zi"]
    compiler = Path(shutil.which(command[0]) or command[0])
    paths = [source, ROOT / "src/game/cod1_gsc/stance-data.h", ROOT / "src/game/cod1_gsc/stance-profile.h",
             ROOT / "src/qcommon/cod1_actor_path_stance14.h", ROOT / "tools/tests/actor_stance_query_test.c", Path(__file__)]
    identity = {"timing": bool(timing), "asan": bool(asan), "configuration": "quiet" if timing else "counted",
                "command": command, "compiler": {"path": str(compiler), "sha256": sha(compiler)},
                "source_head": git_output("rev-parse", "HEAD"), "source_tree": git_output("rev-parse", "HEAD:src"), "target_arch": os.environ.get("VSCMD_ARG_TGT_ARCH"),
                "tracked_diff_sha256": hashlib.sha256(git_bytes("diff", "--binary", "HEAD", "--", "src", "tools/tests")).hexdigest(),
                "sources": [{"path": str(p.relative_to(ROOT)), "sha256": sha(p)} for p in paths],
                "fragments": [{"path": p.name, "sha256": sha(p)} for p in sorted(directory.glob("*.inc"))]}
    build_id = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    (directory / "stance_build.inc").write_text(f'#define STANCE_BUILD_ID "{build_id}"\n#define STANCE_CONFIGURATION "{identity["configuration"]}"\n', encoding="utf-8")
    digest = lambda text: hashlib.sha256(text.encode()).hexdigest()
    manifest = {"schema": 1, "scope": __doc__, **identity, "build_id": build_id,
                "body_proof": {"source_sha256": digest(body), "generated_sha256": digest(fragment), "stripped_sha256": digest(restored), "exact_match": True,
                               "normalization": "UTF-8 universal-newline text; only #include paths relocated"}}
    (directory / "actor-stance-source-manifest.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    return command


def receipt(text, prefix):
    lines = [line[len(prefix):] for line in text.splitlines() if line.startswith(prefix)]
    if len(lines) != 1:
        raise ValueError("Missing or duplicate " + prefix)
    value = json.loads(lines[0])
    if type(value) is not dict:
        raise ValueError("Expected receipt object")
    return value


def integers(value, keys):
    if set(value) != set(keys) or any(type(value[k]) is not int or value[k] < 0 for k in keys):
        raise ValueError("Wrong integer receipt")


def common(text, timing=None, build_id=None):
    layout = receipt(text, "STANCE_LAYOUT ")
    integers(layout, ("actor", "entity", "sentient", "lease", "request", "reply", "frame", "actors"))
    if layout["actor"] != ACTOR_BYTES or layout["entity"] != 3128 or layout["sentient"] != 152 or layout["actors"] != 32 or layout["reply"] != 4 or layout["lease"] != 40 or layout["request"] != 80 or layout["frame"] != FRAME_BYTES:
        raise ValueError("Wrong actual GAME layout")
    counters = receipt(text, "STANCE_COUNTERS ")
    integers(counters, ("allocations", "allocation_failures", "live", "zero_calls", "zero_bytes", "frame_zero_bytes", "frees", "allocated_bytes", "copy_calls", "copy_bytes", "lease_checks", "current_calls", "buffer_checks", "exact_calls", "exact_bytes", "flag_calls", "queries", "accepted"))
    if timing and any(counters.values()):
        raise ValueError("Quiet observations must be zero")
    return layout, counters


def validate_output(text):
    layout, counters = common(text)
    result = receipt(text, "STANCE_RESULT ")
    fields = {"schema", "configuration", "build_id", "cases", "read_cases", "read_accepted", "read_allowed", "read_refused", "setter_cases"}
    if set(result) != fields or result["configuration"] not in ("counted", "quiet") or type(result["build_id"]) is not str or not re.fullmatch("[0-9a-f]{64}", result["build_id"]):
        raise ValueError("Wrong stance result identity")
    integers({k:v for k,v in result.items() if k not in ("configuration", "build_id")}, fields-{"configuration", "build_id"})
    if (result["schema"], result["cases"], result["read_cases"], result["read_accepted"], result["read_allowed"], result["read_refused"], result["setter_cases"]) != (1,336,192,156,60,36,12):
        raise ValueError("Wrong stance functional coverage")
    if text.splitlines().count("PASS actor stance query") != 1:
        raise ValueError("Missing stance PASS")
    if result["configuration"] == "quiet" and any(counters.values()):
        raise ValueError("Quiet observations must be zero")
    if result["configuration"] == "counted" and (counters["queries"] != 336 or counters["accepted"] != 227 or counters["allocation_failures"] != 1 or counters["live"] != 0 or counters["flag_calls"] != 7):
        raise ValueError("Wrong functional operation accounting")
    return {"result": result, "layout": layout, "counters": counters}


def validate_benchmark_output(text, n, mode, actors, timing, build_id):
    if type(n) is not int or not 1 <= n <= 10000000 or mode not in ("read", "setter") or type(actors) is not int or actors not in (1,32) or type(timing) is not bool or type(build_id) is not str or not re.fullmatch("[0-9a-f]{64}",build_id):
        raise ValueError("Invalid benchmark protocol parameters")
    layout, counters = common(text, timing, build_id)
    result = receipt(text, "STANCE_BENCHMARK ")
    keys = {"schema", "configuration", "build_id", "iterations", "mode", "actors", "accepted", "allowed", "checksum"}
    if set(result) != keys or result["configuration"] != ("quiet" if timing else "counted") or result["build_id"] != build_id or result["mode"] != mode:
        raise ValueError("Wrong stance benchmark identity")
    integers({k:v for k,v in result.items() if k not in ("configuration", "build_id", "mode")}, keys-{"configuration", "build_id", "mode"})
    checksum = allowed = 0
    masks = (1,3,7,5) if mode == "setter" else (0,1,3,7)
    for i in range(n):
        mask = masks[(i//actors)%4]
        yes = 1 if mode == "setter" else int(mask != 0)
        allowed += yes
        checksum = ((checksum*16777619) ^ (yes | (mask<<8) | (1<<16))) & ((1<<64)-1)
    if (result["schema"],result["iterations"],result["actors"],result["accepted"],result["allowed"],result["checksum"]) != (1,n,actors,n,allowed,checksum):
        raise ValueError("Stance benchmark oracle mismatch")
    if not timing:
        if counters["queries"] != n or counters["accepted"] != n or counters["allocations"] != n or counters["frees"] != n or counters["allocated_bytes"] != n*layout["frame"] or counters["flag_calls"]:
            raise ValueError("Stance operation accounting mismatch")
        leases, currents, exacts = (5,5,8) if mode == "read" else (4,4,6)
        expected = {"allocation_failures":0,"live":0,"zero_calls":n*(1+leases),"zero_bytes":n*(layout["frame"]+leases*layout["lease"]),"frame_zero_bytes":n*layout["frame"],"copy_calls":0,"copy_bytes":0,
                    "lease_checks":n*leases,"current_calls":n*currents,"buffer_checks":n*2,"exact_calls":n*exacts,"exact_bytes":n*(exacts//2)*(layout["actor"]+layout["entity"])}
        if any(counters[k] != value for k,value in expected.items()):
            raise ValueError("Stance counted branch formula mismatch")
    return {"result": result, "layout": layout, "counters": counters}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path)
    parser.add_argument("--build-only", action="store_true")
    parser.add_argument("--timing", action="store_true")
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    if os.name != "nt" or os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() != "x86" or not shutil.which("cl"):
        parser.error("use MSVC x86 developer environment")
    if args.build_only and not args.build_dir:
        parser.error("--build-only requires --build-dir")
    with tempfile.TemporaryDirectory(prefix="stance-build-") as temporary:
        directory = (args.build_dir or Path(temporary)).resolve()
        if directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
            parser.error("build directory must be new or empty")
        if directory == ROOT or directory in ROOT.parents or directory.is_relative_to(ROOT/"src") or directory.is_relative_to(ROOT/".git"):
            parser.error("choose a build directory outside source/Git metadata")
        directory.mkdir(parents=True, exist_ok=True)
        report = {"status": "running", "steps": []}
        try:
            api = windows_api(); command = build_command(directory, args.timing, args.asan)
            step = measure(command, directory, "compile", api);report["steps"].append(step)
            if step["exit_code"]: raise RuntimeError("Stance compilation failed")
            exe = directory/"actor-stance-query.exe";require_x86(exe);report["binary_sha256"] = sha(exe)
            dep = directory/"actor-stance-includes.json";dependencies=json.loads(dep.read_text(encoding="utf-8-sig"));report["dependencies_sha256"] = sha(dep)
            if Path(dependencies["Data"]["Source"]).resolve() != (ROOT/"tools/tests/actor_stance_query_test.c").resolve(): raise ValueError("Wrong compiler source")
            included = {Path(p).resolve() for p in dependencies["Data"]["Includes"]}
            if not {ROOT/"src/game/g_local.h", ROOT/"src/game/g_cod1_actor.h", ROOT/"src/game/cod1_gsc/stance-data.h", ROOT/"src/qcommon/cod1_actor_path_stance14.h"}.issubset(included): raise ValueError("Missing actual GAME/stance compiler headers")
            if not args.build_only:
                step = measure([str(exe)], directory, "functional", api);report["steps"].append(step)
                if step["exit_code"] or Path(step["stderr"]).read_bytes(): raise RuntimeError("Stance functional replay failed")
                report["functional"] = validate_output(Path(step["stdout"]).read_text())
                manifest=json.loads((directory/"actor-stance-source-manifest.json").read_text())
                if report["functional"]["result"]["build_id"] != manifest["build_id"] or report["functional"]["result"]["configuration"] != manifest["configuration"]: raise ValueError("Functional build identity mismatch")
            report["status"] = "passed"
        except BaseException as error:
            report.update(status="failed", error=f"{type(error).__name__}: {error}");raise
        finally:
            (directory/"report.json").write_text(json.dumps(report,indent=2)+"\n")
        print(f"PASS {directory/'report.json'}")


if __name__ == "__main__": main()
