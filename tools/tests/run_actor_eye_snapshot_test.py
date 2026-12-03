"""Actual-source GetEye snapshot experiment, retaining the frozen Eye834 fixture.

No production overlay is applied. Build controls before the production change.
Only the fixture's final main name and relative includes are adapted.
"""
import argparse
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import re
import shutil

import run_actor_eye_query_test as parent
from run_native_game_runtime import measure, windows_api, require_x86, git_output, git_bytes

ROOT = parent.ROOT
HOST = parent.HOST
FIXTURE = ROOT / "tools/tests/actor_eye_query_test.c"
HEADER = ROOT / "src/qcommon/cod1_exact_bytes_r242.h"
LOOK = HOST / "g_cod1_actor_look_host.inc"
CONTROL = "static int ActorEyeSnapshots(const C1ALCall*c,const C1ALEyeSnapshot*s){return ActorLookScope((C1ALCall*)c)&&!memcmp(&s->actor,cod1Actors+c->lease.actorIndex,sizeof(s->actor))&&!memcmp(&s->body,g_entities+c->entity.slot,sizeof(s->body));}\n"
CANDIDATE = CONTROL.replace("!memcmp(&s->actor", "R242ExactATRBytesEqual(&s->actor").replace("!memcmp(&s->body", "R242ExactATRBytesEqual(&s->body")
LAYOUT = {"snapshot": 16504, "actor": 13376, "entity": 3128, "call": 104, "generic_record": 184}
COUNTER_FIELDS = {"allocations", "frees", "allocated_bytes", "live", "memcpy_bytes", "scope_checks", "fences", "buffer_checks", "lease_checks", "current_callbacks", "face_matrix", "turret_matrix", "unmounted_matrix", "angle_conversions", "prepare_calls", "fallback_calls"}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def one(text, prefix):
    rows = [json.loads(line[len(prefix):]) for line in text.splitlines() if line.startswith(prefix)]
    if len(rows) != 1 or type(rows[0]) is not dict:
        raise ValueError("Missing/duplicate " + prefix)
    return rows[0]


def edit(text, before, after):
    if text.count(before) != 1:
        raise ValueError("Nonunique Eye fixture anchor")
    changed = text.replace(before, after)
    if changed.replace(after, before) != text:
        raise ValueError("Eye fixture reverse failure")
    return changed


def relocate(text):
    changes = []
    for relative in re.findall(r'^#include "([^"]+)"', text, re.MULTILINE):
        source = FIXTURE.parent / relative
        if source.is_file():
            before = '#include "' + relative + '"'
            after = '#include "' + str(source.resolve()).replace("\\", "/") + '"'
            text = edit(text, before, after)
            changes.append((before, after))
    return text, changes


