"""Training, epoch (0,1). Require complete X71 unless explicitly checking history."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"x70"))
from join import capture, mix, number, SLOTS

if not __debug__:
    raise RuntimeError("run without -O")


def block(data, tag, parts, width, cap):
    lines = [line.split(tag)[1].split() for line in data.splitlines() if tag in line]
    assert 2 < len(lines) <= cap*parts+2 and (len(lines)-2) % parts == 0
    assert lines[0] == [b"B", b"0", b"1"]
    rows = []
    for i, t in enumerate(lines[1:-1]):
        head = 2 if parts == 1 else 3
        assert t[0] == b"R" and int(t[1]) == i//parts+1
        assert parts == 1 or int(t[2]) == i % parts
        assert len(t) == head+width and all(re.fullmatch(rb"[0-9a-f]{1,8}", x) for x in t[head:])
        if not i % parts:
            rows.append([])
        rows[-1].extend(int(x, 16) for x in t[head:])
    assert lines[-1][0] == b"E"
    assert list(map(int, lines[-1][1:])) == [0, 1, len(rows), 0, mix(x for r in rows for x in r)]
    return rows


def overlap(row):
    return row[4] & 9 == 9


def inputs(data, slots):
    server = capture(data, b"[A38S]")
    client = capture(data, b"[A38C]")
    a28 = block(data, b"[A28C]", 1, 34, 32768)
    keys = [k for k, row in server.items() if overlap(row)]
    assert sorted(k[0] for k in keys) == slots
    for key in keys:
        sr = server[key]
        active = {int(number(sr[127+i])): i for i in range(60)}
        assert sr[6] == 1 and sr[67+active[229]] == 0x3f800000 and 0 < number(sr[67+active[273]]) < 1
        assert key in client and overlap(client[key])
    groups = {}
    for r in a28:
        k = tuple(r[:3])
        assert r[:6] == client[k][:6]
        if not overlap(r):
            continue
        assert k in keys and r[20] in (1, 2, 3) and r[22] == k[2]
        assert r[29] == r[24]-r[23]+1 and 0 < r[29] <= 64
        for frame in range(r[23], r[24]+1):
            ident = k, frame
            assert ident not in groups
            groups[ident] = r
        if r[20] == 1:
            assert r[21] == r[25] == r[26] == 0
        else:
            peer, = [v for v in a28 if v[:2] == r[:2] and v[2] == r[21] and
                     v[20] == 5-r[20] and v[21] == r[2] and v[23:25] == r[23:25]]
            assert peer[22] == peer[2] and peer[25:30] == r[25:30]
            assert peer[3] == r[3] and (peer[2] > r[2]) == (r[20] == 2)
        for t in (r[2], r[21]) if r[20] != 1 else (r[2],):
            p = k[:2]+(t,)
            before, after = server[p], client[p]
            assert before[:5] == after[:5]
            assert all(x == y or (i, x, y) == (186, 0x80000000, 0)
                       for i, (x, y) in enumerate(zip(before[7:], after[7:])))
    for k in keys:
        assert sum(key == k for key, frame in groups) == client[k][6]
    return groups


def joints(p):
    assert len(p) == 28 and all(math.isfinite(number(v)) for v in p[1:])
    out = []
    for i in (7, 14, 21):
        quat = list(map(number, p[i:i+4]))
        assert abs(sum(v*v for v in quat)-1) < 0.0001
        out.append((quat, list(map(number, p[i+4:i+7]))))
    return out


def delta(a, b):
    # q and -q represent the same orientation. Compare actual stored model-space data.
    return [[math.dist(p, t), min(math.dist(q, r), math.dist(q, [-v for v in r]))]
            for (q, p), (r, t) in zip(joints(a), joints(b))]


def analyze(groups, rows):
    assert len(rows) == len(groups) <= 64
    seen, previous, immutable, pending = set(), {}, {}, {}
    result = []
    for x in rows:
        role = x[10]
        assert role in (1, 2, 3) and x[19] == 29 and x[15] <= 1 and x[16] <= 1
        assert 3 <= x[11] <= 256 and len(set(x[12:15])) == 3 and max(x[12:15]) < x[11]
        assert 0 < x[6] and math.isfinite(number(x[5])) and x[6] == x[7] and (x[15] or not x[9])
        k = (x[0], x[1], x[8] if role == 3 else x[6])
        ident = k, x[4]
        assert ident in groups and ident not in seen
        seen.add(ident)
        r = groups[ident]
        assert r[3] == x[2] and r[20] == role
        first, second, final = x[20:48], x[48:76], x[76:]
        if role == 1:
            assert x[8] == x[17] == 0 and not any(second) and first == final
        else:
            assert x[15] == x[16] == 1 and x[8] == x[9] > x[6]
            assert r[21] == (x[6] if role == 3 else x[8])
            assert x[17] == x[5] and 0 < number(x[5]) <= 1
        for tick, sample in [(x[6], first), (x[8], second)]:
            if tick:
                joints(sample)
                identity = k[:2]+(tick, x[2])
                payload = x[11:15]+[x[18]]+sample
                assert immutable.setdefault(identity, payload) == payload, ("endpoint changed", identity, x[4])
        seq = pending.setdefault((k, r[23]), [])
        seq.append((x[17], final[0]))
        if len(seq) == r[29]:
            assert seq[0] == (r[25], r[27]) and seq[-1] == (r[26], r[28])
            assert sum(a[0] != b[0] for a, b in zip(seq, seq[1:])) == r[30]
            assert sum(a == b for a, b in zip(seq, seq[1:])) == r[33]
        prev = previous.get(k)
        assert not prev or (x[4] > prev[4] and x[3] >= prev[3])
        result.append(dict(publication=k, role=role, frame=x[4], render_ms=x[3],
                           current=x[6], next_used=x[8], has_next=x[15], next_snap=x[9], interpolate=x[16],
                           raw=number(x[5]), applied=number(x[17]), indices=x[12:15],
                           current_to_final=delta(first, final),
                           endpoints=delta(first, second) if role != 1 else None,
                           target_to_final=delta(second if role == 3 else first, final),
                           next_to_final=delta(second, final) if role != 1 else None,
                           repeated=prev is not None, previous_to_final=delta(prev[76:], final) if prev else None,
                           final_hash=final[0], origin=list(map(number, final[1:4])),
                           angles=list(map(number, final[4:7]))))
        previous[k] = x
    assert len(seen) == len(groups)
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
    groups = inputs(raw, SLOTS)
    if args.history:
        assert b"[X71]" not in raw
        print("historical only", len(groups), "submissions", len(set(k for k, f in groups)), "publications")
    else:
        print(json.dumps(analyze(groups, block(raw, b"[X71]", 2, 52, 64)), indent=2))
