"""A38 server phase and A28 presentation join. Optional X71 measurements."""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"x72"))
from gates import analyze, block, counters, inputs, SLOTS, verify
from inspect71 import capture, number

if not __debug__:
    raise RuntimeError("run without -O")


def word(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]


def infer(start, end, bits):
    # Enumerate the actual integer domain instead of rounding back an arbitrary float.
    assert 0 < end-start <= 1000 and 0 < number(bits) <= 1
    options = [t for t in range(start, end) if word((t-start)/(end-start)) == bits]
    assert len(options) == 1, ("fraction has no unique clock", start, end, bits)
    return options[0]


def phases(samples, start, count):
    assert [t for t, p in samples] == list(range(start, start+50*count, 50)), "gap or extra key"
    assert 0 < samples[0][1] and samples[-1][1] == 1
    assert all(p < q for (t, p), (u, q) in zip(samples, samples[1:])), "phase reset or hold"


def tracks(server, client, key):
    who, generation, pivot = key
    gaps = {}
    for ordinal, start, count in [(229, pivot-1450, 30), (273, pivot, 17)]:
        path = []
        missed = []
        for k, row in server.items():
            if k[:2] != key[:2]:
                continue
            assert row[6] == 1 and row[3] == server[key][3]
            indices = [i for i in range(60) if row[127+i] == word(ordinal)]
            if not indices:
                continue
            assert len(indices) == 1 and row[4] & (1 if ordinal == 229 else 8)
            i = indices[0]
            assert number(row[7+i]) > 0
            path.append((k[2], number(row[67+i])))
            if k in client:
                assert client[k][:5] == row[:5] and client[k][7:187] == row[7:187]
            else:
                missed.append(k[2])
        phases(path, start, count)
        gaps[ordinal] = missed
    return gaps


def measured(x):
    now, frame, raw, start, snap, other, next_snap, role = x[3:11]
    assert now >= start == snap and 0 < frame
    if x[15]:
        assert 0 < next_snap-snap <= 1000 and now < next_snap
        assert raw == word((now-snap)/(next_snap-snap)), "wrong render fraction"
    else:
        assert not next_snap and not raw
    assert (role == 1 and not other) or (role in (2, 3) and other == next_snap > snap)
    return ((x[0], x[1], other if role == 3 else start), frame)


def timeline(groups, windows, observed):
    shared_time = {}
    times = {}
    for (key, frame), r in groups.items():
        lo, hi = [(x[0], x[1]) for (n, o), x in windows.items()
                  if not o and x[13] <= frame <= x[14]][0]
        role = r[20]
        left, right = (r[21], key[2]) if role == 3 else (key[2], r[21])
        lo = max(lo, left)
        if right:
            hi = min(hi, right-1)
        if (key, frame) in observed:
            now = observed[key, frame][3]
        elif role != 1 and frame in (r[23], r[24]):
            now = infer(left, right, r[25] if frame == r[23] else r[26])
        else:
            now = None
        if now is not None:
            assert lo <= now <= hi
            assert shared_time.setdefault(frame, now) == now, "conflicting frame times"
            lo = hi = now
        times[key, frame] = dict(frame=frame, role=role, pair=[left, right], ms=now,
                                 bounds=[lo, hi], config=r[3])
    prior = 0
    for frame, now in sorted(shared_time.items()):
        assert now >= prior, ("render clock reversal", frame)
        prior = now
    for (key, frame), row in times.items():
        if row["ms"] is None:
            lo, hi = row["bounds"]
            lo = max([lo]+[t for f, t in shared_time.items() if f <= frame])
            hi = min([hi]+[t for f, t in shared_time.items() if f >= frame])
            assert lo <= hi
            row["bounds"] = [lo, hi]
    return times


def audit(data, history):
    groups = inputs(data, SLOTS)
    windows = counters(data)
    verify(windows, groups)
    server, client = capture(data, b"[A38S]"), capture(data, b"[A38C]")
    observed = {}
    if history:
        assert b"[X71]" not in data
    else:
        from continuity import compare, residual
        rows = block(data, b"[X71]", 2, 52, 64)
        analyze(groups, rows)
        observed = {measured(x): x for x in rows}
        assert len(observed) == len(rows) and observed.keys() == groups.keys()
    times = timeline(groups, windows, observed)
    for key in sorted({k for k, frame in groups}):
        entries = []
        previous = None
        for k, frame in sorted(times):
            if k != key:
                continue
            item = times[k, frame]
            sample = observed.get((k, frame))
            if sample:
                item["residual"] = residual(sample)
                if previous:
                    item["motion"] = compare(previous, sample)
                previous = sample
            entries.append(item)
        assert all(a["frame"]+1 == b["frame"] for a, b in zip(entries, entries[1:])), "frame gap"
        assert [x["role"] for x in entries] == sorted((x["role"] for x in entries),
                                                       key=[3, 1, 2].index), "role reversal"
        yield dict(key=key, client_missing=tracks(server, client, key), samples=entries)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("log", type=Path)
    p.add_argument("sha256")
    p.add_argument("--history", action="store_true")
    args = p.parse_args()
    assert args.log.stat().st_size <= 16*1024*1024
    raw = args.log.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == args.sha256.lower()
    rows = list(audit(raw, args.history))
    for row in rows:
        print(json.dumps(row, separators=(",", ":"), allow_nan=False))
