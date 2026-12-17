"""Read numeric receipts from one map. No raw gameplay lines are emitted."""
import sys,json,re,hashlib
from pathlib import Path
from collections import defaultdict
from itertools import islice
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'audio-a29'))
import read29 as r
a=r.a
slots=[141,220,221,222,223,224,225]
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def decimal(raw):
    assert all(v.isdigit() and len(v)<=10 and int(v)<2**32 for v in raw)
    return list(map(int,raw))
def bins(lines,side):
    tag=('[A30'+side+']').encode()
    records=[];header=None;end=None
    for line in lines:
        if tag not in line:continue
        assert line.count(tag)==1 and not end
        t=line.split(tag)[1].split()
        if t[0]==b'B':
            assert header is None
            header=decimal(t[1:])
            assert len(header)==4 and any(header[:2]) and all(header[2:])
        elif t[0]==b'R':
            assert header and len(t)==36
            n,i,j=decimal(t[1:4])
            assert n==len(records)+1<=1664 and i<192 and j<=8
            assert all(re.fullmatch(rb'[a-f0-9]{1,8}',x) for x in t[4:])
            records.append([i,j]+[int(x,16) for x in t[4:]])
        else:
            assert t[0]==b'E' and records
            end=decimal(t[1:])
    assert end and len(end)==6 and end[:3]==[len(records),0,a.checksum(records)]
    epoch,hz=header[:2],header[2]
    data=[];dups=[];owners={};last=0
    for i,j,*x in records:
        if j==8:
            assert side=='G' and i==len(dups)<128
            assert x[0] in slots and x[1] and x[2]<4 and x[5]<=1024
            assert x[6] in (0,1) and bool(x[6])==bool(x[7]) and not any(x[8:])
            dups.append(x[:8]);continue
        assert not dups
        if not j:
            assert len(data)==i and x[0]<=x[1] and x[0]//2000==x[1]//2000
            assert not data or data[-1]['raw'][1]//2000<x[0]//2000
            assert x[2]==x[3] and x[2]>=x[4] and x[2]>0 and x[11]<=x[2]
            assert x[13]<=x[14] and not any(x[22:])
            if side=='G':assert x[15]>=x[16]==x[17] and not x[19] and not x[21]
            else:assert x[15]==x[16]==x[17]==x[18]+x[19] and x[2]==x[4]
            data.append(dict(raw=x,owners={},wall_ms=x[5]*1000/hz,
                cpu_ms=(x[6]+x[7])/10000,kernel_ms=x[6]/10000,user_ms=x[7]/10000,
                cpu_quantized_zero=not(x[6] or x[7]),empty_ms=x[8]*1000/hz,
                empty_cpu_ms=(x[9]+x[10])/10000,observer28_wall_ms=x[12]*1000/hz))
            last=0;continue
        assert i==len(data)-1 and j>last
        last=j;slot=slots[j-1]
        assert x[31] and owners.setdefault(slot,x[31])==x[31]
        if side=='G':
            assert x[20]<=x[29] and x[26]<=x[25]<=x[24] and x[28]+x[25]<=x[24]
            assert x[30]<=x[24] and x[5]<=x[4] and bool(x[19])==bool(x[22])
            assert bool(x[20])==bool(x[23])
        else:
            assert x[1]+x[2]<=x[0] and x[6]<=x[5] and x[9]<=x[8]
            assert x[13]<=x[12] and x[15]+x[16]<=x[14] and x[17]<=x[16]
            assert not any(x[19:31])
        data[-1]['owners'][slot]=x
    assert data and end[4:]==[len(data),len(dups)]
    return dict(epoch=epoch,hz=hz,thread=header[3],outside=end[3],windows=data,duplicates=dups,owners=owners)
