"""Recover Stage 1 measurements from a fresh capture; write JSON to stdout."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import re
import statistics
import struct
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze_server_ticks import read_interval
from console_log import console_log_path

HEADER, ITEM = struct.Struct("<Iiiiq"), struct.Struct("<qIii")


def distribution(values, limit=None):
    ordered = sorted(values)
    if not ordered or ordered[0] < 0:
        raise ValueError("Missing or negative timing samples")
    n = len(ordered)
    result = {"n": n, "mean": round(statistics.fmean(ordered), 5),
              "p95": round(ordered[math.ceil(.95*n)-1], 5),
              "p99": round(ordered[math.ceil(.99*n)-1], 5), "max": round(ordered[-1], 5)}
    if limit is not None:
        result.update(threshold=limit, over=sum(item > limit for item in ordered))
    return result


def read_trace(path):
    data = path.read_bytes()
    version, count, capacity, stride, hz = HEADER.unpack_from(data)
    if (version, capacity, stride) != (1, 524288, ITEM.size) or not 0 < count <= capacity or hz <= 0:
        raise ValueError("Invalid or exhausted trace buffer")
    if len(data) != HEADER.size + capacity*stride:
        raise ValueError("Truncated trace")
    starts, swaps, spans = {}, [], defaultdict(list)
    closing = {3: 2, 5: 4, 8: 7, 10: 7, 12: 11}
    stream = memoryview(data)[HEADER.size:HEADER.size + count*stride]
    for index, (stamp, tid, event, arg) in enumerate(ITEM.iter_unpack(stream)):
        if not stamp:
            raise ValueError("Incomplete trace row")
        if event == 1:
            swaps.append(stamp)
        elif event in (2, 4, 7, 9, 11):
            key = (tid, 7 if event == 9 else event)
            if key in starts:
                raise ValueError(f"Overlapping trace regions {key}")
            starts[key] = stamp
        else:
            key = tid, closing[event]
            if key not in starts and event == 10 and index <= 10:
                continue  # program can start in the tail of Com_Frame
            spans[key[1]].append((starts.pop(key), stamp, arg))
    return count, hz, spans, swaps


def check_route(log):
    if re.findall(r"^Server: (\w+)", log, re.M) != ["training", "us_intro"]:
        raise ValueError("Expected Training and its normal us_intro transition")
    if re.search(r"^\s*ERROR:|\[GSC R77\] (?:start|frame|prepare) failed", log, re.M):
        raise ValueError("Script or engine error during route")
    if log.count("experimental stack VM selected") != 2:
        raise ValueError("Expected stack VM on both maps")
    pos = 0
    for marker in ("z:        here.", "z:        got2carbine", "z:       carbine1",
                   "TRAINING_EXPLOSIVESPLANTED", "ORIGINAL_VICTORY_SCREEN_REQUESTED",
                   "ORIGINAL_NEXT_MAP_QUEUED us_intro", "Server: us_intro",
                   "prepared maps/us_intro.gsc", "Going from CS_PRIMED to CS_ACTIVE",
                   "[GSC R77] started at game time", "SOUND_SENT alias=us_introbrief_foley1 "):
        pos = log.index(marker, pos) + len(marker)
    if not re.search(r"clientCommand: [^\n]+ : \d+ : c1d ", log[pos:]):
        raise ValueError("Missing client response after first briefing line")


def report(folder):
    log_path = console_log_path(folder / "profile")
    log = log_path.read_bytes().decode("latin1")
    check_route(log)
    count, hz, spans, swaps = read_trace(folder / "timestamps.bin")
    ms = 1000 / hz
    if len(spans[11]) != 2:
        raise ValueError("Expected exactly two SV_SpawnServer calls")
    first, last = (span[0] for span in spans[11])
    calls = sorted((s for kind in (2, 4) for s in spans[kind] if first <= s[0] <= s[1] < last),
                   key=lambda s: s[1])
    mem = json.loads((folder / "memory.json").read_text())["samples"]
    cpu = json.loads((folder / "cpu.json").read_text())["samples"]
    training = log.split("Server: training", 1)[1].split("Server: us_intro", 1)[0]
    stages = [dict(term.split("=", 1) for term in line.split() if "=" in term)
              for line in training.splitlines() if line.startswith("[OPT_FRAME] stage=")]
    intervals = {}
    for label, end in [("before_m1", "z:        got2carbine"),
                       ("to_victory", "ORIGINAL_VICTORY_SCREEN_REQUESTED")]:
        opts = SimpleNamespace(from_marker="z:        here.", through_marker=end, map="training",
                               start_ms=None, end_ms=None, budget_ms=2)
        ticks, aborted = read_interval(log_path, opts)
        if aborted or any(b["time"] - a["time"] != 50 for a, b in zip(ticks, ticks[1:])):
            raise ValueError("Aborted or missing logical tick")
        a, b = ticks[0]["time"], ticks[-1]["time"]
        start = next(x for x, y, t in calls if t >= a)
        stop = next(y for x, y, t in calls if t >= b)
        frame = [s for s in swaps if start <= s <= stop]
        render = distribution([(y - x)*ms for x, y in zip(frame, frame[1:])], 1000/60)
        memory = [v for v in mem if start * 10**9 <= v[0] * hz <= stop * 10**9]
        samples = [v for v in cpu if start * 10**9 <= v[0] * hz <= stop * 10**9]
        if len(samples) < 2:
            raise ValueError("Need two Windows CPU samples in the interval")
        _, idle, kernel, user, pk, pu = (v - u for u, v in zip(samples[0], samples[-1]))
        total, game = kernel + user, pk + pu
        busy = total - idle
        costs = defaultdict(list)
        for stage in stages:
            if "first" in stage and int(stage["hz"]) and a <= int(stage["first"]) <= int(stage["last"]) <= b:
                costs[stage["stage"]].append((int(stage["ticks"]), 1000*int(stage["sum_ticks"])/int(stage["hz"]),
                                              1000*int(stage["max_tick_ticks"])/int(stage["hz"])))
        inclusive = {}
        for name, bucket in costs.items():
            n = sum(item[0] for item in bucket)
            inclusive[name] = {"ticks": n, "mean": round(sum(item[1] for item in bucket)/n, 5),
                               "max": round(max(item[2] for item in bucket), 5)}
        def region(*kinds):
            return distribution([(y-x)*ms for k in kinds for x, y, _ in spans[k] if start <= x <= y <= stop])
        intervals[label] = {
            "logical_ms": [a, b], "server_active_ms": distribution([t["total"] for t in ticks], 2),
            "server_with_idle_ms": distribution([t["total"] + t["idle"] for t in ticks], 2),
            "publication_ms": distribution([t["publish"] for t in ticks]), "split": sum(t["split"] for t in ticks),
            "inclusive_stages": inclusive, "render_frametime_ms": render, "render_fps": round(1000/render["mean"], 2),
            "continuous_sv_entry_ms": region(2, 4), "main_thread_segment_ms": region(7),
            "sampled_memory_mib": {key: distribution([v[i]/1048576 for v in memory])
                                   for key, i in (("working_set", 1), ("private", 3))},
            "sampled_cpu_percent_of_machine": {key: round(100*v/total, 2) for key, v in
                                               (("overall", busy), ("game", game), ("rest", busy-game))}}
    return {"trace_records": count, "qpc_frequency": hz,
            "sv_spawn_ms": [round((y-x)*ms, 3) for x, y, _ in spans[11]], "intervals": intervals}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    options = parser.parse_args()
    try:
        print(json.dumps(report(options.run_directory), indent=2))
    except (OSError, KeyError, StopIteration, ValueError, struct.error) as error:
        parser.exit(1, f"Invalid Stage 1 capture: {error}\n")
