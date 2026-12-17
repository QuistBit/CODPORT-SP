"""Read the JSON emitted by the complete A34 verifier. No live input."""
from collections import Counter,defaultdict
from pathlib import Path
import sys,json,hashlib
if not __debug__:raise RuntimeError('assertions required')
N=2078
BYTES=32*N
BASE=(32+8+16+4)*N+4+16
ENTRY=68
slots={141,220,221,222,223,224,225}
ids=(229,230,231,273,274,275,276)

def layouts(n,b):
    # alignment 4 or 8 of the notification block, unsigned and float 4
    return [k for k in (BASE,BASE+4) if 0<=b-k*n<=ENTRY*N*n and (b-k*n)%ENTRY==0]

def parts(x):
    return dict(begin=x[28],step=x[29],resume=x[30],same_ordinal_drain=x[31])

def groups(records):
    # A27Count increments all same-owner pending commands until the next publication.
    # Only a nonempty A28 mask has a unique server tick proven by A28.join().
    result=[]
    for i,(tag,x) in enumerate(records):
        assert x[25]==29 and x[30]<=x[29]
        if x[26] and result and result[-1]['tick']==x[24] and result[-1]['mask']:
            group=result[-1]
            assert x[26]==group['mask']
        else:
            group=dict(tick=x[24],mask=x[26],cores=[],cuts=[])
            result.append(group)
        group['cores'].append(tag)
    byid=dict(records)
    for group in result:
        cores=group['cores']
        if not group['mask']:continue
        for n,i in enumerate(cores):
            x=byid[i]
            j=cores[n+1] if n+1<len(cores) else None
            delta=[a-b for a,b in zip(x[28:31],byid[j][28:31] if j else (0,0,0))]
            assert min(delta)>=0 and delta[2]<=delta[1]
            same=next((k for k in cores[n+1:] if byid[k][12]==x[12]),None)
            drain=x[31]-(byid[same][31] if same else 0)
            assert drain>=0
            group['cuts'].append(dict(after_core=i,until_core=j,begin=delta[0],step=delta[1],resume=delta[2],
                                      drain_for=x[12],drain_until_same_ordinal=same,drain=drain))
    return result

def pair_work(pair):
    first,second=[v['raw'] for v in pair['leaves']]
    for j,x in enumerate((first,second)):
        assert x[:2]==[pair['seq'],j] and x[3:8]==[pair['slot'],pair['gen'],pair['tick'],pair['frame'],pair['core']]
        assert x[8:10]==first[8:10] and x[8] in (0,1)
        if not pair['core']:assert not x[8] and not x[15]
        else:assert x[15]==2*x[8] and x[69]==3
    return first[8]

