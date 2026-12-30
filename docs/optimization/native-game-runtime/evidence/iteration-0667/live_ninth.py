"""M100 applied to the E0669 checkpoint. Inputs are console.log and report.json."""
import hashlib
import json
from pathlib import Path
import re
import sys


def require(ok):
    if not ok:
        raise ValueError("unexpected E0669 input or event")


def pinned(path, size, digest):
    raw = Path(path).read_bytes()
    require(len(raw) == size and hashlib.sha256(raw).hexdigest() == digest)
    return raw


def observe(console, report, checkpoints):
    def checked(p):
        key=Path(p).resolve().relative_to(Path.cwd()).as_posix()
        return pinned(p,checkpoints[key]['bytes'],checkpoints[key]['sha256'])
    raw = checked(console)
    trial = json.loads(checked(report))
    require(trial['source_head']=='9ac023f63f760d4de3f3733bccf8baa3caafea53')
    require(trial['experiment']=='E0669' and trial['diagnostic_scope']['candidate_sources']=='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96')
    require(trial['production_src_tree'] == '7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda')
    lines = raw.decode('latin1').splitlines()
    start, end = lines.index('Server: training'), lines.index('Server: us_intro')
    require(start < end and sum(s.startswith('Server: ') for s in lines[:end]) == 1)
    events = list(enumerate(lines[start:end], start+1))
    first = next(n for n, s in events if s.startswith('[E0330 OBJ] ') and ' index=9 state=3 ' in s)
    blasts = []
    samples = {}
    speech = []
    for n, s in events:
        if s.startswith('[R226]'):
            m = re.fullmatch(r'\[R226\] GRENADE_TARGET source=blast entity=(\d+) generation=(\d+) damage=(\d+) awakened=(\d+)', s)
            require(m)
            blasts.append([n, *map(int, m.groups()), n < first])
        if s.endswith('alias=training_moody_grenade05'):
            speech.append([n, int(re.search(r'tick=(\d+)', s)[1])])
        if s.startswith(('[E0335 PLAYER]', '[E0330 OBJ]')):
            fields = dict(re.findall(r'(\w+)=(\d+)', s))
            seq = int(fields['seq'])
            if seq not in (983, 984, 991, 992, 1016, 1017, 1025, 1026, 1027):
                continue
            if 'index' not in fields:
                require(seq not in samples)
                samples[seq] = [seq, *(int(fields[k]) for k in ('snap', 'weapon', 'clip'))]
            elif int(fields['index']) in (9, 10):
                require(len(samples[seq]) == int(fields['index'])-5)
                samples[seq].append(int(fields['state']))
    require(len(samples) == 9 and all(len(row) == 6 for row in samples.values()))
    require([b[1] for b in blasts if b[-1]] == [185, 186, 184] and len(blasts) == 3)
    require(samples[1026][-2:] == [4, 1] and samples[1027][-2:] == [3, 4])
    return dict(first9completeLine=first, blast_line_slot_gen_damage_wake_before=blasts,
                voice05_line_tick=speech, seq_snap_weapon_clip_obj9_obj10=list(samples.values()),
                damageDebugLines=sum(s.startswith('[grenade touch]') for _, s in events))


if __name__ == '__main__':
    print(json.dumps(observe(*sys.argv[1:3],json.loads(Path(sys.argv[3]).read_bytes()))))
