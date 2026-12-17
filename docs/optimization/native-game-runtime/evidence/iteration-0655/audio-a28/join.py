"""Read the selected, complete map interval from a private retained log."""
import sys,re,json
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'audio-a27'))
import read27 as a
def block(lines,tag):
    epoch=None;rows=[];closed=False
    for line in lines:
        if tag not in line:continue
        assert line.count(tag)==1 and not closed
        parts=line.split(tag)[1].split()
        assert parts
        kind=parts[0]
        if kind==b'R':
            assert epoch and len(parts)==36 and parts[1].isdigit() and int(parts[1])==len(rows)+1<=1024
            assert all(re.fullmatch(rb'[0-9a-f]{1,8}',x) for x in parts[2:])
            rows.append([int(x,16) for x in parts[2:]])
        else:
            assert all(x.isdigit() and len(x)<=10 and int(x)<2**32 for x in parts[1:])
            v=list(map(int,parts[1:]))
            if kind==b'B':
                assert not epoch and len(v)==2 and any(v)
                epoch=v
            else:
                assert kind==b'E' and rows and v==epoch+[len(rows),0,a.checksum(rows)]
                closed=True
    assert closed
    return epoch,rows

def join(lines,required):
    tagged=[]
    for line in lines:
        if b'[A27]' in line or b'[A28' in line:
            assert len(tagged)<2310
            tagged.append(line)
    ((epoch,raw),)=list(a.frames(tagged))
    commands=a.analyse(raw,required)
    es,server=block(tagged,b'[A28S]')
    ec,client=block(tagged,b'[A28C]')
    assert es==epoch==ec
    index={};last={};anchors={};owners={}
    for s in server:
        slot,gen,tick,cfg,mask=s[:5]
        assert slot in a.slots and gen and cfg and 0<mask<128 and not any(s[20:31]+s[33:])
        assert owners.setdefault(slot,gen)==gen
        assert last.get(slot,-1)<tick<2**31,'repeated or reversed server tick'
        last[slot]=tick
        for n in range(7):
            assert bool(mask&(1<<n))==bool(s[13+n]) and (s[13+n] or not s[6+n])
            assert s[13+n]<=0x3f800000 and (s[6+n]<=0x3f800000 or s[6+n]==0x80000000)
        key=slot,tick
        index[key]=s
        first,stop=s[31:33]
        if first:
            assert 0<first<=stop<=len(raw) and raw[first-1][0]==slot
            for n in range(first-1,stop):
                x=raw[n]
                if x[0]!=slot:continue
                assert n not in anchors and x[1]==gen and x[24:27]==[tick,29,mask]
                if x[12] in a.ids:assert x[27]==s[6+a.ids.index(x[12])]
                anchors[n]=key
        else:assert not stop
    assert set(anchors)=={n for n,x in enumerate(raw) if x[26]}
    assert anchors and {k[0] for k in anchors.values()}>=required
    def interval(c):
        return c[0],c[2],c[20],c[21],c[23],c[24]
    groups={interval(c):c for c in client}
    assert len(groups)==len(client)
    used=set();positive=set();draws={};views=[]
    for c in client:
        slot,gen,tick=c[:3];role,peer,snap,first,end,f,g,pose,lastpose,count,diff,lo,hi,same=c[20:]
        key=slot,tick
        assert key in index and c[:20]==index[key][:20]
        assert not lo and not hi and role in (1,2,3) and first<=end<2**31 and count==end-first+1
        assert diff+same<count and tick<=snap<2**31
        if not diff:assert f==g
        if same==count-1:assert pose==lastpose
        if role==1:assert not peer and not f and not g
        else:
            assert 0<f<=0x3f800000 and 0<g<=0x3f800000 and (tick<peer if role==2 else tick>peer)
            if (slot,peer) in index:
                match=groups[(slot,peer,5-role,tick,first,end)]
                assert c[25:]==match[25:] and (snap<match[22] if role==2 else snap>match[22])
        if role!=3 or (slot,peer) not in index:
            draws.setdefault(slot,[]).append((first,end))
        used.add(key)
        if role!=2 or f!=0x3f800000 or diff:positive.add(key)
        views.append(dict(slot=slot,tick=tick,role=role,other_tick=peer,snapshot=snap,frames=[first,end],
                          submissions=count,same_fraction_and_pose_hash=same,fraction_changes=diff,
                          zero_A_weight_throughout=role==2 and f==0x3f800000 and not diff))
    for k,v in draws.items():
        v.sort()
        assert all(x[1]<y[0] for x,y in zip(v,v[1:]))
    assert {k[0] for k in used}>=required
    missing=[]
    for slot,tick in sorted(set(index)-used):
        seen=[t for k,t in used if slot==k]
        missing.append(dict(slot=slot,tick=tick,between_submitted=bool(seen and min(seen)<tick<max(seen))))
    for n,r in enumerate(commands):
        r['projection']='no_tracked_leaf' if n not in anchors else 'submitted_endpoint' if anchors[n] in positive else 'only_zero_A_weight' if anchors[n] in used else 'not_observed'
    return dict(epoch=epoch,commands=commands,unobserved=missing,endpoint_groups=views)
if __name__=='__main__':
    with Path(sys.argv[1]).open('rb') as f:
        if len(sys.argv)>2:
            from itertools import islice
            first,last=map(int,sys.argv[2:])
            assert 1<=first<=last
            f=islice(f,first-1,last)
        print(json.dumps(join(f,a.slots)))
