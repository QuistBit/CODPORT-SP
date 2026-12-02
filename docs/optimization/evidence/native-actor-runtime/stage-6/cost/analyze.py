"""Reconstruct exclusive GAME costs and the native code active in each sampled interval."""
import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path
import statistics
import sys

ROOT=Path(__file__).resolve().parent
def distribution(values):
    v=sorted(values);assert v
    return {'mean':round(statistics.fmean(v),6),'p95':round(v[math.ceil(.95*len(v))-1],6),'max':round(v[-1],6)}

def read_records(stream):
    ticks={}
    for row in csv.DictReader(stream):
        t={k:int(v) if k not in ('scope','script','body') else v for k,v in row.items()}
        assert t['errors']==0 and t['in_actor_stage'] in (0,1) and t['hz']>0
        assert all(t[k]>=0 for k in ('root_qpc','calls','self_qpc','inclusive_qpc'))
        assert int(t['native_id']!=0)==int(t['body']!='-')
        key=t['window'],t['tick']
        hdr=tuple(t[k] for k in ('root_qpc','root_calls','qpc_boundaries','hz','calibration_ticks_per_4096'))
        if key not in ticks:ticks[key]=[hdr,{},0]
        got,items,own=ticks[key];assert got==hdr
        local=(t['in_actor_stage'],t['scope'],t['native_id'])
        assert local not in items
        items[local]=t;ticks[key][2]+=t['self_qpc']
    assert ticks
    for (window,now),(hdr,items,own) in ticks.items():
        assert own==hdr[0],(now,own,hdr[0])
        index=now//50;assert index%8==((index//8)*5+3)%8
        actor=sum(r['self_qpc'] for r in items.values() if r['in_actor_stage'])
        # GscTestTurretFrame is the sole top-level actor scope, at the
        # same boundary as native GAME's C1FP35_ACTORS interval.
        actor_entry=sum(r['inclusive_qpc'] for r in items.values() if r['in_actor_stage'] and r['scope']=='game_other')
        assert actor==actor_entry,(now,actor,actor_entry)
        guard_children={'controller_source_private','controller_runtime_storage','controller_native_registry'}
        for domain in (0,1):
            direct=sum(r['inclusive_qpc'] for r in items.values()
                       if r['in_actor_stage']==domain and r['scope'] in guard_children)
            attributed=sum(r['inclusive_qpc']-r['self_qpc'] for r in items.values()
                           if r['in_actor_stage']==domain and r['scope'].startswith('controller_guard_'))
            assert direct==attributed,(now,domain,direct,attributed)
    return ticks

