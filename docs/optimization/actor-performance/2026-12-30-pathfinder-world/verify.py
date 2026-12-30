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
    require(w["base"] == "7291db43c8cbfcb7702d717cb41d2b0776e88457", "base revision")
    require(w["scratch_manifest"] == "9dc5066a0660516e52c237a66578b9c6c0758a047ce7a5799567ea4cc44b74bd", "experimental code")
    require(len(w["variant"]) == 17 and all(v["experiment_lf"] == v["final_lf"]
            for v in w["variant"].values()), "source set")
    require(len(w["checks"]) == len({(q["suite"], q["test"]) for q in w["checks"]}) == 28, "test count")
    require(all(v["exit"] == 0 for v in w["checks"]), "test exit")


def check_counters():
    w = read("diagnostics.json")
    c = read("counters.json")
    require(c["source"] == w["base"], "probe source")
    require(c["probe"] == w["shadow"] and c["interval"] == [145800, 195650], "probe window")
    p = c["probe"]
    f, g, j = p["frame"][-1], p["graph"][-1], p["controller"][-1]
    require(f["t"] >= 195650 and g["t"] == j["t"] == 195650, "incomplete probes")
    require((f["hits"], f["multi"], f["peak"], f["bytes"]) == (31105, 21793, 16, 8192), "classic frames")
    require((g["all"], g["hit"], g["dense"], g["saved"], g["empty"]) ==
            (12525, 11002, 9793, 10807218, 0), "array graph")
    require(j["guard"] == 322533 and j["ok"] == j["open"] == 145636 and j["used"] == 145392, "expression admission")
    require(g["dense"] <= g["hit"] <= g["all"] and j["used"] <= j["ok"] <= j["guard"], "coverage")
    require(p["log"]["sha256"] == "b313984fb53fcf6c8715311698b42647aac8f9fe70bb7f776aaae7062622007e", "shadow log")
    require("75x76" in c["ops"], "paired probes")
    x, y = (c["observations"][k] for k in ("baseline", "candidate"))
    require(x["events"] == y["events"] and len(x["events"]) == 10 and
            x["flow_sha256"] == y["flow_sha256"] == "3cb3766b7396d8a554c0aed35851be8f41ad78611a9ff107ee28f1888b855447", "published trajectories")
    require(sum(row[0] == 193050 for row in x["events"]) == 4, "simultaneous drops")
    for q, meta in zip((x, y), c["ops"]["75x76"]["meta"], strict=True):
        require(q["log"] == meta["log"], "probe capture")
        z = q["storage"]
        require(z["t"] >= 195650 and z["all"] > z["after"] > 0 and
                0 < z["deaths"] <= z["max"] and z["six"] > 0, "storage counts")
    for event, gate in zip(y["events"], y["success"], strict=True):
        require(event[:3] == [gate[k] for k in ("tick", "owner", "ogen")] and gate["ok"] == 1 and
                gate["placed"] == 1 and 0 <= gate["admitted"] <= gate["livePlan"] <= gate["attempts"],
                "ordered requests")
    ctl, = y["controls"]
    require(ctl["failed"] == 0 and 0 < ctl["select"] < ctl["ok"] <= ctl["total"], "controller checks")
    for pair in c["ops"].values():
        require(pair["equal"] and pair["n"] == 0 and not pair["diff"], "fresh statements")
        a, b = pair["meta"]
        require(a["sha256"] == b["sha256"] and a["steps"] == b["steps"], "statement trace")
        require(a["active"] == b["active"] and 0 < a["active"] <= a["steps"], "active statements")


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


def check_flow():
    import struct
    d = read("flow.json")
    w = read("diagnostics.json")
    require(d["source_base"] == w["base"], "flow source")
    require(d["events"] == w["signals"]["events"] and d["route"] == w["signals"]["tape"], "flow route")
    require(d["method"] == dict(version=1, sha256="446a18bccd76938d0ca32f332ae6b3caa823943d4658fc49627c9aed1616731f"), "flow method")
    a, b = d["runs"]
    require((a["name"], b["name"]) == ("pf81", "pf82"), "flow pair")
    for name in ("server", "client", "game"):
        require((a["text_section"][name] != b["text_section"][name]) == (name == "game"), "PE code sections")
    f = d["flow"]
    require(f["status"] == "MATCHED_SAMPLES" and f["different_ticks"] == 0
            and f["first_difference"] is None and f["window"] == [101500, 256500], "flow interval")
    require(f["profiles"] == [q["profile_sha256"] for q in (a, b)], "flow profiles")
    raw = (HERE / "flow.csv").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == d["csv_sha256"], "flow CSV fingerprint")
    reader = csv.reader(io.StringIO(raw.decode("ascii")))
    require(next(reader) == "game_ms count order actors drops items motion".split(), "flow columns")
    rows = [tuple(map(int, row)) for row in reader]
    require([r[0] for r in rows] == list(range(*f["window"], 50)), "closed GAME times")
    data = b"".join(struct.pack("<7I", *r) for r in rows)
    proof = dict(sha256=hashlib.sha256(data).hexdigest(), ticks=len(rows),
                 statements=sum(r[1] for r in rows), drops=sum(r[4] for r in rows))
    require(proof == f["before"] == f["after"] and proof["statements"] == 785513 and
            proof["sha256"] == "e131d027650a87df54db7b470ca966989ec3ddff9b79b4ea52bdb8e7fa84b6ed", "flow signature")
    items = read("counters.json")["observations"]["baseline"]["events"]
    require([row[0] for row in rows for _ in range(row[4])] ==
            [t for t, *_ in items if f["window"][0] <= t < f["window"][1]], "drop schedule")
    print("GSC flow", proof["ticks"], "ticks,", proof["statements"], "statements,", proof["drops"], "drops")


def main():
    w = read("diagnostics.json")
    check_witness(w)
    require(len(w["pairs"]) >= 2, "need both run orders")
    data = [check_pair(k, w) for k in w["pairs"]]
    for j in (0, 1):
        ids = {w["builds"][p["profiles"][j]["run"]]["game_sha256"] for p in data}
        require(len(ids) == 1, "inconsistent GAME in a comparison column")
    check_counters()
    check_flow()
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
