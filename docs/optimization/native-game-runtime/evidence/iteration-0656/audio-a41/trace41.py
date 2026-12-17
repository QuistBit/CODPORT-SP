"""CGAME submission sequences on an A38-accepted interval."""
from pathlib import Path
import hashlib,json,sys,struct
from collections import defaultdict,Counter
if not __debug__:raise RuntimeError('assertions required')
slots={141,220,221,222,223,224,225}
def inverse(a,b,f):
    """Integer millisecond numerator, /fp:precise, bounded delta."""
    delta=b-a
    if not 0<delta<=2**22:return None
    raw=struct.pack('<I',f)
    n=round(struct.unpack('<f',raw)[0]*delta)
    if not 0<n<=delta or struct.pack('<f',n/delta)!=raw:return None
    return a+n
def groups(client):
    index=defaultdict(list)
    for row in client:index[tuple(row[k] for k in (0,23,24))].append(row)
    result=[]
    for (s,x,y),v in sorted(index.items()):
        group={r[20]:r for r in v}
        assert len(v)==len(group) and set(group) in ({1},{2},{3},{2,3})
        left=group.get(1,group.get(2));right=group.get(3)
        if left and right:
            assert left[21]==right[2] and left[2]==right[21] and left[22]<right[22]
            assert left[:2]==right[:2] and left[3]==right[3] and left[23:]==right[23:]
        r=left or right
        assert x<=y and r[29]==y-x+1 and s in slots
        assert not result or result[-1]['slot']!=s or x>result[-1]['last']
        f,g,h,k,c,d,_,_,same=r[25:34]
        assert d+same<c and (d or f==g)
        if c==1:assert h==k
        if d==1:assert f!=g
        if c-1-d-same==1 and not d:assert h!=k
        if c==2 and f==g:assert (h==k)==bool(same)
        result.append(dict(slot=s,gen=r[1],first=x,last=y,count=c,blend=1 not in group,
            current_tick=left[2] if left else right[21],next_tick=(right[2] if right else left[21]) if 1 not in group else None,
            current_snap=left[22] if left else None,next_snap=right[22] if right else None,
            tracked_roles=sorted(group),fraction=[f,g],pose_hash=[h,k],
            fraction_changes=d,same_fraction_same_hash=same,same_fraction_changed_hash=c-1-d-same))
    return result
def clock(groups,windows):
    start=defaultdict(list);stop=defaultdict(list);points=set();notes=[]
    for r in groups:
        start[r['first']].append(r);stop[r['last']+1].append(r)
        points.update([r['first'],r['last'],r['last']+1])
    ranges=[]
    for w in windows:
        v=w['raw'];a,b=v[13:15]
        assert not ranges or ranges[-1][1]<a
        ranges.append((a,b,v));points.update((a,b+1))
    events=sorted(points);active={};hist=Counter();used=Counter();samples=0;last_time=-1;i=0
    for x,end in zip(events,events[1:]):
        for r in stop.get(x,[]):assert active.pop(r['slot'])==r
        for r in start.get(x,[]):
            assert r['slot'] not in active
            active[r['slot']]=r
        if not active:continue
        while i<len(ranges) and x>ranges[i][1]:i+=1
        assert i<len(ranges) and ranges[i][0]<=x<end<=ranges[i][1]+1
        w=ranges[i][2]
        used[i]+=end-x
        assert used[i]<=w[11]<=w[2]
        hist[len(active)]+=end-x
        a={r['current_snap'] for r in active.values() if r['current_snap'] is not None}
        b={r['next_snap'] for r in active.values() if r['next_snap'] is not None}
        assert len(a)<=1 and len(b)<=1
        fractions=set()
        for r in active.values():
            if not r['blend']:continue
            u,v=r['fraction']
            if r['first']==x:fractions.add(u)
            if r['last']==x:fractions.add(v)
            if not r['fraction_changes']:fractions.add(u)
        assert len(fractions)<=1
        if not (a and b):continue
        lo,hi=next(iter(a)),next(iter(b))
        assert lo<hi
        if not fractions:continue
        tick=inverse(lo,hi,next(iter(fractions)))
        if tick is None:
            notes.append([x,'delta_or_rounding']);continue
        samples+=1
        if tick==hi:notes.append([x,'at_next_snapshot'])
        if tick<last_time:notes.append([x,'regression'])
        if not w[0]<=tick<=w[1]:notes.append([x,'outside_A30'])
        if x==w[13] and tick!=w[0] or x==w[14] and tick!=w[1]:notes.append([x,'A30_edge'])
        last_time=tick
    return dict(concurrent_owner_frames=dict(hist),tested_boundaries=samples,conditional_cautions=notes)
