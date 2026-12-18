"""Verify A64 with contiguous A54/A52, full A46, and accepted COST."""
import json,re,runpy,sys
from collections import Counter
from pathlib import Path
if not __debug__:
    raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
A=runpy.run_path(str(here.parent/'audio-a60/audit.py'))
M=A['M']
sha=A['sha']
load=A['load']

def decode(raw,epoch,hz,roots):
    rows=[]
    previous=ended=next_block=0
    h=2166136261
    for i,line in enumerate(raw.splitlines(True),1):
        if b'[A54]' in line and not next_block:
            next_block=i
        if b'[A64' not in line:
            continue
        assert not ended and (not previous or i==previous+1) and len(line)<1024
        previous=i
        assert line.count(b'[A64')==1
        m=re.fullmatch(rb'[^\r\n]*?\[A64\] ([RE]) ([a-f0-9 ]+)\r?\n',line)
        assert m
        values=m[2].split(b' ')
        if m[1]==b'E':
            assert values==[str(x).encode() for x in (epoch,hz,roots,len(rows),0,h)]
            ended=i
            continue
        assert len(rows)%3==0 and len(values) in (19,37,55)
        assert values[0]==str(len(rows)+1).encode()
        assert all(re.fullmatch(rb'0|[1-9a-f][0-9a-f]{0,7}',x) for x in values[1:])
        v=[int(x,16) for x in values[1:]]
        for x in v:
            h=((h^x)*16777619)&0xffffffff
        rows.extend(v[j:j+18] for j in range(0,len(v),18))
        assert len(rows)<=32768
    assert ended and next_block==ended+1
    return rows

def label(x,epoch,owners):
    count,mask,fn,pc,line,tag,lo,hi,slot,gen,mixed,status=x[6:]
    assert status<=3 and mixed<=1
    if not count:
        assert not any(x[7:17])
        return 'no_results_statement'
    assert 0<mask<64 and mask.bit_count()<=count and max(fn,pc)<2**31
    assert tag in (1,2,3) and (not mixed or count>=2)
    if tag!=1:
        assert not any(x[12:16])
        return 'mixed' if mixed else 'level' if tag==2 else 'other_self'
    if mixed:
        return 'mixed'
    if [hi,lo]==epoch and gen and owners.get(str(slot))==gen:
        return 'npc_self_'+str(slot)
    return 'unmatched_entity'

def reconcile(a,roots,children,rows,epoch,owners):
    A['detail'](a,roots,children)
    tasks=M['partition'](a,roots,children)
    assert len(rows)==len(roots)+len(children)
    assert len(epoch)==2 and any(epoch)
    all_events=[]
    k=0
    for i,(r,t) in enumerate(zip(roots,tasks,strict=True),1):
        stack=[]
        events=[]
        for j,node in enumerate([t]+t['children']):
            row=rows[len(all_events)]
            child=children[k] if j else None
            if j:
                k+=1
            depth=node.get('depth',0)
            assert row[:2]==[i,depth]
            assert row[2:4]==(child[4:6] if j else r[5:7])
            assert r[2]==1 or not row[6],'unexpected Results dispatch'
            if j:
                del stack[depth:]
                parent=stack[-1]
                site='threads' if child[2]==1 else 'entities'
                parent[site]-=1
                assert parent[site]>=0,'child without attempted entry'
            event=dict(tick=t['tick'],root=i,current=r[12],ordinal=r[1],mode=r[2],
                       depth=depth,site=node.get('site','SOURCE'),serial=row[2]+(row[3]<<32),
                       entry_fn=node['fn'],entry_pc=None if j else r[4],
                       outcome=child[8] if j else r[9],status=row[17],
                       first=row[8:11] if row[6] else None,visits=row[6],mask=row[7],
                       receiver=label(row,epoch,owners),threads=row[4]&65535,entities=row[5]&65535,
                       thread_zero_pre=row[4]>>16,entity_zero_pre=row[5]>>16,
                       inclusive=node['ticks'] if j else t['total'],disjoint=node['remaining'])
            stack.append(event)
            events.append(event)
            all_events.append(event)
        assert all(e['thread_zero_pre']<=e['threads'] and e['entity_zero_pre']<=e['entities'] for e in events)
        assert sum(e['disjoint'] for e in events)==t['total']
    assert k==len(children)
    return all_events

