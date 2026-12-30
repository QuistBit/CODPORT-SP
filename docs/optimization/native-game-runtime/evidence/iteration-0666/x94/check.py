"""Read closed Training receipts only. No game inputs or extra instrumentation."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

GAME, CG = 'qagamex86.dll', 'cgamex86.dll'
ABI = 'PASS module_load_exports GAME_ABI=77 CGAME_ABI=59 '
BASE = '7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'


def need(value, message):
    if not value:
        raise ValueError(message)


def stamp(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def read(path, digest=None):
    raw = path.read_bytes()
    if digest:
        need(stamp(raw)['sha256'] == digest, path.name)
    return json.loads(raw)


def supply(root):
    d = read(root/'CHANGE.json', '3515ec07766b2f10e86544f8197725c42599e7e4af9ea61fa591271ea6229a76')
    game = read(root/'GAME.json', '775b9d5133137570acb49b54ed2f97e783419fb3a799cdc20933c36d0a843dd6')
    abi = read(root/'ABI.json', 'cfc79e772ef7ea73d782860bd3d949762af3e9d3142a5a01eb0eaa8e8009629b')
    manifest = read(root/'ordinary-inputs.json', 'fd03578ddc72a3148e8891796f8686ccc5ea6006d8c2f33f3f7c5a4a0cb9504e')['game']
    for path, change in d['files'].items():
        need(stamp((root/'ordinary-src'/path).read_bytes()) == change['result'] == manifest[path], path)
    group, = game['groups']
    need(game['consumers'] == d['consumers'] == list(group['units']), 'consumer')
    need(d['before'] == BASE and game['src_tree'] == d['src_tree'], 'tree')
    need(group['compile']['exit_code'] == game['link']['exit_code'] == abi['exit_code'] == 0, 'build')
    need(abi['inputs'][GAME] == game['dll'] and abi['result'].startswith(ABI), 'ABI')
    return d, game['dll'], abi['inputs'][CG]


def join(lines):
    rows, live, changes = [], {}, []
    pending = replacement = tick = None
    look = False
    for line, text in enumerate(lines, 1):
        def match(pattern):
            m = re.fullmatch(pattern, text)
            need(m, f'bad marker {line}')
            return m.groups()
        if '[Training gesture replacement]' in text:
            slot, gen, t, old, new = map(int, match(
                r'\[Training gesture replacement\] owner=(\d+)/(\d+) now=(\d+) old=(\d+) next=(\d+) op=1 state=9'))
            prev = live.get(slot)
            need(prev and prev[:2] == (gen, old) and prev[2] <= t and not replacement and not pending, 'replacement')
            replacement = (slot, gen, new, t)
            changes.append((old, new, t-prev[2], tuple(prev[4])))
        elif '[Foley private] original scripted init returned' in text:
            need(not pending, 'ambiguous init')
            pending = tuple(map(int, match(
                r'\[Foley private\] original scripted init returned slot=(\d+) gen=(\d+) ordinal=(\d+) admitted=1 argc=4')))
        elif '[Foley start] entered' in text:
            need(pending and tick is None, 'entry')
            tick = int(match(r'\[Foley start\] entered GAME at tick=(\d+)')[0])
        elif '[Foley start] owned' in text:
            need(tick is not None and not look, 'Look')
            match(r'\[Foley start\] owned Look bindings 4 2040 2059')
            look = True
        elif '[Foley start]' in text:
            slot, clip, t, token = map(int, match(
                r'\[Foley start\] committed normal body actor=(\d+) clip=(\d+) tick=(\d+) goal=1 token=(\d+)'))
            need(pending and (slot, clip) == pending[::2] and t == tick and token == clip+1, 'commit')
            need(not replacement or replacement == (*pending, t), 'new owner/time')
            gen = pending[1]
            need(slot not in live or live[slot][2] < t, 'overlap')
            live[slot] = (gen, clip, t, look, [])
            rows.append((slot, *live[slot]))
            pending = replacement = tick = None
            look = False
        elif '[actor retired]' in text:
            m = re.match(r'\[actor retired\] owner=(\d+)/(\d+) tick=(\d+) ', text)
            need(m, 'retire')
            s, g, t = map(int, m.groups())
            if s in live and live[s][0] == g:
                need(t >= live[s][2], 'retire time')
                del live[s]
        elif '[Foley note]' in text and 'event=single anim' in text:
            s, g, t, c, payload, w = match(
                r'\[Foley note\] owner=(\d+)/(\d+) tick=(\d+) ordinal=(\d+) event=single anim payload=(attach|detach|end) accepted=1 woken=(\d+) error=')
            prev = live.get(int(s))
            need(prev and prev[:2] == (int(g), int(c)), 'note owner/clip')
            delta = int(t)-prev[2]
            notes = prev[4]
            need(delta >= (notes[-1][0] if notes else 0), 'note time')
            notes.append((delta, payload, int(w)))
    need(rows and not pending and not replacement, 'empty/incomplete')
    return rows, changes


def trace(pair, entry, path, tree, dll, baseline):
    need(pair['candidate'] == entry['src'] == tree, 'trial tree')
    need(pair['artifacts'] == entry['inputs'] and entry['subject'] == entry['inputs'][GAME] == dll, 'modules')
    need(pair['observer_abi']['status'] == 0 and pair['observer_abi']['result'].startswith(ABI), 'pair ABI')
    for key in ('settings', 'controls'):
        need(pair[key] == baseline[key], key)
    for name in set(baseline['artifacts']) - {GAME}:
        need(pair['artifacts'][name] == baseline['artifacts'][name], name)
    need(entry['process']['exit_code'] == 0 and entry['process']['owned_child_reaped']
         and entry['course_completed'] and entry['clean_handover'] and not entry['failure']
         and entry['checks'] and all(entry['checks'].values()), 'closure')
    raw = path.read_bytes()
    need(stamp(raw) == entry['artifacts']['console.log'], 'log')
    lines = raw.decode('latin1').split('\n')
    starts = [[i, int(m[1])] for i, line in enumerate(lines, 1)
              if (m := re.fullmatch(r'\[GSC R77\] started at game time (\d+)ms', line.rstrip()))]
    need(starts == entry['server_starts'] and len(starts) == 2 and starts[0][1] == 950
         and entry['maps'] == ['training', 'us_intro', 'pathfinder'], 'scope')
    return join(line.rstrip() for line in lines[starts[0][0]:starts[1][0]-1])


def signature(result):
    rows, changes = result
    owners = {}
    for slot, gen, clip, _, look, notes in rows:
        owners.setdefault((slot, gen), []).append((clip, look, tuple(notes)))
    return (Counter(event for chain in owners.values() for event in chain),
            Counter(changes), Counter(tuple(chain) for chain in owners.values()))


def report(result):
    rows, changes = result
    print('commits', len(rows), 'owners', len({r[:2] for r in rows}), 'Look', sum(r[4] for r in rows),
          'notes per commit', dict(Counter(len(r[5]) for r in rows)), 'changes', changes)
    print('892', [(s, n) for s, n in signature(result)[0].items() if s[0] == 892])


def main(base, *after):
    runs = base/'build/native-game-runtime'
    pre = runs/'iteration-0665/candidate'
    change, game, ref = supply(runs/'iteration-0666')
    b = read(pre/'PAIR.json', '8827fd35ac1ccc1bf12f395d980c4888af0daee07a4436fecbf65a8bbdcd0385')
    entry = read(pre/'ENTRY.json', 'd5314bc2365378c951bde6ecf512696ed4940fcb747967854238176878cdf142')
    path = base/'build/native-campaign-runtime/e0667-training-bound/profile/main/console.log'
    before = trace(b, entry, path, BASE, change['previous_game'], b)
    print('standalone ABI uses observer CGAME:', ref == b['artifacts'][CG])
    report(before)
    if not after:
        print('BASELINE ONLY')
        return
    pair, receipt, log = after
    current = trace(read(pair), read(receipt), log, change['src_tree'], game, b)
    report(current)
    for kind, a, z in zip(('clip/Look/notes', 'replacement', 'owner chain'), signature(before), signature(current)):
        if kind == 'owner chain':
            print(kind, 'shared', sum((a & z).values()), 'before', sum(a.values()), 'after', sum(z.values()))
            continue
        print(kind, 'shared', sum((a & z).values()), 'before only', dict(a-z), 'after only', dict(z-a))
    need(signature(before) == signature(current), 'different coverage or behaviour; inspect deltas')
    print('external multisets equal; same slot/gen/tick sequence:', before == current)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
