"""Verify the frozen GAME inputs and the scope of the dense-row invariant."""
import collections
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
import zipfile

if not __debug__:
    raise RuntimeError("Enable assertions")


def fingerprint(root):
    data = {}
    counts = collections.Counter()
    for sub in ('src/game', 'src/qcommon'):
        for p in (root / sub).rglob('*'):
            if not p.is_file():
                continue
            b = p.read_bytes()
            data[p.relative_to(root).as_posix()] = hashlib.sha256(b).hexdigest()
            for keyword in (b'C1GARecord', b'c1atl14Node_t', b'C1ClockWriteNode(', b'C1ATL14_SetGoal'):
                counts[keyword.decode()] += int(keyword in b)
    digest = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    return len(data), digest, dict(counts)


def catalog(pak):
    with zipfile.ZipFile(pak) as z:
        data = z.read('animtrees/generic_human.atr')
    assert hashlib.sha256(data).hexdigest() == '9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c'
    plain = re.sub(rb'//[^\n]*|/\*.*?\*/', b' ', data, flags=re.S).decode('ascii')
    tokens = iter(re.findall(r'[A-Za-z_][A-Za-z_0-9]*|\S', plain))
    stack, parent, names, flags = [0], [0], [''], set()
    for word in tokens:
        if word == '{':
            stack.append(len(parent)-1)
        elif word == '}':
            stack.pop()
        elif word == ':':
            flags.add(len(parent)-1)
            for attr in tokens:
                if attr == '{':
                    stack.append(len(parent)-1)
                    break
                assert attr in {'complete', 'loopsync', 'nonloopsync'}
        else:
            assert re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*', word)
            names.append(word.lower())
            parent.append(stack[-1])
    assert stack == [0] and len(parent) == 2078
    paths = {282: 281, 284: 283, 281: 254, 283: 254, 255: 254, 254: 5, 5: 4, 4: 0, 0: 0}
    assert all(parent[n] == p and n not in flags for n, p in paths.items())
    assert [parent.count(n) for n in (282, 284, 283, 255, 281)] == [0, 0, 1, 19, 1]
    mg = set()

    def add(name, expected=None):
        assert names.count(name) == 1
        n = names.index(name)
        assert expected is None or parent[n] == expected
        mg.add(n)
        return n

    for role in ('aim', 'fire'):
        stem = 'standmg42gunner_' + role
        root = add(stem)
        for h in ('15up', 'level', '15down'):
            row = add(stem+'_'+h, root)
            for yaw in ('45right', '30right', '15right', 'forward', '15left', '30left', '45left'):
                add(stem+'_'+yaw+'_'+h, row)
    assert len(mg) == 50 and not mg.intersection(paths)
    return len(mg), min(mg), max(mg)


def f(u):
    return struct.unpack('<f', struct.pack('<I', u))[0]


def bits(x):
    return struct.unpack('<I', struct.pack('<f', x))[0]


EPS = 0x3a83126f
TINY = 0x358637be


def invariant(c, g):
    return ((c == 0 or TINY <= c <= 0x3f800000) and
            (g == 0 or EPS <= g <= 0x3f800000) and (not g or c != 0))


def receipt(r, seq):
    h = 2166136261
    for v in r[:-1]:
        h = ((h ^ v) * 16777619) & 0xffffffff
    assert h == r[-1] and r[0] == seq
    assert r[20:25] == (282, 284, 283, 255, 281) and r[31:34] == (3, 2, 1)
    assert r[28:31] == (0x3f800000, 0x3dcccccd, 0x3f800000)
    for k in (35, 55, 75):
        for j in range(k, k+20, 4):
            assert invariant(*r[j:j+2])
    for j in (55, 63, 67, 71):
        assert r[j] and r[j+1]
    assert r[67:75] == r[87:95]
    for i, u in enumerate(r[25:28]):
        assert 0 <= u <= 0x3f800000
        target = 0 if u < EPS else u
        pos = 55 + i * 4
        c = r[pos]
        remaining = bits(f(bits(abs(f(target)-f(c)))) * f(bits(.05)))
        expected = target if remaining < EPS else c or bits(f(target)*f(EPS))
        assert r[pos+20:pos+22] == (expected, target)


def receipts(raw):
    rows = [struct.unpack('>96I', bytes.fromhex(s.decode()))
            for s in re.findall(rb'\[A63\] ([0-9a-f]{768})\r?\n', raw)]
    assert rows and len(rows) == raw.count(b'[A63]')
    for i, r in enumerate(rows, 1):
        receipt(r, i)
    return rows


if __name__ == '__main__':
    root, pak, log = map(Path, sys.argv[1:])
    count, digest, counts = fingerprint(root)
    assert count == 468 and digest == '68af14e32fac351f8705dda33dca53b3c29c94e6978c6c038f582da408199323'
    print('sources', count, digest, counts)
    print('disjoint MG rows, min, max', catalog(pak))
    assert bits(f(EPS)**2) >= TINY and f(TINY) > 2**-126
    print('floor', f(TINY), 'seed floor', f(bits(f(EPS)**2)))
    raw = log.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'beb077a44abccf87d634c796f25434cffc8e7df35705a6998876c9dad9e0029f'
    rows = receipts(raw)
    print('commands', len(rows), 'SetAnim', 2*len(rows), 'SetWeight', 3*len(rows))
    for j in (25, 26, 27):
        values = [r[j] for r in rows]
        print('target', rows[0][j-3], 'zero', values.count(0),
              'positive below eps', sum(0 < u < EPS for u in values),
              'positive effective', sum(u >= EPS for u in values))
