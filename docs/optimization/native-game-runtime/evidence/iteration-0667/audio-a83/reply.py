"""Training, one closed console. Report observations only, never inferred delivery."""
from pathlib import Path
import hashlib
import json
import re
import runpy
import sys

HERE = Path(__file__).resolve().parent
a74 = runpy.run_path(str(HERE.parent / 'audio-a74/map.py'))
S, W, R, E, D, F = a74['G']
tags = dict(zip('SREDFW', (S, R, E, D, F, W)))
sha = lambda b: hashlib.sha256(b).hexdigest()


def samples(lines, offset):
    last = None
    changes = []
    n = 0
    end = -1
    for i, text in enumerate(lines):
        if text.startswith('[E0330 OBJ]'):
            assert i <= end, ('orphan objective', i + offset)
        if not text.startswith('[E0330 ROUTE]') or text.startswith('[E0330 ROUTE] press '):
            continue
        r = re.match(r'\[E0330 ROUTE\] (sample|release) seq=(\d+) time=\d+ snap=(\d+) cmd=', text)
        assert r and i + 12 < len(lines), ('route', i + offset)
        seq, snap = map(int, r.groups()[1:])
        assert not last or (last['seq'] < seq and last['snap'] <= snap)
        end = i + 12
        states = {}
        for k in range(1, 13):
            m = re.fullmatch(rf'\[E0330 OBJ\] seq={seq} index={k} state=(\d*) org=.*', lines[i+k])
            assert m and (m[1] or k==12), ('objective', i + k + offset)
            states[k] = int(m[1]) if m[1] else None
        stamp = dict(line=i+offset, seq=seq, snap=snap)
        diff = {k:v for k,v in states.items() if not last or prev[k] != v}
        if diff:
            changes.append(dict(before=last, observed=stamp, changes=diff))
        last, prev = stamp, states
        n += 1
    return dict(count=n, last=last, samples=changes)


def analyze(lines):
    maps = [i for i,t in enumerate(lines) if t.startswith('Server: ')]
    assert [i for i in maps if lines[i]=='Server: training'] == maps[:1] and maps
    start = maps[0]
    part = lines[start:maps[1] if len(maps)>1 else None]
    a74['one'](part, '[Campaign R47E] native map profile=training epoch=1')
    for line in part:
        for tag in tags.values():
            if '['+tag+']' in line:
                assert line.startswith('['+tag+'] ')
    g = a74['rows'](part)
    progress = samples(part, start+1)
    records = []
    for key in set().union(*g.values()):
        rows = {k:g[t][key] for k,t in tags.items() if key in g[t]}
        gens = {int(rows[k][1][1]) for k in 'REDF' if k in rows}
        assert len(gens) <= 1, ('ambiguous lifetime', key)
        numbers = {k:i+start for k,(i,_) in rows.items()}
        order = ''.join(sorted(numbers, key=numbers.get))
        r = dict(slot=key[0], seq=key[1], transport_gen=next(iter(gens), None),
                 order=order, lines=numbers)
        if 'S' in rows:
            r.update(start_tick=int(rows['S'][1][1]), alias_sha=sha(rows['S'][1][3].encode('latin1')))
        if 'W' in rows:
            w = rows['W'][1]
            r.update(notify_tick=int(w[1]), event=w[3], woken=int(w[4]))
        if order == 'SREDFW':
            e, f = rows['E'][1], rows['F'][1]
            assert int(e[5]) == int(f[4]) > 0 and r['notify_tick'] >= r['start_tick']
            assert int(rows['D'][1][3]) >= int(e[6]) and int(f[3]) >= int(rows['R'][1][3])
        records.append(r)
    records.sort(key=lambda r:min(r['lines'].values()))
    windows = {}
    for state, name in [(4,'active'), (3,'complete')]:
        obs = [x['observed'] for x in progress['samples'] if x['changes'].get(6)==state]
        assert len(obs)<=1, 'repeated objective boundary'
        if not obs:
            windows[name] = None
            continue
        cut = obs[0]['line']+6
        later = [r for r in records if max(r['lines'].values()) > cut]
        idx = lambda row: [row['slot'],row['seq']]
        windows[name] = dict(line=cut,
            new=sum(r['lines'].get('S',0)>cut for r in later),
            new_ordered=sum(r['lines'].get('S',0)>cut and r['order']=='SREDFW' for r in later),
            carry=[idx(r) for r in later if min(r['lines'].values()) < cut],
            other=[(idx(r),r['order']) for r in later if r['order']!='SREDFW'],
            notifications=sum(r['lines'].get('W',0)>cut for r in later),
            woken=sum(r['woken'] for r in later if r['lines'].get('W',0)>cut))
    first = min((v['line'] for v in windows.values() if v),default=len(lines)+1)
    return dict(section=[start+1,start+len(part)], progress=progress, windows=windows,
                records=[r for r in records if max(r['lines'].values()) > first])


if __name__ == '__main__':
    path, digest = sys.argv[1:]
    with open(path,'rb') as f:
        raw = f.read(128*1024*1024+1)
    assert len(raw) <= 128*1024*1024 and raw.endswith(b'\n') and sha(raw)==digest.lower()
    print(json.dumps(dict(sha256=sha(raw), **analyze(raw.decode('latin1').splitlines()))))
