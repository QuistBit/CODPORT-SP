"""Closed E0669 only. Separate console order from each reported clock."""
from pathlib import Path
import hashlib
import json
import re
import runpy
import sys

if not __debug__:
    raise RuntimeError("assertions required")
WORK = Path(__file__).resolve().parents[1]
voice = runpy.run_path(str(WORK/'audio-a70/voice.py'))
samples = runpy.run_path(str(WORK/'audio-a83/reply.py'))['samples']
S, W, R, E, D, F = voice['G']


def load(root):
    manifest = (root/'build/native-game-runtime/iteration-0667/recovery/training/outputs.json').read_bytes()
    assert hashlib.sha256(manifest).hexdigest() == '856d66641ea888476b58957cb241be257cf84b02f0a8cc634949fadcd1323bcb'
    files = json.loads(manifest)

    def sealed(name):
        key = 'build/native-campaign-runtime/e0669-clear/' + name
        raw = (root/key).read_bytes()
        assert files[key] == dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        return raw

    r = json.loads(sealed('report.json'))
    assert r['source_head'] == '9ac023f63f760d4de3f3733bccf8baa3caafea53'
    assert r['status'] == 'executed' and r['process_outcome'] == 'natural_clean_exit'
    assert r['owned_child_reaped'] and r['process']['exit_code'] == 0 and not r['process']['terminated']
    lines = sealed('profile/main/console.log').decode('latin1').splitlines()
    assert lines[166].endswith('Server: training') and lines[135373].endswith('Server: us_intro')
    return lines[166:135373]


def check(training):
    events = voice['receipts'](training, 174)
    rows = []
    for seq, alias, tick, wake in [(635, '05', 518650, 527600), (636, '06', 527600, 529350)]:
        g = events[seq]
        ms = voice['chain'](g, 'training_moody_explosives'+alias, tick, wake)
        rows.append(dict(seq=seq, lines=[166+n for n, _ in g.values()], game=[tick, wake],
                         cg=[int(g[k][1][3]) for k in (R, F)], duration=ms,
                         frames=int(g[E][1][3]), elapsed_frames=int(g[D][1][3])-int(g[E][1][6])))
    a, b = [v['lines'] for v in rows]
    assert 130583 < a[0] < a[2] < 130608 < a[-1] < b[0] < b[2] < 131409 < 131438 < b[3] < b[-1]
    span = training[130561-167:131480-166]
    samples(span, 130561)
    seen, pose, stamps, frames, notes = [], [], {}, {}, []
    for n, text in enumerate(span, 130561):
        p = re.fullmatch(r'\[378 source pose\] tick=(\d+) owner=174 nodes=\d+ source_clock=1 route_overlay=0', text)
        if p:
            pose.append(int(p[1]))
        f = re.match(r'\[Training tower touch\] tick=(\d+) frame=(\d+) .*actor=174/1 ', text)
        if f:
            tick, frame = map(int, f.groups())
            assert tick == frame*50 + 950 and tick not in frames
            frames[tick] = n
        if text.startswith('[Foley note] owner=174/1 ') and 'event=animscript faceanim ' in text:
            k = re.fullmatch(r'.* tick=(\d+) ordinal=(\d+) .*payload=(dialogue|end) accepted=1 woken=(\d+) error=', text)
            assert k
            notes.append((int(k[1]), int(k[2]), k[3], int(k[4])))
        r = re.match(r'\[E0330 ROUTE\] (?:sample|release) seq=(\d+) time=(\d+) snap=(\d+) cmd=(\d+) ', text)
        if r:
            seq, cg, snap, cmd = map(int, r.groups())
            seen.append(seq)
            stamps[seq] = [n, cg, snap, cmd, pose[-1] if pose else None]
            for i, state in zip((10, 11), (4, 1) if seq < 1215 else (3, 4)):
                assert f' index={i} state={state} ' in training[n+i-167]
    assert seen == list(range(1190, 1216))
    at = lambda n: training[n-167]
    assert at(130582) == '[E0330 ROUTE] press seq=1191 time=518569 button=V duration=160'
    assert at(130583).startswith('[CoD1 R90 USE] selected first=191 class=trigger_use ') and at(130583).endswith(' selected=191')
    assert at(131422).endswith('current trigger_multiple thread slot=175 generation=1 stale rejected')
    assert [frames[t] for t in (518650, 518850, 528600, 528650, 528850)] == [130590, 130603, 131403, 131423, 131433]
    assert [t for t in pose if 518600 <= t <= 528850] == list(range(518600, 528851, 50))
    assert notes == [(518700,1688,'dialogue',1),(527550,1688,'end',1),(527550,1688,'end',0),
                     (527650,1689,'dialogue',1),(529250,1689,'end',1),(529250,1689,'end',0),(529300,1689,'end',0)]
    points = [stamps[k] for k in (1191,1214,1215)]
    assert points == [[130608,518852,518850,518616,518850],[131409,528598,528550,528515,528600],
                      [131438,528817,528800,528761,528850]]
    return dict(voice=rows, notes=notes, line_cg_snap_cmd_last_pose=points,
                deltas=[y-x for x,y in zip(points[0][1:],points[2][1:])])


if __name__ == '__main__':
    print(json.dumps(check(load(Path(sys.argv[1]))), indent=2))