def account(v,n,b):
    # x0 counts queries, including an optional next lookup that may not become a blend.
    calls,hits,refill=v[:3]
    assert 0<=b<=n<=v[13] and b<=v[10] and v[9]==v[13]<=v[12]
    assert hits+refill<=calls and v[6]<=v[5] and v[15]+v[16]<=v[14] and v[17]<=v[16]
    assert n+b<=calls
    result=dict(tracked_submits=n,tracked_blends=b,tracked_pose_reads=n+b,accepted=v[13],
                endpoint=calls,hit=hits,refill=refill,skeleton_requests=v[5],built=v[6],bones=v[7],
                mode_sum=v[18],visual_reuse=v[15],new_shared_sample=v[17])
    if not v[18] and not any(v[14:18]) and hits+refill==calls and v[5]==v[6]==refill:
        result['tracked_build_bounds']=[max(0,n+b-hits),min(n+b,refill)]
    return result
def strengthen(d,owners,windows):
    cg=d['measurements']['cgame']
    all_rows=[v for w in cg['windows'] for v in w['owners'].values()]
    totals=[sum(v[k] for v in all_rows) for k in range(19)]
    closed=not cg['outside'] and all(not any(v[14:19]) and
        v[0]==v[1]+v[2]==v[13]+v[10] and v[8]==v[9]==v[12]==v[13] and
        v[2]==v[5]==v[6] for v in all_rows)
    result=dict(all_v29_totals=totals,all_owner_windows=len(all_rows),closed_normal_path=closed)
    if not closed:return result
    unique=0
    for s,owner in owners.items():
        seen=set();spans=[]
        for r in owner['runs']:
            k=r['first']
            if not spans or k!=spans[-1][1]+1:spans.append([k,r['last']])
            else:spans[-1][1]=r['last']
            r['first_reads']=[]
            for role in r['tracked_roles']:
                tick=r['next_tick'] if role==3 else r['current_tick']
                if tick in seen:continue
                seen.add(tick)
                r['first_reads'].append(role)
        owner.update(distinct_tracked_ticks=len(seen),continuous_frame_ranges=spans)
        unique+=len(seen)
        for i,selected in windows.items():
            if s not in selected:continue
            a,b=cg['windows'][i]['raw'][13:15]
            r=selected[s]
            first=sum(len(row['first_reads']) for row in owner['runs'] if a<=row['first']<=b)
            x,y=r['tracked_build_bounds']
            assert first<=y
            r['first_reads']=first
            r['tracked_build_bounds']=[max(x,first),y]
    assert unique==d['A38']['client']
    all_selected=[v for win in windows.values() for v in win.values()]
    result.update(unique_first_reads=unique,
        tracked_pose_reads=sum(x['tracked_pose_reads'] for x in all_selected),
        tracked_build_bounds=[sum(x['tracked_build_bounds'][j] for x in all_selected) for j in (0,1)])
    return result
