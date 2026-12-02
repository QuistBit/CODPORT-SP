"""Repeated actual SETANIM component baseline on private original assets.

Ordinary/specialized/dense are different admitted component workloads, not a
control/candidate speed comparison. CPU covers the whole direct child, including
startup and final cleanup. Use a quiet EXE for timing, canonical for --counted.
"""
import argparse
import json
from pathlib import Path
import platform
import statistics
import sys

from native_game_setanim_assets import prepare_setanim_assets
from native_game_resource_suites import validate_main
from run_native_game_runtime import ROOT, git_output, measure, require_x86, sha256, windows_api


def one_json(text, prefix):
    rows = [line[len(prefix):] for line in text.splitlines() if line.startswith(prefix)]
    if len(rows) != 1:
        raise ValueError(f"Missing or ambiguous {prefix.strip()} receipt")
    value = json.loads(rows[0])
    if not isinstance(value, dict):
        raise ValueError(f"Invalid {prefix.strip()} receipt")
    return value


def checksum(n, actors):
    value = 0
    for i in range(n):
        # Per-owner turns alternate .25 and .75, independent of owner count.
        bits = 1061158912 if (i // actors) & 1 else 1048576000
        value = ((value * 16777619) & ((1 << 64) - 1)) ^ bits
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--ordinary-queries", type=int, default=10000)
    parser.add_argument("--specialized-queries", type=int, default=10000)
    parser.add_argument("--dense-queries", type=int, default=1000)
    parser.add_argument("--rounds", type=int, default=6)
    parser.add_argument("--counted", action="store_true")
    options = parser.parse_args()
    counts = [options.ordinary_queries, options.specialized_queries, options.dense_queries]
    if any(not 1 <= n <= 1000000 for n in counts) or not 1 <= options.rounds <= 100:
        parser.error("query counts must be 1..1000000 and rounds 1..100")
    options.binary = options.binary.resolve()
    require_x86(options.binary)
    try:
        options.main = validate_main(options.main)
    except ValueError as error:
        parser.error(str(error))
    output = options.output_dir.resolve()
    install = options.main.parent if options.main.name.lower() == "main" else options.main
    if output == ROOT or output in ROOT.parents or output.is_relative_to(ROOT / "src") or output.is_relative_to(ROOT / ".git") or output.is_relative_to(install):
        parser.error("output must stay outside original installation, production sources and Git metadata")
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        parser.error("output directory must be new or empty")
    output.mkdir(parents=True, exist_ok=True)
    report = {"status": "running", "source_parent": git_output("rev-parse", "HEAD"),
              "driver_sha256": sha256(Path(__file__)), "binary": str(options.binary),
              "binary_sha256": sha256(options.binary), "counted": options.counted,
              "environment": {"os": platform.platform(), "cpu": platform.processor()},
              "scope": "actual typed Invoke/Transaction/Core on full GAME records, original ATR2078 and five clips; same-tick unmounted/no-detached/no-MG; controller/current/clock/resource/frame admission fixtures; no VM/Session marshalling or complete GAME tick",
              "comparison": "single source baseline with distinct admitted paths; no control/candidate or acceleration claim",
              "timing_boundary": "whole direct child CPU, wall and peak memory; process startup, original file decode, owner priming and final cleanup included; PK3 hashing/extraction outside measurement",
              "runs": [], "resource_inputs": []}
    cells = [(mode, mode_id, actors, n) for actors in (1, 32)
             for mode_id, (mode, n) in enumerate(zip(("ordinary", "specialized", "dense"), counts))]
    expected_checksums = {(n, actors): checksum(n, actors) for _, _, actors, n in cells}
    api = windows_api()
    try:
        with prepare_setanim_assets(options.main, output, report) as cwd:
            for repeat in range(options.rounds):
                for mode, mode_id, actors, n in cells if repeat % 2 == 0 else reversed(cells):
                    result = measure([str(options.binary), "benchmark", str(n), mode, str(actors)], output,
                                     f"run-{repeat+1:02d}-{mode}-{actors}", api, cwd=cwd)
                    result.update(round=repeat+1, mode=mode, actors=actors, queries=n)
                    report["runs"].append(result)
                    if result["exit_code"]:
                        raise RuntimeError("Native benchmark failed; see retained logs")
                    text = Path(result["stdout"]).read_text(encoding="utf-8")
                    receipt = one_json(text, "SETANIM_BENCHMARK ")
                    counters = one_json(text, "SETANIM_COUNTERS ")
                    reallocations = one_json(text, "SETANIM_REALLOC ")
                    layout = one_json(text, "SETANIM_LAYOUT ")
                    result.update(receipt=receipt, counters=counters, reallocations=reallocations, layout=layout)
                    if any(type(value) is not int or value < 0 for value in (*receipt.values(), *layout.values())):
                        raise ValueError("Invalid typed workload or layout receipt")
                    if (set(reallocations) != {"calls", "requested_bytes"}
                            or any(type(value) is not int or value < 0 for value in reallocations.values())):
                        raise ValueError("Invalid reallocation receipt")
                    expected = {"iterations": n, "mode": mode_id, "actors": actors, "accepted": n,
                                "checksum": expected_checksums[n, actors], "ordinals": 2078, "target": 1691}
                    if (receipt != expected or layout.get("actor_capacity") != 32 or layout.get("ordinals") != 2078
                            or layout.get("actor") != 13376 or layout.get("entity") != 3128
                            or layout.get("request") != 992 or layout.get("clone_block") != 266008):
                        raise ValueError("SETANIM workload or checksum differs from the selected input")
                    if not counters or any(type(value) is not int or value < 0 for value in counters.values()):
                        raise ValueError("Invalid SETANIM counters")
                    if options.counted:
                        expected_counters = {"invokes": n, "accepted": n, "current_callbacks": 2*n,
                            "goal_buffers": 3*n, "goal_leases": 2*n,
                            "completed_imports": 0, "completed_import_rows": 0,
                            "clones": n if mode_id == 2 else 0,
                            "pool_hits": n if mode_id == 2 else 0, "pool_misses": 0,
                            "dense_stages": n if mode_id == 2 else 0,
                            "dense_guard_rows_before_mutator": 2077*n if mode_id == 2 else 0,
                            "command_stages": 0 if mode_id == 2 else n,
                            "journal_cells": 0 if mode_id == 2 else n,
                            "ordinary_commits": n if mode_id == 0 else 0,
                            "specialized_commits": n if mode_id == 1 else 0}
                        if any(counters.get(key) != value for key, value in expected_counters.items()):
                            raise ValueError("SETANIM path counters differ from the selected operation")
                        if counters.get("pool_hits", 0) + counters.get("pool_misses", 0) != counters["clones"]:
                            raise ValueError("Clone pool receipts do not account for successful clones")
                        if any(reallocations.values()):
                            raise ValueError("Warm steady target unexpectedly reallocates")
                    elif any(counters.values()) or any(reallocations.values()):
                        raise ValueError("Timing requires a quiet binary without observation counters")
        report["summary"] = []
        for mode, _, actors, n in cells:
            rows = [r for r in report["runs"] if r["mode"] == mode and r["actors"] == actors]
            report["summary"].append({"mode": mode, "actors": actors, "queries_per_process": n, "repetitions": len(rows),
                "median_cpu_us_per_operation": statistics.median(r["cpu_seconds"] * 1e6 / n for r in rows),
                "median_wall_us_per_operation": statistics.median(r["wall_seconds"] * 1e6 / n for r in rows),
                "minimum_process_cpu_seconds": min(r["cpu_seconds"] for r in rows),
                "peak_working_set_bytes": max(r["peak_working_set_bytes"] for r in rows)})
        report["status"] = "passed"
    except BaseException as error:
        report.update(status="failed", error=f"{type(error).__name__}: {error}")
        print(report["error"], file=sys.stderr)
    finally:
        (output / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{report['status'].upper()} {output / 'report.json'}")
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
