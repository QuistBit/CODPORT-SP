"""Read the pinned A46 measurement, retaining only A35 common native intervals."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import zipfile

if not __debug__ or not sys.flags.isolated:
    raise RuntimeError("run with python -I -B and assertions enabled")

ARCHIVE = 'a4cefb995b44a785e8808632b042530643287335ac47aa84173b256a61a0b4bc'
LEGACY = ('5f1182585972a4d2d1666bb6ff4b4cc1b6c8a8db0c6f1cebd24fa8ccb81f8b2a',
          'd30488e3cafc013190df064f3c5453ece366f3ebcb7d3a7940e78c0f69677fb6')
LANES = 'native course vm_current vm_exclusive native_other'.split()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def install(path):
    assert digest(path.read_bytes()) == ARCHIVE
    with zipfile.ZipFile(path) as archive:
        source = archive.read('__main__.py')
    # Expose the accepted A38 basis for A35.cohort without a second parse.
    key = b'    return result\n'
    assert source.count(key) == 1
    sys.path.insert(0, str(path.resolve()))
    api = dict(__name__='profile46')
    exec(compile(source.replace(key, b'    return result,d\n'), 'profile46', 'exec'), api)
    return api


def read(api, path):
    before = digest(path.read_bytes())
    argv = sys.argv
    try:
        sys.argv = ['profile46', str(path)]
        result, basis = api['main']()
    finally:
        sys.argv = argv
    assert before == result['interval'] == digest(path.read_bytes())
    return result, basis


def counts(obj):
    if isinstance(obj, dict):
        return {k: counts(v) for k, v in obj.items() if not k.endswith('_ticks')}
    if isinstance(obj, list):
        return [counts(x) for x in obj]
    return obj


def totals(rows):
    return {k: sum(r[k] for r in rows) for k in ('calls', 'paused', 'failed', 'sum_ticks')}


def remainder(parent, *children):
    value = parent - sum(children)
    assert value >= 0
    return value


def split(api, lanes, parts, generations):
    parent = lanes['native_other']
    stage = {k: totals([p['stages'][k] for p in parts]) for k in parts[0]['stages']}
    assert len(stage) == 7 and totals(stage.values()) == parent
    vm = api['summarize'](generations)
    early, late = vm['early'], vm['late']
    trigger = stage['triggers']
    assert (vm['drains'], vm['drain_pauses']) == (trigger['calls'], trigger['paused'])
    assert all(late[k] == lanes['vm_current'][k] for k in ('calls', 'paused'))
    left = dict(native_other=0,
                triggers=remainder(trigger['sum_ticks'], early['phase_ticks'], vm['notify_ticks']),
                vm_current=remainder(lanes['vm_current']['sum_ticks'], late['phase_ticks']))
    for name in ('early', 'late'):
        v = vm[name]
        left[name] = remainder(v['phase_ticks'], v['scan_ticks'], v['dispatch_ticks'])
        left[name + '_dispatch'] = remainder(v['dispatch_ticks'], v['source_ticks'])
    empty = api['summarize']([g for g in generations if not g['initial']])
    closed = [g for g in generations if g['drains'] > g['drain_pauses']]
    passes = [g['early']['calls']-g['early']['paused'] for g in closed]
    assert all(n >= 1 for n in passes)
    assert all(n == 1 or g['initial'] for g, n in zip(closed, passes))
    completed = dict(drains=len(closed), extra_completed_passes=sum(passes)-len(closed),
                     resumed_phase_calls=sum(g['early']['paused'] for g in closed))
    return dict(stages=stage, vm=vm, completed=completed, residual_ticks=left,
                initially_empty=dict(generations=empty['generations'], early=empty['early']),
                observer_operations=dict(stage_updates=parent['calls'], drain_pairs=vm['drains'],
                                         current_updates=early['calls']+late['calls'],
                                         queued_notify_clock_reads=2*vm['notified']))


def section(api, result, bounds=None):
    records = result['records']
    measured = 'A43' in result
    blocked = []
    chosen = {}
    if bounds:
        start, stop = bounds
        ticks = list(range(start, stop, 50))
    for k in LANES:
        rows = records.get(k, [])
        if bounds:
            rows = [r for r in rows if start <= r['last'] and r['first'] < stop]
            if any(r['first'] < start or r['last'] >= stop for r in rows):
                blocked.append('split_'+k)
                continue
            # 50 ms grid with no gap or inferred fraction of a 250 ms group.
            i = 0
            for r in rows:
                n = r['ticks']
                if (r['first'], r['last']) != (start+50*i, start+50*(i+n-1)):
                    blocked.append('grid_'+k)
                i += n
            t = totals(rows)
            if (i != len(ticks) or t['failed'] or
                    t['calls']-t['paused'] != i*(7 if k == 'native_other' else 1)):
                blocked.append('incomplete_'+k)
        chosen[k] = rows
    if blocked:
        return dict(blocked=sorted(set(blocked)))
    lanes = {k: totals(rows) for k, rows in chosen.items()}
    out = dict(lanes=lanes, blocked=[])
    if bounds:
        out['native_residual_ticks'] = remainder(lanes['native']['sum_ticks'],
                                                *(lanes[k]['sum_ticks'] for k in LANES[1:]))
    if not measured:
        return out
    parents = {r['line'] for r in chosen['native_other']}
    parts = [p for p in result['A42']['rows'] if p['parent'] in parents]
    gens = result['A43']['rows']
    if bounds:
        gens = [g for g in gens if start <= g['tick'] < stop]
        if ([g['tick'] for g in gens] != ticks or
                any(g['drains'] == g['drain_pauses'] or
                    g['late']['calls'] == g['late']['paused'] for g in gens)):
            return dict(blocked=['incomplete_generation'])
    out.update(split(api, lanes, parts, gens))
    if bounds:
        if any(s['calls']-s['paused'] != len(ticks) for s in out['stages'].values()):
            return dict(blocked=['incomplete_stage'])
        shape = [[[r['first'], r['last'], r['ticks'], r['calls'], r['paused']] for r in rows]
                 for rows in chosen.values()]
        work = [shape, [counts(p['stages']) for p in parts], counts(gens)]
        out['native_work'] = digest(json.dumps(work, sort_keys=True).encode())
    else:
        groups = result['A46']['groups'].values()
        out['observer_operations']['weight_hash_steps'] = sum(
            4*g['transactions']+5*g['calls'] for g in groups)
        a = result['A43']
        assert out['vm'] == a['total']
        out['immediate'] = dict(calls=a['immediate_calls'], woken=a['immediate_woken'],
                                clock_reads=2*a['immediate_calls'])
    return out


def report(api, result, basis):
    import course
    assert result['valid_input'] and basis['accepted'] and result['A40']['complete_emission']
    assert result['interval'] == basis['interval_sha256']
    m = course.characterize(basis)
    assert result['trace'] == m['trace']
    spans = {}
    for key, entry in result['common'].items():
        bins = entry['bins']
        bounds = entry['profile']['bounds']
        assert bins == m['spans'][key]['common_bins']
        assert bounds == [bins[0]*2000, (bins[-1]+1)*2000]
        row = dict(bounds=bounds, frame_checks=entry['profile']['frame_checks'])
        spans[key] = row
        if not result['A40']['game_requests_and_span_match'] or bins != entry['eligible']:
            row['blocked'] = ['A40_span_or_A35_route']
            continue
        row.update(section(api, result, bounds))
        if not row['blocked']:
            row['route_work'] = course.cohort(m, bins, '0'*64)['work']
    return dict(interval=result['interval'], hz=result['hz'], trace=m['trace'],
                full_frame_claim=False, measured='A43' in result,
                game_span=result['A40']['game_requests_and_span_match'],
                session=section(api, result), spans_nonadditive=spans)


def compare(a, b, results):
    import verify46
    byte_check = verify46.compare(*(r['A46'] for r in results))
    same = []
    x, y = [s['spans_nonadditive'] for s in (a, b)]
    for name in sorted(x.keys() & y.keys()):
        if x[name]['blocked'] or y[name]['blocked']:
            continue
        if (a['hz'] == b['hz'] and a['session']['immediate'] == b['session']['immediate']
                and all(x[name][k] == y[name][k] for k in ('bounds', 'route_work', 'native_work'))):
            same.append(name)
    return dict(map_bytes=byte_check, matched_observed_native_work=same)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('archive', type=Path)
    parser.add_argument('paths', nargs='+', type=Path)
    parser.add_argument('--e0658', action='store_true')
    args = parser.parse_args()
    api = install(args.archive)
    if args.e0658:
        raw = [p.read_bytes() for p in args.paths]
        assert tuple(map(digest, raw)) == LEGACY
        return report(api, *map(json.loads, raw))
    assert 1 <= len(args.paths) <= 2
    inputs = [read(api, p) for p in args.paths]
    outputs = [report(api, *pair) for pair in inputs]
    out = dict(reports=outputs)
    if len(outputs) == 2:
        out['pair'] = compare(*outputs, [pair[0] for pair in inputs])
    return out


if __name__ == '__main__':
    print(json.dumps(main()))