def build_command(directory, candidate=False, timing=False, asan=False):
    d = Path(directory).resolve()
    actual_look = LOOK.read_text()
    body = parent.function(actual_look, "static int ActorEyeSnapshots(")
    if body != (CANDIDATE if candidate else CONTROL):
        raise ValueError("Requested side does not match the exact actual production Snapshot body")
    head_look_raw = git_bytes("show", "HEAD:" + LOOK.relative_to(ROOT).as_posix())
    head_look = head_look_raw.decode("utf-8").replace("\r\n", "\n")
    reversed_look = edit(actual_look, CANDIDATE, CONTROL) if candidate else actual_look
    if reversed_look != head_look:
        raise ValueError("Production Look does not reverse exactly to HEAD with only the declared two predicates")
    command = parent.build_command(d, timing)
    old_main = "int main(int argc, char **argv) {"
    new_main = "int EyeSnapshotInheritedMain(int argc, char **argv) {"
    fixture = edit(FIXTURE.read_text(), old_main, new_main)
    fixture, relocations = relocate(fixture)
    (d / "eye_snapshot_parent.inc").write_text(fixture, encoding="utf-8")
    primary = d / "eye_snapshot_main.c"
    primary_text = ('#include "' + str(HEADER.resolve()).replace("\\", "/") + '"\n'
                    '#include "eye_snapshot_build.inc"\n#include "eye_snapshot_parent.inc"\n'
                    'int main(int argc,char**argv){int ok=EyeSnapshotInheritedMain(argc,argv);'
                    'if(!ok)printf("EYE_SNAPSHOT_SOURCE {\\"schema\\":1,\\"candidate\\":%s,\\"configuration\\":\\"%s\\",\\"build_id\\":\\"%s\\",\\"source_mode\\":\\"actual-production\\",\\"overlay_applied\\":false}\\n",'
                    'EYES_CANDIDATE?"true":"false",EYES_CONFIGURATION,EYES_BUILD_ID);return ok;}\n')
    primary.write_text(primary_text, encoding="utf-8")
    command[command.index(str(FIXTURE))] = str(primary)
    command[command.index("/sourceDependencies") + 1] = str(d / "actor-eye-snapshot-includes.json")
    command[command.index("/Fe:" + str(d / "actor-eye-query.exe"))] = "/Fe:" + str(d / "actor-eye-snapshot.exe")
    if asan:
        command = ["/Od" if flag == "/O2" else flag for flag in command]
        command[1:1] = ["/fsanitize=address", "/Zi"]
    proofs = []
    signatures = ("ActorLookScope", "ActorLookFence", "ActorLookPreparePose", "ActorLookTagWorld", "ActorLookTagMatrix", "ActorLookBegin", "ActorEyeSnapshots", "ActorEyeMatrixOrigin", "ActorEyeInvoke")
    for name in signatures:
        original = parent.function(LOOK.read_text(), "static int " + name + "(")
        fragment = "actor_eye_functions.inc"
        if (d / fragment).read_text().count(original) != 1:
            raise ValueError("Actual Eye body missing: " + name)
        proofs.append({"source": str(LOOK.relative_to(ROOT)), "function": name,
                       "fragment": fragment, "body": original, "normalized_sha256": digest(original)})
    parents = []
    source_paths = {FIXTURE, Path(__file__).resolve(), HEADER, LOOK}
    for name in ("actor-float-source-manifest.json", "actor-eye-source-manifest.json"):
        p = d / name
        m = json.loads(p.read_text())
        parents.append({"path": name, "sha256": sha(p), "role": "intermediate exact parent generation; final compiler inputs below"})
        source_paths.update(ROOT / row["path"] for row in m["sources"])
    compiler = Path(command[0]).resolve()
    identity = {"schema": 1, "candidate": bool(candidate), "timing": bool(timing), "asan": bool(asan),
                "configuration": "cpu-quiet" if timing else "counted", "source_mode": "actual-production", "overlay_applied": False,
                "source_head": git_output("rev-parse", "HEAD"), "source_head_src_tree": git_output("rev-parse", "HEAD:src"),
                "source_tree_meaning": "HEAD base tree; uncommitted actual production body and raw diff pinned separately",
                "production_diff_sha256": hashlib.sha256(git_bytes("diff", "--binary", "HEAD", "--", "src")).hexdigest(),
                "production_look_proof": {"actual_raw_sha256": sha(LOOK), "head_raw_sha256": hashlib.sha256(head_look_raw).hexdigest(),
                                          "reversed_normalized_sha256": digest(reversed_look), "head_normalized_sha256": digest(head_look),
                                          "exact_two_predicate_reverse": True},
                "command": command, "compiler": {"path": str(compiler), "sha256": sha(compiler)},
                "sources": [{"path": str(p.relative_to(ROOT)), "sha256": sha(p)} for p in sorted(source_paths)],
                "parents": parents, "actual_bodies": proofs, "snapshot_body": body,
                "fixture": {"source": str(FIXTURE.relative_to(ROOT)), "source_raw_sha256": sha(FIXTURE),
                            "source_normalized_sha256": digest(FIXTURE.read_text()), "main": [old_main, new_main], "include_relocations": relocations},
                "primary": {"path": primary.name, "sha256": sha(primary), "text": primary_text},
                "fragments": [{"path": p.name, "sha256": sha(p)} for p in sorted(d.glob("*.inc")) if p.name != "eye_snapshot_build.inc"],
                "scope": "actual Eye834 provider replay; full snapshots/guards/callbacks preserved; controlled ENGINE pose/resources/current, no VM/Session/fulltick claim"}
    build_id = digest(json.dumps(identity, sort_keys=True))
    (d / "eye_snapshot_build.inc").write_text(f'#define EYES_BUILD_ID "{build_id}"\n#define EYES_CANDIDATE {int(candidate)}\n#define EYES_CONFIGURATION "{identity["configuration"]}"\n', encoding="utf-8")
    (d / "actor-eye-snapshot-manifest.json").write_text(json.dumps({**identity, "build_id": build_id}, indent=2) + "\n")
    return command


