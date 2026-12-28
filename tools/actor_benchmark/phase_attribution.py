#!/usr/bin/env python3
"""Attribute a periodic increase in server step cost using sealed profiles.

Compare a preselected phase with every other step in the same complete
cycles. Run separately on quiet logs and instrumented traces. Never add
counter units, entity rows or child durations to exclusive function times.
"""
import argparse
import hashlib
import json
from pathlib import Path

from campaign_log import phase_counts, read_log, thread_distribution
from report import Profile, require, stats


def validate(stamps, start, stop, period, phase):
    require(period > 50 and period % 50 == 0 and 0 <= phase < period,
            "invalid simulation period or phase")
    require(0 <= start < stop and (stop-start) % period == 0, "use whole cycles")
    require(stamps and stamps[0] == start and stamps[-1] == stop-50 and
            all(b-a == 50 for a, b in zip(stamps, stamps[1:])), "gap, shift or duplicate step")
    require(phase % 50 == start % 50, "phase does not occur on this clock")


def side(stamp, period, phase):
    return "selected" if stamp % period == phase else "others"


def log_report(record, start, stop, period, phase):
    pairs = [(r, t) for r, t in zip(record["ticks"], record["thread_ticks"], strict=True)
             if start <= r[0] < stop]
    validate([r[0] for r, _ in pairs], start, stop, period, phase)
    require(all(r[2] == 50 and not r[5] for r, _ in pairs), "split step or changed cadence")
    require(all(v is None for _, v in pairs) or all(v is not None for _, v in pairs),
            "mixed thread clocks between phases")
    result = phase_counts([r for r, t in pairs], [t for r, t in pairs], 50, period)
    result["phase_ms"] = phase
    for key in ("selected", "others"):
        subset = [(r, t) for r, t in pairs if side(r[0], period, phase) == key]
        result[key] = dict(wall_ms=stats((r[1] for r, _ in subset), .001),
                           thread=thread_distribution([t for r, t in subset]))
    result["gap_ms"] = result["selected"]["wall_ms"]["mean"]-result["others"]["wall_ms"]["mean"]
    return result


def rates(summary):
    """Use one denominator for all scopes, including steps with no calls."""
    n = summary["wall_ms"]["n"]
    functions, metrics = {}, {}
    for entry in summary["functions"]:
        key = entry["group"], entry["name"]
        require(key not in functions, "ambiguous scope identity")
        fields = ("calls", "self_ms", "own_cycles", "own_cpu_ms",
                  "copied", "cleared", "compared", "allocated")
        functions[key] = {k: entry[k]/n for k in fields if entry.get(k) is not None}
    for entry in summary["metrics"]:
        key = entry["group"], entry["name"], entry["kind"]
        require(key not in metrics, "ambiguous metric identity")
        metrics[key] = {k: entry[k]/n for k in ("calls", "units", "repeated")}
    return functions, metrics


def changes(a, b):
    out = []
    for key in sorted(a.keys() | b.keys()):
        left, right = a.get(key, {}), b.get(key, {})
        fields = sorted(left.keys() | right.keys())
        row = dict(group=key[0], name=key[1], selected={k: left.get(k, 0) for k in fields},
                   others={k: right.get(k, 0) for k in fields},
                   delta={k: left.get(k, 0)-right.get(k, 0) for k in fields})
        if len(key) == 3:
            row["kind"] = key[2]
        out.append(row)
    return out


def attribute(a, b):
    groups = []
    for name in sorted(a["groups"].keys() | b["groups"].keys()):
        x = a["groups"].get(name, {}).get("mean_ms", 0)
        y = b["groups"].get(name, {}).get("mean_ms", 0)
        groups.append(dict(name=name, selected_ms=x, others_ms=y, delta_ms=x-y))
    gap = a["wall_ms"]["mean"]-b["wall_ms"]["mean"]
    require(abs(sum(g["delta_ms"] for g in groups)-gap) < 1e-6, "unbalanced costs")
    left, first = rates(a)
    right, second = rates(b)
    rows = changes(left, right)
    rows.sort(key=lambda f: -f["delta"]["self_ms"])
    return dict(gap_ms=gap, groups=sorted(groups, key=lambda g: -g["delta_ms"]),
                scopes_per_step=rows, counters_per_step=changes(first, second))


def trace_report(profile, start, stop, period, phase):
    steps = [t for t in profile.steps if start <= t.time < stop]
    validate([t.time for t in steps], start, stop, period, phase)
    require(not any(start <= t < stop for t in profile.tail), "open step inside selected interval")
    # 'foreign' counts run over a frame. The step reader does not own it.
    frames = {f.frame: f for f in profile.frames}
    require(all(t.pieces == 1 and t.frame in frames and not frames[t.frame].foreign
                for t in steps), "split step, missing frame or foreign scopes")
    a, b = [profile.summarize([t for t in steps if side(t.time, period, phase) == label])
            for label in ("selected", "others")]
    return dict(schema="actor-phase-profile-v1", status="INSTRUMENTATION_AFFECTED",
                window_ms=[start, stop], cycles=(stop-start)//period, period_ms=period,
                phase_ms=phase, hot=profile.info["hot"], mode=profile.mode,
                selected=a["wall_ms"], others=b["wall_ms"], **attribute(a, b))


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def analyze(path, start, stop, period, phase, map_name=None, run=None):
    before = digest(path)
    if path.name.lower().endswith((".bin", ".bin.gz")):
        require(run is None and map_name is None, "profile has no trustworthy map/run label")
        result = trace_report(Profile(path), start, stop, period, phase)
    else:
        require(map_name, "use --map with a console log")
        records, bad = read_log(path.read_bytes(), map_name.lower())
        require(not bad, "invalid engine timing records")
        require(records, "no active ticks for requested map")
        require(len(records) == 1 or run is not None, "select an explicit --run")
        index = 1 if run is None else run
        require(1 <= index <= len(records), "missing active segment")
        data = log_report(records[index-1], start, stop, period, phase)
        result = dict(schema="actor-phase-log-v1", status="ENGINE_LOG",
                      map=map_name.lower(), run=index, **data)
    require(before == digest(path), "input changed during analysis")
    result["source_sha256"] = before
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--map", help="map name, required for engine logs only")
    parser.add_argument("--run", type=int, help="one-based active segment for a multi-load log")
    parser.add_argument("--start", type=int, required=True, help="first step in map milliseconds")
    parser.add_argument("--stop", type=int, required=True, help="exclusive end in map milliseconds")
    parser.add_argument("--period", type=int, required=True, help="whole multiple of 50 ms")
    parser.add_argument("--phase", type=int, required=True, help="selected absolute time modulo period")
    parser.add_argument("--out", type=Path, help="new JSON file, default stdout")
    args = parser.parse_args()
    try:
        result = analyze(args.input, args.start, args.stop, args.period, args.phase, args.map, args.run)
        data = json.dumps(result, indent=2, allow_nan=False)
        if args.out:
            with args.out.open("x", encoding="utf-8", newline="\n") as f:
                f.write(data + "\n")
        else:
            print(data)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
