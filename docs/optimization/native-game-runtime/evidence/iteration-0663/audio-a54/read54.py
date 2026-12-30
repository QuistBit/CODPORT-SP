"""Verify complete A54/A52/A46 evidence. Use the same accepted COST.json for route ranges."""
import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
from collections import defaultdict

if not __debug__:
    raise RuntimeError("assertions required")
R52 = Path(__file__).parent.parent/'audio-a52/read52.py'
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(R52.read_bytes().replace(b'\r\n', b'\n')) == 'b5cc96c68e5d62b88e3aabb9be6631737b6fa60f9b58854195a0172f4536d021'
prior = runpy.run_path(str(R52))
KINDS = ('', 'thread_start', 'entity_map_main', 'entity_other')


def decode(raw, epoch, hz, n):
    result = []
    checksum = 2166136261
    short = closed = last = first = 0
    for i, line in enumerate(raw.splitlines(True), 1):
        if b'[A52]' in line and not first:
            first = i
        if b'[A54' not in line:
            continue
        assert not closed and (not last or i == last+1)
        assert len(line) < 1024 and line.count(b'[A54') == 1
        last = i
        m = re.fullmatch(rb'[^\r\n]*?\[A54\] ([RE]) ([a-f0-9 ]+)\r?\n', line)
        assert m
        values = m[2].split(b' ')
        if m[1] == b'E':
            assert len(values) == 6 and all(re.fullmatch(rb'0|[1-9][0-9]{0,19}', v) for v in values)
            assert list(map(int, values)) == [epoch, hz, n, len(result), 0, checksum]
            closed = True
            continue
        assert not short and values[0] == str(1+len(result)).encode()
        assert 10 <= len(values) <= 55 and len(values) % 9 == 1
        short = len(values) < 55
        assert all(re.fullmatch(rb'0|[1-9a-f][0-9a-f]{0,7}', x) for x in values[1:])
        v = [int(x, 16) for x in values[1:]]
        for x in v:
            checksum = ((checksum ^ x)*16777619) & 0xffffffff
        result.extend(v[j:j+9] for j in range(0, len(v), 9))
        assert len(result) <= 16384
    assert closed and first == last+1
    return result


def partition(a43, parents, rows):
    """Preorder and depth identify immediate parents. Deduct direct child intervals only."""
    prior['account'](a43, parents)
    tasks = []
    k = 0
    for index, r in enumerate(parents, 1):
        tick = a43['rows'][r[0]-1]['tick']
        root = dict(tick=tick, mode=r[2], fn=r[3], pc=r[4], total=r[8], remaining=r[8], children=[])
        tasks.append(root)
        stack = [root]
        failed = 0
        for _ in range(r[10]):
            assert k < len(rows)
            key, depth, kind, fn, lo, hi, line, ticks, status = rows[k]
            assert key == index and 1 <= depth <= len(stack)
            assert 1 <= kind <= 3 and fn < 2**31 and (lo or hi) and status in (1, 2)
            assert not line or kind == 1
            del stack[depth:]
            parent = stack[-1]
            parent['remaining'] -= ticks
            assert parent['remaining'] >= 0
            child = dict(depth=depth, site=KINDS[kind], fn=fn, line=line,
                         ticks=ticks, remaining=ticks, failed=status == 2)
            root['children'].append(child)
            stack.append(child)
            failed += child['failed']
            k += 1
        assert failed == r[11]
        assert root['remaining']+sum(x['remaining'] for x in root['children']) == r[8]
    assert k == len(rows)
    return tasks


def summary(tasks):
    sites = defaultdict(lambda: [0]*4)
    for task in tasks:
        for x in task['children']:
            key = task['mode'], task['fn'], task['pc'], x['site'], x['fn'], x['line']
            s = sites[key]
            s[0] += 1
            s[1] += x['failed']
            s[2] += x['remaining']
            s[3] += x['ticks']
    rank = sorted([dict(root_mode=m, root_fn=f, root_pc=p, site=k, fn=n, line=l,
                        calls=c, returned_zero=bad, disjoint_ticks=t, inclusive_ticks=a)
                   for (m, f, p, k, n, l), (c, bad, t, a) in sites.items()],
                  key=lambda x: -x['disjoint_ticks'])
    total = sum(x['total'] for x in tasks)
    nested = sum(x['disjoint_ticks'] for x in rank)
    remaining = sum(x['remaining'] for x in tasks)
    assert total == nested+remaining
    return dict(roots=len(tasks), source_ticks=total, child_ticks=nested,
                root_remaining_ticks=remaining, extra_clock_reads=2*sum(x['calls'] for x in rank),
                groups=rank)


def ranges(d, cost, tasks=None):
    assert d['A40']['game_requests_and_span_match']
    assert d['interval'] == cost['interval'] and d['hz'] == cost['hz']
    assert cost['bin_width_ms'] == 2000
    result = {}
    for key in ('all_ladder_bins', 'settled_to_17_inside'):
        a, b = cost[key]['range_ms']
        assert 0 <= a < b and a % 2000 == b % 2000 == 0
        if key == 'settled_to_17_inside':
            assert cost['inside']['settled-17'] == list(range(a//2000, b//2000))
        else:
            assert all(a <= r['first'] <= r['last'] < b for r in d['records']['ladder_trace'])
        rows = [r for r in d['A43']['rows'] if a <= r['tick'] < b]
        assert [r['tick'] for r in rows] == list(range(a, b, 50))
        assert all(x['drains'] > x['drain_pauses'] for x in rows)
        calls = sum(r['early']['source_calls'] for r in rows)
        ticks = sum(r['early']['source_ticks'] for r in rows)
        result[key] = dict(bounds=[a, b], roots=calls, source_ticks=ticks, children=None)
        if tasks is not None:
            v = summary([x for x in tasks if a <= x['tick'] < b])
            assert (v['roots'], v['source_ticks']) == (calls, ticks)
            result[key]['children'] = v
    return result


def main(archive, log, cost=None):
    assert sha(archive.read_bytes()) == prior['ARCHIVE']
    raw = log.read_bytes()
    d = json.loads(subprocess.check_output([sys.executable, '-I', '-B', archive, log]))
    assert d['valid_input'] and d['A40']['complete_emission']
    assert d['interval'] == sha(raw) and raw == log.read_bytes()
    epoch = d['A42']['epoch']
    parents = prior['decode'](raw, epoch, d['A43'])
    rows = decode(raw, epoch, d['hz'], len(parents))
    tasks = partition(d['A43'], parents, rows)
    out = dict(interval=d['interval'], hz=d['hz'], session=summary(tasks))
    if cost:
        out['ranges'] = ranges(d, json.loads(cost.read_bytes()), tasks)
    return out


if __name__ == '__main__':
    print(json.dumps(main(*map(Path, sys.argv[1:]))))