def leaves(d,client,owners):
    ids=(229,230,231,273,274,275,276)
    for s,owner in owners.items():
        byrole={(r['first'],role):r for r in owner['runs'] for role in r['tracked_roles']}
        endpoints=defaultdict(list)
        for c in client:
            if c[0]!=s:continue
            for i,ordinal in enumerate(ids):
                if not c[4]&(1<<i):continue
                role=c[20];r=byrole[c[23],role]
                flag=role in r['first_reads'] if 'first_reads' in r else None
                endpoints[ordinal].append([c[23],c[24],role,c[2],c[6+i],c[13+i],flag,
                    role!=2 or c[25]!=0x3f800000 or c[30]>0])
        events=d['pairs'][str(s)]
        owner['transition_commands']=[]
        for e in events['transitions']:
            owner['transition_commands'].append(dict(seq=e['seq'],ordinal=e['ordinal'],tick=e['tick'],
                 published=e['published'],hits=e['hits'],verdict=e['verdict'],
                 observed=sorted(v for v in endpoints.get(e['ordinal'],[]) if v[3]==e['published'])))
        owner['update_ticks']=[u['tick'] for u in events['updates']]
        owner['leaf_summary']={}
        for ordinal,records in endpoints.items():
            ordered=sorted(records)
            ranges=[];samples={};unknown=0
            for first,last,role,tick,phase,weight,initial,positive in ordered:
                assert samples.setdefault(tick,(phase,weight))==(phase,weight)
                if not ranges or first>ranges[-1][1]+1:ranges.append([first,last])
                else:ranges[-1][1]=max(last,ranges[-1][1])
                if not positive:unknown+=last-first+1
            phases=[(tick,p[0]&0x7fffffff) for tick,p in sorted(samples.items())]
            decreases=[[x[0],y[0]] for x,y in zip(phases,phases[1:]) if x[1]>y[1]]
            owner['leaf_summary'][ordinal]=dict(covered_ranges=ranges,distinct_ticks=len(samples),
                phase_decrease=decreases,zero_weight_only=unknown)
def trace(d,client):
    assert d['accepted'] and d['A32_accepted'] and not d['failures']
    ws=d['measurements']['cgame']['windows']
    seq=groups(client)
    stats=clock(seq,ws)
    totals={};windows={};owners={}
    for s in sorted(slots):
        runs=[r for r in seq if r['slot']==s]
        assert runs and all(r['gen']==d['course']['owners'][str(s)]['gen'] for r in runs)
        gaps=[];adj=Counter()
        for prev,r in zip(runs,runs[1:]):
            if prev['last']+1<r['first']:
                gaps.append([prev['last']+1,r['first']-1]);continue
            if prev['next_tick']==r['current_tick']:adj['next_becomes_current']+=1
            if prev['current_tick']==r['current_tick']:adj['same_current_tick']+=1
            if prev['pose_hash'][1]==r['pose_hash'][0]:adj['same_boundary_hash']+=1
        owners[s]=dict(runs=runs,gaps_without_tracked_submission=gaps,adjacent_boundaries=dict(adj))
        expected=sum(r['count'] for r in runs)
        used=0
        for i,w in enumerate(ws):
            low,high=w['raw'][13:15]
            n=b=0
            for r in runs:
                if r['first']>high:break
                k=max(0,min(high,r['last'])-max(low,r['first'])+1)
                n+=k;b+=k*r['blend']
            used+=n
            if not n:continue
            v=w['owners'][str(s)]
            assert v[31]==runs[0]['gen']
            windows.setdefault(i,{})[s]=account(v,n,b)
            totals[i,s]=(n,b)
        assert used==expected
    old=d['insertions']
    assert totals=={(i,s):(n,b) for i,s,n,b in old['window_counts']}
    assert sum(r['count'] for r in seq)==old['tracked_inserts']
    assert sum(x[29] for x in client)==old['endpoint_appearances']==d['A38']['client_visits']
    proof=strengthen(d,owners,windows)
    leaves(d,client,owners)
    return dict(proof=proof,valid_input=True,interval=d['interval_sha256'],owners=owners,windows=windows,clock=stats,
                tracked_insertions=old['tracked_inserts'],other_v29=old['other_v29'],visible_pixels_verified=False)
def main():
    import gate38,join
    d=json.loads(json.dumps(gate38.train()))
    assert d['accepted']
    digest=hashlib.sha256();rows=[]
    with Path(sys.argv[1]).open('rb') as f:
        for i,b in enumerate(f,1):
            if i<d['course']['first']:continue
            if i>d['course']['last']:break
            digest.update(b)
            if b'[A28C]' in b:rows.append(b)
    assert digest.hexdigest()==d['interval_sha256']
    epoch,client=join.block(rows,b'[A28C]')
    assert epoch==d['A38']['epoch']
    return trace(d,client)
if __name__=='__main__':
    try:out=main()
    except (AssertionError,ValueError,TypeError,KeyError,IndexError,StopIteration,OverflowError,OSError) as exc:
        print(json.dumps(dict(valid_input=False,issue=type(exc).__name__)));sys.exit(2)
    print(json.dumps(out,separators=(',',':')))
