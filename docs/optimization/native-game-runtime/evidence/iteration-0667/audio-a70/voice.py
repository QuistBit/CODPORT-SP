"""Verify retained E0663 voice and range receipts, with E0662 A67 control."""
from pathlib import Path
import hashlib
import json
import re
import runpy
import sys
import zipfile

HERE = Path(__file__).resolve().parent
OLD = runpy.run_path(str(HERE.parent/'audio-a67/audio.py'))
S, W, R, E, D, F = G = OLD['GRAMMAR']
PIN = json.loads((HERE/'pins.json').read_bytes())
TARGET = [(509, 1, 164950, 169450), (519, 2, 169450, 172900),
          (543, 9, 187350, 193450), (544, 8, 193450, 202450),
          (545, 3, 202450, 206150), (546, 4, 206150, 210800),
          (553, 6, 210800, 216100), (560, 10, 216100, None)]


def verified(data, sha):
    assert hashlib.sha256(data).hexdigest() == sha
    return data


def inputs(build, pak, ledger):
    root = build/'native-game-runtime/iteration-0661'
    for name, sha in PIN['files'].items():
        verified((root/'ordinary-src'/name).read_bytes(), sha)
    verified((root/'candidate/PAIR.json').read_bytes(), PIN['pair'])
    with zipfile.ZipFile(pak) as z:
        verified(z.read('maps/training.gsc'), PIN['script'])
    old = json.loads(verified(ledger.read_bytes(), PIN['ledger']))
    assert old['ordinary-candidate']['rows'][-1] == [553,174,1,199950,5784,None,None,'tail',False]
    log = build/'native-campaign-runtime/e0663-ordinary-candidate/profile/main/console.log'
    return [verified(p.read_bytes(), PIN[k]).decode('latin1').splitlines() for p,k in
            ((log,'console'), (root/'candidate/session/range.log','control'))]


def receipts(lines, owner):
    events = {}
    for i, line in enumerate(lines, 1):
        if not line.startswith('['):
            continue
        tag, _, body = line[1:].partition('] ')
        if tag not in G:
            continue
        parts = re.fullmatch(G[tag], body).groups()
        if int(parts[0]) != owner:
            continue
        if tag not in (S, W):
            assert parts[1] == '1'
        seq = int(parts[2])
        group = events.setdefault(seq, {})
        assert tag not in group
        group[tag] = (i, parts)
    return events


def chain(group, alias, tick, wake):
    assert list(group) == ([S,R,E,D,F,W] if wake else [S,R,E])
    assert group[S][1][1::2] == (str(tick),alias)
    frames, rate, ms, start = map(int, group[E][1][3:])
    assert rate == 22050 and ms == (frames*1000 + rate-1)//rate
    if wake:
        assert int(group[D][1][3]) - start >= frames
        assert int(group[F][1][4]) == ms
        assert int(group[F][1][3]) >= int(group[R][1][3])
        assert group[W][1][1::2] == (str(wake),'animscript facesound')
        assert group[W][1][4] == '1'
    return ms


def analyze(lines, control):
    ev = receipts(lines,174)
    assert list(ev) == [q for q,*_ in TARGET]
    result = []
    last = 0
    for q,n,t,w in TARGET:
        row = ev[q]
        assert row[S][0] > last
        ms = chain(row,f'training_moody_carbine{n:02d}',t,w)
        last = row[W if w else E][0]
        result.append([q,n,t,ms,w])
    def only(pattern):
        pos = [i for i,line in enumerate(lines,1) if re.fullmatch(pattern,line)]
        assert len(pos)==1
        return pos[0]
    assert only(r'z:\s+got1carbine') < ev[543][S][0] < only(
        r'\[course\] original actor retired entity=199/228 tick=187350 transaction=2') < ev[543][R][0]
    for q,flag in [(544,'got2carbine'),(546,'carbine1'),(553,'carbine2')]:
        assert ev[q][E][0] < only(r'z:\s+'+flag) < ev[q][D][0]
    inv = {}
    for i,line in enumerate(lines,1):
        if line.startswith('[E0337 INVENTORY]') and ' owned=1 ' in line:
            m = re.fullmatch(r'\[E0337 INVENTORY\] \w+ seq=(\d+) snap=(\d+) owned=1 clip=(\d+) reserve=(\d+) slots=36,0 selected=36 predicted=36 command=36 autoswitch=2',line)
            k,t,c,r = map(int,m.groups())
            assert k not in inv
            inv[k] = (t,c,r)
    assert min(inv)==398 and min(k for k in inv if inv[k][-1]==165)==422
    for k,item in {398:(187350,15,75),401:(191500,15,75),422:(199150,15,165),
                   423:(199350,15,165),463:(211500,9,165),464:(211750,15,159)}.items():
        assert inv[k]==item
    shots = [tuple(map(int,re.fullmatch(r'SHOT seq=(\d+) time=(\d+) clip=(\d+)',s).groups()))
             for s in control if s.startswith('SHOT')]
    assert len(shots)==12 and control[-1]=='CARBINE RANGE PASSED after 12 confirmed rounds'
    for i,(k,t,c) in enumerate(shots):
        b,j = divmod(i,6)
        assert k == (447,472)[b]+2*j and c==14-j and inv[k]==(t,c,(165,159)[b])
        assert TARGET[5+b][2] < t < TARGET[5+b][3]
    assert control.count('RELOAD 9/165 -> 15/159')==1
    return dict(seq_alias_tick_ms_completion=result, shots=len(shots), open_seq=560)


if __name__ == '__main__':
    print(json.dumps(analyze(*inputs(*map(Path,sys.argv[1:])))))
