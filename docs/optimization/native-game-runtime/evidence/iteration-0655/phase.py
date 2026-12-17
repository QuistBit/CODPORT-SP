"""Independent GAME and cost checks. Never treat a bad A28C as complete."""
from pathlib import Path
from collections import Counter
import json,sys,hashlib,struct,re
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'audio-a34'))
sys.path.insert(0,str(here/'audio-a35'))
import read34 as rd,course as costs
old=rd.old
tree=rd.a
slots=tree.slots
def number(x):return struct.unpack('<f',struct.pack('<I',x))[0]
def canonical(d):return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def normal(d):return json.loads(json.dumps(d))
def blocked(lines,index):
    # This proves the stored prefix and its refusal reason, never completeness.
    block=[l for l in lines if b'[A28C]' in l]
    assert len(block)==1026 and block[0].split()==[b'[A28C]',b'B',b'0',b'1']
    rows=[]
    for n,line in enumerate(block[1:-1],1):
        row=line.split()
        assert len(row)==37 and row[:3]==[b'[A28C]',b'R',str(n).encode()]
        assert all(re.fullmatch(rb'[a-f0-9]{1,8}',x)for x in row[3:])
        rows.append([int(x,16) for x in row[3:]])
    assert block[-1].split()==[b'[A28C]',b'E',b'0',b'1',b'1024',b'1',str(tree.checksum(rows)).encode()]
    discrepancy=[]
    for row in rows:
        key=row[0],row[2]
        s=index[key]
        diff=[j for j in range(20)if row[j]!=s[j]]
        if diff:
            assert diff==[5] and row[5]^s[5]==0x80000000 and s[4]==1
            discrepancy.append([row[0],row[2],row[20],row[5],s[5]])
    assert Counter(d[0]for d in discrepancy)==Counter({s:2 for s in slots})
    assert len({tuple(d[:2])for d in discrepancy})==7
    return dict(complete=False,flag=1,rows=len(rows),stored_check=tree.checksum(rows),
        first=min(x[2]for x in rows),last=max(x[2]for x in rows),differences=discrepancy,
        payloads_retained=False,reason_of_digest_difference_verified=False)
def publications(lines,core):
    epoch,rows=old.r.projection.block(lines,b'[A28S]')
    assert len(rows)==560 and epoch==[0,1]
    index={};last={};anchors=set()
    for r in rows:
        s,gen,tick,cfg,mask=r[:5]
        assert s in slots and gen==1 and cfg and mask in (1,8,9,64) and not any(r[20:31]+r[33:])
        assert last.get(s,-1)<tick<2**31
        last[s]=tick
        for k in range(7):
            assert bool(mask&(1<<k))==bool(r[13+k]) and (r[13+k] or not r[6+k])
            assert r[13+k]<=0x3f800000 and (r[6+k]<=0x3f800000 or r[6+k]==0x80000000)
        index[s,tick]=r
        a,b=r[31:33]
        if a:
            assert 0<a<=b<=len(core) and core[a-1]['slot']==s
            for n in range(a-1,b):
                e=core[n]
                if e['slot']!=s:continue
                x=e['words']
                assert n not in anchors and x[1]==gen and x[24:27]==[tick,29,mask]
                if x[12] in tree.ids:assert x[27]==r[6+tree.ids.index(x[12])]
                anchors.add(n)
        else:assert not b
    assert anchors=={i for i,c in enumerate(core)if c['words'][26]} and len(anchors)==42
    assert len(index)==560 and Counter(x[4]for x in rows)=={1:203,8:112,9:7,64:238}
    return rows,index
def series(rows,s,node,first,n):
    k=tree.ids.index(node)
    v=[(x[2],x[6+k],x[13+k])for x in rows if x[0]==s and x[4]&(1<<k)]
    assert len(v)==n and [x[0]for x in v]==list(range(first,first+50*n,50))
    assert all(0<a[1]<b[1]<=0x3f800000 for a,b in zip(v,v[1:]))
    assert v[-1][1]==0x3f800000 and all(x[2] for x in v)
    return dict(ordinal=node,first=v[0][0],last=v[-1][0],publications=n,sha256=canonical(v),
        first_phase=number(v[0][1]),first_weight=number(v[0][2]),last_phase=number(v[-1][1]),min_weight=min(number(x[2])for x in v))
