"""Audit first leaf 273 on accepted A38/A34 receipts and the same complete console."""
from pathlib import Path
import hashlib
import io
import json
import sys
import zipfile

if not __debug__ or not sys.flags.isolated:
    raise RuntimeError('use python -I -B')

PINS = {
    'training38.pyz': '294801c8eb7d3db8b2952fa530275bcbe9c02ad3acb2b77a5fa3ff75291c1c9f',
    'link38.pyz': 'dd411fe04f8fc432c6324fbc534752c583a5f8274ae8221cc402b9aa76c80995',
}


def meta(data):
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def load(directory, raw):
    def get(name):
        return (directory/(name+'.json')).read_bytes()
    receipt = json.loads(get('INTERVAL'))
    assert receipt == meta(raw)
    outputs = []
    for name, archive in zip(('38', 'link'), PINS):
        ticket = json.loads(get('read'+name))
        body = get('full'+name)
        assert ticket['exit_code'] == 0 and ticket['output'] == meta(body)
        assert ticket['inputs']['console.log'] == receipt
        assert ticket['inputs'][archive]['sha256'] == PINS[archive]
        if outputs:
            assert ticket['inputs']['full38.json'] == meta(outputs[0])
        outputs.append(body)
    full, link = map(json.loads, outputs)
    assert full['accepted'] and link['accepted']
    assert full['interval_sha256'] == link['interval'] == receipt['sha256']
    assert link['input_sha256'] == meta(outputs[0])['sha256']
    return full, link


def closed(w, slot):
    v = w['owners'][str(slot)]
    # Lower bound on counted copies. Each attempt at a next lease costs two.
    # This includes the refill wire copy but excludes uncounted local scratch.
    return (not any(v[14:19]) and v[8] == v[9] == v[12] == v[13]
            and v[0] == v[1]+v[2] == v[13]+v[10] and v[2] == v[5] == v[6]
            and v[3] == 2*v[13]+v[2]+2*v[10])


def inspect(api, full, link, rows, server, seq, slot):
    record = link['owners'][str(slot)]
    c = next(x for x in record['chains'] if x['leaf'] == 273)
    t = c['publish']
    key = [slot, c['gen'], t]
    hits = [x for x in rows if x[:3] == key]
    pub = [x for x in server if x[:3] == key]
    history = {p['tick']: p for p in record['projection_history']}
    roles = [x[20] for x in hits]
    assert roles == [v['role'] for v in history[t]['views']]
    out = dict(slot=slot, gen=c['gen'], tick=t, verdict=c['verdict'], roles=roles,
               publications=len(pub), strict_triplet=False)
    if roles != [3, 1, 2] or len(pub) != 1 or c['shared_publication']:
        return out
    a, b, d = hits
    assert a[:20] == b[:20] == d[:20]
    assert not b[21] and not any(b[25:27])
    if not (a[23] == a[24] == b[23]-1 == b[24]-1 == d[23]-2 == d[24]-2):
        return out
    if not (a[22] == b[22] == d[22] == t and a[21] == t-50 and d[21] == t+50):
        return out
    if not all(k in history for k in (t-50, t+50)):
        return out
    neighbors = []
    for x, role in [(a, 2), (d, 3)]:
        other = [r for r in rows if r[:3] == key[:2]+[x[21]]
                 and r[20] == role and r[23:25] == x[23:25]]
        if not other:
            return out
        y, = other
        assert y[21] == t and y[22] == x[21] and y[23:] == x[23:]
        neighbors.append(y)
    if neighbors[0][4] & 8 or not (neighbors[1][4] & a[4] & 8):
        return out
    phase = []
    for x in (a, neighbors[1]):
        p = history[x[2]]['active']['273']
        assert [x[9], x[16]] == [p['phase_bits'], p['weight_bits']]
        phase.append([x[9], x[16]])
    assert c['target_at_publish']['273']['phase_bits'] == a[9]
    assert c['target_at_publish']['273']['weight_bits'] == a[16]
    left = api['inverse'](t-50, t, a[25])
    right = api['inverse'](t, t+50, d[25])
    assert left and right and left < t < right < t+50
    w, = [v for v in full['measurements']['cgame']['windows']
          if v['raw'][13] <= b[23] <= v['raw'][14]]
    cohort = [g for g in seq if g['first'] <= b[23] <= g['last']]
    out.update(strict_triplet=True, frame=b[23], outer_times=[left, right],
               middle_time_bounds_inclusive=[max(t, w['raw'][0]), min(right, w['raw'][1])],
               fractions_bits=[a[25], None, d[25]], phase_weight_bits=phase,
               projection_hashes_server_client=[pub[0][5], a[5]],
               pose_hashes=[a[27], b[27], d[27]], tracked_middle=len(cohort),
               blended_middle=sum(g['blend'] for g in cohort),
               counted_copies_close=closed(w, slot) and not full['measurements']['cgame']['outside'])
    return out


def check(api, directory, path, sha):
    import wire38
    import join
    data = path.read_bytes()
    assert meta(data)['sha256'] == sha
    full, link = load(directory, data)
    _, proof = wire38.proof(io.BytesIO(data))
    assert proof == full['A38'] == link['A38']
    def block(tag):
        epoch, rows = join.block([b for b in data.splitlines(True) if tag in b], tag)
        assert epoch == proof['epoch']
        return rows
    client, server = block(b'[A28C]'), block(b'[A28S]')
    trace = api['trace'](full, client)
    assert not trace['clock']['conditional_cautions']
    seq = api['groups'](client)
    return dict(interval=sha, owners=[
        inspect(api, full, link, client, server, seq, s) for s in sorted(api['slots'])])


if __name__ == '__main__':
    archive = Path(sys.argv[1])
    assert meta(archive.read_bytes())['sha256'] == 'c6162e30a959136ee9415e80062bef58e639ca91d0e32400e1e9fcd39adc15a2'
    sys.path.insert(0, str(archive.resolve()))
    api = dict(__name__='trace41')
    with zipfile.ZipFile(archive) as z:
        exec(compile(z.read('__main__.py'), 'trace41', 'exec'), api)
    print(json.dumps(check(api, Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4])))
