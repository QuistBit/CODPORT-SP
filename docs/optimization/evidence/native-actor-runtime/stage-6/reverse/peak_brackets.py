"""Locate long logical ticks in the reverse run using the original QPC brackets."""
import argparse
from bisect import bisect_left
import csv
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
OBSERVER = ROOT.parents[5] / "tools/tests/actor_owner_observer"
sys.path.insert(0, str(OBSERVER))
from slice_intervals import completed_bounds, integrated_time, union
from verify_slice_measurements import load_trace


def table(path):
    with gzip.open(path, "rt", newline="") as file:
        return list(csv.DictReader(file))


def locate(label):
    metadata = json.loads((ROOT / f"{label}.json").read_bytes())
    first, last = metadata["intervals"]["before_m1"]["logical_ms"]
    _, hz, _, spans, _, _, _, _, marks = load_trace(
        ROOT / f"{label}-qpc.csv.gz", metadata["qpc_frequency"])
    # Each recorded process loads Training first.
    begin = spans["spawn"][0][0]
    end = spans["spawn"][1][0] if len(spans["spawn"]) > 1 else float("inf")
    bounds = completed_bounds(spans, marks, begin, end, first, last, False)
    points = [clock for clock, _ in bounds]
    ms = 1000 / hz
    names = ("frame", "barrier", "client_slice", "incoming_packet")
    cumulative = integrated_time(union([(a, b) for k in names for a, b, *_ in spans[k]]), points)
    elapsed = [(b - a) * ms for a, b in zip(cumulative, cumulative[1:])]
    stages = table(ROOT / f"{label}-stages.csv.gz")
    cpu = table(ROOT / f"{label}-cpu.csv.gz")
    stamps = [int(row["qpc_ns"]) * hz / 1e9 for row in cpu]
    peaks = []
    for ix in sorted(range(len(elapsed)), key=lambda i: -elapsed[i])[:6]:
        lo, hi = points[ix:ix + 2]
        target = bounds[ix + 1][1]
        by_scope = {}
        for k in (*names, "game_open", "game_partial", "game_finish", "cap_wait", "pace"):
            overlap = union([(max(a, lo), min(b, hi)) for a, b, *_ in spans[k] if a < hi and b > lo])
            by_scope[k] = round(sum(b - a for a, b in overlap) * ms, 4)
        game = [s for s in stages if s["stage"] == "game" and s["map"] == "training"
                and int(s["first"]) <= target <= int(s["last"])]
        assert len(game) == 1
        sample = game[0]
        i, j = max(0, bisect_left(stamps, lo) - 1), min(len(cpu) - 1, bisect_left(stamps, hi))
        # Process CPU sums all threads. A subsecond stall cannot be assigned
        # to the main thread or to I/O from this external sample.
        dt = (stamps[j] - stamps[i]) * ms
        process_ms = sum((int(cpu[j][key]) - int(cpu[i][key])) * 1e-4 for key in ("game_kernel", "game_user"))
        peaks.append({"target": target, "qpc_bounds": [lo, hi], "wall_ms": round((hi - lo) * ms, 4),
                      "server_and_packets_ms": round(elapsed[ix], 4), "brackets_ms": by_scope,
                      "game_group": [int(sample["first"]), int(sample["last"])],
                      "game_group_max_tick_ms": round(int(sample["max_tick_ticks"]) * 1000 / int(sample["hz"]), 4),
                      "system_sample_wall_ms": round(dt, 4), "all_process_threads_cpu_ms": round(process_ms, 4)})
    return {"ticks": len(elapsed),
            "server_and_packets_above_ms": {str(t): sum(x > t for x in elapsed) for t in (35, 50, 100, 200, 300)},
            "peaks": peaks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    path = ROOT / "peak-brackets.json"
    actual = {label: locate(label) for label in ("candidate", "control")}
    if args.record:
        path.write_bytes((json.dumps(actual, indent=2) + "\n").encode())
    assert json.loads(path.read_bytes()) == actual
    print("Reverse tick peaks and QPC intersections verified")
