"""Pair quiet/profiled SETANIM components to validate sampling overhead.

QPC categories are instrumented wall durations. Process CPU is a separate
whole-child measurement. This is not a production optimization experiment.
"""
import argparse
import json
import math
from pathlib import Path
import platform
import statistics
import sys

from benchmark_actor_setanim_transaction import checksum, one_json
from native_game_setanim_assets import prepare_setanim_assets
from native_game_resource_suites import validate_main
from run_native_game_runtime import ROOT, git_output, measure, require_x86, sha256, windows_api

CATEGORIES = ("goal_buffers", "private_ranges", "capture_request", "capture_actor_entity",
              "journal_stage", "commit", "current", "other")
MODES = ("ordinary", "specialized", "dense")
DETAIL_CATEGORIES = ("entry_dispatch", "fence_guards", "mg_prepare", "mg_row_guard",
                     "ordinary_closure", "cleanup", "bookkeeping", "residual")
SOURCE_DETAILS = set(DETAIL_CATEGORIES) - {"bookkeeping", "residual"}


def nonnegative_int(value):
    return type(value) is int and value >= 0


def validate_workload(text, n, mode, actors):
    receipt = one_json(text, "SETANIM_BENCHMARK ")
    layout = one_json(text, "SETANIM_LAYOUT ")
    counters = one_json(text, "SETANIM_COUNTERS ")
    reallocations = one_json(text, "SETANIM_REALLOC ")
    if any(not nonnegative_int(v) for v in (*receipt.values(), *layout.values())):
        raise ValueError("Invalid typed workload/layout receipt")
    expected = {"iterations": n, "mode": MODES.index(mode), "actors": actors, "accepted": n,
                "checksum": checksum(n, actors), "ordinals": 2078, "target": 1691}
    expected_layout = {"actor": 13376, "entity": 3128, "generic_header": 184, "request": 992,
                       "clone_block": 266008, "actor_capacity": 32, "ordinals": 2078}
    if receipt != expected or layout != expected_layout:
        raise ValueError("SETANIM workload, checksum or actual layout differs")
    if not counters or any(not nonnegative_int(v) or v for v in counters.values()):
        raise ValueError("Quiet/profiled comparison requires zero operation counters")
    if set(reallocations) != {"calls", "requested_bytes"} or any(not nonnegative_int(v) or v for v in reallocations.values()):
        raise ValueError("Quiet/profiled comparison requires zero reallocation counters")
    return {"receipt": receipt, "layout": layout, "counters": counters, "reallocations": reallocations}


