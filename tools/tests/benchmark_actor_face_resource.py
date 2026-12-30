"""Repeated single-source FACE resource baseline; not a full tag query or tick.

Use the quiet EXE normally, or --counted with the canonical EXE and small query
counts. Private original inputs are removed on success and failure. Every run
requires the exact resource receipt and retains partial evidence on refusal.
"""
import argparse
import json
from pathlib import Path
import platform
import statistics
import sys

from native_game_resource_suites import prepare_resources, validate_main
from run_native_game_runtime import ROOT, git_output, measure, require_x86, sha256, windows_api


def one_json(text, prefix):
    rows = [line[len(prefix):] for line in text.splitlines() if line.startswith(prefix)]
    if len(rows) != 1:
        raise ValueError(f"Missing or ambiguous {prefix.strip()} receipt")
    return json.loads(rows[0])


def checksum(n):
    value = 0
    for _ in range(n):
        value = ((value * 16777619) & ((1 << 64) - 1)) ^ 104
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--warm-queries", type=int, default=200000)
    parser.add_argument("--cold-queries", type=int, default=2000)
    parser.add_argument("--rounds", type=int, default=8)
    parser.add_argument("--counted", action="store_true", help="validate canonical counters instead of quiet zeros")
    options = parser.parse_args()
    if not 1 <= options.warm_queries <= 10000000 or not 1 <= options.cold_queries <= 10000000 or options.rounds < 1:
        parser.error("query counts must be 1..10000000 and rounds positive")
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
              "scope": "whole direct child; actual Read/Resource/Reset/cleanup and pre/post Fence plus fixture call-template copy and stdio FS; no sampler, public tag query or full GAME tick",
              "comparison": "single source, different warm/cold workloads; no performance candidate or A/B acceleration claim",
              "steps": [], "runs": [], "resource_inputs": []}
    expected_checksums = {n: checksum(n) for n in {options.warm_queries, options.cold_queries}}
    api = windows_api()
    try:
        with prepare_resources("actor-face-resource", options.main, options.binary, output, report, measure, api) as resources:
            cells = [("warm", 0, 1, options.warm_queries), ("cold", 1, 1, options.cold_queries),
                     ("warm", 0, 32, options.warm_queries), ("cold", 1, 32, options.cold_queries)]
            for repeat in range(options.rounds):
                for mode, mode_id, actors, n in cells if repeat % 2 == 0 else reversed(cells):
                    result = measure([str(options.binary), "benchmark", str(n), mode, str(actors)], output,
                                     f"run-{repeat+1:02d}-{mode}-{actors}", api, cwd=resources["cwd"])
                    result.update(round=repeat+1, mode=mode, actors=actors, queries=n)
                    report["runs"].append(result)
                    if result["exit_code"]:
                        raise RuntimeError("Native benchmark failed; see retained logs")
                    text = Path(result["stdout"]).read_text(encoding="utf-8")
                    receipt = one_json(text, "FACE_RESOURCE_BENCHMARK ")
                    counters = one_json(text, "FACE_RESOURCE_COUNTERS ")
                    layout = one_json(text, "FACE_RESOURCE_LAYOUT ")
                    result.update(receipt=receipt, counters=counters, layout=layout)
                    expected = {"iterations": n, "queries": n, "mode": mode_id, "actors": actors, "accepted": n,
                                "checksum": expected_checksums[n], "models": 4, "bones": 104, "tag": 77,
                                "cache_entries_before_final_reset": 1, "cache_entries_after_final_reset": 0,
                                "allocation_tracking_enabled": False, "cache_resets_in_operations": n if mode_id else 0,
                                "final_cache_teardown_in_counters": False}
                    if receipt != expected or layout["models"] != 4 or layout["bones"] != 104 or layout["tag"] != 77 or layout["actor_capacity"] != 32:
                        raise ValueError("Resource workload or checksum differs from the selected input")
                    if options.counted:
                        expected_counters = {"allocations": 16*n if mode_id else n, "frees": 16*n-7 if mode_id else n,
                            "opens": 8*n if mode_id else 0, "reads": 8*n if mode_id else 0,
                            "closes": 8*n if mode_id else 0, "current_callbacks": 27*n if mode_id else 2*n,
                            "creates": n if mode_id else 0, "full_frees": n-1 if mode_id else 0,
                            "operations": n, "accepted": n, "tracked_live_allocations": 0}
                        if any(counters.get(key) != value for key, value in expected_counters.items()):
                            raise ValueError("Resource counters differ from the source operation formula")
                        if not mode_id and counters["allocated_bytes"] != n * layout["call"]:
                            raise ValueError("Warm call allocation byte count differs from actual call layout")
                    elif any(counters.values()):
                        raise ValueError("Timing requires a quiet binary without observation counters")
        report["summary"] = []
        for mode, _, actors, n in cells:
            rows = [r for r in report["runs"] if r["mode"] == mode and r["actors"] == actors]
            report["summary"].append({"mode": mode, "actors": actors, "queries_per_process": n, "repetitions": len(rows),
                "median_cpu_us_per_operation": statistics.median(r["cpu_seconds"] * 1e6 / n for r in rows),
                "median_wall_us_per_operation": statistics.median(r["wall_seconds"] * 1e6 / n for r in rows),
                "peak_working_set_bytes": max(r["peak_working_set_bytes"] for r in rows)})
        report["status"] = "passed"
    except Exception as error:
        report["status"] = "failed"
        report["error"] = f"{type(error).__name__}: {error}"
        print(report["error"], file=sys.stderr)
    finally:
        (output / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{report['status'].upper()} {output / 'report.json'}")
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
