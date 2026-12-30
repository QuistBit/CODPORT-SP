"""Independent synthetic endpoints. Nothing is written to a retained log."""
import copy
import struct
from inspect71 import analyze, block, delta, mix


def bits(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]


def pose(z, sign=1):
    q = [0, 0, 0, bits(sign)]
    bones = [q+[0, 0, bits(z)], q+[0, 0, 0], q+[0, 0, 0]]
    digest = mix(q*3+[bits0 for joint in bones for bits0 in joint[4:]])
    return [digest]+[0]*6+sum(bones, [])


def submit(role, frame, current, other, final):
    pair = role != 1
    t = 150 if role == 3 else 200
    applied = bits(.5) if pair else 0
    return [141, 1, 23, 175+25*(frame-1), frame, applied, t, t, t+50 if pair else 0,
            t+50, role, 3, 0, 1, 2, 1, 1, applied, 5, 29]+current+other+final


def emit(rows, bad=0):
    assert all(len(r) == 104 for r in rows)
    out = ["[X71] B 0 1"]
    for i, row in enumerate(rows, 1):
        for j in range(2):
            out.append(f"[X71] R {i} {j} "+" ".join(f"{n:x}" for n in row[52*j:52*j+52]))
    out.append(f"[X71] E 0 1 {len(rows)} {bad} {mix(n for r in rows for n in r)}")
    assert max(map(len, out)) < 512
    return ("\n".join(out)+"\n").encode()


def read(data):
    return block(data, b"[X71]", 2, 52, 64)


def reject(call):
    try:
        call()
    except AssertionError:
        return
    raise AssertionError("incorrectly accepted")


k = (141, 1, 200)
rows = [submit(3, 1, pose(0), pose(2), pose(1)),
        submit(1, 2, pose(2), [0]*28, pose(2)),
        submit(2, 3, pose(2), pose(2), pose(2))]
groups = {}
for row in rows:
    role, frame = row[10], row[4]
    groups[k, frame] = list(k)+[23, 9]+[0]*15+[role, {1: 0, 2: 250, 3: 150}[role], 200,
                                                   frame, frame, row[17], row[17], row[76], row[76], 1, 0, 0, 0, 0]
report = analyze(groups, read(emit(rows)))
assert report[1]["previous_to_final"][0] == [1, 0]
assert report[2]["repeated"] and report[2]["previous_to_final"] == [[0, 0]]*3
assert delta(pose(2), pose(2, -1)) == [[0, 0]]*3
assert len(read(emit([[0xffffffff]*104]*64))) == 64
bad = [(0, 0, 220), (0, 1, 2), (0, 2, 24), (0, 8, 201), (0, 10, 2),
       (2, 4, 2), (2, 3, 160), (0, 17, 0), (0, 13, 0), (0, 14, 3),
       (0, 5, 0x7fc00000), (1, 48, 1), (2, 20, 32), (0, 76, 11),
       (1, 86, 0), (2, 89, 0x7f800000)]
for i, j, v in bad:
    altered = copy.deepcopy(rows)
    altered[i][j] = v
    reject(lambda: analyze(groups, read(emit(altered))))
reject(lambda: analyze(groups, rows[:-1]))
reject(lambda: read(emit(rows, 1)))
reject(lambda: read(emit([rows[0]]*65)))
reject(lambda: read(emit(rows).replace(b"R 1 1", b"R 2 1")))
reject(lambda: read(emit(rows).replace(b"8d", b"8e", 1)))
reject(lambda: read(emit(rows).split(b"[X71] E")[0]))
print("three roles, signed quaternion equivalence, changed and unchanged positions, full capacity,",
      len(bad)+6, "rejections")
