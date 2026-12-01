"""Separate host draw opportunities from completed OpenGL swap calls during a logical tick."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
from slice_intervals import HEADER, RECORD, parse


def hist(values):
    return dict(sorted(Counter(values).items()))


def classify(spans, swaps, first, last):
    """All bounds are QPC timestamps. Type 1 is after SwapBuffers on any thread."""
    def counts(a,b):
        return bisect_left(swaps,b)-bisect_right(swaps,a)

    main = spans['main']
    main_starts = [row[0] for row in main]
    draws = spans['client_slice']
    draw_starts = [row[0] for row in draws]

    def enclosing(rows,starts,t):
        i = bisect_right(starts,t)-1
        if i<0 or rows[i][1]<t:
            raise ValueError(f'No enclosing host entry for {t}')
        return i

    groups=defaultdict(list)
    for row in spans['game_partial']:
        if first<=row[2]<=last:
            groups[row[2]].append(row)
    opening={r[2]:r for r in spans['game_open'] if first<=r[2]<=last}
    finishing={r[2]:r for r in spans['game_finish'] if first<=r[2]<=last}
    if not groups.keys()<=opening.keys() & finishing.keys():
        raise ValueError('Partial work without the corresponding observed open and close')
    sets=defaultdict(list)
    examples={}
    for target,op in sorted(opening.items()):
        if target not in finishing:
            continue
        end=finishing[target]
        if end[0]<op[1]:
            raise ValueError('Reused logical target in the chosen map and interval')
        seq=groups.get(target,[])
        host=[enclosing(main,main_starts,r[0]) for r in seq]
        draw=[enclosing(draws,draw_starts,r[0]) for r in seq]
        if len(set(host))!=len(seq) or len(set(draw))!=len(seq):
            raise ValueError('Multiple partial visits used the same host frame or draw opportunity')
        sets['partials_per_open_target'].append(len(seq))
        sets['distinct_physical_host_frames_with_partial'].append(len(set(host)))
        sets['distinct_gameplay_draw_opportunities_with_partial'].append(len(set(draw)))
        lifetime=counts(op[1],end[0])
        sets['completed_swaps_after_open_before_full_tail'].append(lifetime)
        sets['host_starts_after_open_before_full_tail'].append(bisect_left(main_starts,end[0])-bisect_right(main_starts,op[1]))
        sets['draw_opportunities_after_open_before_full_tail'].append(bisect_left(draw_starts,end[0])-bisect_right(draw_starts,op[1]))
        if seq:
            sets['completed_swaps_in_any_partial'].append(sum(counts(r[0],r[1]) for r in seq))
        for i,(a,b) in enumerate(zip(seq,seq[1:])):
            between=counts(a[1],b[0])
            sets['swap_returns_strictly_between_calls'].append(between)
            sets['swap_returns_during_next_call'].append(counts(b[0],b[1]))
            sets['swap_returns_start_to_start'].append(counts(a[0],b[0]))
            sets['swap_returns_end_to_end'].append(counts(a[1],b[1]))
            sets['intervening_host_starts'].append(host[i+1]-host[i])
            sets['intervening_gameplay_draw_opportunities'].append(draw[i+1]-draw[i])
        if lifetime>=2 and len(seq)>=2 and 'two_swaps_during_open_tick' not in examples:
            active=swaps[bisect_right(swaps,op[1]):bisect_left(swaps,end[0])]
            examples['two_swaps_during_open_tick']={'target':target,'open_return_qpc':op[1],'full_entry_qpc':end[0],
                'partial_qpc':[[r[0],r[1],main[n][2]] for r,n in zip(seq,host)],'swap_return_qpc':active}
    return {'open_targets_with_observed_tail':len(sets['partials_per_open_target']),
            'targets_spanning_at_least_two_swap_returns':sum(v>=2 for v in sets['completed_swaps_after_open_before_full_tail']),
            'distributions':{key:hist(values) for key,values in sets.items()},'examples':examples}


def report(directory,label):
    doc=json.loads((directory/f'{label}.json').read_bytes())
    raw=bytearray(HEADER.size)
    q=0;n=0
    with gzip.open(directory/f'{label}-qpc.csv.gz','rt',newline='') as f:
        for row in csv.DictReader(f):
            q+=int(row['delta_qpc']);n+=1
            raw.extend(RECORD.pack(q,int(row['thread']),int(row['event']),int(row['argument'])))
    HEADER.pack_into(raw,0,2,n,524288,RECORD.size,doc['qpc_frequency'])
    decoded=parse(raw);allspans=decoded[3]
    a=allspans['spawn'][0][0]
    b=allspans['spawn'][1][0] if len(allspans['spawn'])>1 else q+1
    spans={k:[r for r in v if a<=r[0]<=r[1]<b] for k,v in allspans.items()}
    for key in ('main','client_slice','game_open','game_partial','game_finish'):
        spans.setdefault(key,[])
    swaps=decoded[4];out={}
    for window,row in doc['intervals'].items():
        lo,hi=row['qpc_v2']['qpc']
        threads=Counter(tid for ts,tid,tag,arg in RECORD.iter_unpack(memoryview(raw)[HEADER.size:]) if tag==1 and lo<=ts<=hi)
        out[window]=classify(spans,swaps,*row['logical_ms'])
        out[window]['swap_return_threads']=dict(threads)
        out[window]['main_threads']=sorted({r[4] for r in spans['main'] if lo<=r[0]<=hi})
        assert sum(threads.values())==row['qpc_v2']['renderer_frame_ms']['n']+1
    return out


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archive',type=Path);cli.add_argument('label');cli.add_argument('--output',type=Path)
    args=cli.parse_args()
    result=json.dumps(report(args.archive,args.label),indent=2)+'\n'
    if args.output:args.output.write_text(result,encoding='utf8')
    else:print(result)
