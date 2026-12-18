"""Separate full map lifetimes even when epoch, generation or sequence repeats."""
from pathlib import Path
import hashlib
import json
import re
import runpy
import sys

HERE=Path(__file__).resolve().parent
PIN=json.loads((HERE/'pins.json').read_bytes())
S,W,R,E,D,F=G=runpy.run_path(str(HERE.parent/'audio-a67/audio.py'))['GRAMMAR']
sha=lambda b:hashlib.sha256(b).hexdigest()


def rows(lines):
    groups={tag:{} for tag in G}
    for i,line in enumerate(lines,1):
        tag,_,body=line[1:].partition('] ')
        if not line.startswith('[') or tag not in G:
            continue
        m=re.fullmatch(G[tag],body)
        assert m
        key=int(m[1]),int(m[3])
        assert key not in groups[tag], (tag,key,'ambiguous generation')
        groups[tag][key]=i,m.groups()
    return groups


def one(lines,prefix):
    hits=[i for i,s in enumerate(lines,1) if s.startswith(prefix)]
    assert len(hits)==1, prefix
    return hits[0]


def check(lines,transition):
    maps=[(i,x[8:]) for i,x in enumerate(lines) if x.startswith('Server: ')]
    assert [n for i,n in maps] in ([['training','us_intro'],['training','us_intro','pathfinder']]
                                   if transition else [['training']])
    train=lines[maps[0][0]:maps[1][0] if transition else None]
    one(lines,'[E0331 PCM] software output active ')
    one(train,'[Campaign R47E] native map profile=training epoch=1')
    tr=rows(train)
    assert tr[E].keys()==tr[R].keys()
    assert tr[D].keys()<=tr[E].keys() and tr[F].keys()<=tr[D].keys()
    for key in tr[E]:
        assert len({tr[tag][key][1][1] for tag in (R,E,D,F) if key in tr[tag]})==1
        assert tr[R][key][0]<tr[E][key][0]
        if key in tr[D]:
            assert tr[E][key][0]<tr[D][key][0]
        if key in tr[F]:
            assert tr[D][key][0]<tr[F][key][0]
    profile=dict(training_counts=[len(v) for v in tr.values()],
                 missing_game=sorted(tr[S].keys()-tr[W].keys()),
                 missing_drain=sorted(tr[E].keys()-tr[D].keys()),
                 missing_finish=sorted(tr[D].keys()-tr[F].keys()))
    k=next(reversed(tr[S]))
    assert tr[S][k][0]<tr[R][k][0]<tr[E][k][0]
    if not transition:
        assert k==(174,560) and profile['missing_game']==[k]
        assert tr[S][k][1][3]=='training_moody_carbine10'
        assert not any(s.startswith('[R229]') for s in train)
        assert k not in tr[D] and k not in tr[F]
        assert max(i for i,s in enumerate(train,1) if s.startswith('[E0331 PCM] played='))<tr[S][k][0]
        assert tr[E][k][0]<one(train,'----- Server Shutdown -----')
        return profile
    fade=one(train,'[R229] ORIGINAL_MISSION_FADE_STARTED')
    victory=one(train,'[R229] ORIGINAL_VICTORY_SCREEN_REQUESTED')
    queued=one(train,'[R229] ORIGINAL_NEXT_MAP_QUEUED us_intro')
    assert fade<victory<queued
    assert tr[S][k][1][3]=='training_moody_explosives07'
    assert tr[E][k][0]<tr[D][k][0]<tr[F][k][0]<fade
    assert tr[S][k][0]<tr[W][k][0]<fade and not profile['missing_game']
    intro=lines[maps[1][0]:maps[2][0] if len(maps)>2 else None]
    assert one(intro,'[Campaign R47E] native map profile=us_intro epoch=1')<one(
        intro,'[GSC R77] started at game time ')<next(
            i for i,s in enumerate(intro,1) if s.startswith('[voice start] '))
    v=rows(intro)
    assert len(v[S])==20 and all(q.keys()==v[S].keys() for q in v.values())
    earlier=0
    for key,n in zip(v[S],list(range(1,8))+list(range(10,23)),strict=True):
        assert key[0]==0 and v[S][key][1][3]==f'us_introbrief_foley{n}'
        assert all(v[tag][key][1][1]=='1' for tag in (R,E,D,F))
        assert v[W][key][1][3:]==('sounddone','1')
        assert v[S][key][0]<v[R][key][0]<v[E][key][0]<v[D][key][0]<v[F][key][0]
        assert v[S][key][0]<v[W][key][0]
        earlier+=v[W][key][0]<v[F][key][0]
    assert not earlier, 'briefing completion preceded CG finish'
    profile.update(briefing=20,completion_before_finish=earlier)
    return profile


if __name__=='__main__':
    if len(sys.argv)==3:
        b=Path(sys.argv[1]).read_bytes()
        assert sha(b)==sys.argv[2].lower()
        print(json.dumps(check(b.decode('latin1').splitlines(),True)))
    else:
        for name,pin in PIN['runs'].items():
            b=(Path(sys.argv[1])/name/'profile/main/console.log').read_bytes()
            assert sha(b)==pin
            lines=b.decode('latin1').splitlines()
            historical=name.startswith('e0598')
            print(name,json.dumps(check(lines,historical)))
            if historical:
                for kind in ('[R229] ORIGINAL_NEXT_MAP','[E0331 ENGINE_DRAIN] owner=0 ',
                             '[sound completion] owner=0 ','[E0331 CG_FINISH] owner=0 '):
                    filtered=[s for s in lines if not s.startswith(kind)]
                    try:
                        check(filtered,True)
                    except AssertionError:
                        continue
                    raise RuntimeError(kind)
                print('rejected four omissions')
