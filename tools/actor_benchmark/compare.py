#!/usr/bin/env python3
"""Compare same-host Actor runs. Return nonzero on incomplete evidence or a material regression."""
import argparse
import json
import re
from pathlib import Path
from statistics import median
import sys

from report import require

STATISTICS = ("mean", "p50", "p95", "p99", "p999", "max")
IDENTITY = ("case", "count", "repeat", "maps", "runtime", "samples", "witnesses",
            "instrumentation", "window", "actions", "leader")


def difference(old, new):
    return {"before_ms": old, "after_ms": new, "saved_ms": old-new,
            "reduction_pct": (old-new)*100/old if old else None, "speedup": old/new if new else None}


def checks(a, b, *, compare_vm=False):
    for run in (a, b):
        require(run.get("schema") == "actor-matrix-v1" and run["unchanged"], "installation not verified")
        require(run["trials"] and run["source"], "incomplete run")
        if "vm" in run["settings"]:
            mode = run["settings"]["vm"]
            require(mode in ("results", "stack") and
                    all(t.get("executor") == mode for t in run["trials"].values()),
                    "missing or inconsistent GSC executor receipt")
        else:
            require(all("executor" not in t for t in run["trials"].values()),
                    "GSC executor without a matching setting")
    if compare_vm:
        require({a["settings"].get("vm"), b["settings"].get("vm")} == {"results", "stack"},
                "select two different explicit GSC executors")
        require(a["source"] == b["source"] and a.get("files") == b.get("files") and
                isinstance(a.get("files"), dict) and
                all(re.fullmatch(r"[a-f0-9]{64}", a["files"].get(name, ""))
                    for name in ("WolfSP.exe", "qagamex86.dll", "cgamex86.dll", "uix86.dll")),
                "comparing executors requires one source and identical binaries")
        def shared(run):
            return {k: v for k, v in run["settings"].items() if k != "vm"}
        require(shared(a) == shared(b), "different settings")
    else:
        require(a["settings"] == b["settings"], "different settings")
    for field in ("platform", "cpu", "archives"):
        require(a[field] == b[field], f"different {field}")
    require(a["trials"].keys() == b["trials"].keys(), "different trials")
    grouped = {}
    for key, x in a["trials"].items():
        y = b["trials"][key]
        require(x["status"] == y["status"] == "MEASURED", f"{key} incomplete")
        for field in IDENTITY:
            require(x.get(field) == y.get(field), f"{key} mismatch in {field}")
        scenario = (x["case"], x["count"])
        pair = grouped.setdefault(scenario, ([], []))
        for series, run in zip(pair, (x, y)):
            if series:
                for field in ("samples", "witnesses", "runtime", "instrumentation", "maps", "actions", "leader"):
                    require(series[0].get(field) == run.get(field), f"{key} repeat mismatch in {field}")
            series.append(run)
    return grouped


def thread_costs(xs, ys, domain, timing):
    """Only compare complete series. Some systems lack one of the counters."""
    result = {}
    groups = []
    for series in (xs, ys):
        runs = []
        for x in series:
            clock = x.get(domain)
            require(clock and clock["samples"] == x[timing]["n"] > 0, f"{domain} sample mismatch")
            runs.append(clock)
        groups.append(runs)
    for unit in ("cpu_ms", "cycles"):
        counts = []
        for series in groups:
            samples = []
            for run in series:
                counter = run[unit]
                observed = counter["observed"]
                n = observed["n"] if observed is not None else 0
                missing = counter["unavailable"]
                zero = counter["zero"]
                require(0 <= zero <= n and 0 <= missing <= run["samples"] and
                        n + missing == run["samples"] and (observed is None) == (n == 0),
                        f"{domain}.{unit} inconsistent counts")
                if n:
                    require(all(0 <= observed[k] < float("inf") for k in STATISTICS),
                            f"{domain}.{unit} invalid timing")
                samples.append(dict(n=n, unavailable=missing, zero=zero))
            counts.append(samples)
        paired = not any(c["unavailable"] for side in counts for c in side)
        rows = {}
        if paired:
            for k in STATISTICS:
                old, new = (median(run[unit]["observed"][k] for run in seq) for seq in groups)
                rows[k] = dict(before=old, after=new, saved=old-new,
                               reduction_pct=(old-new)*100/old if old else None)
        result[unit] = dict(comparable=paired, samples=counts, statistics=rows)
    return result


