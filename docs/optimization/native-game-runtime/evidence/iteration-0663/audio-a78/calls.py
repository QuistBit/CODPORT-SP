"""Reproduce E0665 early SOURCE charges. Inputs are immutable and local."""
import hashlib
import json
import runpy
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

if not __debug__:
    raise RuntimeError("Enable assertions")
here = Path(__file__).resolve().parent
A = runpy.run_path(str(here.parent/'audio-a68/source.py'))


def group(items, key):
    groups = defaultdict(list)
    for e in items:
        groups[str(key(e))].append(e)
    return {k: [len(v), sum(r['disjoint'] for r in v), sum(r['inclusive'] for r in v),
                len({r['serial'] for r in v}), sum(r['visits'] for r in v)]
            for k, v in groups.items()}


def totals(events):
    roots = [e for e in events if not e['depth']]
    assert sum(e['disjoint'] for e in events) == sum(r['inclusive'] for r in roots)
    return sorted(group(roots, lambda r:r['entry_fn']).items(), key=lambda p:-p[1][1])[:5]


def audit(folder, archive, console, pak):
    pins = json.loads((here/'pins.json').read_bytes())
    raw = console.read_bytes()
    for name, sha in pins.items():
        data = (raw if name == 'console.log' else archive.read_bytes() if name.endswith('.pyz')
                else (folder/name).read_bytes())
        assert hashlib.sha256(data).hexdigest() == sha, name
    # Match independent source anchors. No script is executed or emitted.
    with zipfile.ZipFile(pak) as z:
        for name, digest in json.loads((here/'scripts.json').read_bytes()).items():
            assert z.namelist().count(name) == 1
            assert hashlib.sha256(z.read(name)).hexdigest() == digest
    captured = A['capture'](archive, console, folder/'COST.json')
    events = captured['events']
    d = json.loads((folder/'full46.json').read_bytes())
    early = d['A43']['total']['early']
    args = raw, d['A42']['epoch'], d['hz'], early['source_calls']
    kids = iter(A['M']['decode'](*args))
    rows = A['m']['decode'](*args)
    stack, roots, by_id, charges = [], {}, {}, Counter()
    for i, (e, row) in enumerate(zip(events, rows, strict=True), 1):
        assert e['id'] == i and e['outcome'] == 1
        depth = e['depth']
        del stack[depth:]
        assert len(stack) == depth
        if depth:
            parent = stack[-1]
            assert e['parent'] == parent['id']
            k = next(kids)
            assert k[:4] == [e['root'], depth, A['M']['KINDS'].index(e['site']), e['entry_fn']]
            assert k[4]+(k[5]<<32) == e['serial'] and k[7] == e['inclusive']
            e['edge'] = (parent['entry_fn'], k[6], e['entry_fn'])
            charges[e['parent']] += k[7]
        else:
            assert e['parent'] is None and e['root'] not in roots
            roots[e['root']] = e
        stack.append(e)
        by_id[i] = e
        tag, lo, hi, slot, gen, mixed = row[11:17]
        e['owner'] = (f'{slot}/{gen}' if tag == 1 and not mixed and gen
                      and [hi,lo] == d['A46']['epoch'] else e['receiver'])
    assert next(kids, None) is None
    assert all(e['inclusive'] == e['disjoint'] + charges[i] for i,e in by_id.items())
    assert sum(r['inclusive'] for r in roots.values()) == early['source_ticks']
    assert b'[Foley course]' in raw and any(b'[Foley course]' in line and
        b'owner=199/228 ' in line for line in raw.splitlines())
    inside = json.loads((folder/'COST.json').read_bytes())['inside']
    summary = dict(hz=d['hz'], early=early, roots=totals(events),
                   windows={k:totals([e for e in events if e['tick']//2000 in inside[k]])
                            for k in ('6-13','settled-17')})
    for fn in (431,94):
        branch = [e for e in events if roots[e['root']]['entry_fn'] == fn]
        top = [e for e in branch if not e['depth']]
        kids = [e for e in branch if e['depth']]
        assert sum(e['inclusive'] for e in kids if e['depth']==1) == sum(e['disjoint'] for e in kids)
        summary[fn] = dict(owner=group(top, lambda e:e['owner']),
                           first=group(top, lambda e:e['first']),
                           status=group(top, lambda e:e['status']),
                           edges=group(kids, lambda e:(e['depth'], *e['edge'])),
                           direct=sum(e['inclusive'] for e in kids if e['depth']==1))
    summary['starts431'] = group([e for e in events if e['depth'] and e['entry_fn']==431],
                                 lambda e:(e['edge'],e['first']))
    starts = [e for e in events if e['depth'] and e['entry_fn']==431]
    born = {e['serial']:e for e in starts}
    resumed = [r for r in roots.values() if r['entry_fn']==431]
    assert len(born)==len(starts) and born.keys()=={r['serial'] for r in resumed}
    assert all(born[r['serial']]['id'] < r['id'] and born[r['serial']]['owner']==r['owner']
               and r['owner'] in ('199/228','223/1') for r in resumed)
    summary['npc94'] = group([r for r in roots.values() if r['entry_fn']==94
                              and r['receiver'].startswith('npc_self_')],lambda r:'combined')
    summary['first_child'] = group([e for e in events if e['depth'] and
                                   roots[e['root']]['entry_fn'] in (431,94)],
                                  lambda e:tuple(e['first']))
    summary['largest_self'] = max(events, key=lambda e:e['disjoint'])
    return summary


if __name__ == '__main__':
    print(json.dumps(audit(*map(Path,sys.argv[1:]))))
