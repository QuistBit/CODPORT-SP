"""Cross-check paired x86 state and the shared movement proposal at each step."""
from pathlib import Path
import json,hashlib
w=Path(__file__).resolve().parent
r=json.loads((w/'original.json').read_bytes())
d=Path('docs/optimization/native-game-runtime/evidence/iteration-0442')
p=json.loads((d/'original.json').read_bytes())
assert r['game']==p['game'] and r['cgame']==p['cgame']
assert r['driver_lf']==hashlib.sha256((d/'original.py').read_bytes().replace(b'\r\n',b'\n')).hexdigest()
assert r['summary']==dict(cases=162,errors=18,series=29,steps=2016,angle_traces=36,corrections=30)
out=iter((w/'plain.txt').read_text(encoding="utf-8-sig").splitlines())
cases=set()
n=drop=corrections=dead_crouch=0
for j,row in enumerate(r['matrix']):
    mode,old,want,blocked,held,idx=row
    cases.add(tuple(row[:5]))
    reference=r['series'][idx]
    if reference is None:
        assert mode==1 and not held and blocked&3==3
        assert next(out)==str(j)+' drop'
        drop+=1
        continue
    assert len(reference)==14
    corrections+=bool(reference[0][8])
    for t,s in enumerate(reference,1):
        a=next(out).split()
        got=[int(a[2]),int(a[3]),bytes.fromhex(a[4])[::-1].hex()]+list(map(int,a[5:]))
        expected=s[:9]
        if mode==5 and want==1:
            assert expected[7]==got[7]==32768
            dead_crouch+=1
        assert [int(a[0]),int(a[1])]==[j,t] and got==expected,(j,row,t,got,expected)
        assert s[9]==(2 if mode==1 and old==2 and not held else 0)
        n+=1
held=json.loads((w/'held.json').read_bytes())
other=json.loads((w/'held24.json').read_bytes())
assert len(held)==len(other)==72
assert sum(a!=b for a,b in zip(held,other))==12
for j,pair in enumerate(zip(held,other)):
    wide,narrow=pair
    assert wide[:7]+wide[8:]==narrow[:7]+narrow[8:] and wide[7]-narrow[7] in (0,1)
    for row in pair:
        a=next(out).split()
        assert a[:2]==['held',str(j)]
        got=[int(a[2]),int(a[3]),bytes.fromhex(a[4])[::-1].hex()]+list(map(int,a[5:]))
        assert got==row[4:],(j,row,got)
consumer=json.loads((w/'consumer.json').read_bytes())
assert consumer['cgame']==r['cgame']
assert consumer['events']==[[e,t,None if t else str(e-140)] for t in (0,1,2,-1) for e in (140,141,142)]
assert next(out,None) is None and (len(cases),n,drop,corrections,dead_crouch)==(162,2016,18,30,84)
engine=json.loads((w/'engine.json').read_bytes())
assert engine['engine']==json.loads((d.parent/'iteration-0441/original.json').read_bytes())['engine']
assert engine['words']==[[cw,0x23f|(cw&0xc00)] for cw in (0x7f,0x27f,0x37f,0x77f,0xb7f,0xf7f)]
print('PASS',len(cases),n,drop,corrections,dead_crouch)