def summarize(stream,bounds):
    ticks=read_records(stream);freq={hdr[3] for hdr,_,_ in ticks.values()};assert len(freq)==1
    hz=freq.pop();scale=1000/hz
    output={'hz':hz,'validated_ticks':len(ticks),'intervals':{}}
    for label,(first,last) in bounds.items():
        selected=[(key,hdr,items) for key,(hdr,items,_) in ticks.items() if first<=key[1]<=last]
        rows=[(hdr,items) for _,hdr,items in selected]
        assert rows
        totals=[];actors=[];slices=[];boundaries=[];cal=[];native_totals=[];under={}
        by_scope=defaultdict(lambda:[0]*len(rows));by_actor=defaultdict(lambda:[0]*len(rows))
        guards={path:{key:[0]*len(rows) for key in ('calls','own','inclusive')}
                for path in ('main','prefix','other')}
        cache={'calls':0,'inclusive_qpc':0}
        native=defaultdict(lambda:{'self':defaultdict(int),'actor_self':0,'direct_body':0,'entries':0,'inclusive':0})
        for i,(hdr,items) in enumerate(rows):
            actor=named=0;totals.append(hdr[0]*scale);slices.append(hdr[1]);boundaries.append(hdr[2]);cal.append(hdr[4]/4096)
            for (_,scope,nid),item in items.items():
                elapsed=item['self_qpc'];by_scope[scope][i]+=elapsed
                if scope.startswith('controller_guard_'):
                    g=guards[scope.removeprefix('controller_guard_')]
                    assert elapsed<=item['inclusive_qpc']
                    g['calls'][i]+=item['calls'];g['own'][i]+=elapsed;g['inclusive'][i]+=item['inclusive_qpc']
                if scope=='session_script_roots_cache_current':
                    cache['calls']+=item['calls'];cache['inclusive_qpc']+=item['inclusive_qpc']
                if item['in_actor_stage']:
                    actor+=elapsed;by_actor[scope][i]+=elapsed
                if nid:
                    named+=elapsed;ident=(item['script'],item['descriptor'],item['body']);c=native[ident]
                    c['self'][scope]+=elapsed
                    if item['in_actor_stage']:c['actor_self']+=elapsed
                    if scope=='native_body':
                        c['direct_body']+=elapsed;c['entries']+=item['calls'];c['inclusive']+=item['inclusive_qpc']
            actors.append(actor*scale);native_totals.append(named*scale)
        assert abs(sum(totals)-sum(sum(v)*scale for v in by_scope.values()))<1e-5
        assert abs(sum(actors)-sum(sum(v)*scale for v in by_actor.values()))<1e-5
        assert abs(sum(native_totals)-sum(sum(v['self'].values())*scale for v in native.values()))<1e-5
        divisor=len(rows)/scale
        def rates(categories):return {k:distribution([n*scale for n in v]) for k,v in sorted(categories.items())}
        for name,c in native.items():
            key=f'{name[0]} | {name[1]} | {name[2]}'
            under[key]={'script':name[0],'descriptor':name[1],'body':name[2],'calls':c['entries'],
              'attributed_ms_per_tick':round(sum(c['self'].values())/divisor,6),
              'actor_stage_subset_ms_per_tick':round(c['actor_self']/divisor,6),
              'body_self_ms_per_tick':round(c['direct_body']/divisor,6),
              'body_inclusive_ms_per_tick':round(c['inclusive']/divisor,6),
              'self_by_scope_ms_per_tick':{k:round(v/divisor,6) for k,v in sorted(c['self'].items())}}
        def group_handlers(by_command):
            groups=defaultdict(lambda:{'self':defaultdict(int),'entries':0,'direct_body':0})
            for (spelling,descriptor,body),c in native.items():
                code=(spelling.casefold(),descriptor,body) if by_command else (body,)
                group=groups[code]
                group['entries']+=c['entries'];group['direct_body']+=c['direct_body']
                for category,own in c['self'].items():
                    group['self'][category]+=own
            result=[]
            for code,c in groups.items():
                row={'body':code[-1],'calls':c['entries'],'attributed_ms_per_tick':round(sum(c['self'].values())/divisor,6),
                     'body_self_ms_per_tick':round(c['direct_body']/divisor,6),
                     'self_by_scope_ms_per_tick':{k:round(v/divisor,6) for k,v in sorted(c['self'].items())}}
                if by_command:row.update(script=code[0],descriptor=code[1])
                result.append(row)
            return sorted(result,key=lambda r:(-r['attributed_ms_per_tick'],r['body'],r.get('script','')))
        slow=[]
        for (window,tick),hdr,items in sorted(selected,key=lambda item:-item[1][0])[:10]:
            cats=defaultdict(int);natives=defaultdict(int);actor=0
            for (in_actor,scope,id),item in items.items():
                cats[scope]+=item['self_qpc']
                if in_actor:actor+=item['self_qpc']
                if id:natives[(item['script'],item['descriptor'],item['body'])]+=item['self_qpc']
            slow.append({'tick':tick,'window':window,'game_entries':hdr[1],'game_active_ms':round(hdr[0]*scale,6),
                         'actor_ms':round(actor*scale,6),
                         'largest_self_scopes_ms':[[key,round(val*scale,6)] for key,val in sorted(cats.items(),key=lambda x:-x[1])[:5]],
                         'largest_named_implementations_ms':[[*key,round(val*scale,6)] for key,val in sorted(natives.items(),key=lambda x:-x[1])[:5]]})
        output['intervals'][label]={'sampled_ticks':len(rows),'logical_ms':[first,last],
           'sampled_logical_ms':[tick for (window,tick),_,_ in selected],
           'game_active_ms':distribution(totals),'actor_stage_ms':distribution(actors),
           'named_native_ms':distribution(native_totals),'game_entries_per_tick':distribution(slices),
           'qpc_boundaries_per_tick':distribution(boundaries),'bare_qpc_ticks':distribution(cal),
           'game_self_ms':rates(by_scope),'actor_self_ms':rates(by_actor),'largest_sampled_game_ticks':slow,
           'session_script_roots_cache_current':{'calls':cache['calls'],
               'calls_per_tick':round(cache['calls']/len(rows),6),
               'inclusive_ms_per_tick':round(cache['inclusive_qpc']/divisor,6),
               'self_ms_per_tick':round(sum(by_scope.get('session_script_roots_cache_current',[]))/divisor,6)},
           'controller_storage_guard':{path:{
               'calls':sum(g['calls']),'calls_per_tick':distribution(g['calls']),
               'self_ms':distribution([n*scale for n in g['own']]),
               'inclusive_ms':distribution([n*scale for n in g['inclusive']]),
               'marked_children_ms':distribution([(full-own)*scale for full,own in zip(g['inclusive'],g['own'])])}
               for path,g in guards.items()},
           'native':sorted(under.values(),key=lambda r:(-r['attributed_ms_per_tick'],r['script'],r['descriptor'],r['body'])),
           'native_by_implementation':group_handlers(False),'native_by_normalized_command':group_handlers(True)}
    return output

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',type=Path,default=ROOT,help='directory containing per-tick.csv.gz and bounds.json')
    parser.add_argument('--verify',action='store_true')
    args=parser.parse_args()
    with gzip.open(args.capture/'per-tick.csv.gz','rt',newline='') as stream:
        result=summarize(stream,json.loads((args.capture/'bounds.json').read_bytes()))
    if args.verify:
        assert result==json.loads((args.capture/'summary.json').read_bytes())
        print(f'{result["validated_ticks"]} complete partitions verified')
    else:print(json.dumps(result,indent=2))
