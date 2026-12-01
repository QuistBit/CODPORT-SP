"""Replay phase captures and account for the longest B01 interval using its V3 clock."""
import argparse
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tools/tests/actor_owner_observer"))
from client_frame_trace import analyze, dist, join
from silent_frames import decode
from slice_intervals import parse, union

ROUTES = HERE.parent / "routes"
SCENES = ("still", "turn", "walk", "walk_turn", "actors_view", "actors_away", "ladder_watch")


def pairs(folder):
    return [(f, f.with_name(f.name.replace("-engine.", "-cgame.")))
            for f in sorted(folder.glob("*-engine.csv.gz"))]


def archive_window(label):
    folder = ROUTES / label
    markers = json.loads((folder / "markers.json").read_bytes())
    result = {}
    for (early, current), (late, _) in zip(markers, markers[1:]):
        if current not in SCENES:
            continue
        matches = []
        for engine, cgame in pairs(folder):
            info, rows = join(engine, cgame)
            def belongs(row):
                return early * info["frequency"] <= (info["start"] + int(row["swap_exit"])) * 10**9 < late * info["frequency"]
            if sum(belongs(row) for row, _ in rows) >= 2:
                matches.append(analyze(engine, cgame, 60, (early, late)))
        if len(matches) != 1:
            raise ValueError(f"Expected one matching trace pair for {label}/{current}")
        result[current], = matches
    return result


def peak(outputs, raw):
    names = [(name, rows["slowest"][0]) for name, rows in outputs["b01-60"].items()]
    name, worst = max(names, key=lambda entry: entry[1]["swap_interval_ms"])
    frame = worst["frame"]
    for engine, cgame in pairs(ROUTES / "b01-60"):
        info, rows = join(engine, cgame)
        for (a, _), (b, _) in zip(rows, rows[1:]):
            if int(b["frame"]) == frame and int(a["frame"]) + 1 == frame:
                lo, hi = (info["start"] + int(row["swap_exit"]) for row in (a, b))
                break
        else:
            continue
        break
    else:
        raise ValueError("Longest interval lacks the previous present")
    version, hz, _, sections, swaps, *_ = parse(raw)
    assert version == 3 and hz == info["frequency"]
    # The R241 tests bracket the same API as V3 with separate instructions.
    for boundary in (lo, hi):
        assert min(abs(t - boundary) for t in swaps) < hz / 10000
    def time_in(*scopes):
        intervals = union([(max(a, lo), min(b, hi)) for scope in scopes for a, b, *_ in sections[scope]
                           if a < hi and lo < b])
        return sum(b - a for a, b in intervals) * 1000 / hz
    return {"scene": name, "frame": frame, "qpc": [lo, hi], "elapsed_ms": (hi - lo) * 1000 / hz,
            "server_and_packets_ms": time_in("frame", "barrier", "client_slice", "incoming_packet"),
            "game_ms": time_in("game_open", "game_partial", "game_finish"),
            "cap_wait_ms": time_in("cap_wait"), "draw_pace_wrapper_ms": time_in("pace"),
            "com_frame_ms": time_in("main")}


def full_route(raw):
    route = decode(raw, include_cadence=True)
    _, hz, _, scopes, swaps, *_ = parse(raw)
    start, end = route["qpc"]
    presents = [t for t in swaps if start <= t <= end]
    pairs = sorted(zip(presents, presents[1:]), key=lambda pair: pair[0] - pair[1])
    intervals = [(b - a) * 1000 / hz for a, b in pairs]

    def timed(names, lo, hi):
        clipped = [(max(a, lo), min(b, hi)) for name in names for a, b, *_ in scopes[name]
                   if a < hi and lo < b]
        return sum(b - a for a, b in union(clipped)) * 1000 / hz

    longest = []
    for lo, hi in pairs[:8]:
        longest.append({
            "qpc": [lo, hi], "elapsed_ms": (hi - lo) * 1000 / hz,
            "server_and_packets_ms": timed(("frame", "barrier", "client_slice", "incoming_packet"), lo, hi),
            "cap_wait_ms": timed(("cap_wait",), lo, hi),
            "draw_pace_wrapper_ms": timed(("pace",), lo, hi)
        })
    keep = ("logical_ms", "tick_service_ms", "exclusive_ms", "main_runs_excluding_frame_cap_ms",
            "renderer_fps", "cadence")
    return {**{k: route[k] for k in keep}, "swap_return_ms": dist(intervals), "longest_swap_intervals": longest}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    outputs = {label: archive_window(label) for label in ("b01-60", "phase-60", "prediction-60")}
    raw = gzip.decompress((HERE / "b01-v3-qpc.bin.gz").read_bytes())
    results = {"longest_b01_r241": peak(outputs, raw), "full_route_b01": full_route(raw),
               "capture_windows": outputs}
    dest = HERE / "observations.json"
    if args.record:
        dest.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf8", newline="\n")
    else:
        assert results == json.loads(dest.read_bytes()), "Trace replay differs"
    print(json.dumps(results["longest_b01_r241"]))
    for label, groups in outputs.items():
        for name, row in groups.items():
            p = row["swap_return_ms"]
            print(label, name, p["n"], f"{row['average_fps']:.2f} FPS", f"P99 {p['p99']:.3f} ms")
