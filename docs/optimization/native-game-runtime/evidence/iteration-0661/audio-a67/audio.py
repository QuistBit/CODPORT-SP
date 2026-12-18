"""Pinned E0662 Training voice ledger. No raw lines or asset names in output."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / 'pins.json').read_bytes())
NAMES = ('ordinary-candidate', 'weights-observer')
KEY = r'owner=(\d+) generation=(\d+) sequence=(\d+) '
GRAMMAR = {
    'voice start': r'owner=(\d+) tick=(\d+) seq=(\d+) alias=(\S+)',
    'sound completion': r'owner=(\d+) tick=(\d+) seq=(\d+) event=(sounddone|animscript facesound) woken=(\d+)',
    'E0331 CG_RECEIVE': KEY + r'time=(\d+) scope=1',
    'E0331 ENGINE_START': KEY + r'frames=(\d+) rate=(\d+) duration=(\d+) clock=(\d+)',
    'E0331 ENGINE_DRAIN': KEY + r'clock=(\d+)',
    'E0331 CG_FINISH': KEY + r'time=(\d+) duration=(\d+) result=f',
}
S, W, R, E, D, F = GRAMMAR


def verify_sources():
    for path, digest in PINS['source_sha256'].items():
        b = subprocess.check_output(['git', 'show', PINS['head']+':'+path], cwd=HERE)
        assert hashlib.sha256(b).hexdigest() == digest, path


def read(root, i):
    path = root / ('e0662-' + NAMES[i])
    b = (path/'report.json').read_bytes()
    log = (path/'profile/main/console.log').read_bytes()
    sha = hashlib.sha256(log).hexdigest()
    assert [sha, hashlib.sha256(b).hexdigest()] == PINS['runs'][i]
    r = json.loads(b)
    assert r['experiment'] == 'E0662' and r['source_head'] == PINS['head'] and r['map'] == 'training'
    assert r['process_outcome'] == 'natural_clean_exit' and r['process']['exit_code'] == 0
    assert r['process']['owned_child_reaped'] and not r['process']['terminated']
    assert sum(x['sha256'] == sha and x['bytes'] == len(log) for x in r['private_raw_logs']) == 1
    return log.decode('latin1').splitlines()


def analyse(lines, ordinary):
    events, prone, inventory, pcm, body = {}, [], [], [], []
    def values(s):
        return list(map(int, re.findall(r'(?<==)\d+', s)))
    def single(k, n):
        assert k not in failed
        failed[k] = n
    faces, buckets, failed = [], [], {}
    for n, line in enumerate(lines, 1):
        tag, _, text = line.partition('] ')
        tag = tag[1:] if tag.startswith('[') else ''
        if tag in GRAMMAR:
            match = re.fullmatch(GRAMMAR[tag], text)
            assert match, n
            row = tuple(int(s) if s.isdecimal() else s for s in match.groups())
            seq = row[2]
            event = events.setdefault(seq, {})
            assert tag not in event, (n, tag)
            event[tag] = (n, *row)
        elif tag == '417 prone' and ' method=9 ' in line:
            prone.append((n, values(line)[1]))
        elif tag == 'E0337 INVENTORY':
            inventory.append((n, *values(line)))
        elif tag == 'voice/body':
            body.append((n, *values(line)))
        elif tag == 'Foley note' and 'event=animscript faceanim ' in text:
            m = re.fullmatch(r'owner=223/1 tick=(\d+) ordinal=(169[12]) event=animscript faceanim payload=(dialogue|end) accepted=1 woken=1 error=', text)
            if m:
                faces.append((n,int(m[1]),int(m[2]),m[3]))
        elif tag == 'Foley note bucket':
            m = re.fullmatch(r'owner=223/1 tick=(\d+) result=1 error=',text)
            if m:
                buckets.append((n,int(m[1])))
        elif tag == 'E0331 PCM' and text.startswith('played='):
            pcm.append((n, *values(line)[:3]))
        elif tag == 'native frame':
            assert text == 'tick=199950 failed phase=6'
            single('course', n)
        elif tag == 'GSC R77' and text.startswith('frame failed:'):
            single('failure', n)
        elif line.strip().endswith('got1carbine'):
            single('grant', n)
        elif line.startswith('[actor retired] owner=199/228 tick=199950 '):
            single('retire', n)
        elif line.startswith(('[R227]', '[Training voice')):
            raise ValueError(n)
    assert prone and inventory and pcm
    assert sorted(events) == list(events)
    assert all(x[0] < y[0] and x[1] < y[1] and x[2] <= y[2] for x,y in zip(inventory, inventory[1:]))
    rows, common, previous = [], [], {}
    for seq, v in events.items():
        assert R in v and E in v
        er, o, g, _, frames, rate, ms, clock = v[E]
        cr = v[R]
        assert cr[1:4] == (o, g, seq) and cr[0] < er
        assert rate == 22050 and frames > 0 and ms == (frames*1000 + rate-1)//rate
        assert (F in v) == (D in v)
        if D in v:
            assert v[D][1:4] == v[F][1:4] == cr[1:4]
            assert er < v[D][0] < v[F][0]
            assert v[D][4] >= clock and v[F][5] == ms
        assert W not in v or S in v
        start = wake = lag = None
        kind = 'no-request-record'
        if S in v:
            sn, so, start, _, alias = v[S]
            assert so == o and sn < cr[0]
            if W in v:
                wn, wo, wake, _, name, count = v[W]
                assert wo == o and wn > er and count == 1
                lag = wake-start-ms
                assert lag >= 0
                kind = 'after-finish' if F in v and v[F][0] < wn else 'before-finish' if F in v else 'no-drain-record'
                if name == 'sounddone':
                    assert (o,g) == (199,228) and lag < 50
                else:
                    assert kind == 'after-finish'
            else:
                assert ordinary and seq == 553 and (o,g,start) == (174,1,199950)
                assert D not in v
                kind = 'tail'
        if er < prone[0][0]:
            assert (W in v and v[W][0] < prone[0][0]) or S not in v
            if F in v:
                assert v[F][0] < prone[0][0]
            common.append((o,g,frames,rate,ms,D in v, v[S][-1] if S in v else None,
                           v[W][4] if W in v else None,kind))
        prior = previous.get((o,g))
        if prior and D not in prior:
            assert W in prior and prior[W][0] < cr[0]
            assert start is None or start == prior[W][2]
        previous[o,g] = v
        rows.append([seq,o,g,start,ms,wake,lag,kind,D in v])
    for n, o, g, tick, seq in body:
        v = events[seq]
        assert v[E][1:3] == (o,g) and v[S][0] < n < v[W][0]
        assert v[S][2] <= tick <= v[W][2]
    assert all(D in v or (ordinary and v[E][3] == 553) for v in previous.values())
    owned = [i for i in inventory if i[3]]
    summary = dict(prone=[prone[0][1],prone[-1][1]], before=len(common), receive=len(rows),
                   requested=sum(S in v for v in events.values()), woken=sum(W in v for v in events.values()),
                   drained=sum(D in v for v in events.values()), body=len(body), rows=rows)
    dialogs = [v for v in events.values() if S in v and v[E][1:3] == (223,1)]
    assert len(dialogs) == 2 and len(faces) == 4
    observed = []
    for i, v in enumerate(dialogs):
        enter, end = faces[2*i:2*i+2]
        assert enter[2:] == (1691+i,'dialogue') and end[2:] == (1691+i,'end')
        assert v[S][0] < enter[0] < end[0] < v[W][0]
        assert v[S][2] < enter[1] < end[1] < v[W][2]
        observed.append([v[E][3], enter[1], end[1], v[W][2],
                         [any(k>n and t==tick for k,t in buckets) for n,tick,*_ in (enter,end)]])
    summary['face_windows'] = observed
    if ordinary:
        assert not any(s.startswith(('[Foley note]', '[Foley note bucket]', '[sound completion]'))
                       and 'tick=199950 ' in s for s in lines)
        v = events[553]
        assert v[E][4:7] == (127519,22050,5784)
        assert events[536][W][2] == max(v[W][2] for v in events.values() if W in v) == 192850
        assert not any(start and prone[0][1] <= start <= prone[-1][1]
                       for _,_,_,start,*_ in rows)
        assert failed['retire'] < failed['grant'] < v[S][0] < failed['course'] < failed['failure'] < v[R][0]
        assert v[E][0] < owned[0][0] < pcm[-1][0]
        before = inventory[inventory.index(owned[0])-1]
        assert before[0] < failed['retire'] and not before[3]
        assert owned[0][3:10] == (1,15,75,36,36,36,36)
        summary.update(inventory_bracket=[before[2],owned[0][2]],
                       played_delta=pcm[-1][1]-v[E][-1], tail_frames=v[E][4])
    else:
        assert len(rows) == len(common)
        assert not failed and not owned
        summary.update(last_inventory=inventory[-1][2])
    return summary, common


if __name__ == '__main__':
    verify_sources()
    a, b = [analyse(read(Path(sys.argv[1]), i), not i) for i in range(2)]
    assert a[1] == b[1]
    print(json.dumps(dict(zip(NAMES,[a[0],b[0]])), sort_keys=True))
