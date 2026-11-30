"""Recompute GAME stage partitions from the published five-tick QPC counters."""
import argparse
import collections
import csv
import gzip
import json
from pathlib import Path


def partition(windows, parent, children, siblings=()):
    sums = collections.Counter()
    spans = []
    ticks = 0
    for (first, last, count, hz), stages in sorted(windows.items()):
        if parent not in stages:
            continue
        ticks += count
        spans.append((first, last))
        times = {child: stages.get(child, 0) for child in children}
        remainder = parent + "_outside_listed_children"
        times[remainder] = stages[parent] - sum(times.values())
        assert min(times.values()) >= 0
        assert sum(times.values()) == stages[parent]
        for sibling in siblings:
            times[sibling] = stages.get(sibling, 0)
        for name, counter in times.items():
            sums[name] += counter * 1000 / hz
    return {
        "ticks": ticks,
        "first": spans[0][0],
        "last": spans[-1][1],
        "mean_ms_per_tick": {key: round(value / ticks, 6) for key, value in sums.items()},
    }


def measure(stream, interval):
    start, end = interval
    windows = collections.defaultdict(dict)
    for row in stream:
        key = tuple(int(row[field]) for field in ("first", "last", "ticks", "hz"))
        if row["map"] != "training" or key[0] < start or key[1] > end:
            continue
        assert row["stage"] not in windows[key]
        windows[key][row["stage"]] = int(row["sum_ticks"])
    return {
        "logical_interval": interval,
        "game": partition(windows, "game", ("gsc", "entities", "ai", "game_post")),
        "native": partition(
            windows, "native", ("course", "vm_current", "vm_exclusive", "native_other"),
            siblings=("actors",),
        ),
    }


def verify(folder):
    frozen = json.loads((folder / "disjoint-game-stages.json").read_text())
    for name in ("control", "candidate"):
        report = json.loads((folder / (name + ".json")).read_text())
        for point, run in report["intervals"].items():
            with gzip.open(folder / (name + "-stages.csv.gz"), "rt", newline="") as file:
                actual = measure(csv.DictReader(file), run["logical_ms"])
            assert frozen[name][point] == actual, (name, point, actual)
            print(name, point, "OK", actual["game"]["ticks"], "GAME ticks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    verify(parser.parse_args().folder)
