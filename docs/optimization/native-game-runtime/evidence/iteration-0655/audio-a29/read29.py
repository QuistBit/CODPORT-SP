"""Read bounded records from a retained, single Training map only."""
import sys,json,re
from pathlib import Path
from collections import Counter
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'audio-a28'))
import join as projection
a=projection.a
def records(lines):
    epoch=None;closed=False;rows=[]
    for l in lines:
        if b'[A29]' not in l:continue
        assert not closed and l.count(b'[A29]')==1
        z=l.split(b'[A29]')[1].split()
        if z[0]==b'R':
            assert epoch and len(z)==30 and z[1].isdigit() and int(z[1])==len(rows)+1<=1024
            assert all(re.fullmatch(rb'[a-f0-9]{1,8}',k) for k in z[2:])
            rows.append([int(k,16) for k in z[2:]])
        else:
            assert all(k.isdigit() and len(k)<=10 and int(k)<2**32 for k in z[1:])
            v=list(map(int,z[1:]))
            if z[0]==b'B':assert not epoch and len(v)==2 and any(v);epoch=v
            else:
                assert z[0]==b'E' and rows and len(v)==5 and v[:3]==[len(rows),0,a.checksum(rows)]
                assert v[3]<=v[4]<=32
                pending=v[3];closed=True
    assert closed
    return epoch,rows,pending
def analyse(lines,required,live=False):
    lines=[x for x in lines if any(tag in x for tag in [b'[A27]',b'[A28',b'[A29]'])]
    assert len(lines)<=3336
    ep,rows,pending=records(lines)
    ((epoch,raw),)=list(a.frames(lines))
    assert ep==epoch
    projected=projection.join(lines,required) if live else None
    commands=projected['commands'] if live else a.analyse(raw,required)
    owners={};notes={};wakes={};sums={};linked=set();out=[];sites=[]
    sets=Counter();updates=Counter();ready=Counter()
    for seq,x in enumerate(rows,1):
        typ,slot,gen,tick,frame=x[:5]
        assert slot in a.slots and gen and owners.setdefault(slot,gen)==gen
        if typ==4:
            assert slot not in sums and tick<=frame and x[27]<16
            sums[slot]=x[5:]
            continue
        if typ==5:
            assert x[5] not in a.ids and x[10] and not any(x[11:])
            sets[slot]+=x[10];sites.append(x[:11]);continue
        if typ==2:
            assert x[5] in a.ids and any(x[6:8]) and x[10]==x[11] and not any(x[12:])
            notes[seq]=x;continue
        if typ==3:
            assert x[5] in notes and notes[x[5]][1:5]==x[1:5]
            assert any(x[6:8]) and any(x[8:10]) and x[10] in (0,1)
            assert x[10] and tick<=x[11] and frame<=x[12] or not x[10] and not any(x[11:])
            ready[x[5]]+=1;wakes[seq]=x;continue
        assert typ==1 and x[24]==1 and any(x[7:9]) and any(x[9:11])
        assert x[5]==9 or x[6] in a.ids
        assert x[19]<=4 and x[20]<=1 and x[14]>>8<=3
        assert (x[14]>>8==1)==bool(x[16])
        assert bool(x[18])==bool(x[19])
        if x[5]==2:sets[slot]+=1
        if x[5]==9:updates[slot]+=1
        origin=None
        if x[17]:
            w=wakes[x[17]]
            assert w[10] and w[6:10]==x[7:11] and w[11:15]==[tick,frame,x[16],x[14]>>8]
            origin=dict(slot=w[1],note=w[5],ordinal=notes[w[5]][5],task=x[9:11])
        tag=x[23]
        if tag:
            assert 1<=tag<=len(raw) and tag not in linked
            r=raw[tag-1]
            assert r[:2]==[slot,gen] and r[4]==tick and r[11:13]==x[5:7]
            linked.add(tag);edge=commands[tag-1]['result']
        else:edge='no_core_receipt'
        if x[18]>1:verdict='multiple_reset_branches'
        elif x[18] and edge=='committed_zero_edge':
            verdict='forced_zero_edge' if x[20] else 'inactive_zero_edge'
        elif x[18]:verdict='reset_branch_only'
        else:verdict=edge
        out.append(dict(seq=seq,slot=slot,tick=tick,method=x[5],leaf=x[6],fn_pc_line=x[11:14],
                        path=x[14]&255,lane=x[14]>>8,bucket=x[16]-1 if x[16] else None,
                        wake=origin,core=tag,verdict=verdict,words=x))
    assert linked==set(range(1,len(raw)+1))
    assert set(sums)>=required
    for slot,x in sums.items():
        assert x[12]==sets[slot] and x[13]==updates[slot]
    assert all(n[10]==ready[i] for i,n in notes.items())
    assert pending==sum(not x[10] for x in wakes.values())
    if live:
        assert all(slot in sums for slot in owners)
        for slot in required:
            x=sums[slot]
            assert x[0] and x[1] and x[2] and x[4] and x[21]
    return dict(epoch=ep,events=out,summary=sums,anomalies={s:x[22] for s,x in sums.items() if x[22]},
                other_sets=sites,notes=notes,wakes=wakes,not_selected=pending,projection=projected)
if __name__=='__main__':
    from itertools import islice
    with Path(sys.argv[1]).open('rb') as f:
        first,last=map(int,sys.argv[2:])
        assert 1<=first<=last
        print(json.dumps(analyse(islice(f,first-1,last),a.slots,True)))
