"""M70. One complete M67 text stream. E0659 is a separate numerical reference."""
from fractions import Fraction
from pathlib import Path
import hashlib
import json
import re
import runpy
import sys

CHECK = Path(__file__).resolve().parent.parent/'motion-m67'/'check.py'
if hashlib.sha256(CHECK.read_text(encoding='utf8').encode()).hexdigest() != 'b60533221057d080909d38d8bac528169dac563cdd719fd2c10b5934fc30acab':
    raise ValueError('M67 checker version')
verify = runpy.run_path(str(CHECK))['check']
BODY = '43690000,448ce000,40abc3e0'
PLAYER = 'c4838000,c2880000,c336df58'
END = 'c4838000,c2880000,c312df58'


def word(x):
    if not re.fullmatch('[0-9a-fA-F]{8}', x):
        raise ValueError('binary32 word')
    v = int(x, 16)
    e = (v >> 23) & 255
    if e == 255:
        raise ValueError('nonfinite')
    step = Fraction(2)**(max(1, e)-150)
    mant = (v & 0x7fffff) + (0x800000 if e else 0)
    return (-1 if v >> 31 else 1)*mant*step, step/2


def vector(s):
    if len(s.split(',')) != 3:
        raise ValueError('xyz')
    return [word(x) for x in s.split(',')]


def distance(a, b):
    # Exact on recorded values. Bound only under independent nearest rounding.
    delta, eps = zip(*[(y-x, ex+ey) for (x, ex), (y, ey) in zip(vector(a), vector(b))])
    return dict(bits_equal=a.lower()==b.lower(), delta=delta,
                xy2=sum(x*x for x in delta[:2]), eps=eps,
                xy2_bound=sum(2*abs(x)*t+t*t for x, t in zip(delta[:2], eps)))


def partition(lines):
    lines = [l.strip() for l in lines]
    ends = verify(lines)['ends']
    left, right = [(int(r['f']), int(r['h'])) for r in ends]
    if right[1] <= left[1]:
        raise ValueError('non-increasing host time')
    result = dict(epoch=ends[0]['epoch'], player=ends[0]['player'],
                  first_cut=left, next_cut=right, elapsed_ms=right[1]-left[1])
    groups = {name:dict(events=0, moves=[], last_ps=None)
              for name in ('earlier','first','late_first','next')}
    after = False
    last = None
    move = None
    spawn = None
    for line in lines:
        if not line.startswith('[M67]'):
            continue
        r = dict(token.split('=',1) for token in line.split()[1:])
        if 'end' in r:
            key = int(r['f']), int(r['h'])
            after = True
        else:
            key = int(r['f']), int(r['t'])
        f, t = key
        if last and ((f == last[0] and t != last[1]) or (f > last[0] and t <= last[1])):
            raise ValueError('inconsistent frame time')
        last = key
        if 'end' in r:
            continue
        name = ('late_first' if key == left else 'next') if after else (
            'first' if key == left else 'earlier')
        g = groups[name]
        g['events'] += 1
        k = int(r['k'])
        if k == 1:
            if spawn is not None:
                raise ValueError('second spawn')
            spawn = key
        if int(r['s']) and spawn != key:
            raise ValueError('spawn spans frames')
        if k in (1,2,3,4,21):
            continue
        pv = r['pv'].lower().split(',')
        for x in pv:
            word(x)
        if k == 5:
            move = dict(frame=key, command=int(r['c']), movement=int(r['m']), samples=[])
            g['moves'].append(move)
        if not move or key != move['frame']:
            raise ValueError('move spans frames')
        sample = dict(i=int(r['i']), k=k, j=int(r['j']), time=list(map(int,r['time'].split(','))),
                      origin=','.join(pv[:3]), velocity=','.join(pv[3:]))
        move['samples'].append(sample)
        if k == 11:
            g['last_ps'] = sample
            move = None
    result.update(groups)
    return result


if __name__ == '__main__':
    lines = Path(sys.argv[1]).read_text(encoding='utf8', errors='replace').splitlines()
    print(json.dumps(partition(lines), indent=2))
