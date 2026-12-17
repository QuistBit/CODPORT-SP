"""Report stage counters with exact boundaries or monotone bounds. Never allocate a split record to a single owner or add nested times."""
from pathlib import Path
import json,sys,hashlib
from collections import Counter
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0656')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def seal(p):
    data=p.read_bytes()
    return dict(bytes=len(data),sha256=sha(data))
def add(vals):
    out=Counter()
    for v in vals:out.update(v)
    return dict(out)
def amount(rows,k):return sum(r[k]for r in rows)
def group(rows,start,stop):
    assert start<stop and all(0<=r['first']<=r['last']and r['sum_ticks']>=0 and r['calls']>0 and 0<=r['failed']<=r['calls']for r in rows)
    assert all(x['last']<y['first'] for x,y in zip(rows,rows[1:]))
    held=[r for r in rows if start<=r['first'] and r['last']<stop]
    touch=[r for r in rows if start<=r['last']and r['first']<stop]
    def roll(x):return [len(x),amount(x,'calls'),amount(x,'failed'),amount(x,'sum_ticks')]
    return [roll(held),roll(touch)]
def exact(values):
    assert values[0]==values[1]
    return values[0]
def check_pair(span,idx):
    left,right=span
    return left<=idx*2000 and (idx+1)*2000<=right
