"""Verify a single owned direct map observation against its pinned inputs."""
from pathlib import Path
import hashlib,json,sys,re,runpy
root=Path('build/native-game-runtime').resolve()
docs=Path('docs/optimization/native-game-runtime/evidence')
source=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def digest(p):return pin(p.read_bytes())
def lf(p):return p.read_bytes().replace(b'\r\n',b'\n')
def prev(n,name):
    f=docs/('iteration-%04d'%n)/name
    m=read(docs/('iteration-%04d'%n)/'MANIFEST.json')
    b=lf(f)
    assert pin(b)==m.get('files',m)[name],f
    return b
def previous(n,name):return json.loads(prev(n,name))
def put(p,d):p.write_bytes((json.dumps(d,indent=2,sort_keys=True)+'\n').encode())
work=root/'iteration-0660'
which=sys.argv[2]
assert which in ('observer',) and __debug__
w=work/which
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
session=w/'session'
assert pair['side']==which and trial=='e0662-weights-'+which
assert pair['experiment']=='E0662'
manifest=read(rdir.with_name(trial+'-build-manifest.json'))
assert manifest['variant_src_tree']==pair['candidate'] and manifest['source_head']==pair['parent']
assert manifest['recipe']==pin(lf(w/'PAIR.json'))
assert pair['ordinary']==read(work/'TRACE_GAME.json')['src_tree']
assert pair['candidate']=='af3e39f0b87ab0a43b425a0ad0ab1d1257f125c7'
assert pair['observer']==read(work/'OBSERVER.json')['source']
assert pair['observer']['sha256']=='074d6b847958eb448d13a7789a4ee72fcc3a3fe7c1bea90128910c45b9b85a46'
assert pair['artifacts']['qagamex86.dll']['sha256']=='569fe3cf2822aca9018d732215ea6633fe673c1ee18e02fbf5df77fcbc3ea081'
assert pair['artifacts']['qagamex86.dll']==read(work/'TRACE_GAME.json')['dll']
for name,h in previous(335,'NATURAL_TRAINING_RECEIPT.json')['arms']['e0330-full-route']['raw_modules'].items():
    if name!='qagamex86.dll':assert h==pair['artifacts'][name]
