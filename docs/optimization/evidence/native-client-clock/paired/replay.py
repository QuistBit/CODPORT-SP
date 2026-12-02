"""Verify captured frame boundaries, same-thread render calls and key-window provenance."""
import argparse
import bisect
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path


def check(ok, what):
    if not ok:
        raise ValueError(str(what))


def encoded(rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def contents(p):
    return gzip.decompress(p.read_bytes()).decode("utf-8-sig")


def r241(path):
    f = io.StringIO(contents(path))
    hdr = dict(x.split("=", 1) for x in f.readline().strip().lstrip("#").split(","))
    rows = list(csv.DictReader(f))
    check(next(iter(rows.pop().values())) == "#END", path)
    check(len(rows) == int(hdr["count"]) and hdr["invalid"] == hdr["overflow"] == "0", path)
    return hdr, rows


def port(path):
    cm, cg = r241(path / "cgame.csv.gz")
    em, engine = r241(path / "engine.csv.gz")
    check(all(cm[k] == em[k] for k in ("id", "map", "pid", "start", "frequency", "deadline")), path)
    start, freq = int(em["start"]), int(em["frequency"])
    ns = lambda offset: (start + int(offset)) * 10**9 // freq
    draws = [e for e in engine if int(e["cg_count"])]
    starts = [int(e["cg0_begin"]) for e in draws]
    check(len(draws) == len(cg), "one CG draw per world submission")
    rows = []
    for i, g in enumerate(cg):
        j = bisect.bisect_right(starts, int(g["begin"])) - 1
        check(j == i, "unique draw order")
        e = draws[j]
        check(e["cg_count"] == e["swaps"] == "1", "one draw and swap")
        check(e["cg0_stereo"] == g["stereo"] and e["cg0_time"] == g["cg_time"] == g["input_time"], "CG identity")
        bounds = [e["cg0_begin"], g["begin"], g["view"], g["world"], g["end"],
                  e["cg0_end"], e["swap_enter"], e["swap_exit"]]
        check(list(map(int, bounds)) == sorted(map(int, bounds)), "call nesting")
        r = dict(present_ns=ns(e["swap_exit"]), view_ns=ns(g["view"]), world_ns=ns(g["world"]),
                 swap_begin_ns=ns(e["swap_enter"]), frame=e["frame"], frame_msec=e["frame_msec"],
                 cg_ms=g["cg_time"], cmd_ms=e["cmd_time"], cmd_num=e["cmd_number"],
                 cmd_yaw=int(e["cmd_yaw"]) * 360 / 65536, ps_ms=g["command_time"],
                 snap_a_ms=g["snap_time"], snap_b_ms=g["next_time"], fov_x=g["fov_x"], fov_y=g["fov_y"])
        for i, axis in enumerate("xyz"):
            r["view_" + axis] = g["view_" + axis]
            r["ps_" + axis] = g["origin_" + axis]
            for j, label in enumerate(("forward_", "right_", "up_")):
                r[label + axis] = g["axis" + str(j) + str(i)]
        r["axis12"], r["axis22"] = r["right_z"], r["up_z"]
        rows.append(r)
    return rows


def stock(path):
    rows = []
    for e in csv.DictReader(io.StringIO(contents(path / "swap.csv.gz"))):
        check(e["frame"] == str(len(rows) + 1), "missing observed return")
        check(e["coherent"] == "1" and e["cg_ms"] == e["refdef_ms"], "incoherent latest main view")
        freq = int(e["hz"])
        r = dict(present_ns=int(e["present_qpc"]) * 10**9 // freq,
                 read_end_ns=int(e["read_end_qpc"]) * 10**9 // freq, frame=e["frame"], tid=e["tid"])
        if "cmd_coherent" in e:
            check(e["cmd_coherent"] == "1" and e["cmd_before"] == e["cmd_after"],
                  "command changed while reading")
            raw = bytes.fromhex(e["cmd_bytes"])
            check(len(raw) == 44 and int.from_bytes(raw[:4], "little", signed=True) == int(e["cmd_ms"]),
                  "command time in original ring slot")
            r.update(cmd_ms=e["cmd_ms"], cmd_num=e["cmd_before"], cl_ms=e["cl_ms"], cl_prev_ms=e["cl_prev_ms"])
        for k in ("cg_ms", "ps_ms", "snap_a_ms", "snap_b_ms", "fov_x", "fov_y"):
            r[k] = e[k]
        for axis in "xyz":
            for label in ("view_", "ps_", "forward_", "right_", "up_"):
                r[label + axis] = e[label + axis]
        r["axis12"], r["axis22"] = r["right_z"], r["up_z"]
        rows.append(r)
    return rows


def verify(path):
    receipt = json.loads((path / "receipt.json").read_text())
    for name, digest in receipt["files"].items():
        check(hashlib.sha256((path / name).read_bytes()).hexdigest() == digest, name)
    wins = json.loads((path / "windows.json").read_text())
    edges = json.loads((path / "key-edges.json").read_text())
    check([(e["key"], e["down"]) for e in edges] ==
          [("left",True),("left",False),("forward",True),("left",True),("left",False),("forward",False)],
          "physical input recipe")
    check(all(e["before_ns"] <= e["after_ns"] for e in edges), "key-post clock")
    for w, begin, end in zip(wins, (None,0,2,3), (0,1,3,4)):
        check(w["end_ns"] == edges[end]["before_ns"] and
              (begin is None or w["start_ns"] == edges[begin]["after_ns"]), "edge-to-window identity")
    if receipt["kind"] == "stock-passive":
        with gzip.open(path / "camera.csv.gz", "rt") as f:
            samples = list(csv.DictReader(f))
        ticks = [int(r["qpc_in_ns"]) for r in samples]
    else:
        rows = stock(path) if receipt["kind"] == "stock-swap" else port(path)
        check(encoded(rows) == gzip.decompress((path / "frames.csv.gz").read_bytes()), "exported frame payload")
        ticks = [r["present_ns"] for r in rows]
    check(all(t < u for t, u in zip(ticks, ticks[1:])), "wall order")
    return {w["name"]: sum(w["start_ns"] <= t < w["end_ns"] for t in ticks) for w in wins}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folders", nargs="*", type=Path)
    args = parser.parse_args()
    folders = args.folders or sorted(p.parent for p in Path(__file__).parent.glob("*/receipt.json"))
    check(folders, "no archived runs")
    for folder in folders:
        print(folder.name, verify(folder))
