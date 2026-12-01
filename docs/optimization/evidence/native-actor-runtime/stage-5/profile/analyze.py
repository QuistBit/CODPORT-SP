"""Verify per-tick unions and summarize optional VM scopes on the route's own intervals."""
import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path
import statistics
import sys


def dist(values):
    ordered=sorted(values)
    return {'mean':round(statistics.fmean(ordered),6),
            'p95':round(ordered[math.ceil(.95*len(ordered))-1],6),
            'max':round(ordered[-1],6)}


def summarize(stream,bounds):
    scopes=('run','call','argv','native','event','gc','cow','intern','frame','local','value','phase')
    ticks=defaultdict(dict)
    for raw in csv.DictReader(stream):
        r={k:int(v) if k!='scope' else v for k,v in raw.items()}
        key=(r['map_epoch'],r['generation'],r['tick'])
        if r['scope'] in ticks[key]:raise ValueError(f'duplicate scope in {key}')
        ticks[key][r['scope']]=r
    assert ticks and all(set(row)==set(scopes) for row in ticks.values())
    hz={r['run']['hz'] for r in ticks.values()}
    assert len(hz)==1
    frequency=hz.pop()
    for key,rows in ticks.items():
        shared={tuple(v for k,v in item.items() if k not in ('scope','calls','self','inclusive')) for item in rows.values()}
        assert len(shared)==1 and rows['run']['errors']==0 and key[1]%8==0
        assert all(0<=item['self']<=item['inclusive'] for item in rows.values())
        assert sum(item['self'] for item in rows.values())==rows['run']['union'],key
    result={'frequency':frequency,'sample_policy':'generation % 8 == 0',
            'validated_complete_rows':len(ticks),'intervals':{}}
    for label,(start,end) in bounds.items():
        runs=[rows for key,rows in ticks.items() if start<=key[2]<=end]
        assert runs
        scale=1000/frequency;info={'ticks':len(runs),'logical_ms':[start,end],
             'observed_union_ms':dist([r['run']['union']*scale for r in runs]),'scope':{}}
        total=sum(r['run']['union'] for r in runs)
        for sc in scopes:
            sample=[r[sc] for r in runs];self_ticks=sum(r['self'] for r in sample)
            info['scope'][sc]={'calls':sum(r['calls'] for r in sample),
              'own_ms_per_sample':dist([r['self']*scale for r in sample]),
              'inclusive_ms_per_sample':dist([r['inclusive']*scale for r in sample]),
              'percent_of_union':round(100*self_ticks/total,5)}
        for name in ('opcodes','local_reads','local_writes','compact_frame_bytes','classic_frame_bytes',
                     'operand_capacity_bytes','live_atoms','atom_capacity_bytes','min_qpc_pair'):
            info[name]=dist([r['run'][name] for r in runs])
        result['intervals'][label]=info
    return result

if __name__=='__main__':
    root=Path(__file__).resolve().parent
    with gzip.open(root/'per-tick.csv.gz','rt',newline='') as f:
        actual=summarize(f,json.loads((root/'bounds.json').read_bytes()))
    if '--verify' in sys.argv:
        assert actual==json.loads((root/'summary.json').read_bytes());print('profile verified')
    else:print(json.dumps(actual,indent=2))