report=r=read(rdir/'report.json')
snap=[json.loads(line) for line in (session/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed'
assert r['status']=='executed' and r['experiment']==pair['experiment'] and r['source_head']==pair['parent']
assert r['production_src_tree']=='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='training'
assert r['command'][-2:]==['+spmap','training'] and r['command'].count('+spmap')==1
assert r['settings']['s_e0331Pcm']=='1'
assert r['settings']['ui_e0337ClickPregame']=='1' and r['settings']['sv_fps']=='20'
assert r['termination_reason'] is None and r['process_outcome']=='natural_clean_exit'
assert r['process']['owned_child_reaped'] and not r['process']['terminated'] and r['process']['exit_code']==0
assert r['owner']==snap[0]['owner'] and r['owner']['pid']>0
assert Path(r['owner']['image']).resolve()==(rdir/'runtime/WolfSP.exe').resolve()
assert len(snap)>=4 and pair['parent']=='21261380a0a5f9ffd073d6816bad47887ae8cafd'
checks={k:r[k] for k in ('original_assets_unchanged','original_runtime_unchanged','runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged')}
assert all(v is True for v in checks.values())
inputs={v['name']:{k:v[k] for k in ('bytes','sha256')} for v in r['runtime_inputs']}
assert inputs==pair['artifacts']
for name,h in inputs.items():
    assert digest(Path(pair['files'][name]))==digest(rdir/'runtime'/name)==h
assert all(r['settings'][k]==v for k,v in pair['settings'].items())
assert r['settings']['logfile']=='2'
assert len(r['original_archives'])==len(r['original_archives_after'])==16
assert r['original_archives']==r['original_archives_after']
assert 'g_cod1VmProfile' not in r['settings'] and 'g_cod1NativeAnimTree' not in r['settings']
assert read(session/'owner-results.json')==dict(supervisor=0,timeline=0,child=0,reaped=True,status='executed')
owner=read(session/'owner-launch.json')
end=read(session/'launcher-exit.json')
assert owner['trial']==trial and owner['parent']==r['source_head']
assert end['launcher']==owner['launcher'] and end['exit_code']==0 and end['ended']>=owner['started']
seen=[]
assert r['process']==snap[-1]['process'] and digest(rdir/'report.json')['sha256']==snap[-1]['report']['sha256']
items=snap[1:-1]
exts=[x for x in items if x['status']=='watchdog_extended']
record=r.get('watchdog_extensions',[])
assert len(exts)==len(record)
budget=1800
for x,y in zip(exts,record):
    assert x['owner']==r['owner'] and y['previous_deadline_seconds']==budget
    assert 0<y['elapsed_seconds']<budget and x['deadline_seconds']==y['deadline_seconds']>budget
    budget=y['deadline_seconds']
assert budget==r['deadline_seconds']
runs=[t for t in items if t['status']=='running']
assert len(runs)+len(exts)==len(items) and len(runs)>=2
assert all(a['elapsed_seconds']<b['elapsed_seconds'] for a,b in zip(runs,runs[1:]))
for n,item in enumerate(runs):
    assert item['status']=='running' and item['owner']==r['owner']
    modules={x['module']:x['sha256'] for x in item['loaded_modules']['modules']}
    present={k for k in modules if k in inputs}
    seen.append(sorted(present))
    for name in present:assert modules[name]==inputs[name]['sha256']
assert ['cgamex86.dll','qagamex86.dll','uix86.dll'] in seen and len(seen)>=2
assert all(set(a)<=set(pair['artifacts']) for a in seen)

console=rdir/'profile/main/console.log'
rows=console.read_bytes().decode('cp1252','replace').splitlines()
def matches(pat):return [(i,m) for i,l in enumerate(rows,1) if (m:=re.search(pat,l))]
def one(pat):
    answer=matches(pat)
    assert len(answer)==1,(pat,len(answer))
    return answer[0]
maps=[m[1] for i,m in matches(r'^Server: (\w+)')]
starts=[(i,int(m[1]))for i,m in matches(r'^\[GSC R77\] started at game time (\d+)ms')]
buttons=[i for i,m in matches(r'^\[E0337 UI\] stock pregame click start=1 pause=0 catcher=0')]
retained={f.name:digest(f) for f in [console,rdir/'report.json',*session.iterdir()]}
assert not retained['run.err']['bytes']
assert maps==['training'] and len(starts)==1 and starts[0][1]==950 and len(buttons)==1
assert not matches(r'^(?:ERROR:|\[GSC R77\] start failed:|\[E0330 ROUTE\] refused)')
shutdown,_=one(r'^----- Server Shutdown -----')
assert starts[0][0]<buttons[0]<shutdown
log=[json.loads(line)for line in (session/'startup.jsonl').read_text('ascii').splitlines()]
assert all(u['elapsed']<v['elapsed'] for u,v in zip(log,log[1:]))
sequence=[x['event']for x in log]
assert sequence[:6]==['launch','click','gate_start','gate_running','gate_end','course_start']
assert sequence[-2:]==['quit_requested','quit_posted']
assert log[0]['pid']==log[-1]['pid']==log[-2]['pid']==r['owner']['pid']
assert log[0]['creation']==r['owner']['creation_filetime'] and log[0]['trial']==trial
assert log[-2]['cls']=='Wolfenstein' and log[-2]['action']=='WM_CLOSE'
assert log[1]['prefix']==pin(console.read_bytes()[:log[1]['prefix']['bytes']])
assert log[2]['source']==digest(w/'controls/inputs.json') and log[3]['pid']>0
assert not log[4]['exit_code'] and log[4]['output']==retained['gate.log']
assert (session/'gate.log').read_bytes().splitlines()[-1]==b'Final snapshot objective states: [3, 3, 3, 4]'
assert log[5]['source']==digest(w/'controls/range_driver.py')
assert all(digest(w/'controls'/k)['sha256']==h for k,h in pair['controls']['generated'].items())
steps=console.parent/'e0330route'
actions=sorted(steps.glob('*'))
assert actions
for i,f in enumerate(actions,1):
    assert f.name==f'step{i:04d}.bin'
    assert re.fullmatch(rb'(?:P000|[ULRDFBASlrud][0-9]{3})\n',f.read_bytes())
for n in log:
    if n['event']=='neutral':
        assert actions[n['seq']-1].read_bytes()==b'P000\n'
        i,m=one(r'^\[E0330 ROUTE\] sample seq=%d time=\d+ snap=(\d+) '%n['seq'])
        assert int(m[1])==n['tick'] and i<shutdown
from collections import Counter
assert sequence[-3]=='course_end' and not log[-3]['exit_code']
assert set(sequence[6:-3])=={'arrival24','neutral'}
assert log[-3]['inputs']==len(actions)
assert all(f.read_bytes()==b'P000\n' for f in actions[log[5]['seq']:])
assert not matches(r'^(?:\[GSC R77\] frame failed:|\[native frame\] tick=\d+ failed|.*active prone owner/tree/ground refused)')
sample_lines=(session/'startup.log').read_bytes().splitlines()
assert [tuple(map(int,re.match(rb'^Sample\(seq=(\d+), tick=(\d+),',line).groups()))for line in sample_lines]==[(x['seq'],x['tick'])for x in log if x['event']=='neutral']
ob=read(work/'OBSERVER.json')
for name,h in ob['provider'].items():assert digest(work/'a63'/name)==h
trace,analysis=runpy.run_path(str(source/'trace_math.py'))['replay'](sys.argv[1],work/'a63/read.py',console.read_bytes())
assert trace['sha256']==retained['console.log']['sha256']
assert len(matches(r'^\[A63\] '))==28
assert not matches(r'^\[Foley private\] GscTestTurretActorInvoke typed host refused')
assert not matches(r'^\[R227\] sound completion failed:')
assert not matches(r'^.*generic core line=499')
events=[dict(line=i,owner=int(m[1]),tick=int(m[2]),method=int(m[3]),start=int(m[4]),duration=int(m[5]),fit=int(m[6]),traces=int(m[7]))
    for i,m in matches(r'^\[417 prone\] owner=(\d+) tick=(\d+) method=(\d+) start=(-?\d+) duration=(-?\d+) fit=(\d+) terrain=\S+ traces=(\d+)')]
actors=[141,220,221,222,223,224,225]
assert {v['owner']for v in events if v['method']==9}==set(actors)
moved={}
for i,m in matches(r'^\[(\w+) route\] .*?owner=(\d+)/(\d+) .*?tick=(\d+) moving=0 blocked=0 arrived=1 notified=24 '):
    slot,gen,tick=map(int,m.groups()[1:])
    if slot in actors and slot not in moved:
        assert gen==1
        moved[slot]=dict(line=i,name=m[1],tick=tick,generation=gen)
assert set(moved)==set(actors)
details=[]
for slot in actors:
    data=[e for e in events if e['owner']==slot]
    calls=[v for v in data if v['method']==9]
    assert len(calls)==4 and all(v['fit']==1 and v['traces']==0 for v in calls)
    ticks=[v['tick']for v in calls]
    assert ticks==[v['host']for v in trace['events'][slot]] and all(t%50==0 for t in ticks)
    assert [v['duration']for v in calls]==[1000,1000,0,-1000]
    assert [v['start']for v in calls]==[ticks[0]]*3+[ticks[3]]
    assert ticks[1]-ticks[0]==700 and ticks[2]-ticks[0]==2350 and ticks[2]<ticks[3]<moved[slot]['tick']
    initial=[v for v in data if v['tick']==ticks[0]]
    assert [v['method']for v in initial]==[3,4,9] and initial[1]['traces']==7
    assert initial[1]['fit']==1 and initial[1]['duration']==1000
    details.append(dict(owner=slot,first_commands=initial,updates=calls,arrival24=moved[slot]))

assert {str(k):a['tick'] for k,a in moved.items()}==log[-3]['arrival']
assert len(log[-3]['tail'])==2 and max(a['tick']for a in moved.values())+500<=log[-3]['tail'][0]<log[-3]['tail'][1]
assert [v['tick']for v in log if v['event']=='neutral'][-2:]==log[-3]['tail']
control=read(work/'candidate/ENTRY.json')
assert control['subject']==ob['ordinary_game'] and control['src']==pair['ordinary']
other=read(work/'candidate/PAIR.json')
assert other['settings']==pair['settings'] and other['observer_abi']==pair['observer_abi']
assert {k for k in pair['artifacts']if pair['artifacts'][k]!=other['artifacts'][k]}=={'qagamex86.dll'}
for name in pair['controls']['generated']:
    b=(w/'controls'/name).read_bytes()
    assert b.replace(trial.encode(),other['trial'].encode())==(work/'candidate/controls'/name).read_bytes()
def signature(table):
    return {str(a['owner']):[[q[k]for k in ('tick','start','duration','fit','traces')]for q in a['updates']]for a in table}
def offsets(table):
    return {str(a['owner']):[q['tick']-a['updates'][0]['tick']for q in a['updates']]for a in table}
all_updates=sorted([v for owner in actors for v in trace['events'][owner]],key=lambda t:t['seq'])
assert len(all_updates)==28
assert all(v['rev_after']==v['rev_before']+1 for v in all_updates)
def stats(updates):
    out=dict(previous=sum(v['previous']for v in updates),commands=len(updates),prior_delta_ms=dict(Counter(v['host']-v['tree']for v in updates)),
             pose_time_changed=sum(v['pose'][0]!=v['pose'][1]for v in updates),
             weight_targets=[list(v)for v in sorted(set(tuple(v['targets'])for v in updates))],
             leaves={})
    for n in sorted(set(n for v in updates for n in v['before'])):
        subset=[v for v in updates if n in v['before']]
        def compare(a,b,i,j):return sum(v[a][n][i:j]!=v[b][n][i:j]for v in subset)
        out['leaves'][n]=dict(requests=len(subset),set_anim_weight_change=compare('before','after_set',0,2),
             set_weight_change=compare('after_set','live',0,2),net_weight_change=compare('before','live',0,2),
             net_goal_change=compare('before','live',1,2),intermediate_only=sum(v['before'][n][:2]==v['live'][n][:2]!=v['after_set'][n][:2]for v in subset),
             phase_or_cycle_on_set=compare('before','after_set',2,4),phase_or_cycle_on_weight=compare('after_set','live',2,4),
             phase_or_cycle_net=compare('before','live',2,4),zero_phase_both=sum(not(v['before'][n][2]&0x7fffffff or v['live'][n][2]&0x7fffffff)for v in subset))
    return out
audit=stats(all_updates)
by_order=[stats([trace['events'][owner][i]for owner in actors])for i in range(4)]
compare=dict(same_ticks=signature(details)==signature(control['owners']),same_offsets=offsets(details)==offsets(control['owners']),
    same_arrivals={a['owner']:a['arrival24']['tick']for a in details}=={a['owner']:a['arrival24']['tick']for a in control['owners']})
facts=dict(experiment=pair['experiment'],arm=which,subject=pair['artifacts']['qagamex86.dll'],
    src=pair['candidate'],origin=starts[0][1],ui_click_line=buttons[0],shutdown_line=shutdown,checks=checks,
    process=r['process'],loaded_samples=seen,artifacts=retained,inputs=inputs,sv_fps=20,controls=len(actions),
    control_sequence=pin(b''.join(p.read_bytes()for p in actions)),gate_completed=True,neutral_tail=log[-3]['tail'],
    whole_training=False,successful_updates=28,owners=details,set_anim_calls=56,set_weight_calls=84,
    reports_417=len(events),events_sha256=pin(json.dumps(events,sort_keys=True).encode()),
    diagnostic_only=True,ordinary_comparison=compare,audit=audit,by_order=by_order,records=trace,analysis=analysis,
    scope='Successful calls and visible binary32 endpoints. A zero phase written over a zero is invisible. No client pose, wall performance or full course inference.')
put(w/'ENTRY.json',facts)
print('GAME',len(actions),'orders,',len(events),'417 reports,',len(details),'owners,',trace['previous'],trace['current'],compare)
print('weights and phase',audit,'process exit',r['process']['exit_code'],'evidence',retained['console.log'])
