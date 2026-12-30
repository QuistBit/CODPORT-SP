"""Strict actual-source GetEye snapshot A/B measurement; no compilation."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import statistics
import sys

import run_actor_eye_snapshot_test as fixture
from run_native_game_runtime import measure, windows_api, require_x86

ROUTES = ("face", "turret", "unmounted")
METRICS = ("cpu_seconds", "wall_seconds", "peak_working_set_bytes", "peak_pagefile_bytes")


def load(directory, candidate):
    d = Path(directory).resolve()
    verified = fixture.verify_inputs(d, check_current_sources=False)
    m = verified["manifest"]
    if m["candidate"] is not candidate or m["timing"] is not True or m["asan"] is not False or m["configuration"] != "cpu-quiet" or m["source_mode"] != "actual-production" or m["overlay_applied"] is not False:
        raise ValueError("Benchmark requires the exact actual-source quiet side")
    exe = d / "actor-eye-snapshot.exe"
    require_x86(exe)
    return {"directory": str(d), "path": str(exe), "sha256": fixture.sha(exe), "inputs": verified}


def identity_match(binaries):
    a = binaries["control"]["inputs"]["manifest"]
    b = binaries["candidate"]["inputs"]["manifest"]
    if a["compiler"] != b["compiler"] or a["source_head"] != b["source_head"] or a["source_head_src_tree"] != b["source_head_src_tree"]:
        raise ValueError("Mismatched compiler or source base")
    sources = [{p["path"]: p["sha256"] for p in m["sources"]} for m in (a, b)]
    differences = {p for p in sources[0].keys() | sources[1].keys() if sources[0].get(p) != sources[1].get(p)}
    if differences != {str(fixture.LOOK.relative_to(fixture.ROOT))}:
        raise ValueError("Unexpected actual-source inventory difference")
    if a["snapshot_body"] != fixture.CONTROL or b["snapshot_body"] != fixture.CANDIDATE:
        raise ValueError("Not the declared exact two-predicate experiment")
    for m in (a, b):
        if m["production_look_proof"]["exact_two_predicate_reverse"] is not True:
            raise ValueError("Missing full Look reverse proof")


def summarize(report):
    rows = []
    for route in ROUTES:
        runs = [r for r in report["runs"] if r["route"] == route]
        pairs = [p for p in report["pairs"] if p["route"] == route]
        if not runs or not pairs:
            continue
        byside = {side: [r for r in runs if r["side"] == side] for side in ("control", "candidate")}
        row = {"route": route, "pairs": len(pairs), "iterations": report["iterations"],
               "median_cpu_delta_percent": statistics.median(p["cpu_delta_percent"] for p in pairs),
               "candidate_wins": sum(p["cpu_delta_percent"] < 0 for p in pairs),
               "ties": sum(p["cpu_delta_percent"] == 0 for p in pairs),
               "minimum_cpu_seconds": min(r["cpu_seconds"] for r in runs),
               "variants": {side: {"samples": len(rs), "medians": {k: statistics.median(r[k] for r in rs) for k in METRICS}} for side, rs in byside.items()}}
        memory = {}
        for key in ("peak_working_set_bytes", "peak_pagefile_bytes"):
            memory[key] = {side: max(r[key] for r in rs) for side, rs in byside.items()}
            memory[key]["passed"] = memory[key]["candidate"] <= memory[key]["control"] + 1048576
        row["memory"] = memory
        row["cpu_gate_passed"] = len(pairs) == 8 and row["minimum_cpu_seconds"] >= 1 and row["median_cpu_delta_percent"] <= -3 and row["candidate_wins"] >= 6
        row["memory_gate_passed"] = all(r["passed"] for r in memory.values())
        rows.append(row)
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--control", type=Path, required=True, help="retained quiet build directory")
    p.add_argument("--candidate", type=Path, required=True, help="retained quiet build directory")
    p.add_argument("--iterations", type=int, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--pilot-only", action="store_true")
    a = p.parse_args()
    if os.name != "nt" or not 1 <= a.iterations <= 10000000:
        p.error("Windows measurement and iterations1..10000000 required")
    output = a.output.resolve()
    destination = output.parent / (output.stem + "-logs")
    if output.exists() or destination.exists():
        p.error("Output and retained log directory must be new")
    if destination == fixture.ROOT or destination in fixture.ROOT.parents or destination.is_relative_to(fixture.ROOT / "src") or destination.is_relative_to(fixture.ROOT / ".git"):
        p.error("Protected output")
    destination.mkdir(parents=True)
    report = {"schema": 1, "status": "running", "pilot": bool(a.pilot_only), "iterations": a.iterations,
              "started_utc": datetime.now(timezone.utc).isoformat(), "runs": [], "pairs": [],
              "production_speed_claim": False, "full_game_tick_acceptance": False,
              "driver": {"path": str(Path(__file__)), "sha256": fixture.sha(__file__)},
              "fixture_runner_sha256": fixture.sha(fixture.__file__),
              "environment": {"os": platform.platform(), "cpu": platform.processor(), "logical_cpus": os.cpu_count(), "python": sys.version},
              "measurement_scope": "whole direct child process; setup, hot loop, exact output checks and cleanup; CPU user+kernel separately from wall and memory",
              "gates": {"pairs_per_route": 8, "routes": list(ROUTES), "minimum_cpu_seconds_each_child": 1, "maximum_median_cpu_delta_percent": -3, "minimum_wins": 6, "maximum_extra_memory_bytes": 1048576}}
    try:
        binaries = {"control": load(a.control, False), "candidate": load(a.candidate, True)}
        identity_match(binaries)
        report["binaries"] = binaries
        # Independently calculate the finite recurrence before measured jobs.
        fixture.checksum(a.iterations)
        api = windows_api()
        for round_number in range(1, (1 if a.pilot_only else 8) + 1):
            route_order = ROUTES if round_number % 2 else tuple(reversed(ROUTES))
            for route in route_order:
                order = ("control", "candidate") if round_number % 2 else ("candidate", "control")
                samples = {}
                for side in order:
                    b = binaries[side]
                    if fixture.sha(b["path"]) != b["sha256"]:
                        raise ValueError("Benchmark binary changed before run")
                    label = f"{route}-pair{round_number:02d}-{side}"
                    r = measure([b["path"], "benchmark", str(a.iterations), route], destination, label, api)
                    r.update(route=route, side=side, pair=round_number, order=list(order))
                    report["runs"].append(r)
                    if r["exit_code"] or Path(r["stderr"]).read_bytes():
                        raise RuntimeError("Native benchmark failure: " + label)
                    r["validation"] = fixture.validate_benchmark_output(Path(r["stdout"]).read_text(), a.iterations, route, b["inputs"]["manifest"])
                    if not a.pilot_only and r["cpu_seconds"] < 1:
                        raise ValueError("Formal child CPU below predeclared1s: " + label)
                    samples[side] = r
                control, candidate = samples["control"], samples["candidate"]
                if control["cpu_seconds"] <= 0:
                    raise ValueError("CPU duration too short even for pilot")
                report["pairs"].append({"route": route, "pair": round_number, "order": list(order),
                                        "cpu_delta_percent": 100 * (candidate["cpu_seconds"] / control["cpu_seconds"] - 1),
                                        "candidate_minus_control": {k: candidate[k] - control[k] for k in METRICS}})
        for b in binaries.values():
            if fixture.sha(b["path"]) != b["sha256"] or fixture.verify_inputs(b["directory"], check_current_sources=False)["manifest_sha256"] != b["inputs"]["manifest_sha256"]:
                raise ValueError("Benchmark inputs changed during series")
        report["paired_summary"] = summarize(report)
        if a.pilot_only:
            minimum = min(r["cpu_seconds"] for r in report["runs"])
            report.update(status="calibrated" if minimum >= 1 else "calibration_required", minimum_cpu_seconds=minimum)
        else:
            passed = len(report["runs"]) == 48 and len(report["paired_summary"]) == 3 and all(r["cpu_gate_passed"] and r["memory_gate_passed"] for r in report["paired_summary"])
            report.update(status="passed" if passed else "rejected", decision="PERFORMANCE_GATE_PASSED" if passed else "REJECT_RESTORE_CONTROL")
    except BaseException as e:
        report.update(status="failed", error=type(e).__name__ + ": " + str(e))
    finally:
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        report.setdefault("paired_summary", summarize(report))
        output.write_text(json.dumps(report, indent=2) + "\n")
    print(report["status"].upper(), output)
    return 0 if report["status"] in ("passed", "calibrated", "calibration_required") else 1


if __name__ == "__main__":
    sys.exit(main())
