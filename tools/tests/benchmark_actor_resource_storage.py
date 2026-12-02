"""Measure the exact turret/generic resource privacy path on synthetic banks.

Separate extent-disjoint and confirmed-public hole probes, packed and split
allocations, and actor working sets. Other nested leaves remain controlled.
"""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import statistics
import sys

from benchmark_actor_eye_query import positive_integer
from run_native_game_runtime import (ROOT, git_output, measure, require_x86,
                                     sha256, windows_api)

SCENARIOS = ("empty", "packed-outside", "packed-hole", "split-outside", "split-hole")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--iterations", type=positive_integer, default=250000)
    parser.add_argument("--rounds", type=positive_integer, default=8)
    parser.add_argument("--actors", type=int, choices=range(1, 33), action="append")
    parser.add_argument("--scenario", choices=SCENARIOS, action="append")
    options = parser.parse_args()
    actors, scenarios = options.actors or [1, 32], options.scenario or list(SCENARIOS)
    if len(set(actors)) != len(actors) or len(set(scenarios)) != len(scenarios):
        parser.error("actor counts and scenarios must be distinct")
    if os.name != "nt" or options.iterations > 10000000:
        parser.error("Windows process accounting and at most 10000000 iterations are required")
    binary = options.binary.resolve(strict=True)
    require_x86(binary)
    folder = options.output_dir.resolve()
    if folder == ROOT or folder in ROOT.parents or folder.is_relative_to(ROOT / "src") or folder.is_relative_to(ROOT / ".git"):
        parser.error("choose an output directory outside production sources and Git metadata")
    if folder.exists() and (not folder.is_dir() or any(folder.iterdir())):
        parser.error("--output-dir must be new or empty; existing files are kept")
    report = {"status": "running", "started_utc": datetime.now(timezone.utc).isoformat(),
              "source_parent": git_output("rev-parse", "HEAD"),
              "source_status": git_output("status", "--porcelain"),
              "binary": str(binary), "binary_sha256": sha256(binary),
              "drivers": [{"path": str(p.relative_to(ROOT)), "sha256": sha256(p)} for p in
                          (Path(__file__), ROOT / "tools/tests/benchmark_actor_eye_query.py",
                           ROOT / "tools/tests/run_native_game_runtime.py")],
              "environment": {"os": platform.platform(), "cpu": platform.processor(),
                              "logical_cpu_count": os.cpu_count(), "python": sys.version},
              "iterations_per_process": options.iterations, "rounds": options.rounds,
              "actor_counts": actors, "scenarios": scenarios, "runs": [],
              "grouping": "Actor/scenario plus observed generic/turret extent geometry; branch variants are never pooled.",
              "limitations": ["One binary baseline; no optimization candidate.",
                              "Synthetic decoded resources and actor allocations; other privacy leaves are controlled.",
                              "A confirmed-public hole is distinct from a sealed bank's private internal padding.",
                              "CPU/wall include setup, dispatch and validation; initialization is not subtracted.",
                              "Address ranges and metadata checks do not imply payload copies.",
                              "CPU counters have finite resolution; VPS scheduling affects wall time.",
                              "No complete GAME tick or original ENGINE performance is measured."]}
    folder.mkdir(parents=True, exist_ok=True)
    receipts = {}
    try:
        api = windows_api()
        for index in range(1, options.rounds + 1):
            state_order, actor_order = scenarios, actors
            if index % 2 == 0:
                state_order, actor_order = scenarios[::-1], actors[::-1]
            for count in actor_order:
                for scenario in state_order:
                    label = f"run-{index:02d}-actors-{count:02d}-{scenario}"
                    command = [str(binary), "benchmark", str(options.iterations), scenario, str(count)]
                    run = measure(command, folder, label, api)
                    run.update(round=index, scenario=scenario, actors=count, queries=options.iterations)
                    report["runs"].append(run)
                    if run["exit_code"]:
                        raise RuntimeError(f"{label} failed; see {run['stderr']}")
                    records = [json.loads(line.removeprefix("RESOURCE_STORAGE_BENCHMARK ")) for line in
                               Path(run["stdout"]).read_text(encoding="utf-8").splitlines()
                               if line.startswith("RESOURCE_STORAGE_BENCHMARK ")]
                    if len(records) != 1:
                        raise RuntimeError(f"Missing or ambiguous benchmark receipt: {label}")
                    receipt = records[0]
                    if (receipt.get("iterations") != options.iterations or receipt.get("actors") != count or
                            receipt.get("mode") != SCENARIOS.index(scenario) or receipt.get("accepted") != options.iterations or
                            not isinstance(receipt.get("checksum"), int)):
                        raise RuntimeError(f"Unexpected workload receipt: {label}")
                    if (not isinstance(receipt.get("generic_extent_contains_input"), bool) or
                            not isinstance(receipt.get("turret_extent_contains_input"), bool) or
                            receipt["generic_extent_contains_input"] != scenario.endswith("-hole")):
                        raise RuntimeError(f"Unexpected extent geometry: {label}")
                    geometry = f"g{int(receipt['generic_extent_contains_input'])}-t{int(receipt['turret_extent_contains_input'])}"
                    key = f"{count}/{scenario}/{geometry}"
                    if key in receipts and receipts[key] != receipt:
                        raise RuntimeError(f"Unstable workload receipt: {label}")
                    receipts[key] = receipt
                    run["receipt"] = receipt
                    run["geometry"] = geometry
                    run["cpu_seconds_per_query"] = run["cpu_seconds"] / options.iterations
                    run["wall_seconds_per_query"] = run["wall_seconds"] / options.iterations
        report["status"] = "passed"
    except (Exception, KeyboardInterrupt) as error:
        report["status"] = "failed"
        report["error"] = f"{type(error).__name__}: {error}"
        print(report["error"], file=sys.stderr)
    finally:
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        report["summary"] = {}
        for count in actors:
            for scenario in scenarios:
                cell = [r for r in report["runs"] if r["actors"] == count and r["scenario"] == scenario and "receipt" in r]
                for geometry in sorted({r["geometry"] for r in cell}):
                    runs = [r for r in cell if r["geometry"] == geometry]
                    keys = ("cpu_seconds", "wall_seconds", "cpu_seconds_per_query", "wall_seconds_per_query",
                            "peak_working_set_bytes", "peak_pagefile_bytes")
                    report["summary"][f"{count}/{scenario}/{geometry}"] = {
                        "samples": len(runs), **{key: statistics.median(r[key] for r in runs) for key in keys}}
        with (folder / "report.json").open("x", encoding="utf-8") as destination:
            json.dump(report, destination, indent=2)
            destination.write("\n")
        print(report["status"].upper(), folder / "report.json", flush=True)
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
