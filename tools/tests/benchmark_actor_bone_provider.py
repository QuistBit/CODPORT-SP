"""Measure the existing GAME group bone component on synthetic decoded resources.

Warm, changing-phase and dense-control workloads use the same source revision.
They describe this component's baseline, not a production change or a server tick.
Run an MSVC x86 --timing build of run_actor_bone_provider_test.py first.
"""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import statistics
import sys

from run_native_game_runtime import (ROOT, git_output, measure, require_x86, sha256,
                                     windows_api)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="new or empty directory for retained logs and report")
    parser.add_argument("--warm-iterations", type=int, default=500000)
    parser.add_argument("--cold-iterations", type=int, default=4000)
    parser.add_argument("--dense-iterations", type=int, default=4000)
    parser.add_argument("--rounds", type=int, default=4)
    options = parser.parse_args()
    counts = {mode: getattr(options, mode + "_iterations") for mode in ("warm", "cold", "dense")}
    if options.rounds < 1 or min(counts.values()) < 1:
        parser.error("rounds and all iteration counts must be positive")
    if os.name != "nt":
        parser.error("Windows process accounting is required")
    options.binary = options.binary.resolve(strict=True)
    require_x86(options.binary)
    options.output_dir = options.output_dir.resolve()
    if options.output_dir == ROOT or options.output_dir in ROOT.parents or options.output_dir.is_relative_to(ROOT / "src") or options.output_dir.is_relative_to(ROOT / ".git"):
        parser.error("choose an output directory outside production sources and Git metadata")
    if options.output_dir.exists() and (not options.output_dir.is_dir() or any(options.output_dir.iterdir())):
        parser.error("--output-dir must be new or empty; existing files are kept")
    options.output_dir.mkdir(parents=True, exist_ok=True)
    report = {"status": "running", "started_utc": datetime.now(timezone.utc).isoformat(),
              "source_parent": git_output("rev-parse", "HEAD"),
              "source_status": git_output("status", "--porcelain"),
              "binary": str(options.binary), "binary_sha256": sha256(options.binary),
              "driver_sha256": sha256(Path(__file__)),
              "environment": {"os": platform.platform(), "cpu": platform.processor(),
                              "logical_cpu_count": os.cpu_count(), "python": sys.version},
              "rounds": options.rounds, "iterations": counts, "runs": [],
              "limitations": ["One source revision, no accepted optimization candidate.",
                              "Synthetic decoded resources; original PK3 and outer provider ownership are absent.",
                              "CPU and wall cover the direct process including fixture initialization.",
                              "Per-query normalization does not remove process initialization cost.",
                              "VPS scheduling affects wall time; CPU accounting has finite resolution.",
                              "These workloads do not execute a complete GAME tick."]}
    api = windows_api()
    try:
        for index in range(options.rounds):
            routes = ("unmounted", "dismount", "mounted")
            modes = ("warm", "cold", "dense")
            if index % 2:
                routes, modes = routes[::-1], modes[::-1]
            for route in routes:
                for mode in modes:
                    label = f"run-{index + 1:02d}-{route}-{mode}"
                    command = [str(options.binary), "benchmark", str(counts[mode]), route, mode]
                    run = measure(command, options.output_dir, label, api)
                    run.update(round=index + 1, provider=route, mode=mode, queries=counts[mode])
                    run["cpu_seconds_per_query"] = run["cpu_seconds"] / counts[mode]
                    run["wall_seconds_per_query"] = run["wall_seconds"] / counts[mode]
                    report["runs"].append(run)
                    if run["exit_code"]:
                        raise RuntimeError(f"Benchmark failed: {label}; see {run['stderr']}")
        report["summary"] = {}
        for route in ("unmounted", "dismount", "mounted"):
            report["summary"][route] = {}
            for mode in ("warm", "cold", "dense"):
                runs = [r for r in report["runs"] if r["provider"] == route and r["mode"] == mode]
                metrics = ("cpu_seconds", "wall_seconds", "cpu_seconds_per_query", "wall_seconds_per_query",
                           "peak_working_set_bytes", "peak_pagefile_bytes")
                report["summary"][route][mode] = {
                    key: statistics.median(r[key] for r in runs) for key in metrics}
        report["status"] = "passed"
    except (Exception, KeyboardInterrupt) as error:
        report["status"] = "failed"
        report["error"] = f"{type(error).__name__}: {error}"
        print(report["error"], file=sys.stderr)
    finally:
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        with (options.output_dir / "report.json").open("x", encoding="utf-8") as destination:
            json.dump(report, destination, indent=2)
            destination.write("\n")
    print(report["status"].upper(), options.output_dir / "report.json")
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
