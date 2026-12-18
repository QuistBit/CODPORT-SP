"""Postprocess measured q/p only. No animation sampling."""
import math
from inspect71 import delta, joints, number


def parts(row):
    return {t: pose for t, pose in ((row[6], row[20:48]), (row[8], row[48:76])) if t}


def compare(a, b):
    assert a[:3] == b[:3] and a[11:15] == b[11:15] and a[18:20] == b[18:20]
    assert b[4] == a[4]+1, "frame gap"
    assert b[3] >= a[3] and b[6] >= a[6], "render or snapshot rollback"
    left, right = parts(a), parts(b)
    pivot = a[8] if a[10] == 3 else a[6]
    assert pivot == (b[8] if b[10] == 3 else b[6])
    assert left[pivot] == right[pivot], "changed joint endpoint"
    same = left.keys() == right.keys()
    if same:
        assert left == right, "changed input on repeated pair"
        assert b[17] >= a[17], "fraction reversal"
        kind = "resample" if b[17] != a[17] else "repeat"
        if kind == "repeat":
            assert a[76:] == b[76:], "same input and fraction changed output"
    elif len(left) == 1 or len(right) == 1:
        kind = "single_boundary"
    elif a[8] == b[6]:
        kind = "advance"
    else:
        kind = "peer_replaced"
    motion = delta(a[76:], b[76:])
    elapsed = b[3]-a[3]
    speed = [1000*p/elapsed for p, q in motion] if elapsed else None
    return dict(kind=kind, elapsed_ms=elapsed, displacement=motion,
                position_per_second=speed, shared_tick=pivot,
                previous_to_shared=delta(a[76:], left[pivot]),
                shared_to_current=delta(right[pivot], b[76:]),
                skipped_endpoint=any(x[8] and x[8]-x[6] > 50 for x in (a, b)))


def residual(x):
    first, end, result = x[20:48], x[48:76], x[76:]
    if not x[8]:
        assert first == result
        return None
    f = number(x[17])
    assert 0 < f <= 1
    out = []
    for (q, p), (s, r), (v, t) in zip(joints(first), joints(end), joints(result)):
        # Evaluate the affine position identity in double precision for reporting.
        err = math.dist([a+f*(b-a) for a, b in zip(p, r)], t)
        # Report chord residual using the short quaternion arc. Near a zero dot,
        # float accumulation may resolve the sign differently. Do not rank that case.
        dot = sum(a*b for a, b in zip(q, s))
        quat_err = None
        if abs(dot) > 1e-6:
            u = [a+f*((b if dot > 0 else -b)-a) for a, b in zip(q, s)]
            length = math.hypot(*u)
            u = [z/length for z in u]
            quat_err = min(math.dist(u, v), math.dist(u, [-z for z in v]))
        out.append([err, quat_err])
    return out