def actor(s,t,pairs,core,route,rows,prior):
    assert route['gen']==1 and len(route['placed'])==1 and len(route['ladder'])==1 and not route['faults']
    events=[e for e in t['events']if e['slot']==s]
    updates=[e for e in pairs if e['slot']==s]
    assert [e['leaf']for e in events]==[282,229,282,273,282,282,276]
    assert [e['method']for e in events]==[9,12,9,12,9,9,12]
    assert [e['fn_pc_line'][-1] for e in events]==[1062,1186,1233,1186,982,895,1186]
    assert [e['seq']for e in updates]==[e['seq']for e in events if e['method']==9]
    assert [e['lane']for e in events][:4]==[0,0,3,1] and events[4]['lane']in(1,2)
    assert [e['lane']for e in events][-2:]==[0,0]
    assert len(set(e['logical']for e in updates))==len(set(e['tick']for e in updates))==4
    tasks=[e['words'][7:11]for e in events]
    assert tasks[0]==tasks[1]==tasks[3]==tasks[4] and tasks[2]!=tasks[0]
    assert tasks[0]==tasks[5]==tasks[6]
    for e in updates:
        assert e['core'] and [q['ordinal']for q in e['leaves']]==[282,284]
        for q in e['leaves']:
            x=q['raw']
            assert x[8:16]==[1,1,0,0,0,0,0,2] and x[66:]==[1065353216,1036831949,1065353216,3]
            assert q['effect']=='held' and not q['leaf_zero_edge'] and not q['reset_target']
            assert q['clock_matches_commit'] and not q['core_advanced_before_set']
            assert x[16:18]+x[20:22]==x[22:24]+x[26:28]==x[40:42]+x[44:46]==x[46:48]+x[50:52]
    for e in events:
        x=e['words']
        b=core[e['core']-1]['words']
        assert e['core'] and x[15]==x[3]-950 and x[3]==e['tick']==b[4]==b[24]
        assert b[14] in (2,3) and b[23]==0 and x[18:23]==[0]*5
        if e['method']==12:assert e['verdict']=='goal_only_for_phase' and b[19:21]==[0,1065353216]
    times=[e['tick']for e in events]
    u=times[0]
    assert [x-u for x in times[:5]]==[0,0,700,1450,2350]
    assert times[-1]==times[-2]>times[4]
    assert prior['clip_offsets_ms'][:3]==[0,1450,2250] and prior['posture_offsets_ms'][:3]==[0,700,2350]
    clips=[series(rows,s,k,x,n) for k,x,n in ((229,u,30),(273,u+1450,17),(276,times[-1],34))]
    notes=[(i,x)for i,x in t['notes'].items()if x[1]==s]
    assert [(x[3],x[5])for i,x in notes]==[(u+750,229),(u+1450,229),(u+1900,273),(u+2250,273),(times[-1]+1650,276)]
    wakes=[]
    for i,x in notes:
        y,=[k for k in t['wakes'].values()if k[5]==i]
        assert x[10]==y[10]==1 and x[3:5]==y[11:13] and y[14]==1 and y[13]==s+1
        wakes.append([i,x[3],x[5],*y[6:10],y[11],y[13]-1])
    assert events[3]['wake']['note']==notes[1][0] and events[3]['wake']['ordinal']==229 and events[3]['wake']['slot']==s
    assert t['summary'][s][13]==4 and t['summary'][s][18]==0
    return dict(generation=route['gen'],task_keys=tasks,route24=route['route']['24'][1],clips=clips,
        commands=[[e['seq'],e['tick'],e['words'][4],e['words'][15],e['method'],e['leaf'],*e['fn_pc_line'],e['lane'],
            e['bucket'],e['core'],core[e['core']-1]['words'][14],e['verdict']]for e in events],
        updates=[e['tick']for e in updates],update_details_sha256=canonical(updates),
        handle_states=dict(Counter(q['leaf_handle']['status'] for e in updates for q in e['leaves'])),wake_rows=wakes)