def compare(a, b, relative=0.1, tick_floor=0.2, frame_floor=1.0, minimum=3, *, compare_vm=False):
    groups = checks(a, b, compare_vm=compare_vm)
    evidence = []
    regressions = []
    warnings = []
    for (case, n), (xs, ys) in sorted(groups.items()):
        name = f"{case}/{n}"
        trial = dict(case=case, count=n, repeats=len(xs), timings={})
        if len(xs) < minimum:
            warnings.append(name + " insufficient repeats")
        domains = ["engine_tick_ms"]
        if a["settings"]["profile"]:
            domains += ["ticks", "frames"]
        elif all("frame_ms" in x for x in xs+ys):
            domains.append("frame_ms")
        else:
            warnings.append(name + " no full frame timing")
        for domain in domains:
            def times(run):
                return run[domain]["wall_ms"] if domain in ("ticks", "frames") else run[domain]
            floor = frame_floor if domain in ("frames", "frame_ms") else tick_floor
            rows = {}
            for metric in STATISTICS:
                old = median(times(x)[metric] for x in xs)
                new = median(times(x)[metric] for x in ys)
                rows[metric] = difference(old, new)
                # Compare like statistics across repeated runs. Retain tails even with fewer than 1,000 observations.
                if new > old + max(floor, old*relative):
                    regressions.append(f"{name} {domain}.{metric}")
            rows["samples"] = [[times(x)["n"] for x in seq] for seq in (xs, ys)]
            rows["worst"] = difference(max(times(x)["max"] for x in xs), max(times(x)["max"] for x in ys))
            trial["timings"][domain] = rows
            if domain not in ("ticks", "frames"):
                continue
            names = sorted({g for x in xs+ys for g in x[domain]["groups"]})
            costs = {}
            for g in names:
                before, after = [median(x[domain]["groups"].get(g, {}).get("mean_ms", 0) for x in seq)
                                 for seq in (xs, ys)]
                costs[g] = difference(before, after)
                if after > before + max(floor, before*relative):
                    regressions.append(f"{name} {domain}.{g}")
            trial[domain+"_self"] = costs
        if a["settings"].get("thread_clock"):
            trial["thread_ticks"] = thread_costs(xs, ys, "thread_ticks", "engine_tick_ms")
            if "frame_ms" in domains:
                trial["thread_frames"] = thread_costs(xs, ys, "thread_frames", "frame_ms")
        evidence.append(trial)
    settings = a["settings"]
    if compare_vm:
        settings = dict(settings, vm=[a["settings"]["vm"], b["settings"]["vm"]])
    return dict(schema="actor-comparison-v1", source=[a["source"], b["source"]],
                settings=settings, policy=dict(relative=relative, tick_floor=tick_floor,
                                                     frame_floor=frame_floor, minimum=minimum),
                verdict="REGRESSION" if regressions else ("INSUFFICIENT" if warnings else "WITHIN_GATE"),
                warnings=warnings, regressions=regressions, evidence=evidence)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--relative", type=float, default=.10)
    parser.add_argument("--tick-floor", type=float, default=.20)
    parser.add_argument("--frame-floor", type=float, default=1)
    parser.add_argument("--minimum", type=int, default=3)
    parser.add_argument("--compare-vm", action="store_true",
                        help="compare two explicit GSC executors of the exact same build")
    args = parser.parse_args()
    require(args.minimum >= 1 and all(0 <= v < float("inf") for v in
            (args.relative, args.tick_floor, args.frame_floor)), "invalid policy")
    result = compare(*(json.loads(path.read_text("utf8")) for path in (args.baseline, args.candidate)),
                     args.relative, args.tick_floor, args.frame_floor, args.minimum, compare_vm=args.compare_vm)
    with args.out.open("x", encoding="utf8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(result["verdict"], result["regressions"], result["warnings"])
    return int(result["verdict"] != "WITHIN_GATE")


if __name__ == "__main__":
    sys.exit(main())
