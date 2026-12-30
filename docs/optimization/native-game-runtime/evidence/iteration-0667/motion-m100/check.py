"""Replay the closed E0667 observation. Inputs are console.log and report.json."""
import hashlib
import json
from pathlib import Path
import re
import sys


def require(ok):
    if not ok:
        raise ValueError("unexpected E0667 input or event")


def pinned(path, size, digest):
    raw = Path(path).read_bytes()
    require(len(raw) == size and hashlib.sha256(raw).hexdigest() == digest)
    return raw


def observe(console, report):
    raw = pinned(console, 15259964, '7b34a194f7802c44a8e732dbd8969229ae44f001937a0fcaa370cc778a2ff464')
    trial = json.loads(pinned(report, 33833, '7c0c689b368ffa27364cb37cb7ab8eef6b707cd00e1d5a1b2cbd974c5d04a8e8'))
    require(trial['source_head'] == 'fec10e0ab8d566401efcc79c91af0cceeef19648')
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
            if seq not in (1152, 1153, 1211, 1212, 1224, 1225, 1226):
                continue
            if 'index' not in fields:
                require(seq not in samples)
                samples[seq] = [seq, *(int(fields[k]) for k in ('snap', 'weapon', 'clip'))]
            elif int(fields['index']) in (9, 10):
                require(len(samples[seq]) == int(fields['index'])-5)
                samples[seq].append(int(fields['state']))
    require(len(samples) == 7 and all(len(row) == 6 for row in samples.values()))
    require([b[1] for b in blasts if b[-1]] == [184, 185] and blasts[2][1] == 186)
    require(samples[1211][-2:] == [4, 1] and samples[1212][-2:] == [3, 4])
    return dict(first9completeLine=first, blast_line_slot_gen_damage_wake_before=blasts,
                voice05_line_tick=speech, seq_snap_weapon_clip_obj9_obj10=list(samples.values()),
                damageDebugLines=sum(s.startswith('[grenade touch]') for _, s in events))


if __name__ == '__main__':
    print(json.dumps(observe(*sys.argv[1:])))
