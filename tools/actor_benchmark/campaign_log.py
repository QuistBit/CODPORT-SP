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
THREAD = r"(?: thread_100ns=(-1|[0-9]{1,20}) thread_cycles=(-1|[0-9]{1,20}))?"
TICK = re.compile(rf"\[GSC_TICK\] map=({MAP}) active=([01]) time=({CLOCK}) step=(\d+) "
                  rf"n=(\d+) due=(\d+) split=(\d+) total_us=({US}) publish_us=({US}) "
                  rf"idle_us=({US}) idle_n=(\d+) segments=(\d+) max_segment_us=({US}) partial_calls=(\d+)" + THREAD)
FRAME = re.compile(rf"\[GSC_FRAME\] map=({MAP}) time=({CLOCK}) frame=({CLOCK}) wall_us=({US})"
                   rf"(?: slice_us=({US}) service_us=({US}) yields=([0-9]{{1,10}}) closed=([0-9]{{1,10}})"
                   rf" idle_n=([0-9]{{1,10}}))?" + THREAD)
DEPLOY = re.compile(r"^(?:\^[0-9])?\s*SWAP PARACHUTES\s*$")
PLATFORMS = ("windows-x86", "steam-deck", "droiddeck-fex", "other")


def speed_row(lines, index, number):
    # Com_Frame prints coarse counters immediately before the completed
    # frame in ordinary profiles. Refuse gaps rather than carrying a clock
    # across another load, a console message or a dropped receipt.
    from outer_frames import CANDIDATE, FORMAT, LABELS

    if index < 1:
        return None
    raw = lines[index-1].rstrip(b"\r")
    m = FORMAT.fullmatch(raw) if len(raw) <= 256 else None
    if not m or (index > 1 and CANDIDATE.match(lines[index-2])):
        return None
    values = tuple(map(int, m.groups()))
    if (values[0] != number or any(not -(1 << 31) <= x < (1 << 31) for x in values) or
            any(values[k] < 0 for k in (0, 1, 3, 5, 6, 7))):
        return None
    return dict(zip(LABELS[1:], values[1:]))


def speed_interval(record, start, stop, result):
    from outer_frames import LABELS, summary

    pairs = [(frame, entry) for frame, entry in zip(record["frames"], record["speeds"])
             if start <= frame[0] < stop]
    require(pairs and all(row is not None for _, row in pairs),
            "missing or ambiguous adjacent com_speeds row, omit --speeds for wall times only")
    by_number = {f[2]: row for f, row in pairs}
    for worst in result["frame_work"]["worst"]:
        worst["com_speeds_ms"] = by_number[worst["frame"]]
    result["com_speeds_ms"] = {
        "frames": len(pairs),
        "counters": {k: summary([row[k] for _, row in pairs]) for k in LABELS[1:]},
        "largest_backend": [
            dict(frame=f[2], time_ms=f[0], wall_ms=f[1]*.001, counters=row)
            for f, row in sorted(pairs, key=lambda pair: -pair[1]["bk"])[:5]]}


def read_log(data, wanted, speeds=False):
    # No command, launch option, path, username or script text from the log
    # is included in the exported evidence.
    records = []
    errors = []
    window = None
    markers = 0
    meta = {}
    last_map = None
    lines = data.split(b"\n")
    lines.pop()  # A non-terminated last line may still be in flight.
    for ix, raw in enumerate(lines, 1):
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
        counters = m.groups()[-2:]
        thread = None if counters[0] is None else tuple(map(int, counters))
        if thread and max(thread) >= 1 << 64:
            errors.append(ix)
            continue
        if step:
            if window is None or (window["ticks"] and stamp <= window["ticks"][-1][0]):
                window = {"ticks": [], "frames": [], "tick_ends": [], "slices": [], "deploy": [],
                          "thread_ticks": [], "thread_frames": [], "meta": meta.copy()}
                if speeds:
                    window["speeds"] = []
                records.append(window)
            dt, n, due, split = map(int, m.group(4, 5, 6, 7))
            total, publish, idle = map(float, m.group(8, 9, 10))
            if (dt < 1 or n < 1 or due < n or total <= 0 or publish > total+.001 or
                    int(m[12]) < 1 or split not in (0, 1) or bool(split) != (int(m[12]) > 1)):
                errors.append(ix)
            if markers:
                window["deploy"].extend([stamp] * markers)
                markers = 0
            window["thread_ticks"].append(thread)
            window["ticks"].append((stamp, total, dt, n, due, split, publish, idle))
        elif window is not None:
            wall = float(m[4])
            if not wall:
                errors.append(ix)
            part = None
            if m[5] is not None:
                active, service = map(float, m.group(5, 6))
                yields, closed, idle_n = map(int, m.group(7, 8, 9))
                if (active+service > wall+.0011 or (not idle_n and service) or
                        (not yields and not closed and active)):
                    errors.append(ix)
                if window["frames"] and window["frames"][-1][2]+1 == int(m[3]):
                    completed = window["ticks"][window["tick_ends"][-1]:]
                    # Split ticks bring work from preceding frames. Every unsplit
                    # tick here is wholly contained, as is each final publication.
                    lower = sum(t[6] if t[5] else t[1] for t in completed)
                    if closed != len(completed) or lower > active+.001*(1+closed):
                        errors.append(ix)
                part = dict(simulation_ms=active*.001, service_ms=service*.001,
                            other_ms=max(0., wall-active-service)*.001,
                            yields=yields, closed=closed, idle_n=idle_n)
            if window["slices"] and (window["slices"][-1] is None) != (part is None):
                errors.append(ix)
            window["slices"].append(part)
            window["thread_frames"].append(thread)
            if speeds:
                window["speeds"].append(speed_row(lines, ix-1, int(m[3])))
            window["frames"].append((stamp, wall, int(m[3])))
            window["tick_ends"].append(len(window["ticks"]))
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


