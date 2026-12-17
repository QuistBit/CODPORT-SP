"""Positive evidence for one retained cycle after independent process and module checks."""
import json,re,sys
from pathlib import Path
if not __debug__:
    raise RuntimeError('assertions required')
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'audio-a14'))
from trace import G,C,D,parse,match,digest

def verify(rows,life):
    def events(channel):
        stream=[r for r in rows if r['channel']==channel]
        assert stream and stream[-1]['total']==stream[-1]['j']
        for i,r in enumerate(stream):
            match(r,id=178,n=i+1,lost=0)
            assert 0<r['j']<=r['total']<=(16 if channel==D else 128)
            if not i or stream[i-1]['j']==stream[i-1]['total']:
                assert r['j']==1
            else:
                match(r,j=stream[i-1]['j']+1,total=stream[i-1]['total'])
        assert len({r['inc'] for r in stream})==1 and stream[0]['inc']>0
        return stream
    g,c,e=map(events,(G,C,D))
    assert all(a['line']<b['line'] for a,b in zip(rows,rows[1:]))
    assert len({(r['e'],r['a'],r['g']) for r in g+c+e})==1
    assert min(e[0]['e'],e[0]['a'],e[0]['g'])>0 and e[0]['inc']==c[0]['inc']
    sends=[r for r in g if r['tag']=='SEND']
    n=len(sends)-1
    assert n>=1
    assert [r['tag'] for r in g]==['COMMIT','SEND','REPLY','REPORT']+['PRIOR','SEND','REPLY','REPORT']*(n-1)+['COMMIT','PRIOR','SEND','REPLY','REPORT']
    assert [r['tag'] for r in e]==['PIN','PUBLISH']*n+['DROP']
    assert [r['tag'] for r in c if r['tag']!='REFRESH']==['QUEUE','UPDATE','ACK']+['QUEUE','UPDATE','COMPARE','ACK']*(n-1)+['QUEUE','STOP','ACK']
    match(g[0],live=1,s=0)
    match(g[-5],live=0,s=0,c=0,x=g[0]['f'],y=g[0]['c'])
    assert g[0]['c']>0 and g[-5]['f']>g[0]['f']
    first=e[0]
    cookie=first['cookie']
    assert cookie>0 and first['res']>0 and first['start']>=0
    assert 0<=first['slot']<32 or 45<=first['slot']<77
    for r in e:
        assert all(r[k]==first[k] for k in ('cookie','start','slot','alias','res'))
        match(r,dma=0,clock=0,count=0)
    samples=[r for r in rows if r['tag']=='E0606 SAMPLE']
    assert len(samples)==n
    pos=0
    frame=None
    for j,s in enumerate(sends):
        live=int(j<n)
        seq=s['s']
        old=sends[j-1]['s'] if j else 0
        assert seq>old
        match(s,f=g[0]['f'],live=live,c=0 if live else 2)
        i=s['n']-1
        if j:
            match(g[i-1],s=old,live=1,c=1,y=0,x=sends[j-1]['x'],f=s['f'])
        for a in g[i+1:i+3]:
            match(a,s=seq,live=live,c=1,x=s['x'],f=s['f'])
        match(g[i+1],y=seq)
        match(g[i+2],y=1,t=g[i+1]['t'])
        q,r=c[pos:pos+2]
        match(q,s=seq,live=live,x=old,c=0)
        if frame is not None:
            assert q['f']==frame
        frame=q['f']+1
        match(r,s=seq if live else old,live=1,f=frame,x=seq,y=old,c=1)
        if live:
            a,b=e[2*j:2*j+2]
            match(a,s=seq,old=cookie if j else 0,pin=cookie,ok=-1,j=1,total=2)
            match(b,s=seq,old=cookie,pin=cookie,ok=1,j=2,total=2,rev=a['rev'])
            match(samples[j],gen=first['g'],time=r['t'],active=1,audible=1,state=1)
            assert s['line']<a['line']<b['line']<samples[j]['line']<q['line']
        pos+=2
        if live and j:
            match(c[pos],s=old,x=seq,c=31,f=frame,live=1,t=r['t'])
            pos+=1
        ack=c[pos]
        match(ack,s=seq,live=live,c=1,x=q['y']+1,y=0,f=frame,t=r['t'])
        assert s['line']<q['line']<ack['line']<g[i+1]['line']
        pos+=1
        while live and pos<len(c) and c[pos]['tag']=='REFRESH':
            frame+=1
            match(c[pos],s=seq,x=seq,y=seq,c=1,live=1,f=frame)
            pos+=1
    assert pos==len(c)
    drop=e[-1]
    match(drop,s=old,old=0,pin=0,ok=1,j=1,total=1)
    a,st,end=[r for r in rows if r['channel'] in ('A01 STOP','E0607 STOP','E0607 RETIRE')]
    match(a,tag='A01 STOP',gen=first['g'],seq=old,cookie=cookie,start=first['start'],
          floor=1,packet=1,matched=1,before=1,after=0,ok=1,drop=0)
    match(st,tag='E0607 STOP',time=r['t'],gen=first['g'],ok=1,active=1,audible=1,newer=1)
    match(end,tag='E0607 RETIRE',time=r['t'],gen=first['g'],state=1,active=0,audible=0)
    assert s['line']<drop['line']<a['line']<life['line']<st['line']<end['line']<q['line']
    match(life,owner=178,gen=first['g'],seq=old,cookie=cookie,res=first['res'],end=drop['last'])
    assert 0<a['overlap']==life['pre']+life['revisit']<=life['blocks']
    assert life['end']>a['clock'] and 0<life['eligible']<=life['blocks']*4096
    return dict(observed='REPAINT_AND_DIRECT_STOP',cookie=cookie,commands=len(sends),
                blocks=life['blocks'],pre=life['pre'],revisit=life['revisit'],eligible=life['eligible'],
                audible_output='UNVERIFIED',whole_session='UNVERIFIED')

def inspect(data):
    found=[]
    keys='owner gen seq cookie res blocks pre revisit eligible end'.split()
    for i,line in enumerate(data.splitlines(),1):
        if b'[A16' in line:
            assert line.count(b'[A16')==1 and b'[A16 LIFE] ' in line
            fields=line.split(b'[A16 LIFE] ')[1].decode('ascii').split()
            assert len(fields)==len(keys)
            values=dict(line=i)
            for k,field in zip(keys,fields):
                name,_,value=field.partition('=')
                assert name==k and re.fullmatch(r'\d{1,20}',value)
                values[k]=int(value)
            found.append(values)
    assert len(found)==1
    return verify(parse(data),found[0])

if __name__=='__main__':
    try:
        data=Path(sys.argv[1]).read_bytes()
        assert digest(data)['sha256']==sys.argv[2].lower()
        answer=inspect(data)
    except (ValueError,TypeError,IndexError,KeyError,AssertionError,OSError):
        print('UNVERIFIED')
        sys.exit(2)
    print(json.dumps(answer,sort_keys=True))
