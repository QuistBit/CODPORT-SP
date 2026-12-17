"""Count distinct tracked insertions, never double-count two blend endpoints."""
from pathlib import Path
import sys,json
from collections import Counter
from itertools import islice
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'audio-a30'))
import read30 as q
def consume(lines,needed):
    lines=list(lines)
    proj=q.r.projection.join(lines,needed)
    cg=q.bins(lines,'C')
    assert cg['epoch']==proj['epoch'] and not cg['outside']
    _,server=q.r.projection.block(lines,b'[A28S]')
    _,client=q.r.projection.block(lines,b'[A28C]')
    keys={(s[0],s[2]) for s in server}
    totals=Counter();observed=Counter();blends=Counter()
    windows=cg['windows']
    for i,w in enumerate(windows):
        x=w['raw']
        assert i==0 or windows[i-1]['raw'][14]<x[13]
        for slot,v in w['owners'].items():
            assert v[9]==v[13] and v[13]<=v[8] and v[10]<=v[8]
            totals[slot]+=v[13]
    endpoint=both=0
    for row in client:
        slot,gen=row[:2]
        role,peer,_,first,last=row[20:25]
        assert cg['owners'][slot]==gen
        endpoint+=row[29]
        if role==3 and (slot,peer) in keys:
            both+=row[29]
            continue
        consumed=0
        for i,w in enumerate(windows):
            x=w['raw']
            n=min(last,x[14])-max(first,x[13])+1
            if n<=0:continue
            v=w['owners'][slot]
            observed[i,slot]+=n
            if role!=1:blends[i,slot]+=n
            assert observed[i,slot]<=min(x[2],v[13]) and blends[i,slot]<=v[10]
            consumed+=n
        assert consumed==row[29]
    count=sum(observed.values())
    assert endpoint==count+both
    return dict(records=len(client),endpoint_appearances=endpoint,tracked_inserts=count,
        paired_blends=both,accepted_v29=sum(totals.values()),other_v29=sum(totals.values())-count,
        window_counts=[[i,s,v,blends[i,s]] for (i,s),v in sorted(observed.items())])
def checks(w):
    # A28 fixture has four paired submissions and two single submissions, frames 1..6.
    raw=(w/'a28/matrix01/a.txt').read_bytes().splitlines()
    def build(submits=6,blends=4,gen=1,end=6):
        x=[100,110,6,6,6,901,0,0,10,0,0,6,10,1,end,9,9,9,7,2,33,6]+[0]*10
        v=[4,2,2,8,4096,2,2,120,6,submits,blends,240,6,submits]+[0]*17+[gen]
        rows=[[0,0]+x,[0,1]+v]
        return [b'[A30C] B 0 3 10000000 77']+[
            (f'[A30C] R {n+1} {i} {j} '+' '.join('%x'%u for u in row)).encode()
            for n,(i,j,*row) in enumerate(rows)]+[f'[A30C] E 2 0 {q.a.checksum(rows)} 0 1 0'.encode()]
    data=raw+build()
    value=consume(data,{141})
    assert value['tracked_inserts']==6 and value['paired_blends']==4 and value['other_v29']==0
    cases=[raw+build(**kw) for kw in [dict(submits=5),dict(blends=3),dict(gen=2),dict(end=5)]]
    for i,line in enumerate(data):
        if line.startswith((b'[A28C]',b'[A30C]')):
            cases.extend([data[:i]+data[i+1:],data[:i]+[line]+data[i:]])
    for lines in cases:
        try:consume(lines,{141})
        except (AssertionError,IndexError,ValueError,KeyError):continue
        raise AssertionError('false acceptance')
    return dict(synthetic=True,refusals=len(cases),result=value)
if __name__=='__main__':
    if len(sys.argv)==2:print(json.dumps(checks(Path(sys.argv[1]))))
    else:
        first,last=map(int,sys.argv[2:])
        assert 1<=first<=last
        with Path(sys.argv[1]).open('rb') as f:
            lines=[l for l in islice(f,first-1,last) if any(k in l for k in (b'[A27]',b'[A28',b'[A29]',b'[A30'))]
        q.receipt(lines,q.a.slots)
        print(json.dumps(consume(lines,q.a.slots)))
