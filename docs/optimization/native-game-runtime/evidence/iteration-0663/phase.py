"""Audit the server independently and require separate evidence for the entire recorded client stream."""
from pathlib import Path
from collections import Counter
import json,sys,hashlib,struct,re,runpy
if not __debug__:raise RuntimeError('assertions required')
here=Path('docs/optimization/native-game-runtime/evidence/iteration-0656')
prior_dir=Path('docs/optimization/native-game-runtime/evidence/iteration-0655')
e=runpy.run_path(str(prior_dir/'phase.py'))
rd,old,tree,slots,costs,canonical,normal,publications,actor=[e[k]for k in ('rd','old','tree','slots','costs','canonical','normal','publications','actor')]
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
        assert [x['bin']for x in windows]==list(range(0 if side=='game' else 1,windows[-1]['bin']+1))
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
                assert v['think_entry']==v['visit']==sum(x['done']for x in windows) and not v['think_body']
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
    return dict(cost=groups,owners=owners,by_arrival=sections,screen_proven=False,
        whole_mission=False,performance_delta=False)
def unpack(lines,side):
    scan=runpy.run_path(str(here/'audio-a38/wire38.py'))
    epoch,raw=scan['capture'](lines,b'[A38'+side+b']')
    assert epoch==[0,1] and 0<len(raw)<=1024
    data={}
    for fields in raw:
        key=tuple(fields[:3])
        assert key not in data and key[0] in slots and key[1]==1 and fields[6]>0
        assert len(fields)==197 and tree.checksum([fields[7:]])==fields[5]
        data[key]=fields
    return data
def encoded(lines,d,l,owners):
    server,client=[unpack(lines,k)for k in (b'S',b'C')]
    assert len(server)==d['A38']['server']==560
    assert len(client)==d['A38']['client'] and set(client)<=set(server)
    assert all(x[6]==1 for x in server.values())
    diff=[]
    for k,y in client.items():
        x=server[k]
        assert x[:5]==y[:5]
        indices=[]
        for j,(a,b) in enumerate(zip(x[7:],y[7:])):
            if a!=b:
                assert a==0x80000000 and b==0
                indices.append(j)
        if indices:
            assert indices==[186] and (x[5]^y[5])==0x80000000
            assert k[2]==owners[str(k[0])]['clips'][0]['first']
            diff.append(dict(slot=k[0],gen=k[1],tick=k[2],indices=indices,raw_hashes=[x[5],y[5]]))
    # Restrict the wire comparison to real paired endpoints. Keep every absent first tick explicit.
    first={(s,1,owners[str(s)]['clips'][0]['first'])for s in slots}
    assert len(first)==7 and all(server[k][7+186]==0x80000000 for k in first)
    assert diff==d['A38']['changed_keys'] and len(diff)==len(first.intersection(client))
    assert {x['slot']for x in diff}=={k[0]for k in first.intersection(client)}
    assert len(server)-len(client)==d['A38']['server_unseen']
    assert sum(x[6]for x in client.values())==d['A38']['client_visits']==d['insertions']['endpoint_appearances']
    stats={}
    for s,r in owners.items():
        history=l['owners'][s]['projection_history']
        assert len(history)==80 and [v['tick']for v in history]==sorted(k[2]for k in server if str(k[0])==s)
        assert sorted(x['tick'] for x in history if not x['views'])==sorted(x['tick']for x in d['audit'][s]['missing'])
        seen=Counter()
        for v in history:
            k=(int(s),1,v['tick'])
            assert bool(v['views'])==(k in client)
            count=sum(x['submissions']for x in v['views'])
            assert count==(client[k][6] if k in client else 0)
            for x in v['views']:seen[x['role']]+=x['submissions']
        clips=[]
        for item,proof in zip(r['clips'],d['audit'][s]['down']+d['audit'][s]['up']):
            key=str(item['ordinal'])
            assert item['first']==proof['tick'] and not proof['delay'] and proof['leaf']==int(key)
            at_start=[x for x in history if x['tick']==item['first']]
            assert len(at_start)==1 and key in at_start[0]['active']
            supplied=bool(at_start[0]['views'])
            assert proof['projection']==('submitted_endpoint' if supplied else 'not_observed')
            assert proof['submitted_groups']==len(at_start[0]['views'])
            visits=[x for x in history if key in x['active']and x['views']]
            assert visits
            if supplied:assert visits[0]['tick']==item['first']
            else:
                assert visits[0]['tick']==item['first']+50
                assert (int(s),1,item['first']) not in client
                assert sum(x['tick']==item['first'] for x in d['audit'][s]['missing'])==1
                assert visits[0]['active'][key]['phase_bits']>at_start[0]['active'][key]['phase_bits']
            phases=[x['active'][key]['phase_bits'] for x in visits]
            assert all(0<a<b<=0x3f800000 for a,b in zip(phases,phases[1:]))
            clips.append(dict(node=int(key),keys=len(visits),last=visits[-1]['tick'],
               views=sum(q['submissions']for x in visits for q in x['views']),start_views=proof['submitted_groups']))
        assert [c['node']for c in clips]==[229,273,276]
        dual,=[x for x in history if len(x['active'])==2]
        assert dual['tick']==r['clips'][1]['first'] and set(dual['active'])=={'229','273'}
        views=dual['views']
        roles=[a['role'] for a in views]
        # Frozen E0665 capture. A missing endpoint is an explicit coverage failure.
        expected={'141':[],'220':[3,2],'221':[3,2],'222':[1],'223':[3,2],'224':[1,2],'225':[3,2]}
        assert roles==expected[s],(s,roles)
        t=dual['tick']
        if not roles:
            assert (int(s),t)==(141,63350) and (141,1,t) not in client
            assert d['audit'][s]['down'][1]['projection']=='not_observed'
            gap=[x for x in d['audit'][s]['missing'] if x['tick']==t]
            assert gap==[dict(slot=141,tick=63350,between_submitted=True)]
            for delta,role,leaf in [(-50,2,'229'),(50,3,'273')]:
                neighbor,=[x for x in history if x['tick']==t+delta]
                assert set(neighbor['active'])=={leaf} and (141,1,t+delta) in client
                check,=[x for x in neighbor['views'] if x['frames']==[1193,1193]]
                assert check['role']==role and check['other']==t-delta and check['submissions']==1
            assert not dual['views'] and not clips[1]['start_views']
        if roles and roles[0]==1:
            assert (int(s),1,t) in client and views[0]['other']==0
            assert (int(s),t,views[0]['frames'][0]) in ((222,65500,1236),(224,66450,1255))
        assert len(views)==clips[1]['start_views']
        order=[]
        for a in views:
            assert a['snapshot']==dual['tick'] and a['submissions']==1
            t=dual['tick']
            if a['role']==1:assert a['other']==0
            else:
                assert a['other']-t in ((-50,) if a['role']==3 else (50,100))
                adjacent,=[x for x in history if x['tick']==a['other']]
                assert sum(y['frames']==a['frames'] and y['role']==5-a['role'] and y['other']==t for y in adjacent['views'])==1
                if a['other']==t+100:
                    absent,=[x for x in history if x['tick']==t+50]
                    assert absent['views']==[] and (int(s),1,t+50) not in client
            assert a['frames'][0]==a['frames'][1]
            order.append(a['frames'][0])
        assert len(order)==len(roles)
        if roles:assert order==list(range(order[0],order[0]+len(roles)))
        stats[s]=dict(clips=clips,observed=sum(bool(x['views'])for x in history),roles=dict(seen),
            overlap_tick=dual['tick'],client_frames=order,client_roles=roles,views=views,
            between=sum(x['between_submitted']for x in d['audit'][s]['missing']))
    return dict(observed=len(client),words=len(client)*190,unseen=len(server)-len(client),different=diff,owners=stats,
        insertions=d['insertions']['tracked_inserts'],paired=d['insertions']['paired_blends'],visits=d['insertions']['endpoint_appearances'])
