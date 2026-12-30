"""Recheck archived four-map comparisons using only published text observations.

    python -B tools/actor_benchmark/retail_reference.py --root . --runtime build/native-campaign-runtime

The optional --runtime points to port run directories containing console.log.
The program doesn't start a game or read packaged assets, executable images,
QPC binaries, DLLs, or process memory. Output is UTF-8 JSON on stdout.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import re
import statistics

MAPS = ("training", "pathfinder", "burnville", "dawnville")
TRIALS = {
    "0720": ("e0722-route680mzb", "e0722-route685mzd", "e0722-route687mzd", "e0722-route692mzd"),
    "0724": ("e0726-route774mzd",),
    "0732": ("e0734-route863mzj",),
}


def require(condition, what):
    if not condition:
        raise ValueError(f"archive mismatch: {what}")


def checked(raw, expected, what):
    if isinstance(expected, dict):
        require(len(raw) == expected["bytes"], f"{what}: length")
        expected = expected["sha256"]
    require(sha256(raw).hexdigest() == expected, f"{what}: SHA-256")
    return raw


def text_json(path, expected=None):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    return json.loads(checked(raw, expected, path) if expected is not None else raw)


def hooks(doc):
    folder = doc / "native-game-runtime/evidence/iteration-0544"
    manifest = text_json(folder / "MANIFEST.json")
    require(manifest["evidence_digest_basis"] == "canonical LF Git blobs", "manifest scheme")
    port, stock = [text_json(folder / f, manifest["files"][f])["maps"]
                   for f in ("MAPS.json", "ORIGINAL.json")]
    result = {}
    for scene in MAPS:
        key = f"maps/{scene}.bsp"
        a, b = stock[key], port[key]
        require(a["count"] == a["release"] == b["hooks"], f"{scene} hook count")
        require(a["sha256"] == b["order_hash"], f"{scene} hook order")
        require(b["entities"] == b["placed"] + b["spawners"], f"{scene} placements")
        result[scene] = {k: b[k] for k in ("hooks", "order_hash", "entities", "placed", "spawners")}
    return {"scope": "actor registration hook count and order only",
            "iteration": manifest["iteration"], "maps": result}


def histogram(values):
    return {str(k): n for k, n in sorted(Counter(values).items())}


def pose(stage, label, expected, external):
    raw = gzip.decompress((stage / f"stock-{label}-pose.jsonl.gz").read_bytes())
    checked(raw, expected["pose_log_sha256"], label + " pose")
    course = gzip.decompress((stage / f"stock-{label}-course.json.gz").read_bytes())
    checked(course, expected["course_sha256"], label + " course")
    run = external["whole_observed_run"][label]
    require(run["course_sha256"] == expected["course_sha256"] and run["complete"], label + " external")
    rows = raw.splitlines()
    require(json.loads(rows[-1])["frames"] == len(rows) - 2, label + " trailer")
    lines = iter(rows[:-1])
    header = json.loads(next(lines))
    require(header["binaries_sha256"]["codsp.exe"] == external["codsp_sha256"], label + " build")
    renders, strict = defaultdict(set), defaultdict(set)
    widths = []
    last = -1
    for line in lines:
        sample = json.loads(line)
        g, r = sample["game_ms"], sample["render_ms"]
        a, b = sample["snap_ms"]
        require(g >= last and g % 50 == a % 50 == b % 50 == 0, label + " game time")
        last = g
        renders[g].add(r)
        widths.append(b - a)
        if b - a == 50 and a < r < b and abs(sample['alpha'] - (r - a) / 50) < 1e-5:
            strict[g, a, b].add(r)
    times = list(renders)
    measured = {
        "records": len(widths),
        "first_last_game_ms": [times[0], times[-1]],
        "observed_game_times": len(times),
        "adjacent_observed_game_delta_ms": histogram(b - a for a, b in zip(times, times[1:])),
        "distinct_render_ms_per_observed_game_time": histogram(map(len, renders.values())),
        "snapshot_width_ms_per_record": histogram(widths),
        "same_game_and_snapshot_pair_strict_interior_render_ms_histogram": histogram(map(len, strict.values())),
    }
    for key, value in measured.items():
        require(value == expected[key], f"{label} {key}")
    e = expected["same_game_and_snapshot_pair_example"]
    key = e["game"], *e["snapshot_ms"]
    require(sorted(strict[key]) == [x[0] for x in e["render_ms_and_alpha"]], label + " example")
    measured.update(sample_target_hz=expected["sample_target_hz"],
                    first_example_from_archive={"game_and_snapshots_ms": key,
                                                "render_ms": sorted(strict[key])},
                    whole_observed_run_s=run["elapsed_s"])
    return measured


def training(doc):
    base = doc / "evidence/native-actor-runtime"
    stage, ev = base / "stage-1", base / "original-tick-budget"
    digests = {name: h for h, name in (line.split(None, 1)
               for line in (ev / "SHA256SUMS").read_text("utf8").splitlines() if line.strip())}
    def archived(name):
        return text_json(ev / name, digests[name])
    survey = archived("retail-trace/console-survey.json")
    frame_logs = survey["frame_profile_records_by_log"]
    mentions = [v for entries in survey["com_speeds_mentions_by_log"].values() for v in entries]
    require(not frame_logs, "new retail frame records require a timing review")
    require(set(mentions) == {'com_speeds "0"'}, "review retail com_speeds")
    external = archived("retail-trace/external-times.json")
    observations = archived("retail-trace/observations.json")
    poses = {name: pose(stage, name, observations[name], external)
             for name in ("pipe", "wire", "foley")}
    diary = [[x["last_unpaused_observation_s"], x["first_paused_observation_s"]]
             for x in external["map_to_diary"].values()]
    require(all(a < b for a, b in diary), "diary bracketing")
    port = archived("port-cadence.json")
    for name in ("control", "candidate"):
        require(port[name]["logical_quantum_ms"] == 50, name + " cadence")
    diary_port = {k: v["training"]["diary"]["ms_from_process_start"]
                  for k, v in text_json(stage / "load-to-diary.json").items()}
    return {
        "retail_console_survey": {"logs": survey["main_console_logs"], "directories": survey["directories"],
                                  "logs_with_frame_profile": len(frame_logs), "com_speeds_off": len(mentions)},
        "retail_training": {
            "poses": poses, "map_to_diary_brackets_s": diary,
            "first_paused_median_s": statistics.median(x[1] for x in diary),
            "limits": "Game and client sample times are logical time. Whole-run clocks include polling and inputs.",
        },
        "archived_port_training": {
            "process_to_diary_brackets_ms": diary_port,
            "cadence_from_published_summary": {
                k: {n: v[n] for n in ("logical_quantum_ms", "completed_ticks", "wall_seconds",
                                      "completed_per_wall_second", "completion_spacing_ms")}
                for k, v in port.items()},
            "limits": "Process-start clock differs from retail map-start clock. Completion spacing includes waits.",
        },
    }


def port_trials(doc, runtime):
    rows = []
    for revision, cases in TRIALS.items():
        p = doc / f"native-game-runtime/evidence/iteration-{revision}/TRIALS.json"
        records = text_json(p)
        records = records["launches"] if "launches" in records else records["ordinary"].values()
        by_case = {x["case"]: x for x in records}
        for case in cases:
            expected = by_case[case]
            raw = (runtime / case / "profile/main/console.log").read_bytes()
            checked(raw, expected["log"], case)
            text = raw.decode("latin1")
            scopes, nav = defaultdict(list), []
            for line in text.splitlines():
                if "[OPT_LOAD]" in line and "total_ms=" in line:
                    kv = dict(re.findall(r"(\w+)=([^\s]+)", line))
                    if kv.get("map", "").removeprefix("maps/").removesuffix(".bsp") == expected["map"]:
                        scopes[kv["scope"]].append(int(kv["total_ms"]))
                if "[OPT NAV] ok=1" in line:
                    m = re.search(r"\btotal_ms=(\d+)", line)
                    if m:
                        nav.append(int(m[1]))
            require(scopes, case + " missing load totals")
            rows.append({"case": case, "map": expected["map"], "command": expected["command"],
                         "commit": expected["commit"], "sha256": expected["log"]["sha256"],
                         "load_scopes_ms": dict(scopes), "nav_ms": nav,
                         "frame_records": len(re.findall(r"(?m)^frame:\s*\d+\s+all:", text)),
                         "gsc_tick_records": text.count("[GSC_TICK]")})
    return {"scope": "Port-only historical startup totals. Inclusive scopes overlap. No inter-build sum.",
            "runs": rows}


def review(root, runtime=None):
    docs = root / "docs/optimization"
    result = {"registration": hooks(docs), **training(docs)}
    if runtime:
        result["local_port_startup"] = port_trials(docs, runtime)
    result["retail_vs_port_timing"] = {
        "eligible_maps": [], "tick_cpu_ratio": None, "fps_ratio": None, "load_speedup": None,
        "scope": "The archives examined lack matched retail per-frame and active-server wall-clock intervals.",
        "needs": ["same map, objective phase, inputs and actor state",
                  "same platform, rendering, audio device, frame cap and profiling policy",
                  "same start and end events with elapsed wall times, separated waits and clock domains"],
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--runtime", type=Path, help="Local port reports directory for six archived run logs")
    args = parser.parse_args()
    print(json.dumps(review(args.root, args.runtime), indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