def validate_profile(profile, variant, n, mode, actors, period, offset, build_id=None, extra_qpc_reads=0):
    # Schema is fixed together with the fixture before measurements.
    expected_keys = {"schema", "configuration", "enabled", "build_id", "period", "offset", "iterations", "actors", "samples",
                     "per_owner_counts", "first_sampled_ordinal", "last_sampled_ordinal", "frequency", "qpc_reads", "total_ticks",
                     "category_ticks", "entry_counts", "bookkeeping_ticks", "balanced", "monotonic", "final_depth", "max_depth", "clock_failures"}
    if set(profile) != expected_keys:
        raise ValueError("Unexpected SETANIM_PROFILE schema")
    if profile["configuration"] != variant or type(profile["enabled"]) is not bool or profile["enabled"] != (variant == "profiled"):
        raise ValueError("Binary profiling configuration differs from requested variant")
    if (type(profile["schema"]) is not int or profile["schema"] != 1 or not isinstance(profile["build_id"], str)
            or len(profile["build_id"]) != 64 or any(c not in "0123456789abcdef" for c in profile["build_id"])):
        raise ValueError("Missing profiling build identity/schema")
    if build_id is not None and profile["build_id"] != build_id:
        raise ValueError("Profile receipt differs from the pinned build manifest")
    scalar_fields = ("period", "offset", "iterations", "actors", "samples",
                     "frequency", "qpc_reads", "total_ticks", "final_depth", "max_depth", "clock_failures", "bookkeeping_ticks")
    if any(not nonnegative_int(profile[k]) for k in scalar_fields):
        raise ValueError("Invalid typed profile scalar")
    if (profile["period"], profile["offset"], profile["iterations"], profile["actors"]) != (period, offset, n, actors):
        raise ValueError("Sampling request differs from the executed workload")
    if profile["balanced"] is not True or profile["monotonic"] is not True or profile["final_depth"] or profile["clock_failures"]:
        raise ValueError("Profiler stack or timer invariants failed")
    for key in ("category_ticks", "entry_counts"):
        if set(profile[key]) != set(CATEGORIES) or any(not nonnegative_int(v) for v in profile[key].values()):
            raise ValueError("Invalid category receipt")
    if not isinstance(profile["per_owner_counts"], list) or len(profile["per_owner_counts"]) != actors or any(not nonnegative_int(v) for v in profile["per_owner_counts"]):
        raise ValueError("Invalid per-owner sample coverage")
    enabled = variant == "profiled"
    if not nonnegative_int(extra_qpc_reads) or (extra_qpc_reads and not enabled):
        raise ValueError("Invalid extra physical timer observation count")
    samples = n // period if enabled else 0
    per_owner = [n // (period * actors) if enabled else 0 for _ in range(actors)]
    if profile["samples"] != samples or profile["per_owner_counts"] != per_owner:
        raise ValueError("Sampling does not cover the expected owner/call set")
    if enabled and any(not nonnegative_int(profile[k]) for k in ("first_sampled_ordinal", "last_sampled_ordinal")):
        raise ValueError("Invalid typed sampled operation index")
    if (profile["first_sampled_ordinal"], profile["last_sampled_ordinal"]) != ((offset, offset + (samples-1)*period) if enabled else (None, None)):
        raise ValueError("First/last sampled operation indices differ")
    direct = mode != "dense"
    calls = {"goal_buffers": 3*samples, "private_ranges": 10*samples,
             "capture_request": samples, "capture_actor_entity": samples,
             "journal_stage": samples if direct else 0, "commit": samples if direct else 0,
             "current": 2*samples, "other": samples}
    if profile["entry_counts"] != calls:
        raise ValueError("Sampled category call counts differ from the actual source path")
    if sum(profile["category_ticks"].values()) != profile["total_ticks"]:
        raise ValueError("Exclusive categories do not partition the sampled interval")
    if profile["bookkeeping_ticks"] > profile["category_ticks"]["other"]:
        raise ValueError("Bookkeeping subset exceeds its containing category")
    if enabled:
        if not profile["frequency"] or not profile["total_ticks"] or profile["qpc_reads"] != 4 * sum(calls.values()) + extra_qpc_reads or profile["max_depth"] != 3:
            raise ValueError("Profiler timer observations differ from sampled boundaries")
    elif profile["frequency"] or profile["qpc_reads"] or profile["total_ticks"] or profile["max_depth"] or any(profile["category_ticks"].values()):
        raise ValueError("Disabled profiler performed observations")


def validate_detail(detail, profile, variant, n, mode, actors, period, offset, build_id):
    keys = {"schema", "enabled", "configuration", "build_id", "period", "offset", "iterations", "actors", "samples",
            "per_owner_counts", "first_sampled_ordinal", "last_sampled_ordinal", "frequency", "category_ticks", "entry_counts",
            "total_ticks", "top_other_ticks", "bookkeeping_ticks", "extra_qpc_reads", "qpc_reads", "balanced", "monotonic",
            "final_depth", "max_depth", "clock_failures"}
    if set(detail) != keys:
        raise ValueError("Unexpected SETANIM_DETAIL schema")
    enabled = variant == "profiled"
    if type(detail["schema"]) is not int or detail["schema"] != 1 or detail["enabled"] is not enabled:
        raise ValueError("Detail schema or enabled configuration differs")
    if detail["configuration"] != variant or detail["build_id"] != build_id:
        raise ValueError("Detail receipt differs from the pinned build")
    scalars = ("period", "offset", "iterations", "actors", "samples", "frequency", "total_ticks", "top_other_ticks",
               "bookkeeping_ticks", "extra_qpc_reads", "qpc_reads", "final_depth", "max_depth", "clock_failures")
    if any(not nonnegative_int(detail[k]) for k in scalars):
        raise ValueError("Invalid typed detail scalar")
    for k in ("category_ticks", "entry_counts"):
        if not isinstance(detail[k], dict) or set(detail[k]) != set(DETAIL_CATEGORIES) or any(not nonnegative_int(v) for v in detail[k].values()):
            raise ValueError("Invalid detail category receipt")
    if detail["balanced"] is not True or detail["monotonic"] is not True or detail["final_depth"] or detail["clock_failures"]:
        raise ValueError("Detail stack or clock invariants failed")
    if (detail["period"], detail["offset"], detail["iterations"], detail["actors"]) != (period, offset, n, actors):
        raise ValueError("Detail sampling request differs")
    samples = n // period if enabled else 0
    expected_owners = [n // (period * actors) if enabled else 0 for _ in range(actors)]
    if (not isinstance(detail["per_owner_counts"], list) or any(not nonnegative_int(v) for v in detail["per_owner_counts"])
            or detail["per_owner_counts"] != expected_owners or detail["samples"] != samples):
        raise ValueError("Detail sample/owner coverage differs")
    if enabled and any(not nonnegative_int(detail[k]) for k in ("first_sampled_ordinal", "last_sampled_ordinal")):
        raise ValueError("Invalid detail selected index type")
    if (detail["first_sampled_ordinal"], detail["last_sampled_ordinal"]) != ((offset, offset+(samples-1)*period) if enabled else (None, None)):
        raise ValueError("Detail selected indices differ")
    ordinary = mode == "ordinary"
    entries = {"entry_dispatch": samples, "fence_guards": 2*samples, "mg_prepare": samples, "mg_row_guard": samples,
               "ordinary_closure": samples if ordinary else 0, "cleanup": samples, "residual": samples,
               "bookkeeping": (54 if ordinary else 52)*samples}
    extra = (28 if ordinary else 24)*samples
    if detail["entry_counts"] != entries or detail["extra_qpc_reads"] != extra:
        raise ValueError("Detail source entries or physical timer formula differs")
    if sum(detail["category_ticks"].values()) != detail["total_ticks"] or detail["total_ticks"] != detail["top_other_ticks"]:
        raise ValueError("Details do not partition top-level other")
    if detail["bookkeeping_ticks"] != detail["category_ticks"]["bookkeeping"]:
        raise ValueError("Detail bookkeeping linkage differs")
    if enabled:
        if (detail["max_depth"] != 3 or detail["frequency"] != profile["frequency"] or not detail["total_ticks"]
                or detail["top_other_ticks"] != profile["category_ticks"]["other"]
                or detail["bookkeeping_ticks"] != profile["bookkeeping_ticks"] or detail["qpc_reads"] != profile["qpc_reads"]):
            raise ValueError("Detail/parent clock, partition or depth linkage differs")
    elif any(detail[k] for k in ("frequency", "total_ticks", "bookkeeping_ticks", "extra_qpc_reads", "qpc_reads", "max_depth")):
        raise ValueError("Disabled detail performed observations")
    return extra


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quiet", type=Path, required=True)
    parser.add_argument("--profiled", type=Path, required=True)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--period", type=int, default=127)
    parser.add_argument("--native-queries", type=int, default=200000)
    parser.add_argument("--dense-queries", type=int, default=20000)
    parser.add_argument("--pairs", type=int, default=8)
    parser.add_argument("--pilot-only", action="store_true")
    parser.add_argument("--detail", action="store_true", help="partition native other; compare only ordinary/specialized cells")
    parser.add_argument("--minimum-cpu-seconds", type=float, default=1)
    options = parser.parse_args()
    if not 64 <= options.period <= 10000 or math.gcd(options.period, 32) != 1:
        parser.error("period must be 64..10000 and coprime with 32")
    if (not 1 <= options.native_queries <= 900000 or not 1 <= options.dense_queries <= 900000
            or not 1 <= options.pairs <= 100 or not math.isfinite(options.minimum_cpu_seconds) or options.minimum_cpu_seconds < 1):
        parser.error("invalid query counts, pair count or minimum CPU duration")
    if not options.pilot_only and options.pairs != 8:
        parser.error("attribution acceptance requires exactly 8 pairs in each cell; use --pilot-only for calibration")
    for name in ("quiet", "profiled"):
        setattr(options, name, getattr(options, name).resolve())
        require_x86(getattr(options, name))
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
    cells = []
    for actors in (1, 32):
        for mode in MODES:
            if options.detail and mode == "dense":
                continue
            base = options.dense_queries if mode == "dense" else options.native_queries
            quantum = options.period * actors
            n = ((base + quantum - 1) // quantum) * quantum
            if n > 1000000:
                parser.error("rounded query count exceeds the native component limit")
            cells.append((mode, actors, n))
    pairs = 1 if options.pilot_only else options.pairs
    report = {"status": "running", "source_parent": git_output("rev-parse", "HEAD"),
              "driver_sha256": sha256(Path(__file__)), "pilot_only": options.pilot_only, "detail": options.detail,
              "binaries": [{"variant": name, "path": str(getattr(options, name)), "sha256": sha256(getattr(options, name))}
                           for name in ("quiet", "profiled")],
              "environment": {"os": platform.platform(), "cpu": platform.processor()},
              "scope": "same E0015 full-layout typed Invoke/Core component; controlled controller/current/clock/resource/frame admission; no VM/Session, mounted/detached, full GAME tick or production change",
              "measurement": "exclusive sampled QPC wall spans; separate whole-child process CPU/wall/memory including startup/prefill/cleanup; original PK3 preparation outside measured child",
              "predeclared_gate": {"maximum_median_cpu_overhead_percent_each_cell": 5,
                  "minimum_quiet_cpu_seconds": options.minimum_cpu_seconds,
                  "stable_largest_category_minimum_wins_in_8_profiles": 6,
                  "detail_source_cost_requires_largest_including_bookkeeping_and_residual": options.detail,
                  "sampling_period": options.period, "offset_policy": "(17 * zero_based_pair_index) % period"},
              "pairs": [], "resource_inputs": []}
    api = windows_api()
    try:
        manifests = {}
        for binary in report["binaries"]:
            path = Path(binary["path"]).parent / "actor-setanim-source-manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            variant = binary["variant"]
            if manifest.get("configuration") != variant or manifest.get("timing") is not True or manifest.get("profiling") is not (variant == "profiled"):
                raise ValueError("Binary configuration manifest differs from requested variant")
            if manifest.get("detail", False) is not (options.detail and variant == "profiled"):
                raise ValueError("Binary detail configuration differs from requested variant")
            manifests[variant] = manifest
            binary.update(manifest=str(path), manifest_sha256=sha256(path), build_id=manifest["build_id"])
        with prepare_setanim_assets(options.main, output, report) as cwd:
            for repeat in range(pairs):
                offset = 17 * repeat % options.period
                for mode, actors, n in cells if repeat % 2 == 0 else reversed(cells):
                    pair = {"pair": repeat+1, "mode": mode, "actors": actors, "queries": n,
                            "period": options.period, "offset": offset,
                            "order": ["quiet", "profiled"] if repeat % 2 == 0 else ["profiled", "quiet"]}
                    report["pairs"].append(pair)
                    for variant in pair["order"]:
                        step = measure([str(getattr(options, variant)), "benchmark", str(n), mode, str(actors),
                                        str(options.period), str(offset)], output,
                                       f'pair-{repeat+1:02d}-{mode}-{actors}-{variant}', api, cwd=cwd)
                        pair[variant] = step
                        if step["exit_code"]:
                            raise RuntimeError("Native profiling comparison failed; see retained logs")
                        text = Path(step["stdout"]).read_text(encoding="utf-8")
                        step.update(validate_workload(text, n, mode, actors))
                        profile = one_json(text, "SETANIM_PROFILE ")
                        step["profile"] = profile
                        extra = 0
                        if options.detail:
                            detail = one_json(text, "SETANIM_DETAIL ")
                            step["detail"] = detail
                            extra = validate_detail(detail, profile, variant, n, mode, actors, options.period, offset, manifests[variant]["build_id"])
                        validate_profile(profile, variant, n, mode, actors, options.period, offset, manifests[variant]["build_id"], extra)
                    if pair["quiet"]["cpu_seconds"] < options.minimum_cpu_seconds:
                        raise ValueError("Quiet pilot/paired process is too short for the CPU gate")
                    pair["cpu_overhead_percent"] = (pair["profiled"]["cpu_seconds"] / pair["quiet"]["cpu_seconds"]-1)*100
                    pair["wall_overhead_percent"] = (pair["profiled"]["wall_seconds"] / pair["quiet"]["wall_seconds"]-1)*100
        for binary in report["binaries"]:
            if sha256(Path(binary["path"])) != binary["sha256"] or sha256(Path(binary["manifest"])) != binary["manifest_sha256"]:
                raise ValueError("Binary or build manifest changed during measurements")
        report["summary"] = []
        for mode, actors, n in cells:
            rows = [p for p in report["pairs"] if p["mode"] == mode and p["actors"] == actors]
            largest = [max(p["profiled"]["profile"]["category_ticks"], key=p["profiled"]["profile"]["category_ticks"].get) for p in rows]
            median_overhead = statistics.median(p["cpu_overhead_percent"] for p in rows)
            summary = {"mode": mode, "actors": actors, "queries": n, "pairs": len(rows),
                "median_cpu_overhead_percent": median_overhead,
                "median_wall_overhead_percent": statistics.median(p["wall_overhead_percent"] for p in rows),
                "overhead_gate_passed": median_overhead <= 5,
                "median_quiet_cpu_us_per_operation": statistics.median(p["quiet"]["cpu_seconds"] * 1e6 / n for p in rows),
                "median_profiled_cpu_us_per_operation": statistics.median(p["profiled"]["cpu_seconds"] * 1e6 / n for p in rows),
                "minimum_quiet_process_cpu_seconds": min(p["quiet"]["cpu_seconds"] for p in rows),
                "peak_working_set_bytes": max(p[v]["peak_working_set_bytes"] for p in rows for v in ("quiet", "profiled")),
                "largest_category_counts": {c: largest.count(c) for c in CATEGORIES},
                "instrumented_wall_categories": {}}
            for category in CATEGORIES:
                summary["instrumented_wall_categories"][category] = {
                    "median_us_per_sample": statistics.median(p["profiled"]["profile"]["category_ticks"][category] * 1e6 /
                         p["profiled"]["profile"]["frequency"] / p["profiled"]["profile"]["samples"] for p in rows),
                    "median_fraction_of_sampled_wall": statistics.median(p["profiled"]["profile"]["category_ticks"][category] /
                         p["profiled"]["profile"]["total_ticks"] for p in rows)}
            summary["stable_largest_category"] = next((c for c in CATEGORIES if len(rows) >= 8 and largest.count(c) >= 6), None)
            if options.detail:
                detail_largest = [max(p["profiled"]["detail"]["category_ticks"], key=p["profiled"]["detail"]["category_ticks"].get) for p in rows]
                summary["detail_largest_counts"] = {c: detail_largest.count(c) for c in DETAIL_CATEGORIES}
                summary["stable_largest_detail"] = next((c for c in DETAIL_CATEGORIES if len(rows) >= 8 and detail_largest.count(c) >= 6), None)
                summary["source_phase_cost_proof"] = summary["stable_largest_detail"] in SOURCE_DETAILS
                summary["instrumented_wall_details"] = {}
                for category in DETAIL_CATEGORIES:
                    summary["instrumented_wall_details"][category] = {
                        "median_us_per_sample": statistics.median(p["profiled"]["detail"]["category_ticks"][category]*1e6 /
                             p["profiled"]["detail"]["frequency"] / p["profiled"]["detail"]["samples"] for p in rows),
                        "median_fraction_of_other": statistics.median(p["profiled"]["detail"]["category_ticks"][category] /
                             p["profiled"]["detail"]["total_ticks"] for p in rows)}
            report["summary"].append(summary)
        report["overhead_gate_passed"] = all(r["overhead_gate_passed"] for r in report["summary"])
        report["stability_gate_passed"] = all(r["stable_largest_detail" if options.detail else "stable_largest_category"] is not None for r in report["summary"])
        report["decision"] = ("CALIBRATED" if options.pilot_only else "INCONCLUSIVE_OVERHEAD" if not report["overhead_gate_passed"]
                              else "INCONCLUSIVE_UNSTABLE" if not report["stability_gate_passed"] else "ACCEPTED_ATTRIBUTION")
        if options.detail:
            report["eligible_source_cells"] = [{"mode": r["mode"], "actors": r["actors"], "phase": r["stable_largest_detail"]}
                for r in report["summary"] if r["source_phase_cost_proof"]] if report["overhead_gate_passed"] and report["stability_gate_passed"] else []
            report["source_phase_cost_proof_available"] = bool(report["eligible_source_cells"])
            if report["decision"] == "ACCEPTED_ATTRIBUTION":
                report["decision"] = "ACCEPTED_DETAIL_SOURCE_EVIDENCE" if report["source_phase_cost_proof_available"] else "NO_CANDIDATE_COST_PROOF"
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
