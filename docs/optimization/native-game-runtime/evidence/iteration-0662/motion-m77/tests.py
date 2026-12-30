"""Pure text fixtures, built from the same complete M76 example."""
from touch import audit, base
import runpy, sys

if not __debug__:
    raise RuntimeError('Assertions required')
sys.path.insert(0,str(base))
fixture = runpy.run_path(str(base/'tests.py'))
rows = fixture['rows']


def sample(calls,flags,trigger=False):
    lines=[]
    n=0
    for line in rows:
        if line.startswith('[M65] '):
            extra=int(trigger)
            line=line.replace('callback=2','callback='+str(len(calls)+extra))
            line=line.replace('trigger=0','trigger='+str(extra)).replace('pairs=1','pairs='+str(1+extra))
            line+=f' actor=3 order={13+len(calls)+extra*2} first={11 if trigger else 12},{6 if trigger else 5},12,2,6,{flags}'
        if line.startswith('[M67] i='):
            k=int(line.split()[2][2:])
            if k in (9,10) and k not in calls:
                continue
            n+=1
            line='[M67] i='+str(n)+' '+' '.join(line.split()[2:])
        if line.startswith('[M67] end='):
            line=' '.join(('rows='+str(n) if x.startswith('rows=') else x) for x in line.split())
        lines.append(line)
    return lines


def reject(data):
    try:
        audit(data)
    except ValueError:
        return
    raise AssertionError('unsafe acceptance')


for calls,flags in [([],8),([],9),([10],10),([9,10],15),([9],15),([9,10],13)]:
    result=audit(sample(calls,flags))
    assert result['windows']['first'][0]['returned']==calls and result['effect'] is None
assert audit(sample([],10,True))['first_actor_pair']['site']==6
assert audit(fixture['trace'])['windows'] is None
for calls,flags in [([],10),([10],8),([9],8),([],13),([],0)]:
    reject(sample(calls,flags))
for old,new in [('order=13','order=14'),('12,5,12,2,6','13,5,12,2,6'),('12,5,12,2,6','12,5,12,3,6'),('12,5,12,2,6','12,6,12,2,6')]:
    reject([s.replace(old,new) for s in sample([],8)])
print('M77: six impact outcomes, trigger-first, missing sample and nine refusals passed')
