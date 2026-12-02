"""Measure the exact controller range predicate and scoped storage wrapper.

Other wrapper leaves are controlled services. Empty/occupied refer to the
preloaded controller graph; measurements are not a complete storage chain.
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--iterations", type=positive_integer, default=32000000)
    parser.add_argument("--rounds", type=positive_integer, default=8)
    options = parser.parse_args()
    if os.name != "nt" or options.iterations > 100000000:
        parser.error("Windows process accounting and at most 100000000 iterations are required")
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
              "iterations_per_process": options.iterations, "rounds": options.rounds, "runs": [],
              "limitations": ["One binary baseline; no optimization candidate.",
                              "Only the controller subtree and NamesPrivate are production predicates.",
                              "Other storage leaves, including animation/resource subtrees, are controlled fixtures.",
                              "CPU/wall include setup, indirect dispatch and final validation.",
                              "Range extents describe ownership, not physical payload reads or copies.",
                              "CPU counters have finite resolution; VPS scheduling affects wall time.",
                              "No complete GAME tick, full storage chain or original ENGINE performance is measured."]}
    folder.mkdir(parents=True, exist_ok=True)
    receipts = {}
    try:
        api = windows_api()
        for index in range(1, options.rounds + 1):
            states, modes = ("empty", "occupied"), ("wrapper", "controller")
            if index % 2 == 0:
                states, modes = states[::-1], modes[::-1]
            for state in states:
                for mode in modes:
                    label = f"run-{index:02d}-{state}-{mode}"
                    command = [str(binary), "benchmark", str(options.iterations), mode, state]
                    run = measure(command, folder, label, api)
                    run.update(round=index, mode=mode, state=state, queries=options.iterations)
                    report["runs"].append(run)
                    if run["exit_code"]:
                        raise RuntimeError(f"{label} failed; see {run['stderr']}")
                    records = [json.loads(line.removeprefix("CONTROLLER_STORAGE_BENCHMARK ")) for line in
                               Path(run["stdout"]).read_text(encoding="utf-8").splitlines()
                               if line.startswith("CONTROLLER_STORAGE_BENCHMARK ")]
                    if len(records) != 1:
                        raise RuntimeError(f"Missing or ambiguous benchmark receipt: {label}")
                    receipt = records[0]
                    if (receipt.get("iterations") != options.iterations or
                            receipt.get("mode") != {"wrapper": 0, "controller": 1}[mode] or
                            receipt.get("occupied") != {"empty": 0, "occupied": 1}[state] or
                            receipt.get("accepted") != options.iterations or not isinstance(receipt.get("checksum"), int)):
                        raise RuntimeError(f"Unexpected workload receipt: {label}")
                    key = f"{state}/{mode}"
                    if key in receipts and receipts[key] != receipt:
                        raise RuntimeError(f"Unstable workload receipt: {label}")
                    receipts[key] = receipt
                    run["receipt"] = receipt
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
        for state in ("empty", "occupied"):
            for mode in ("wrapper", "controller"):
                runs = [r for r in report["runs"] if r["state"] == state and r["mode"] == mode and "receipt" in r]
                if runs:
                    keys = ("cpu_seconds", "wall_seconds", "cpu_seconds_per_query", "wall_seconds_per_query",
                            "peak_working_set_bytes", "peak_pagefile_bytes")
                    report["summary"][f"{state}/{mode}"] = {key: statistics.median(r[key] for r in runs) for key in keys}
        with (folder / "report.json").open("x", encoding="utf-8") as destination:
            json.dump(report, destination, indent=2)
            destination.write("\n")
        print(report["status"].upper(), folder / "report.json", flush=True)
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
