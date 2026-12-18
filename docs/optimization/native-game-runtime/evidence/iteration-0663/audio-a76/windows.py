"""A76 GAME active slice exposure. A76 tick keys are optional, never inferred."""
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys
from collections import Counter

if not __debug__:
    raise RuntimeError('Assertions required')
HERE=Path(__file__).resolve().parent
A69=runpy.run_path(str(HERE.parent/'audio-a69/course.py'))
read=A69['read']


def decode(raw,hz,epoch,groups):
    packets=[]
    previous=end=short=0
    h=2166136261
    first=None
    for i,b in enumerate(raw.splitlines(True),1):
        if b'[A64]' in b and first is None:
            first=i
        if b'[A76' not in b:
            continue
        assert not end and (not previous or i==previous+1) and len(b)<448
        previous=i
        m=re.fullmatch(rb'\[A76\] ([RE]) ([0-9a-f ]+)\r?\n',b)
        assert m
        values=m[2].split(b' ')
        if m[1]==b'E':
            assert values==[str(x).encode() for x in (epoch,hz,len(packets),0,h)]
            end=i
            continue
        assert not short and values[0]==str(len(packets)+1).encode()
        assert 3<=len(values)<=49 and len(values)%2==1
        short=len(values)<49
        assert all(re.fullmatch(rb'0|[1-9a-f][0-9a-f]{0,7}',x) for x in values[1:])
        v=[int(x,16) for x in values[1:]]
        for x in v:
            h=((h^x)*16777619)&0xffffffff
        packets.extend(zip(v[::2],v[1::2]))
        assert len(packets)<=8192
    assert end and end+1==first and packets
    assert all(a[0]<=b[0] for a,b in zip(packets,packets[1:]))
    values={}
    offset=0
    for g in groups:
        rows=packets[offset:offset+g['calls']]
        offset+=g['calls']
        assert len(rows)==g['calls'] and (rows[0][0],rows[-1][0])==(g['first'],g['last'])
        local=Counter()
        for t,x in rows:
            local[t]+=x
        assert not local.keys() & values.keys()
        assert len(local)==g['ticks'] and max(local.values())==g['max_tick_ticks']
        assert sum(local.values())==g['sum_ticks'] and max(x for t,x in rows)==g['max_call_ticks']
        values.update(local)
    assert offset==len(packets)
    return values


def exposure(lo,hz,grid,groups,window,ticks,events):
    hi=lo+2000
    span=list(range(lo,hi,50))
    assert window[:5]==[lo,hi-50,40,40,40] and window[11]==40
    source={t:grid[t]['early']['source_ticks'] for t in span}
    assert all(0<=source[t]<=grid[t]['early']['phase_ticks'] for t in span)
    assert sum(source.values())<=window[5]
    assert all(grid[b]['generation']==grid[a]['generation']+1 for a,b in zip(span,span[1:]))
    touching=[g for g in groups if g['first']<hi and lo<=g['last']]
    inside=[g for g in touching if lo<=g['first'] and g['last']<hi]
    assert inside
    observed=[]
    for g in touching:
        assert g['hz']==hz and g['epoch']==1 and not g['failed']
        assert g['first']+50*(g['ticks']-1)==g['last']
        ts=list(range(g['first'],g['last']+1,50))
        observed.extend(t for t in ts if lo<=t<hi)
        assert sum(grid[t]['early']['phase_ticks'] for t in ts)<=g['sum_ticks']
        assert max(grid[t]['early']['phase_ticks'] for t in ts)<=g['max_tick_ticks']
    assert observed==span
    lower=max(g['max_tick_ticks'] for g in inside)
    upper=max(g['max_tick_ticks'] for g in touching)
    possible=[t for g in touching if g['max_tick_ticks']>=lower for t in span if g['first']<=t<=g['last']]
    exact=None
    if ticks is not None:
        assert all(ticks[t]>=grid[t]['early']['phase_ticks'] for t in span)
        assert sum(ticks[t] for t in span)>=window[5]
        peak=max(ticks[t] for t in span)
        assert lower<=peak<=upper
        possible=[t for t in span if ticks[t]==peak]
        exact=[dict(tick=t,game=peak,source=source[t],
                    event_ids=[e['id'] for e in events if e['tick']==t]) for t in possible]
    return dict(bin=lo//2000,wall=window[5],thread_cpu_100ns=sum(window[6:8]),
                early=sum(source.values()),calls=sum(grid[t]['early']['source_calls'] for t in span),
                largest_source=max(source.values()),possible_ticks=possible,
                largest_source_at=[dict(tick=t,event_ids=[e['id'] for e in events if e['tick']==t])
                                   for t in span if source[t]==max(source.values())],
                peak_range=[lower,upper],source_at_peak_range=[min(source[t] for t in possible),
                max(source[t] for t in possible)],exact=exact)


def run(arm,archive=None,console=None,require_keys=False):
    live=A69['A68']['capture'](archive,console,arm/'COST.json') if console else None
    A69['report'](arm,live)
    d,h,c=[read(arm/n) for n in ('full46.json','full38.json','COST.json')]
    m=h['measurements']['game']
    hz=d['hz']
    assert m['hz']==hz>0 and d['A42']['epoch']==1 and not m['outside']
    groups=d['records']['game']
    assert all(g['stage']=='game' and g['epoch']==1 and g['hz']==hz for g in groups)
    grid={x['tick']:x for x in d['A43']['rows']}
    events=[] if not live else live['events']
    ticks=None
    if console:
        raw=console.read_bytes()
        assert hashlib.sha256(raw).hexdigest()==d['interval']
        if b'[A76' in raw or require_keys:
            ticks=decode(raw,hz,1,groups)
    result={}
    controls={x['raw'][0]//2000:x['raw'] for x in m['windows']}
    for area in ('6-13','settled-17'):
        start,stop=c['intersections'][area]
        bins=list(range((start+1999)//2000,stop//2000))
        assert bins==c['inside'][area] and bins
        result[area]=[exposure(i*2000,hz,grid,groups,controls[i],ticks,events) for i in bins]
    return dict(interval=d['interval'],hz=hz,areas=result,exact_keys=ticks is not None)


if __name__=='__main__':
    required=sys.argv[1:2]==['--require-keys']
    args=list(map(Path,sys.argv[2:] if required else sys.argv[1:]))
    if required: assert len(args)==3
    if len(args)==1:
        print(json.dumps({arm:run(args[0]/arm) for arm in ('baseline','candidate')}))
    else:
        assert len(args)==3
        print(json.dumps(run(*args,require_keys=required)))
