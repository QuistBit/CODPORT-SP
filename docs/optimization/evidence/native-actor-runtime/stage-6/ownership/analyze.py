"""Recompute detailed ownership sites and a separate outer-call-only control."""
import argparse
from collections import defaultdict
import gzip
import json
from pathlib import Path
import runpy

HERE=Path(__file__).resolve().parent

def analyze(path,bounds,base):
    reader=runpy.run_path(str(base/'analyze.py'))
    dist=reader['distribution']
    with gzip.open(path,'rt',newline='') as source:ticks=reader['read_records'](source)
    result={}
    for mode in (0,1):
        entries=[(now,hdr,items) for ((window,now),(hdr,items,unused)) in ticks.items()
                 if bounds[0]<=now<=bounds[1] and (((now//400)^((now//400)>>3))&1)==mode]
        assert entries
        hz=entries[0][1][3];factor=1000/hz;count=len(entries)
        own_by_site=defaultdict(lambda:{key:[0]*count for key in ('self','inclusive','in_actor','calls')})
        named=defaultdict(lambda:defaultdict(int))
        actor=[];roots=[];edges=[];group=[];calibration=[];uncategorized={}
        for i,(now,h,items) in enumerate(entries):
            roots.append(h[0]*factor);edges.append(h[2]);calibration.append(h[4]/4096)
            a=group_own=0
            for (inside,scope,native),row in items.items():
                if mode:assert scope=='game_other' or scope.startswith('site_')
                if inside:a+=row['self_qpc']
                if not scope.startswith('site_'):continue
                group_own+=row['self_qpc']
                if mode:assert row['self_qpc']==row['inclusive_qpc']
                site=scope.removeprefix('site_')
                d=own_by_site[site]
                d['self'][i]+=row['self_qpc'];d['inclusive'][i]+=row['inclusive_qpc']
                d['calls'][i]+=row['calls']
                if inside:d['in_actor'][i]+=row['self_qpc']
                if native:named[site][row['body']]+=row['self_qpc']
            actor.append(a*factor);group.append(group_own*factor)
        sites=[]
        for key,values in own_by_site.items():
            x={'name':key,'total_calls':sum(values['calls']),'calls_per_tick':dist(values['calls']),
               'self_ms':dist([v*factor for v in values['self']]),
               'inclusive_ms':dist([v*factor for v in values['inclusive']]),
               'actor_self_ms':dist([v*factor for v in values['in_actor']]),
               'under_native_ms_per_tick':{name:round(v*factor/count,6) for name,v in
                                           sorted(named[key].items(),key=lambda entry:-entry[1])}}
            sites.append(x)
        assert abs(sum(v['self_ms']['mean'] for v in sites)-sum(group)/count)<.00005
        result['outer_only' if mode else 'detailed']={'hz':hz,'ticks':count,'logical_ms':[n for n,h,rows in entries],
            'active_game_ms':dist(roots),'actor_ms':dist(actor),'group_self_ms':dist(group),
            'root_qpc_boundaries':dist(edges),'bare_qpc_ticks':dist(calibration),
            'sites':sorted(sites,key=lambda x:-x['self_ms']['mean'])}
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--verify',action='store_true')
    args=p.parse_args()
    result=analyze(HERE/'per-tick.csv.gz',json.loads((HERE/'bounds.json').read_bytes())['before_m1'],HERE.parent/'cost')
    if args.verify:
        assert result==json.loads((HERE/'summary.json').read_bytes())
        print('Site partitions and outer dynamic intervals verified.')
    else:print(json.dumps(result,indent=2))
