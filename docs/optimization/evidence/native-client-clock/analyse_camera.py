"""Measure recurring camera motion variation on elapsed presentation time."""

import argparse
import csv
import gzip
import json
from math import atan2, ceil, degrees, hypot, isfinite
from pathlib import Path
from statistics import median


CLOCKS = ("cg_ms", "cmd_ms", "ps_ms", "snap_a_ms", "snap_b_ms")
AXES = ("x", "y", "z")


def wrapped_delta(before, after):
    if before is None or after is None:
        return None
    return (after - before + 180) % 360 - 180


def distribution(values):
    ordered = sorted(v for v in values if v is not None)
    if not ordered:
        return None

    def rank(p):
        return round(ordered[ceil(p * len(ordered)) - 1], 6)

    return {
        "n": len(ordered), "min": round(ordered[0], 6),
        "p05": rank(.05), "p50": round(median(ordered), 6), "p95": rank(.95),
        "p99": rank(.99), "max": rank(1),
    }


def elapsed_samples(frames):
    for previous, current in zip(frames, frames[1:]):
        elapsed = (current["present_ns"] - previous["present_ns"]) / 1_000_000_000
        if elapsed <= 0:
            raise ValueError("Presentation timestamps must increase")
        change = [b - a for a, b in zip(previous["view"], current["view"])]
        yaw = wrapped_delta(previous["yaw"], current["yaw"])
        pitch = wrapped_delta(previous.get("pitch"), current.get("pitch"))
        roll = wrapped_delta(previous.get("roll"), current.get("roll"))
        movement = hypot(*change)
        sample = {
            "previous_present_ns": previous["present_ns"], "present_ns": current["present_ns"],
            "elapsed_ms": elapsed * 1000,
            "yaw_deg": yaw, "pitch_deg": pitch, "roll_deg": roll,
            "angular_step_deg": None if pitch is None else hypot(yaw, pitch),
            "movement_step_units": movement,
            "view_dx": change[0], "view_dy": change[1], "view_dz": change[2],
            "yaw_deg_s": yaw / elapsed,
            "pitch_deg_s": None if pitch is None else pitch / elapsed,
            "roll_deg_s": None if roll is None else roll / elapsed,
            "horizontal_units_s": hypot(*change[:2]) / elapsed,
            "vertical_units_s": change[2] / elapsed,
            "camera_units_s": movement / elapsed,
        }
        for key in CLOCKS:
            a, b = previous.get(key), current.get(key)
            sample[key] = b
            sample["delta_" + key] = None if a is None or b is None else b - a
        sample["cmd_yaw_deg"] = wrapped_delta(previous.get("cmd_yaw"), current.get("cmd_yaw"))
        sample["view_minus_cmd_yaw_deg"] = (
            yaw - sample["cmd_yaw_deg"] if sample["cmd_yaw_deg"] is not None else None
        )
        if previous.get("ps") is not None and current.get("ps") is not None:
            body = [b - a for a, b in zip(previous["ps"], current["ps"])]
            sample["body_horizontal_units_s"] = hypot(*body[:2]) / elapsed
            sample["view_body_xy_step_difference"] = hypot(change[0] - body[0], change[1] - body[1])
        else:
            sample["body_horizontal_units_s"] = sample["view_body_xy_step_difference"] = None
        frame_msec = current.get("frame_msec")
        sample["client_step_minus_present_gap_ms"] = (
            frame_msec - sample["elapsed_ms"] if frame_msec is not None else None
        )
        yield sample


