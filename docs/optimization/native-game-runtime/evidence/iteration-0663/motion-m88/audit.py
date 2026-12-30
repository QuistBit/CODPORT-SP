"""M88. python -B audit.py ITERATION_0663 CONSOLE"""
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
import json
import sys

if not __debug__:
    raise RuntimeError("Enable assertions")
root, trace = map(Path, sys.argv[1:])
raw = trace.read_bytes()
lines = raw.decode('latin1').splitlines()
key = sha256(raw).hexdigest()
assert key == '51e14faa61491bdbeab5d7d177b044d42095e5eb64aeab9ae5d354f79ce7a919'
pins = {'full35': '2afbc0ed0224ea9439bb15b62807a73ea652ccb42308ec0015502b85020305db',
        'full38': '0b84ee7f184081ce628a5d7b69278e0a692ea735b1f68d427c5d3c7b0eeb9663',
        'full46': '3932fb2487cd934fc72338e3288f0daee5a3fe3d676b68eb409c721cc0be3b23',
        'fulllink': '57620e51e8d734f3d35a28b191a30c0e201f44897c744866646a84f749fa1856',
        'ENTRY': 'c75f4901546b84fe4340bc5f9969ecbf2b7090851e3199d8d15414db3ce71e52',
        'COST': '3951a4d7d5e567836e039f0643b88897ce337b33f2f229159cf6b638c589f1a3'}


def load(n):
    buf = (root / f'{n}.json').read_bytes()
    assert sha256(buf).hexdigest() == pins[n]
    return json.loads(buf)


a, b, c, link, entry, cost = map(load, pins)
assert a['interval'] == b['interval_sha256'] == c['interval'] == link['interval'] == cost['interval'] == key
assert b['accepted'] and b['course']['course_complete'] and link['accepted']
assert a['input_sha256'] == link['input_sha256'] == pins['full38'] and a['trace'] == c['trace']
assert c['valid_input'] and c['A40']['complete_emission'] and c['A40']['game_requests_and_span_match']
hz = c['hz']
assert hz == b['timing_G']['hz'] == 10000000

