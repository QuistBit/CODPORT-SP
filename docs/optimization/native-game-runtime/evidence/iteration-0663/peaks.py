from pathlib import Path
import os,json,sys,hashlib,runpy,subprocess,re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0663'
previous_run=w.parent/'iteration-0658'
base=previous_run/'baseline'
pristine=base/'profile-src'
stage=w/'compile-game'
gfields=w/'game-fields'
client=w/'x71-fields'
work=Path(__file__).parent.resolve()
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
parent='6927cfd6169014ab6d7ad53c81a262b08c1dcc2c'
def read(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def old(n,f):
    p=ev/f'iteration-{n:04d}'
    b=lf((p/f).read_bytes())
    assert pin(b)==read(p/'MANIFEST.json')['files'][f],f
    return b
def previous(n,f):return json.loads(old(n,f))
def put(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def write(p,m):put(p,(json.dumps(m,sort_keys=True,indent=2)+'\n').encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():seal(p)for p in (folder/'src').rglob('*') if p.is_file()}
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')

def baseline():
    meta=previous(658,'baseline/profile-source.json')
    assert read(base/'profile-source.json')==meta and meta['after']['sha256']=='7d0147ce7e2e3d82a6985e30930aa7138eae6034c14489edf645600e80ff2d4b'
    pair=previous(658,'baseline/PAIR.json')
    assert pair==read(base/'PAIR.json')==read(base/'BUILD_INPUTS.json')
    assert pair['candidate']==meta['after']['sha256'] and pair['experiment']=='E0660' and pair['side']=='baseline'
    assert pair['game']==previous(658,'baseline/GAME.json')==read(base/'GAME.json')
    assert pair['abi']==[86,61] and pair['protocol']==61
    return meta,pair

from collections import Counter,defaultdict
d=read(w/'full46.json')
h=read(w/'full38.json')
c=read(w/'COST.json')
entry=read(w/'ENTRY.json')
events=read(w/'events.json')
ticks={int(k):v for k,v in read(w/'ticks.json').items()}
grid={r['tick']:r for r in d['A43']['rows']}
hz=d['hz']
by_time=defaultdict(list)
for e in events:by_time[e['tick']].append(e)

samples={'cadence':(w,root/'build/native-campaign-runtime/e0665-training-cadence/profile/main/console.log'),**{n:(previous_run/n,root/f'build/native-campaign-runtime/e0660-training-{n}/profile/main/console.log') for n in ('baseline','candidate')}}
def numbers(line):return {k:int(v)for k,v in re.findall(r'(\w+)=(\d+)',line)}

assert len(grid)==2101 and hz==10000000 and d['interval']==c['interval']==entry['private_hashes']['console.log']['sha256']
for f in ('full38.json','full46.json'):assert seal(w/f)==entry['private_hashes'][f]
assert seal(w/'COST.json')['sha256']=='3951a4d7d5e567836e039f0643b88897ce337b33f2f229159cf6b638c589f1a3'
assert len(ticks)==2116 and len(events)==13895 and sum(not row['depth'] for row in events)==6016
for t,r in grid.items():
    phase=r['early']
    es=by_time[t]
    assert sum(not v['depth'] for v in es)==phase['source_calls']
    assert sum(v['disjoint'] for v in es)==sum(v['inclusive'] for v in es if not v['depth'])==phase['source_ticks']
    assert phase['source_ticks']<=phase['phase_ticks']<=ticks[t]
for r in d['records']['game']:
    span=[x for t,x in ticks.items() if r['first']<=t<=r['last']]
    assert (len(span),sum(span),max(span))==(r['ticks'],r['sum_ticks'],r['max_tick_ticks'])

def charge(t):
    es=by_time[t]
    roots=[r for r in es if not r['depth']]
    assert sum(r['inclusive'] for r in roots)==grid[t]['early']['source_ticks']
    return dict(tick=t,game=ticks[t],early_source=grid[t]['early']['source_ticks'],
        own=sum(r['disjoint'] for r in roots),children=sum(r['disjoint']for r in es if r['depth']),
        root_entry_self_inclusive=[[r['entry_fn'],r['disjoint'],r['inclusive']]for r in roots])

clocks=h['measurements']['game']
assert clocks['hz']==hz
bins={}
assert sorted(map(int,c['bins']))==list(range(25,52))
for k,area in c['bins'].items():
    n=int(k)
    a,b=area['range_ms']
    assert (a,b)==(2000*n,2000*n+2000)
    ts=range(a,b,50)
    raw,=[r['raw']for r in clocks['windows'] if r['raw'][0]==a]
    assert raw[:5]==[a,b-50,40,40,40] and raw[11]==area['game']['calls']==40
    assert raw[5]==round(area['game']['qpc_ms']*10000) and raw[6]+raw[7]==round(area['game']['cpu_ms']*10000)
    outer=sum(ticks[t] for t in ts)
    es=[e for t in ts for e in by_time[t]]
    own=sum(e['disjoint']for e in es if not e['depth'])
    children=sum(e['disjoint']for e in es if e['depth'])
    source=sum(grid[t]['early']['source_ticks'] for t in ts)
    assert source==own+children and source<=raw[5]<=outer
    peak=max(ts,key=ticks.__getitem__)
    assert sum(ticks[t]==ticks[peak] for t in ts)==1
    bins[n]=dict(game_outer=outer,game_inside=raw[5],thread_100ns=raw[6]+raw[7],
        early_source=source,self_ticks=own,disjoint_children=children,roots=sum(not e['depth']for e in es),
        peak=charge(peak),worst_source=charge(max(ts,key=lambda t:grid[t]['early']['source_ticks'])))

for name,rows in read(w/'KEYS.json')['areas'].items():
    assert c['inside'][name]==[v['bin']for v in rows]
    for v in rows:
        z=bins[v['bin']]
        assert v['early']==z['early_source'] and v['calls']==z['roots']
        assert [(x['tick'],x['game'],x['source']) for x in v['exact']]==[(z['peak']['tick'],z['peak']['game'],z['peak']['early_source'])]
assert max(bins,key=lambda n:bins[n]['thread_100ns'])==max(bins,key=lambda n:bins[n]['game_inside'])==48
assert max(bins,key=lambda n:bins[n]['peak']['game'])==49
host=stage/'src/game/gsc_host'
for f,digest in {'g_cod1_native_thread_frame.inc':'0b0b9947484262c7bd70058f49fd3f5f243047debc1a194b6b90b7ac4d044362',
                 'g_cod1_vm_profile53.h':'058842cb354180e25aa233ee0bd44026ebe94d11ed41fab176a3ff3f6e7ff639'}.items():
    assert seal(host/f)['sha256']==digest

# At each tick these intervals are disjoint by the native stage switch.
# A slow exclusive Session sample belongs inside VM_EXCLUSIVE, which includes
# its wrapper. Never charge the whole surrounding call to one script task.
limit=hz//125
def starts(lines,initial):
    origin=[]
    for line in lines:
        if line.startswith('[R212] NAMESPACE_START_ORIGIN_QUERY '):
            q=numbers(line)
            assert q['index']==len(origin)+1 and q['namespace']==q['runtime']==1
            if len(origin)%2:
                assert 'name=training_gear_practicejump ordinal=1 ' in line
            else:
                assert 'name=training_guy_practicejump ordinal=892 ' in line
            origin.append(q['now'])
    tower={}
    for i,line in enumerate(lines):
        if line.startswith('[Training tower] start '):
            r=numbers(line)
            t=r['host']
            assert r['requestTick']==t
            if 'model=training_gear_practicejump owner=239/1 ' in line:
                assert t not in tower
                tower[t]=i
            else:
                assert 'model=training_wire_practicejump owner=238/1 ' in line and tower[t]+1==i
    assert list(tower)[0]==initial==950 and origin==[t-initial for t in tower for _ in range(2)]
    assert sum(l.startswith('[Training tower] start ')for l in lines)==len(origin)
    return {t:i for t,i in tower.items() if t!=initial}

def inspect(n,p,log):
    e=read(p/'ENTRY.json')
    if n!='cadence':
        assert previous(658,n+'/ENTRY.json')==e
    assert seal(p/'full46.json')==e['private_hashes']['full46.json']
    z=read(p/'full46.json')
    assert seal(log)==e['private_hashes']['console.log'] and seal(log)['sha256']==z['interval'] and z['hz']==hz
    lines=log.read_bytes().decode('latin1').splitlines()
    tower=starts(lines,950)
    states={r['tick']:r for r in z['A43']['rows']}
    exclusive={}
    for l in lines:
        if not l.startswith('[OPT_VM53] lane=exclusive '):continue
        row=numbers(l)
        assert row['result']==row['epoch']==1 and row['hz']==hz and row['clock_failures']==0
        t=row['now']
        assert row['gen']==states[t]['generation']
        assert row['source']<=row['dispatch']<=row['total']
        if row['total']>=limit:
            assert t not in exclusive
            exclusive[t]=row
    records=z['records']['vm_exclusive']
    assert all(not g['failed'] and not g['paused'] and g['ticks']==g['calls'] and (g['last']-g['first'])==50*(g['calls']-1) for g in records)
    large=[g for g in records if g['max_tick_ticks']>=limit]
    assert len(large)==len(exclusive)
    peaks={}
    for g in large:
        t,=[k for k in exclusive if g['first']<=k<=g['last']]
        row=exclusive[t]
        m=g['max_tick_ticks']
        assert row['total']<=m==g['max_call_ticks']
        # If a second tick had the maximum there would be too little
        # remaining time for this one independent Session sample.
        assert g['sum_ticks']-m<row['total']
        r=dict(group=[g['first'],g['last']],outer=m,phase=row['total'],source=row['source'],
               calls=row['source_calls'],budget=row['budget_spent'],paired_start=t in tower)
        if n=='cadence':
            span=range(g['first'],g['last']+1,50)
            room={u:ticks[u]-states[u]['early']['source_ticks']for u in span}
            assert [u for u in span if room[u]>=m]==[t]
            r.update(available_after_early_source=room,game=ticks[t],early_source=states[t]['early']['source_ticks'])
        peaks[t]=r
    for t,i in tower.items():
        line=lines[i+2]
        row=numbers(line)
        assert row['now']==t and row['gen']==states[t]['generation']
        if t in peaks:
            assert line.startswith('[OPT_VM53] lane=exclusive ') and row==exclusive[t]
        else:
            assert n=='baseline' and t==84700 and line.startswith('[OPT_VM53] lane=current ')
            assert row['total']==states[t]['early']['phase_ticks']==254405 and row['source']==252963
    assert exclusive.keys()==peaks.keys()
    return dict(interval=z['interval'],number_of_vm_samples=sum(l.startswith('[OPT_VM53] lane=exclusive ')for l in lines),
        after_initial=list(tower),hot_exclusive=peaks,coincide=len(tower.keys()&peaks.keys()),
        starts_without_exclusive=sorted(tower.keys()-peaks.keys()),exclusive_without_start=sorted(peaks.keys()-tower.keys()))

runs={n:inspect(n,*args)for n,args in samples.items()}
assert [r['coincide'] for r in runs.values()]==[8,8,9]
assert [r['starts_without_exclusive'] for r in runs.values()]==[[],[84700],[]]
assert [r['exclusive_without_start'] for r in runs.values()]==[[],[],[72350]]
report=dict(hz=hz,bin_ms=2000,bins=bins,cutoff=limit,profiles=runs,
    scope='Exclusive Session samples include all dispatched tasks. Same tick and adjacent logs do not establish which task issued a request or its cost.')
write(w/'HOT.json',report)
print('coincidences',[(n,r['coincide'])for n,r in runs.items()])
print('98300',runs['cadence']['hot_exclusive'][98300])
print('max GAME',bins[49]['peak'])
