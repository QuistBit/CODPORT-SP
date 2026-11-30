"""Recompute exclusive QPC durations from the recorded one-in-eight frames."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import gzip
import json
import math
import statistics
import struct
import sys

header=struct.Struct('<Iiiiq')
row=struct.Struct('<qIiiiii')


def distribution(values):
    ordered=sorted(values)
    return dict(mean=round(statistics.fmean(ordered),6),p95=round(ordered[math.ceil(len(ordered)*.95)-1],6),
                maximum=round(ordered[-1],6))


def analyze(folder):
    windows=json.loads((folder/'course.json').read_text())
    codes={int(k):v for k,v in json.loads((folder/'codes.json').read_text()).items()}
    with gzip.open(folder/'sample-frames.csv.gz','rt',newline='') as stream:
        frames={(int(r['thread']),int(r['frame'])):int(r['logical']) for r in csv.DictReader(stream)}
    assert frames
    with gzip.open(folder/'sample-events.bin.gz','rb') as stream:
        ver,n,cap,stride,hz=header.unpack(stream.read(header.size))
        data=stream.read()
    assert (ver,stride,len(data))==(1,row.size,n*row.size) and n<=cap and hz>0
    states={k:([],Counter(),Counter(),Counter()) for k in frames}
    roots=Counter()
    marks=Counter()
    accepted=defaultdict(Counter)
    checked=defaultdict(Counter)
    both=defaultdict(Counter)
    rootpaths=Counter()
    roles=defaultdict(Counter)
    nearrows=defaultdict(lambda:[None,None,0])
    sampled={}
    for q,tid,frame,code,edge,actor,wire in row.iter_unpack(data):
        key=(tid,frame)
        if key not in states:raise ValueError('event outside complete frame')
        stack,own,inc,hits=states[key]
        if code==0:
            assert edge==0 and not stack and not marks[key]
            marks[key]+=1
            continue
        if edge==0:
            assert code in (38,39)
            time=frames[key]
            context='wire_and_ladders' if windows['wire_and_ladders'][0]<=time<=windows['wire_and_ladders'][1] else 'other'
            counts=accepted if code==38 else checked
            counts[context][wire]+=1
            both[(context,code,wire)][actor]+=1
            if context=='wire_and_ladders':
                item=nearrows[(code,actor,wire)]
                if item[0] is None:item[0]=time
                item[1]=time;item[2]+=1
            continue
        assert code in codes and edge in (-1,1)
        if edge==1:
            stack.append([code,q,0])
            continue
        startcode,q0,children=stack.pop()
        duration=q-q0
        assert startcode==code and duration>=children,(key,code,startcode)
        inc[code]+=duration;own[code]+=duration-children;hits[code]+=1
        if stack:stack[-1][2]+=duration
        else:roots[key]+=duration
        origin=(stack[0][0] if stack else code)
        rootpaths[(origin,code)]+=duration-children
        ancestors={item[0] for item in stack}
        ancestors.add(code)
        if code<=12:
            role='host_client_read' if code in (6,7,8) else 'host_publication'
        elif 29 in ancestors:
            role='independent_client_bank_sample'
        elif 28 in ancestors:
            role='numerical_server_bank_sample'
        elif 20 in ancestors or 22 in ancestors or 26 in ancestors or 27 in ancestors:
            role='numerical_snapshot_and_comparison'
        elif 23 in ancestors:
            role='shared_clock_transfer_and_advance'
        elif 37 in ancestors:
            role='actual_renderer_submission'
        elif 32 in ancestors or 42 in ancestors:
            role='legacy_pose'
        else:
            role='remaining_cgame'
        roles[role][key]+=duration-children
    for key,(stack,own,inc,hits) in states.items():
        assert marks[key]==1 and not stack and sum(own.values())==roots[key],key
    fact=lambda d:{k:dict(sorted(v.items())) for k,v in d.items()}
    costs={}
    for code,name in sorted(codes.items()):
        if code in (38,39):continue
        own=[s[1][code] for s in states.values()];inc=[s[2][code] for s in states.values()]
        calls=sum(s[3][code] for s in states.values())
        costs[name]=dict(code=code,calls=calls,self_ms_per_frame=distribution([v*1000/hz for v in own]),
            inclusive_ms_per_frame=round(sum(inc)*1000/hz/len(frames),6),
            self_ms_per_call=round(sum(own)*1000/hz/calls,6) if calls else None,self_qpc=sum(own))
    assert sum(sum(bucket.values()) for bucket in roles.values())==sum(roots.values())
    return dict(selected_frames=len(frames),records=n,frequency=hz,
        root_union_qpc=sum(roots.values()),sum_self_qpc=sum(v['self_qpc'] for v in costs.values()),
        union_ms_per_selected_frame=distribution([roots[k]*1000/hz for k in frames]),categories=costs,
        disjoint_role_ms_per_frame={name:distribution([bucket[k]*1000/hz for k in frames]) for name,bucket in sorted(roles.items())},
        exclusive_by_root={f'{codes[root]}/{codes[code]}':count for (root,code),count in sorted(rootpaths.items())},
        successful_renderer_submissions=fact(accepted),confirmed_submissions=fact(checked),
        wire_and_ladders=[dict(code=c,slot=a,version=v,first_logical_tick=r[0],last_logical_tick=r[1],events=r[2])
                         for (c,a,v),r in sorted(nearrows.items())])


if __name__=='__main__':
    result=analyze(Path(sys.argv[1]))
    print(json.dumps(result,indent=2))
