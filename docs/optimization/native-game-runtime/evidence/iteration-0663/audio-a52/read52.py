"""Verify complete A52 entries against the pinned A46/A43 map."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

if not __debug__:
    raise RuntimeError('assertions required')
ARCHIVE = 'a4cefb995b44a785e8808632b042530643287335ac47aa84173b256a61a0b4bc'
U = (1 << 32)-1


def decode(raw, epoch, a43):
    h = 2166136261
    rows = []
    end = last = first43 = short = False
    for i, line in enumerate(raw.splitlines(True), 1):
        if b'[A43]' in line and not first43:
            first43 = i
        if b'[A52' not in line:
            continue
        assert not end and (not last or i == last+1)
        assert len(line) < 1024 and line.count(b'[A52') == 1
        last = i
        m = re.fullmatch(rb'[^\r\n]*?\[A52\] ([RE]) ([a-f0-9 ]+)\r?\n', line)
        assert m
        values = m[2].split(b' ')
        decimal = rb'0|[1-9][0-9]{0,19}'
        if m[1] == b'E':
            assert len(values) == 6 and all(re.fullmatch(decimal, x) for x in values)
            assert list(map(int, values)) == [epoch, a43['hz'], len(a43['rows']), len(rows), 0, h]
            end = True
            continue
        assert not short and len(values) in (14, 27, 40, 53)
        assert values[0] == str(1+len(rows)).encode()
        short = len(values) < 53
        assert all(re.fullmatch(rb'0|[1-9a-f][0-9a-f]{0,7}', x) for x in values[1:])
        v = [int(x, 16) for x in values[1:]]
        for x in v:
            h = ((h ^ x)*16777619) & U
        rows.extend(v[n:n+13] for n in range(0, len(v), 13))
        assert len(rows) <= 16384
    assert end and first43 == last+1
    return rows


def account(a43, rows):
    per = defaultdict(lambda: [0]*6)
    owners = defaultdict(set)
    offset = 0
    ticks = 0
    for i, g in enumerate(a43['rows'], 1):
        e = g['early']
        subtotal = phase = phases = 0
        for ordinal in range(1, e['source_calls']+1):
            assert offset < len(rows)
            index, n, mode, fn, pc, lo, hi, budget, delta, status, nested, nested_failed, call = rows[offset]
            assert (index, n) == (i, ordinal) and (lo or hi)
            assert (fn == U) == (pc == U) and mode in (0, 1, 2)
            assert (fn == U or max(fn, pc) < 2**31) and (mode != 2 or fn == U)
            assert status in (1, 2) and nested_failed <= nested
            assert 0 < call <= e['calls'] and phase <= call
            phases += phase != call
            phase = call
            key = mode, fn, pc
            owners[key].add(lo + (hi << 32))
            for k, x in enumerate((1, delta, budget, status == 2, nested, nested_failed)):
                per[key][k] += x
            subtotal += delta
            offset += 1
        assert subtotal == e['source_ticks'] and phases == e['calls']-e['no_source']
        ticks += subtotal
    assert offset == len(rows) == a43['total']['early']['source_calls']
    assert ticks == a43['total']['early']['source_ticks']
    sites = []
    for (mode, fn, pc), (calls, cost, spent, failed, nested, bad) in per.items():
        sites.append(dict(mode=mode, fn=None if fn == U else fn, pc=None if pc == U else pc,
                          calls=calls, ticks=cost, budget=spent, returned_zero=failed,
                          nested=nested, nested_returned_zero=bad, serials=len(owners[mode, fn, pc])))
    return dict(calls=offset, ticks=ticks, hz=a43['hz'],
                sites=sorted(sites, key=lambda x: -x['ticks']))


def main(archive, log):
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == ARCHIVE
    raw = log.read_bytes()
    receipt = subprocess.check_output([sys.executable, '-I', '-B', archive, log])
    d = json.loads(receipt)
    assert d['valid_input'] and d['A40']['complete_emission']
    assert d['interval'] == hashlib.sha256(raw).hexdigest() and raw == log.read_bytes()
    rows = decode(raw, d['A42']['epoch'], d['A43'])
    return dict(interval=d['interval'], variant=d['A46']['variant'], **account(d['A43'], rows))


if __name__ == '__main__':
    print(json.dumps(main(*map(Path, sys.argv[1:]))))
