"""Independent A49 regressions. Use profile46-v2.pyz and both retained A46 fixture logs."""
import copy
from pathlib import Path
import runpy
import sys

mod = runpy.run_path(str(Path(__file__).with_name('analyze.py')))
archive, before, after = map(Path, sys.argv[1:])
api = mod['install'](archive)
pairs = [mod['read'](api, p) for p in (before, after)]
reports = [mod['report'](api, *p) for p in pairs]
d = pairs[0][0]
assert reports[0]['session'] == reports[1]['session']
s = reports[0]['session']
assert not any(r['spans_nonadditive'] or r['game_span'] for r in reports)
assert s['residual_ticks'] == dict(native_other=0, triggers=3000, vm_current=2600,
                                    early=1350, late=1240, early_dispatch=7, late_dispatch=6)
assert s['completed'] == dict(drains=12, extra_completed_passes=1, resumed_phase_calls=1)
assert s['observer_operations']['weight_hash_steps'] == 19
assert s['vm']['late_source_after_idle_early'] == 5
assert s['initially_empty']['early']['source_calls'] == 1
assert s['observer_operations']['queued_notify_clock_reads'] == 6


def reject(fn):
    try:
        fn()
    except AssertionError:
        return
    raise AssertionError('unexpected acceptance')


# Artificial 40-tick lane only, without giving the short fixture any route credit.
def build():
    x = copy.deepcopy(d)
    x['records'] = {k: [] for k in mod['LANES']}
    x['A42']['rows'] = []
    x['A43']['rows'] = []
    for i in range(8):
        for k, entries in x['records'].items():
            r = copy.deepcopy(d['records'][k][0])
            r.update(first=250*i, last=250*i+200, line=100*i+r['line'])
            entries.append(r)
        p = copy.deepcopy(d['A42']['rows'][0])
        p.update(first=250*i, last=250*i+200, parent=p['parent']+100*i)
        x['A42']['rows'].append(p)
        for j in range(5):
            g = copy.deepcopy(d['A43']['rows'][j])
            g.update(tick=250*i+50*j, generation=i*5+j+1)
            x['A43']['rows'].append(g)
    return x


def lane(x):
    return mod['section'](api, x, [0, 2000])


x = build()
a = lane(x)
assert not a['blocked'] and a['vm']['generations'] == 40
x['records']['native'][0]['sum_ticks'] += 10
assert lane(x)['native_work'] == a['native_work']
x['A43']['rows'][2]['late']['examined'] += 1
assert lane(x)['native_work'] != a['native_work']
x['A43']['rows'].pop()
assert lane(x)['blocked'] == ['incomplete_generation']
x = build()
x['records']['course'][-1]['last'] = 2000
assert 'split_course' in lane(x)['blocked']
x = build()
x['A42']['rows'][0]['stages']['goals']['sum_ticks'] += 1
reject(lambda: lane(x))
x = build()
x['A43']['rows'][0]['notify_ticks'] += 999999
reject(lambda: lane(x))
x = build()
x['A43']['rows'][0]['late']['source_ticks'] += 999999
reject(lambda: lane(x))
print('A49 paired session, 40-tick lane, incomplete, split, work mismatch and nested clocks passed')
