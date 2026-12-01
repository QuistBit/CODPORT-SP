"""Read archived snapshots and stock clip roots. No game or instrumentation required."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import zipfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def clip_root(package, name):
    data = package.read("xanim/" + name)
    version, frames, bones, flags, fps, rotations, keys = struct.unpack_from("<HHHBHHH", data)
    assert (version, flags, rotations, keys) == (14, 3, 0, 2) and bones and frames < 255
    assert tuple(data[13:15]) == (0, frames)
    start = struct.unpack_from("<3f", data, 15)
    end = struct.unpack_from("<3f", data, 27)
    return dict(sha256=digest(data), intervals=frames, fps=fps, start=start, end=end,
                cruise_xy_speed=math.dist(start[:2], end[:2]) * fps / frames)


def extract_trace(path):
    rows = []
    endpoints = {}
    with gzip.open(path, "rt", encoding="utf8") as f:
        header = json.loads(next(f))
        for line in f:
            frame = json.loads(line)
            for actor in frame.get("actors", []):
                if actor["name"] != "Foley":
                    continue
                for time, pos in zip(frame["snap_ms"], actor["snapshot_bases"]):
                    if pos == [0, 0, 0]:
                        continue
                    assert endpoints.setdefault(time, pos) == pos, (path, time)
                rows.append((frame, actor))
    intervals = []
    ts = sorted(endpoints)
    for a, b in zip(ts, ts[1:]):
        distance = math.dist(endpoints[a][:2], endpoints[b][:2])
        if distance <= .001:
            continue
        if not intervals or a - intervals[-1][-1][1] > 500:
            intervals.append([])
        intervals[-1].append((a, b, distance * 1000 / (b - a)))
    segments = []
    for span in intervals:
        start, end = span[0][0], span[-1][1]
        groups = {}
        for frame, actor in rows:
            if not start <= frame["game_ms"] <= end:
                continue
            sample = actor.get("pose") or actor.get("clock_only", {})
            leaves = sample.get("client_leaves")
            group = groups.setdefault(frame["game_ms"], {"rows": 0, "readable": 0, "gaits": {}})
            group["rows"] += 1
            group["readable"] += leaves is not None
            for leaf in leaves or []:
                if leaf[1] not in ("leaderwalk_cocky_idle", "unarmed_run_officer") or leaf[6] <= 0:
                    continue
                gait = group["gaits"].setdefault(leaf[1], [])
                gait.append([leaf[5], leaf[6]])  # goal and nonzero current client weight
        until = end
        braking = until - 500
        brake = None
        if braking in endpoints:
            d0 = math.dist(endpoints[braking][:2], endpoints[until][:2])
            residuals = []
            for t in sorted(endpoints):
                if braking <= t <= until:
                    observed = math.dist(endpoints[t][:2], endpoints[until][:2])
                    residuals.append(abs(observed - d0 * ((until - t) / 500) ** 2))
            brake = dict(base_distance=d0, sampled_endpoints=len(residuals), max_xy_residual=max(residuals))
        segments.append(dict(start=start, end=end, start_xy=endpoints[start][:2], end_xy=endpoints[end][:2],
                             speeds=[[a,b,round(speed,6)] for a,b,speed in span], final_500ms=brake,
                             plateau_50ms=sum(b-a==50 and abs(speed-180.614)<.02 for a,b,speed in span),
                             client_samples=groups))
    return dict(sha256=digest(path.read_bytes()), binaries=header["binaries_sha256"], segments=segments)


def render_segment(cases, key, pos):
    src = [c[key] for c in cases]
    ms = src[-1]["render_ms"] - src[0]["render_ms"]
    dist = math.dist(src[-1][pos], src[0][pos])
    return dict(render_ms=[s["render_ms"] for s in src], distance=dist, duration_ms=ms, speed=dist*1000/ms)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("checkout", type=Path)
    parser.add_argument("original_main", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    base = args.checkout / "docs/optimization/evidence/native-actor-runtime"
    traces = {n: extract_trace(base / f"stage-1/stock-{n}-pose.jsonl.gz") for n in ("pipe", "wire", "foley")}
    joint = base / "stage-4/presentation/retail-joints"
    comparison = joint / "comparison.json"
    movement = joint / "foley-movement.log"
    script_window = joint / "foley-script-window.json"
    cases = [c for c in json.loads(comparison.read_text())["cases"] if c["actor"]=="Foley"]
    cases.sort(key=lambda c:c["retail"]["render_ms"])
    assert len(cases)==3
    rows = [[int(t), float(d)] for t,d in re.findall(
        r"tick=(\d+).*assignment=2 moving=1 blocked=0 arrived=0 active=1 .*distance=([\d.]+)",movement.read_text())]
    assert len(rows)==11
    speeds = [(y-x)*1000/(b-a) for (a,x),(b,y) in zip(rows,rows[1:])]
    with zipfile.ZipFile(args.original_main/"pak0.pk3") as package:
        clips = {name:clip_root(package,name) for name in ("unarmed_run_officer","leaderwalk_cocky_idle")}
    assert [[x["plateau_50ms"] for x in tr["segments"]] for tr in traces.values()]==[[5],[5,10],[10]]
    last = traces["foley"]["segments"][0]
    assert last["final_500ms"]["sampled_endpoints"]==11 and last["final_500ms"]["max_xy_residual"]<.01
    assert sum(o["readable"] for o in traces["wire"]["segments"][0]["client_samples"].values())==0
    result = dict(traces=traces, clips=clips, renderer=dict(retail=render_segment(cases,"retail","display_origin"),
                 port=render_segment(cases,"accepted_candidate","origin"),
                 paired_distance=[c["accepted_errors"]["world_distance"] for c in cases]),
                 port=dict(distance_samples=rows,speed_min=min(speeds),speed_max=max(speeds)),
                 archive_sha256={p.name:digest(p.read_bytes()) for p in (movement,script_window,comparison)})
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n", encoding="utf-8")
    print("Verified 3 captures, 4 movement segments, 2 stock roots, 3 position matches and 11 port sender samples.")


if __name__ == "__main__":
    main()