def timing(g,c,t,d):
    assert g['epoch']==c['epoch']==t['epoch']==[0,1] and g['thread']==c['thread']
    assert not g['duplicates'] and not c['duplicates'] and not t['anomalies']
    groups={}
    owners={str(s):{} for s in slots}
    table,spans=costs.profiles(d)
    assert set(table)==slots
    side_windows={}
    for side,series in [('game',g),('cgame',c)]:
        assert series['outside']==0 and series['owners']=={s:1 for s in slots}
        windows=costs.evidence(series,side)
        side_windows[side]={w['bin']:w for w in windows}
        assert [x['bin']for x in windows]==list(range(0 if side=='game' else 1,55))
        totals=Counter()
        for x in windows:totals.update(x['totals'])
        for s in sorted(slots):
            v=Counter()
            for x in windows:
                if s in x['owners']:v.update(x['owners'][s])
            owners[str(s)][side]=dict(v)
            if side=='game':
                for i in (*range(19),21):assert t['summary'][s][i]==v[costs.labels[side][i]]
                assert v['begin']==v['runner']==v['closed_read']==v['publish']
                assert v['step']-v['resume_step']==v['begin']+3
                assert v['think_entry']==v['visit']==2170 and not v['think_body']
                assert v['update_vm']==v['apply_pair']==4 and v['note_bucket']==v['resume_step']
            if side=='cgame':assert v['entity_done']==v['submit_done']
        def sums(rows):
            assert rows
            return dict(calls=sum(x['requests']for x in rows),done=sum(x['done']for x in rows),
                frames=sum(x['frame_changes']for x in rows),
                **{k:round(sum(x['cost'][k] for x in rows),5)for k in rows[0]['cost']})
        globals_=[sum(x['raw'][j]for x in series['windows'])for j in range(15,22)]
        groups[side]=dict(hz=series['hz'],thread=series['thread'],aggregate=sums(windows),windows=len(windows),
            sha256=canonical(windows),observations=dict(totals),global_15_21=globals_,outside=series['outside'])
    sections={}
    for key,span in spans.items():
        if span.get('missing'):continue
        common=span['common_bins']
        selected=[n for n in common if all(n in side_windows[s] and not side_windows[s][n]['cautions']for s in side_windows)]
        summary=dict(common=span['common_ticks'],inside=common,usable=selected,
            single_owner_windows={str(s):len(span['owner_bins'][s])for s in sorted(slots)})
        if selected and selected==common:
            for side,v in side_windows.items():
                rows=[v[j]for j in selected]
                work=Counter()
                for x in rows:work.update(x['totals'])
                summary[side]=dict(sums(rows),work=dict(work),signature=canonical([x['work_signature']for x in rows]))
        sections[key]=summary
    return dict(cost=groups,owners=owners,by_arrival=sections,client_presentation_accepted=False,
        whole_mission=False,performance_delta=False)
def examine(lines,d,prior):
    assert not d['accepted'] and not d['A32_accepted'] and d['failures']==['A28C'] and not d['ambiguous']
    assert d['course']['course_complete'] and d['course']['sampled_tail'] and not d['course']['errors']
    assert 'measurements'not in d and 'pairs'not in d
    assert len(lines)==d['course']['last'] and d['course']['first']==1
    assert all(x.endswith(b'\n') for x in lines if any(k in x for k in old.tags+[b'[A34]']))
    def position(tag):
        i,=[i for i,line in enumerate(lines,1) if line.startswith(tag.encode()+b' ')]
        return i
    order=[[k,position('['+k+'] B'),position('['+k+'] E')]for k in ('A27','A30G','A34','A29','A28S','A30C','A28C')]
    seq=[order[0][1]]+[i for r in order[1:5] for i in r[1:]]+[order[0][2]]+[i for r in order[5:]for i in r[1:]]
    assert sorted(set(seq))==seq
    cuts=[line for line in lines if not line.startswith(b'[A28C]')]
    t=old.r.analyse(cuts,slots)
    core=tree.parse(cuts,0,slots)['commands']
    assert len(core)==49 and core==d['core']
    pairs=rd.combine(cuts)
    assert len(pairs)==28 and pairs==d['provisional_pairs']
    assert not t['not_selected'] and len(t['notes'])==len(t['wakes'])==35
    for name,v in d['provisional_server'].items():assert normal(t[name])==v
    assert sorted(e['core']for e in t['events'])==list(range(1,50))
    rows,index=publications(cuts,core)
    rejected=blocked(lines,index)
    actors={str(s):actor(s,t,pairs,core,d['course']['owners'][str(s)],rows,prior['actors'][str(s)])for s in sorted(slots)}
    assert all(m[1]==actors[str(m[0])]['clips'][0]['first']for m in rejected['differences'])
    g,c=[old.q.bins(lines,k)for k in 'GC']
    totals=timing(g,c,t,d)
    return dict(order=order,owners=actors,server_rows=len(rows),server_keys=len(index),server_hash=canonical(rows),
        core_count=len(core),pairs=len(pairs),pairs_held_targets=len(pairs)*2,selected_wakes=len(t['wakes']),
        set_other_sites=len(t['other_sets']),rejected=rejected,measured=totals,duplicates=g['duplicates'])