# A76 capture.inc. Validate packets and all A46 GAME aggregate fields.
idx = [i for i, line in enumerate(lines) if '[A76' in line]
assert idx == list(range(idx[0], idx[-1]+1)) and lines[idx[-1]+1].startswith('[A64]')
words = []
checksum = 2166136261
for i in idx[:-1]:
    tag, kind, start, *values = lines[i].split()
    assert (tag, kind, int(start)) == ('[A76]', 'R', len(words)//2+1)
    assert 0 < len(values) <= 48 and len(values)%2 == 0
    assert len(values) == 48 or i == idx[-2]
    for v in values:
        words.append(int(v, 16))
        checksum = ((checksum ^ words[-1])*16777619) & 0xffffffff
calls = list(zip(words[::2], words[1::2]))
assert len(calls) <= 8192 and lines[idx[-1]] == f'[A76] E 1 {hz} {len(calls)} 0 {checksum}'
ticks = dict(calls)
assert list(ticks) == sorted(t for t, _ in calls)
offset = 0
for r in c['records']['game']:
    rows = calls[offset:offset+r['calls']]
    offset += len(rows)
    assert r['epoch'] == 1 and not r['failed'] and not r['paused'] and r['hz'] == hz
    assert len(rows) == r['ticks'] == r['calls']
    assert [rows[0][0], rows[-1][0]] == [r['first'], r['last']]
    costs = [v for t, v in rows]
    assert sum(costs) == r['sum_ticks'] and max(costs) == r['max_tick_ticks'] == r['max_call_ticks']
assert offset == len(calls)
slots = sorted(b['course']['owners'], key=int)
assert slots == ['141', '220', '221', '222', '223', '224', '225']
assert set(slots) == set(a['arrivals']) == set(link['owners'])
frames = {}
for w in a['windows']['game']:
    n = w['bin']
    if not 25 <= n <= 52:
        continue
    grid = list(range(n*2000, (n+1)*2000, 50))
    assert w['ticks'] == grid[::39] and set(w['owners']) == set(slots)
    assert all(w[k] == 40 for k in ('requests', 'returned', 'done', 'frame_changes'))
    assert grid == [t for t in ticks if t//2000 == n]
    first, last = w['frame_range']
    assert last == first+39
    frames.update(zip(grid, range(first, last+1)))
assert len(frames) == 1120

events = defaultdict(list)
route = {}
marks = {}
cores = set()
print('slot 6..7 9..10 12..13 | 15 229 273 third 16 17 276 21 22 23 24')
for s in slots:
    o = b['course']['owners'][s]
    assert o['gen'] == 1 and not o['faults'] and len(o['dive']) == 9
    t = route[s] = {int(k): x[1] for k, x in o['route'].items()}
    assert sorted(t) == list(range(3, 18))+[21, 22, 23, 24]
    assert list(t.values()) == sorted(set(t.values())) and entry['arrivals'][s] == t[24]
    assert t == {int(k): x for k, x in a['arrivals'][s].items()}
    owner = 'owner='+s+'/1'
    for k, (line, tick) in o['route'].items():
        assert tick in frames and f'{owner} tick={tick} moving=0 blocked=0 arrived=1 notified={k} ' in lines[line-1]
        events[tick].append(s+'@'+k)
        if int(k) in (21, 23):
            assert f'ladder] grounded {owner} assignment={k} ' in lines[line-2]
    assert o['ladder'] == [o['route']['22'][0]-1]
    assert 'ladder_down Begin '+owner in lines[o['ladder'][0]-1]
    for j, k in enumerate((6, 9, 12)):
        dive = o['dive'][3*j:3*j+3]
        left, right = (o['route'][str(i)][0] for i in (k, k+1))
        assert [x[1] for x in dive] == ['start', 'gravity on', 'landed']
        assert left < dive[0][0] < dive[1][0] < dive[2][0] < right
        assert 'wall_dive Begin '+owner in lines[left-2]
        for line, name in dive:
            assert f'dive] {name} {owner} ' in lines[line-1]
    q = link['owners'][s]['chains']
    assert [x['leaf'] for x in q] == [282, 229, 282, 273, 282, 282, 276]
    audit = b['audit'][s]
    assert [r['selected_by_note'] for r in audit['down']+audit['up']] == [False, True, False]
    for x in q:
        i, tick = x['core'], x['tick']
        assert i not in cores and x['slot'] == int(s) and x['gen'] == 1
        cores.add(i)
        assert frames[tick] == x['frame'] and tick == x['publish'] == x['logical']+950
        item = b['core'][i-1]
        assert (item['slot'], item['tick'], item['ordinal'], item['method'], item['result']) == (
            int(s), tick, x['leaf'], x['method'], x['verdict'])
        assert (x['method'], x['verdict']) == ((9, 'update_prone') if x['leaf']==282 else (12, 'goal_only_for_phase'))
        events[tick].append(s+'#'+str(x['leaf']))
    d, up = q[0]['tick'], q[-1]['tick']
    assert [x['tick'] for x in q] == [d, d, d+700, d+1450, d+2350, up, up]
    assert t[15] < d < d+2350 < t[16] < t[17] < up < t[21]
    assert (t[16]-t[15], t[17]-t[16], t[22]-t[21], t[23]-t[22]) == (10500, 8450, 700, 2350)
    marks[s] = d, up
    print(s, *(f'{t[k]}-{t[k+1]}' for k in (6,9,12)), '|', t[15], d, d+1450, d+2350, t[16], t[17], up, *(t[k] for k in (21,22,23,24)))
assert len(cores) == len(b['core']) == 49


def phase(s, tick):
    t = route[s]
    d, u = marks[s]
    if tick < t[3]:
        return '-'
    if tick >= t[24]:
        return 'end'
    if d <= tick < t[16]:
        return '229' if tick < d+1450 else '273' if tick < d+2350 else 'P'
    if u <= tick < t[21]:
        return 'U'
    return str(max(k for k in t if t[k] <= tick))


def peak(grid):
    top = max(ticks[t] for t in grid)
    return [t for t in grid if ticks[t] == top]


def report(tick):
    print(tick//2000, tick, f'{ticks[tick]*1000/hz:.4f}', '|', *(phase(s,tick) for s in slots), '|', *events.get(tick, []))


print('bin tick GAME_ms |', *slots, '| exact')
for n in range(25, 53):
    for tick in peak(range(n*2000, (n+1)*2000, 50)):
        report(tick)
print('exact markers', len(events), 'overall GAME peak', peak(ticks))
print('top 10 from first 3 through last 24')
for tick in sorted((t for t in frames if min(v[3] for v in route.values()) <= t <= max(v[24] for v in route.values())), key=ticks.get, reverse=True)[:10]:
    report(tick)


def read_rows(tag):
    return [[int(v, 16) for v in line.split()[3:]] for line in lines if line.startswith(f'[{tag}] R ')]


server, client = read_rows('A28S'), read_rows('A28C')
assert len(server) == b['projection_S']['rows'] and len(client) == b['projection_C']['rows']
for s in slots:
    for x in link['owners'][s]['chains']:
        if x['method'] != 12:
            continue
        k = [int(s), 1, x['tick']]
        assert sum(r[:3] == k for r in server) == 1
        found = any(r[:3] == k for r in client)
        assert found == (x['seq'] != 95)
        event, = [v for v in b['measurements']['events'] if v['seq'] == x['seq']]
        assert event['projection'] == ('submitted_endpoint' if found else 'not_observed')
        if x['leaf'] == 273:
            assert event['wake']['ordinal'] == 229 and event['wake']['slot'] == int(s)
triad = [63300, 63350, 63400]
assert [r[2] for r in server if r[:2] == [141, 1] and r[2] in triad] == triad
pair = [r for r in client if r[:2] == [141, 1] and r[23:25] == [1193, 1193]]
assert [(r[2], *r[20:23]) for r in pair] == [(63300, 2, 63400, 63300), (63400, 3, 63300, 63400)]
print('141 bracket, GAME ticks')
for t in triad:
    report(t)
print('common intervals, exact GAME peaks')
for label, bounds in {
    '6-13': (max(t[6] for t in route.values()), min(t[13] for t in route.values())),
    'settled-17': (max(d+2400 for d, _ in marks.values()), min(t[17] for t in route.values())),
    '21-24': (max(t[21] for t in route.values()), min(t[24] for t in route.values()))
}.items():
    assert cost['intersections'][label] == list(bounds)
    print(label, *bounds)
    for t in peak(range(*bounds, 50)):
        report(t)
print('peak over exact 229,273,276,282 ticks')
for t in peak(sorted({item['tick'] for item in b['core']})):
    report(t)
