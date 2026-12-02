"""Decode observer timestamps. Each range is inside one map (zero-based)."""
import argparse
from bisect import bisect_left,bisect_right
from collections import Counter,defaultdict
import json,math,statistics,struct
from pathlib import Path

OPEN = {2:'frame',4:'drain',7:'main',8:'cap_wait',11:'spawn',13:'client_slice',
        15:'barrier',17:'pace',19:'game_open',21:'game_partial',23:'game_finish',26:'incoming_packet'}
CLOSE = {3:2,5:4,10:7,9:8,12:11,14:13,16:15,18:17,20:19,22:21,24:23,27:26}
HEADER=struct.Struct('<Iiiiq')
RECORD=struct.Struct('<qIii')

def parse(raw, route_marks=None):
    version,n,capacity,stride,hz=HEADER.unpack_from(raw)
    if version not in (1,2,3) or not 0<n<=capacity or stride!=RECORD.size or hz<=0:
        raise ValueError(f'invalid or truncated QPC log {version,n,capacity,stride,hz}')
    if len(raw)<HEADER.size+n*stride:raise ValueError('missing declared records')
    spans=defaultdict(list);pending=defaultdict(list);results=[];swaps=[];last_partial={}
    discarded_start=[];ticks=[]
    for index,(ts,tid,tag,arg) in enumerate(RECORD.iter_unpack(raw[HEADER.size:HEADER.size+n*stride])):
        if not ts:raise ValueError(f'empty record {index}')
        if version==1 and tag>12:raise ValueError('V2 mark in a V1 capture')
        if tag==1:swaps.append(ts);continue
        if tag==29 and version==3:
            if arg not in (1,2):raise ValueError(f'unknown route marker {arg}')
            if route_marks is not None:route_marks.append((ts,arg))
            continue
        if tag==28:ticks.append((ts,arg));continue
        if tag==25:
            if tid not in last_partial:raise ValueError('partial result lacks preceding call')
            target=last_partial.pop(tid)
            results.append((ts,target,arg));continue
        if tag in OPEN:
            pending[tid,tag].append((ts,arg));continue
        if tag not in CLOSE:raise ValueError(f'unknown mark {tag}')
        start=CLOSE[tag]
        if not pending[tid,start]:
            if tag==10 and index<=10:
                discarded_start.append(tag);continue
            raise ValueError(f'unmatched end {index,tid,tag,arg}')
        a,x=pending[tid,start].pop()
        if ts<a:raise ValueError('negative interval')
        spans[OPEN[start]].append((a,ts,x,arg,tid))
        if tag==22:
            if tid in last_partial or x!=arg:raise ValueError('inconsistent partial call')
            last_partial[tid]=arg
    if last_partial:raise ValueError('missing partial result')
    unfinished=[(tid,OPEN[key],begin) for (tid,key),entries in pending.items() for begin,_ in entries]
    for rows in spans.values():rows.sort()
    return version,hz,n,spans,sorted(swaps),results,unfinished,discarded_start,ticks

def union(spans):
    merged=[]
    for start,end in sorted(spans):
        if merged and start<=merged[-1][1]:
            merged[-1]=(merged[-1][0],max(merged[-1][1],end))
        else:merged.append((start,end))
    return merged

def outside(spans,cuts):
    result=[];cuts=union(cuts);i=0
    for start,end in union(spans):
        while i<len(cuts) and cuts[i][1]<=start:i+=1
        j=i
        while j<len(cuts) and cuts[j][0]<end:
            a,b=cuts[j]
            if a>start:result.append((start,a))
            start=max(start,b)
            if start>=end:break
            j+=1
        if start<end:result.append((start,end))
    return result

def dist(values):
    x=sorted(values)
    if not x:return {'n':0}
    return {'n':len(x),'mean':statistics.fmean(x),'p95':x[math.ceil(.95*len(x))-1],
            'p99':x[math.ceil(.99*len(x))-1],'max':x[-1],'over2':sum(y>2 for y in x)}

