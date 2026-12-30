"""Retained profile accounting. Read exactly one A38 map. No attribution of QPC to an actor."""
from pathlib import Path
import sys,hashlib,json,re
import profile39 as p
if not __debug__:raise RuntimeError('assertions required')
def verify(lines,d):
    ep=d['A38']['epoch']
    epoch=(ep[0]<<32)|ep[1]
    h=hashlib.sha256()
    ends=[];anchor=[]
    start,stop=(d['course'][k] for k in ('first','last'))
    for i,b in enumerate(lines,1):
        if i<start:continue
        if i>stop:break
        h.update(b)
        if b'[A30G] B ' in b:anchor.append(i)
        if b'[A40' not in b:continue
        assert b.count(b'[A40')==1 and len(b)<1024 and len(ends)<3
        match=re.fullmatch(rb'[^\r\n]*?\[A40\] E((?: (?:0|[1-9][0-9]{0,19})){8})\r?\n',b)
        assert match
        lane,e,before,n,attempts,done,bad,ck=map(int,match[1].split())
        assert lane==len(ends) and e==epoch and bad==0 and 0<done==attempts<2**32
        assert 0<=before<n<=100000 and ck<2**32
        ends.append((i,before,n,done,ck))
    assert h.hexdigest()==d['interval_sha256'] and len(ends)==3 and anchor==[ends[-1][0]+1]
    lines.seek(0)
    rows=p.parse(lines,d)
    receipts=[]
    for lane,stages in enumerate((p.MAIN,p.HOST,p.ANIM)):
        i,before,n,done,ck=ends[lane]
        group=sorted((r for s in stages for r in rows.get(s,[])),key=lambda r:r['line'])
        assert n==len(group) and done==sum(r['calls'] for r in group)
        tail=group[before:]
        assert [r['line'] for r in tail]==list(range(i-len(tail),i))
        if lane:assert tail[0]['line']==ends[lane-1][0]+1
        else:cut=tail[0]['line']
        assert all(r['line']<cut for r in group[:before])
        assert [r['stage'] for r in tail]==[s for s in stages if s in rows] if lane==2 else (
            len(set(r['stage'] for r in tail))==len(tail) and len({r['first'] for r in tail})==1)
        acc=0
        for r in group:
            code=(p.FRAME if lane!=2 else p.ANIM).index(r['stage'])
            for word in (code,r['first'],r['last'],r['calls'],r['sum_ticks'],r['sum_ticks']>>32):
                acc=((acc^word)*16777619)&0xffffffff
        assert acc==ck
        receipts.append(dict(lane=lane,rows=n,calls=done,tail=n-before,first_tail=tail[0]['line'],receipt=i))
    a=d['measurements']['game']['windows']
    count=lambda s:sum(r['calls'] for r in rows.get(s,[]))
    selected=lambda k:sum(v[k] for w in a for v in w['owners'].values())
    note,bucket=count('course_note'),count('bucket_vm')
    assert note>=selected(11) and bucket>=selected(10)
    games=rows['game']
    matches=(sum(w['raw'][2] for w in a)==count('game') and
             sum(w['raw'][4] for w in a)==sum(r['calls']-r['paused'] for r in games) and
             [a[0]['raw'][0],a[-1]['raw'][1]]==[games[0]['first'],games[-1]['last']])
    return rows,dict(complete_emission=True,receipts=receipts,game_requests_and_span_match=matches,
                     course_note=note,selected_notify=selected(11),bucket_vm=bucket,selected_bucket=selected(10))
def main():
    import gate38,course
    d=json.loads(json.dumps(gate38.train()))
    assert d['accepted']
    with Path(sys.argv[1]).open('rb') as f:rows,proof=verify(f,d)
    result=p.summarize(d,rows,course.characterize(d))
    result['A40']=proof
    return result
if __name__=='__main__':
    try:out=main()
    except (AssertionError,ValueError,TypeError,KeyError,IndexError,StopIteration,OverflowError,OSError) as exc:
        print(json.dumps(dict(valid_input=False,issue=type(exc).__name__)));sys.exit(2)
    print(json.dumps(out,separators=(',',':')))