def actor(slot,d,base):
    m=d['measurements']
    g=m['game'];cg=m['cgame']
    ev=[e for e in m['events'] if e['slot']==slot]
    core={n:t['words'] for n,t in enumerate(d['core'],1) if t['slot']==slot}
    req=[e['core'] for e in ev if e['core']]
    assert sorted(req)==list(core)
    p=d['pairs'][str(slot)]
    updates={e['seq']:e for e in p['updates']}
    assert sorted(updates)==[e['seq'] for e in ev if e['method']==9]
    perbin=defaultdict(Counter)
    causes=defaultdict(list)
    chains=[]
    for e in ev:
        x=e['words'];t=e['tick'];b=t//2000
        assert x[1]==slot and x[3]==t and x[5:7]==[e['method'],e['leaf']]
        key=(e['method'],e['leaf'],*x[11:15],x[16])
        causes[key].append([e['seq'],t,x[4],x[15],x[17]])
        note=m['notes'].get(str(e['wake']['note'])) if e['wake'] else None
        row=dict(seq=e['seq'],slot=slot,gen=x[2],frame=x[4],tick=t,logical=x[15],method=x[5],leaf=x[6],
                 runtime_task=x[7:11],site=x[11:15],bucket=e['bucket'],wake=e['wake'],
                 note_event=note,core=e['core'],verdict=e['verdict'],bin=b)
        if e['method']==9:
            pair=updates[e['seq']]
            assert pair['core']==e['core']
            count=pair_work(pair)
            row.update(set_calls=2*count,extra_set_array_bytes=4*BYTES*count,
                       targets=[v['ordinal'] for v in pair['leaves']])
            perbin[b]['pairs']+=count
        if e['core']:
            c=core[e['core']]
            assert c[0:2]==x[1:3] and c[4]==t and c[11:13]==x[5:7] and c[14] in (1,2,3)
            row.update(core_path=c[14],pending=parts(c),publish=c[24],mask=c[26],
                       branch=x[18:23],clones_in_core=int(c[14]!=1))
            perbin[b]['core']+=1;perbin[b]['clone']+=int(c[14]!=1)
        chains.append(row)
    bins=[];problems=[]
    for w in g['windows']:
        x=w['raw'];idx=x[0]//2000
        s=w['owners'].get(str(slot))
        if not s:continue
        k=perbin.pop(idx,Counter())
        wired=k['clone'];tracked=k['core'];pairs=k['pairs']
        assert s[31]==d['course']['owners'][str(slot)]['gen']
        r=dict(bin=idx,entry_calls=s[19],entry_bytes=s[22],clone_requests=s[29],clones=s[20],clone_bytes=s[23],
               tracked_core=tracked,tracked_nondirect=wired,tracked_applied_pairs=pairs,
               set_array_copies=4*pairs,set_array_bytes=4*BYTES*pairs)
        errors=[]
        if g['outside'] or m['unassigned_counts']:errors.append('outside')
        if not base:errors.append('layout')
        if 3*tracked>s[19]:errors.append('entry_count')
        if wired>s[20]:errors.append('clone_count')
        for e in chains:
            if e['bin']==idx and not (x[0]<=e['tick']<=x[1] and x[13]<=e['frame']<=x[14]):
                errors.append('frame');break
        if not errors:
            bounds=[]
            for fixed in base:
                names=(s[23]-fixed*s[20])//ENTRY
                bottom=max(0,names-N*(s[20]-wired));top=min(names,N*wired)
                bounds.append([fixed*wired+ENTRY*bottom,fixed*wired+ENTRY*top])
            r.update(entry_calls_not_in_tracked_core=s[19]-3*tracked,other_clones=s[20]-wired,
                     tracked_clone_bytes_range=[min(t[0] for t in bounds),max(t[1] for t in bounds)],
                     selected_source_bytes=s[22]+s[23]+4*BYTES*pairs,
                     selected_memcpy_calls=s[19]+3*s[20]+4*pairs)
        else:
            r['limits']=errors;problems.append([idx,errors])
        bins.append(r)
    if perbin:problems.append(['missing_window',sorted(perbin)])
    cgw=[]
    covered={(i,s):[v,b] for i,s,v,b in d['insertions']['window_counts']}
    for i,w in enumerate(cg['windows']):
        y=w['owners'].get(str(slot))
        if not y:continue
        observed,blends=covered.get((i,slot),(0,0))
        assert blends<=observed<=y[13] and blends<=y[10]
        cgw.append(dict(bin=w['raw'][0]//2000,tracked=observed,tracked_blends=blends,
                        other_v29=y[13]-observed,copy_ops=y[3],copy_bytes=y[4],bones=y[7],
                        skeleton_done=y[6],skeleton_requested=y[5],reuse=y[15]))
    return dict(chains=chains,sites=[dict(key=k,visits=v) for k,v in sorted(causes.items())],
                repeated_entries=[e for e in m['owner_repeats'] if e['slot']==slot],
                groups=groups(list(core.items())),game=bins,cgame=cgw,limits=problems,
                applied_pairs=sum(x.get('set_calls',0) for x in chains)//2)

def analyse(d):
    assert d['A32_accepted'] and d['accepted'] and not d['failures'] and set(map(int,d['pairs']))==slots
    m=d['measurements']
    possible={BASE,BASE+4}
    for w in m['game']['windows']:
        for y in w['owners'].values():
            possible.intersection_update(layouts(y[20],y[23]))
    by={s:actor(s,d,sorted(possible)) for s in sorted(slots)}
    pairs=sum(v['applied_pairs'] for v in by.values())
    assert sum(r['tracked'] for v in by.values() for r in v['cgame'])==d['insertions']['tracked_inserts']
    return dict(interval=d['interval_sha256'],owners=by,clone_base_candidates=sorted(possible),
                complete_windows=not any(v['limits'] for v in by.values()),
                applied_pairs=pairs,extra_set_array_copies=pairs*4,extra_set_array_bytes=pairs*4*BYTES)
if __name__=='__main__':
    raw=Path(sys.argv[1]).read_bytes();report=analyse(json.loads(raw))
    report['input_sha256']=hashlib.sha256(raw).hexdigest()
    print(json.dumps(report))
