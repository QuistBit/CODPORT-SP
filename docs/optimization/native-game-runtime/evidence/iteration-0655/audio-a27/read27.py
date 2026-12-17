"""Read one selected map from a private log. No manual concatenation across maps."""
from pathlib import Path
import json,re,sys
if not __debug__:raise RuntimeError('assertions required')
ids=(229,230,231,273,274,275,276)
slots={141,220,221,222,223,224,225}
def checksum(rows):
    h=2166136261
    for row in rows:
        for x in row:h=((h^x)*16777619)&0xffffffff
    return h
def frames(lines):
    block=None
    for line in lines:
        if b'[A27]' not in line:continue
        assert line.count(b'[A27]')==1
        t=line.split(b'[A27]')[1].strip().split()
        assert t and all(v.isdigit() and len(v)<=10 and int(v)<2**32 for v in t[1:])
        x=list(map(int,t[1:]))
        if t[0]==b'B':
            assert block is None and len(x)==2 and any(x)
            block=x;rows=[]
        elif t[0]==b'R':
            assert block and len(x)==33 and x[0]==len(rows)+1<=256
            rows.append(x[1:])
        else:
            assert block and t[0]==b'E' and x==block+[len(rows),0,checksum(rows)]
            yield block,rows
            block=None
    assert block is None,'unclosed map'
def analyse(rows,required):
    last=-1;owners={};revs={};out=[];wires={}
    for x in rows:
        slot,gen,slo,shi,t,pre,post,bl,bh,al,ah,method,node,other,path=x[:15]
        assert slot in slots and gen and (shi or slo)
        assert owners.setdefault(slot,(gen,slo,shi))==(gen,slo,shi)
        before=(bh<<32)|bl;after=(ah<<32)|al
        assert before>=revs.get(slot,0) and after==before+1
        revs[slot]=after
        assert last<=t<=x[24]<2**31 and pre<=t and post<=t
        last=t
        assert path in (1,2,3) and (path!=1 or pre==post==t) and (path!=2 or pre==post<t)
        assert x[25]==29 and x[26]<128 and x[23]<128 and x[30]<=x[29]
        assert all((v&0x7fffffff)<=0x3f800000 and (v<=0x3f800000 or v==0x80000000) for v in x[15:21]+[x[27]])
        wire=wires.get(slot)
        if wire and t<wire[0]:assert x[24:27]==wire
        wires[slot]=x[24:27]
        if method==9:
            assert node and other
            result='update_prone'
        else:
            assert node in ids and not other
            bit=1<<ids.index(node)
            assert bool(x[23]&bit)==(x[15]!=x[16] or x[21]!=x[22])
            assert x[26]&bit or not x[27]
            if pre!=post:result='clock_changed'
            elif (x[15]&0x7fffffff or x[21]) and not (x[16]&0x7fffffff or x[22]):
                result='committed_zero_edge'
            elif x[23]&bit:result='other_phase_change'
            elif x[19]!=x[20]:result='goal_only_for_phase'
            else:result='phase_held'
        out.append(dict(slot=slot,tick=t,method=method,ordinal=node,result=result,words=x))
    assert rows and set(owners)>=required
    return out
def parse(lines,index,required):
    data=list(frames(lines))
    assert 0<=index<len(data)
    epoch,rows=data[index]
    return dict(map_index=index,epoch=epoch,commands=analyse(rows,required))
if __name__=='__main__':
    with Path(sys.argv[1]).open('rb') as f:
        print(json.dumps(parse(f,int(sys.argv[2]),slots)))