def examine(lines,d,prior,links,windows):
    assert d['accepted'] and d['A32_accepted'] and not d['failures'] and not d['ambiguous']
    assert d['course']['course_complete'] and d['course']['sampled_tail'] and not d['course']['errors']
    assert 'measurements'in d and 'pairs'in d
    assert len(lines)==d['course']['last'] and d['course']['first']==1
    assert all(x.endswith(b'\n') for x in lines if any(k in x for k in old.tags+[b'[A34]']))
    def position(tag):
        i,=[i for i,line in enumerate(lines,1) if line.startswith(tag.encode()+b' ')]
        return i
    order=[[k,position('['+k+'] B'),position('['+k+'] E')]for k in ('A27','A30G','A34','A29','A38S','A28S','A30C','A38C','A28C')]
    seq=[order[0][1]]+[i for r in order[1:6] for i in r[1:]]+[order[0][2]]+[i for r in order[6:]for i in r[1:]]
    assert sorted(set(seq))==seq
    cuts=[line for line in lines if not line.startswith(b'[A28C]')]
    t=old.r.analyse(cuts,slots)
    core=tree.parse(cuts,0,slots)['commands']
    assert len(core)==49 and core==d['core']
    pairs=rd.combine(cuts)
    assert len(pairs)==28
    assert sorted(x['seq']for x in pairs)==sorted(x['seq']for k in d['pairs'].values()for x in k['updates'])
    assert not t['not_selected'] and len(t['notes'])==len(t['wakes'])==35
    assert sorted(e['core']for e in t['events'])==list(range(1,50))
    rows,index=publications(cuts,core)
    actors={str(s):actor(s,t,pairs,core,d['course']['owners'][str(s)],rows,prior['actors'][str(s)])for s in sorted(slots)}
    wire=encoded(lines,d,links,actors)
    g,c=[old.q.bins(lines,k)for k in 'GC']
    assert all(normal(costs.evidence(seq,side))==windows['windows'][side]for seq,side in ((g,'game'),(c,'cgame')))
    totals=timing(g,c,t,d)
    return dict(order=order,owners=actors,server_rows=len(rows),server_keys=len(index),server_hash=canonical(rows),
        core_count=len(core),pairs=len(pairs),pairs_held_targets=len(pairs)*2,selected_wakes=len(t['wakes']),
        set_other_sites=len(t['other_sets']),wire=wire,measured=totals,duplicates=g['duplicates'])