def completed_steps(record, start, stop, limit=5):
    """Match closed, unsplit server ticks by log order, even at repeated times.

    Wall time encloses the measured ticks. Other work can include a fraction
    of a later tick, waiting, input, presentation or diagnostic output.
    Nothing from idle_us or publish_us should be added to the tick sample.
    """
    frames, ends = record["frames"], record["tick_ends"]
    if not frames:
        return None
    samples = []
    skipped = Counter()
    groups = Counter()
    for i, (stamp, wall, number) in enumerate(frames):
        if not start <= stamp < stop:
            continue
        row = dict(frame=number, time_ms=stamp, wall_ms=wall*.001)
        if record["slices"][i] is not None:
            row["segments"] = record["slices"][i]
        samples.append(row)
        first = ends[i-1] if i else 0
        steps = record["ticks"][first:ends[i]]
        if not i or frames[i-1][2]+1 != number:
            reason = "no_preceding_frame"
        elif any(t[5] for t in steps):
            reason = "split_tick"
        elif (frames[i-1][0] + sum(t[2] for t in steps) != stamp or
              any(t[0] != (frames[i-1][0] if not j else steps[j-1][0])+t[2]
                  for j, t in enumerate(steps))):
            reason = "clock_mismatch"
        elif sum(t[1] for t in steps) > wall + .001*(len(steps)+1):
            reason = "tick_sum_exceeds_wall"
        else:
            row.update(ticks=[dict(time_ms=t[0], cost_ms=t[1]*.001) for t in steps],
                       completed_ms=sum(t[1] for t in steps)*.001)
            groups[str(len(steps))] += 1
            continue
        row["unmatched"] = reason
        skipped[reason] += 1
    if not samples:
        return None
    samples.sort(key=lambda s: -s["wall_ms"])
    result = dict(frames=len(samples), by_completed_ticks=dict(sorted(groups.items())),
                  unmatched=dict(sorted(skipped.items())), worst=samples[:limit])
    if "segments" in samples[0]:
        parts = [s["segments"] for s in samples]
        result["segments"] = {
            "frames": len(parts),
            "with_yields": sum(bool(p["yields"]) for p in parts),
            "closed_ticks": sum(p["closed"] for p in parts),
            "by_closed": dict(sorted(Counter(str(p["closed"]) for p in parts).items())),
            **{k: stats([p[k] for p in parts], 1.) for k in ("simulation_ms", "service_ms", "other_ms")}}
    return result


def thread_distribution(series):
    """Report CPU time and cycles independently, without turning a failed
    counter into zero work or interpreting wall-minus-CPU as measured waits.
    """
    if not any(row is not None for row in series):
        return None
    require(all(row is not None for row in series), "mixed thread-clock mode within window")
    out = {"samples": len(series)}
    for index, key, scale in ((0, "cpu_ms", .0001), (1, "cycles", 1.)):
        values = [row[index] for row in series if row[index] >= 0]
        out[key] = dict(unavailable=len(series)-len(values), zero=values.count(0),
                        observed=stats(values, scale) if values else None)
    return out


