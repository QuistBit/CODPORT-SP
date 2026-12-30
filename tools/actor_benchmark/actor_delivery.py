"""Inspect the client frames around an authenticated Actor damage wave.

A closing server tick and its client work can land in different frames.
The standard window contains the previous frame, the closing frame and two
successors. The first two event frames are always kept together. Include the
third explicitly to catch a burst which runs past the pair. Frame clocks in
this report are not GPU timestamps. No game files or launches are required.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

from campaign_log import FRAME, read_log
from death_audit import console_event
from report import require

SPEEDS = re.compile(r"frame:(\d+) all:\s*(\d+) sv:\s*(-?\d+) ev:\s*(-?\d+) cl:\s*(-?\d+) "
                    r"gm:\s*(-?\d+) rf:\s*(-?\d+) bk:\s*(-?\d+)")
FIELDS = ("all", "sv", "ev", "cl", "gm", "rf", "bk")


def speed_rows(data):
    """Only pair adjacent records with equal frame numbers, never by order alone."""
    rows = {}
    previous = ""
    for line in data.decode("latin1").splitlines():
        frame = FRAME.fullmatch(line)
        if frame and frame[1].lower() == "actor_benchmark":
            speed = SPEEDS.fullmatch(previous)
            key = int(frame[3])
            require(speed and int(speed[1]) == key and key not in rows,
                    "missing, shifted or duplicate com_speeds row")
            rows[key] = dict(zip(FIELDS, map(int, speed.groups()[1:])))
        previous = line
    return rows


def frame_window(record, speeds, event):
    """Reject missing samples and yield boundaries instead of estimating work."""
    frames = record["frames"]
    positions = [i for i, f in enumerate(frames) if f[2] == event["frame"]]
    require(len(positions) == 1, "event frame is not unique")
    origin = positions[0]
    require(origin >= 2 and origin + 2 < len(frames), "incomplete event neighborhood")
    start, stop = event["damage"]["window"]
    output = []
    for offset in (-1, 0, 1, 2):
        j = origin + offset
        end, wall, number = frames[j]
        require(number == event["frame"] + offset and frames[j-1][2] + 1 == number,
                "discontinuous frame numbers")
        require(start <= end < stop and number in speeds, "frame beyond measured interval")
        first, last = record["tick_ends"][j-1:j+1]
        part = record["slices"][j]
        ticks = record["ticks"][first:last]
        require(part and not part["yields"] and part["closed"] == len(ticks) and
                not any(t[5] for t in ticks), "split or unmatched frame work")
        require(abs(sum(t[1] for t in ticks) - part["simulation_ms"]*1000) <= .0011*(len(ticks)+1),
                "simulation slice mismatch")
        require(sum(t[0] == event["host_tick"] for t in ticks) == int(offset == 0),
                "event tick outside its closing frame")
        if not offset:
            require(abs(wall*.001-event["frame_ms"]) < .000001, "event clock mismatch")
        clocks = record["thread_ticks"][first:last]
        total = record["thread_frames"][j]
        require(len(clocks) == len(ticks) and all(t and t[0] >= 0 and t[1] > 0 for t in [*clocks, total]),
                "missing thread clocks")
        cpu = total[0]-sum(t[0] for t in clocks)
        cycles = total[1]-sum(t[1] for t in clocks)
        require(cpu >= 0 and cycles >= 0, "nested thread clocks exceed parent")
        output.append(dict(offset=offset, frame=number, server_ms=end, wall_ms=wall*.001,
                           steps_ms=[t[0] for t in ticks], simulation_ms=part["simulation_ms"],
                           service_ms=part["service_ms"], other_ms=part["other_ms"],
                           outside_tick_cpu_100ns=cpu, outside_tick_cycles=cycles, speeds=speeds[number]))
    return output


def totals(rows):
    # 'cl' is Com_Frame's integer client remainder after renderer and server work.
    # It overlaps the other clocks. A peak in cl cannot identify a function.
    return dict(client_ms=sum(x["speeds"]["cl"] for x in rows),
                peak_client_ms=max(x["speeds"]["cl"] for x in rows),
                peak_frame_ms=max(x["wall_ms"] for x in rows),
                steps=sum(len(x["steps_ms"]) for x in rows),
                **{k: sum(x[k] for x in rows) for k in ("wall_ms", "simulation_ms", "service_ms",
                                                         "other_ms", "outside_tick_cycles",
                                                         "outside_tick_cpu_100ns")})


def inspect(main, count, tick=4100, logical_tick=None, warmup=1000, clock_offset=0):
    event = console_event(main, tick, count, logical_tick, warmup, clock_offset)
    data = (Path(main)/"console.log").read_bytes()
    require(hashlib.sha256(data).hexdigest() == event["console_sha256"], "changed console log")
    records, errors = read_log(data, "actor_benchmark")
    require(len(records) == 1 and not errors, "invalid benchmark clock")
    record = records[0]
    rows = frame_window(record, speed_rows(data), event)
    pair = totals(rows[1:3])
    return dict(schema="actor-delivery-v1", map=event["map"], count=count, meta=record["meta"],
                console_sha256=event["console_sha256"], seed=event["damage"]["seed"],
                host_tick=event["host_tick"], logical_tick=event["logical_tick"], tick_ms=event["tick_ms"],
                offsets=[x["offset"] for x in rows[1:3] if x["speeds"]["cl"] == pair["peak_client_ms"]],
                frames=rows, pair=pair, three=totals(rows[1:]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main", type=Path, help="closed damage run with com_speeds and --thread-clock")
    parser.add_argument("--count", type=int, required=True)
    parser.add_argument("--tick", type=int, default=4100)
    parser.add_argument("--logical-tick", type=int)
    parser.add_argument("--warmup", type=int, default=1000)
    parser.add_argument("--clock-offset", type=int, default=0)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = inspect(args.main, args.count, args.tick, args.logical_tick, args.warmup, args.clock_offset)
    with args.out.open("x", encoding="utf-8") as file:
        json.dump(result, file, indent=2, allow_nan=False)
        file.write("\n")
    print("tick ms", result["tick_ms"], "peak cl ms", result["pair"]["peak_client_ms"],
          "offsets", result["offsets"], "pair other ms", result["pair"]["other_ms"])


if __name__ == "__main__":
    main()
