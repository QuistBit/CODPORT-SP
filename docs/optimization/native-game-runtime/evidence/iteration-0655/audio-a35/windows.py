"""Summarize a local A34 JSON. Never replace the raw-log verifier."""
import json,re,hashlib,sys
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
slots={141,220,221,222,223,224,225}
labels={'game':('begin visit runner think_entry step resume_step closed_read yield_save continuation '
    'drain note_bucket delivered set_vm update_vm frame_math apply_pair weights skip_visit think_body '
    'entry_copies clone_done publish entry_bytes clone_bytes tag_request plan_dobj built_dobj bones '
    'full_tag clone_request matrix').split(),
    'cgame':('endpoint hit refill copies bytes skeleton_request skeleton_done bones entity_admit entity_done '
    'blend blend_input_bones submit_request submit_done shared_request visual_reuse new_sample_request '
    'new_sample_done mode_sum').split()}
def digest(t):return hashlib.sha256(json.dumps(t,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def evidence(series,side):
    ws=series['windows']
    out=[];prev=None;entries=set()
    for n,w in enumerate(ws):
        r=w['raw']
        assert len(r)==32 and all(type(v)==int and 0<=v<2**32 for v in r)
        a,b,asked,returned,done,q,k,u,empty,ek,eu,frames,probe,low,high=r[:15]
        assert a<=b and a//2000==b//2000 and 0<asked==returned>=done and low<=high and frames<=asked
        index=a//2000
        assert index not in entries and (not entries or index>max(entries))
        entries.add(index)
        gap=prev is not None and low!=prev+1
        prev=high
        owners={int(i):x for i,x in w['owners'].items()}
        assert set(owners)<=slots and all(len(x)==32 and x[31] for x in owners.values())
        work={i:dict(zip(labels[side],x)) for i,x in owners.items()}
        costs=dict(cpu_ms=(k+u)/10000,kernel_ms=k/10000,user_ms=u/10000,qpc_ms=q*1000/series['hz'],
                   empty_qpc_ms=empty*1000/series['hz'],empty_cpu_ms=(ek+eu)/10000,
                   measured_a28_qpc_ms=probe*1000/series['hz'],zero_cpu_windows=int(k+u==0))
        cautions=[]
        if n==0 or n==len(ws)-1:cautions.append('boundary')
        if set(owners)!=slots:cautions.append('missing_owners')
        if series['outside']:cautions.append('outside')
        if probe>q:cautions.append('probe_exceeds_envelope')
        if side=='game':
            if gap:cautions.append('frame_gap')
            if done!=frames or frames!=high-low+1:cautions.append('open_or_restart_or_gap')
            workload=dict(non_done_returns=returned-done,cursor_visits=r[15],entity_requests=r[16],entity_done=r[17],measured_a28_calls=r[18])
        else:
            workload=dict(snapshot_pass_entries=r[15:18],added_entity=r[18],added_tag=r[19],measured_a28_calls=r[21])
        out.append(dict(bin=index,ticks=[a,b],requests=asked,returned=returned,done=done,
            frame_range=[low,high],frame_changes=frames,owner_count=len(owners),owners=work,
            totals={k:sum(x[k] for x in work.values()) for k in labels[side]},cost=costs,
            work_signature=digest([r[:5]+[frames]+r[13:],owners]),cautions=cautions,**workload))
    assert out
    return out

def analyse(d,sections=()):
    assert d['accepted'] and d['A32_accepted'] and not d['failures']
    m=d['measurements']
    assert set(map(int,d['pairs']))==slots
    result=dict(interval=d['interval_sha256'],outside={s:m[s]['outside'] for s in labels},
                unassigned=m['unassigned_counts'],windows={},sections=[],coincident={})
    table={}
    for s in labels:
        windows=result['windows'][s]=evidence(m[s],s)
        table[s]={x['bin']:x for x in windows}
    for owner,p in d['pairs'].items():
        slot=int(owner)
        def contextual(e):
            w=table['game'].get(e['tick']//2000)
            inside=bool(w and slot in w['owners'] and w['ticks'][0]<=e['tick']<=w['ticks'][1] and
                        w['frame_range'][0]<=e['frame']<=w['frame_range'][1])
            return dict(seq=e['seq'],tick=e['tick'],frame=e['frame'],bin_if_in_range=w['bin'] if inside else None)
        groups=[contextual(e) for e in p['updates']+p['transitions']]
        result['coincident'][slot]=sorted(groups,key=lambda v:v['seq'])
    # Only external, independently established section coverage may be compared.
    for section in sections:
        label,start,stop,work_id=[section[k] for k in ('label','start','stop','work_id')]
        assert label in ('movement','obstacles','prone','crawl','ladder') and type(start)==type(stop)==int and 0<=start<stop<=2**31
        assert re.fullmatch('[a-f0-9]{64}',work_id)
        lo,hi=(start+1999)//2000,stop//2000
        assert 0<hi-lo<=192 and not result['unassigned']
        costs={};proof={}
        for s in labels:
            assert not result['outside'][s]
            group=[table[s][b] for b in range(lo,hi)]
            assert not any(w['cautions'] for w in group)
            proof[s]=[w['work_signature'] for w in group]
            costs[s]={k:sum(w['cost'][k] for w in group) for k in group[0]['cost']}
        result['sections'].append(dict(label=label,interval=[start,stop],bins=list(range(lo,hi)),work_id=work_id,
            work=digest([m['trace_sha256'],d['pairs'],proof]),cost=costs))
    return result
def compare(a,b):
    assert all(a[k]==b[k] for k in ('label','interval','bins','work_id','work'))
    return [a['cost'],b['cost']]
if __name__=='__main__':
    args=sys.argv[1:];assert 1<=len(args)<=2
    raw=Path(args[0]).read_bytes()
    result=analyse(json.loads(raw),json.loads(Path(args[1]).read_bytes()) if len(args)==2 else [])
    result['input_sha256']=hashlib.sha256(raw).hexdigest()
    print(json.dumps(result))
