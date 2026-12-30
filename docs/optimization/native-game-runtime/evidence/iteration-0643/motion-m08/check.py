"""M08 finite empty-path distance audit. No game inputs required by default."""
import hashlib
import json
import math
from pathlib import Path
import sys

DIGEST = '9d6ec0750ee07602711169210e52d52b8dbc9e880b4c0e3c73016276a0131f1d'
# Relative offsets preserve the measured differences. No map origin is required.
OLD = (80.9942626953125, 65.5184326171875, -17.066730499267578)
ONE = (-60.0057373046875, -311.4815673828125, 17.565608978271484)
TWO = (1100.9942626953125, -111.4815673828125, 80.56560897827148)
ZERO = (0, 0, 0)


def require(ok):
    if not ok:
        raise ValueError('inconsistent observation')


def assess(delta, radius=512, square=262144):
    x, y, z = delta
    require(all(map(math.isfinite, (*delta, radius, square))))
    require(radius >= 0 and radius**2 == square)
    xy2 = x*x + y*y
    return dict(xy=round(math.sqrt(xy2), 6), dz=round(abs(z), 6),
                lateral=xy2 <= square, vertical=z*z <= 6400,
                inside=xy2 <= square and z*z <= 6400)


def select(start, native, origin, assignment, target):
    # This is an evidence check specific to this sample, not a navigation rule.
    require(start == native == origin and assignment == 2 and target == TWO)
    return assess(tuple(g-s for s, g in zip(start, target)))


def replay(path):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == DIGEST)
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'motion-m07'))
    from observe import parse
    lines = data.decode('utf8', errors='replace').splitlines()
    rows = [parse(line) for line in lines if '[M07 ' in line]
    require(''.join(r['tag'] for r in rows) == 'VIPAIPAVIPAIPAIPA')
    require([(r['node'], r['task']) for r in rows if r['tag']=='V'] == [(1007,606),(996,606)])
    origin = None
    samples = [(1,0,0,0), (1,1,1,1007), (2,0,1,1007), (2,1,2,996), (2,2,2,996)]
    host = [r for r in rows if r['tag'] != 'V']
    for n, (idx,stage,num,node) in enumerate(samples):
        i,p,a = host[n*3:n*3+3]
        require(all((r['id'],r['stage']) == (idx,stage) for r in (i,p,a)))
        require((i['clock'],i['slot'],i['birth'],i['epoch'],i['lease']) == (471,178,1,1,1))
        require((i['assignment'],i['node'],i['assigned']) == (num,node,int(bool(num))))
        require(not any(p[k] for k in ('path','cursor','claim','chain','destination','active','adopted','length','moving')))
        require((p['radius']['value'],p['square']['value'],p['inRange']) == (512,262144,1))
        def vec(key):
            return tuple(p[key+c]['value'] for c in 'XYZ')
        if origin is None:
            origin = vec('world')
        require(origin == vec('world') == vec('native'))
        for key,expected in [('raw', OLD), ('goal', (None,ONE,TWO)[num])]:
            if expected is not None:
                require(tuple(v-s for v,s in zip(vec(key),origin)) == expected)
    observed = []
    for line in lines:
        if '[E0644 CTRL]' not in line:
            continue
        r = dict(pair.split('=',1) for pair in line.split() if '=' in pair)
        if r['slot']=='178' and r['clock'] in ('471','472') and r['after']=='1':
            observed.append(tuple(int(r[k]) for k in 'clock serial number node path moving current resumed'.split()))
    require(observed == [(471,1,2,996,0,0,9,0),(472,1,2,996,0,0,4,1)])
    return dict(sha256=DIGEST, samples=len(samples), resumed=472)


def check():
    require(assess(OLD)['inside'] and assess(ONE)['inside'])
    actual = select(ZERO,ZERO,ZERO,2,TWO)
    require(not actual['lateral'] and not actual['vertical'])
    require(assess((512,0,80))['inside'])
    require(not assess((512.00006103515625,0,80))['inside'])
    require(not assess((512,0,80.00000762939453))['inside'])
    invalid = [lambda: select(ONE,ZERO,ZERO,2,TWO), lambda: select(ZERO,ONE,ZERO,2,TWO),
               lambda: select(ZERO,ZERO,ZERO,1,ONE), lambda: select(ZERO,ZERO,ZERO,2,OLD),
               lambda: assess(TWO,512,512), lambda: assess((0,0,math.nan))]
    for f in invalid:
        try:
            f()
        except ValueError:
            continue
        raise RuntimeError('invalid case accepted')
    return dict(raw=assess(OLD), first=assess(ONE), final=actual, rejected=len(invalid), edges=3)


if __name__ == '__main__':
    result = check()
    if len(sys.argv) > 1:
        result['evidence'] = replay(Path(sys.argv[1]))
    print(json.dumps(result, indent=2))
