"""Measure retained actor-eye replay binaries with the existing Windows API.

Each sample includes the entire child process, fixture setup, hot loop and
validation. Paired mode alternates control/candidate and candidate/control.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import statistics
import sys


REPOSITORY = Path(__file__).resolve().parents[2]
DRIVER = REPOSITORY / "tools/tests/run_native_game_runtime.py"
METRICS = ("cpu_seconds", "wall_seconds", "peak_working_set_bytes", "peak_pagefile_bytes")


def positive_integer(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return number


def load_driver():
    sys.dont_write_bytecode = True
    specification = importlib.util.spec_from_file_location("native_game_runtime", DRIVER)
    driver = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(driver)
    return driver


def summarize(report):
    summary = {}
    for route in report["routes"]:
        entries = [run for run in report["runs"] if run["route"] == route and run["exit_code"] == 0]
        result = {}
        for variant in report["binaries"]:
            samples = [run for run in entries if run["variant"] == variant]
            if samples:
                result[variant] = {"samples": len(samples),
                                   "medians": {metric: statistics.median(run[metric] for run in samples)
                                               for metric in METRICS}}
        if report["mode"] == "paired":
            pairs = [pair for pair in report["pairs"] if pair["route"] == route]
            result["completed_pairs"] = len(pairs)
            if pairs:
                result["median_candidate_minus_control"] = {
                    metric: statistics.median(pair["candidate_minus_control"][metric] for pair in pairs)
                    for metric in METRICS}
                percentages = [pair["cpu_percent_change"] for pair in pairs
                               if pair["cpu_percent_change"] is not None]
                result["median_cpu_percent_change"] = statistics.median(percentages) if percentages else None
        summary[route] = result
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", type=Path, required=True)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--iterations", type=positive_integer, required=True)
    parser.add_argument("--rounds", type=positive_integer, default=8)
    parser.add_argument("--route", choices=("face", "turret", "unmounted"), action="append")
    parser.add_argument("--output-dir", type=Path, required=True, help="new or empty retained directory")
    options = parser.parse_args()
    routes = options.route or ["face", "turret", "unmounted"]
    if len(routes) != len(set(routes)):
        parser.error("--route entries must be distinct")
    binaries = {"control": options.control.resolve()}
    if options.candidate:
        binaries["candidate"] = options.candidate.resolve()
    for binary in binaries.values():
        if not binary.is_file():
            parser.error(f"binary does not exist: {binary}")
    destination = options.output_dir.resolve()
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        parser.error("--output-dir must be new or empty; existing files are kept")
    driver = load_driver()
    report = {
        "schema_version": 1,
        "status": "running",
        "mode": "paired" if options.candidate else "baseline",
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "source_sha": driver.git_output("rev-parse", "HEAD"),
        "source_status": driver.git_output("status", "--porcelain"),
        "production_sources": [
            {"path": path, "sha256": driver.sha256(REPOSITORY / path)}
            for path in ("src/game/gsc_host/g_cod1_actor_look_host.inc",
                         "src/game/gsc_host/g_cod1_actor_face_tags.inc",
                         "src/game/gsc_host/g_cod1_turret_actor_tags.inc",
                         "src/game/gsc_host/g_cod1_actor_unmounted_tags.inc",
                         "src/qcommon/cod1_actor_tags14.h")],
        "tracked_source_diff_sha256": hashlib.sha256(
            driver.git_bytes("diff", "--binary", "HEAD", "--", "src", "tools/tests")).hexdigest(),
        "tracked_source_diff_scope": "tracked changes under src and tools/tests",
        "measurement_driver": {"path": str(DRIVER), "sha256": driver.sha256(DRIVER)},
        "orchestrator_sha256": driver.sha256(Path(__file__)),
        "binaries": {name: {"path": str(path), "sha256": driver.sha256(path)}
                     for name, path in binaries.items()},
        "environment": {"os": platform.platform(), "cpu": platform.processor(),
                        "logical_cpu_count": os.cpu_count(), "python": sys.version},
        "iterations": options.iterations,
        "rounds": options.rounds,
        "routes": routes,
        "measurement_scope": "entire direct child process, including initialization, hot fixture loop and validation",
        "limitations": ["These samples do not execute a complete GAME server tick.",
                        "Wall time can include VPS scheduling delays without process CPU work.",
                        "Process CPU counters may quantize short samples."],
        "runs": [],
    }
    if options.candidate:
        report["pairs"] = []
    destination.mkdir(parents=True, exist_ok=True)
    try:
        api = driver.windows_api()
        for route in routes:
            for round_number in range(1, options.rounds + 1):
                order = list(binaries)
                if options.candidate and round_number % 2 == 0:
                    order.reverse()
                samples = {}
                for variant in order:
                    command = [str(binaries[variant]), "benchmark", str(options.iterations), route]
                    label = f"{route}-round-{round_number:02d}-{variant}"
                    run = driver.measure(command, destination, label, api)
                    run.update(route=route, round=round_number, variant=variant, order=order)
                    report["runs"].append(run)
                    samples[variant] = run
                    if run["exit_code"]:
                        raise RuntimeError(f"{label} exited with {run['exit_code']}; see {run['stderr']}")
                if options.candidate:
                    control, candidate = samples["control"], samples["candidate"]
                    delta = {metric: candidate[metric] - control[metric] for metric in METRICS}
                    percent = 100 * delta["cpu_seconds"] / control["cpu_seconds"] if control["cpu_seconds"] else None
                    report["pairs"].append({"route": route, "round": round_number, "order": order,
                                            "candidate_minus_control": delta, "cpu_percent_change": percent})
        report["status"] = "passed"
    except (Exception, KeyboardInterrupt) as error:
        report["status"] = "failed"
        report["error"] = f"{type(error).__name__}: {error}"
        print(report["error"], file=sys.stderr)
    finally:
        report["finished_utc"] = datetime.now(timezone.utc).isoformat()
        report["summary"] = summarize(report)
        with (destination / "report.json").open("x", encoding="utf-8") as output:
            json.dump(report, output, indent=2)
            output.write("\n")
        print(f"{report['status'].upper()} {destination / 'report.json'}", flush=True)
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
