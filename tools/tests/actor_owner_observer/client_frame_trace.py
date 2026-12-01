"""Join bounded R241 ENGINE/CGAME captures and measure timing and motion."""
import argparse
import csv
import gzip
import math
from bisect import bisect_left
from collections import defaultdict
from pathlib import Path
import json
from statistics import fmean

ENGINE = ("input_event", "usercmd", "snapshot_decode", "server", "cap_poll",
          "draw_wait", "cgame", "render_scene", "backend", "gl_finish", "swap")
CGAME = ("snapshot_apply", "camera", "entities", "anim_tree", "skeleton")


def fields(line):
    result = dict(part.split("=", 1) for part in line.split(","))
    status = result.pop("write_status", None)
    if status not in (None, "issued_not_verified"):
        raise ValueError("Unrecognized capture write status")
    return {key: int(value) for key, value in result.items()}


def read_capture(path):
    contents = path.read_bytes()
    if path.suffix == ".gz":
        contents = gzip.decompress(contents)
    rows = contents.decode("ascii").splitlines()
    info = fields(rows[0][1:])
    footer = fields(rows[-1][len("#END,"):]) if rows[-1].startswith("#END,") else {}
    rows = list(csv.DictReader(rows[1:-1]))
    if info["invalid"] or info["overflow"] or info["frequency"] <= 0 or info["start"] >= info["deadline"]:
        raise ValueError(f"Capture reported an invalid clock or incomplete buffer: {path}")
    if footer != {"id": info["id"], "rows": info["count"]} or len(rows) != info["count"]:
        raise ValueError(f"Header/footer count mismatch: {path}")
    if any(None in row or None in row.values() for row in rows):
        raise ValueError(f"Malformed row in {path}")
    if any(int(b["begin"]) < int(a["end"]) for a, b in zip(rows, rows[1:])):
        raise ValueError(f"Rows overlap in {path}")
    return info, rows


def dist(seq):
    seq = sorted(seq)
    n = len(seq)
    if not n:
        return {"n": 0}
    quantile = lambda fraction: seq[math.ceil(fraction * n) - 1]
    return {"n": n, "mean": fmean(seq), "p50": quantile(.5), "p95": quantile(.95),
            "p99": quantile(.99), "p999": quantile(.999), "max": seq[-1]}


def angle_delta(a, b):
    # The rendered forward axis can cross the Euler seam during the test.
    size = math.hypot(*a) * math.hypot(*b)
    if not 0.95 <= size <= 1.05:
        raise ValueError("Expected normalized rendered forward axis")
    value = sum(x * y for x, y in zip(a, b)) / size
    return math.degrees(math.acos(max(-1, min(1, value))))


def join(engine, cgame):
    e, frames = read_capture(engine)
    c, draws = read_capture(cgame)
    identity = ("id", "map", "pid", "frequency", "start", "deadline")
    if any(e[key] != c[key] for key in identity) or not e["cg_ack"] or e["cg_lost"]:
        raise ValueError("Capture pair differs by source or lifecycle")
    drawn_times = [int(draw["begin"]) for draw in draws]
    paired = []
    for frame in frames:
        if (int(frame["partial"]) or int(frame["cg_count"]) != 1 or int(frame["cg0_stereo"]) != 0
                or int(frame["ends"]) != 1 or int(frame["swaps"]) != 1 or int(frame["front"])
                or int(frame["keycatchers"]) or int(frame["mask"]) & 192 != 192):
            continue
        start, end = int(frame["cg0_begin"]), int(frame["cg0_end"])
        index = bisect_left(drawn_times, start)
        if index >= len(draws) or drawn_times[index] > end:
            raise ValueError(f"No CGAME record for active frame {frame['frame']}")
        draw = draws[index]
        if (int(draw["stereo"]) != 0 or int(draw["input_time"]) != int(frame["cg0_time"])
                or int(draw["mask"]) != 31 or int(draw["predict_mask"]) != 3):
            continue  # Loading/diagnostic frames do not necessarily reach the same HUD or prediction work.
        swap = int(frame["swap_exit"])
        if not int(frame["begin"]) <= start <= drawn_times[index] <= int(draw["end"]) <= end <= swap <= int(frame["end"]):
            raise ValueError(f"Inconsistent outer QPC boundaries for {frame['frame']}")
        if index + 1 < len(draws) and drawn_times[index + 1] <= end:
            raise ValueError("More than one draw in a single-call CGAME bracket")
        paired.append((frame, draw))
    if not paired:
        raise ValueError("No active non-stereo frames observed in both modules")
    return e, paired


