"""Build route profiles from the retained A32/A34 map, preserving staging offsets."""
from windows import *
ranges=((3,6),(6,13),(13,15),(15,16),(16,17),(17,21),(21,24),(22,23),(15,17),(3,24))
def profiles(d):
    assert d['course']['course_complete']
    routes={int(i):p for i,p in d['course']['owners'].items()}
    assert set(routes)==slots
    table={}
    for i,owner in routes.items():
        assert owner['gen'] and not owner['faults']
        r={int(k):tuple(row) for k,row in owner['route'].items()}
        assert {15,16,17,21,24}<=set(r)
        assert all(r[a][0]<r[b][0] and r[a][1]<r[b][1] for a,b in zip(sorted(r),sorted(r)[1:]))
        table[i]=r
    spans={}
    for lo,hi in ranges:
        key=f'{lo}-{hi}'
        if any(lo not in r or hi not in r for r in table.values()):
            spans[key]=dict(missing=True);continue
        bounds={s:[r[lo][1],r[hi][1]] for s,r in table.items()}
        first=max(x for x,y in bounds.values());stop=min(y for x,y in bounds.values())
        def inside(x,y):return list(range(x//2000+1,y//2000))
        assert all(0<=x<y<2**31 and y-x<86400000 for x,y in bounds.values())
        spans[key]=dict(bounds=bounds,common_ticks=[first,stop] if first<stop else None,
            common_bins=inside(first,stop),owner_bins={s:inside(*v) for s,v in bounds.items()})
    return table,spans

def characterize(d):
    table,spans=profiles(d)
    m=analyse(d)
    def role(s,n):
        t=n*2000
        arrivals=table[s]
        prev=max((k for k,v in arrivals.items() if v[1]<t),default=None)
        changes=[[k,v[1]-t] for k,v in sorted(arrivals.items()) if t<=v[1]<t+2000]
        nxt=min((k for k,v in arrivals.items() if v[1]>=t+2000),default=None)
        p=d['pairs'][str(s)]
        commands=[[x['tick']-t,x['seq'],x.get('method',9),x.get('ordinal'),x['frame']]
                  for x in p['updates']+p['transitions'] if t<=x['tick']<t+2000]
        return dict(previous=prev,inside=changes,following=nxt,server_events=sorted(commands))
    indexed={s:{w['bin']:w for w in series} for s,series in m['windows'].items()}
    matrix={}
    for n in sorted(set(indexed['game'])|set(indexed['cgame'])):
        if n*2000>max(r[24][1] for r in table.values()) or (n+1)*2000<=min(min(v[1] for v in r.values()) for r in table.values()):continue
        vec={s:role(s,n) for s in sorted(slots)}
        active=[k for k,v in spans.items() if n in v.get('common_bins',[])]
        why={s:indexed[s][n]['cautions'] if n in indexed[s] else ['missing'] for s in indexed}
        matrix[n]=dict(route=vec,containment=active,flags=why,
                       eligible=not any(why.values()) and not m['unassigned'])
    for k,item in spans.items():
        if item.get('missing'):continue
        bins=item['common_bins']
        item['eligible_bins']=[n for n in bins if n in matrix and matrix[n]['eligible']]
        item['owner_ops']={}
        for slot,own in item['owner_bins'].items():
            item['owner_ops'][slot]={}
            for side,v in indexed.items():
                usable=[n for n in own if n in matrix and matrix[n]['eligible']]
                totals={key:sum(v[n]['owners'][slot][key] for n in usable) for key in labels[side]} if usable else None
                observed=[n for n in own if n in v and slot in v[n]['owners']]
                partial={key:sum(v[n]['owners'][slot][key] for n in observed) for key in labels[side]} if observed else None
                item['owner_ops'][slot][side]=dict(used=usable,totals=totals,complete=bool(own) and usable==own,
                    observed_bins=observed,observed_only=partial)
        if bins and item['eligible_bins']==bins:
            item['cost']=sums(indexed,bins)
    schedule={s:{k:v[1] for k,v in sorted(r.items())} for s,r in table.items()}
    stage_events={}
    for s,r in table.items():
        events=m['coincident'][s]
        stage_events[s]=[dict(**e,last_arrival_before=max((k for k,v in r.items() if v[1]<e['tick']),default=None),
                             arrivals_same_tick=[k for k,v in r.items() if v[1]==e['tick']],
                             next_arrival_after=min((k for k,v in r.items() if v[1]>e['tick']),default=None)) for e in events]
    m.update(routes=matrix,spans=spans,arrivals=schedule,events_at_route=stage_events,
             trace=digest([d['measurements']['trace_sha256'],d['pairs'],schedule]))
    return m

def sums(index,bins):
    return {s:{key:sum(index[s][n]['cost'][key] for n in bins) for key in index[s][bins[0]]['cost']} for s in index}

def cohort(m,bins,work_id):
    assert re.fullmatch('[a-f0-9]{64}',work_id)
    assert bins and len(bins)<=192 and bins==list(range(bins[0],bins[0]+len(bins)))
    index={s:{w['bin']:w for w in ws} for s,ws in m['windows'].items()}
    proof=[]
    for n in bins:
        entry=m['routes'][n]
        assert entry['eligible'] and all(entry['route'][s]['previous'] is not None for s in slots)
        proof.append([entry['route'],[index[side][n]['work_signature'] for side in labels]])
    return dict(label='cohort',interval=[bins[0]*2000,(bins[-1]+1)*2000],bins=bins,
                work_id=work_id,work=digest([m['trace'],proof]),cost=sums(index,bins))

if __name__=='__main__':
    args=sys.argv[1:];assert 1<=len(args)<=2
    raw=Path(args[0]).read_bytes()
    result=characterize(json.loads(raw))
    result['input_sha256']=hashlib.sha256(raw).hexdigest()
    if len(args)==2:
        req=json.loads(Path(args[1]).read_bytes())
        result['cohorts']=[cohort(result,p['bins'],p['work_id']) for p in req]
    print(json.dumps(result))