def windows(d,cost,events=None):
    a=d['A43']
    A['closure'](a)
    assert d['valid_input'] and d['A40']['complete_emission']
    assert d['hz']==d['A42']['hz']==a['hz']
    assert d['A46']['epoch']==d['epoch']
    assert d['A46']['interval']==d['interval']
    by_tick={r['tick']:r for r in a['rows']}
    parent={}
    for q in d['A42']['rows']:
        b=q['stages']['triggers']
        part=[x for t,x in by_tick.items() if q['first']<=t<=q['last']]
        assert not b['failed'] and sum(x['drains'] for x in part)==b['calls']
        assert sum(x['drain_pauses'] for x in part)==b['paused']
        assert sum(x['early']['phase_ticks']+x['notify_ticks'] for x in part)<=b['sum_ticks']
        for x in part:
            assert x['tick'] not in parent
            parent[x['tick']]=[q['first'],q['last'],b['sum_ticks']]
    assert parent.keys()==by_tick.keys()
    limits={'all':[min(by_tick),max(by_tick)+50]}
    limits.update({k:v['bounds'] for k,v in M['ranges'](d,cost).items()})
    out={}
    for key,(a0,b0) in limits.items():
        subset=[x for t,x in by_tick.items() if a0<=t<b0]
        peak=max(subset,key=lambda x:x['early']['source_ticks'])
        tick=peak['tick']
        e=peak['early']
        summary=dict(tick=tick,triggers_group=parent[tick],initial=peak['initial'],early=e,
                     source_in_window=sum(x['early']['source_ticks'] for x in subset),
                     dispatch_no_source=sum(x['early']['dispatches']-x['early']['source_calls'] for x in subset),
                     late_calls=sum(x['late']['source_calls'] for x in subset))
        if events is not None:
            rows=[r for r in events if a0<=r['tick']<b0]
            counters=Counter()
            for item in rows:
                counters[item['receiver']]+=item['disjoint']
            assert sum(counters.values())==summary['source_in_window']
            top=[r for r in rows if r['tick']==tick]
            assert sum(r['disjoint'] for r in top)==e['source_ticks']
            summary.update(peak_preorder=top,by_receiver_ticks=dict(counters),
                           thread_attempts_not_selected=sum(r['threads'] for r in rows),
                           entity_attempts_not_selected=sum(r['entities'] for r in rows),
                           thread_zero_pre=sum(r['thread_zero_pre'] for r in rows),
                           entity_zero_pre=sum(r['entity_zero_pre'] for r in rows))
        out[key]=summary
    return dict(interval=d['interval'],hz=d['hz'],windows=out)

def live(log,full,cost):
    raw=log.read_bytes()
    d=load(full)
    assert sha(raw)==d['interval']
    ep=d['A42']['epoch']
    a=d['A43']
    r=M['prior']['decode'](raw,ep,a)
    c=M['decode'](raw,ep,d['hz'],len(r))
    m=decode(raw,ep,d['hz'],len(r))
    events=reconcile(a,r,c,m,d['A46']['epoch'],d['A46']['generations'])
    return windows(d,load(cost),events)

def retained(base):
    out={}
    for k in ('baseline','candidate'):
        p=base/k
        for n in ('COST.json','full46.json'):
            assert sha((p/n).read_bytes())==A['pins'][k][n]
        out[k]=windows(load(p/'full46.json'),load(p/'COST.json'))
    return out
if __name__=='__main__':
    print(json.dumps({'retained':retained,'live':live}[sys.argv[1]](*map(Path,sys.argv[2:])),sort_keys=True))
