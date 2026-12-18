from verify import root, inspect
import sys, runpy
if not __debug__:
    raise RuntimeError('Assertions required')
sys.path.insert(0,str(root/'motion-m77'))
f=runpy.run_path(str(root/'motion-m77'/'tests.py'))
rows=[]
for l in f['sample']([10],10):
    l=l.replace('slot=12 ','slot=178 ').replace('outer=12 ','outer=178 ').replace('e=12,2,','e=178,2,')
    l=l.replace('12,5,12,2,6','12,5,178,2,6')
    if l.startswith('[M48] '): l+=' ai=1 stamp=19'
    if l.startswith('[M66] '): l+=' real=1 ever=4 linked=4 eligible=4'
    if l.startswith('[X42] start '): l+=' session=1'
    rows.append(l)


def swap(a,b,src=rows):
    data=[l.replace(a,b) for l in src]
    assert data!=src
    return data


def reject(data):
    try:
        inspect(data)
    except ValueError:
        return
    raise AssertionError('unsafe acceptance')


r=inspect(rows)
assert r['complete'] and r['touch']['windows']['first'][0]['returned']==[10]
assert not r['windows']['earlier']['observed_pm'] and r['windows']['earlier']['impact_pairs'] is None
assert r['windows']['next']['impact_pairs']==0
earlier=[l.replace('t=1150 f=19','t=1100 f=18') if l.startswith('[M67] i=') else
         l.replace('pm=1150,','pm=1100,').replace('user=1150,','user=1100,') for l in rows]
r=inspect(earlier)
assert r['windows']['earlier']['impact_pairs']==1 and r['windows']['first']['impact_pairs'] is None
assert r['visit']['first_pm_ps_equal'] is None
# A valid pair of cuts with a command, no PM, and no new events after end=0.
minimal=[]
for l in rows:
    if l.startswith('[M65] '):
        l='[M65] f=19 now=1150 slot=178 epoch=8 issue=0 order=8 actor=3 player=1 retire=0 during=0 pm=0 returned=0 impact=0 unique=0 callback=0 trigger=0 pairs=0 first=0,0,0,0,0,0 noCompletion=0 history=unknown grant=0'
    if l.startswith('[M66] '):
        l='[M66] f=19 h=1150 slot=178 ai1=3 issue=0 reads=1 real=1 moves=0 ends=0 user=1150,0,1150,1100 pm=0,0,0,0,0,0,0 returned=0,0 full=0 actors=0 linked=0 intersect=0 ever=0 eligible=0 grant=0'
    if l.startswith('[M67] i='):
        if ' k=2 ' in l:
            l=l.replace('m=1 j=1','m=0 j=0').replace(l.split()[1],'i=3')
        elif not (' k=1 ' in l or ' k=3 ' in l):continue
        l=l.replace('mask=1,4,4','mask=0,0,0')
    if l.startswith('[M67] end='):
        l=' '.join(('rows=3' if x.startswith('rows=') else x) for x in l.split())
    minimal.append(l)
assert all(z['impact_pairs'] is None for z in inspect(minimal)['windows'].values())
for a,b in [('session=1','session=0'),('ever=4','ever=0'),('eligible=4','eligible=0'),
            ('linked=4','linked=0'),('real=1','real=0'),('life=1','life=0'),
            ('stamp=19','stamp=0'),('ai=1 stamp','ai=0 stamp'),('issue=0','issue=1'),
            ('e=-1,0,0,0,0','e=-1,7,0,0,0'),('e=178,2,3,6','e=178,0,3,6')]:
    reject(swap(a,b))
for gen in ('3','-1'):
    reject([l.replace('e=178,2,3,6','e=178,'+gen+',3,6') if ' k=20 ' in l else l for l in rows])
reject(rows[:-1])
reject(rows+rows)
print('M81 earlier and first, absent PM and empty moves, 15 refusals passed')
