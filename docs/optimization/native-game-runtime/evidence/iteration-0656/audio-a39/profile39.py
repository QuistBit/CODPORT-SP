"""Retained records only. Re-run the A38 gate before deriving A35 course windows."""
from collections import defaultdict
import hashlib, json, re, sys, bisect
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
MAIN='game gsc entities ai game_post'.split()
HOST='native course vm_current vm_exclusive native_other actors bucket_admit bucket_vm bucket_post'.split()
ANIM=('controller pose publish discard_pose prior_pose motion ladder_up ladder_down sweep floor ladder_trace '
      'course_begin course_step course_drain course_sample course_bucket course_note locomotion_kernel').split()
FRAME=MAIN+HOST
FMT={'FRAME':'epoch first last hz ticks calls paused failed sum_ticks max_tick_ticks max_call_ticks',
     'ANIM':'epoch first last hz calls failed actors ladder_actors sum_ticks max_tick_ticks max_call_ticks iterations max_iter max_nodes max_leaves ladder_mask'}
def parse(stream,report):
    first,last=(report['course'][k] for k in ('first','last'))
    hi,lo=report['A38']['epoch']
    epoch=(hi<<32)|lo
    hz=report['measurements']['game']['hz']
    assert hz>0 and epoch>0
    digest=hashlib.sha256()
    rows=defaultdict(list)
    previous={}
    count=0
    for i,b in enumerate(stream,1):
        if i<first:continue
        if i>last:break
        digest.update(b)
        if b'[OPT_FRAME' not in b and b'[OPT_ANIM' not in b:continue
        assert b.endswith(b'\n') and len(b)<1024 and b.count(b'[OPT_')==1
        match=re.fullmatch(rb'[^\r\n]*?\[OPT_(FRAME|ANIM)\] stage=([a-z_]+) ([a-z0-9_= ]+)\r?\n',b)
        if not match:raise ValueError(f'profile syntax at {i}')
        kind,s,args=[x.decode('ascii') for x in match.groups()]
        assert s in (FRAME if kind=='FRAME' else ANIM)
        keys=FMT[kind].split()
        values=args.split(' ')
        assert len(values)==len(keys)
        r={}
        for k,v in zip(keys,values):
            assert re.fullmatch(k+r'=(0|[1-9][0-9]{0,19})',v)
            r[k]=int(v.split('=')[1])
            assert r[k]<2**(64 if k in ('epoch','hz','iterations') or k.endswith('_ticks') else 32)
        assert r['epoch']==epoch and r['hz']==hz
        x,y,c=r['first'],r['last'],r['calls']
        assert x<=y<2**31 and y-x<250 and c>0 and r['failed']+r.get('paused',0)<=c
        assert 0<=r['max_call_ticks']<=r['max_tick_ticks']<=r['sum_ticks']<=r['max_call_ticks']*c
        assert r['sum_ticks']<=r['max_tick_ticks']*(y-x+1)
        if kind=='ANIM':
            assert r['ladder_actors']<=r['actors']<=min(1024,c) and r['ladder_mask']<16
            assert r['max_iter']<=r['iterations']<=r['max_iter']*c
        else:
            assert 0<r['ticks']<=y-x+1
            assert r['sum_ticks']<=r['ticks']*r['max_tick_ticks']
            unit='main' if s in MAIN else 'host'
            if unit in previous:
                p=previous[unit]
                assert x>=p['first']+250 or (x==p['first'] and y==p['last'] and r['ticks']==p['ticks']
                                             and FRAME.index(s)>FRAME.index(p['stage']) and i==p['line']+1)
            previous[unit]=r
        assert not rows[s] or x>=rows[s][-1]['first']+250
        r.update(line=i,stage=s)
        rows[s].append(r)
        count+=1
        assert count<=100000
    assert digest.hexdigest()==report['interval_sha256']==report['A38']['interval']
    assert set(MAIN+['native','actors','course','course_begin','course_step'])<=set(rows)
    return rows

def roll(group,hz):
    if not group:return None
    d={k:sum(r[k] for r in group) for k in ('calls','failed','sum_ticks','paused','ticks','iterations') if k in group[0]}
    for k in ('max_call_ticks','max_tick_ticks','max_iter','max_nodes','max_leaves','actors','ladder_actors'):
        if k in group[0]:d['peak_'+k]=max(r[k] for r in group)
    d.update(records=len(group),first=group[0]['first'],last=group[-1]['last'],qpc_ms=d['sum_ticks']*1000/hz)
    return d

