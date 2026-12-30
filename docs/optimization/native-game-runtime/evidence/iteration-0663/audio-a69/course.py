"""E0660 native QPC, motion boundaries and independent GAME thread windows."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import runpy
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
here = Path(__file__).parent
run = lambda name: runpy.run_path(str(here.parent/name))
A49 = run('audio-a49/analyze.py')
A68 = run('audio-a68/source.py')
A64 = A68['m']
read = lambda p: json.loads(p.read_bytes())
pins = read(here/'pins.json')
lanes = ['untagged', 'note', 'late_current', 'exclusive']


def receiver_candidates(e, events):
    if e['lane'] != 'untagged':
        return []
    return [[x['id'],x['receiver']] for x in events
            if (x['tick'],x['serial']) == (e['tick'],e['serial'])]


def commands(h,l,r,d):
    owners = d['A46']['generations']
    assert len(owners)==7 and owners.keys()==h['pairs'].keys()==l['owners'].keys()==r['arrivals'].keys()
    marks, entries = {}, []
    for slot, gen in owners.items():
        owner = h['course']['owners'][slot]
        assert owner['gen']==gen
        route = {k:v[1] for k,v in owner['route'].items()}
        assert route==r['arrivals'][slot]
        x = [v for v in l['owners'][slot]['chains'] if v['method']==9]
        assert len(x)==4
        for v,m,n in zip(x,h['pairs'][slot]['updates'],h['audit'][slot]['update'],strict=True):
            for k in ('tick','seq','core'):
                assert v[k]==m[k]==n[k]
            assert v['slot']==m['slot']==int(slot) and v['gen']==m['gen']==gen
            assert v['runtime_task']==m['task'] and v['site']==m['site']
            lo,hi,serial,upper=v['runtime_task']
            assert (lo or hi) and (serial or upper)
            lane=v['site'][3]>>8
            assert 0<=lane<=3 and (lane==1)==(v['bucket'] is not None)
            entries.append(dict(slot=int(slot),gen=gen,tick=v['tick'],line=v['site'][2],
                                runtime=lo+(hi<<32),serial=serial+(upper<<32),
                                lane=lanes[lane],bucket=v['bucket']))
        down,second,third,up=[v['tick'] for v in x]
        assert [v['tick'] for v in h['audit'][slot]['down']]==[down,down+1450]
        assert h['audit'][slot]['up'][0]['tick']==up and (second,third)==(down+700,down+2350)
        assert route['15']<down<third<route['16']<route['17']<up<route['21']<route['22']<route['23']<route['24']
        marks[slot] = dict(route,down=down,third=third,settled=third+50,up=up)
    assert len({x['runtime'] for x in entries})==1
    return marks, entries


def native(d):
    A64['A']['closure'](d['A43'])
    grid = {x['tick']:x for x in d['A43']['rows']}
    assert len(grid)==len(d['A43']['rows'])
    parent = {}
    for q,n,v in zip(d['A42']['rows'],d['records']['native_other'],d['records']['vm_current'],strict=True):
        a,b=q['first'],q['last']
        assert q['parent']==n['line'] and len(q['stages'])==7
        for x in (n,v):
            assert [x['first'],x['last'],x['hz']]==[a,b,d['hz']]
            assert not x['failed'] and x['ticks']==(b-a)//50+1
        series=[grid[t] for t in range(a,b+1,50)]
        group=A49['split'](A64['A']['V'],dict(native_other=A49['totals']([n]),
                         vm_current=A49['totals']([v])),[q],series)
        for t in range(a,b+1,50):
            assert t not in parent
            parent[t]=[a,b,n['sum_ticks'],q['stages']['triggers']['sum_ticks'],group['residual_ticks']['triggers']]
    assert grid.keys()==parent.keys()
    return grid,parent



def matched(root,results):
    arms=['baseline','candidate']
    bounds=[results[k]['common']['16-17']['range_ms'] for k in arms]
    span=min(b-a for a,b in bounds)
    out={}
    work=[]
    for arm,(start,stop) in zip(arms,bounds):
        rows=read(root/arm/'full46.json')['A43']['rows']
        q=[x for x in rows if start<=x['tick']<start+span]
        assert [x['tick'] for x in q]==list(range(start,start+span,50))
        peak=max(q,key=lambda x:x['early']['source_ticks'])
        out[arm]=dict(start=start,stop=start+span,peak=peak['tick'],at=peak['tick']-start,
                      peak_ticks=peak['early']['source_ticks'],early_ticks=sum(x['early']['source_ticks'] for x in q),
                      calls=sum(x['early']['source_calls'] for x in q))
        work.append([{k:v for k,v in A49['counts'](x).items() if k not in ('tick','generation')} for x in q])
    out.update(span_ms=span,rows=len(work[0]),
               same_counts=sum(a==b for a,b in zip(*work,strict=True)),same_work_proven=False)
    return out


def overlaps(entries):
    ticks={}
    for e in entries:
        t=e['tick']
        assert ticks.setdefault(t,e['coincident_early'])==e['coincident_early']
    return dict(unique=len(ticks),ticks=sum(pair[1] for pair in ticks.values()),
                excess_if_summed=sum(e['coincident_early'][1] for e in entries)-sum(pair[1] for pair in ticks.values()),
                non_early=sum(e['lane']!='untagged' for e in entries))

def report(path, live=None):
    if live is None:
        for name,digest in pins[path.name].items():
            assert hashlib.sha256((path/name).read_bytes()).hexdigest()==digest
    d,c,z,r,h,l=(read(path/n) for n in ('full46.json','COST.json','INTERVAL.json','full35.json','full38.json','fulllink.json'))
    assert d['valid_input'] and d['A40']['complete_emission'] and h['accepted'] and l['accepted']
    assert z['sha256']==d['interval']==c['interval']==r['interval']==h['interval_sha256']==l['interval']
    assert r['input_sha256']==l['input_sha256']
    assert d['hz']==d['A42']['hz']==d['A43']['hz']==c['hz']==h['timing_G']['hz']
    assert d['epoch']==d['A46']['epoch']==h['measurements']['game']['epoch']
    grid,parent=native(d)
    marks,entries=commands(h,l,r,d)
    events=[]
    if live is not None:
        assert live['interval']==d['interval'] and live['hz']==d['hz']
        events=live['events']
        saved=[(x['id'],x['generation'],x['parent']) for x in events]
        A68['edges'](events,{t:g['generation'] for t,g in grid.items()})
        assert saved==[(x['id'],x['generation'],x['parent']) for x in events]
        totals=Counter()
        roots=Counter()
        for x in events:
            totals[x['tick']]+=x['disjoint']
            if not x['depth']:
                roots[x['tick']]+=1
        assert all((totals[t],roots[t])==(g['early']['source_ticks'],g['early']['source_calls']) for t,g in grid.items())
    cpu={}
    for x,y in zip(r['windows']['game'],h['measurements']['game']['windows'],strict=True):
        i=x['bin']
        w=y['raw']
        assert i not in cpu and w[:2]==x['ticks'] and w[0]//2000==w[1]//2000==i
        assert w[2]==w[3]==x['requests']==x['returned']
        assert abs((w[6]+w[7])/10000-x['cost']['cpu_ms'])<1e-5
        assert abs(w[5]*1000/d['hz']-x['cost']['qpc_ms'])<1e-5
        cpu[i]=[w[6]+w[7],w[5]]
    for e in entries:
        x=grid[e['tick']]
        e['coincident_early']=[x['early']['source_calls'],x['early']['source_ticks']]
        if live is not None:
            e['possible_event_ids']=receiver_candidates(e,events)
    assert len(entries)==len({(e['tick'],e['slot'])for e in entries})
    def section(a,b):
        subset=[grid[t] for t in range(a,b,50)]
        peak=max(subset,key=lambda g:g['early']['source_ticks'])
        t=peak['tick']
        positions={s:max([int(k) for k,v in m.items() if k.isdecimal() and v<=t],default=None)
                   for s,m in marks.items()}
        bins=list(range((a+1999)//2000,b//2000))
        out=dict(range_ms=[a,b],tick_count=len(subset),peak=t,
                 early_peak=peak['early'],generation=peak['generation'],route_at_peak=positions,
                 update_at_peak=[x['slot'] for x in entries if x['tick']==t],
                 parent_group=parent[t],whole_game_bins=bins,
                 game_cpu_100ns=sum(cpu[i][0] for i in bins) if bins else None,
                 early_ticks=sum(v['early']['source_ticks'] for v in subset),
                 early_calls=sum(v['early']['source_calls'] for v in subset))
        if live is not None:
            selected=[x for x in events if a<=x['tick']<b]
            out['root_only']=sum(x['disjoint'] for x in selected if not x['depth'])
            out['child_only']=sum(x['disjoint'] for x in selected if x['depth'])
            assert out['root_only']+out['child_only']==out['early_ticks']
        return out
    common={}
    for key in ('down-third','settled-16','settled-17','16-17','settled-up','17-up','21-24'):
        i,j=key.split('-')
        a=max(m[i] for m in marks.values())
        b=min(m[j] for m in marks.values())
        assert c['intersections'][key]==([a,b] if a<b else None)
        if a<b:
            common[key]=section(a,b)
            assert common[key]['whole_game_bins']==c['inside'][key]
    common['crawl_bins']=section(*c['settled_to_17_inside']['range_ms'])
    common['ladder_bins']=section(*c['all_ladder_bins']['range_ms'])
    return dict(interval=d['interval'],hz=d['hz'],common=common,entries=entries,overlaps=overlaps(entries),
                owners={k:dict(crawl=section(m['settled'],m['17']),route21_24=section(m['21'],m['24'])) for k,m in marks.items()})


if __name__=='__main__':
    root=Path(sys.argv[1])
    if len(sys.argv)==2:
        out={name:report(root/name) for name in pins}
        out['matched']=matched(root,out)
    else:
        archive,log=map(Path,sys.argv[2:])
        live=A68['capture'](archive,log,root/'COST.json')
        out=report(root,live)
    print(json.dumps(out,sort_keys=True))
