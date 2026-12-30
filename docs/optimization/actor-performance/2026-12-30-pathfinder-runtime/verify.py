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


def examine_steps(rows, side):
    view = [r for r in rows if 145800 <= int(r["game_ms"]) < 195650]
    steps = [r for r in view if r["step_" + side + "_ms"]]
    require(len(steps) == 997 and len(view) == 1994, "window", side)
    times = [int(r["game_ms"]) for r in steps]
    ticks = [round(10000*float(r["step_" + side + "_ms"])) for r in steps]
    frames = [round(10000*float(r["frame_" + side + "_ms"])) for r in view]
    require(times == list(range(145800, 195650, 50)), "timeline", side)
    def streak(costs, limit):
        best = current = 0
        for elapsed in costs:
            current = current + 1 if elapsed > limit else 0
            best = max(best, current)
        return best
    def worst(count):
        raw, j = max((sum(ticks[j:j+count]), j) for j in range(len(ticks) - count + 1))
        return {"first": times[j], "total_ms": raw/10000, "mean_ms": raw/(10000*count)}
    debt = largest = 0
    start = None
    periods = []
    for t, cost in zip(times, ticks):
        debt = max(0, debt + cost - 500000)
        if debt > 0 and start is None:
            start = t
        largest = max(largest, debt)
        if start is not None and not debt:
            periods.append([start, t])
            start = None
    if start is not None:
        periods.append([start, None])
    return {"step_over_50": [t for t, c in zip(times, ticks) if c > 500000],
            "step_streak_50": streak(ticks, 500000), "frame_streak_50": streak(frames, 500000),
            "frame_streak_16_67": streak(frames, 166700),
            "max_step_debt_ms": largest / 10000, "server_debt_periods": periods,
            "worst_four_steps": worst(4), "worst_twenty_steps": worst(20),
            "step_frame_196050_ms": next(float(r["frame_" + side + "_ms"]) for r in rows
                                         if r["game_ms"] == "196050" and r["step_a_ms"])}


def examine_all(series):
    samples = {}
    for p in series:
        with p.with_suffix(".csv").open("r", encoding="ascii", newline="") as stream:
            rows = list(csv.DictReader(stream))
        for side, run in zip("ab", p.stem.split("-")):
            samples[run] = examine_steps(rows, side)
    return samples


def check_diagnostics(series):
    require([p.stem for p in series] == ["pf44-pf47", "pf49-pf48"], "expected both orders")
    data = json.loads((HERE / "diagnostics.json").read_text(encoding="ascii"))
    pairs = [json.loads(p.read_text(encoding="ascii")) for p in series]
    require(examine_all(series) == data["overruns"], "tick and frame streaks")
    require(data["schema"] == 1, "schema")
    for j in (0, 1):
        a, b = [m["profiles"][j] for m in pairs]
        require(a["source"] == b["source"] and a["profile_settings"] == b["profile_settings"],
                "source or measurement mismatch")
    for name, view in data["measurements"].items():
        for key, values in view.items():
            items = [m["windows"][name][key] for m in pairs]
            a, b = [statistics.mean(m[side]["mean"] for m in items) for side in "ab"]
            pct = [m["mean_saved_pct"] for m in items]
            ref = [a, b, 100*(1-b/a), min(pct), max(pct)]
            require(all(abs(x-y) < 0.000501 for x, y in zip(values, ref))
                    and len(values) == 5, name, key)
    diag = data["diagnostic"]
    for side, j in zip("ab", [0, 1]):
        d = diag[side]
        require(d["detail"]["witness"] == diag["control"]["witness"], "signals", side)
        require(d["detail"]["source"] == pairs[0]["profiles"][j]["source"], "revision", side)
        require(diag["control"]["events"][j] == pairs[0]["controls"]["events"], "events", side)
        for tag, count in (("step_full", 3100), ("frame_full", 6200),
                           ("step_landing", 997), ("frame_landing", 1994)):
            rows = d["detail"]["aggregate"][tag]
            for func, r in rows.items():
                calls = r["calls_per_sample"]
                require(calls["n"] == count and calls["sum"] == r["calls"] > 0, func, "calls")
                require(0 <= r["own_ms"] <= r["total_ms"] and
                        abs(r["own_per_sample_ms"]["sum"] - r["own_ms"]) < 0.0001, func, "time")
                require(abs(r["avg_us"]*r["calls"] - 1000*r["total_ms"]) < 0.0001, func, "average")
                if tag == "frame_full":
                    for bounds in r["individual_us_bounds"].values():
                        require(0 <= bounds[0] <= bounds[1], func, "histogram")
        for group in d["timing"].values():
            delta = group["t"]["mean"] - sum(group["own"].values())
            require(0 <= delta < 0.005, "outer timer", side)
        body = d["detail"]["aggregate"]["step_landing"]["SV_Tick"]["total_ms"]
        require(abs(sum(d["timing"]["all"]["own"].values()) - body/997) < 0.00001, "body", side)
        table = d["detail"]["aggregate"]["step_landing"]
        for name, group, calls, own, *_ in d["timing"]["all"]["top"][:10]:
            r = table[name]
            require(calls == r["calls"] and group == r["group"] and
                    abs(own - r["own_per_sample_ms"]["mean"]) < 0.00001, name, "ranking")
    require(diag["ambient"]["before"] == diag["ambient"]["after"], "PCM")
    require(not any(m["diff"] for m in diag["counters"].values()), "workload mismatch")
    log = data["log"]["runs"]
    require([r["settings"]["log_mode"] for r in log] == [2, 1, 1, 2], "log modes")
    for key in ("channel", "schedule", "calls", "source", "cfg"):
        require(all(row[key] == log[0][key] for row in log), "log controls", key)
    for row in log:
        f = row["all"]
        require(f["calls"] == 439 and f["frame_ms"]["n"] == 30
                and f["step_ms"]["n"] == 120, "log samples")
        q = f["ms"]
        require(0 <= q["flush"] <= q["write"], "nested flush")
        require(abs(f["log_ms"]["mean"]*30 - q["write"] - q["poll"]) < 0.0001, "logging")
    print("Both orders, diagnostic totals and log writes verified")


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
    check_diagnostics(series)
    print(len(series), "pairs checked")


if __name__ == "__main__":
    main()