def clock_outliers(rows, series, server, limit=5):
    """Keep elapsed time, CPU and cycles from the same observation.

    A signed residual is not a measurement of a specific wait. CPU clocks
    may advance in quanta larger than one tick, including after a zero.
    Never combine the two clocks by subtracting unrelated percentiles.
    """
    require(len(rows) == len(series) and limit > 0, "counter alignment")
    samples = []
    paired = []
    for row, counters in zip(rows, series):
        cpu, cycles = counters
        item = dict(time_ms=row[0], wall_ms=row[1] * .001,
                    thread_cpu_ms=cpu * .0001 if cpu >= 0 else None,
                    thread_cycles=cycles if cycles >= 0 else None,
                    wall_minus_cpu_ms=None)
        if server:
            item.update(step_ms=row[2], split=bool(row[5]))
        else:
            item.update(frame=row[2])
        if cpu >= 0:
            item["wall_minus_cpu_ms"] = (row[1] * 10 - cpu) * .0001
            paired.append(item)
        samples.append(item)
    return dict(observed=len(paired), missing_cpu=len(samples)-len(paired),
                wall_minus_cpu_ms=stats([p["wall_minus_cpu_ms"] for p in paired]),
                longest=sorted(samples, key=lambda p: -p["wall_ms"])[:limit],
                largest_difference=sorted(paired, key=lambda p: -p["wall_minus_cpu_ms"])[:limit])


def phase_counts(rows, clocks, step, period):
    """Match complete cycles from the left edge, using absolute map time."""
    require(isinstance(period, int) and not isinstance(period, bool) and
            period > step > 0 and not period % step,
            "period must span at least two whole simulation steps")
    width = period // step
    length = len(rows) - len(rows) % width
    require(length, "phase window contains no complete cycle")
    require(len(rows) == len(clocks), "unaligned thread and tick samples")
    groups = {}
    for tick, sample in zip(rows[:length], clocks[:length]):
        selected, counters = groups.setdefault(tick[0] % period, ([], []))
        selected.append(tick)
        counters.append(sample)
    phases = []
    for offset, (selected, counters) in sorted(groups.items()):
        row = dict(offset_ms=offset, engine_tick_ms=distribution(selected, True))
        stats_for_thread = thread_distribution(counters)
        if stats_for_thread:
            row["thread_ticks"] = stats_for_thread
        phases.append(row)
    return dict(period_ms=period, cycles=length // width, trimmed=len(rows) - length,
                window_ms=[rows[0][0], rows[length - 1][0] + step], phases=phases)


def interval(record, start, stop, period=None):
    ticks = [x for x in record["ticks"] if start <= x[0] < stop]
    frames = [x for x in record["frames"] if start <= x[0] < stop]
    require(ticks, "empty simulation interval")
    step = ticks[0][2]
    require(ticks[0][0] == start and ticks[-1][0]+step == stop and
            all(t[2] == step and t[0] == start+i*step for i, t in enumerate(ticks)),
            "tick window has gaps or different step sizes")
    require(all(b[2] == a[2]+1 and b[0] >= a[0] for a, b in zip(frames, frames[1:])),
            "frame sequence interrupted")
    result = dict(window_ms=[start, stop], step_ms=step, engine_tick_ms=distribution(ticks, True),
                  frame_ms=distribution(frames, False), frame_work=completed_steps(record, start, stop))
    if "speeds" in record:
        speed_interval(record, start, stop, result)
    for key in ("ticks", "frames"):
        series = [sample for row, sample in zip(record[key], record.get("thread_"+key, ()))
                  if start <= row[0] < stop]
        counts = thread_distribution(series)
        if counts:
            result["thread_"+key] = counts
            result.setdefault("clock_outliers", {})[key] = clock_outliers(
                ticks if key == "ticks" else frames, series, key == "ticks")
        if key == "ticks" and period is not None:
            result["tick_phases"] = phase_counts(ticks, series, step, period)
    return result


def extract(data, name, platform, run=None, start=None, stop=None, deployment=False, period=None,
            speeds=False):
    require(platform in PLATFORMS and re.fullmatch(MAP, name), "invalid platform or map")
    name = name.lower()
    records, bad_lines = read_log(data, name, speeds=speeds)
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
        result["before"] = interval(rec, zero-14000, zero-400, period)
        result["after"] = interval(rec, zero+6250, zero+19850, period)
        require(result["before"]["step_ms"] == result["after"]["step_ms"] == 50,
                "deployment comparison requires 50 ms simulation steps")
    else:
        first, last = rec["ticks"][0], rec["ticks"][-1]
        result["observed"] = interval(rec, first[0] if start is None else start,
                                      last[0]+last[2] if stop is None else stop, period)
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
    parser.add_argument("--speeds", action="store_true",
                        help="join adjacent com_speeds counters by frame number in each requested window")
    parser.add_argument("--period", type=int, help="group ticks by absolute map time modulo this period in ms")
    parser.add_argument("--run", type=int, help="one-based map load / active segment")
    args = parser.parse_args()
    try:
        summary = extract(args.log.read_bytes(), args.map, args.platform,
                          args.run, args.start, args.stop, args.deployment, args.period, args.speeds)
        output = json.dumps(summary, indent=2, allow_nan=False) + "\n"
        with args.out.open("x", encoding="utf-8", newline="\n") as f:
            f.write(output)
    except (OSError, ValueError) as err:
        parser.error(str(err))
    print(output, end="")


if __name__ == "__main__":
    main()
