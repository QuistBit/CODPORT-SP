"""Exact current-pass accounting, conditioned on an A42 and A40 accepted map."""
import hashlib,sys,json,re,bisect
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
fields='calls paused no_dispatch no_source scans examined dispatches source_calls phase_ticks scan_ticks dispatch_ticks source_ticks'.split()
header='tick gen_lo gen_hi initial drains drain_pauses notified woken notify_ticks early_requested after_wave_one'.split()
def phase(v):
    count,paused,idle,none,scans,examined,dispatch,source,total,scan,chosen,body=v
    assert paused<=count and idle<=none<=count
    assert scans==dispatch+count-paused and source<=dispatch<=examined
    assert count-idle<=dispatch and count-none<=source and (idle<count or not dispatch) and (none<count or not source)
    assert count or not any(v)
    assert scan+chosen<=total and body<=chosen
    return dict(zip(fields,v))
def record(v):
    assert len(v)==35
    x=dict(zip(header,v))
    x['generation']=x.pop('gen_lo')+(x.pop('gen_hi')<<32)
    assert x['generation'] and x['tick']<2**31 and x['initial']<=256
    e=x['early']=phase(v[11:23]);l=x['late']=phase(v[23:])
    assert x['drains'] and x['drains']-x['drain_pauses'] in (0,1)
    assert e['calls']==x['early_requested']>0 and x['after_wave_one']<e['calls']
    assert e['paused']<=x['drain_pauses'] and l['calls']-l['paused'] in (0,1)
    assert x['notified'] or not (x['woken'] or x['notify_ticks'])
    assert x['initial'] or not (x['after_wave_one'] or x['notified'])
    if l['calls']:assert x['drains']>x['drain_pauses']
    return x
def summarize(rows):
    out={k:sum(r[k] for r in rows) for k in header[3:]}
    out['generations']=len(rows)
    for side in ('early','late'):
        out[side]={k:sum(r[side][k] for r in rows) for k in fields}
    out['early_and_late_source']=sum(bool(r['early']['source_calls'] and r['late']['source_calls']) for r in rows)
    out['late_source_after_idle_early']=sum(bool(not r['early']['dispatches'] and r['late']['source_calls']) for r in rows)
    out['late_incomplete_or_absent']=sum(r['late']['calls']==r['late']['paused'] for r in rows)
    return out
def verify(stream,d,profiles,prior):
    received=[];checksum=2166136261;closed=False;last=0
    digest=hashlib.sha256()
    for i,b in enumerate(stream,1):
        if i<d['course']['first']:continue
        if i>d['course']['last']:break
        digest.update(b)
        if b'[A43' not in b:continue
        assert not closed and (not last or i==last+1) and len(b)<1024 and b.count(b'[A43')==1
        last=i
        m=re.fullmatch(rb'[^\r\n]*?\[A43\] ([RE]) ([a-f0-9 ]+)\r?\n',b)
        assert m
        values=m[2].split(b' ')
        if m[1]==b'E':
            assert len(values)==7 and all(re.fullmatch(rb'(0|[1-9][0-9]{0,19})',x) for x in values)
            epoch,hz,count,bad,immediate,woken,ck=map(int,values)
            assert epoch==prior['epoch'] and hz==prior['hz'] and not bad and len(received)==count>0
            assert immediate<2**32 and woken<2**32 and (immediate or not woken)
            for x in [immediate,woken]:checksum=((checksum^x)*16777619)&0xffffffff
            assert checksum==ck and last+1==prior['rows'][0]['line']
            closed=True
            continue
        assert len(values)==36 and values[0]==str(len(received)+1).encode() and len(received)<8192
        assert all(re.fullmatch(rb'(0|[1-9a-f][0-9a-f]{0,7})',x) for x in values[1:])
        v=[int(x,16) for x in values[1:]]
        for x in v:checksum=((checksum^x)*16777619)&0xffffffff
        r=record(v)
        if received:assert received[-1]['tick']<r['tick'] and received[-1]['generation']<r['generation']
        received.append(r)
    assert closed and digest.hexdigest()==d['interval_sha256']
    ticks=[r['tick'] for r in received]
    def portion(a,b):return received[bisect.bisect_left(ticks,a):bisect.bisect_right(ticks,b)]
    counted=late=0
    for p in prior['rows']:
        q=p['stages']['triggers']
        u=summarize(portion(p['first'],p['last']))
        assert not q['failed'] and (u['drains'],u['drain_pauses'])==(q['calls'],q['paused'])
        assert u['early']['phase_ticks']+u['notify_ticks']<=q['sum_ticks']
        counted+=u['generations']
    for p in profiles.get('vm_current',[]):
        u=summarize(portion(p['first'],p['last']))['late']
        assert not p['failed'] and (u['calls'],u['paused'])==(p['calls'],p['paused'])
        assert u['phase_ticks']<=p['sum_ticks']
        late+=u['calls']
    total=summarize(received)
    assert counted==len(received) and late==total['late']['calls']
    return dict(hz=hz,total=total,empty=summarize([r for r in received if not r['initial']]),
        nonempty=summarize([r for r in received if r['initial']]),
        notified=summarize([r for r in received if r['notified']]),
        immediate_calls=immediate,immediate_woken=woken,rows=received)
def main():
    import gate38,course,verify40,verify42
    d=json.loads(json.dumps(gate38.train()))
    assert d['accepted']
    with Path(sys.argv[1]).open('rb') as f:
        rows,proof=verify40.verify(f,d)
        f.seek(0)
        data=verify42.split(f,d,rows,proof)
        f.seek(0)
        details=verify(f,d,rows,data)
    result=verify40.p.summarize(d,rows,course.characterize(d))
    result['A40']=proof
    result['A43']=details
    result['A42']=data
    data['by_bin']={k:verify42.section(data,v) for k,v in result['by_bin'].items()}
    data['common']={k:verify42.section(data,v['profile']) for k,v in result['common'].items()}
    return result
if __name__=='__main__':
    try:out=main()
    except (AssertionError,ValueError,TypeError,KeyError,IndexError,StopIteration,OverflowError,OSError) as exc:
        print(json.dumps(dict(valid_input=False,issue=type(exc).__name__)));sys.exit(2)
    print(json.dumps(out,separators=(',',':')))
