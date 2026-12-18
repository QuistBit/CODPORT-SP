"""E0660 direct CGAME gate. No executable, module or game access."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"x71"))
from inspect71 import inputs, SLOTS, mix, block, analyze

if not __debug__:
    raise RuntimeError("run without -O")


def counters(raw):
    lines = [b.split(b"[A30C] ")[1].split() for b in raw.splitlines() if b"[A30C] " in b]
    assert 2 < len(lines) <= 192*8+2 and lines[0][:3] == [b"B", b"0", b"1"]
    assert len(lines[0]) == 5 and all(int(t) > 0 for t in lines[0][3:])
    rows = {}
    words = []
    for i, t in enumerate(lines[1:-1], 1):
        assert len(t) == 36 and t[0] == b"R" and int(t[1]) == i
        key = tuple(map(int, t[2:4]))
        assert 0 <= key[0] < 192 and 0 <= key[1] < 8 and key not in rows
        x = [int(v, 16) for v in t[4:]]
        assert all(0 <= v < 2**32 for v in x)
        rows[key] = x
        words.extend([*key, *x])
    count = sum(owner == 0 for n, owner in rows)
    assert list(rows) == sorted(rows) and all(n < count for n, owner in rows)
    assert lines[-1][0] == b"E"
    assert list(map(int, lines[-1][1:])) == [len(rows), 0, mix(words), 0, count, 0]
    return rows


def verify(rows, groups):
    windows = []
    totals = [0]*7
    gen = {}
    for (n, owner), x in rows.items():
        if not owner:
            assert n == len(windows) and x[0] <= x[1] and x[13] <= x[14]
            assert x[2] == x[3] == x[4] > 0
            assert not windows or windows[-1][1] < x[13]
            windows.append(x[13:15])
            continue
        slot = SLOTS[owner-1]
        assert x[31] > 0 and gen.setdefault(slot, x[31]) == x[31]
        assert x[18] == 0, ("shared mode present, stop", slot, n, x[18])
        assert x[8] == x[9] == x[12] == x[13]
        assert x[0] == x[1]+x[2] == x[13]+x[10] and x[2] == x[5] == x[6]
        assert not any(x[14:18])
        totals[owner-1] += x[8]
    covered = set()
    for ((slot, generation, tick), frame), group in groups.items():
        bins = [i for i, (start, end) in enumerate(windows) if start <= frame <= end]
        assert len(bins) == 1 and gen[slot] == generation
        row = rows[bins[0], SLOTS.index(slot)+1]
        assert row[8] and (group[20] == 1 or row[10])
        covered.add((slot, generation, tick))
    assert len(covered) == len(SLOTS)
    return dict(bins=len(windows), owner_bins=len(rows)-len(windows), visits=totals,
                total=sum(totals), mode_sum=0, keys=len(covered), submissions=len(groups))


def audit(data, history):
    groups = inputs(data, SLOTS)
    result = verify(counters(data), groups)
    if history:
        assert b"[X71]" not in data
    else:
        checked = analyze(groups, block(data, b"[X71]", 2, 52, 64))
        assert len(checked) == len(groups)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("log", type=Path)
    p.add_argument("sha256")
    p.add_argument("--history", action="store_true")
    args = p.parse_args()
    assert args.log.stat().st_size <= 16*1024*1024
    raw = args.log.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == args.sha256.lower()
    print(json.dumps(audit(raw, args.history)))
