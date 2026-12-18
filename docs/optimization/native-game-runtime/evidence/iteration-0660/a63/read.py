"""Read the 28-command diagnostic Training slice from one complete log."""
from pathlib import Path
import hashlib, json, re, struct, sys
if not __debug__:
    raise RuntimeError('Assertions required')
owners={141,220,221,222,223,224,225}
def checksum(p):
    h=2166136261
    for v in p:
        h=((h^v)*16777619)&0xffffffff
    return h
def f(bits):
    return struct.unpack('<f',struct.pack('<I',bits))[0]
def u(v):
    return struct.unpack('<I',struct.pack('<f',v))[0]
def goal(current,request,t):
    # The same binary32 stores and comparisons as C1ATL14_SetGoalInner.
    weight=f(request)
    assert 0<=weight<=1 and 0<=t<=600
    eps=f(0x3a83126f)
    if weight<eps:
        weight=0.
    delta=abs(f(u(weight-f(current))))
    if f(u(delta*t))<eps:
        current=u(weight)
    elif not f(current):
        current=u(weight*eps)
    return [current,u(weight)]
def rows(p):
    result=[]
    nodes=p[22:25]+p[20:22]
    assert p[20:22]==[282,284] and len(set(nodes[:3]))==3
    assert all(0<n<2078 for n in nodes)
    left,center,right=map(f,p[25:28])
    assert 0<=left<=f(u(.99)) and 0<=right<=f(u(.99))
    assert not (left and right) and center==f(u(1.-(left or right)))
    for start in [35,55,75]:
        snapshot={}
        for i,n in enumerate(nodes):
            v=p[start+4*i:start+4*i+4]
            assert all(0<=f(x)<=1 for x in v[:3]) and v[3]<=65535
            assert snapshot.setdefault(n,v)==v,'inconsistent alias'
        result.append(snapshot)
    before,mid,live=result
    assert 0<=f(p[30])<=600
    for n in nodes:
        expected=goal(before[n][0],p[28],f(p[29])) if n in nodes[3:] else before[n][:2]
        assert mid[n][:2]==expected,'SetAnim'
        expected=goal(mid[n][0],p[25+nodes.index(n)],f(u(.05))) if n in nodes[:3] else mid[n][:2]
        assert live[n][:2]==expected,'SetWeight'
    return result

def read(raw):
    out={n:[] for n in sorted(owners)}
    identities={}
    pending=None
    seq=tick=older=0
    for line in raw.splitlines(True):
        if pending is None:
            if b'[A63' in line:
                raise ValueError('unpaired A63')
            if b'[417 prone' not in line:
                continue
            assert line.count(b'[417 prone')==1
            q=re.fullmatch(rb'.*?\[417 prone\] owner=(\d+) tick=(\d+) method=(\d+) start=(-?\d+) duration=-?\d+ fit=-?\d+ terrain=\S+ traces=(\d+)\r?\n',line)
            assert q
            slot,host,method,start,traces=map(int,q.groups())
            if method==9:
                assert slot in out and start>0 and not traces
                pending=(slot,host)
            continue
        q=re.fullmatch(rb'[^\[\r\n]*\[A63\] ([0-9a-f]{768})\r?\n',line)
        assert q,'missing commit or inactive method 9'
        p=list(struct.unpack('>96I',bytes.fromhex(q[1].decode())))
        assert checksum(p[:-1])==p[-1]
        pair=lambda i:p[i]+(p[i+1]<<32)
        seq+=1
        assert p[0]==seq and (p[1],p[9])==pending
        pending=None
        assert p[31:34]==[3,2,1]
        assert p[2] and pair(3) and pair(5) and pair(7)
        ident=(p[2],pair(3),pair(5),pair(7),p[34])
        assert identities.setdefault(slot,ident)==ident
        assert tick<=host<2**31 and 0<=p[10]<host
        tick=host
        assert p[11]==p[12]==p[13] and p[11] in (p[10],host)
        prev=p[11]!=host
        older+=prev
        if prev:
            assert host-p[10] in (50,100,150)
        assert pair(14)+1==pair(16)
        assert p[19] in (p[18],host)
        events=out[slot]
        if events:
            assert events[-1]['rev_after']<=pair(14)
        pre,mid,live=rows(p)
        if events and events[-1]['rev_after']==pair(14):
            assert p[11]==events[-1]['tree']
            for n in pre.keys() & events[-1]['live'].keys():
                assert pre[n]==events[-1]['live'][n]
        events.append(dict(seq=seq,host=host,tree=p[11],previous=prev,pose=p[18:20],
                           rev_before=pair(14),rev_after=pair(16),targets=p[22:25],
                           requests=p[25:28],script=p[28:31],before=pre,after_set=mid,live=live,
                           pair_changed=[n for n in p[20:22] if pre[n]!=live[n]],
                           pair_intermediate_only=[n for n in p[20:22] if pre[n]==live[n]!=mid[n]],
                           phase_cycle_changed=[n for n in pre if pre[n][2:]!=live[n][2:]]))
    assert pending is None and seq==28 and all(len(v)==4 for v in out.values())
    assert len({v[1] for v in identities.values()})==1
    for i in [2,3,4]:
        assert len({v[i] for v in identities.values()})==7
    return dict(sha256=hashlib.sha256(raw).hexdigest(),previous=older,current=seq-older,
                matches_E0333_split=older==14,identity=identities,events=out)
if __name__=='__main__':
    print(json.dumps(read(Path(sys.argv[1]).read_bytes())))
