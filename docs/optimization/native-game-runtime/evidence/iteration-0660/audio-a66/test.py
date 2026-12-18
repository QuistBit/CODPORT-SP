"""Boundary checks and checksum-correct counterexamples. No game execution."""
from pathlib import Path
import itertools
import runpy
import sys

a = runpy.run_path(str(Path(__file__).with_name('audit.py')))
check, parse, invariant = (a[k] for k in ('receipt', 'receipts', 'invariant'))
eps, tiny, f, bits = (a[k] for k in ('EPS', 'TINY', 'f', 'bits'))
one = bits(1.)
assert not invariant(0, one)
assert not invariant(tiny-1, 0)
assert not invariant(tiny, eps-1)
assert invariant(tiny, eps) and invariant(one, 0) and invariant(0, 0)
assert bits(f(eps)**2) == tiny
rows = parse(Path(sys.argv[1]).read_bytes())
bad = 0
for index, value in ((55, 0), (63, 0), (67, 0), (71, 0), (76, 1),
                     (25, one), (20, 284), (31, 2), (33, 0)):
    row = list(rows[0])
    assert row[index] != value
    row[index] = value
    h = 2166136261
    for v in row[:-1]:
        h = ((h ^ v) * 16777619) & 0xffffffff
    row[-1] = h
    try:
        check(tuple(row), 1)
    except AssertionError:
        bad += 1
    else:
        raise RuntimeError(index)

# Every common row is either dormant, fading or positively targeted.
# Include the forbidden case separately to verify the discriminator.
active = invalid = 0
for chain in itertools.product(((0, 0), (one, 0), (tiny, eps), (0, one)), repeat=4):
    allowed = all(invariant(*p) for p in chain)
    raised = tuple((c, g) if g else ((one if k == 3 else c or eps), one)
                   for k, (c, g) in enumerate(chain))
    assert bool(all(c for c, g in raised)) == allowed
    active += int(allowed)
    invalid += int(not allowed)
print('malformed rejected', bad, 'valid patterns', active, 'invalid patterns', invalid)
