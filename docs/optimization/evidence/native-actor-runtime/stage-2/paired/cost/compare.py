"""Recompute actor self-time for the two independent Training diagnostics."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[6]
sys.path.insert(0, str(ROOT / "tools/tests"))
from analyze_actor_audit import analyze, read_log, summarize


def measured(path):
    result = analyze(path, show_partition=True)
    _, actors, windows, samples, _ = read_log(path)
    if len(actors) == 7 and all("21" in goals and "23" in goals for goals in actors.values()):
        start = min(goals["21"] for goals in actors.values())
        stop = max(goals["23"] for goals in actors.values())
        result["course_goals_21_to_23"] = summarize(windows, samples, start, stop + 1, True)
    return result


def report():
    reference = HERE.parents[2] / "stage-1/candidate-cost.log.gz"
    before, after = measured(reference), measured(HERE / "candidate-cost.log.gz")
    result = {"stage_1": before, "stage_2": after}
    for window in ("route", "course_goals_21_to_23"):
        if window in before and window in after:
            a, b = before[window]["mean_self_ms"], after[window]["mean_self_ms"]
            result[window + "_difference_ms"] = {key: b[key] - a[key] for key in a}
    return result


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
