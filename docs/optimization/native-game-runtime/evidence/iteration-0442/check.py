"""Cross-check the measured outputs from the original pair and the separate command component."""
import json,struct,hashlib
from pathlib import Path
w=Path(__file__).resolve().parent
def read(n):return json.loads((w/n).read_bytes())
r=read('original.json')
c=read('coupled.json')
d=Path('docs/optimization/native-game-runtime/evidence/iteration-0441')
p=json.loads((d/'original.json').read_bytes())
assert r['game']==p['game'] and c['cgame']==r['cgame']==p['cgame'] and c['engine']==p['engine']
assert c['driver_lf']==hashlib.sha256((d/'original.py').read_bytes().replace(b'\r\n',b'\n')).hexdigest()
assert r['summary']==dict(paired=15,selection_only=3,chain=[1,5,1,0],substeps=21,bound=19,observations=215,transition_observations=39)
rows=(w/'plain.txt').read_text(encoding="utf-8-sig").splitlines()
def equal(a,b):
    assert len(a)==len(b)
    for x,y in zip(a,b):
        if type(y)==int:assert int(x)==y,(x,y)
        else:assert struct.pack('<f',float(x))==struct.pack('<f',y),(x,y)
assert len(rows)==36 and len(r['rows'])==15
for j,t in enumerate(r['rows']):
    s=t['state']
    equal(rows[j].split(),[j,s['mode'],len(t['substeps']),s['time'],s['timer'],-1 if s['ground']==2047 else s['ground'],
        *s['axes'],s['lean'],*s['view'],*s['delta']])
    assert s['origin']==[11,22,33] and s['velocity']==[7,-8,9] and s['acc']==[1,2,3]
assert len(r['clips'])==12 and len(c['rows'])==6
for j in range(2):equal(rows[j+15].split()[1:],[j,*r['residual'][j][1:]])
for j,t in enumerate(r['clips']):equal(rows[j+17].split()[1:],t)
for j,t in enumerate(c['rows']):
    equal(rows[j+29].split()[1:],[j,t['lean']])
    assert t['angle_ms']==([t['prior_ms']]*2+[8]*3 if t['fixed'] else [20])
    assert t['steps']==t['bound']==(3 if t['fixed'] else 1)
    assert t['angles']==len(t['angle_ms']) and t['trap251']==int(t['mode']==1)
assert rows[-1]=='baseline 0' and r['rows'][4]['state']['lean']>0
print("PASS 15 command cases, 2 residual, 12 clip, 6 timed, baseline")