def describe(samples):
    stats = {
        key: distribution(s[key] for s in samples)
        for key in ("elapsed_ms", "yaw_deg_s", "pitch_deg_s", "roll_deg_s", "angular_step_deg",
                    "horizontal_units_s", "vertical_units_s", "camera_units_s",
                    "view_minus_cmd_yaw_deg", "body_horizontal_units_s",
                    "view_body_xy_step_difference", "client_step_minus_present_gap_ms")
    }
    stats["n"] = len(samples)
    for rate in ("yaw_deg_s", "horizontal_units_s"):
        rates = [s[rate] for s in samples]
        center = median(rates) if rates else 0
        stats[rate + "_absolute_deviation"] = distribution(abs(value - center) for value in rates)
        stats[rate + "_adjacent_change"] = distribution(
            abs(a[rate] - b[rate]) for a, b in zip(samples, samples[1:])
            if a["present_ns"] == b["previous_present_ns"]
        )
    stats["absolute_client_step_error_ms"] = distribution(
        abs(s["client_step_minus_present_gap_ms"]) for s in samples
        if s["client_step_minus_present_gap_ms"] is not None
    )
    stats["stationary_yaw_pairs"] = sum(abs(s["yaw_deg"]) <= .01 for s in samples)
    stats["stationary_camera_pairs"] = sum(s["movement_step_units"] <= .001 for s in samples)
    have_cmd = [s for s in samples if s["cmd_yaw_deg"] is not None]
    stats["changed_cmd_with_stationary_yaw"] = (
        sum(abs(s["cmd_yaw_deg"]) > .01 and abs(s["yaw_deg"]) <= .01 for s in have_cmd)
        if have_cmd else None
    )
    stats["delta_clocks"] = {}
    for key in CLOCKS:
        values = [s["delta_" + key] for s in samples if s["delta_" + key] is not None]
        if values:
            stats["delta_clocks"][key] = {
                "distribution": distribution(values),
                "repeated": values.count(0),
                "regressed": sum(v < 0 for v in values),
            }
    stats["clock_offsets"] = {}
    for key in CLOCKS[1:]:
        values = [s["cg_ms"] - s[key] for s in samples
                  if s["cg_ms"] is not None and s[key] is not None]
        if values:
            stats["clock_offsets"]["cg_minus_" + key] = distribution(values)
    pairs = [s for s in samples if all(s[k] is not None for k in ("cg_ms", "snap_a_ms", "snap_b_ms"))
             and s["snap_a_ms"] < s["snap_b_ms"]]
    if pairs:
        stats["valid_snapshot_pair"] = len(pairs)
        stats["view_outside_pair"] = sum(not s["snap_a_ms"] <= s["cg_ms"] < s["snap_b_ms"] for s in pairs)
    return stats


def measure(frames, windows, cap):
    if cap <= 0:
        raise ValueError("The typical-frame boundary requires a positive target cadence")
    result = {}
    pairs = {}
    for window in windows:
        start, end = window["start_ns"], window["end_ns"]
        # Use the recorded input interval. Trim the transition at release and at press.
        scoped = [r for r in frames if start + 100_000_000 <= r["present_ns"] < end - 100_000_000]
        samples = list(elapsed_samples(scoped))
        if not samples:
            raise ValueError(f"No consecutive frames for {window['name']}")
        threshold = 2000 / cap
        typical = [s for s in samples if s["elapsed_ms"] <= threshold]
        result[window["name"]] = {
            "capture_frames": len(scoped), "threshold_ms": round(threshold, 6),
            "long_pairs": len(samples) - len(typical),
            "all": describe(samples), "typical": describe(typical),
            "typical_snapshot_boundary": {
                "a_held": describe([s for s in typical if s["delta_snap_a_ms"] == 0]),
                "a_changed": describe([s for s in typical
                                       if s["delta_snap_a_ms"] not in (None, 0)]),
            },
        }
        pairs[window["name"]] = samples
    return result, pairs


def load_frames(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            forward = [float(row["forward_" + axis]) for axis in AXES]
            origin = [float(row["view_" + axis]) for axis in AXES]
            if not all(isfinite(v) for v in forward + origin) or not any(forward):
                raise ValueError("Camera position and axis must be finite")
            frame = {
                "present_ns": int(row["present_ns"]), "view": origin,
                "yaw": degrees(atan2(forward[1], forward[0])),
                "pitch": -degrees(atan2(forward[2], hypot(*forward[:2]))),
            }
            if row.get("axis12") and row.get("axis22"):
                frame["roll"] = degrees(atan2(float(row["axis12"]), float(row["axis22"])))
            if all(row.get("ps_" + axis) for axis in AXES):
                frame["ps"] = [float(row["ps_" + axis]) for axis in AXES]
            for key in CLOCKS + ("frame_msec", "cmd_num"):
                frame[key] = int(row[key]) if row.get(key) else None
            frame["cmd_yaw"] = float(row["cmd_yaw"]) if row.get("cmd_yaw") else None
            yield frame


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("windows", type=Path)
    parser.add_argument("--cap", type=float, default=60)
    parser.add_argument("--steps", type=Path, help="Save per-frame movement and timestamp deltas")
    args = parser.parse_args()
    windows = json.loads(args.windows.read_text(encoding="utf-8"))
    result, pairs = measure(list(load_frames(args.frames)), windows, args.cap)
    if args.steps:
        with gzip.open(args.steps, "wt", encoding="utf-8", newline="") as stream:
            columns = list(next(iter(pairs.values()))[0])
            writer = csv.DictWriter(stream, ["window"] + columns)
            writer.writeheader()
            for window, samples in pairs.items():
                writer.writerows(dict(window=window, **s) for s in samples)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
