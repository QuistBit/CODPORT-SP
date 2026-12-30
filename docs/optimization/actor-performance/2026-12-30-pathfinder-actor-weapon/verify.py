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
    require(s["pages"][-1]["w"] == 485204 and s["pages"][-1]["positive"] == 192, "storage")
    require(s["leaf"][-1]["w"] == 21729, "eye")
    ids = lambda data: [(q["tick"], q["owner"], q["ogen"]) for q in data]
    require(len(s["drops"]) == 10 and ids(s["drops"]) == ids(s["reuse"]), "drop identities")
    for row in s["reuse"]:
        require((row["full"], row["adjacent"], row["native"]) == (19, 5, 0), "registration path")
    spike = [r for r in s["drops"] if r["tick"] == 193050]
    require(len(spike) == 4 and len({r["owner"] for r in spike}) == 4, "concurrent deaths")
    require(sum(r["scope"] + r["src"] + r["hand"] for r in spike) == 1412, "ownership checks")
    require(all(v["exit"] == 0 for v in w["checks"]), "test exit")
    require(len(w["variant"]) == 16, "source set")
    require(w["base"] == "aa2f17e0d80d614d7cea5c9b20a41e136f9ba404", "base revision")
    require(re.fullmatch("[a-f0-9]{40}", w["verified_code"]) and w["verified_code"] != w["base"], "candidate")
    require(len(w["checks"]) == 70 and len({(q["suite"],q["test"]) for q in w["checks"]}) == 70, "test count")


def check_stats(v):
    require(v["n"] == len(v["ms"]) == len(v["cycles"]) >= 4, "rounds")
    require(min(v["ms"]) > 0 and min(v["cycles"]) > 0, "counter")
    require(min(v["ms"]) == v["min_ms"] and max(v["ms"]) == v["max_ms"], "range")
    for k in ("ms", "cycles"):
        require(median(v[k]) == v["median_" + k], "median " + k)


def check_weapons(w):
    r = read("weapons.json")
    require(r["inputs"]["base"]["revision"] == w["base"], "base code")
    require(set(r["inputs"]["changed_dependencies"]) == {
        "tr_model:src/renderer/cod1_viewmodel14.h",
        "tr_model:src/renderer/tr_cod1_viewmodel.h"}, "renderer changes")
    cases = r["cases"]
    require(len({c["case"] for c in cases}) == len(cases) == 20, "case set")
    require(sum(c["frames"] for c in cases) == r["frames_checked"], "frame count")
    for c in cases:
        require(c["missing_surface_rejected"] and c["frames"] and c["surfaces"], "control")
        for k in ("lookup_sha256", "md3_sha256", "all_frames_sha256", "materials_sha256"):
            require(re.fullmatch("[a-f0-9]{64}", c[k]), k)
        for k in ("fs_bytes", "fs_calls"):
            require(c[k][0] == c[k][1] > 0, k)
        for k in ("base", "candidate"):
            check_stats(c[k])
        a, b = [c[k]["median_ms"] for k in ("base", "candidate")]
        require(abs(a/b - c["speedup"]) < 1e-7 and abs(b-a-c["delta_ms"]) < 1e-7, "speedup")
    for side in ("base", "candidate"):
        z = r["total_" + side]
        check_stats(z)
        for k in ("ms", "cycles"):
            for i, t in enumerate(z[k]):
                require(abs(sum(c[side][k][i] for c in cases) - t) < .00001, k)
    seq = r["registry"]["sequences"]
    require([s["colt_position"] for s in seq] == [1, 8, 9, 13, 1], "sequence")
    for s, shares in zip(seq, [(1, 1), (8, 8), (0, 9), (0, 0), (1, 1)]):
        require(len(s["rows"]) == s["colt_position"] + 1, "length")
        for row in s["rows"]:
            a, b = row["base"], row["candidate"]
            require(a["bytes"] == b["bytes"] > 0 and a["intact"] == b["intact"], "output")
            require(b["retained"] <= 2 * 1024 * 1024, "byte budget")
        require((a["shared"], b["shared"]) == shares, "reuse")
    print(len(cases), "weapon/hand cases,", r["frames_checked"], "poses")


def main():
    w = read("diagnostics.json")
    check_witness(w)
    require(len(w["pairs"]) >= 2, "need both run orders")
    data = [check_pair(k, w) for k in w["pairs"]]
    for j in (0, 1):
        ids = {w["builds"][p["profiles"][j]["run"]]["game_sha256"] for p in data}
        require(len(ids) == 1, "inconsistent GAME in a comparison column")
    check_weapons(w)
    print("All recorded controls and wall-time distributions agree.")


if __name__ == "__main__":
    main()
