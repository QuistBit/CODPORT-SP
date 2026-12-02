"""Report tail percentiles, low FPS and budget misses from the archived WGL returns."""
import gzip
import json
import math
from pathlib import Path
from statistics import fmean

from analyse import HEADER, RECORD, gzrows, load

HERE = Path(__file__).resolve().parent


def timings(timestamps, hz, window, cap):
    start, end = window
    stamps = [t for t in timestamps if start <= t <= end]
    intervals = sorted(b - a for a, b in zip(stamps, stamps[1:]))
    n = len(intervals)
    if not n or intervals[0] <= 0:
        raise ValueError(f"Empty or ambiguous WGL stream in {window}")
    quantile = lambda q: intervals[math.ceil(q * n) - 1] * 1000 / hz
    low = lambda fraction: hz / fmean(intervals[-math.ceil(fraction * n):])
    return {"intervals": n, "returns_per_s": hz / fmean(intervals), "p50_ms": quantile(.5),
            "p95_ms": quantile(.95), "p99_ms": quantile(.99), "p999_ms": quantile(.999),
            "max_ms": intervals[-1] * 1000 / hz, "one_percent_low_fps": low(.01),
            "point_one_percent_low_fps": low(.001), "over_requested_period": sum(i * cap > hz for i in intervals) if cap else None,
            "over_two_60hz_periods": sum(i * 30 > hz for i in intervals), "over_50_ms": sum(i * 20 > hz for i in intervals)}


def one(folder):
    result = load(folder / "result.json")
    raw = gzip.decompress((folder / "timestamps.bin.gz").read_bytes())
    version, count, _, stride, hz = HEADER.unpack_from(raw)
    assert version == 3 and stride == RECORD.size and len(raw) == HEADER.size + count * stride
    records = list(RECORD.iter_unpack(raw[HEADER.size:]))
    swaps = sorted(t for t, _, tag, _ in records if tag == 1)
    if result["mode"]["mode"] == "full":
        markers = dict((name, t) for t, name in gzrows(folder, "runtime-markers"))
        m1 = result["to_M1"]
        victory = markers["normal Training victory UI"] * hz / 1e9
        out = {"M1": timings(swaps, hz, m1["qpc"], 60),
               "victory": timings(swaps, hz, (m1["qpc"][0], victory), 60)}
        assert out["M1"]["intervals"] == m1["renderer_frame_ms"]["n"]
        assert out["victory"]["intervals"] == result["to_victory_ui"]["wgl_return_interval_ms"]["n"]
        return out
    markers = dict((name, t) for t, name in gzrows(folder, "runtime-markers"))
    out = {}
    for setting, value in result["conditions"].items():
        cap, _ = map(int, setting.split())
        row = {}
        for phase in ("hold", "turn"):
            a, b = [markers[key + " " + setting] * hz / 1e9 for key in (phase, phase + "_end")]
            window = timings(swaps, hz, (a, b), cap)
            assert window["intervals"] == value["phases"][phase]["wgl_return_interval_ms"]["n"]
            row[phase] = window
        out[setting] = row
    return out


def report():
    return {group: {folder.name: one(folder) for folder in sorted((HERE / group).iterdir()) if folder.is_dir()}
            for group in ("quiet", "matrix")}


if __name__ == "__main__":
    import sys
    data = report()
    evidence = HERE / "tail-and-low.json"
    if sys.argv[1:] == ["--record"]:
        evidence.write_text(json.dumps(data, indent=2) + "\n", encoding="utf8", newline="\n")
    elif sys.argv[1:] or data != load(evidence):
        raise SystemExit("WGL tail statistics differ")
    print(f'{len(data["quiet"])} full routes and {len(data["matrix"])} matrix processes verified for P99.9 and low FPS')
