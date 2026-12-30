"""Summarize sv_gscTickProfile rows in one or more console.log files (legacy filenames also accepted).

Use separate logs and identical marker/time windows for the two executors.
An end marker includes the next completed tick. tick_ms measures due server
work including publication. The additional total assigns intervening no-tick
server calls to the first due tick of the next batch.
"""
import argparse
import json
import math
import statistics
from pathlib import Path


def distribution(values, budget):
    ordered = sorted(values)
    count = len(ordered)
    if not count:
        return None
    return {
        "count": count,
        "mean_ms": round(statistics.fmean(ordered), 4),
        "p95_ms": round(ordered[math.ceil(count * 0.95) - 1], 4),
        "max_ms": round(ordered[-1], 4),
        "over_budget": sum(value > budget for value in ordered),
    }


def read_interval(path, options):
    rows = []
    started = options.from_marker is None
    reached_end = options.through_marker is None
    waiting_for_tick = False
    aborted = 0
    with path.open(encoding="utf-8-sig", errors="replace") as log:
        for line in log:
            if not started:
                started = options.from_marker in line
            if not started:
                continue
            if options.through_marker and options.through_marker in line:
                waiting_for_tick = True
            if "[GSC_TICK_INVALID]" in line:
                raise ValueError(f"{path}: {line.strip()}")
            if "[GSC_TICK_ABORT]" in line:
                aborted += 1
            prefix = "[GSC_TICK] "
            if prefix not in line:
                continue
            fields = dict(pair.split("=", 1) for pair in line.split(prefix, 1)[1].split())
            if fields["map"] != options.map or fields["active"] != "1":
                continue
            t = int(fields["time"])
            if options.start_ms is not None and t < options.start_ms:
                continue
            if options.end_ms is not None and t > options.end_ms:
                continue
            row = {key: int(fields[key]) for key in ("time", "step", "n", "due", "split", "idle_n")}
            for key in ("total", "publish", "idle"):
                value = float(fields[key + "_us"]) / 1000
                if not math.isfinite(value) or value < 0:
                    raise ValueError(f"{path}: invalid {key} in {line.strip()}")
                row[key] = value
            if not 1 <= row["n"] <= row["due"] or row["publish"] > row["total"]:
                raise ValueError(f"{path}: invalid tick accounting in {line.strip()}")
            rows.append(row)
            if waiting_for_tick:
                reached_end = True
                break
    if not started or not reached_end or not rows:
        raise ValueError(f"{path}: missing marker or no completed active {options.map} ticks in interval")
    return rows, aborted


def analyze(path, options):
    rows, aborted = read_interval(path, options)
    budget = options.budget_ms
    return {
        "log": str(path),
        "map": options.map,
        "budget_ms": budget,
        "first_server_ms": rows[0]["time"],
        "last_server_ms": rows[-1]["time"],
        "tick_ms": distribution([row["total"] for row in rows], budget),
        "tick_plus_preceding_idle_ms": distribution([row["total"] + row["idle"] for row in rows], budget),
        "single_tick_batches_ms": distribution([row["total"] for row in rows if row["due"] == 1], budget),
        "catchup_ticks_ms": distribution([row["total"] for row in rows if row["due"] > 1], budget),
        "split_ticks": sum(row["split"] for row in rows),
        "aborted_in_log_window": aborted,
        "publish_ms_sum": round(sum(row["publish"] for row in rows), 4),
        "between_tick_server_calls": sum(row["idle_n"] for row in rows),
        "between_tick_server_ms_sum": round(sum(row["idle"] for row in rows), 4),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument("--map", default="training")
    parser.add_argument("--from-marker", help="start at a literal console marker")
    parser.add_argument("--through-marker", help="include the next completed tick after this marker")
    parser.add_argument("--start-ms", type=int, help="inclusive server time")
    parser.add_argument("--end-ms", type=int, help="inclusive server time")
    parser.add_argument("--budget-ms", type=float, default=2.0)
    args = parser.parse_args()
    if not math.isfinite(args.budget_ms) or args.budget_ms <= 0:
        parser.error("budget must be a positive finite number")
    try:
        print(json.dumps([analyze(path, args) for path in args.logs], indent=2))
    except (KeyError, OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
