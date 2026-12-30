"""Fixed E0665 failure witness and local measurements. Never certifies full coverage."""
import hashlib
import math
from pathlib import Path
import struct
import sys
from collections import defaultdict

if not __debug__:
    raise RuntimeError('Assertions required')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'x73'))
from clock73 import (SLOTS, analyze, block, capture, counters, infer, inputs,
                     measured, number as f, timeline, tracks, verify, word)
from continuity import compare, residual

def rounded(x):
    return struct.unpack('f',struct.pack('f',x))[0]


def inner(a,b):
    v=0
    for x,y in zip(a,b,strict=True):
        v=rounded(v+rounded(x*y))
    return v


def blend(a,b,t):
    return [rounded(x+rounded(t*rounded(y-x))) for x,y in zip(a,b,strict=True)]


def replay(row):
    # Independent round-to-float replay of the three logged q,p lanes.
    a,b,end=row[20:48],row[48:76],row[76:]
    if not row[8]:
        assert end==a and not any(b)
        return
    t=f(row[17])
    for n in (7,14,21):
        l,r=[list(map(f,v[n:n+7])) for v in (a,b)]
        sign=-1 if inner(l[:4],r[:4])<0 else 1
        q=blend(l[:4],[sign*x for x in r[:4]],t)
        length=rounded(math.sqrt(inner(q,q)))
        expected=list(map(word,[x/length for x in q]+blend(l[4:],r[4:],t)))
        assert expected==end[n:n+7], (row[0],row[4],n,expected,end[n:n+7])


def examine(data):
    s,c=[capture(data,k) for k in (b'[A38S]',b'[A38C]')]
    pivots=[k for k in s if s[k][4]&9==9]
    assert sorted(k[0] for k in pivots)==SLOTS
    absent=(141,1,63350)
    assert set(pivots)-set(c)=={absent}
    assert {k for k in c if c[k][4]&9==9}==set(pivots)-{absent}
    # The seven-owner test must still fail at the absent client key.
    try:
        inputs(data,SLOTS)
    except AssertionError as exc:
        assert exc.__traceback__.tb_next.tb_lineno==49
    else:
        raise AssertionError('unexpected coverage')
    a28=block(data,b'[A28C]',1,34,32768)
    assert all(r[:6]==c[tuple(r[:3])][:6] for r in a28)
    rows=block(data,b'[X71]',2,52,64)
    assert len(rows)==11
    bridge=[r for r in a28 if r[0]==141 and r[23]<=1193<=r[24]]
    assert len(bridge)==2
    assert [(r[2],r[20],r[21],r[22]) for r in bridge]==[(63300,2,63400,63300),(63400,3,63300,63400)]
    assert bridge[0][23:30]==bridge[1][23:30]
    assert bridge[0][23:25]==[1193,1193] and bridge[0][25]==bridge[0][26]
    assert infer(63300,63400,bridge[0][25])==63361
    assert not any(x[0]==141 for x in rows)
    assert bridge[0][4]==1 and bridge[1][4]==8
    assert len({r[27] for r in a28 if r[0]==141 and 1192<=r[23]<=1194})==3
    primary={}
    for r in a28:
        key=tuple(r[:3])
        if key not in pivots and r not in bridge:
            continue
        assert r[20] in (1,2,3) and r[22]==key[2]
        assert r[23]==r[24] and r[29]==1
        assert r[25]==r[26] and r[27]==r[28]
        if r[20]==1:
            assert r[21]==r[25]==0
        else:
            peer,=[p for p in a28 if p[:2]==r[:2] and p[2]==r[21] and
                   p[21]==key[2] and p[20]==5-r[20] and p[23:30]==r[23:30]]
            assert peer[3]==r[3] and peer[22]==peer[2] and (peer[2]>key[2])==(r[20]==2)
        for t in (r[2],r[21]):
            if t:
                u=key[:2]+(t,)
                assert s[u][:5]==c[u][:5] and s[u][7:]==c[u][7:]
        if key in pivots:
            assert (key,r[23]) not in primary
            primary[key,r[23]]=r
    for k in set(pivots)-{absent}:
        assert sum(key==k for key,frame in primary)==c[k][6]
    windows=counters(data)
    # A30C validates the true 63300 side of the bracket, never the missing 63350.
    framekeys=primary.copy()
    framekeys[((141,1,63300),1193)]=bridge[0]
    totals=verify(windows,framekeys)
    print('FULL=FAIL missing',absent,'bracket=63300/63400 render=63361 counters',totals['total'])
    observed={measured(x):x for x in rows}
    assert len(observed)==len(rows) and observed.keys()==primary.keys()
    analyze(primary,rows)
    timeline(primary,windows,observed)
    byslot=defaultdict(list)
    for x in rows:
        replay(x)
        assert x[12:15]==[1,18,19]
        byslot[x[0]].append(x)
    for key in sorted(pivots):
        slot,generation,tick=key
        gaps=tracks(s,c,key)
        assert generation==1
        for dt,expected in [(-1450,{229:(.034090910106897354,1.)}),
                            (-50,{229:(.9886367321014404,1.)}),
                            (0,{229:(1.,1.),273:(.06000000238418579,.001)}),
                            (50,{273:(.12000000476837158,1.)}),(800,{273:(1.,1.)})]:
            row=s[(slot,generation,tick+dt)]
            assert {f(row[127+i]):(row[67+i],row[7+i]) for i in range(60)
                    if f(row[127+i]) in (229,273)}=={k:(word(p),word(w)) for k,(p,w) in expected.items()}
        phase=[]
        for clip in (229,273):
            i,=[i for i in range(60) if f(s[key][127+i])==clip]
            phase.append(f(s[key][67+i]))
        assert phase[0]==1 and 0<phase[1]<1
        seq=byslot[slot]
        assert [x[10] for x in seq]=={141:[],222:[1],224:[1,2]}.get(slot,[3,2])
        result=[slot,tick,phase,[len(gaps[k]) for k in (229,273)],
                [(x[4],x[3],x[10],round(f(x[17]),3),x[76]) for x in seq]]
        if len(seq)==2:
            d=compare(*seq)
            assert d['kind'] in ('advance','single_boundary')
            assert seq[0][76]!=seq[1][76]
            result.extend([d['kind'],d['elapsed_ms'],d['skipped_endpoint'],d['displacement']])
        print(*result)
    assert sum(bool(row[8]) for row in rows)==9
    residuals=[p for row in rows for p in (residual(row) or [])]
    print('max errors',*(max(col) for col in zip(*residuals)))
    for index in (83,94,103):
        broken=rows[0][:]
        broken[index]^=1
        try:
            replay(broken)
        except AssertionError:
            continue
        raise AssertionError('changed transform accepted')


if __name__=='__main__':
    data=Path(sys.argv[1]).read_bytes()
    assert len(data)<=2**24
    assert hashlib.sha256(data).hexdigest()=='51e14faa61491bdbeab5d7d177b044d42095e5eb64aeab9ae5d354f79ce7a919'
    examine(data)