def verify_inputs(directory, check_current_sources=True):
    d = Path(directory).resolve()
    path = d / "actor-eye-snapshot-manifest.json"
    m = json.loads(path.read_text())
    if digest(json.dumps({k: v for k, v in m.items() if k != "build_id"}, sort_keys=True)) != m["build_id"]:
        raise ValueError("Eye manifest identity mismatch")
    for row in m["sources"]:
        if check_current_sources and sha(ROOT / row["path"]) != row["sha256"]:
            raise ValueError("Eye source changed: " + row["path"])
    for row in m["parents"] + m["fragments"] + [m["primary"]]:
        if sha(d / row["path"]) != row["sha256"]:
            raise ValueError("Final Eye input changed: " + row["path"])
    for row in m["actual_bodies"]:
        if digest(row["body"]) != row["normalized_sha256"] or (d / row["fragment"]).read_text().count(row["body"]) != 1:
            raise ValueError("Actual compiled Eye body mismatch")
    if m["snapshot_body"] != (CANDIDATE if m["candidate"] else CONTROL):
        raise ValueError("Wrong actual Snapshot shape")
    t = (d / "eye_snapshot_parent.inc").read_text()
    for a, b in reversed(m["fixture"]["include_relocations"]):
        t = edit(t, b, a)
    a, b = m["fixture"]["main"]
    t = edit(t, b, a)
    if digest(t) != m["fixture"]["source_normalized_sha256"] or t != FIXTURE.read_text():
        raise ValueError("Frozen Eye fixture readback reverse failed")
    expected = f'#define EYES_BUILD_ID "{m["build_id"]}"\n#define EYES_CANDIDATE {int(m["candidate"])}\n#define EYES_CONFIGURATION "{m["configuration"]}"\n'
    if (d / "eye_snapshot_build.inc").read_text() != expected or (d / m["primary"]["path"]).read_text() != m["primary"]["text"]:
        raise ValueError("Compiled Eye identity changed")
    dep = d / "actor-eye-snapshot-includes.json"
    data = json.loads(dep.read_text(encoding="utf-8-sig"))
    if Path(data["Data"]["Source"]).resolve() != d / m["primary"]["path"]:
        raise ValueError("Wrong actual Eye compiler source")
    inputs = [Path(data["Data"]["Source"]), *[Path(p) for p in data["Data"]["Includes"]]]
    required = {HEADER, ROOT / "tools/tests/actor_float_query_test.c", ROOT / "src/game/g_local.h",
                *[d / p for p in ("eye_snapshot_build.inc", "eye_snapshot_parent.inc", "actor_eye_functions.inc", "actor_eye_layout.inc", "actor_eye_goals.inc", "actor_eye_world.inc")]}
    if not required.issubset({p.resolve() for p in inputs}):
        raise ValueError("Missing actual Eye compiler input")
    return {"manifest": m, "manifest_sha256": sha(path), "dependency": data, "dependency_sha256": sha(dep),
            "compiler_inputs": [{"path": str(p), "sha256": sha(p)} for p in inputs]}


def common(text, manifest=None):
    r = one(text, "EYE_SNAPSHOT_SOURCE ")
    if set(r) != {"schema", "candidate", "configuration", "build_id", "source_mode", "overlay_applied"} or type(r["schema"]) is not int or r["schema"] != 1 or type(r["candidate"]) is not bool or r["configuration"] not in ("counted", "cpu-quiet") or type(r["build_id"]) is not str or not re.fullmatch("[0-9a-f]{64}", r["build_id"]) or r["source_mode"] != "actual-production" or r["overlay_applied"] is not False:
        raise ValueError("Wrong actual Eye source receipt")
    if manifest and any(r[k] != manifest[k] for k in ("candidate", "configuration", "build_id", "source_mode", "overlay_applied")):
        raise ValueError("Eye receipt/compiler manifest mismatch")
    layout = one(text, "EYE_LAYOUT ")
    counters = one(text, "EYE_COUNTERS ")
    if layout != LAYOUT or any(type(v) is not int for v in layout.values()) or set(counters) != COUNTER_FIELDS or any(type(v) is not int or v < 0 for v in counters.values()):
        raise ValueError("Wrong Eye layout/counter schema")
    return r, layout, counters


