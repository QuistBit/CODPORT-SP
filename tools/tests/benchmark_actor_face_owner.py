"""Measure production FACE Current/Fence over preloaded synthetic owner states.

Alternate operation and actor-count order on a retained MSVC x86 --timing
binary. CPU, wall and memory cover each whole process, including setup.
This baseline does not load resources or execute a complete GAME tick.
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
    parser.add_argument("--iterations", type=positive_integer, default=500000)
    parser.add_argument("--rounds", type=positive_integer, default=8)
    parser.add_argument("--actors", type=int, choices=range(1, 33), action="append",
                        help="repeat to measure several owner working sets; default 1 and 32")
    options = parser.parse_args()
    actors = options.actors or [1, 32]
    if len(set(actors)) != len(actors):
        parser.error("--actors entries must be distinct")
    if options.iterations > 10000000:
        parser.error("--iterations must not exceed 10000000")
    if os.name != "nt":
        parser.error("Windows process accounting is required")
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
              "drivers": [{"path": str(path.relative_to(ROOT)), "sha256": sha256(path)} for path in
                          (Path(__file__), ROOT / "tools/tests/benchmark_actor_eye_query.py",
                           ROOT / "tools/tests/run_native_game_runtime.py")],
              "environment": {"os": platform.platform(), "cpu": platform.processor(),
                              "logical_cpu_count": os.cpu_count(), "python": sys.version},
              "iterations_per_process": options.iterations, "rounds": options.rounds,
              "actor_counts": actors, "runs": [],
              "limitations": ["One source/binary baseline, no optimization candidate.",
                              "Readiness/clock/storage authority leaves are controlled fixture services.",
                              "No FS acquisition, ActorFaceQueryBones, original GSC or full provider chain.",
                              "CPU and wall include setup, context selection and validation.",
                              "Actor counts vary the working set at the same total query count.",
                              "VPS scheduling affects wall time; CPU accounting has finite resolution.",
                              "No complete GAME tick or original-engine performance is measured."]}
    folder.mkdir(parents=True, exist_ok=True)
    receipts = {}
    try:
        api = windows_api()
        for index in range(1, options.rounds + 1):
            modes = ("current", "fence")
            order = actors
            if index % 2 == 0:
                modes, order = modes[::-1], actors[::-1]
            for count in order:
                for mode in modes:
                    label = f"run-{index:02d}-actors-{count:02d}-{mode}"
                    command = [str(binary), "benchmark", str(options.iterations), mode, str(count)]
                    run = measure(command, folder, label, api)
                    run.update(round=index, mode=mode, actors=count, queries=options.iterations)
                    report["runs"].append(run)
                    if run["exit_code"]:
                        raise RuntimeError(f"{label} failed; see {run['stderr']}")
                    records = [json.loads(line.removeprefix("FACE_OWNER_BENCHMARK ")) for line in
                               Path(run["stdout"]).read_text(encoding="utf-8").splitlines()
                               if line.startswith("FACE_OWNER_BENCHMARK ")]
                    if len(records) != 1:
                        raise RuntimeError(f"Missing or ambiguous benchmark receipt: {label}")
                    receipt = records[0]
                    if (receipt.get("iterations") != options.iterations or receipt.get("actors") != count or
                            receipt.get("mode") != {"current": 0, "fence": 1}[mode] or
                            receipt.get("accepted") != options.iterations or not isinstance(receipt.get("checksum"), int)):
                        raise RuntimeError(f"Unexpected workload receipt: {label}")
                    key = f"{count}/{mode}"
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
        for count in actors:
            for mode in ("current", "fence"):
                runs = [r for r in report["runs"] if r["actors"] == count and r["mode"] == mode
                        and r["exit_code"] == 0 and "receipt" in r]
                if runs:
                    metrics = ("cpu_seconds", "wall_seconds", "cpu_seconds_per_query", "wall_seconds_per_query",
                               "peak_working_set_bytes", "peak_pagefile_bytes")
                    report["summary"][f"{count}/{mode}"] = {key: statistics.median(r[key] for r in runs) for key in metrics}
        with (folder / "report.json").open("x", encoding="utf-8") as destination:
            json.dump(report, destination, indent=2)
            destination.write("\n")
        print(report["status"].upper(), folder / "report.json", flush=True)
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
