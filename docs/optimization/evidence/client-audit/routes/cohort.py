"""Offline camera-frustum and ascent counts on recorded Training actors."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
import gzip
import json
import math
from pathlib import Path


NAMES = ["Davis", "Lawrence", "Mantarro", "Murphy", "Elder", "Ambrose", "Cline"]
SLOTS = dict(zip(["141", "220", "221", "222", "223", "224", "225"], NAMES))
MS = 1_000_000
MAX_JOIN_NS = 75 * MS
MAX_STEP_NS = 150 * MS


def actor_name(key):
    return SLOTS.get(key, key.removeprefix("Pvt. "))


def inside_ladder(point):
    x, y, z = point
    return 4638 <= x <= 4888 and -5520 <= y <= -5494 and -90 <= z <= 86


def actor_states(path):
    rows = []
    with gzip.open(path, "rt") as stream:
        for line in stream:
            stamp, clock, raw, *tail = json.loads(line)
            pos = {actor_name(key): point for key, point in raw.items() if actor_name(key) in NAMES}
            inside = {name for name, point in pos.items() if inside_ladder(point)}
            moving, ascending = set(), set()
            motion_known = bool(rows and 0 < stamp - rows[-1]["stamp"] <= MAX_STEP_NS)
            if motion_known:
                old = rows[-1]["pos"]
                for name in pos.keys() & old.keys():
                    p, prev = pos[name], old[name]
                    if math.dist(p, prev) > .125:
                        moving.add(name)
                    if (name in inside and inside_ladder(prev) and p[2] - prev[2] >= 1
                            and math.dist(p[:2], prev[:2]) <= 2):
                        ascending.add(name)
            rows.append(dict(stamp=stamp, clock=clock, pos=pos, inside=inside, moving=moving,
                             ascending=ascending, motion_known=motion_known, ps=tail[-2], angles=tail[-1]))
    return rows


def xyz(row, prefix):
    return tuple(float(row[prefix + axis]) for axis in "xyz")


def camera_data(path, retail):
    data = []
    if retail:
        with gzip.open(path / "camera.csv.gz", "rt") as stream:
            for row in csv.DictReader(stream):
                stamp = (int(row["qpc_in_ns"]) + int(row["qpc_out_ns"])) // 2
                axes = tuple(xyz(row, prefix) for prefix in ("forward_", "right_", "up_"))
                data.append((stamp, xyz(row, ""), axes, float(row["fov_x"]), float(row["fov_y"])))
    else:
        for source in sorted(path.glob("*-cgame.csv.gz")):
            with gzip.open(source, "rt") as stream:
                meta = dict(field.split("=", 1) for field in stream.readline().strip().lstrip("#").split(","))
                start, hz = int(meta["start"]), int(meta["frequency"])
                for row in csv.DictReader(stream):
                    if not (row.get("ordinal") or "").isdigit() or not (int(row["mask"]) & 2):
                        continue
                    stamp = (start + int(row["view"])) * 1_000_000_000 // hz
                    axes = tuple(tuple(float(row[f"axis{i}{j}"]) for j in range(3)) for i in range(3))
                    data.append((stamp, xyz(row, "view_"), axes, float(row["fov_x"]), float(row["fov_y"])))
    data.sort()
    return data


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def visible(camera, actor):
    _, origin, axes, fx, fy = camera
    assert 0 < fx < 180 and 0 < fy < 180
    forward, side, up = axes
    delta = tuple(a - o for a, o in zip(actor, origin))
    depth = dot(delta, forward)
    return (depth > 0 and abs(dot(delta, side)) <= depth * math.tan(math.radians(fx / 2))
            and abs(dot(delta, up)) <= depth * math.tan(math.radians(fy / 2)))


def proxy(row, fx, fy):
    pitch, yaw, roll = (math.radians(angle) for angle in row["angles"])
    cp, sp = math.cos(pitch), math.sin(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cr, sr = math.cos(roll), math.sin(roll)
    fwd = (cp * cy, cp * sy, -sp)
    side = (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, sr * cp)
    up = (cr * sp * cy + sr * sy, cr * sp * sy - sr * cy, cr * cp)
    x, y, z = row["ps"]
    return row["stamp"], (x, y, z + 36), (fwd, side, up), fx, fy


def nearest_index(times, stamp):
    at = bisect_left(times, stamp)
    return min(range(max(0, at - 1), min(len(times), at + 1)), key=lambda i: abs(times[i] - stamp))


def hist(values):
    return {str(k): v for k, v in sorted(Counter(values).items())}


def active_summary(rows):
    known = [r for r in rows if r["motion_known"]]
    return {
        "samples": len(rows),
        "motion_known": len(known),
        "present_hist": hist(len(r["pos"]) for r in rows),
        "moving_hist": hist(len(r["moving"]) for r in known),
        "inside_hist": hist(len(r["inside"]) for r in rows),
        "up_hist": hist(len(r["ascending"]) for r in known),
        "distinct_inside": sorted(set().union(*(r["inside"] for r in rows))),
        "distinct_up": sorted(set().union(*(r["ascending"] for r in rows))),
    }


def frustum_data(cameras, actors, times, begin, end, compare_ps=False):
    counts, moving, ascending, paired = [], [], [], []
    stamps, residuals, fovs = [], [], set()
    available = 0
    agree = 0
    for c in cameras:
        if not begin <= c[0] < end:
            continue
        available += 1
        nearest = nearest_index(times, c[0])
        gap = abs(times[nearest] - c[0])
        if gap > MAX_JOIN_NS or len(actors[nearest]["pos"]) != 7:
            continue
        r = actors[nearest]
        view = {k for k, v in r["pos"].items() if visible(c, v)}
        counts.append(len(view))
        if r["motion_known"]:
            moving.append(len(view & r["moving"]))
            ascending.append(len(view & r["ascending"]))
            paired.append((len(r["moving"]), len(view)))
        if compare_ps:
            pc = proxy(r, c[3], c[4])
            agree += view == {k for k, v in r["pos"].items() if visible(pc, v)}
        residuals.append(gap)
        stamps.append(c[0])
        fovs.add((round(c[3], 3), round(c[4], 3)))
    return {
        "available": available, "joined_all_seven": len(counts),
        "motion_known": len(moving),
        "ps_proxy_same_seven_booleans": agree if compare_ps else None,
        "first_last_ns": [stamps[0], stamps[-1]] if stamps else None,
        "max_actor_time_difference_ms": round(max(residuals) / MS, 3) if stamps else None,
        "root_in_frustum": hist(counts), "moving_roots_in_frustum": hist(moving),
        "ascending_roots_in_frustum": hist(ascending),
        "all_seven_moving_and_all_seven_in_frustum": paired.count((7, 7)),
        "all_seven_moving_and_zero_in_frustum": paired.count((7, 0)),
        "fov_range_xy": [[min(a), max(a)] for a in zip(*fovs)] if fovs else None,
    }


def interval_summary(durations):
    intervals = sorted(ms / MS for ms in durations)
    if not intervals:
        return {"intervals": 0}
    return {
        "intervals": len(intervals), "mean_ms": round(sum(intervals) / len(intervals), 4),
        "p95_ms": round(intervals[math.ceil(.95 * len(intervals)) - 1], 4),
        "max_ms": round(intervals[-1], 4), "over_1000_30": sum(v > 1000 / 30 for v in intervals),
    }


def swap_summary(stamps, actors, times):
    durations, by_up = [], {}
    for a, b in zip(stamps, stamps[1:]):
        durations.append(b - a)
        midpoint = (a + b) // 2
        at = nearest_index(times, midpoint)
        if abs(times[at] - midpoint) <= MAX_JOIN_NS and actors[at]["motion_known"]:
            by_up.setdefault(len(actors[at]["ascending"]), []).append(b - a)
    result = interval_summary(durations)
    result["by_nearest_ascent_count_at_midpoint"] = {
        str(count): interval_summary(values) for count, values in sorted(by_up.items())
    }
    return result


def analyse(path):
    path = Path(path)
    retail = (path / "camera.csv.gz").is_file()
    rows = actor_states(path / "actors.jsonl.gz")
    times = [r["stamp"] for r in rows]
    cameras = camera_data(path, retail)
    markers = {r[-1]: r[0] for r in json.loads((path / "markers.json").read_text())}
    episode = [r for r in rows if r["inside"]]
    if not episode:
        raise ValueError("No recorded actor inside the physical ascent")
    first, last = episode[0], episode[-1]
    end = times[bisect_right(times, last["stamp"])] if last["stamp"] < times[-1] else last["stamp"] + 1
    scenes = {"5": (markers["actors_view"], markers["actors_away"]),
              "6": (markers["actors_away"], markers["course_resumed"]),
              "7": (first["stamp"], end)}
    receipts = json.loads((path / "receipt.json").read_text())
    swaps = None
    if (path / "all-swap-returns.csv.gz").is_file():
        hz = receipts["settings"]["observer_hz"]
        with gzip.open(path / "all-swap-returns.csv.gz", "rt") as stream:
            swaps = [int(r["qpc"]) * 1_000_000_000 // hz for r in csv.DictReader(stream)]
    out = {"source": path.name, "clock": "GAME level.time" if retail else "ps.commandTime",
           "ladder": {"actor_sample_span_ns": [first["stamp"], last["stamp"]],
                      "actor_clock_ms": [first["clock"], last["clock"]],
                      "relative_to_manual_marker_ms": [round((r["stamp"] - markers["ladder_watch"]) / MS, 3)
                                                        for r in (first, last)],
                      "by_actor_clock_ms": {}}, "scenes": {}}
    for k in NAMES:
        inside = [r["clock"] for r in episode if k in r["inside"]]
        up = [r["clock"] for r in episode if k in r["ascending"]]
        out["ladder"]["by_actor_clock_ms"][k] = {"inside": [inside[0], inside[-1]] if inside else None,
                                                  "ascending": [up[0], up[-1]] if up else None}
    for key, (lo, hi) in scenes.items():
        window = rows[bisect_left(times, lo):bisect_left(times, hi)]
        record = {"bounds_qpc_ns": [lo, hi], "actors": active_summary(window),
                  "refdef": frustum_data(cameras, rows, times, lo, hi, compare_ps=not retail)}
        if not retail:
            # Full PS stream is a separate estimate. R241 provides actual FOV for these windows.
            if record["refdef"]["fov_range_xy"]:
                ranges = record["refdef"]["fov_range_xy"]
                if all(low == high for low, high in ranges):
                    pc = [proxy(r, ranges[0][0], ranges[1][0]) for r in window]
                    record["player_state_proxy"] = frustum_data(pc, rows, times, lo, hi)
        record["continuous_swap"] = (swap_summary(swaps[bisect_left(swaps, lo):bisect_left(swaps, hi)], rows, times)
                                      if swaps is not None else None)
        out["scenes"][key] = record
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    print(json.dumps(analyse(args.path), indent=2))