def summarize(report,rows,a35):
    game={w['bin']:w for w in a35['windows']['game']}
    hz=report['measurements']['game']['hz']
    points={s:[r['first'] for r in v] for s,v in rows.items()}
    def section(bins):
        start,stop=bins[0]*2000,(bins[-1]+1)*2000
        data={};edges={}
        for s,v in rows.items():
            j=bisect.bisect_left(points[s],start)
            k=bisect.bisect_left(points[s],stop)
            hit=[r for r in v[max(0,j-1):k] if r['last']>=start]
            inner=[r for r in hit if r['first']>=start and r['last']<stop]
            if inner:data[s]=roll(inner,hz)
            if len(inner)!=len(hit):edges[s]=[r['line'] for r in hit if r['first']<start or r['last']>=stop]
        why=[]
        if not all(i in game and a35['routes'].get(i,{}).get('eligible') for i in bins):
            why.append('A35_ineligible')
        if all(i in game for i in bins):
            done=sum(game[i]['done'] for i in bins)
            asked=sum(game[i]['requests'] for i in bins)
            a,b=game[bins[0]]['ticks'][0],game[bins[-1]]['ticks'][1]
            for s in MAIN+HOST[:6]:
                if s in edges:why.append('split_'+s)
                if s not in data:why.append('absent_'+s);continue
                r=data[s]
                if r['first']!=a or r['last']!=b or r['ticks']!=done:why.append('tick_span_'+s)
                if s!='native_other' and r['calls']-r['paused']!=done:why.append('completions_'+s)
                if s=='game' and (r['calls']!=asked or r['paused']!=asked-done):why.append('slice_count')
            for parent,children in [('game',MAIN[1:]),('gsc',['native','actors']),('native',HOST[1:5])]:
                if all(s in data for s in [parent]+children) and sum(data[s]['sum_ticks'] for s in children)>data[parent]['sum_ticks']:
                    why.append('nesting_'+parent)
            if all(s in data for s in MAIN):
                qpc=sum(w['raw'][5] for w in report['measurements']['game']['windows'] if start<=w['raw'][0]<stop)
                if data['game']['sum_ticks']<qpc or sum(data[s]['sum_ticks'] for s in MAIN[1:])>qpc:
                    why.append('A30_envelope')
            selected=sum(game[i]['totals']['note_bucket'] for i in bins)
            bucket={s:data[s]['calls'] for s in HOST[6:]+['course_bucket'] if s in data}
            if selected or bucket:
                if any(s in edges for s in HOST[6:]+['course_bucket']):why.append('bucket_split')
                if len(bucket)!=4 or len(set(bucket.values()))!=1 or min(bucket.values())<selected:why.append('bucket_counts')
                elif sum(data[s]['sum_ticks'] for s in HOST[6:])>data['course_bucket']['sum_ticks']:why.append('bucket_nesting')
        else:selected=None
        statuses={s:r['failed'] for s,r in data.items() if r['failed']}
        if set(statuses)&set(FRAME):why.append('non_success_status')
        anim_check={}
        if selected is not None:
            for stage,key in [('course_begin','begin'),('course_step','step'),('course_drain','drain'),('course_bucket','note_bucket')]:
                tally=sum(game[i]['totals'][key] for i in bins)
                observed=data[stage]['calls'] if stage in data else None
                anim_check[stage]=dict(a30_selected=tally,contained=observed,split=stage in edges)
        a30={s:{k:sum(item['cost'][k] for item in series if item['bin'] in bins) for k in ('cpu_ms','qpc_ms')}
             for s,series in a35['windows'].items() if len([w for w in series if w['bin'] in bins])==len(bins)}
        return dict(bounds=[start,stop],a30=a30,anim_comparison=anim_check,failed=statuses,contained=data,crossing_lines=edges,frame_checks=why,
                    selected_note_entries=selected,aligned_frame_counts=not why)
    by_bin={i:section([i]) for i in sorted(a35['routes'])}
    common={k:dict(bins=v['common_bins'],eligible=v['eligible_bins'],profile=section(v['common_bins']))
            for k,v in a35['spans'].items() if v.get('common_bins')}
    return dict(valid_input=True,interval=report['interval_sha256'],epoch=report['A38']['epoch'],hz=hz,
                retained_only=True,full_profile_proven=False,counts={s:len(v) for s,v in rows.items()},
                aligned=[i for i,v in by_bin.items() if v['aligned_frame_counts']],by_bin=by_bin,
                common=common,records=rows,trace=a35['trace'])

def main():
    import gate38,course
    d=json.loads(json.dumps(gate38.train()))
    assert d['accepted']
    with Path(sys.argv[1]).open('rb') as f:r=parse(f,d)
    return summarize(d,r,course.characterize(d))
if __name__=='__main__':
    try:out=main()
    except (AssertionError,ValueError,TypeError,KeyError,IndexError,StopIteration,OverflowError,OSError) as exc:
        print(json.dumps(dict(valid_input=False,issue=type(exc).__name__)));sys.exit(2)
    print(json.dumps(out,separators=(',',':')))