def inspect(entry,costs,d,a):
    proof=a['A40']
    assert proof['complete_emission'] and proof['game_requests_and_span_match']
    assert not a['aligned'] and a['trace']==costs['trace']
    assert entry['private_hashes']['console.log']['sha256']==costs['interval']==d['interval_sha256']==a['interval']
    assert entry['profile']['receipts']==proof and entry['profile']['counts']==a['counts']
    assert d['accepted'] and d['A32_accepted'] and d['course']['course_complete'] and d['course']['sampled_tail']
    assert len(d['course']['owners'])==7
    rec=a['records']
    owners=set(d['course']['owners'])
    for k,records in rec.items():
        assert len(records)==a['counts'][k] and all(x['hz']==a['hz']==10000000 and x['epoch']==1 for x in records)
        assert all(x['failed']==0 for x in records) or k=='floor'
    frame=['game','gsc','entities','ai','game_post']
    host=['native','course','vm_current','vm_exclusive','native_other','actors','bucket_admit','bucket_vm','bucket_post']
    for i,stages in enumerate((frame,host,sorted(set(rec)-set(frame)-set(host)))):
        row=proof['receipts'][i]
        assert row['lane']==i and sum(len(rec[k])for k in stages)==row['rows']
        assert sum(amount(rec[k],'calls')for k in stages)==row['calls']
    assert amount(rec['game'],'calls')==sum(z['requests']for z in costs['windows']['game'])==2248
    assert amount(rec['bucket_vm'],'calls')==proof['bucket_vm']==amount(rec['course_bucket'],'calls')
    assert amount(rec['course_note'],'calls')==proof['course_note']
    windows={k:{v['bin']:v for v in x}for k,x in costs['windows'].items()}
    assert all(len(windows[k])==len(v)for k,v in costs['windows'].items())
    assert sum(x['totals']['resume_step']for x in windows['game'].values())==proof['selected_bucket']==861
    assert sum(x['totals']['delivered']for x in windows['game'].values())==proof['selected_notify']==1043
    totals={k:dict(records=len(v),calls=amount(v,'calls'),failed=amount(v,'failed'),sum_ticks=amount(v,'sum_ticks'),
      max_tick_ticks=max(x['max_tick_ticks']for x in v),max_call_ticks=max(x['max_call_ticks']for x in v))for k,v in rec.items()}
    sides={}
    for side,cols in windows.items():
        rows=list(cols.values())
        sides[side]=dict(work=add(r['totals']for r in rows),cost=add(r['cost']for r in rows),requests=amount(rows,'requests'))
        base=entry['measures']['measured']['cost'][side]
        assert sides[side]['work']==base['observations'] and abs(sides[side]['cost']['cpu_ms']-base['aggregate']['cpu_ms'])<0.00001
    spike=max(rec['game'],key=lambda x:x['sum_ticks'])
    assert [spike['first'],spike['last']]==[800,1000]
    assert spike['first']<entry['starts'][0][1]<=spike['last']
    timings={}
    for s,it in d['course']['owners'].items():
        route={int(k):v[1] for k,v in it['route'].items()}
        audit=d['audit'][s]
        down,next_clip=[q['tick']for q in audit['down']]
        up=audit['up'][0]['tick']
        assert next_clip==down+1450 and [x['tick']for x in audit['update']]==[down,down+700,down+2350,up]
        assert [x['tick']for x in audit['update']]==entry['measures']['owners'][s]['updates']
        assert route[15]<down<down+2350<route[16]<route[17]<up<route[21]
        timings[s]=dict(route,down=down,third=down+2350,settled=down+2400,up=up)
    def common(i,j):
        span=[max(t[i]for t in timings.values()),min(t[j]for t in timings.values())]
        return span if span[0]<span[1]else None
    crossings={str(i)+'-'+str(j):common(i,j)for i,j in [(3,6),(6,13),(6,7),(9,10),(12,13),(15,16),(16,17),(17,21),
       ('down','third'),('third',17),('down','settled'),('settled',16),('settled',17),('settled','up'),(17,'up'),(21,24),(22,23)]}
    assert [crossings[k] for k in ('6-7','9-10','12-13','down-settled','22-23')]==[None]*5
    assert crossings['third-17']==[74650,87900] and crossings['down-third'] is None
    assert crossings['settled-17']==[74700,87900] and crossings['settled-up']==[74700,94450]
    for k in set(crossings)&set(costs['spans']):assert costs['spans'][k]['common_ticks']==crossings[k]
    exact_stages=['native','course','vm_current','vm_exclusive','native_other','actors','motion','pose','publish',
        'bucket_vm','course_begin','course_step','ladder_trace','ladder_up','ladder_down']
    bounded=['game','gsc','entities','locomotion_kernel','sweep','floor','course_bucket','course_note']
    def period(low,high,detail=False):
        start,stop=low*2000,(high+1)*2000
        count=high-low+1
        picks={k:[col[j]for j in range(low,high+1)]for k,col in windows.items()}
        assert all(g['ticks']==[g['bin']*2000,g['bin']*2000+1950] and g['requests']==g['done']==g['frame_changes']==40 and
                   set(g['owners'])==owners and not g['cautions'] for g in picks['game'])
        absent={c['bin']:sorted(owners-set(c['owners']))for c in picks['cgame'] if c['cautions']}
        assert all((c['cautions']==['missing_owners'])==(c['bin']in absent) and not set(c['cautions'])-{'missing_owners'} for c in picks['cgame'])
        groups={k:group(rec[k],start,stop)for k in exact_stages+bounded}
        stages={k:exact(groups[k])for k in exact_stages}
        assert all(stages[k][:2]==[8*count,40*count]for k in ('native','course','vm_current','vm_exclusive','actors'))
        assert stages['native_other'][:2]==[count*8,count*280]
        assert stages['native'][3]>=sum(stages[k][3]for k in ('course','vm_current','vm_exclusive','native_other'))
        assert stages['motion'][0]==8*count and all(stages[k][0]==8*count for k in ('pose','publish','course_begin','course_step'))
        assert stages['course_begin'][1]+stages['bucket_vm'][1]==stages['course_step'][1]
        assert stages['ladder_trace'][1]==stages['ladder_up'][1]+stages['ladder_down'][1]
        for k in ('game','gsc','entities','locomotion_kernel','sweep','floor'):
            assert [v[0]for v in groups[k]]==[8*count-1,8*count+1]
        if low==high:
            ref=a['by_bin'][str(low)]
            assert ref['bounds']==[start,stop] and not ref['aligned_frame_counts']
            for k,v in groups.items():
                if not v[0][0]:continue
                q=ref['contained'][k]
                assert [q[key]for key in ('records','calls','failed','sum_ticks')]==v[0]
        costs_sides={}
        for side,rows in picks.items():
            ctr=add(r['totals']for r in rows)
            costs_sides[side]=dict(cpu_ms=round(sum(r['cost']['cpu_ms']for r in rows),6),
              qpc_ms=round(sum(r['cost']['qpc_ms']for r in rows),6),
              a28_ms=round(sum(r['cost']['measured_a28_qpc_ms']for r in rows),6),
              calls=amount(rows,'requests'),observed_keys=sum(r['owner_count']for r in rows))
            take={'game':('note_bucket','resume_step','step','begin','clone_done','clone_bytes','entry_bytes','bones'),
                  'cgame':('blend','endpoint','skeleton_done','submit_done','bones','bytes')}
            costs_sides[side]['work']=ctr if detail else {k:ctr[k]for k in take[side]}
        return dict(range_ms=[start,stop],stages=stages,bounds={k:groups[k]for k in bounded},
                   missing_client_slots=absent,**costs_sides)
    values={n:period(n,n)for n in range(29,55)}
    assert sorted(k for k,v in values.items() if v['missing_client_slots'])==[49,50,52]
    assert [n for n in values if check_pair(crossings['settled-17'],n)]==[38,39,40,41,42]
    assert [n for n in values if check_pair(crossings['6-13'],n)]==[32]
    assert [n for n,x in values.items()if x['stages']['ladder_trace'][0]==8]==[49,50,51,52]
    assert max(values,key=lambda n:values[n]['game']['cpu_ms'])==51
    assert max(values,key=lambda n:values[n]['game']['qpc_ms'])==50
    assert max(values,key=lambda n:values[n]['stages']['bucket_vm'][3])==51
    merged=period(38,42,True)
    assert merged['bounds']['game'][0][0]==39 and sum(values[x]['bounds']['game'][0][0]for x in range(38,43))==35
    return dict(interval=costs['interval'],hz=a['hz'],all_stages=totals,all_sides=sides,
        highest_group={k:spike[k]for k in ('first','last','sum_ticks','max_tick_ticks','calls')},
        intersections=crossings,bin_width_ms=2000,bins=values,settled_to_17_inside=merged,
        stage_fields=['records','calls','failed','sum_ticks'],bounds_fields=['contained','touching'],scope='Retained frames and calls. Nested QPC, side CPU. No subtraction for observer cost. No frame rate claim.')
def main():
    entry=read(w/'ENTRY.json')
    for f in ('full35.json','full38.json','full40.json'):assert entry['private_hashes'][f]==seal(w/f)
    result=inspect(entry,*[read(w/f)for f in ('full35.json','full38.json','full40.json')])
    dst=w/'COST.json'
    data=(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n').encode()
    if __name__=='__main__'and not dst.exists():
        with dst.open('xb') as f:f.write(data)
    assert dst.read_bytes()==data and (where/'COST.json').read_bytes().replace(b'\r\n',b'\n')==data
    print('costs verified',len(result['all_stages']),len(result['bins']),len(data),sha(data))
    return result
if __name__ in ('__main__','verify'):main()
