"""A46 accounting. A38 and A40/42/43 acceptance remain mandatory for a paired verdict."""
import json
import re
import sys
from pathlib import Path

if not __debug__:
    raise RuntimeError("assertions required")

FIELDS = "transactions calls requested_bytes allocations input_bytes goal_ok sync inner_ok output_bytes no_calls all_three".split()
LANES = ["aim", "frame", "update", "set_only", "initial_map"]
SLOTS = [141, 220, 221, 222, 223, 224, 225, 0]
MASK = 0xffffffff


def mix(h, *values):
    for v in values:
        assert 0 <= v < 1 << 64
        for word in (v & MASK, v >> 32):
            h = ((h ^ word) * 16777619) & MASK
    return h


def validate(key, v, unit):
    count, calls, requested, alloc, read, goal, sync, done, write, none, full = v
    assert 0 < count and none+full <= count
    assert requested % 66496 == 0
    assert sync <= goal == done <= alloc <= requested//66496 <= calls
    assert read == alloc*unit and write == done*unit
    assert count-none+2*full <= calls <= 3*(count-none)
    assert 3*full <= done <= 3*full+2*(count-none-full)
    assert calls-done <= count-none-full
    if key//16 >= 3:
        assert none == count
    elif key & 1:
        assert full == count


def records(lines):
    last = None
    opened = False
    closed = False
    groups = {}
    seen = {}
    for number, line in enumerate(lines, 1):
        if b"[A46" not in line:
            continue
        assert not closed and (last is None or number == last+1)
        assert len(line) < 1024 and line.count(b"[A46") == 1
        last = number
        match = re.fullmatch(rb"[^\r\n]*?\[A46\] ([BRE])((?: (?:0|[1-9][0-9]{0,19})){1,13})\r?\n", line)
        assert match
        v = list(map(int, match[2].split()))
        assert max(v) < 1 << 64
        if not opened:
            assert match[1] == b"B"
            hi, lo, variant = v
            assert hi <= MASK and lo <= MASK and (hi or lo) and variant in (0, 1)
            h = mix(2166136261, (hi << 32) + lo, variant)
            opened = True
        elif match[1] == b"R":
            key, gen, *values = v
            assert max(groups, default=-1) < key < 80 and gen <= MASK
            s = SLOTS[(key//2) % 8]
            assert bool(gen) == bool(s) and seen.setdefault(s, gen) == gen
            validate(key, values, (66496, 32)[variant])
            h = mix(h, *v)
            groups[key] = values
        else:
            assert match[1] == b"E"
            n, bad, depth, entered, exited, inner, order, digest = v
            assert not bad and not depth and n == len(groups)
            assert entered == exited == sum(x[0] for x in groups.values())
            assert inner == sum(x[1] for x in groups.values())
            assert order <= MASK and digest == mix(h, order)
            closed = True
    assert closed
    return [hi, lo], variant, groups, seen, order


def verify(lines, d):
    epoch, variant, groups, seen, order = records(lines)
    game = d["measurements"]["game"]
    assert d["accepted"] and d["A32_accepted"] and game["epoch"] == epoch and not game["outside"]
    assert set(game["owners"]) == {str(s) for s in SLOTS[:7]}
    for i, s in enumerate(SLOTS[:7]):
        if s in seen:
            assert game["owners"][str(s)] == seen[s]
        success = [groups.get(16*lane+2*i+1, [0])[0] for lane in range(5)]
        own = [w["owners"].get(str(s), [0]*32) for w in game["windows"]]
        assert sum(r[16] for r in own) == success[1]+success[2]+success[4]
        assert sum(r[15] for r in own) == success[2]+success[3]+success[4]
        assert sum(r[14] for r in own) >= success[1]
    result = {}
    for key, values in groups.items():
        name = f"{LANES[key//16]}/{SLOTS[(key//2)%8] or 'other'}/{'pass' if key&1 else 'fail'}"
        row = dict(zip(FIELDS, values))
        row["allocation_failures"] = row["requested_bytes"]//66496-row["allocations"]
        row["invalid"] = row["calls"]-row["requested_bytes"]//66496
        row["goal_failed"] = row["allocations"]-row["goal_ok"]
        row["no_sync"] = row["goal_ok"]-row["sync"]
        result[name] = row
    return dict(interval=d["interval_sha256"], epoch=epoch, variant=variant, generations=seen,
                order=order, groups=result, transferred=sum(v[4]+v[8] for v in groups.values()))


def accepted(stream, d):
    import hashlib
    digest = hashlib.sha256()
    def selected():
        previous = b""
        for i, b in enumerate(stream, 1):
            if i < d["course"]["first"]:
                continue
            if i > d["course"]["last"]:
                break
            digest.update(b)
            if b"[A46] B" in b:
                assert b"[A27] E " in previous
            previous = b
            yield b
    result = verify(selected(), d)
    assert digest.hexdigest() == d["interval_sha256"]
    return result


def compare(left, right):
    assert (left["variant"], right["variant"]) == (0, 1)
    assert left["groups"] and left["transferred"] > 0
    for field in ("epoch", "generations", "order"):
        assert left[field] == right[field]
    assert left["groups"].keys() == right["groups"].keys()
    for name, old in left["groups"].items():
        new = right["groups"][name]
        for field in old:
            assert old[field] == new[field] * (2078 if field in ("input_bytes", "output_bytes") else 1)
    assert left["transferred"] == 2078*right["transferred"]
    return dict(same_counters_and_order_digest=True, logical_difference=left["transferred"]-right["transferred"])


if __name__ == "__main__":
    left, right = [json.loads(Path(p).read_bytes())["A46"] for p in sys.argv[1:]]
    print(json.dumps(compare(left, right)))
