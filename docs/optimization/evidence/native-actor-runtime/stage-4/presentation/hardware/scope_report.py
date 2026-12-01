"""Disjoint ENGINE, GAME and CGAME scope time on the private render route."""
from collections import Counter,defaultdict
from pathlib import Path
import argparse
import csv
import gzip
import json
import math
import re
import statistics
import struct

HEADER=struct.Struct('<Iiiiq');HOST=struct.Struct('<qIii');SCOPE=struct.Struct('<qIiiiii')


def read_file(path,item):
    with path.open('rb') as stream:
        version,n,cap,stride,hz=HEADER.unpack(stream.read(HEADER.size))
        assert version==1 and 0<n<cap and stride==item.size and hz>0,path
        data=stream.read(n*stride);assert len(data)==n*stride,path
    return hz,data


def extract(capture,stage,out):
    out.mkdir(exist_ok=True,parents=True)
    log=capture/'profile/main/rtcwconsole.log';marks={};pending=[]
    for line in log.read_bytes().decode('latin1').splitlines():
        if line=='Server: us_intro':break
        if re.fullmatch(r'z:\s+(here\.|got2carbine)',line):pending.append(line.split()[-1])
        if 'ORIGINAL_VICTORY_SCREEN_REQUESTED' in line:pending.append('victory')
        if line.startswith('[GSC_TICK] map=training active=1 '):
            tick=int(re.search(r'\btime=(\d+)',line)[1])
            for name in pending:marks[name]=tick
            pending.clear()
    assert not pending and set(marks)>={'here.','got2carbine'},marks
    hz,trace=read_file(capture/'timestamps.bin',HOST)
    starts={};ends=[];begins={};frames={};spawns=[]
    for q,tid,event,arg in HOST.iter_unpack(trace):
        if event in (2,4):starts[tid,event]=q
        elif event in (3,5) and (tid,event-1) in starts:ends.append((starts.pop((tid,event-1)),q,arg))
        elif event==7:begins[tid,arg]=q
        elif event==10 and (tid,arg) in begins:frames[tid,arg]=(begins.pop((tid,arg)),q)
        elif event==11:spawns.append(q)
    assert len(spawns) in (1,2)
    ends=[r for r in sorted(ends,key=lambda x:x[1]) if spawns[0]<=r[0] and (len(spawns)==1 or r[1]<spawns[1])]
    begin=next(q for q,z,t in ends if t>=marks['here.'])
    m1=next(z for q,z,t in ends if t>=marks['got2carbine'])
    inclusive=next(z for q,z,t in ends if t>=marks['victory']) if 'victory'in marks else m1
    frames={k:v for k,v in frames.items() if k[1]%8==0 and begin<=v[0]<=v[1]<=inclusive}
    with gzip.open(out/'scope-frames.csv.gz','wt',newline='') as stream:
        w=csv.writer(stream);w.writerow(('thread','frame','start_qpc','end_qpc','before_m1'))
        w.writerows((*k,*v,int(v[1]<=m1)) for k,v in frames.items())
    other,data=read_file(capture/'shared-cost.bin',SCOPE);assert hz==other
    clipped=bytearray()
    for r in SCOPE.iter_unpack(data):
        if (r[1],r[2]) in frames:clipped.extend(SCOPE.pack(*r))
    n=len(clipped)//SCOPE.size
    with (out/'scope-events.bin.gz').open('wb') as dest,gzip.GzipFile(filename='',fileobj=dest,mode='wb',mtime=0) as stream:
        stream.write(HEADER.pack(1,n,n,SCOPE.size,hz));stream.write(clipped)
    (out/'scope-codes.json').write_bytes((stage/'codes.json').read_bytes())
    (out/'scope-markers.json').write_text(json.dumps(dict(logical=marks,qpc=[begin,m1,inclusive]),indent=2)+'\n')


def analyze(out):
    with gzip.open(out/'scope-frames.csv.gz','rt',newline='') as stream:
        frames={(int(r['thread']),int(r['frame'])):int(r['before_m1']) for r in csv.DictReader(stream)}
    with gzip.open(out/'scope-events.bin.gz','rb') as stream:
        version,n,cap,stride,hz=HEADER.unpack(stream.read(HEADER.size));data=stream.read()
    assert version==1 and n==cap and len(data)==n*stride and stride==SCOPE.size
    codes={int(k):v for k,v in json.loads((out/'scope-codes.json').read_text()).items()}
    buckets={k:([],Counter(),Counter(),Counter(),Counter()) for k in frames}
    anchors=Counter();union=Counter()
    for q,tid,frame,code,edge,slot,wire in SCOPE.iter_unpack(data):
        key=(tid,frame);stack,own,inc,count,byversion=buckets[key]
        if not code:
            anchors[key]+=1;assert edge==0 and not stack;continue
        assert code in codes and edge in (-1,1)
        if edge==1:
            stack.append([code,slot,wire,q,0]);continue
        c,s,w,lo,child=stack.pop()
        duration=q-lo
        assert (c,s,w)==(code,slot,wire) and duration>=child
        own[code]+=duration-child;inc[code]+=duration;count[code]+=1;byversion[code,wire]+=duration-child
        if stack:stack[-1][4]+=duration
        else:union[key]+=duration
    for k,(stack,own,inc,hits,versions) in buckets.items():assert not stack and anchors[k]==1 and sum(own.values())==sum(versions.values())==union[k]
    report={}
    for label,keys in [('through_m1',[k for k,v in frames.items() if v]),('full_interval',list(frames))]:
        assert keys
        cats={}
        for c,name in codes.items():
            own=[buckets[k][1][c] for k in keys];incl=sum(buckets[k][2][c] for k in keys)
            total=sum(own);s=sorted(own)
            wires=Counter()
            for k in keys:wires.update({w:t for (a,w),t in buckets[k][4].items() if a==c})
            cats[name]=dict(code=c,calls=sum(buckets[k][3][c] for k in keys),self_qpc=total,
                mean_self_ms_per_frame=round(total*1000/hz/len(s),6),p95_self_ms_per_frame=round(s[math.ceil(len(s)*.95)-1]*1000/hz,6),
                mean_inclusive_ms_per_frame=round(incl*1000/hz/len(s),6),self_qpc_by_wire_version=dict(sorted(wires.items())))
        report[label]=dict(selected_frames=len(keys),sum_self_qpc=sum(x['self_qpc'] for x in cats.values()),
            root_union_qpc=sum(union[k] for k in keys),categories=cats)
    return dict(raw_rows=n,qpc_frequency=hz,intervals=report)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('out',type=Path)
    p.add_argument('--capture',type=Path);p.add_argument('--stage',type=Path);a=p.parse_args()
    if a.capture:extract(a.capture,a.stage,a.out)
    result=analyze(a.out)
    if a.capture:(a.out/'scope-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:[v['selected_frames'],v['sum_self_qpc'],v['root_union_qpc']] for k,v in result['intervals'].items()}))
