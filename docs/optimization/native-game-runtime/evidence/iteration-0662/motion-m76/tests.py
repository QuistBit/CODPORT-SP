from visit import visit, gate, work
import runpy, sys

if not __debug__:
    raise RuntimeError('Assertions required')
sys.path.insert(0,str(work/'motion-m72'))
stream=runpy.run_path(str(work/'motion-m72'/'tests.py'))['stream']
rows=stream()
for i,l in enumerate(rows):
    if l.startswith('[X42] start'):
        rows[i]+=' p=1100'
    if l.startswith('[E0659] actor'):
        rows[i]+=' count=1 queries=7 team=1'
    if l.startswith('[E0659] plan'):
        rows[i]+=' enemy=0 favorite=0 team=2'
    if l.startswith('[M59]'):
        rows[i]+=' chosen=0 order=1234 history=unknown dispatch=unconfirmed physical=unavailable provider=0 joined=0 x52=0 contactRc=43'
rows.insert(1,'[M48] t=1150 prev=1100 frame=19 epoch=8 outer=12 slot=12 serial=6 gen=2 role=1 status=7 valid=1 grant=0')
zero='00000000,00000000,00000000'
rows.insert(4,f'[E0659] input h=1150 body=42480000,00000000,00000000 target={zero} ps={zero} threshold=3f000000 fov=3f000000 limit=40800000 grant=0')
rows.insert(5,f'[E0659] result h=1150 eye={zero} forward=3f800000,00000000,00000000 end=bf800000,00000000,00000000 fog=40800000 issued=0 queries=7 observed=7 stamp=1150 chosen=0 visible=0 delayed=1 score=-2147483647 grant=0')
i=next(i for i,l in enumerate(rows) if l.startswith('[E0659] held'))
rows.insert(i+1,'[X42] finish slot=12 p=1100 h=1150 f=19 visits=1 inuse=1 grant=0')
def swap(a,b,source=rows):
    result=[l.replace(a,b) for l in source]
    assert result!=source
    return result


def reject(data):
    try:
        visit(data)
    except ValueError:
        return
    raise AssertionError('unsafe acceptance')


r=visit(rows)
assert r['reason']=='outside_fov' and r['visibility'] is None and r['first_pm_ps_equal']
assert r['contacts']['first']['slot_pairs'][0]['same_identity']
assert r['contacts']['next']['slot_pairs']==[] and r['contacts']['next']['all_pairs']==0
assert not r['x52_held']
held=swap('physical=unavailable provider=0 joined=0 x52=0 contactRc=43',
          'physical=held provider=2 joined=1 x52=1 contactRc=49 far=1 noNear=1 sources=1 actors=1 pxy=451c4000 index=allDistant targetSerial=5 rowTime=1150 blocks=0 miss=1')
assert visit(held)['x52_held']
assert visit(swap('fog=40800000','fog=3f000000'))['reason']=='limit_or_fog'
assert visit(swap('threshold=3f000000','threshold=00000000',swap('visible=0','visible=1')))['projected_visible']==1
trace=rows[:5]+['[E0659] refused spawn native6A2B0 entry would require an ENGINE trace: observer=12 target=0 index=0 now=1150',rows[i].replace('rc=1','rc=-15')]
assert visit(trace)['trace_required'] and visit(trace)['contacts'] is None
reject(swap('targetSerial=5','targetSerial=7',held))
reject(swap('x52=1','x52=0',held))
reject(swap('pxy=451c4000','pxy=451c4001',held))
reject(swap('score=-2147483647','score=0',held))
reject([l for l in rows if not l.startswith(('[M67]','[M65]','[M66]'))])
reject(rows+rows)
reject(rows[:-1])
for a,b in [('gen=2','gen=3'),('order=1234','order=1324'),('observed=7','observed=8'),
            ('visible=0','visible=1'),('issued=0','issued=1'),('visits=1','visits=2'),
            ('stamp=1150','stamp=1100'),('end=bf800000','end=3f800000'),('k=13','k=22')]:
    reject(swap(a,b))
print('M76 scope, projected threshold, fog, trace refusal, two contacts windows, X52 held and 16 refusals passed')
