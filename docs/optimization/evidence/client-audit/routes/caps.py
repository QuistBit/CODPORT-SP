"""Compare software frame cadence by input at three caps on the same physical 60 Hz panel."""
import argparse
import csv
import gzip
import json
import math
from pathlib import Path
import statistics

SCENES = (
    ("still", "turn"), ("turn", "walk"), ("walk", "walk_turn"), ("walk_turn", "ordinary_route"),
    ("actors_view", "actors_away"), ("actors_away", "course_resumed"),
    ("ladder_watch", "course_resumed_after_ladder"),
)


def series(path):
    markers = {r[-1]: r[0] for r in json.loads((path / "markers.json").read_bytes())}
    swap = path / "all-swap-returns.csv.gz"
    if swap.is_file():
        hz = json.loads((path / "receipt.json").read_bytes())["settings"]["observer_hz"]
        with gzip.open(swap, "rt") as f:
            rows = list(csv.DictReader(f))
        stamps = [int(r["qpc"]) * 1_000_000_000 // hz for r in rows]
        domain = "successful WGL returns (CPU QPC)"
        threads = sorted({int(r["tid"]) for r in rows})
    else:
        with gzip.open(path / "camera.csv.gz", "rt") as f:
            observed = list(csv.DictReader(f))
        # A server-side snapshot can change while refdef retains its timestamp. One
        # stable observation per distinct world time avoids counting it twice.
        stamps = []
        prev = None
        for r in observed:
            clock = int(r["refdef_ms"])
            if clock != prev:
                stamps.append((int(r["qpc_in_ns"]) + int(r["qpc_out_ns"])) // 2)
            prev = clock
        threads = []
        domain = "first externally observed stable world camera update (CPU QPC)"
    result = {"domain": domain, "threads": threads, "input_intervals": {}}
    for start, end in SCENES:
        if path.name.startswith("retail-") and path.name != "retail-course" and start.startswith("actors_"):
            continue
        if start not in markers or end not in markers:
            continue
        selected = [t for t in stamps if markers[start] <= t < markers[end]]
        if len(selected) < 2:
            continue
        dt = [(v - u) * 1e-6 for u,v in zip(selected, selected[1:])]
        assert min(dt) >= 0
        ordered = sorted(dt)
        n = len(dt)
        result["input_intervals"][start] = {
            "n": n, "mean_ms": round(statistics.mean(dt), 4), "events_per_s": round(1000/statistics.mean(dt), 2),
            "p50_ms": round(statistics.median(dt), 4), "p95_ms": round(ordered[math.ceil(.95*n)-1], 4),
            "p99_ms": round(ordered[math.ceil(.99*n)-1], 4), "max_ms": round(max(dt), 4),
            "gt_25_ms": sum(v>25 for v in dt), "gt_33_333_ms": sum(v>100/3 for v in dt),
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    cases = ("retail-input", "retail-90", "retail-120", "b01-60", "b01-90", "b01-120", "b01-smp-60")
    result = {name: series(base / name) for name in cases}
    out = base / "cadence.json"
    if args.write:
        out.write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")
    else:
        assert json.loads(out.read_bytes()) == result, "Cadence replay mismatch"
    for name, data in result.items():
        print(name, {k: (v["events_per_s"],v["p95_ms"]) for k,v in data["input_intervals"].items()})


if __name__ == "__main__":
    main()
