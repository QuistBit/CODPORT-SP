"""Coverage and disjoint SOURCE time for completed 50 ms Training generations."""
import json, hashlib, subprocess, sys, runpy
from pathlib import Path
from collections import defaultdict

if not __debug__:
    raise RuntimeError('Assertions required')
HERE = Path(__file__).resolve().parent
load = lambda p: json.loads(p.read_bytes())
sha = lambda b: hashlib.sha256(b).hexdigest()
M = runpy.run_path(str(HERE.parent/'audio-a54/read54.py'))
V = runpy.run_path(str(HERE.parent/'audio-a43/verify43.py'))
pins = load(HERE/'pins.json')

def check_stage(profile,overlay):
    for name,pair in load(HERE.parent/'audio-a54/manifest.json').items():
        assert sha((profile/name).read_bytes())==pair['before'],name
        assert sha((overlay/name).read_bytes())==pair['after'],name
    assert sha((profile/'src/game/g_cod1_trigger_queue.h').read_bytes())==pins['queue']

def closure(a):
    rows=a['rows']
    assert rows and V['summarize'](rows)==a['total']
    for i,r in enumerate(rows):
        if i:
            assert r['generation']==rows[i-1]['generation']+1 and r['tick']==rows[i-1]['tick']+50
        e,l=r['early'],r['late']
        assert r['drains']==1+r['drain_pauses'] and l['calls']==1+l['paused']
        assert e['calls']==r['early_requested']>0
        for side in [e,l]:
            V['phase']([side[n] for n in V['fields']])
            assert side['paused']<=side['calls']-side['no_dispatch']
            assert side['dispatches']-side['source_calls']>=side['no_source']-side['no_dispatch']
        # One terminal CURRENT per wave. A partial can suspend within CURRENT
        # or after a completed repeated wave, before calling the next one.
        waves=e['calls']-e['paused']
        between=r['drain_pauses']-e['paused']
        first=e['calls']-r['after_wave_one']
        assert 0<=between<waves and 1<=first<=e['paused']+1
        assert (waves==1)==(r['after_wave_one']==0)
        if not r['initial']:
            assert not r['notified'] and waves==1

def detail(a,parents=None,children=None,bounds=None):
    closure(a)
    assert (parents is None)==(children is None)
    all_tasks=M['partition'](a,parents,children) if parents is not None else None
    phases=defaultdict(list)
    if all_tasks is not None:
        for record,t in zip(parents,all_tasks,strict=True):
            phases[record[0],record[12]].append((record,t))
    selected=[(i,r) for i,r in enumerate(a['rows'],1)
              if not bounds or bounds[0]<=r['tick']<bounds[1]]
    assert selected
    rows=[r for i,r in selected]
    full=V['summarize'](rows)
    e=full['early']
    result=dict(generations=len(rows),bounds=[rows[0]['tick'],rows[-1]['tick']+50],
                early=e,late=full['late'],empty_trigger=V['summarize']([r for r in rows if not r['initial']]),
                between_wave_pauses=full['drain_pauses']-e['paused'],
                extra_waves=e['calls']-e['paused']-len(rows),
                dispatch_without_source=e['dispatches']-e['source_calls'],
                late_source_after_idle_early=full['late_source_after_idle_early'],
                phase_detail=None)
    if all_tasks is None:
        return result
    groups=defaultdict(list)
    zero=0
    classified=0
    for i,r in selected:
        first=r['early']['calls']-r['after_wave_one']
        silent=0
        for n in range(1,r['early']['calls']+1):
            rows_for_call=phases.get((i,n),[])
            key='first_wave' if n<=first else 'later_waves'
            groups[key].extend(rows_for_call)
            classified+=1
            silent+=not rows_for_call
        # On the first wave all attempts before the final one paused after dispatch.
        required=sum(not phases.get((i,n)) for n in range(1,first))
        assert required<=r['early']['no_source']-r['early']['no_dispatch']
        assert silent==r['early']['no_source']
        zero+=silent
    assert classified==e['calls'] and zero==e['no_source']
    out={}
    for key,items in groups.items():
        records=[item[0] for item in items]
        tasks=[item[1] for item in items]
        part=M['summary'](tasks)
        part['zero_roots']=sum(r[9]==2 for r in records)
        part['zero_children']=sum(r[11] for r in records)
        # Second check uses only depth-one inclusives, independent of site grouping.
        part['direct_ticks']=sum(c['ticks'] for t in tasks for c in t['children'] if c['depth']==1)
        assert part['direct_ticks']==part['child_ticks']
        out[key]=part
    assert sum(x['roots'] for x in out.values())==e['source_calls']
    assert sum(x['root_remaining_ticks']+x['direct_ticks'] for x in out.values())==e['source_ticks']
    result['phase_detail']=dict(without_source=zero,by_wave=out)
    return result

def analyze(d,cost,raw=None):
    assert d['valid_input'] and d['A40']['complete_emission']
    a=d['A43']
    assert a['hz']==d['hz']
    ranges=M['ranges'](d,cost)
    parents=children=None
    if raw is not None:
        assert d['interval']==sha(raw)
        epoch=d['A42']['epoch']
        parents=M['prior']['decode'](raw,epoch,a)
        children=M['decode'](raw,epoch,d['hz'],len(parents))
    out={'all':detail(a,parents,children)}
    for k,item in ranges.items():
        out[k]=detail(a,parents,children,item['bounds'])
    return dict(interval=d['interval'],hz=d['hz'],coverage=out)

def retained(base,worker):
    out={}
    for i,k in enumerate(('baseline','candidate'),1):
        p=base/k
        check_stage(p/'profile-src',worker/f'set0{i}/overlay')
        for file in ('read46.json','full46.json','COST.json'):
            assert sha((p/file).read_bytes())==pins[k][file]
        receipt=load(p/'read46.json')
        d=load(p/'full46.json')
        assert receipt['exit_code']==0 and receipt['output']['sha256']==pins[k]['full46.json']
        assert receipt['inputs']['console.log']['sha256']==d['interval']
        out[k]=analyze(d,load(p/'COST.json'))
    return out

def live(archive,log,cost):
    assert sha(archive.read_bytes())==M['prior']['ARCHIVE']
    raw=log.read_bytes()
    d=json.loads(subprocess.check_output([sys.executable,'-I','-B',archive,log]))
    assert raw==log.read_bytes()
    return analyze(d,load(cost),raw)

if __name__=='__main__':
    method={'retained':retained,'live':live}[sys.argv[1]]
    print(json.dumps(method(*map(Path,sys.argv[2:])),sort_keys=True))
