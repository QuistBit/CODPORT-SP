"""Join the paired spawn/command trace to GAME and CGAME component rows."""
from pathlib import Path
import json,hashlib
w=Path(__file__).resolve().parent
r=json.loads((w/'original.json').read_bytes())
d=Path('docs/optimization/native-game-runtime/evidence/iteration-0442')
prev=json.loads((d/'original.json').read_bytes())
assert r['game']==prev['game'] and r['cgame']==prev['cgame']
assert r['driver_lf']==hashlib.sha256((d/'original.py').read_bytes().replace(b'\r\n',b'\n')).hexdigest()
assert r['stock']==dict(mins=[-15,-15,0],maxs=[15,15,72],heights=[11,40,60,8],desired=60,eye=60,target=0)
assert r['custom']['heights']==[13,39,58,8] and r['custom']['eye']==r['custom']['desired']==58
assert [mode for mode,seq in r['rows']]==[1,1,5]
lines=iter((w/'wire-plain.txt').read_text(encoding="utf-8-sig").splitlines())
n=sentinels=0
for k,(mode,seq) in enumerate(r['rows']):
    for j,row in enumerate(seq):
        a,b,*actual=map(int,next(lines).split())
        assert (a,b)==(k,j)
        if not row[5]:
            assert not row[4] and actual[5]==60 and (mode==5 or row[2]==60)
            sentinels+=1
            actual[5]=0
        assert actual==row,(k,j,actual,row)
        n+=1
assert n==25 and sentinels==9
assert next(lines)=='input=16 live=12 noclip=2 dead=2 series=10/10/2 paired=194 transfers=226'
assert next(lines,None) is None
print('PASS',n,sentinels)
ordinary=json.loads((w/'ordinary.json').read_bytes())
assert len(ordinary)==8
for suffix in ['plain','prior']:
    lines=(w/('switch-'+suffix+'.txt')).read_text(encoding='utf-8-sig').splitlines()
    assert len(lines)==80
    for i,line in enumerate(lines):
        owner,j,mode,want,flags,top,eye,fit=map(int,line.split())
        assert (owner,j)==divmod(i,8)
        m,r,f,box,h,calls=ordinary[j]
        assert [mode,want,flags,eye]==[m,r,f,h]
        assert box[:2]==[15,15] and calls==([[15,15,72]] if j in (4,6,7) else [])
        assert top==(70 if suffix=='prior' and not m and not f else box[2])
        assert fit==((70 if suffix=='prior' else 72) if calls else 0)
print('PASS switch',len(ordinary),len(lines))
