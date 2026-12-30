"""Audit observed route continuity separately from the briefing. Closed consoles only."""
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")
HERE = Path(__file__).resolve().parent
pin = json.loads((HERE/'pins.json').read_bytes())
a74 = runpy.run_path(str(HERE.parent/'audio-a74/map.py'))
S,W,R,E,D,F = a74['G']
one = a74['one']
sha = lambda x: hashlib.sha256(x).hexdigest()
TAGS = ('[E0330 ROUTE]', '[E0330 OBJ]', '[E0334 STANCE]', '[E0335 PLAYER]', '[E0337 INVENTORY]')


def controls(rows):
    actions = []
    held = None
    samples = releases = requests = 0
    for i,line in enumerate(rows):
        if not line.startswith(('[E0330 ROUTE]', '[E0334 STANCE] request')):
            continue
        p = re.fullmatch(r'\[E0330 ROUTE\] press seq=(\d+) time=(\d+) button=([LRUDFBASJVXQMlrud]) duration=(\d+)',line)
        q = re.fullmatch(r'\[E0334 STANCE\] request seq=(\d+) time=\d+ button=([CNTWYH])',line)
        if p or q:
            assert held is None and int((p or q)[1]) == len(actions)+1
            if p:
                duration = int(p[4])
                assert 20<=duration<=3000 and duration%10==0
                held = int(p[2])+duration
                actions.append((p[3], duration))
            else:
                requests += 1
                actions.append((q[2],0))
            continue
        m = re.match(r'\[E0330 ROUTE\] (sample|release) seq=(\d+) time=(\d+) snap=(\d+) cmd=',line)
        assert m, ('route',i+1)
        role, seq, time, snap = m.groups()
        if role=='release':
            assert held is not None and int(time)>=held and int(seq)==len(actions)
            releases += 1
            held = None
        else:
            assert held is None and int(seq)==len(actions)+1
            samples += 1
            actions.append(('P',0))
        assert i>=3 and i+12<len(rows)
        for tag,l in zip(('[E0335 PLAYER]','[E0337 INVENTORY]','[E0334 STANCE]'),rows[i-3:i],strict=True):
            assert l.startswith(f'{tag} {role} seq={seq} snap={snap} ')
        for k in range(1,13):
            assert rows[i+k].startswith(f'[E0330 OBJ] seq={seq} index={k} state=')
    assert held is None
    total = sum(any(tag in s for tag in TAGS) for s in rows)
    assert total == (samples+releases)*16+releases+requests
    return actions,dict(samples=samples,paired=releases,requests=requests,steps=len(actions))


def dialogue(rows):
    prof = one(rows,'[Campaign R47E] native map profile=us_intro epoch=1')
    start = one(rows,'[GSC R77] started at game time ')
    ui = one(rows,'[E0337 UI] stock pregame click start=1 pause=0 catcher=0')
    assert prof < one(rows,'[GSC R77] prepared maps/us_intro.gsc') < start < ui
    initial = int(re.fullmatch(r'\[GSC R77\] started at game time (\d+)ms',rows[start-1])[1])
    g = a74['rows'](rows)
    assert len(g[S])==20 and all(list(v)==list(g[S]) for v in g.values())
    assert sum(any('['+t+']' in l for t in g) for l in rows)==120
    last = ui
    clock = prior = 0
    wake = initial+500
    samples = []
    endings = []
    for alias,k in zip([*range(1,8),*range(10,23)],g[S],strict=True):
        assert k[0]==0 and k[1]>prior
        prior = k[1]
        s,r,e,d,f,w = [g[t][k][0] for t in (S,R,E,D,F,W)]
        assert last<s<r<e<d<f<w
        last = w
        assert all(g[t][k][1][1]=='1' for t in (R,E,D,F))
        assert g[S][k][1][3]==f'us_introbrief_foley{alias}'
        assert g[W][k][1][3:]==('sounddone','1')
        tick = int(g[S][k][1][1])
        assert tick==wake+500
        wake = int(g[W][k][1][1])
        frames,rate,ms,at = map(int,g[E][k][1][3:])
        assert rate==22050 and frames>0 and (1000*frames+rate-1)//rate==ms==int(g[F][k][1][4])
        assert int(g[F][k][1][3])>=int(g[R][k][1][3]) and wake-tick>=ms
        end = int(g[D][k][1][3])
        assert clock<=at and end-at>=frames
        clock = end
        samples.append((alias,frames,rate,ms))
        endings.append(w)
    fade = one(rows,'[Campaign] CHANGELEVEL_FADE ')
    queued = one(rows,'[Campaign] CHANGELEVEL_QUEUED ')
    assert last<fade<queued
    a,b = map(int,re.fullmatch(r'\[Campaign\] CHANGELEVEL_FADE target=pathfinder tick=(\d+) deadline=(\d+)',rows[fade-1]).groups())
    c = int(re.fullmatch(r'\[Campaign\] CHANGELEVEL_QUEUED target=pathfinder tick=(\d+)',rows[queued-1])[1])
    assert a==wake+500 and b==a+1000 and c>b
    return sha(json.dumps(samples,separators=(',',':')).encode()),endings,dict(last_wake=wake,fade=a,deadline=b,queue=c)


