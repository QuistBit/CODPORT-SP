"""Paired A/B and B/A for the bounded FACE resource operation, not a GAME tick."""
import argparse
import json
from pathlib import Path
import statistics
import sys

from benchmark_actor_face_resource import one_json, checksum
from native_game_resource_suites import prepare_resources, validate_main
from run_native_game_runtime import ROOT, git_output, measure, require_x86, sha256, windows_api


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--control", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--main", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    p.add_argument("--warm-queries", type=int, default=200000)
    p.add_argument("--cold-queries", type=int, default=400)
    p.add_argument("--pairs", type=int, default=8)
    a = p.parse_args()
    if not 1 <= a.warm_queries <= 10000000 or not 1 <= a.cold_queries <= 10000000 or a.pairs < 1:
        p.error("positive query counts <=10000000 and positive pair count required")
    a.control, a.candidate = a.control.resolve(), a.candidate.resolve()
    for binary in (a.control, a.candidate): require_x86(binary)
    try: a.main = validate_main(a.main)
    except ValueError as e: p.error(str(e))
    out = a.output_dir.resolve()
    install = a.main.parent if a.main.name.lower() == "main" else a.main
    if out == ROOT or out in ROOT.parents or out.is_relative_to(ROOT / "src") or out.is_relative_to(ROOT / ".git") or out.is_relative_to(install):
        p.error("output must stay outside original resources, production and Git metadata")
    if out.exists() and (not out.is_dir() or any(out.iterdir())): p.error("output must be new or empty")
    out.mkdir(parents=True, exist_ok=True)
    report = {"status": "running", "source_parent": git_output("rev-parse", "HEAD"),
        "driver_sha256": sha256(Path(__file__)), "control": {"path": str(a.control), "sha256": sha256(a.control)},
        "candidate": {"path": str(a.candidate), "sha256": sha256(a.candidate)},
        "scope": "whole child; actual Read/Resource/reset/cleanup/fences plus fixture template copy and stdio FS; no sampler, full public Matrix entry or complete GAME tick",
        "gates_declared_before_candidate": {"minimum_call_reduction_bytes": 2048,
            "max_each_cell_median_cpu_regression_percent": 3,
            "speed_claim_warm_median_max_percent": -2, "speed_claim_warm_min_wins": 12,
            "speed_claim_min_wins_each_warm_cell": 6},
        "steps": [], "resource_inputs": [], "pairs": []}
    checksums = {n: checksum(n) for n in {a.warm_queries, a.cold_queries}}
    api = windows_api()
    try:
        with prepare_resources("actor-face-resource", a.main, a.candidate, out, report, measure, api) as resources:
            cells = [("warm", 0, 1, a.warm_queries), ("cold", 1, 1, a.cold_queries),
                     ("warm", 0, 32, a.warm_queries), ("cold", 1, 32, a.cold_queries)]
            for index in range(a.pairs):
                for mode, mode_id, actors, n in cells if index % 2 == 0 else reversed(cells):
                    pair = {"pair": index+1, "mode": mode, "actors": actors, "queries": n,
                            "order": ["control", "candidate"] if index % 2 == 0 else ["candidate", "control"]}
                    report["pairs"].append(pair)
                    for variant in pair["order"]:
                        binary = getattr(a, variant)
                        run = measure([str(binary), "benchmark", str(n), mode, str(actors)], out,
                            f"pair-{index+1:02d}-{mode}-{actors}-{variant}", api, cwd=resources["cwd"])
                        pair[variant] = run
                        if run["exit_code"]: raise RuntimeError("Native paired benchmark failed")
                        text = Path(run["stdout"]).read_text(encoding="utf-8")
                        receipt = one_json(text, "FACE_RESOURCE_BENCHMARK ")
                        layout = one_json(text, "FACE_RESOURCE_LAYOUT ")
                        counters = one_json(text, "FACE_RESOURCE_COUNTERS ")
                        run.update(receipt=receipt, layout=layout, counters=counters)
                        expected = {"iterations": n, "queries": n, "mode": mode_id, "actors": actors, "accepted": n,
                            "checksum": checksums[n], "models": 4, "bones": 104, "tag": 77,
                            "cache_entries_before_final_reset": 1, "cache_entries_after_final_reset": 0,
                            "allocation_tracking_enabled": False, "cache_resets_in_operations": n if mode_id else 0,
                            "final_cache_teardown_in_counters": False}
                        if receipt != expected or any(counters.values()): raise ValueError("Wrong workload/receipt or instrumented binary")
                    before, after = pair['control'], pair['candidate']
                    layouts = [dict(before['layout']), dict(after['layout'])]
                    sizes = [layout.pop('call') for layout in layouts]
                    if layouts[0] != layouts[1] or sizes[0]-sizes[1] < 2048:
                        raise ValueError("Cache/topology layout drift or insufficient call footprint reduction")
                    if min(before['cpu_seconds'], after['cpu_seconds']) < 0.75:
                        raise ValueError("Increase query counts: process CPU is too short for the paired gate")
                    pair['call_reduction_bytes'] = sizes[0]-sizes[1]
                    pair['cpu_delta_percent'] = 100*(after['cpu_seconds']/before['cpu_seconds']-1)
                    pair['wall_delta_percent'] = 100*(after['wall_seconds']/before['wall_seconds']-1)
        summary = []
        for mode, _, actors, n in cells:
            rows = [r for r in report['pairs'] if r['mode'] == mode and r['actors'] == actors]
            summary.append({'mode': mode, 'actors': actors, 'queries_per_process': n, 'pairs': len(rows),
                'median_cpu_delta_percent': statistics.median(r['cpu_delta_percent'] for r in rows),
                'median_wall_delta_percent': statistics.median(r['wall_delta_percent'] for r in rows),
                'wins': sum(r['cpu_delta_percent'] < 0 for r in rows),
                'ties': sum(r['cpu_delta_percent'] == 0 for r in rows),
                'losses': sum(r['cpu_delta_percent'] > 0 for r in rows)})
        warm = [r for r in report['pairs'] if r['mode'] == 'warm']
        speed = (statistics.median(r['cpu_delta_percent'] for r in warm) <= -2
                 and sum(r['cpu_delta_percent'] < 0 for r in warm) >= 12
                 and all(r['wins'] >= 6 for r in summary if r['mode'] == 'warm'))
        no_regression = all(r['median_cpu_delta_percent'] <= 3 for r in summary)
        report.update(status='passed', summary=summary, no_regression_gate_passed=no_regression,
            warm_aggregate_median_cpu_delta_percent=statistics.median(r['cpu_delta_percent'] for r in warm),
            speed_claim_gate_passed=speed, provisional_decision='ACCEPTED_SPEED' if no_regression and speed else
            'ARCHITECTURAL_ONLY' if no_regression else 'REJECTED_PERFORMANCE')
    except Exception as error:
        report['status'] = 'failed'; report['error'] = f'{type(error).__name__}: {error}'
        print(report['error'], file=sys.stderr)
    finally:
        (out/'report.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(f"{report['status'].upper()} {out/'report.json'}")
    return 0 if report['status'] == 'passed' else 1


if __name__ == '__main__': sys.exit(main())
