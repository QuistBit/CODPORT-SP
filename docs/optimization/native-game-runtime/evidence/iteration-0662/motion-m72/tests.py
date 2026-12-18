from contacts import report


def stream():
    # Projected fields, synthetic. A native insert, exported once, followed by two call sites.
    lines = [
        '[X42] start f=19 h=1150 slot=12 epoch=8 grant=0',
        '[E0659] actor h=1150 slot=12 serial=6 grant=0',
        '[E0659] plan h=1150 slot=0 gen=4 serial=5 life=1 grant=0',
        '[M59] f=19 h=1150 slot=12 sample=1 end=1 grant=0',
        '[M66] f=19 h=1150 slot=12 ai1=3 issue=0 reads=1 moves=1 ends=1 user=1150,0,1150,1100 pm=1150,1150,1100,0,1,0,0 returned=1150,1 full=0 actors=4 intersect=4 grant=0',
        '[M65] f=19 now=1150 slot=12 epoch=8 issue=0 player=1 retire=0 during=0 pm=1 returned=1 impact=1 unique=1 callback=2 trigger=0 pairs=1 noCompletion=2 history=unknown grant=0']
    i = 0
    for phase in (0,1):
        m = phase+1
        t = 1150+phase*50
        events = [1,3,5,12,13,22,20,21,23,17,14,6,7,8,9,10,11,2] if not phase else [4,5,12,13,14,6,7,11]
        for k in events:
            i += 1
            j = int(k not in (1,3,4,5))
            peer = '12,2,3,6,1' if k in (20,21,17,8,9,10) else '-1,0,0,0,0'
            n = int(not phase and k in (21,17,14,6,7,8,9,10,11))
            tr = int(k in (20,21))
            ps = t if k in (14,6,7,8,9,10,11,2) else t-50
            time = '0,0' if k==21 else f'{t},{ps}'
            lines.append(f'[M67] i={i} k={k} t={t} f={19+phase} s={1-phase} c={m-int(k==1)} '
                         f'm={m-int(k in (1,3,4))} j={j} time={time} n={n} a={int(k in (4,23))} '
                         f'e={peer} mask=1,4,4 tr={tr},00000000,0 pv='+','.join(['00000000']*6))
        lines.append(f'[M67] end={phase} f={19+phase} h={t} epoch=8 player=5 rows={i} issue=0 grant=0')
        if not phase:
            lines.append('[E0659] held h=1150 f=19 slot=12 start=1 rc=1 after=1 miss=0 grant=0')
    return lines


def reject(data):
    try:
        report(data)
    except ValueError:
        return
    raise AssertionError('unsafe acceptance')


if not __debug__:
    raise RuntimeError('Assertions required')
lines = stream()
out = report(lines)
assert out['prefix']['noCompletion']==2 and out['prefix']['player_gen_at_plan']==4
assert out['first']['callback_sites']==2 and out['next']['impact_pairs']==0
impact, = out['first']['moves'][0]['impacts']
assert (impact['native_i'],impact['source_i'],impact['i'])==(8,10,14)
only = [l for l in lines if l.startswith('[M67]')]
assert report(only)['prefix'] is None
cmd = [l for l in lines if ' f=20 ' not in l or ' k=4 ' in l or ' end=1 ' in l]
cmd[-1]=cmd[-1].replace('rows=26','rows=19')
assert report(cmd)['next']['impact_pairs'] is None
reject(lines[:-1])
reject(lines+lines)
reject(lines[1:])
for tag, old, new in (('[E0659] plan','serial=5','serial=7'),('[M65]','unique=1','unique=0'),
                      ('[M66]','returned=1150,1','returned=1150,0'),(' i=8 ','12,2,3','12,4,3'),
                      (' i=16 ','k=10','k=9'),(' i=14 ','c=1','c=2'),(' i=10 ','12,2,3','12,2,4'),
                      ('[E0659] held','after=1','after=0'),(' i=14 ','n=1','n=0'),(' i=2 ','a=0','a=1'),(' i=19 ','a=1','a=0')):
    bad=[line.replace(old,new) if tag in line else line for line in lines]
    assert bad != lines
    reject(bad)
print('native export, impact, both sites, empty move, missing move, absent prefix, 14 refusals passed')
