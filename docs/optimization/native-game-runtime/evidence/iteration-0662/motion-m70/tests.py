from geometry import BODY, PLAYER, END, Fraction, word, distance, partition

ZERO = ','.join(['00000000']*3)


def stream(next_move):
    lines = []
    cmd = move = step = spawn = i = 0

    def event(k, f, pos=ZERO):
        nonlocal cmd, move, step, spawn, i
        i += 1
        if k == 1:
            spawn = 1
        if k in (3,4):
            cmd += 1
            step = 0
        if k == 5:
            move += 1
        if k == 12:
            step += 1
        t = 200 + f*50
        lines.append(f'[M67] i={i} k={k} t={t} f={f} s={spawn} c={cmd} m={move} j={step} '
                     f'time={t},{t-10} n=0 a=0 e=-1,0,0,0,0 mask=0,0,0 tr=0,00000000,0 pv={pos},{ZERO}')
        if k == 2:
            spawn = 0

    def cut(n):
        lines.append(f'[M67] end={n} f={19+n} h={1150+50*n} epoch=1 player=2 rows={i} issue=0 grant=0')

    def pm(f, pos):
        for k in (3,5,12,13,22,23,14,6,7,11):
            event(k, f, pos if k in (14,6,7,11) else ZERO)

    event(1,18)
    pm(18, BODY)
    event(2,18)
    pm(19, PLAYER)
    cut(0)
    pm(19, END)
    if next_move:
        pm(20, ZERO)
    else:
        event(4,20)
    cut(1)
    return lines


def reject(fn, data):
    try:
        fn(data)
    except ValueError:
        return
    raise AssertionError('unsafe acceptance')


if not __debug__:
    raise RuntimeError('Assertions required')
q = distance(BODY, PLAYER)
assert q['xy2'] == 3079250 and q['delta'][:2] == (-1285,-1195)
assert q['xy2_bound'] < Fraction(332,1000)
assert distance(PLAYER, END)['delta'] == (0,0,36)
assert distance(PLAYER, PLAYER)['bits_equal']
signed = distance(ZERO, '80000000,00000000,00000000')
assert not signed['bits_equal'] and signed['delta'] == (0,0,0)
near = distance(PLAYER, PLAYER.replace('c4838000','c4838001'))
assert near['delta'][0] == -near['eps'][0] == -Fraction(1,8192) and not near['bits_equal']
assert word('00000001') == (Fraction(2)**-149,Fraction(2)**-150)
for invalid in ('7f800000','7fc00000','1'):
    reject(word, invalid)
rows = stream(False)
out = partition(rows)
assert out['earlier']['last_ps']['origin'] == BODY
assert out['first']['last_ps']['origin'] == PLAYER
assert out['late_first']['last_ps']['origin'] == END
assert out['next']['last_ps'] is None and out['elapsed_ms'] == 50
assert partition(stream(True))['next']['last_ps']['origin'] == ZERO
assert partition(rows[:-2]+[rows[-1].replace('rows=33','rows=32')])['next']['events'] == 0
assert partition([s.replace('t=1200','t=1210').replace('h=1200','h=1210') for s in rows])['elapsed_ms'] == 60
for bad in (rows[:-1], rows+rows, [], [s.replace('player=2','player=3') if 'end=1' in s else s for s in rows],
            [s.replace('t=1200','t=1199') for s in rows],
            [s.replace(PLAYER,'7fc00000,00000000,00000000') for s in rows],
            [s.replace('t=1150 f=19','t=1100 f=18') if 'i=14 ' in s else s for s in rows]):
    reject(partition, bad)
print('E0659 geometry, finite precision, four time buckets, missing and actual zero, malformed streams passed')
