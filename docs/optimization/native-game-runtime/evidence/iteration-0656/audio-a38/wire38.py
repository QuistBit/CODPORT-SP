"""Verify original A38 payloads against A28; never rewrite or mask an A28 row."""
from contextlib import contextmanager
import hashlib,struct,re
from collections import Counter
import join as j
if not __debug__:raise RuntimeError('assertions required')
a=j.a
ids={struct.unpack('<I',struct.pack('<f',k))[0]:i for i,k in enumerate(a.ids)}
def numeric(t):
    assert all(x.isdigit() and len(x)<=10 and int(x)<2**32 for x in t)
    return list(map(int,t))
def capture(lines,tag):
    rows=[];epoch=None;closed=False;part=0
    for b in lines:
        if tag not in b:continue
        assert not closed and len(b)<1024 and b.endswith(b'\n') and b.count(tag)==1
        t=b.split(tag)[1].split()
        if t[0]==b'B':
            assert not epoch
            epoch=numeric(t[1:]);assert len(epoch)==2 and any(epoch)
        elif t[0]==b'R':
            assert epoch and numeric(t[1:3])==[len(rows)+1,part] and len(rows)<1024
            assert len(t)==(56 if part==3 else 58)
            assert all(re.fullmatch(rb'[a-f0-9]{1,8}',k) for k in t[3:])
            x=[int(v,16) for v in t[3:]]
            if part==0:record=x
            else:
                assert record[:7]==x[:7]
                record.extend(x[7:])
            part=(part+1)%4
            if not part:
                assert len(record)==197 and record[6]
                rows.append(record)
        else:
            assert epoch and rows and not part and t[0]==b'E'
            assert numeric(t[1:])==epoch+[len(rows),0,a.checksum(rows)]
            closed=True
    assert closed
    return epoch,rows

def project(words):
    assert len(words)==190
    mask=0;phases=[0]*7;weights=[0]*7
    for i,k in enumerate(words[120:180]):
        if k not in ids:continue
        n=ids[k]
        assert not mask&(1<<n)
        mask|=1<<n;phases[n]=words[60+i];weights[n]=words[i]
    assert mask
    return [mask,a.checksum([words]),*phases,*weights]

def index(raw,events,server):
    first={};seen=Counter()
    for x in events:
        k=tuple(x[:3]);prefix=x[:20]
        assert first.setdefault(k,prefix)==prefix
        seen[k]+=1 if server else x[29]
    assert list(first)==[tuple(x[:3]) for x in raw]
    result={}
    for x in raw:
        k=tuple(x[:3]);actual=first[k]
        assert seen[k]==x[6] and x[:6]==actual[:6]
        assert project(x[7:])==actual[4:20]
        result[k]=(tuple(actual),x[7:])
    return result

def pair(server,client):
    approved=set();diff=[]
    for k,(b,y) in client.items():
        assert k in server
        p,x=server[k]
        assert p[:5]==b[:5]
        changes=[]
        for i,(before,after) in enumerate(zip(x,y)):
            if before==after:continue
            if (before,after)!=(0x80000000,0):
                raise ValueError(f'noncanonical word at slot={k[0]} gen={k[1]} tick={k[2]} index={i}')
            changes.append(i)
        if changes:
            diff.append(dict(slot=k[0],gen=k[1],tick=k[2],indices=changes,raw_hashes=[p[5],b[5]]))
        approved.add((p,b))
    return approved,diff

def proof(stream,lo=1,hi=None):
    assert lo>=1 and (hi is None or hi>=lo)
    lines=[];order=[];seen=None;h=hashlib.sha256()
    tags=(b'[A38S]',b'[A28S]',b'[A38C]',b'[A28C]')
    for i,b in enumerate(stream,1):
        if i<lo:continue
        if hi is not None and i>hi:break
        seen=i;h.update(b)
        found=[t for t in tags if t in b]
        if not found:continue
        assert len(found)==1 and len(b)<1024 and len(lines)<41992 and b.endswith(b'\n')
        tag=found[0]
        if not order or order[-1]!=tag:order.append(tag)
        lines.append(b)
    assert seen and (hi is None or seen==hi) and order==list(tags)
    es,rs=capture(lines,tags[0]);ec,rc=capture(lines,tags[2])
    s,gs=j.block(lines,tags[1]);c,gc=j.block(lines,tags[3])
    assert es==ec==s==c
    sv=index(rs,gs,True);cg=index(rc,gc,False)
    approved,changes=pair(sv,cg)
    return approved,dict(interval=h.hexdigest(),epoch=s,server=len(sv),client=len(cg),
        client_visits=sum(x[6] for x in rc),changed_keys=changes,negative_zero_words=sum(len(x['indices']) for x in changes),
        server_unseen=len(set(sv)-set(cg)))
@contextmanager
def certified(stream,lo=1,hi=None):
    approved,report=proof(stream,lo,hi)
    assert not j.certified_pairs
    j.certified_pairs=approved
    try:yield report
    finally:j.certified_pairs=set()