def validate_output(text, manifest=None):
    source, layout, counters = common(text, manifest)
    if text.splitlines().count("PASS actor eye query functional_cases=834 retained_allocations=0") != 1:
        raise ValueError("Missing complete inherited Eye834 proof")
    traces = [line for line in text.splitlines() if line.startswith("TRACE ")]
    expected = ["TRACE route=0 callbacks=6 sequence=FCFCFCSFCFCrFC", "TRACE route=1 callbacks=5 sequence=FCFCTFCFCrFC", "TRACE route=2 callbacks=6 sequence=FCFCFCUFCFCrFC"]
    if traces != expected:
        raise ValueError("Eye callback order changed")
    counted = dict(zip(("allocations", "frees", "allocated_bytes", "live", "memcpy_bytes", "scope_checks", "fences", "buffer_checks", "lease_checks", "current_callbacks", "face_matrix", "turret_matrix", "unmounted_matrix", "angle_conversions", "prepare_calls", "fallback_calls"),
                       (822, 819, 13516776, 0, 13550756, 8693, 3764, 11100, 10154, 3707, 239, 239, 238, 0, 4, 2)))
    if counters != ({k: 0 for k in COUNTER_FIELDS} if source["configuration"] == "cpu-quiet" else counted):
        raise ValueError("Inherited functional Eye counters changed")
    return {"source": source, "layout": layout, "cases": 834, "traces": traces, "counters": counters}


@lru_cache(maxsize=16)
def checksum(iterations):
    h = 0
    for _ in range(iterations):
        h = ((h * 16777619) ^ 0x42D00000 ^ 0xC2080000 ^ 0x428E0000) & ((1 << 64) - 1)
    return h


def validate_benchmark_output(text, iterations, route, manifest):
    source, layout, counters = common(text, manifest)
    if type(iterations) is not int or not 1 <= iterations <= 10000000 or route not in ("face", "turret", "unmounted"):
        raise ValueError("Wrong Eye benchmark inputs")
    ri = ("face", "turret", "unmounted").index(route)
    r = one(text, "EYE_BENCHMARK ")
    if r != {"iterations": iterations, "route": ri, "checksum": checksum(iterations)} or any(type(v) is not int for v in r.values()):
        raise ValueError("Wrong exact Eye workload/checksum")
    unit = {"allocations": 1, "frees": 1, "allocated_bytes": 16504, "live": 0, "memcpy_bytes": 16580,
            "scope_checks": 13 if ri == 1 else 15, "fences": 5 if ri == 1 else 6, "buffer_checks": 17 if ri == 1 else 19,
            "lease_checks": 15 if ri == 1 else 17, "current_callbacks": 5 if ri == 1 else 6,
            "face_matrix": int(ri == 0), "turret_matrix": int(ri == 1), "unmounted_matrix": int(ri == 2),
            "angle_conversions": 0, "prepare_calls": 0, "fallback_calls": 0}
    if counters != {k: 0 if source["configuration"] == "cpu-quiet" else n * iterations for k, n in unit.items()}:
        raise ValueError("Wrong counted/quiet Eye workload path")
    return {"source": source, "layout": layout, "benchmark": r, "counters": counters}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build-dir", type=Path, required=True)
    p.add_argument("--candidate", action="store_true")
    p.add_argument("--timing", action="store_true")
    p.add_argument("--asan", action="store_true")
    p.add_argument("--build-only", action="store_true")
    a = p.parse_args()
    if os.name != "nt" or os.environ.get("VSCMD_ARG_TGT_ARCH", "").lower() != "x86" or not shutil.which("cl"):
        p.error("Use an MSVC x86 environment")
    d = a.build_dir.resolve()
    if d == ROOT or d in ROOT.parents or d.is_relative_to(ROOT / "src") or d.is_relative_to(ROOT / ".git"):
        p.error("Protected build output")
    if d.exists() and (not d.is_dir() or any(d.iterdir())):
        p.error("Build directory must be new or empty")
    d.mkdir(parents=True, exist_ok=True)
    report = {"status": "running", "steps": []}
    try:
        api = windows_api()
        command = build_command(d, a.candidate, a.timing, a.asan)
        step = measure(command, d, "compile", api)
        report["steps"].append(step)
        if step["exit_code"]:
            raise RuntimeError("Eye snapshot compilation failed")
        exe = d / "actor-eye-snapshot.exe"
        require_x86(exe)
        report["binary_sha256"] = sha(exe)
        report["inputs"] = verify_inputs(d)
        if not a.build_only:
            step = measure([str(exe)], d, "functional", api)
            report["steps"].append(step)
            if step["exit_code"] or Path(step["stderr"]).read_bytes():
                raise RuntimeError("Eye snapshot functional failure")
            report["validation"] = validate_output(Path(step["stdout"]).read_text(), report["inputs"]["manifest"])
        report["status"] = "passed"
    except BaseException as e:
        report.update(status="failed", error=type(e).__name__ + ": " + str(e))
        raise
    finally:
        (d / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print("PASS " + str(d / "report.json"))


if __name__ == "__main__":
    main()