def analyze(rows, strict):
    maps = [i for i,s in enumerate(rows) if s.startswith('Server: ')]
    assert [rows[i] for i in maps]==['Server: training','Server: us_intro','Server: pathfinder']
    train = rows[maps[0]:maps[1]]
    intro = rows[maps[1]:maps[2]]
    pf = rows[maps[2]:]
    fade = one(train,'[R229] ORIGINAL_MISSION_FADE_STARTED')
    victory = one(train,'[R229] ORIGINAL_VICTORY_SCREEN_REQUESTED')
    assert fade<victory<one(train,'[R229] ORIGINAL_NEXT_MAP_QUEUED us_intro')
    assert not any(tag in s for s in train[victory-1:]+pf for tag in TAGS)
    assert not any('Three keys down for a button!' in s for s in rows)
    first, training = controls(train)
    later, replay = controls(intro)
    assert training['paired'] and training['samples']
    assert later==first[:len(later)]
    fingerprint,ends,times = dialogue(intro)
    assert fingerprint==pin['fingerprint']
    last = max((i for i,s in enumerate(intro,1) if s.startswith(TAGS)),default=0)
    if strict:
        assert not later and not last, 'observed post-Training controls'
        assert not any(s.startswith(('ERROR:', '[GSC R77] frame failed:', '[GSC R77] start failed:',
                                     '[R227] sound completion failed:')) for s in rows)
    assert one(pf,'[E0337 UI] stock pregame click start=1 pause=0 catcher=0') < one(pf,'----- Server Shutdown -----')
    return dict(training=training,intro=replay,matched_prefix=len(later),last_control_line=maps[1]+last if last else None,
                completions=len(ends),after_last_marker=sum(w>last for w in ends),times=times,
                pf_script_start=sum(s.startswith('[GSC R77] started at game time ') for s in pf),
                pf_script_failure=sum(s.startswith('[GSC R77] frame failed:') for s in pf))


def read(path,digest):
    raw = path.read_bytes()
    assert sha(raw)==digest.lower() and raw.endswith(b'\n')
    return raw.decode('latin1').splitlines()


def guard(route,report):
    assert sha(route)==pin['guard']
    assert report['settings']['cg_e0330Route']=='maps/training.bsp'
    assert report['status']=='executed' and report['termination_reason'] is None
    assert report['process_outcome']=='natural_clean_exit' and report['process']['owned_child_reaped']
    assert not report['process']['terminated'] and report['process']['exit_code']==0


if __name__=='__main__':
    if len(sys.argv)==3:
        for path,digest in zip(sys.argv[1:],pin['consoles'],strict=True):
            result = analyze(read(Path(path),digest),False)
            assert result['matched_prefix']==(0 if digest==pin['consoles'][0] else 143)
            print(json.dumps(result))
    else:
        path,digest,route,report = sys.argv[1:]
        guard(Path(route).read_bytes(),json.loads(Path(report).read_bytes()))
        print(json.dumps(analyze(read(Path(path),digest),True)))
