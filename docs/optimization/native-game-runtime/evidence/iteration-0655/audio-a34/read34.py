"""Consume one unchanged A32 interval and qualify both requested UPDATE_PRONE targets."""
from pathlib import Path
import sys,json,re,argparse
from collections import Counter
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'audio-a32'))
import offline as old
a=old.a
def records(lines):
    epoch=None;closed=False;rows=[]
    for b in lines:
        if b'[A34]' not in b:continue
        assert b.count(b'[A34]')==1 and not closed and len(b)<1024 and b.endswith(b'\n')
        p=b.split(b'[A34]')[1].split()
        if p[0]==b'R':
            assert epoch and len(p)==72 and p[1]==str(len(rows)+1).encode() and len(rows)<256
            assert all(re.fullmatch(rb'[a-f0-9]{1,8}',k) for k in p[2:])
            rows.append([int(k,16) for k in p[2:]])
        else:
            assert all(k.isdigit() and len(k)<=10 and int(k)<2**32 for k in p[1:])
            v=list(map(int,p[1:]))
            if p[0]==b'B':assert not epoch and len(v)==2 and any(v);epoch=v
            else:
                assert epoch and p[0]==b'E' and v==[len(rows),0,a.checksum(rows)] and len(rows)%2==0
                closed=True
    assert closed
    return epoch,rows

def handle(x,sync):
    def one(j):
        if not x[52+5*j]:return None
        i=53+5*j+2*sync
        return [x[62+2*j+sync],x[i]+(x[i+1]<<32)]
    pre,post=one(0),one(1)
    for v in (pre,post):
        if v is not None:assert bool(v[0])==bool(v[1])
    status=('unverified' if pre is None or post is None else
            'unallocated' if pre==post==[0,0] else
            'same_endpoints' if pre==post else 'changed')
    return dict(pre=pre,post=post,status=status)

def zero(p):return not (p[0]&0x7fffffff or p[1])
def leaf(x):
    node=x[2];tag,update,weights,sync,children,hits,route,force,steps=x[7:16]
    assert 0<node<2078 and update in (0,1) and weights in (0,1)
    out=dict(ordinal=node,raw=x)
    if not tag:
        assert not any(x[10:66]+x[69:])
        out['effect']='no_core_path_unknown' if (update or weights) else 'numeric_only'
        return out
    assert (update or weights) and x[69]==3 and x[15]==2*update
    assert sync<2078 and children<=1 and hits<=1 and force==0
    assert route==((4 if sync else 3) if hits else 0)
    for j in (0,1):
        assert x[52+5*j]<=1
        if not x[52+5*j]:assert not any(x[53+5*j:57+5*j]+x[62+j*2:64+j*2])
    if not sync:assert not any(x[28:40]+x[55:57]+x[60:62]+[x[63],x[65]])
    out.update(leaf_handle=handle(x,0),sync_handle=handle(x,1) if sync else None)
    if not update:
        assert not any(x[12:40])
        out['effect']='weights_only_no_set';return out
    p,q,l,r=x[16:22],x[22:28],x[28:34],x[34:40]
    def clock(y):return y[:2]+y[4:]
    if sync:assert clock(q)==clock(r)
    if hits:
        assert sync or not children
        before,after=(l,r) if sync else (p,q)
        assert zero(after) and zero(after[4:]) and zero(q)
        effect='reset_already_zero' if zero(before) else 'inactive_reset_edge'
    elif sync:
        assert clock(l)==clock(r)
        effect='sync_copy_changed' if clock(p)!=clock(q) else 'sync_held'
    else:
        assert clock(p)==clock(q)
        effect='held'
    out.update(effect=effect,reset_target=(sync or node) if hits else None,
               leaf_zero_edge=not zero(p) and zero(q),
               clock_matches_commit=clock(q)==clock(x[46:52]),
               core_advanced_before_set=clock(x[40:46])!=clock(p))
    return out

