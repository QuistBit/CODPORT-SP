"""Add explicit parent indices and conserved QPC totals to A64 live evidence."""
from pathlib import Path
import json
import runpy
import subprocess
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
here = Path(__file__).resolve().parent
m = runpy.run_path(str(here.parent/'audio-a64/read.py'))
A, M = m['A'], m['M']


def edges(events, generations):
    stack = []
    used = []
    for i, e in enumerate(events, 1):
        d = e['depth']
        assert 0 <= d <= len(stack)
        del stack[d:]
        idx = stack[-1] if stack else None
        e.update(id=i, generation=generations[e['tick']], parent=idx)
        if idx:
            p = events[idx-1]
            assert all(p[k] == e[k] for k in ('root','current','ordinal','tick','mode'))
            used[idx-1] += e['inclusive']
        else:
            assert e['site'] == 'SOURCE'
        used.append(e['disjoint'])
        stack.append(i)
    assert used == [e['inclusive'] for e in events]


def summarize(events, block):
    a,b = block['bounds']
    group = [e for e in events if a <= e['tick'] < b]
    roots = [e for e in group if e['depth']==0]
    direct = sum(e['inclusive'] for e in group if e['depth']==1)
    remainder = sum(e['disjoint'] for e in roots)
    early = block['early']
    assert len(roots) == early['source_calls']
    assert remainder + direct == early['source_ticks'] == sum(e['disjoint'] for e in group)
    assert direct == sum(x['direct_ticks'] for x in block['phase_detail']['by_wave'].values())
    return dict(bounds=[a,b], roots=len(roots), children=len(group)-len(roots),
                has_nested=any(e['depth']>1 for e in group), direct_ticks=direct,
                root_remainder=remainder, without_results=sum(not e['visits'] for e in group),
                without_source=block['phase_detail']['without_source'])


def capture(archive, log, cost):
    assert A['sha'](archive.read_bytes()) == M['prior']['ARCHIVE']
    raw = log.read_bytes()
    d = json.loads(subprocess.check_output([sys.executable,'-I','-B',archive,log]))
    assert raw == log.read_bytes() and A['sha'](raw)==d['interval']
    c = A['load'](cost)
    a, epoch = d['A43'],d['A42']['epoch']
    r = M['prior']['decode'](raw,epoch,a)
    children = M['decode'](raw,epoch,d['hz'],len(r))
    marks = m['decode'](raw,epoch,d['hz'],len(r))
    events = m['reconcile'](a,r,children,marks,d['A46']['epoch'],d['A46']['generations'])
    edges(events,{x['tick']:x['generation'] for x in a['rows']})
    result = m['windows'](d,c,events)
    coverage = A['analyze'](d,c,raw)['coverage']
    assert coverage.keys() == result['windows'].keys()
    result['components'] = {k:summarize(events,v) for k,v in coverage.items()}
    result['observed_children'] = bool(children)
    result['events'] = events
    return result


if __name__ == '__main__':
    print(json.dumps(capture(*map(Path,sys.argv[1:])),sort_keys=True))
