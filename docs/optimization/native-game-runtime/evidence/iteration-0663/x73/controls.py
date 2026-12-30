"""Synthetic full-width A38, A28, A30 and X71 text in memory."""
from clock73 import SLOTS, audit, infer, measured, word
from inspect71 import mix
from continuity import compare, residual


def emit(tag, rows):
    lines = [f"[{tag}] B 0 1"]
    for i, row in enumerate(rows, 1):
        if tag.startswith("A38"):
            parts = [row[:7]+row[7+p*48:55+p*48] for p in range(4)]
        elif tag == "X71":
            parts = [row[:52], row[52:]]
        else:
            parts = [row]
        for j, part in enumerate(parts):
            head = f"[{tag}] R {i} " + (f"{j} " if len(parts) > 1 else "")
            lines.append(head+" ".join(f"{n:x}" for n in part))
    lines.append(f"[{tag}] E 0 1 {len(rows)} 0 {mix(n for r in rows for n in r)}")
    return lines


def window():
    bins = [[0]*32 for i in range(8)]
    bins[0][0:5] = [1460, 1530, 4, 4, 4]
    bins[0][13:15] = [41, 44]
    for x in bins[1:]:
        x[0] = x[1] = 8
        x[8] = x[9] = x[10] = x[12] = x[13] = 4
        x[31] = 1
    lines = ["[A30C] B 0 1 1 1"]
    for i, x in enumerate(bins):
        lines.append(f"[A30C] R {i+1} 0 {i} "+" ".join(f"{v:x}" for v in x))
    checksum = mix(v for i, x in enumerate(bins) for v in [0, i, *x])
    return lines+[f"[A30C] E 8 0 {checksum} 0 1 0"]


def pose(n):
    q = [0, 0, 0, word(1)]
    p = [[0, 0, word(n)], [0]*3, [0]*3]
    return [mix(q*3+sum(p, []))]+[0]*6+sum((q+t for t in p), [])


def scene(fault=None):
    server, client, groups, rows = [], [], [], []
    for slot in SLOTS:
        refs = {}
        for step in range(46):
            if fault == "gap" and step == 32:
                continue
            t = (step+1)*50
            w = [0]*190
            mask = 0
            active = []
            if step <= 29:
                active.append((229, (step+1)/30))
                mask |= 1
            if step >= 29:
                phase = (step-28)/17
                if step == 35 and fault == "reset":
                    phase = 1/17
                active.append((273, phase))
                mask |= 8
            for i, (n, phase) in enumerate(active):
                w[i], w[60+i], w[120+i] = word(1), word(phase), word(n)
            w[180] = word(len(active))
            entry = [slot, 1, t, 14, mask, mix(w), 1]+w
            server.append(entry)
            if t in (1450, 1500, 1550):
                refs[t] = entry[:6]
                client.append(entry[:6]+[{1450: 2, 1500: 4, 1550: 2}[t]]+w)
        for i, (start, now, role, z) in enumerate([(1450, 1460, 3, 1), (1450, 1480, 3, 3),
                                                   (1500, 1510, 2, 6), (1500, 1530, 2, 8)]):
            frame = 41+i
            frac = word((now-start)/50)
            first = pose((start-1450)/10)
            other = pose((start-1400)/10)
            result = pose(z)
            if i == 2 and fault == "change":
                first = pose(7)
            if i == 3 and fault == "skip":
                continue
            if i == 1 and fault == "rollback":
                now = 1455
            if i == 1 and fault == "time":
                now += 1
            x = [slot, 1, 14, now, frame, frac, start, start, start+50, start+50,
                 role, 3, 0, 1, 2, 1, 1, frac, 17, 29]+first+other+result
            rows.append(x)
            for tick, peer, mode in [(start, start+50, 2), (start+50, start, 3)]:
                groups.append(refs[tick]+[0]*14+[mode, peer, tick, frame, frame, frac,
                                                 frac, result[0], result[0], 1, 0, 0, 0, 0])
    # A28Push folds consecutive frames of an unchanged publication, peer and role.
    packed = {}
    for g in sorted(groups, key=lambda a: a[23]):
        key = tuple(g[:23])
        if key in packed:
            prev = packed[key]
            assert prev[24]+1 == g[23]
            prev[30] += int(prev[26] != g[25])
            prev[33] += int(prev[26] == g[25] and prev[28] == g[27])
            prev[24], prev[26], prev[28], prev[29] = g[23], g[25], g[27], prev[29]+1
        else:
            packed[key] = g
    rows.sort(key=lambda x: x[4])
    lines = (emit("A38S", server)+emit("A38C", client)+emit("A28C", packed.values())+
             window()+emit("X71", rows))
    return "\n".join(lines).encode(), rows


def fail(fn):
    try:
        fn()
    except AssertionError:
        return
    raise AssertionError("incorrectly accepted")


raw, frames = scene()
report = list(audit(raw, False))
frames = [r for r in frames if r[0] == 141]
assert len(report) == 7
for case in report:
    steps = case["samples"]
    assert [s["motion"]["kind"] for s in steps[1:]] == ["resample", "advance", "resample"]
    assert steps[2]["motion"]["displacement"][0] == [3, 0]
    assert all(s["residual"][0][0] < 1e-6 for s in steps)
for fault in ("reset", "gap", "change", "skip", "rollback", "time"):
    fail(lambda: list(audit(scene(fault)[0], False)))
same = frames[0][:]
same[4] += 1
assert compare(frames[0], same)["kind"] == "repeat"
same[89] = word(17)
assert residual(same)[0][0] > 15
fail(lambda: compare(frames[0], same))
fail(lambda: infer(100, 150, word(.333)))
fail(lambda: compare(frames[0], frames[2]))
single = frames[2][:]
single[8] = single[9] = single[5] = single[15] = single[17] = 0
single[10] = 1
single[48:76] = [0]*28
single[76:] = single[20:48]
measured(single)
assert compare(frames[1], single)["kind"] == "single_boundary"
print("7 owners, 28 samples, same pair, repeat, advance, single boundary, 9 rejections")
