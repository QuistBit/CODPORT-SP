"""Reproduce the largest pre-M1 server spans and overlapping CPU samples."""
from bisect import bisect_left, bisect_right
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tools/tests/actor_owner_observer"))
from slice_intervals import HEADER, parse


def load(run, name, receipt):
    archive_name = name + ".gz"
    payload = (run / archive_name).read_bytes()
    if sha256(payload).hexdigest() != receipt["archive_sha256"][archive_name]:
        raise ValueError(f"Unexpected input for {run.name}/{archive_name}")
    return gzip.decompress(payload)


def summarise(rows):
    if len(rows) < 2:
        return None
    first, last = rows[0], rows[-1]
    return {
        "samples": len(rows),
        "wall_ms": (last[0] - first[0]) / 1e6,
        "kernel_ms": (last[1] - first[1]) / 1e4,
        "user_ms": (last[2] - first[2]) / 1e4,
        "cycles": last[3] - first[3],
    }


def observations(run):
    receipt = json.loads((run / "receipt.json").read_text(encoding="utf-8"))
    raw = load(run, "timestamps.bin", receipt)
    raw_samples = load(run, "thread-times.jsonl", receipt)
    _, _, _, _, hz = HEADER.unpack_from(raw)
    markers = []
    _, _, _, phases, _, _, _, _, _ = parse(raw, markers)
    if [kind for _, kind in markers] != [1, 2]:
        raise ValueError("Expected one interval from the first training command to the second M1")
    lo, hi = (qpc for qpc, _ in markers)
    samples = [json.loads(row) for row in raw_samples.splitlines()]
    times = [row[0] for row in samples]
    if times != sorted(times):
        raise ValueError("Thread samples are out of order")
    result = {}
    for stage in ("frame", "game_finish", "game_partial", "incoming_packet"):
        span = max((s for s in phases[stage] if lo <= s[0] <= s[1] <= hi),
                   key=lambda s: s[1] - s[0])
        start, finish, first_arg, last_arg, tid = span
        start_ns = start * 1_000_000_000 // hz
        finish_ns = finish * 1_000_000_000 // hz
        left = bisect_right(times, start_ns)
        right = bisect_left(times, finish_ns)
        result[stage] = {
            "wall_ms": (finish - start) * 1000 / hz,
            "qpc": [start, finish],
            "thread": tid,
            "trace_args": [first_arg, last_arg],
            "inside": summarise(samples[left:right]),
            "covering": summarise(samples[max(0, left - 1):right + 1]),
        }
    start, finish = result["frame"]["qpc"]
    result["frame"]["full_calls"] = [
        {"target_ms": target, "wall_ms": (b - a) * 1000 / hz}
        for a, b, target, _, _ in phases["game_finish"]
        if start <= a <= b <= finish
    ]
    return result


def main():
    archive = HERE.parent / "training"
    result = {mode: observations(archive / f"full-{mode}") for mode in ("off", "on")}
    if "--check" in sys.argv:
        if result != json.loads((HERE / "observations.json").read_text(encoding="utf-8")):
            raise SystemExit("Server span comparison diverged")
        print("Verified the archive hashes and the eight largest server spans.")
    else:
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
