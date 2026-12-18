"""A42 requires both the original A40 emission check and exact per-row accounting."""
import hashlib,sys,json,re
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
names='triggers goals rig jumper_begin moody_begin moody_end jumper_end'.split()
fields='calls paused failed sum_ticks'.split()
def aggregate(rows,hz):
    result={}
    for s in names:
        totals={k:sum(r['stages'][s][k] for r in rows) for k in fields}
        totals['qpc_ms']=1000*totals['sum_ticks']/hz
        result[s]=totals
    return result
def split(stream,d,profiles,receipt):
    assert receipt['complete_emission']
    parents=profiles['native_other']
    assert 0<len(parents)<=1536
    epoch,hz=parents[0]['epoch'],parents[0]['hz']
    acc=2166136261;rows=[];prev=None;closed=False
    digest=hashlib.sha256()
    for i,line in enumerate(stream,1):
        if i<d['course']['first']:continue
        if i>d['course']['last']:break
        digest.update(line)
        if b'[A42' not in line:continue
        assert not closed and len(line)<1024 and line.count(b'[A42')==1
        assert not prev or prev+1==i
        prev=i
        m=re.fullmatch(rb'[^\r\n]*?\[A42\] ([RE])((?: (?:0|[1-9][0-9]{0,19})){5,31})\r?\n',line)
        assert m
        values=list(map(int,m[2].split()))
        if m[1]==b'E':
            assert values==[epoch,hz,len(parents),0,acc] and len(rows)==len(parents)
            assert receipt['receipts'][0]['first_tail']==i+1
            closed=True
            continue
        assert len(values)==31 and len(rows)<len(parents)
        p=parents[len(rows)]
        assert values[:3]==[len(rows)+1,p['first'],p['last']]
        words=values[1:3]
        stages={}
        for j,s in enumerate(names):
            v=values[3+4*j:7+4*j]
            calls,paused,failed,total=v
            assert paused+failed<=calls<2**32 and total<2**64 and total<=calls*p['max_call_ticks']
            if s in ('goals','rig','jumper_begin','moody_begin'):assert not paused
            words.extend(v+[total>>32])
            stages[s]=dict(zip(fields,v))
        for word in words:acc=((acc^word)*16777619)&0xffffffff
        assert all(sum(x[k] for x in stages.values())==p[k] for k in fields)
        rows.append(dict(first=p['first'],last=p['last'],line=i,parent=p['line'],stages=stages))
    assert closed and digest.hexdigest()==d['interval_sha256']
    return dict(rows=rows,totals=aggregate(rows,hz),parent={k:sum(x[k] for x in parents) for k in fields},
                epoch=epoch,hz=hz)
def section(data,entry):
    start,stop=entry['bounds']
    grouped=[r for r in data['rows'] if start<=r['first'] and r['last']<stop]
    result=aggregate(grouped,data['hz']) if grouped else None
    parent=entry['contained'].get('native_other')
    assert bool(parent)==bool(result)
    if result:
        for k in fields:assert sum(v[k] for v in result.values())==parent[k]
    return dict(contained=result,parent_aligned=entry['aligned_frame_counts'],
                crossing=entry['crossing_lines'].get('native_other',[]))
def main():
    import gate38,course,verify40
    d=json.loads(json.dumps(gate38.train()))
    assert d['accepted']
    with Path(sys.argv[1]).open('rb') as f:
        rows,proof=verify40.verify(f,d)
        f.seek(0)
        data=split(f,d,rows,proof)
    result=verify40.p.summarize(d,rows,course.characterize(d))
    result['A40']=proof
    result['A42']=data
    data['by_bin']={k:section(data,v) for k,v in result['by_bin'].items()}
    data['common']={k:section(data,v['profile']) for k,v in result['common'].items()}
    return result
if __name__=='__main__':
    try:out=main()
    except (AssertionError,ValueError,TypeError,KeyError,IndexError,StopIteration,OverflowError,OSError) as exc:
        print(json.dumps(dict(valid_input=False,issue=type(exc).__name__)));sys.exit(2)
    print(json.dumps(out,separators=(',',':')))
