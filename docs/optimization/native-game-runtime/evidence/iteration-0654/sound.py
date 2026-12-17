"""E0655. Match GAME and CGAME loop acknowledgments in a run without mixer probes."""
from pathlib import Path
import hashlib,json,re,runpy,sys
from collections import Counter
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
def sha(data):return hashlib.sha256(data).hexdigest()
def one(rows,label):
    prefix='['+label+'] '
    (z,)=((i,v)for i,v in enumerate(rows,1) if v.startswith(prefix))
    i,line=z
    tokens=line[len(prefix):].split()
    values=dict(u.split('=') for u in tokens)
    assert len(values)==len(tokens)
    return dict(values,line=i)
def verify(data,digest):
    assert sha(data)==digest
    rows=data.decode('latin1').splitlines()
    seq={}
    for name in ('A06 G','A06 CG'):
        group=seq[name]=[]
        for line_no,s in enumerate(rows,1):
            if not s.startswith('['+name+']'):continue
            tag,*tokens=s[len(name)+3:].split()
            pairs=[v.split('=') for v in tokens]
            values={k:int(v)for k,v in pairs}
            assert len(values)==len(pairs)
            assert all(values[k]==v for k,v in dict(id=178,e=2,a=1,g=1,n=len(group)+1,lost=0).items())
            if values['j']==1:
                if group:assert group[-1]['total']==group[-1]['j']
            else:
                assert group and group[-1]['j']+1==values['j'] and group[-1]['total']==values['total']
            group.append(dict(tag=tag,line=line_no,**values))
        assert group[-1]['j']==group[-1]['total']
    srv,cl=seq.values()
    sends=[(v['s'],v['live'])for v in srv if v['tag']=='SEND']
    assert sends==[(v['s'],v['live'])for v in cl if v['tag']=='ACK']==[(5,1),(6,1),(7,1),(8,0)]
    for k,events in seq.items():
        assert len({v['inc']for v in events})==1 and events[0]['inc']>0
        assert all(v['t']<=u['t']for v,u in zip(events,events[1:]))
        names={'tag','line','n','j','total','lost','t','id','e','a','g','s','live','inc','f','x','y','c'}
        assert all(set(v)==names for v in events)
    assert [v['tag']for v in srv]==('COMMIT SEND REPLY REPORT PRIOR SEND REPLY REPORT PRIOR SEND REPLY REPORT COMMIT PRIOR SEND REPLY REPORT').split()
    assert [v['tag']for v in cl if v['tag']!='REFRESH']==('QUEUE UPDATE ACK QUEUE UPDATE COMPARE ACK QUEUE UPDATE COMPARE ACK QUEUE STOP ACK').split()
    assert all(v['c']==1 for v in srv if v['tag']in('REPLY','REPORT'))
    assert all(v['c']==1 for v in cl if v['tag']in('UPDATE','REFRESH','STOP','ACK'))
    assert [(v['s'],v['live'])for v in cl if v['tag']=='QUEUE']==sends
    assert [(v['s'],v['live'])for v in srv if v['tag']=='REPLY']==sends
    assert [(v['s'],v['live'])for v in srv if v['tag']=='REPORT']==sends
    assert [(v['s'],v['x'],v['y'])for v in cl if v['tag']=='UPDATE']==[(5,5,0),(6,6,5),(7,7,6)]
    assert [(v['s'],v['x'],v['y'])for v in cl if v['tag']=='STOP']==[(7,8,7)]
    assert [(v['s'],v['x'],v['c'])for v in cl if v['tag']=='COMPARE']==[(5,6,31),(6,7,31)]
    active=0
    frames=[]
    for v in cl:
        if v['tag']in('UPDATE','STOP','REFRESH'):
            frames.append(v['f'])
            if v['tag']=='UPDATE':active=v['s']
            if v['tag']=='STOP':active=0
            if v['tag']=='REFRESH':assert v['s']==active==v['x']==v['y'] and v['live']==1
    assert not active and frames==list(range(frames[0],frames[-1]+1))
    stop,retire=[one(rows,k) for k in ('E0607 STOP','E0607 RETIRE')]
    assert stop['line']<retire['line']<cl[-1]['line']<srv[-1]['line']
    assert stop['time']==retire['time']==str(cl[-1]['t'])
    assert stop['ok']==stop['newer']==stop['active']==stop['audible']=='1'
    assert retire['active']==retire['audible']=='0'
    assert stop['owner']==retire['owner']=='178' and stop['gen']==retire['gen']=='1'
    assert all(not x.startswith(('[A01','[A07','[A16','[A18')) for x in rows)
    return dict(counts={k:dict(Counter(v['tag']for v in arr))for k,arr in seq.items()},
        sequence_sha256=sha(json.dumps(seq,sort_keys=True).encode()),live=[5,6,7],stop=8,
        frames=[frames[0],frames[-1]],stop_request=srv[-3],direct=stop,retirement=retire,ack=cl[-1],report=srv[-1],
        delivery_through_reply=True,mixer_observed=False,audible_output='UNVERIFIED')
