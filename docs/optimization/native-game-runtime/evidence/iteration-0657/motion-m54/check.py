"""M54. Verify the three conditional M48 INIT scalars in one sealed console."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def number(word):
    return struct.unpack('<f', struct.pack('<I', word))[0]


def bits(value):
    return struct.unpack('<I', struct.pack('<f', value))[0]


def f32(value):
    return number(bits(value))


def orient(value):
    # The 24 x 24 bit product fits exactly in 53 bits. Truncate toward zero.
    return (int(value * number(0x43360b61)) & 65535) * (45 / 8192)


def turn(current, target, rate):
    delta = f32(target - current)
    while delta > 180:
        delta = f32(delta - 360)
    while delta < -180:
        delta = f32(delta + 360)
    limit = f32(number(rate) * 50)
    step = max(-limit, min(limit, delta))
    return f32(current + step), delta, step


def calculate(goal, world, pair):
    # Return first *numeric* stop, after M44_OWNER..POSE are assumed satisfied.
    mag = goal & 0x7fffffff
    if 0 < mag < 0x800000 or mag > 0x49742400 or world & 0x7fffffff > 0x49742400:
        return 5, None
    target = orient(number(goal))
    body = turn(number(world), target, 0x3ecccccd)
    mag = bits(body[0]) & 0x7fffffff
    if 0 < mag < 0x800000 or mag > 0x49742400:
        return 5, None
    if any(w & 0x7fffffff > 0x45610000 for w in pair):
        return 6, None
    turns = [body, turn(number(pair[0]), 0, 0x3f4ccccd),
             turn(number(pair[1]), target, 0x3f4ccccd)]
    return 7, dict(target=target, delta=[d for _, d, _ in turns],
                   step=[s for _, _, s in turns],
                   projected=[bits(orient(v)) for v, _, _ in turns])


FORMAT = ('[M48] t=%d outer=%u slot=%u role=%d serial=%llu status=%d '
          'input=%08x,%08x base=%08x,%08x,%08x world=%08x goal=%08x '
          'clock=%d,%d,%llu,%llu,%llu bodyTick=%d valid=%d projected=%08x,%08x,%08x grant=0')
EXTRA = ' prev=%d frame=%d ai=%d handle=%d mod=%d epoch=%llu gen=%u stamp=%llu'
OPEN = b'------- Game Initialization -------'
CLOSE = b'==== ShutdownGame ===='


def parse(line):
    fields = line.decode('ascii').split(' ')
    layout = FORMAT if len(fields) == len(FORMAT.split()) else FORMAT + EXTRA
    require(len(fields) == len(layout.split()), 'field count')
    result = {}
    for value, spec in zip(fields, layout.split()):
        if '%' not in spec:
            require(spec == value, 'literal ' + spec)
            continue
        key, fmt = spec.split('=')
        require(value.startswith(key + '='), key)
        parts = value[len(key)+1:].split(',')
        require(len(parts) == len(fmt.split(',')), key + ' length')
        nums = []
        for tok, kind in zip(parts, fmt.split(',')):
            if kind == '%08x':
                require(re.fullmatch('[0-9a-f]{8}', tok), key + ' word')
                nums.append(int(tok, 16))
            else:
                require(re.fullmatch('0|-?[1-9][0-9]{0,19}', tok), key + ' integer')
                x = int(tok)
                lo, hi = {'%d': (-2**31, 2**31), '%u': (0, 2**32),
                          '%llu': (0, 2**64)}[kind]
                require(lo <= x < hi, key + ' range')
                nums.append(x)
        result[key] = nums if len(nums) > 1 else nums[0]
    return result


def verify(r):
    t, outer, slot, role = (r[k] for k in ('t', 'outer', 'slot', 'role'))
    require(t > 0 and 128 <= slot < 1024 and outer < 1024 and r['serial'], 'identity')
    require(role == (1 if outer == slot else 2), 'role')
    if 'frame' in r:
        require(r['frame'] > 0 and 0 <= r['prev'] == t - 50, 'physical frame')
        require(r['ai'] == 1 and r['handle'] >= 0, 'g_ai')
        require(r['stamp'] and r['gen'] and r['epoch'], 'allocation')
    status = r['status']
    require(status in (-2, -1, 1, 2, 3, 4, 5, 6, 7), 'status')
    require(r['valid'] == int(status == 7), 'valid')
    clock = r['clock'] + [r['bodyTick']]
    if status < 0:
        require(not any(clock + r['input'] + r['base'] + [r['world'], r['goal']]), 'failed read')
    if status >= 4:
        require(not any(clock), 'busy clock')
    if status != 7:
        require(not any(r['projected']), 'unpublished words')
    proof = dict(t=t, slot=slot, role=role, serial=r['serial'], status=status,
                 frame=r.get('frame'), prev=r.get('prev'), ai=r.get('ai'), grant=0)
    if status >= 5:
        stop, model = calculate(r['goal'], r['world'], r['input'])
        require(stop == status, 'numeric status')
        if model:
            require(r['projected'] == model['projected'], 'projected bits')
            model['projected'] = ['%08x' % w for w in model['projected']]
            proof.update(model)
    return proof


def audit(data, digest, tick, subject):
    require(hashlib.sha256(data).hexdigest() == digest.lower(), 'SHA256')
    opened = closed = False
    rows, seen = [], set()
    prior = None
    for n, line in enumerate(data.split(b'\n'), 1):
        line = line.removesuffix(b'\r')
        if OPEN in line:
            require(not opened and not closed and line.count(OPEN) == 1, 'multiple starts')
            opened = True
        if CLOSE in line:
            require(opened and not closed and line.count(CLOSE) == 1, 'shutdown')
            closed = True
        if b'[M48' not in line:
            continue
        require(opened and not closed, 'outside session')
        try:
            r = parse(line)
            proof = verify(r)
            identity = (r['slot'], r['serial'])
            require(identity not in seen, 'duplicate subject')
            seen.add(identity)
            if prior:
                require(r['t'] >= prior['t'], 'time reversal')
                same = r['t'] == prior['t']
                require(not same or r['outer'] > prior['outer'], 'cursor order')
                require(('frame' in prior) == ('frame' in r), 'mixed formats')
                if 'frame' in r:
                    require(r['epoch'] == prior['epoch'], 'epoch')
                    require(r['t']-prior['t'] == 50*(r['frame']-prior['frame']), 'timeline')
                    # A suspended GAME frame may resume on a later physical slice.
                    require(r['stamp'] >= prior['stamp'] + int(not same), 'slice reversal')
            prior = r
            rows.append(dict(line=n, **proof))
        except ValueError as exc:
            raise ValueError('line %d: %s' % (n, exc)) from exc
    selected = [r for r in rows if (r['t'], r['slot']) == (tick, subject)]
    require(len(selected) == 1, 'absent or ambiguous INIT')
    return dict(sha256=digest.lower(), checked=len(rows), init=selected[0], grant=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('console', type=Path)
    parser.add_argument('sha256')
    parser.add_argument('--tick', type=int, default=1150)
    parser.add_argument('--slot', type=int, default=178)
    args = parser.parse_args()
    try:
        report = audit(args.console.read_bytes(), args.sha256, args.tick, args.slot)
    except (OSError, ValueError) as err:
        sys.exit('M54 refused: %s' % err)
    print(json.dumps(report, sort_keys=True))
    sys.exit(0 if report['init']['status'] == 7 else 2)