def analyze(engine, cgame, rate, window_ns=None):
    info, paired = join(engine, cgame)
    hz = info["frequency"]
    if window_ns:
        start_ns, end_ns = window_ns
        paired = [(f, d) for f, d in paired
                  if start_ns * hz <= (info["start"] + int(f["swap_exit"])) * 1_000_000_000 < end_ns * hz]
    if not paired:
        raise ValueError("No matching frames in the requested time window")
    to_ms = 1000 / hz
    measured, phases, cg_phases, errors = [], defaultdict(list), defaultdict(list), []
    clamped = stalled = renewed = 0
    new_scopes = "server_self" in paired[0][0]
    new_cg_scopes = "camera_self" in paired[0][1]
    for frame, draw in paired:
        duration = int(frame["end"]) - int(frame["begin"])
        if new_scopes:
            times = {k: int(frame[k + "_self"]) for k in ENGINE}
            if "cap_event_wait_self" in frame:
                times["cap_event_wait"] = int(frame["cap_event_wait_self"])
            if min(times.values()) < 0 or sum(times.values()) > duration:
                raise ValueError(f"Inconsistent ENGINE self times for {frame['frame']}")
            times["other_main"] = duration - sum(times.values())
            for k, value in times.items():
                phases[k].append(value * to_ms)
        if new_cg_scopes:
            times = {k: int(draw[k + "_self"]) for k in CGAME}
            times["prediction"] = int(draw["predict_end"]) - int(draw["predict_begin"])
            duration_cg = int(draw["end"]) - int(draw["begin"])
            if min(times.values()) < 0 or sum(times.values()) > duration_cg:
                raise ValueError(f"Inconsistent CGAME self times for {draw['ordinal']}")
            times["other_cgame_module"] = duration_cg - sum(times.values())
            for k, value in times.items():
                cg_phases[k].append(value * to_ms)
        cg_time = int(draw["cg_time"])
        a, b = int(draw["snap_time"]), int(draw["next_time"])
        clamped += not a <= cg_time < b
        errors.append(math.hypot(*(float(draw[f"error_{axis}"]) for axis in "xyz")))
    for (prev, previous_draw), (frame, draw) in zip(paired, paired[1:]):
        if int(frame["frame"]) != int(prev["frame"]) + 1:
            continue  # Never count a gap through a quit/menu/unobserved frame as a present interval.
        ticks = int(frame["swap_exit"]) - int(prev["swap_exit"])
        if ticks <= 0:
            raise ValueError("Nonpositive present interval")
        seconds = ticks / hz
        clock = int(draw["cg_time"]) - int(previous_draw["cg_time"])
        if clock < 0:
            raise ValueError("Render clock went backwards inside active frames")
        stalled += clock == 0
        error_stamp = int(draw["error_time"])
        renewed += bool(error_stamp and error_stamp != int(previous_draw["error_time"]))
        angle = angle_delta([float(previous_draw[f"axis0{i}"]) for i in range(3)],
                            [float(draw[f"axis0{i}"]) for i in range(3)])
        distance = math.dist([float(previous_draw[f"view_{axis}"]) for axis in "xyz"],
                             [float(draw[f"view_{axis}"]) for axis in "xyz"])
        measured.append({"frame": int(frame["frame"]), "swap_interval_ms": seconds * 1000,
                         "over_budget": ticks * rate > hz, "over_double_budget": ticks * rate > hz * 2,
                         "cg_delta_ms": clock, "angular_deg_s": angle / seconds,
                         "view_units_s": distance / seconds,
                         "command_delta_ms": int(frame["cmd_time"]) - int(prev["cmd_time"]),
                         "cg_snapshots_ms": [int(draw["snap_time"]), int(draw["next_time"])],
                         "interpolation": float(draw["interpolation"])})
    if not measured:
        raise ValueError("No adjacent presenting frames found")
    target_interval = 1000 / rate
    on_time = [x for x in measured if abs(x["swap_interval_ms"] - target_interval) <= 1]
    active_pairs = sum(int(frame["cmd_number"]) != int(prev["cmd_number"])
                       for (prev, _), (frame, _) in zip(paired, paired[1:])
                       if int(frame["frame"]) == int(prev["frame"]) + 1)
    intervals = sorted([x["swap_interval_ms"] for x in measured], reverse=True)
    low = lambda fraction: 1000 / fmean(intervals[:math.ceil(len(intervals) * fraction)])
    return {"capture": {k: info[k] for k in ("id", "map", "pid", "frequency", "start", "deadline")},
            "paired": len(paired), "target_fps": rate, "swap_return_ms": dist(intervals),
            "average_fps": 1000 / fmean(intervals), "one_percent_low_fps": low(.01),
            "point_one_percent_low_fps": low(.001),
            "over_budget": sum(x["over_budget"] for x in measured),
            "over_double_budget": sum(x["over_double_budget"] for x in measured),
            "max_main_work_excluding_pacing_ms": max(
                (int(f["end"]) - int(f["begin"]) - int(f["cap_poll_self"])
                 - int(f["draw_wait_self"]) - int(f.get("cap_event_wait_self", 0))) * to_ms
                for f, _ in paired) if new_scopes else None,
            "engine_main_exclusive_ms": {k: dist(v) for k, v in phases.items()},
            "cgame_module_exclusive_ms": {k: dist(v) for k, v in cg_phases.items()},
            "snapshot_actor_records": dist([int(d["snapshot_actor_records"]) for _, d in paired]) if new_cg_scopes else None,
            "unculled_actor_submissions": dist([int(f["unculled_actor_submissions"]) for f, _ in paired]) if new_scopes else None,
            "no_strict_snapshot_pair_frames": clamped, "zero_render_clock_steps": stalled,
            "error_stamp_changes": renewed, "stored_prediction_error_units": dist(errors),
            "angular_deg_s": dist([x["angular_deg_s"] for x in measured]),
            "view_units_s": dist([x["view_units_s"] for x in measured]),
            "pairs_with_new_usercmd": active_pairs,
            "near_target_motion": {"tolerance_ms": 1,
                                   "angular_deg_s": dist([x["angular_deg_s"] for x in on_time]),
                                   "view_units_s": dist([x["view_units_s"] for x in on_time])},
            "slowest": sorted(measured, key=lambda row: -row["swap_interval_ms"])[:8]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", type=Path)
    parser.add_argument("cgame", type=Path)
    parser.add_argument("--rate", type=int, default=60, choices=(60, 90, 120))
    parser.add_argument("--window-ns", nargs=2, type=int, metavar=("BEGIN", "END"),
                        help="Absolute Windows perf_counter_ns window for a scene")
    args = parser.parse_args()
    print(json.dumps(analyze(args.engine, args.cgame, args.rate, args.window_ns), indent=2, allow_nan=False))