def receipt(lines,required):
    tagged=[]
    for line in lines:
        if any(t in line for t in (b'[A27]',b'[A28',b'[A29]',b'[A30')):
            assert len(tagged)<6700 and len(line)<4096
            tagged.append(line)
    x=r.analyse(tagged,required,True)
    _,rows,_=r.records(tagged)
    g,c=[bins(tagged,t) for t in 'GC']
    assert x['epoch']==g['epoch']==c['epoch']
    summary={p[1]:p for p in rows if p[0]==4}
    assert set(summary)>=required and set(c['owners'])>=required and set(g['owners'])>=required
    for side in (g,c):
        assert all(summary[s][2]==gen for s,gen in side['owners'].items())
    unknown=0
    for slot,p in summary.items():
        for k in (*range(19),21):
            got=sum(win['owners'][slot][k] for win in g['windows'] if slot in win['owners'])
            assert got<=p[k+5]
            unknown+=p[k+5]-got
    assert unknown<=g['outside']
    for slot,p in summary.items():
        assert sum(1 for n in x['notes'].values() if n[1]==slot)<=p[16]
    byframe=defaultdict(list);bykey=defaultdict(list);dupflags=defaultdict(int)
    client=x['projection']['endpoint_groups']
    for e in x['events']:
        slot,tick,seq=e['slot'],e['tick'],e['seq']
        byframe[(slot,e['words'][4],tick)].append(seq)
        bykey[(slot,tick,e['method'],e['leaf'])].append(seq)
        if e['core']:
            p=x['projection']['commands'][e['core']-1]
            pub=p['words'][24]
            e.update(projection=p['projection'],publish_tick=pub,publish_delay=pub-tick,
                     endpoint_views=[v for v in client if v['slot']==slot and v['tick']==pub])
    repeats=[]
    for slot,gen,kind,frame,tick,prior,inside,call in g['duplicates']:
        assert summary[slot][2]==gen and prior<=len(rows)
        dupflags[slot]|=1<<kind
        if inside:
            win,=[w for w in g['windows'] if w['raw'][0]<=tick<=w['raw'][1] and w['raw'][13]<=frame<=w['raw'][14]]
            assert call<=win['raw'][2] and win['owners'][slot][kind]>=1
        same=byframe[(slot,frame,tick)]
        repeats.append(dict(slot=slot,gen=gen,kind=kind,frame=frame,tick=tick,inside=inside,window_call=call,
                            before=[v for v in same if v<=prior],after=[v for v in same if v>prior]))
    assert dict(dupflags)==x['anomalies']
    return dict(game=g,cgame=c,unassigned_counts=unknown,events=x['events'],owner_repeats=repeats,
        same_tick_commands=[v for v in bykey.values() if len(v)>1],summaries=x['summary'],
        wake_delays=[dict(row=i,slot=w[1],tick=w[3],selection_delay=w[11]-w[3] if w[10] else None,
                          frames=w[12]-w[4] if w[10] else None) for i,w in x['wakes'].items()],
        unobserved=x['projection']['unobserved'],other_sets=x['other_sets'],notes=x['notes'],
        trace_sha256=digest([rows,x['projection']]))
def segment(report,label,start,stop,work_id):
    assert label in ['movement','obstacles','prone','crawl','ladder'] and 0<=start<stop
    assert re.fullmatch('[a-f0-9]{64}',work_id)
    selection={};work={}
    for side in ('game','cgame'):
        series=report[side]
        assert not series['outside'] and not report['unassigned_counts']
        middle=series['windows'][1:-1]
        group=[w for w in middle if start<=2000*(w['raw'][0]//2000) and 2000*(w['raw'][0]//2000+1)<=stop]
        assert group and all(w['raw'][0]//2000==group[0]['raw'][0]//2000+i for i,w in enumerate(group))
        assert not any((set(w['owners'])!=a.slots) for w in group)
        work[side]=[(w['raw'][:5]+[w['raw'][11]]+w['raw'][13:],w['owners']) for w in group]
        selection[side]={k:sum(w[k] for w in group) for k in ('cpu_ms','wall_ms','observer28_wall_ms','empty_ms','empty_cpu_ms')}
        selection[side]['bins']=[w['raw'][0]//2000 for w in group]
    assert selection['game']['bins']==selection['cgame']['bins']
    return dict(label=label,time=[start,stop],id=work_id,work=digest([report['trace_sha256'],work]),cost=selection)
def compare(left,right):
    for k in ('label','time','id','work'):assert left[k]==right[k],k
    assert left['cost'] and right['cost']
    return dict(first=left['cost'],second=right['cost'])
if __name__=='__main__':
    first,last=map(int,sys.argv[2:4]);assert 1<=first<=last
    with Path(sys.argv[1]).open('rb') as f:report=receipt(islice(f,first-1,last),a.slots)
    if len(sys.argv)>4:
        groups=json.loads(Path(sys.argv[4]).read_bytes())
        report['segments']=[segment(report,**k) for k in groups]
    print(json.dumps(report))
