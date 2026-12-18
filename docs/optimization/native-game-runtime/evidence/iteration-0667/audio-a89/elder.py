"""Closed Training console, report and their external SHA256 values."""
import json
from pathlib import Path
import re
import runpy
import sys

if not __debug__:
    raise RuntimeError("assertions required")
here = Path(__file__).resolve().parent.parent
a83 = runpy.run_path(str(here/'audio-a83/reply.py'))
a74 = a83['a74']
a70 = runpy.run_path(str(here/'audio-a70/voice.py'))
sha = a83['sha']
S,W,R,E,D,F = a74['G']


def inspect(part, offset):
    g = a74['rows'](part)
    keys = sorted({k for tag in g.values() for k in tag if k[0]==223},
                  key=lambda k:g[S][k][0] if k in g[S] else 0)
    assert 1 <= len(keys) <= 2 and all(k in keys for k,(_,s) in g[S].items()
                                       if s[3].startswith('training_elder'))
    voices = []
    for i,k in enumerate(keys,1):
        row = {t:g[t][k] for t in (S,R,E,D,F,W)}
        pos = [v[0]+offset for v in row.values()]
        assert pos == sorted(pos)
        assert all(row[t][1][1]=='1' for t in (R,E,D,F))
        t,w = [int(row[t][1][1]) for t in (S,W)]
        duration = a70['chain'](row,'training_elder'+str(i),t,w)
        assert w>t and duration==(4412,1997)[i-1]
        if voices:
            assert voices[-1]['W']<=t and voices[-1]['lines'][-1]<pos[0]
        voices.append(dict(seq=k[1],S=t,W=w,lines=pos,ms=duration,
                           CG=[int(row[x][1][3]) for x in (R,F)],
                           frames=int(row[E][1][3]),
                           clocks=[int(row[x][1][-1]) for x in (E,D)]))
    goals,notes = {},[]
    for n,line in enumerate(part,offset+1):
        if line.startswith('[runner course goal]') and ' step=1 ' in line:
            m = re.fullmatch(r'\[runner course goal\] owner=(\d+)/1 tick=(\d+) serial=3 step=1 node=(\d+)',line)
            assert m
            who,t,node = map(int,m.groups())
            assert who not in goals
            goals[who] = dict(tick=t,node=node,line=n)
        if line.startswith('[Foley note] owner=223/1 ') and ' faceanim payload=dialogue ' in line:
            m = re.search(r'tick=(\d+) ordinal=(\d+) event=animscript faceanim payload=dialogue accepted=1 woken=1 error=$',line)
            assert m
            notes.append([n,*map(int,m.groups())])
    assert [x[2] for x in notes]==[1691,1692][:len(keys)]
    assert {k:v['node'] for k,v in goals.items()}=={141:1,220:39,221:73,222:73,223:117,224:1,225:39}
    first = voices[0]
    def earlier(v):
        return [k for k,g in goals.items() if g['tick']<v['W']]
    for v in voices:
        for goal in goals.values():
            if goal['tick']!=v['W']:
                assert (goal['tick']<v['W'])==(goal['line']<v['lines'][-1])
    return dict(voices=voices,notes=notes,goals=goals,before_W=[earlier(v) for v in voices],
                review_early_goal_with_second=bool(len(keys)==2 and earlier(first)))


def read(path,digest,limit):
    with open(path,'rb') as f:
        b = f.read(limit+1)
    assert len(b)<=limit and sha(b)==digest.lower()
    return b


def analyze(log,log_sha,report,report_sha):
    r = json.loads(read(report,report_sha,1<<20))
    assert r['status']=='executed' and r['map']=='training' and r['process_outcome']=='natural_clean_exit'
    assert r['owned_child_reaped'] and r['process']['exit_code']==0 and not r['process']['terminated']
    assert r['runtime_unchanged'] and r['original_assets_unchanged']
    b = read(log,log_sha,128<<20)
    assert b.endswith(b'\n')
    assert sum(x['sha256']==log_sha.lower() and x['bytes']==len(b)
               for x in r['private_raw_logs'])==1
    lines = b.decode('latin1').splitlines()
    start,end = a83['analyze'](lines)['section']
    part = lines[start-1:end]
    return dict(sha256=log_sha.lower(),report=report_sha.lower(),section=[start,end],
                **inspect(part,start-1))


if __name__ == '__main__':
    print(json.dumps(analyze(*sys.argv[1:])))
