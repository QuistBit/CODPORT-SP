"""E0653. Validate a retained sound loop against the exact runtime and both lead and A19 checks."""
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
def verify(w,rdir,data,digest):
    assert sha(data)==digest
    reader=runpy.run_path(str(here/'audio-a19/receive.py'))
    parts=[f.read_bytes() for f in (rdir/'report.json',w/'PAIR.json',w/'plan.txt',w/'startup.jsonl')]
    proof=reader['receive'](data,digest,*parts)
    assert proof['process']=='MATCHED_REPORT' and proof['mixer']=='NONZERO_ADDITION'
    assert proof['delivery']==proof['file_identity']==proof['audible_output']=='UNVERIFIED'
    rows=data.decode('latin1').splitlines()
    seq={}
    for name in ('A06 G','A06 CG','A07'):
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
    srv,cl,dma=seq.values()
    sends=[(v['s'],v['live'])for v in srv if v['tag']=='SEND']
    assert sends==[(v['s'],v['live'])for v in cl if v['tag']=='ACK']==[(5,1),(6,1),(7,1),(8,0)]
    assert [v['tag']for v in dma]==['PIN','PUBLISH']*3+['DROP']
    assert [v['s']for v in dma]==[5,5,6,6,7,7,7]
    assert len({(v['slot'],v['cookie'],v['res'],v['alias'],v['start']) for v in dma})==1
    a,life,add,stop,retire=[one(rows,k) for k in ('A01 STOP','A16 LIFE','A18 ADD','E0607 STOP','E0607 RETIRE')]
    assert dma[-1]['line']<a['line']<life['line']<add['line']<stop['line']<retire['line']<cl[-1]['line']<srv[-1]['line']
    assert int(add['bound'])==1 and 0<int(add['nz'])==proof['count']<=int(add['seen'])==int(life['eligible'])==proof['seen']
    assert int(a['overlap'])==int(life['pre'])+int(life['revisit']) and a['before']==a['ok']==stop['ok']=='1'
    assert a['after']==a['drop']=='0' and int(life['end'])==dma[-1]['last']
    assert int(life['cookie'])==dma[0]['cookie']==int(a['cookie'])==int(add['cookie'])
    assert int(add['slot'])==dma[0]['slot'] and int(add['res'])==dma[0]['res']
    assert srv[-1]['tag']=='REPORT' and cl[-1]['tag']=='ACK' and srv[-1]['c']==cl[-1]['c']==1
    return dict(a19=proof,counts={k:dict(Counter(v['tag']for v in arr))for k,arr in seq.items()},
        sequence_sha256=sha(json.dumps(seq,sort_keys=True).encode()),live=[5,6,7],stop=8,first=dma[0],last=dma[-1],
        direct=a,lifetime=life,addition=add,retirement=retire,ack=cl[-1],report=srv[-1],session_complete=False)
