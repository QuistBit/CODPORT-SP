"""Recheck the public timing tables and structural controls with Python 3."""
import csv
import hashlib
import io
import json
import math
import re
from pathlib import Path
from statistics import fmean, median

HERE = Path(__file__).resolve().parent


def require(value, label):
    if not value:
        raise ValueError(label)


def read(name):
    return json.loads((HERE / name).read_bytes())


def check_distribution(rows, column, clock, target, label):
    values = [(int(r[clock]), float(r[column])) for r in rows if r[column]]
    s = sorted(t for _, t in values)
    require(s and s[0] >= 0 and math.isfinite(s[-1]), label)
    require(len(s) == target["n"], label + " count")
    require(any(abs(t - s[-1]) < 0.000003 and stamp == target["peak_at"] for stamp, t in values),
            label + " peak location")
    for stat, k in (("p50", 500), ("p95", 950), ("p99", 990), ("p999", 999)):
        require(abs(s[(len(s)*k-1)//1000] - target[stat]) < 0.000003, label + " " + stat)
    require(abs(fmean(s) - target["mean"]) < 0.000003, label + " mean")
    require(abs(s[-1] - target["max"]) < 0.000003, label + " max")
    require(sum(v > 50 for v in s) == target["over_50ms"], label + " overruns")


def check_pair(pair, witness):
    require(re.fullmatch(r"pf[0-9]+-pf[0-9]+", pair), "pair")
    p = read(pair + ".json")
    require(p["source_base"] == witness["base"], "base")
    require([q["run"] for q in p["profiles"]] == pair.split("-"), "order")
    require(p["controls"] == witness["signals"] and not p["changed_work"], "controls")
    require(p["profiles"][0]["profile_settings"] == p["profiles"][1]["profile_settings"], "settings")
    require(p["profiles"][0]["profile_settings"][-1] == 3, "unexpected profile")
    require(p["map"] == "pathfinder" and p["seed"] == 2003, "route")
    require(p["fixedtime_ms"] == 25 and p["server_hz"] == 20, "tick")
    require(p["renderer"] == "llvmpipe" and p["resolution"] == [640, 480], "renderer")
    raw = (HERE / (pair + ".csv")).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == p["csv_sha256"], "CSV fingerprint")
    rows = list(csv.DictReader(io.StringIO(raw.decode("ascii"))))
    require(len(rows) == 6200, "frames")
    ticks = [int(x["game_ms"]) for x in rows if x["step_a_ms"]]
    require(ticks == list(range(101500, 256500, 50)), "ticks")
    for i, row in enumerate(rows):
        if i:
            require(int(row["frame"]) == int(rows[i-1]["frame"]) + 1, "frame sequence")
        require(bool(row["step_a_ms"]) == bool(row["step_b_ms"]), "paired ticks")
        for side in "ab":
            frame, step, outside = [float(row[key + "_" + side + "_ms"] or 0)
                                    for key in ("frame", "step", "outside")]
            require(min(frame, step, outside) >= 0 and abs(frame - step - outside) < .00001,
                    "inclusive timer mismatch")
    for name, window in p["windows"].items():
        lo, hi = window["interval_ms"]
        sample = [r for r in rows if lo <= int(r["game_ms"]) < hi]
        if name == "all":
            require((lo, hi) == (145800, 195650) and len(sample) == 1994, "landing window")
            require(window["server"]["a"]["n"] == 997, "landing tick count")
        for key in ("server", "frame", "outside_server", "in_frame"):
            if key not in window:
                continue
            series = window[key]
            take = sample if key != "in_frame" else [r for r in sample if r["step_a_ms"]]
            column = {"server": "step", "frame": "frame", "outside_server": "outside",
                      "in_frame": "frame"}[key]
            for side in "ab":
                check_distribution(take, column + "_" + side + "_ms", "game_ms",
                                   series[side], pair + " " + name + " " + key + " " + side)
            a, b = series["a"], series["b"]
            saving = a["mean"] - b["mean"]
            require(abs(saving - series["mean_saved"]) < .000002, "absolute delta")
            if a["mean"]:
                require(abs(100*saving/a["mean"] - series["mean_saved_pct"]) < .0001, "relative delta")
            require(abs(a["max"] - b["max"] - series["max_saved"]) < .000002, "tail delta")
    print(pair, len(rows), "frames,", len(ticks), "ticks")
    return p


def check_witness(w):
    require(w["signals"]["events"]["count"] == 8489, "events")
    require(w["signals"]["events"]["sha256"] == "30bbf24db2290b5260276f3804eed00ad007d55929d0d9555b12ca0a77601f14", "event digest")
    s = w["shadow"]
    gap = s["gap"][-1]
    require(gap["gate"] == gap["prep"] == gap["spawn"] == gap["fast"] == 2252, "stack joins")
    require(gap["bad"] == 0 and gap["slots"] == 1312446 and gap["pair"] == 914, "full oracle")
    require(all(row["bad"] == 0 for row in s["gap"]), "stack disagreement")
    images = s["images"][-1]
    require(images["bsp"] == images["total"] == 2682 and not images["rejected"], "registry")
    require(images["car"] == 0 and images["rows"] == images["bsp"] * 48, "registry rows")
    require(images["skipped"] == 1721629440, "definition bytes")
    require(s["full"]["a"] == 277 and s["full"]["b"] == 99, "sight")
    require(s["where"] == {"247": 21, "556": 9, "557": 9, "558": 9, "559": 9, "560": 9}, "spawn slots")
    require(all(v["exit"] == 0 for v in w["checks"]), "test exit")
    require(len(w["variant"]) == 17 and all(v["experiment_lf"] == v["final_lf"]
            for v in w["variant"].values()), "source set")
    require(w["base"] == "7291db43c8cbfcb7702d717cb41d2b0776e88457", "base revision")
    require(w["scratch_manifest"] == "cd410939c582c79b8bdd652f8e6fef102e5b255bb813cff386a0efb5341fc685", "experimental code")
    require(w["outcome"] == "NOT_ACCEPTED", "experiment outcome")
    require(len(w["checks"]) == len({(q["suite"], q["test"]) for q in w["checks"]}) == 30, "test count")


def check_counters():
    c = read("counters.json")
    before, after = c["before"], c["after"]
    require(before["sites"] == 932 and after["sites"] == 972, "different detailed probes")
    require(before["witness_sha256"] == after["witness_sha256"], "detailed witness")
    for band, (lo, hi) in c["ranges"].items():
        a, b = [v["windows"][band] for v in (before, after)]
        require(a["live_bounds"] == b["live_bounds"] and a["live_total"] == b["live_total"], band + " actors")
        for record in (a, b):
            require(record["ticks"] == len(range(max(101500, lo), hi, 50)), band + " tick count")
            require(abs(record["mean_ms"] - record["unscoped_ms"] - sum(record["groups"].values())) < 0.001, "self account")
            times = [record["functions"][name]["self_ms"] for name in record["top"]]
            require(len(times) == 10 and times == sorted(times, reverse=True), band + " ranking")
            require(all(v["calls"] > 0 and 0 <= v["self_ms"] <= v["incl_ms"]
                        for v in record["functions"].values()), band + " function time")
        x, y = a["counters"], b["counters"]
        old = x.get("pf_state_free_scan", 0)
        require(old == y.get("pf_state_free_scan", 0) + y.get("new_free_front", 0), band + " prefix")
        require(a["counter_calls"].get("pf_state_free_scan", 0) ==
                b["counter_calls"].get("new_free_front", 0), band + " openings")
        for name in ("gc_full", "gc_containers", "gc_entries", "field_lookup", "gc_index_published",
                     "cow_entries", "results_wait_event", "results_sleep", "cow_frames"):
            require(x.get(name, 0) == y.get(name, 0), band + " " + name)
    require(before["windows"]["spawn"]["counters"]["pf_state_free_scan"] == 212576, "spawn field count")
    require(before["windows"]["think"]["counters"]["pf_state_free_scan"] == 187950, "second field count")
    print("Both instrumented runs preserve actor counts and field search lengths.")


def distribution(values):
    seq = sorted(values)
    require(seq and seq[0] >= 0 and math.isfinite(seq[-1]), "finite measurements")
    n = len(seq)
    return dict(n=n, total=round(math.fsum(seq), 6), mean=round(fmean(seq), 6),
                p50=seq[(n*500-1)//1000], p95=seq[(n*950-1)//1000],
                p99=seq[(n*990-1)//1000], p999=seq[(n*999-1)//1000], max=seq[-1],
                over_60hz=sum(v > 1000/60 for v in seq), over_50ms=sum(v > 50 for v in seq),
                over_100ms=sum(v > 100 for v in seq))


def timings(w):
    # Each pair has identical simulation clocks. Pool raw samples before ranking.
    sets = []
    for name in w["pairs"]:
        with (HERE / (name + ".csv")).open(newline="", encoding="ascii") as stream:
            sets.append(list(csv.DictReader(stream)))
    windows = {
        "empty": (135500, 145800), "initial": (145800, 157950),
        "landing": (157950, 165550), "spawn": (164100, 164150),
        "think": (164150, 164200), "spawn_both": (164100, 164200),
        "first_10": (164100, 164600), "early": (164100, 165550),
        "sustained": (165550, 195650), "combat": (182950, 195650),
        "deaths": (193050, 193100), "wave": (193000, 193150),
        "all": (145800, 195650), "later": (196650, 256450), "full": (101450, 256500)
    }
    out = {}
    for key, (lo, hi) in windows.items():
        data = {"range": [lo, hi]}
        slices = [[r for r in rows if lo <= int(r["game_ms"]) < hi] for rows in sets]
        signature = lambda part: [(int(r["game_ms"]), bool(r["step_a_ms"])) for r in part]
        require(all(signature(q) == signature(slices[0]) for q in slices), key + " clock")
        for topic in ("step", "frame", "outside"):
            abc = {}
            differences = []
            for group in ("a", "b"):
                column = topic + "_" + group + "_ms"
                samples = [[float(r[column]) for r in q if r[column]] for q in slices]
                abc[group] = distribution(x for q in samples for x in q)
                abc[group]["order_totals"] = [round(math.fsum(q), 6) for q in samples]
            for part in slices:
                for r in part:
                    x, y = [r[topic + "_" + label + "_ms"] for label in ("a", "b")]
                    if x:
                        differences.append(float(y)-float(x))
            require(abc["a"]["n"] == abc["b"]["n"] == len(differences), key)
            abc["faster"] = sum(d < 0 for d in differences)
            abc["median_delta"] = round(median(differences), 6)
            abc["mean_delta"] = round(fmean(differences), 6)
            abc["delta_pct"] = round(100*(abc["b"]["total"]/abc["a"]["total"]-1), 5)
            data[topic] = abc
        out[key] = data
    return out


def main():
    w = read("diagnostics.json")
    check_witness(w)
    require(len(w["pairs"]) >= 2, "need both run orders")
    data = [check_pair(k, w) for k in w["pairs"]]
    for j in (0, 1):
        ids = {w["builds"][p["profiles"][j]["run"]]["game_sha256"] for p in data}
        require(len(ids) == 1, "inconsistent GAME in a comparison column")
    check_counters()
    table = timings(w)
    require(table["all"]["step"]["a"]["n"] == 1994, "pooled tick count")
    for label in ("empty", "all", "landing", "spawn_both", "sustained", "combat", "deaths"):
        m = table[label]
        print(label, "tick / frame mean in ms")
        for name in ("step", "frame"):
            block = m[name]
            print("  ", name, block["a"]["mean"], "->", block["b"]["mean"], block["delta_pct"], "%")
    print("All recorded controls and wall-time distributions agree.")


if __name__ == "__main__":
    main()