def integrated_time(rows,points):
    """Cumulative main-thread service, sampled at ordered tick boundaries."""
    i=total=0;answer=[]
    for t in points:
        while i<len(rows) and rows[i][1]<=t:
            total+=rows[i][1]-rows[i][0];i+=1
        answer.append(total+(max(0,t-rows[i][0]) if i<len(rows) else 0))
    return answer

def completed_bounds(spans,ticks,begin_map,end_map,first,last,legacy):
    """Locate actual completed logical ticks, including separate boundaries in a catch-up batch."""
    anchors=[spans[k] for k in (['frame','drain'] if legacy else ['frame'])]
    lookup=[([s[0] for s in v],v) for v in anchors]
    times=[]
    for mark,target in ticks:
        if not begin_map<=mark<end_map:continue
        enclosing=[]
        for begins,entries in lookup:
            i=bisect_right(begins,mark)-1
            if i>=0 and mark<=entries[i][1]:enclosing.append(entries[i])
        if not enclosing:raise ValueError('tick profiler outside a server service entry')
        # The legacy profiler also takes an idle sample for the future tick.
        # During that entry published server time has not reached its target.
        if target<=max(enclosing,key=lambda e:e[0])[3]:times.append((mark,target))
    starts=[i for i,(_,t) in enumerate(times) if t==first]
    ends=[i for i,(_,t) in enumerate(times) if t==last]
    if len(starts)!=1 or len(ends)!=1 or starts[0]==0 or ends[0]<starts[0]:
        raise ValueError('absent or ambiguous completed tick boundary')
    bounds=times[starts[0]-1:ends[0]+1]
    if any(a[0]>=b[0] or a[1]>=b[1] for a,b in zip(bounds,bounds[1:])):
        raise ValueError('nonmonotonic tick interval')
    return bounds

