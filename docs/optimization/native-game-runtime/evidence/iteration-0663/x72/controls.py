"""A30 gate controls. Isolated synthetic counters with recomputed checksums."""
from gates import SLOTS, counters, verify, mix


def test(mode=0, outside=0, err=0, gen=1, attempts=1, end=50, tick=20):
    clock = [0]*32
    clock[1:5] = [1000, 1, 1, 1]
    clock[13:15] = [1, end]
    groups = {}
    blocks = [clock]
    for i, slot in enumerate(SLOTS):
        x = [0]*32
        x[0] = x[1] = 2
        x[8] = x[9] = x[10] = x[12] = x[13] = 1
        x[31] = 1
        if not i:
            x[18], x[31], x[12] = mode, gen, attempts
        blocks.append(x)
        groups[(slot, 1, 1000), tick] = [0]*20+[3]
    stream = ["[A30C] B 0 1 1 1"]
    for i, x in enumerate(blocks):
        stream.append(f"[A30C] R {i+1} 0 {i} "+" ".join(f"{n:x}" for n in x))
    checksum = mix(n for i, x in enumerate(blocks) for n in [0, i, *x])
    stream.append(f"[A30C] E 8 {err} {checksum} {outside} 1 0")
    return verify(counters("\n".join(stream).encode()), groups)


assert test()["total"] == 7
for bad in (dict(mode=1), dict(mode=3), dict(mode=5), dict(outside=1), dict(err=1),
            dict(gen=2), dict(attempts=2), dict(end=19)):
    try:
        test(**bad)
    except AssertionError:
        continue
    raise AssertionError(bad)
print("8 gates reject shared, comparison, direct, outside, bad, generation, retries and uncovered frame")