def combine(lines):
    epoch,rows=records(lines)
    e,events,_=old.r.records(lines)
    ((ep,core),)=list(a.frames(lines))
    assert epoch==e==ep
    commands=[(i,q) for i,q in enumerate(events,1) if q[0]==1 and q[5]==9]
    assert len(rows)==len(commands)*2
    result=[]
    for i,(tag,q) in enumerate(commands):
        pair=rows[2*i:2*i+2]
        assert q[24:26]==[1,1] and pair[0][2]==q[6] and pair[0][66:69]==pair[1][66:69]
        assert sum(x[12] for x in pair if x[2]==q[6])==q[18]
        if q[18]:
            matched=[x for x in pair if x[2]==q[6] and x[12]]
            assert matched[-1][13:15]==q[19:21]
        for j,x in enumerate(pair):
            assert x[:2]==[tag,j] and x[3:7]==q[1:5] and x[7:10]==[q[23],q[26],q[27]]
            if q[23]:
                c=core[q[23]-1]
                assert c[:2]==q[1:3] and c[4]==q[3] and c[11]==9 and c[12+j]==x[2]
                if not j and x[2] in a.ids:
                    assert c[15:23]==[x[k] for k in (40,46,42,48,43,49,41,47)]
                if x[2] in a.ids:assert bool(c[23]&(1<<a.ids.index(x[2])))==(x[40:42]!=x[46:48])
        result.append(dict(seq=tag,slot=q[1],gen=q[2],tick=q[3],frame=q[4],logical=q[15],
            task=q[7:11],site=q[11:15],core=q[23],leaves=list(map(leaf,pair))))
    return result

def summarize(report,pairs,lines):
    chain=report['measurements']
    _,server=old.r.projection.block(lines,b'[A28S]')
    projected={(v[0],v[2]):v for v in server}
    owners={}
    for s in sorted(a.slots):
        selected=[p for p in pairs if p['slot']==s]
        events=[e for e in chain['events'] if e['slot']==s]
        assert [p['seq'] for p in selected]==[e['seq'] for e in events if e['method']==9]
        assert len(selected)==chain['summaries'][s][13]
        transitions=[]
        for e in events:
            if e['method']==9:continue
            n=e['leaf'];w=e['words'];v=projected.get((s,e.get('publish_tick')))
            k=a.ids.index(n)
            transitions.append(dict(seq=e['seq'],method=e['method'],ordinal=n,tick=e['tick'],frame=w[4],core=e['core'],
                verdict=e['verdict'],hits=w[18],route=w[19],force=w[20],branch_generation=w[21:23],
                published=e.get('publish_tick'),phase_weight_bits=[v[6+k],v[13+k]] if v and v[4]&(1<<k) else None,
                views=e.get('endpoint_views',[])))
        sites=Counter(tuple(p['site']) for p in selected)
        owners[s]=dict(updates=selected,distinct_level_ticks=len({p['tick'] for p in selected}),
            distinct_vm_ticks=len({p['logical'] for p in selected}),sites=[[*k,v] for k,v in sorted(sites.items())],
            transitions=transitions,has_down=any(t['ordinal'] in (229,230,231,273) for t in transitions),
            has_up=any(t['ordinal'] in (275,276) for t in transitions),
            no_core_unknown=sum(p['leaves'][0]['effect']=='no_core_path_unknown' for p in selected))
    return owners

def parse(stream,first=1,last=None):
    lines=[];brackets=[]
    def feed():
        for i,b in enumerate(stream,1):
            if i>=first and (last is None or i<=last):
                marks=[k for k in old.tags+[b'[A34]'] if k in b]
                if marks:
                    assert len(marks)==1 and len(lines)<7000 and len(b)<4096
                    lines.append(b)
                    if marks[0]==b'[A34]':brackets.append(i)
            yield b
    report=old.parse(feed(),first,last)
    report['A32_accepted']=report['accepted']
    report['accepted']=False
    try:
        pairs=combine(lines)
        assert report['positions']['A30GE'][0]<brackets[0]<brackets[-1]<report['positions']['A29B'][0]
        if report['A32_accepted']:
            report['pairs']=summarize(report,pairs,lines)
            report['accepted']=all(v['updates'] and not v['no_core_unknown'] for v in report['pairs'].values())
            if not report['accepted']:report['failures'].append('A34_coverage')
        else:report['provisional_pairs']=pairs
    except (AssertionError,IndexError,KeyError,ValueError,TypeError):
        report['failures'].append('A34')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('log',type=Path);p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int)
    args=p.parse_args()
    with args.log.open('rb') as f:report=parse(f,args.first,args.last)
    print(json.dumps(report,ensure_ascii=True))
    sys.exit(0 if report['accepted'] else 2)
