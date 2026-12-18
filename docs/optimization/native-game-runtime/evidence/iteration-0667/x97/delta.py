"""Compare two complete X94 observations. Read only closed receipts in CLI mode."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import re
import runpy
import sys


def require(ok, label):
    if not ok:
        raise ValueError(label)


def load(name, sha):
    path = Path(__file__).resolve().parents[1]/name
    require(hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == sha, name)
    return runpy.run_path(str(path))


x94 = load('x94/check.py', '3ddfc78ba978cf50f2d4f3ae643fd22898772e3e7a1ef651e4f47b3a90ce8746')
x96 = load('x96/verify.py', 'fd16885c57088a41c11017ca88539a794dec7d87833b982976379cf44bfe7130')


def partition(result, window, markers):
    """markers: (slot, generation, now, old, new) in Training replacement order."""
    rows, changes = result
    begin, stop = window
    require(rows and stop > begin and len(markers) == len(changes), 'coverage')
    chains = defaultdict(list)
    notes = []
    for slot, gen, clip, tick, look, events in rows:
        key = (slot, gen)
        require(begin <= tick < stop and (not chains[key] or tick > chains[key][-1][0]), 'commit time')
        chains[key].append((tick, clip, look, tuple(events)))
        for dt, payload, woken in events:
            require(dt >= 0 and tick+dt < stop, 'note time')
            notes.append((clip, dt, payload, woken))
    replacements = []
    for marker, (old, new, interval, prior) in zip(markers, changes):
        slot, gen, now, before, after = marker
        require((before, after) == (old, new), 'replacement clips')
        chain = chains.get((slot, gen), [])
        pairs = [(a, b) for a, b in zip(chain, chain[1:]) if b[:2] == (now, new)]
        require(len(pairs) == 1, 'replacement owner')
        a, b = pairs[0]
        # The marker includes only earlier notes, even if another note shares its tick.
        require(a[:2] == (now-interval, old) and a[3][:len(prior)] == prior and
                all(n[0] <= interval for n in prior), 'replacement history')
        replacements.append((slot, gen, now, old, new, interval, prior))
    return dict(chains), notes, replacements


def diff(a, b):
    a, b = Counter(a), Counter(b)
    return dict(shared=sum((a & b).values()), before=sorted((a-b).items()), after=sorted((b-a).items()))


def first(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return dict(index=i, before=x, after=y)
    if len(a) != len(b):
        i = min(len(a), len(b))
        return dict(index=i, before=a[i] if i < len(a) else None, after=b[i] if i < len(b) else None)


def compare(a, b, wa, wb, ma, mb):
    la, na, ra = partition(a, wa, ma)
    lb, nb, rb = partition(b, wb, mb)
    sa, sb = x94['signature'](a), x94['signature'](b)
    owners = {}
    for key in sorted(la.keys() | lb.keys()):
        l, r = la.get(key, []), lb.get(key, [])
        if l == r:
            continue
        owners['%d/%d' % key] = dict(
            commits=[len(l), len(r)], first=first(l, r),
            start_ms=[[v[0] for v in group] for group in (l, r)],
            sequence_equal_without_start=[v[1:] for v in l] == [v[1:] for v in r],
            ordered_clips=[[v[1] for v in group] for group in (l, r)],
            clip_look=diff([v[1:3] for v in l], [v[1:3] for v in r]),
            notifications=diff(*[[(v[1], *n) for v in group for n in v[3]] for group in (l, r)]))
    windows = (wa, wb)
    edge = min(wa[1], wb[1])
    return dict(
        exact=sa == sb and a == b and wa == wb and ra == rb,
        x94_signature_equal=sa == sb, x94_rows_and_changes_equal=a == b,
        windows_ms=windows, duration_ms=[end-begin for begin, end in windows],
        starts_from_earliest_stop=[sum(row[3] >= edge for row in result[0]) for result in (a, b)],
        x94_events=diff(sa[0], sb[0]), x94_interruptions=diff(sa[1], sb[1]),
        x94_owner_chains_shared=sum((sa[2] & sb[2]).values()),
        owner_ids=diff(la.keys(), lb.keys()), changed_owners=owners,
        first_ordered_commit=first(a[0], b[0]), first_ordered_replacement=first(ra, rb),
        by_owner_replacements=diff(ra, rb), clip_notes=diff(na, nb),
        old_end_at_replacement=[[any(dt == row[5] and payload == 'end' for dt, payload, _ in row[6])
                                 for row in group] for group in (ra, rb)],
        payload_wakes=diff([n[2:] for n in na], [n[2:] for n in nb]))


def observed(pair, entry, path, tree, dll, ref):
    result = x94['trace'](pair, entry, path, tree, dll, ref)
    (lo, begin), (hi, stop) = entry['server_starts']
    raw = path.read_bytes()
    require(x94['stamp'](raw) == entry['artifacts']['console.log'], 'log changed')
    markers = []
    for line in raw.split(b'\n')[lo:hi-1]:
        if b'[Training gesture replacement]' in line:
            m = re.fullmatch(rb'\[Training gesture replacement\] owner=(\d+)/(\d+) now=(\d+) old=(\d+) next=(\d+) op=1 state=9', line.rstrip())
            require(m, 'marker')
            markers.append(tuple(map(int, m.groups())))
    return result, (begin, stop), markers


def closed(root):
    # Validate X96 controls and supply first. No override of X94's equality predicate.
    import contextlib
    runs = root/'build/native-game-runtime'
    pre, post = (runs/f'iteration-{n}/candidate' for n in ('0665', '0667'))
    read = x96['read']
    old = read(pre/'PAIR.json', x96['OLD_PAIR'])
    pair = read(post/'PAIR.json')
    before = read(pre/'ENTRY.json', 'd5314bc2365378c951bde6ecf512696ed4940fcb747967854238176878cdf142')
    after = read(post/'ENTRY.json')
    require(after['experiment'] == 'E0669' and after['arm'] == 'candidate', 'receipt')
    with contextlib.redirect_stdout(sys.stderr):
        x96['main'](root, 'pair')
    require(pair == read(post/'PAIR.json'), 'pair changed')
    change, game, _ = x94['supply'](runs/'iteration-0666')
    reference = dict(settings=old['settings'], artifacts=old['artifacts'],
                     controls=read(post/'controls/inputs.json', '8deb123c9c51de2ee490fc111b8eaea1f4cb511a7be854e35374f16f2240d151'))
    camp = root/'build/native-campaign-runtime'
    a, wa, ma = observed(old, before, camp/x96['OLD']/'profile/main/console.log',
                         x94['BASE'], change['previous_game'], old)
    b, wb, mb = observed(pair, after, camp/x96['NEW']/'profile/main/console.log',
                         change['src_tree'], game, reference)
    return compare(a, b, wa, wb, ma, mb)


def emit(result):
    print(json.dumps(result, sort_keys=True))
    return 0 if result['exact'] else 1


if __name__ == '__main__':
    require(len(sys.argv) == 3 and sys.argv[1] == 'closed', 'closed ROOT required')
    sys.exit(emit(closed(Path(sys.argv[2]))))
