#!/usr/bin/env python3
"""Measure a port console.log without starting a game or requiring a private profiler.

Use a separate result for each map load and platform. This tool reports time
inside the display loop and time inside each server step as separate series.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

from report import require, stats

MAP = r"[a-zA-Z0-9_./-]{1,96}"
CLOCK = r"-?[0-9]{1,11}"
US = r"[0-9]{1,12}(?:\.[0-9]{1,6})?"
TICK = re.compile(rf"\[GSC_TICK\] map=({MAP}) active=([01]) time=({CLOCK}) step=(\d+) "
                  rf"n=(\d+) due=(\d+) split=(\d+) total_us=({US}) publish_us=({US}) "
                  rf"idle_us=({US}) idle_n=(\d+) segments=(\d+) max_segment_us=({US}) partial_calls=(\d+)")
FRAME = re.compile(rf"\[GSC_FRAME\] map=({MAP}) time=({CLOCK}) frame=({CLOCK}) wall_us=({US})")
DEPLOY = re.compile(r"^(?:\^[0-9])?\s*SWAP PARACHUTES\s*$")
PLATFORMS = ("windows-x86", "steam-deck", "droiddeck-fex", "other")


def read_log(data, wanted):
    # No command, launch option, path, username or script text from the log
    # is included in the exported evidence.
    records = []
    errors = []
    window = None
    markers = 0
    meta = {}
    last_map = None
    for ix, raw in enumerate(data.split(b"\n")[:-1], 1):
        line = raw.rstrip(b"\r").decode("latin1")
        if line.startswith("[CODPORT] WolfSP engine "):
            found = re.search(r"\bE\d{4}\b", line)
            if found:
                meta["build"] = found[0]
        if line.startswith("MODE: "):
            found = re.search(r"(\d+) x (\d+)", line)
            if found:
                meta["resolution"] = [int(x) for x in found.groups()]
        if line.startswith("GL_RENDERER: "):
            meta["software"] = any(k in line.lower() for k in ("llvmpipe", "softpipe", "gdi generic"))
            meta["driver"] = next((k for k in ("llvmpipe", "softpipe", "zink", "gdi generic")
                                   if k in line.lower()), "other")
        if DEPLOY.fullmatch(line) and wanted == "pathfinder":
            markers += 1
            continue
        if line.startswith(("[GSC_TICK_INVALID]", "[GSC_FRAME_INVALID]")):
            errors.append(ix)
            continue
        if line.startswith(("[GSC R77] start failed", "ERROR:", "----- Server Shutdown")):
            window = None
            markers = 0
            continue
        if not line.startswith(("[GSC_TICK] ", "[GSC_FRAME] ")):
            continue
        if len(line) > 1024:
            errors.append(ix)
            continue
        step = line.startswith("[GSC_TICK]")
        m = (TICK if step else FRAME).fullmatch(line)
        if not m:
            errors.append(ix)
            continue
        name = m[1].lower()
        if name != last_map:
            if last_map is not None:
                markers = 0
            window = None
            last_map = name
        if name != wanted:
            continue
        if step and m[2] == "0":
            window = None
            markers = 0
            continue
        stamp = int(m[3] if step else m[2])
        if step:
            if window is None or (window["ticks"] and stamp <= window["ticks"][-1][0]):
                window = {"ticks": [], "frames": [], "deploy": [],
                          "meta": meta.copy()}
                records.append(window)
            dt, n, due, split = map(int, m.group(4, 5, 6, 7))
            total, publish, idle = map(float, m.group(8, 9, 10))
            if dt < 1 or n < 1 or due < n or total <= 0 or int(m[12]) < 1 or publish > total+.001:
                errors.append(ix)
            if markers:
                window["deploy"].extend([stamp] * markers)
                markers = 0
            window["ticks"].append((stamp, total, dt, n, due, split, publish, idle))
        elif window is not None:
            wall = float(m[4])
            if not wall:
                errors.append(ix)
            window["frames"].append((stamp, wall, int(m[3])))
    return records, errors


def distribution(rows, server):
    if not rows:
        return None
    clock, _ = max(((x[0], x[1]) for x in rows), key=lambda x: x[1])
    out = stats([x[1] for x in rows], .001)
    out.update(peak_at_ms=clock, over_60hz=sum(x[1] > 1e6/60 for x in rows),
               over_90hz=sum(x[1] > 1e6/90 for x in rows),
               over_50ms=sum(x[1] > 50000 for x in rows))
    if server:
        out.update(over_2ms=sum(x[1] > 2000 for x in rows),
                   split=sum(bool(x[5]) for x in rows),
                   ticks_by_due=dict(sorted(Counter(str(x[4]) for x in rows).items())),
                   publish_ms=stats([x[6] for x in rows], .001))
    return out


def interval(record, start, stop):
    ticks = [x for x in record["ticks"] if start <= x[0] < stop]
    frames = [x for x in record["frames"] if start <= x[0] < stop]
    require(ticks, "empty simulation interval")
    step = ticks[0][2]
    require(ticks[0][0] == start and ticks[-1][0]+step == stop and
            all(t[2] == step and t[0] == start+i*step for i, t in enumerate(ticks)),
            "tick window has gaps or different step sizes")
    require(all(b[2] == a[2]+1 and b[0] >= a[0] for a, b in zip(frames, frames[1:])),
            "frame sequence interrupted")
    return dict(window_ms=[start, stop], step_ms=step, engine_tick_ms=distribution(ticks, True),
                frame_ms=distribution(frames, False))


def extract(data, name, platform, run=None, start=None, stop=None, deployment=False):
    require(platform in PLATFORMS and re.fullmatch(MAP, name), "invalid platform or map")
    name = name.lower()
    records, bad_lines = read_log(data, name)
    require(not bad_lines, f"invalid timing row(s) {bad_lines[:5]}")
    require(records, "no active ticks for this map, enable logfile 1 and sv_gscTickProfile 1")
    require(run is not None or len(records) == 1, "multiple loads or a clock reset, specify --run N")
    number = 1 if run is None else run
    require(1 <= number <= len(records), "run index outside this log")
    rec = records[number-1]
    require(not deployment or (name == "pathfinder" and start is None and stop is None),
            "--deployment requires pathfinder without --start or --stop")
    result = dict(schema="actor-console-v1", source_sha256=hashlib.sha256(data).hexdigest(),
                  platform=platform, map=name, run=number, runs=len(records),
                  settings=rec["meta"], deploy_ticks=rec["deploy"],
                  incomplete_last_line=not data.endswith(b"\n"))
    if deployment:
        require(rec["deploy"], "no SWAP PARACHUTES followed by an active tick")
        zero = rec["deploy"][0]
        result["before"] = interval(rec, zero-14000, zero-400)
        result["after"] = interval(rec, zero+6250, zero+19850)
        require(result["before"]["step_ms"] == result["after"]["step_ms"] == 50,
                "deployment comparison requires 50 ms simulation steps")
    else:
        first, last = rec["ticks"][0], rec["ticks"][-1]
        result["observed"] = interval(rec, first[0] if start is None else start,
                                      last[0]+last[2] if stop is None else stop)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--map", required=True)
    parser.add_argument("--platform", required=True, choices=PLATFORMS)
    parser.add_argument("--start", type=int)
    parser.add_argument("--stop", type=int, help="first tick excluded, in simulation milliseconds")
    parser.add_argument("--deployment", action="store_true")
    parser.add_argument("--run", type=int, help="one-based map load / active segment")
    args = parser.parse_args()
    try:
        summary = extract(args.log.read_bytes(), args.map, args.platform,
                          args.run, args.start, args.stop, args.deployment)
        output = json.dumps(summary, indent=2, allow_nan=False) + "\n"
        with args.out.open("x", encoding="utf-8", newline="\n") as f:
            f.write(output)
    except (OSError, ValueError) as err:
        parser.error(str(err))
    print(output, end="")


if __name__ == "__main__":
    main()
