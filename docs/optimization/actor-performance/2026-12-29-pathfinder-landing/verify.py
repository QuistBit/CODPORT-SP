"""Recompute the Pathfinder frame and server timing tables from the supplied data."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import statistics

HERE = Path(__file__).resolve().parent


def require(test, *where):
    if not test:
        raise ValueError(where)


def check_series(rows, column, expected, tick_only=False):
    data = [(int(r["game_ms"]), float(r[column])) for r in rows
            if r[column] and (not tick_only or r["step_a_ms"])]
    times = sorted(v for _, v in data)
    n = len(times)
    require(n == expected["n"] and n and times[0] >= 0, column, "count")
    require(all(math.isfinite(x) for x in times), column, "not finite")
    require(sum(v > 50 for v in times) == expected["over_50ms"], column, "budget")
    require((expected["peak_at"], times[-1]) in data, column, "peak at")
    metrics = dict(mean=statistics.mean(times), max=times[-1])
    for key, pct in (("p50", 500), ("p95", 950), ("p99", 990), ("p999", 999)):
        metrics[key] = times[(n*pct + 999)//1000 - 1]
    for key, value in metrics.items():
        require(abs(value-expected[key]) < 0.000003, column, key, value, expected[key])


def check_pair(path):
    record = json.loads(path.read_text(encoding="ascii"))
    sheet = path.with_suffix(".csv").read_bytes().replace(b"\r\n", b"\n")
    require(hashlib.sha256(sheet).hexdigest() == record["csv_sha256"], path, "CSV")
    rows = list(csv.DictReader(io.StringIO(sheet.decode("ascii"))))
    require(len(rows) == 6200, path, "frame count")
    require(sum(bool(r["step_a_ms"]) for r in rows) == 3100, path, "step count")
    require(record["profiles"][0]["profile_settings"] == record["profiles"][1]["profile_settings"],
            path, "settings")
    last = -1
    frame_id = int(rows[0]['frame'])-1
    for r in rows:
        t = int(r["game_ms"])
        require(last <= t and int(r["frame"]) == frame_id+1, t, "clock")
        if last >= 0:
            require(t-last == (50 if r["step_a_ms"] else 0), t, "server delta")
        frame_id += 1
        last = t
        require(bool(r["step_b_ms"]) == bool(r["step_a_ms"]), t, "step")
        for side in "ab":
            frame, step, other = (float(r[key+"_"+side+"_ms"] or 0) for key in ("frame", "step", "outside"))
            require(abs(frame-step-other) < 0.00001, t, "wall time")
    for win, info in record["windows"].items():
        lo, hi = info["interval_ms"]
        view = [r for r in rows if lo <= int(r["game_ms"]) < hi]
        for kind, prefix in (("server", "step"), ("frame", "frame"),
                             ("outside_server", "outside"), ("in_frame", "frame")):
            if kind not in info:
                continue
            grp = info[kind]
            for side in "ab":
                check_series(view, prefix+"_"+side+"_ms", grp[side], kind == "in_frame")
            delta = grp["a"]["mean"]-grp["b"]["mean"]
            require(abs(delta-grp["mean_saved"]) < 0.000003, win, "mean change")
            if grp["a"]["mean"]:
                require(abs(100*delta/grp["a"]["mean"]-grp["mean_saved_pct"]) < 0.0001, win, "percent")
        if record["actors_measured"]:
            for key, values in info.get("actors", {}).items():
                nums = [int(r[key]) for r in view if r["step_a_ms"]]
                require(min(nums) == values["min"] and max(nums) == values["max"]
                        and abs(statistics.mean(nums)-values["mean"]) < 0.0001, win, key)
    if record["actors_measured"]:
        for side in "ab":
            groups = record["detail"][side]["self_ms"]
            observed = record["windows"]["all"]["server"][side]["mean"]
            require(abs(sum(groups.values())-observed) < 0.001, path, "self time")
    return record["controls"]


def main():
    series = sorted(HERE.glob("pf*-pf*.json"))
    require(series, "no pairs")
    common = None
    for path in series:
        controls = check_pair(path)
        key = controls["events"], controls["tape"]
        if common is not None:
            require(key == common, path, "event and route signatures")
        common = key
        print(path.stem, "verified")
    print(len(series), "pairs checked")


if __name__ == "__main__":
    main()
