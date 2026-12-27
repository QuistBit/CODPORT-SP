#!/usr/bin/env python3
"""Archive a named SP capture with exact group totals and portable per-scope tables."""
import argparse
import csv
from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path
import re

from report import Profile, QUANTILES, require

DISTRIBUTION = ("mean", "p50", "p95", "p99", "p999", "max")
DURATIONS = ("sum_ms", "self_ms", "mean_us", "max_us", "max_self_us")
MEMORY = ("copied", "cleared", "compared", "allocated")
COUNTS = ("cycles", "own_cycles", "cpu_ms", "own_cpu_ms")


def fingerprint(path):
    digest = sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def summarize(window, domain):
    count = window["wall_ms"]["n"]
    groups = window["groups"]
    wall = window["wall_ms"]["sum"]
    require(count > 0 and wall > 0 and isfinite(wall), "empty window")
    require(isclose(sum(g["sum_ms"] for g in groups.values()), wall, abs_tol=.00001),
            "group totals do not reconcile")
    functions = window["functions"]
    require(isclose(sum(f["self_ms"] for f in functions) + groups["Unscoped"]["sum_ms"],
                    wall, abs_tol=.00001), "exclusive sum does not reconcile")
    result = {k: window[k] for k in (
        "first", "last", "parts", "wall_ms", "thread_cpu_ms", "thread_cycles", "groups",
        "foreign_scopes", "max_depth", "over_2_ms", "over_60hz", "over_90hz")}
    # This includes scheduling, profiler cost and the error of the Windows CPU
    # accounting clock. Preserve its sign. Only explicit Wait scopes are measured waits.
    result["wall_minus_thread_cpu_ms"] = wall - window["thread_cpu_ms"]["sum"]
    result["explicit_wait_self_ms"] = groups.get("Wait", {}).get("sum_ms", 0)
    result["top_self"] = []
    rows = []
    for rank, fn in enumerate(sorted(functions, key=lambda x: -x["self_ms"]), 1):
        require(fn["calls"] > 0 and 0 <= fn["self_ms"] <= fn["sum_ms"], "invalid call total")
        require(fn["calls_per_sample"]["sum"] == fn["calls"], "missing calls")
        row = dict(domain=domain, rank=rank, name=fn["name"], group=fn["group"], calls=fn["calls"])
        if rank <= 10:
            result["top_self"].append(dict(name=fn["name"], calls=fn["calls"],
                                            mean_self_ms=fn["self_ms"]/count))
        for key in DURATIONS + MEMORY + COUNTS:
            row[key] = fn.get(key)
        for key in ("calls_per_sample", "self_ms_per_sample"):
            for stat in DISTRIBUTION:
                row[key + "_" + stat] = fn[key][stat]
        # An interval does not own the complete call histogram. Never replace
        # an unavailable invocation percentile with a per-frame percentile.
        for stat, _ in QUANTILES:
            lo, hi = fn.get("call_us_bounds", {}).get(stat, (None, None))
            row["call_us_" + stat + "_lower"] = lo
            row["call_us_" + stat + "_upper"] = hi
        rows.append(row)
    return result, rows


def collect(report, source, scene, platform, trace, label="MEASURED"):
    require(re.fullmatch(r"[a-f0-9]{40}", source), "expected a full source commit")
    require(label in ("MEASURED", "INSTRUMENTATION_AFFECTED"), "unknown capture label")
    require(report["schema"] == "actor-profile-v1", "unknown report schema")
    require(re.fullmatch(r"[a-z0-9_./-]+", scene) and platform, "scene and platform are required")
    require(re.fullmatch(r"[a-f0-9]{64}", trace), "expected a capture SHA-256")
    record = dict(schema="actor-record-v1", status=label, source=source, scene=scene,
                  platform=platform, trace_sha256=trace)
    tables = {"functions": [], "counters": [], "entities": [], "edges": report["call_edges"]}
    for key in ("mode", "hz", "hot", "memory", "intervals", "uncommitted_steps"):
        record[key] = report[key]
    for domain in ("ticks", "frames"):
        window = report.get(domain)
        require(window is not None, "missing " + domain)
        record[domain], rows = summarize(window, domain)
        tables["functions"].extend(rows)
        tables["counters"].extend(dict(domain=domain, **d) for d in window["metrics"])
        tables["entities"].extend(dict(domain=domain, **d) for d in window["entities"])
    return record, tables


def save(folder, record, tables):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for key, rows in tables.items():
        if not rows:
            continue
        dest = folder / (key + ".tsv")
        with dest.open("x", encoding="utf-8", newline="") as stream:
            out = csv.DictWriter(stream, fieldnames=tuple(rows[0]), delimiter="\t", lineterminator="\n")
            out.writeheader()
            out.writerows({k: "NA" if value is None else value for k, value in row.items()}
                          for row in rows)
        hashes[dest.name] = fingerprint(dest)
    with (folder / "summary.json").open("x", encoding="utf-8") as f:
        json.dump(dict(record, tables=hashes), f, indent=2, allow_nan=False, ensure_ascii=False)
        f.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("--source", required=True, help="source commit, 40 hexadecimal digits")
    parser.add_argument("--scene", required=True, help="mission/window or benchmark/case/count")
    parser.add_argument("--platform", required=True, help="describe the tested CPU, renderer and platform")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--stop", type=int, default=0)
    args = parser.parse_args()
    require(args.start >= 0 and (args.stop == 0 or args.stop > args.start), "invalid time bounds")
    digest = fingerprint(args.profile)
    report = Profile(args.profile).report(args.start, args.stop)
    require(fingerprint(args.profile) == digest, "profile changed while reading")
    save(args.out, *collect(report, args.source, args.scene, args.platform, digest))


if __name__ == "__main__":
    main()