def measure(decoded,map_id,first,last):
    version,hz,n,spans,swaps,results,unfinished,discarded_start,ticks=decoded
    begin_map=spans['spawn'][map_id][0]
    end_map=spans['spawn'][map_id+1][0] if map_id+1<len(spans['spawn']) else float('inf')
    legacy=version==1 or not spans['client_slice']
    outer=['frame','drain'] if legacy else ['frame','barrier','client_slice']
    # For unchanged historical boundaries only an outer SV_Frame or the old
    # drain can anchor a committed server time, never an ahead-of-time partial.
    anchor=sorted((span for name in (['frame','drain'] if legacy else ['frame'])
                   for span in spans[name] if begin_map<=span[0]<=span[1]<end_map),key=lambda s:s[1])
    lo=next(s[0] for s in anchor if s[3]>=first)
    hi=next(s[1] for s in anchor if s[3]>=last)
    if any(lo<=t<=hi for _,_,t in unfinished):raise ValueError('unterminated measured interval')
    selected={name:[s for s in group if lo<=s[0]<=s[1]<=hi] for name,group in spans.items()}
    tids={s[4] for name in [*outer,'main'] for s in selected.get(name,[])}
    if len(tids)!=1:raise ValueError(f'unexpected server/main thread topology {tids}')
    windows=lambda rows:[(s[0],s[1]) for s in rows]
    ms=1000/hz
    duration=lambda rows:dist([(b-a)*ms for a,b in rows])
    cuts=windows(selected.get('cap_wait',[]))
    server=union([s for name in outer for s in windows(selected.get(name,[]))])
    server_active=outside(server,cuts)
    ticks_with_packets=None
    if version>=2 and ticks:
        # Boundaries are the exact observed calls emitting completed logical
        # ticks. A catch-up batch can contain several such calls in one host entry.
        bounds=completed_bounds(spans,ticks,begin_map,end_map,first,last,legacy)
        q=[v[0] for v in bounds]
        clipped=lambda rows:[(max(q[0],a),min(q[-1],b)) for a,b in rows if a<q[-1] and b>q[0]]
        base=union(clipped([v for k in outer for v in windows(spans[k])]))
        packets=union(clipped(windows(spans['incoming_packet'])))
        joint=union(base+packets)
        union_times=integrated_time(joint,q);base_times=integrated_time(base,q)
        active=[(v-u)*ms for u,v in zip(union_times,union_times[1:])]
        prior=[(v-u)*ms for u,v in zip(base_times,base_times[1:])]
        ticks_with_packets={'range_qpc':q[::len(q)-1],'service_per_tick_ms':dist(active),
            'server_entries_per_tick_ms':dist(prior),
            'additional_packet_service_per_tick_ms':dist([max(0,a-b) for a,b in zip(active,prior)]),
            'continuous_server_with_packets_ms':duration(joint),'longest_tick':bounds[active.index(max(active))+1][1]}
    # Keep frame boundaries even if the cap happened to cost zero time.
    # A wait crossing the selected boundary can still split a main-thread frame.
    allcuts=spans['cap_wait']
    lefts=[s[0] for s in allcuts]
    main=[]
    for a,b in windows(spans['main']):
        if b<lo or a>hi:continue
        ix=bisect_left(lefts,a)
        sub=allcuts[max(0,ix-1):bisect_right(lefts,b)]
        main.extend((x,y) for x,y in outside([(a,b)],windows(sub)) if lo<=x<=y<=hi)
    draws=swaps[bisect_left(swaps,lo):bisect_right(swaps,hi)]
    gaps=dist([(b-a)*ms for a,b in zip(draws,draws[1:])])
    groups=defaultdict(list)
    for s in selected.get('game_partial',[]):groups[s[2]].append(s)
    partial_summary=Counter()
    for samples in groups.values():
        for a,b in zip(samples,samples[1:]):
            partial_summary[bisect_left(swaps,b[0])-bisect_right(swaps,a[1])]+=1
    followup=Counter()
    phase_to_tail=Counter()
    finals=selected.get('game_finish',[])
    barriers=selected.get('barrier',[])
    barrier_starts=[s[0] for s in barriers]
    for f in finals:
        i=bisect_right(barrier_starts,f[0])-1
        lane='barrier' if i>=0 and f[1]<=barriers[i][1] else 'due'
        phase_to_tail[lane]+=1
        previous=groups.get(f[2])
        if previous and previous[-1][1]<=f[0]:
            count=bisect_left(swaps,f[0])-bisect_right(swaps,previous[-1][1])
            followup[lane,count]+=1
    return {'version':version,'map':map_id,'logical_ms':[first,last],'qpc':[lo,hi],
            'completed_tick_service_including_incoming_packets':ticks_with_packets,
            'thread_ids':sorted(tids),'full_trace_records':n,'unclosed_outside_range':unfinished,
            'discarded_initial_main_end':discarded_start,'renderer_frame_ms':gaps,
            'renderer_fps':1000/gaps['mean'] if gaps.get('mean') else None,
            'scopes_ms':{k:duration(windows(rows)) for k,rows in selected.items()},
            'server_union_ms':duration(server_active),'server_union_total_ms':sum(b-a for a,b in server_active)*ms,
            'main_contiguous_excluding_wait_ms':duration(main),'partial_distinct_targets':len(groups),
            'partial_count_by_target':dict(Counter(len(v) for v in groups.values())),
            'partial_result_counts':dict(Counter(rv for t,_,rv in results if lo<=t<=hi)),
            'renderer_swaps_between_partials_of_same_tick':dict(partial_summary),
            'game_finish_calls_by_entry':dict(phase_to_tail),
            'renderer_swaps_after_last_partial_before_finish':[
                {'entry':lane,'swaps':count,'ticks':ticks} for (lane,count),ticks in sorted(followup.items())]}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('trace',type=Path);p.add_argument('first',type=int);p.add_argument('last',type=int)
    p.add_argument('--map',type=int,default=0);p.add_argument('--output',type=Path)
    a=p.parse_args();doc=json.dumps(measure(parse(a.trace.read_bytes()),a.map,a.first,a.last),indent=2)
    if a.output:a.output.write_text(doc+'\n')
    else:print(doc)
