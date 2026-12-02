"""Windows x86 replay of a full renderer capture and its private guard candidate."""
import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import random
import shutil
from statistics import median
import subprocess

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[4]
EXPECTED = "5159b45fdfcecaf433722c004a8c716cb7311744424ec98aaf7676705794f303"
BOUND = HERE.parent / "renderer"
spec = importlib.util.spec_from_file_location("bounds_inputs", BOUND / "run_bounds.py")
bounds = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bounds)


def checked(command, cwd):
    proc = subprocess.run(command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, errors="replace")
    if proc.returncode:
        raise RuntimeError(proc.stdout)
    return proc.stdout


def hexdigest(data):
    return sha256(data).hexdigest()


def prepare_source(repo, folder, candidate):
    meta = json.loads((HERE / "patch.json").read_text())
    patch = HERE / "guard.patch"
    assert hexdigest(patch.read_bytes()) == meta["patch_sha256"]
    for name, row in meta["files"].items():
        text = (repo / name).read_text().encode()
        assert hexdigest(text) == row["base"], name
        destination = folder / name
        destination.parent.mkdir(exist_ok=True, parents=True)
        destination.write_bytes(text)
    if candidate:
        checked(["git", "apply", "--no-index", "--whitespace=error-all", str(patch)], folder)
        for name, row in meta["files"].items():
            assert hexdigest((folder / name).read_text().encode()) == row["candidate"], name


def compile_probe(repo, private, work, counted, repetitions):
    work.mkdir(exist_ok=True)
    renderer = repo / "src/renderer"
    for name in ("cod1_actor_assembly14.h", "cod1_actor_sealed14.h", "tr_cod1_turret_actor_submission.inc"):
        shutil.copyfile(private / "src/renderer" / name, work / name)
    for name in ("tr_cod1_turret_actor.h", "cod1_actor_bounds575.h"):
        shutil.copyfile(renderer / name, work / name)
    if counted:
        h = work / "cod1_actor_assembly14.h"
        s = h.read_text()
        mark = "static int C1AA14_TransformValid(const cv14Transform *t){"
        assert s.count(mark) == 1
        h.write_text(s.replace(mark, "static unsigned predicates;\n" + mark + "predicates++;"))
    source = (work / "tr_cod1_turret_actor_submission.inc").read_text().split("/* Scene-owned")[0]
    assert source.count("int R_CaptureCod1TurretActor(") == 1
    source = source.replace("int R_CaptureCod1TurretActor(", "__declspec(noinline) int R_CaptureCod1TurretActor(")
    fixture = (BOUND / "bounds_replay.c").read_text()
    hook = "        for(s=0;s<frame->surfaceCount;"
    assert fixture.count(hook) == 1
    fixture = fixture.replace(hook, "        CheckPublic(&seal,r,bones,header[3],frame);\n" + hook)
    fixture = fixture.replace("int main(int argc", (HERE / "verify_pose.inc").read_text() + "\nint main(int argc")
    get = "getterCount++;" if counted else ""
    prelude = '''#include "tr_local.h"
#include "tr_cod1_turret_actor.h"
trGlobals_t tr;
backEndData_t *backEndData[SMP_FRAMES];
cnsArena_t cod1ActorSkinScratch;
static unsigned getterCount;
model_t *R_GetModelByHandle(qhandle_t index){''' + get + '''return tr.models[index<1||index>=tr.numModels?0:index];}
'''
    (work / "probe.c").write_text(prelude + source + fixture)
    exe = work / "probe.exe"
    flags = ["/nologo", "/O2", "/MT", "/std:c11", "/Gy", "/fp:precise", "/D_CRT_SECURE_NO_WARNINGS",
             "/DWIN32", f"/DGUARD_COUNT={int(counted)}", f"/DGUARD_REPETITIONS={repetitions}",
             "/I" + str(work), "/I" + str(renderer)]
    (work / "build.log").write_text(checked(["cl", *flags, str(work/"probe.c"), "/Fe" + str(exe),
                                         "/link", "/OPT:REF", "/STACK:16777216"], work))
    return exe


def sample(exe, poses, assets):
    cap = assets / "capture.bin"
    if cap.exists():
        cap.unlink()
    text = checked([str(exe), str(poses)], assets)
    assert cap.stat().st_size == 818880 and hexdigest(cap.read_bytes()) == EXPECTED
    return text


def timings(text):
    rows = [list(map(int, line.split()[1:])) for line in text.splitlines() if line.startswith("timing ")]
    assert len(rows) == 6 and all(elapsed > 0 and hz > 0 and loops > 0 for elapsed,hz,loops in rows)
    return rows


def microseconds(rows):
    return sum(ticks/hz/count*1e6 for ticks,hz,count in rows)/len(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("poses", type=Path)
    ap.add_argument("pak", type=Path)
    ap.add_argument("out", type=Path, help="new private build/output directory outside the repository")
    ap.add_argument("--repo", type=Path, default=SRC)
    ap.add_argument("--blocks", type=int, default=16)
    ap.add_argument("--repetitions", type=int, default=64)
    args = ap.parse_args()
    assert args.blocks >= 4 and args.blocks % 4 == 0 and args.repetitions > 0
    repo, poses, out = args.repo.resolve(), args.poses.resolve(), args.out.resolve()
    assert not out.is_relative_to(repo) and hexdigest(poses.read_bytes()) == bounds.POSE_HASH
    out.mkdir(parents=True, exist_ok=False)
    assets = out / "assets"
    assets.mkdir()
    bounds.inputs(args.pak, assets)
    exes, result = {}, {"blocks":[], "checks":{}, "input_pose_sha256":bounds.POSE_HASH,
                         "canonical_geometry_sha256":EXPECTED, "geometry_bytes_per_process":818880}
    for arm in ("base","candidate"):
        private = out / arm
        prepare_source(repo, private, arm == "candidate")
        verify = compile_probe(repo, private, private/"counted", True, args.repetitions)
        text = sample(verify, poses, assets)
        (private / "counted/result.log").write_text(text)
        counts = [list(map(int, line.split()[1:])) for line in text.splitlines() if line.startswith("guard ")]
        assert len(counts)==6 and all(q==98 and closed==(q if arm=="candidate" else 2*q)
                                      and raw==196 and partial==171 for q,closed,raw,partial in counts)
        result["checks"][arm] = counts
        exes[arm] = compile_probe(repo, private, private/"timed", False, args.repetitions)
    for i in range(args.blocks):
        order = ("base","candidate") if i % 4 in (0,3) else ("candidate","base")
        row = {"order": list(order)}
        for arm in order:
            row[arm] = timings(sample(exes[arm], poses, assets))
        result["blocks"].append(row)
    pairs = [(microseconds(row["base"]),microseconds(row["candidate"])) for row in result["blocks"]]
    diffs = [b-a for a,b in pairs]
    # Resample balanced four-block order groups. The interval describes this run.
    groups = [diffs[i:i+4] for i in range(0,len(diffs),4)]
    rng = random.Random(13182)
    boot = sorted(median([v for group in rng.choices(groups,k=len(groups)) for v in group]) for _ in range(2000))
    result["summary"] = dict(blocks=len(pairs), repetitions=args.repetitions, base_median_us=median(a for a,b in pairs),
        candidate_median_us=median(b for a,b in pairs), paired_median_delta_us=median(diffs),
        interval_us=[boot[49],boot[1949]], candidate_faster_blocks=sum(b<a for a,b in pairs))
    result["timed_exe_sha256"] = {arm:hexdigest(path.read_bytes()) for arm,path in exes.items()}
    (out/"measurements.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result["summary"]))


if __name__ == "__main__":
    main()
