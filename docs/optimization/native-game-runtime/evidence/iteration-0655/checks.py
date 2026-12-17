"""Faults in local copies only. Never accept the incomplete client chain."""
from pathlib import Path
import copy,sys,runpy,json,hashlib
from collections import Counter
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
phase=runpy.run_path(str(here/'phase.py'))
rd=phase['rd'];old=rd.old;tree=rd.a
w=Path('build/native-game-runtime/iteration-0655')
def read(p):return json.loads(p.read_bytes())
logo=read(w/'PAIR.json')
console=Path('build/native-campaign-runtime')/logo['trial']/'profile/main/console.log'
raw=console.read_bytes()
assert hashlib.sha256(raw).hexdigest()==read(here/'ENTRY.json')['private_hashes']['console.log']['sha256']
source=raw.splitlines(True)
d=read(w/'full34.json')
prior=read(Path('docs/optimization/native-game-runtime/evidence/iteration-0420/LIVE.json'))
ok=Counter()
def reject(label,f,*a):
    try:f(*a)
    except AssertionError:ok[label]+=1;return
    except ValueError as exc:
        if label not in ('missing_B','missing_E') or 'not enough values to unpack' not in str(exc):raise
        ok[label]+=1;return
    raise AssertionError('not rejected '+label)
rows,index=phase['publications'](source,d['core'])
refused=phase['blocked'](source,index)
assert refused==read(here/'ENTRY.json')['measures']['rejected']
for label,bad in {'accepted':True,'A32_accepted':True,'failures':[],'ambiguous':[1]}.items():
    x=dict(d)
    x[label]=bad
    reject('scope',phase['examine'],source,x,prior)
for tag in [b'[A27]',b'[A28S]',b'[A29]',b'[A30G]',b'[A30C]',b'[A34]',b'[A28C]']:
    for kind in (b'B',b'R',b'E'):
        i=next(n for n,v in enumerate(source)if v.startswith(tag+b' '+kind+b' '))
        corrupt=list(source)
        corrupt[i]=b'absent\n'
        reject('missing_'+kind.decode(),phase['examine'],corrupt,d,prior)
        corrupt[i]=source[i]+tag+b' R\n'
        reject('duplicate_tag',phase['examine'],corrupt,d,prior)
bad=list(source)
end=next(i for i,v in enumerate(source)if v.startswith(b'[A28C] E '))
bad[end]=bad[end].replace(b'1024 1 ',b'1024 0 ')
reject('forged_clear',phase['blocked'],bad,index)
reject('intact_prefix',old.r.projection.block,source,b'[A28C]')
pairs=rd.combine(source)
events=old.r.analyse(source,tree.slots)
for s in sorted(tree.slots):
    owner=d['course']['owners'][str(s)]
    historical=prior['actors'][str(s)]
    def test(t=events,p=pairs,c=d['core'],r=rows):
        phase['actor'](s,t,p,c,owner,r,historical)
    test()
    selected=[(j,e) for j,e in enumerate(events['events'])if e['slot']==s]
    for j,e in selected:
        a=copy.deepcopy(events);a['events'][j]['words'][15]+=1
        reject('vm_clock',test,a)
    for j in (1,3,6):
        n=selected[j][1]['core']-1
        c=copy.deepcopy(d['core'])
        c[n]['words'][23]=8
        reject('reset',test,events,pairs,c)
        a=copy.deepcopy(events);a['events'][selected[j][0]]['words'][18]=1
        reject('extra_phase_branch',test,a)
    for j in (0,1):
        p=copy.deepcopy(pairs)
        q=next(x for x in p if x['slot']==s)['leaves'][j]
        q['raw'][22]^=1
        reject('set_clock',test,events,p)
        reject('set_record',rd.leaf,q['raw'])
        q['raw'][22]^=1;q['raw'][66]^=1
        reject('set_scalar',test,events,p)
    a=copy.deepcopy(events)
    wake=next(k for k,v in a['wakes'].items()if v[1]==s)
    a['wakes'][wake][13]+=1
    reject('wake_bucket',test,a)
    for node in (229,273,276):
        n=tree.ids.index(node)
        ii=[i for i,x in enumerate(rows)if x[0]==s and x[4]&(1<<n)]
        r=copy.deepcopy(rows);r[ii[2]][n+6]=r[ii[0]][n+6]
        reject('reverse_phase',test,events,pairs,d['core'],r)
        r=copy.deepcopy(rows);r[ii[2]][2]+=50
        reject('gap',test,events,pairs,d['core'],r)
g,c=[old.q.bins(source,k)for k in 'GC']
for s in sorted(tree.slots):
    for k in (0,1,3,4,5,10,12,13,16,18,21):
        alter=copy.deepcopy(g)
        x=next(x for x in alter['windows'] if s in x['owners'])
        x['owners'][s][k]+=1
        reject('clock_totals',phase['timing'],alter,c,events,d)
for group in [g,c]:
    copy1=copy.deepcopy(group);copy1['outside']=1
    reject('outside',phase['timing'],copy1 if group==g else g,copy1 if group==c else c,events,d)
assert console.read_bytes()==raw
out=dict(rejected=sum(ok.values()),by_fault=dict(ok),live_replays=0,original_unchanged=True)
if here==w.resolve() and not (w/'CHECKS.json').exists():
    (w/'CHECKS.json').write_bytes((json.dumps(out,sort_keys=True,indent=2)+'\n').encode())
assert read(here/'CHECKS.json')==out
print(out)
