"""Read the two accepted E0660 profiles. Do not equate different workloads."""
import hashlib
import json
from pathlib import Path
import re
import sys

if not __debug__:
    raise RuntimeError("assertions required")

PINS = ['a876270a1e13bf82927851fff328a30cfb8e512e11d173b0a90d673a317b656e',
        '956274aba0d8153bfeb60b9f08bb1ce15e9e57147486081dacf15584d06d977b']


def meta(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())


def receipts(p, variant):
    data = {}
    for n in ('38', '35', '46'):
        r = json.loads((p/('read'+n+'.json')).read_bytes())
        b = (p/('full'+n+'.json')).read_bytes()
        assert r['exit_code'] == 0 and meta(b) == r['output']
        assert r['inputs']['console.log']['sha256'] == PINS[variant]
        if n == '38':
            first = meta(b)
        if n == '35':
            assert r['inputs']['full38.json'] == first
        data[n] = json.loads(b)
    m, w, d = (data[n] for n in ('38', '35', '46'))
    assert m['accepted'] and w['input_sha256'] == first['sha256']
    assert d['valid_input'] and d['A40']['complete_emission'] and d['A40']['game_requests_and_span_match']
    assert m['interval_sha256'] == w['interval'] == d['interval'] == d['A46']['interval'] == PINS[variant]
    assert not w['outside']['game'] and not w['unassigned'] and d['trace'] == w['trace']
    assert d['A46']['variant'] == variant and d['hz'] == d['A43']['hz'] == 10000000
    return m, w, d


def bind(m, w, d):
    # A46 success-only, three calls per path, no other lanes or unassigned slots.
    groups = d['A46']['groups']
    owners = set(m['pairs'])
    assert len(owners) == 7
    assert set(groups) == {f'{lane}/{s}/pass' for s in owners for lane in ('frame', 'update')}
    assert all(v['calls'] == v['inner_ok'] == 3*v['transactions'] == 3*v['all_three']
               for v in groups.values())
    bins = {v['bin']: v for v in w['windows']['game']}
    for s in owners:
        frame, update = [groups[f'{lane}/{s}/pass']['transactions'] for lane in ('frame', 'update')]
        assert sum(v['owners'][s]['weights'] for v in bins.values()) == frame+update
        assert sum(v['owners'][s]['apply_pair'] for v in bins.values()) == update
    for v in bins.values():
        for key in ('weights', 'apply_pair'):
            assert v['totals'][key] == sum(v['owners'][s][key] for s in owners)
    return bins


def summarize(rows):
    a = [r['early'] for r in rows]
    return dict(generations=len(rows), **{k: sum(e[k] for e in a) for k in a[0]})


def samples(data, d, rows):
    # Match the entire measured signature, not merely lane=current or a slow tick.
    assert meta(data)['sha256'] == d['interval']
    by = {x['tick']: x for x in rows}
    matched = {}
    fields = dict(total='phase_ticks', scan='scan_ticks', dispatch='dispatch_ticks',
                  source='source_ticks', scans='scans', examined='examined',
                  dispatched='dispatches', source_calls='source_calls')
    for b in data.splitlines():
        if not b.startswith(b'[OPT_VM53] lane=current '):
            continue
        p = {k.decode(): int(v) for k, v in re.findall(rb'([a-z_]+)=([0-9]+)', b)}
        r = by[p['now']]
        assert p['epoch'] == d['A42']['epoch'] and p['gen'] == r['generation']
        assert p['hz'] == d['hz'] and p['result'] == 1 and not p['clock_failures']
        def fits(x):
            return x['calls'] == 1 and all(p[k] == x[v] for k, v in fields.items())
        if fits(r['early']) and not fits(r['late']):
            assert p['now'] not in matched
            matched[p['now']] = p
    values = list(matched.values())
    assert values
    return dict(rows=len(values), source=sum(x['source'] for x in values),
                budget=sum(x['budget_spent'] for x in values),
                over8ms=sum(x['total'] >= d['hz']//125 for x in values),
                largest=[[x[k] for k in ('now', 'source', 'source_calls', 'budget_spent')]
                         for x in sorted(values, key=lambda x: -x['source'])[:6]])


def report(path, variant, raw=None):
    m, w, d = receipts(path, variant)
    bins = bind(m, w, d)
    rows = d['A43']['rows']
    assert [r['tick'] for r in rows] == list(range(1000, rows[-1]['tick']+1, 50))
    assert all(not r['early']['paused'] and not r['drain_pauses'] for r in rows)
    stats = summarize(rows)
    assert stats == dict(generations=len(rows), **d['A43']['total']['early'])
    assert all(bins[r['tick']//2000]['ticks'][0] <= r['tick'] <= bins[r['tick']//2000]['ticks'][1]
               for r in rows)
    def zero(r):
        return not bins[r['tick']//2000]['totals']['weights']
    out = dict(interval=d['interval'], all_early=stats,
               order=d['A46']['order'], trace=d['trace'], logical_bytes=d['A46']['transferred'])
    sets = dict(initially_empty=lambda r: not r['initial'],
                single_source=lambda r: r['early']['source_calls'] == 1,
                after_first_second=lambda r: r['tick'] >= rows[0]['tick']+1000,
                zero_weights=zero, empty_without_weights=lambda r: zero(r) and not r['initial'],
                multi_source=lambda r: r['early']['source_calls'] > 1)
    for k, fn in sets.items():
        out[k] = summarize([r for r in rows if fn(r)])
    table = []
    for n, b in bins.items():
        v = [r['early'] for r in rows if r['tick']//2000 == n]
        table.append([n, sum(x['source_ticks'] for x in v), sum(x['source_calls'] for x in v),
                      3*b['totals']['weights'], b['totals']['clone_bytes']])
    out['by_game_bin'] = table
    assert sum(x[1] for x in table) == stats['source_ticks']
    assert sum(x[3] for x in table) == sum(v['calls'] for v in d['A46']['groups'].values())
    if raw:
        out['selected_current'] = samples(raw.read_bytes(), d, rows)
    return out


if __name__ == '__main__':
    root, console = map(Path, sys.argv[1:])
    print(json.dumps([report(root/'baseline', 0, console), report(root/'candidate', 1)]))
