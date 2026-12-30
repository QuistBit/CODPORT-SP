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
work=root/'iteration-0661'
which=sys.argv[2]
assert which in ('candidate',) and __debug__
w=work/which
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
session=w/'session'
assert pair['side']==which and trial=='e0663-ordinary-'+which
assert pair['experiment']=='E0663'
manifest=read(rdir.with_name(trial+'-build-manifest.json'))
assert manifest['variant_src_tree']==pair['candidate'] and manifest['source_head']==pair['parent']
assert manifest['recipe']==pin(lf(w/'PAIR.json'))
assert pair['candidate']==read(work/'GAME.json')['src_tree']
assert pair['artifacts']['qagamex86.dll']==read(work/'GAME.json')['dll']
for name,h in previous(335,'NATURAL_TRAINING_RECEIPT.json')['arms']['e0330-full-route']['raw_modules'].items():
    if name!='qagamex86.dll':assert h==pair['artifacts'][name]
report=r=read(rdir/'report.json')
snap=[json.loads(line) for line in (session/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed'
assert r['status']=='executed' and r['experiment']==pair['experiment'] and r['source_head']==pair['parent']
assert r['production_src_tree']=='9d66bea94e061e91efea75827a624a7f76b5706e'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='training'
assert r['command'][-2:]==['+spmap','training'] and r['command'].count('+spmap')==1
assert r['settings']['s_e0331Pcm']=='1'
assert r['settings']['ui_e0337ClickPregame']=='1' and r['settings']['sv_fps']=='20'
assert r['termination_reason'] is None and r['process_outcome']=='natural_clean_exit'
assert r['process']['owned_child_reaped'] and not r['process']['terminated'] and r['process']['exit_code']==0
assert r['owner']==snap[0]['owner'] and r['owner']['pid']>0
assert Path(r['owner']['image']).resolve()==(rdir/'runtime/WolfSP.exe').resolve()
assert len(snap)>=4 and pair['parent']=='5219a9106bc75feee7bd23c6887a3732bbeb7c91'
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
assert sequence[6:-2]==['course_running','course_end','course_tail','after_first','range_start','range_running','range_end','range_tail','final_sample']
assert log[6]['pid']>0 and log[7]['exit_code']==0 and log[7]['output']==retained['course.log']
assert log[8]['tokens']==log[13]['tokens']==[]
assert log[5]['argv'][-3:]==[trial,'route','--use']
assert log[10]['argv'][-1]==trial and log[10]['source']==digest(w/'controls/advance_range.py')
assert log[11]['pid']>0 and log[12]['exit_code']==0 and log[12]['output']==retained['range.log']
assert log[9]['pose']['weapon']==log[14]['pose']['weapon']==36
progress=read(session/'progress-28.json')
for q in session.glob('progress-*.json'):
    p=read(q)
    assert p['parent']==pair['parent'] and p['active']==pair['candidate']
    assert p['pid']==r['owner']['pid'] and p['created']==r['owner']['creation_filetime']
    assert p['gate']==retained['gate.log'] and p['partial'] and p['exit_pending']
    assert p['timeline']==pin((session/'startup.jsonl').read_bytes()[:p['timeline']['bytes']])
for point in [read(p)for p in session.glob('progress-*.json')]+[x for x in log if 'prefix'in x]:
    h=point['prefix']
    assert pin(console.read_bytes()[:h['bytes']])==h
assert progress['prefix']['bytes']<log[8]['prefix']['bytes']
track=runpy.run_path(str(source/'route.py'))['route'](rows,actions)
assert track['final']['seq']==log[14]['pose']['seq']
control=previous(660,'candidate/ENTRY.json')
assert control['origin']==950 and control['sv_fps']==20 and control['failure']['tick']==199950
assert control['course_completed'] and control['updates']==28 and control['failure']['phase']==6
assert control['src']==r['production_src_tree'] and control['subject']!=pair['artifacts']['qagamex86.dll']
assert not matches(r'^\[Foley private\] GscTestTurretActorInvoke typed host refused')
assert not matches(r'^\[R227\] sound completion failed:')
assert not matches(r'^.*generic core line=499')
events=[dict(line=i,owner=int(m[1]),tick=int(m[2]),method=int(m[3]),start=int(m[4]),duration=int(m[5]),fit=int(m[6]),traces=int(m[7]))
    for i,m in matches(r'^\[417 prone\] owner=(\d+) tick=(\d+) method=(\d+) start=(-?\d+) duration=(-?\d+) fit=(\d+) terrain=\S+ traces=(\d+)')]
actors=[141,220,221,222,223,224,225]
assert len(events)==len(matches(r'^\[417 prone\]'))==129
assert {m:sum(v['method']==m for v in events) for m in (3,4,5,9)}=={3:21,4:28,5:52,9:28}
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
    assert {m:sum(v['method']==m for v in data)for m in (3,4,5,9)}=={3:3,4:4,5:5,9:4}
    calls=[v for v in data if v['method']==9]
    assert len(calls)==4 and all(v['fit']==1 and v['traces']==0 for v in calls)
    ticks=[v['tick']for v in calls]
    assert ticks==progress['updates'][str(slot)] and all(t%50==0 for t in ticks)
    assert [v['duration']for v in calls]==[1000,1000,0,-1000]
    assert [v['start']for v in calls]==[ticks[0]]*3+[ticks[3]]
    assert ticks[1]-ticks[0]==700 and ticks[2]-ticks[0]==2350 and ticks[2]<ticks[3]<moved[slot]['tick']
    initial=[v for v in data if v['tick']==ticks[0]]
    assert [v['method']for v in initial]==[3,4,9] and initial[1]['traces']==7
    assert initial[1]['fit']==1 and initial[1]['duration']==1000
    details.append(dict(owner=slot,first_commands=initial,updates=calls,arrival24=moved[slot]))
assert not matches(r'^\[native frame\].*failed') and not matches(r'^\[GSC R77\] frame failed:')
release,binding=one(r'^\[course\] original actor retired entity=(\d+)/(\d+) tick=(\d+) transaction=(\d+)$')
slot,gen,tick,tx=map(int,binding.groups())
assert tx>0 and tick%50==0
retired=[dict(line=i,slot=int(m[1]),gen=int(m[2]),tick=int(m[3]),goal=int(m[4]),motion=int(m[5]))
   for i,m in matches(r'^\[actor retired\] owner=(\d+)/(\d+) tick=(\d+) goal=(\d+) motion=(\d+)')if int(m[3])==tick]
assert {v['slot']for v in retired}==set(actors)|{199,233}
assert len(retired)==9 and all(v['line']<release for v in retired)
for v in retired:
    if v['slot']in actors:assert v['gen']==1 and v['motion']==v['goal']==24
    if v['slot']==199:assert v['gen']==228 and v['motion']==v['goal']==3
priorFoley,=[q for q in control['retired']if q['slot']==199]
foley,=[v for v in retired if (v['slot'],v['gen'])==(slot,gen)]
assert slot==priorFoley['slot'] and gen==priorFoley['gen']
got,_=one(r'^z:\s+got1carbine\s*$')
moody,m=one(r'^\[voice start\] owner=174 tick=(\d+) seq=(\d+) alias=training_moody_carbine09')
assert int(m[1])==tick
a,b=track['pickups']
assert a['press']<a['selected_line']<min(v['line']for v in retired)<=max(v['line']for v in retired)<got<moody<release<b['press']
assert a['script_line']==got and a['before']['tick']<=tick<=a['confirmed']['tick']
assert release<b['script_line']<track['rounds'][0]['press']<track['final']['line']<shutdown
assert log[9]['pose']['seq']<b['before']['seq']
success,m=one(r'^z:\s+got2carbine\s*$')
assert success==b['script_line']
result=(session/'range.log').read_text('utf-8-sig')
assert result.splitlines()[-1]==f"CARBINE RANGE PASSED after {len(track['rounds'])} confirmed rounds"
shots=[tuple(map(int,m.groups()))for m in re.finditer(r'^SHOT seq=(\d+) time=(\d+) clip=(\d+)$',result,re.M)]
assert shots==[(z['confirmed'],z['tick'],z['after'])for z in track['rounds']]
assert len(re.findall(r'^RELOAD ',result,re.M))==len(track['reloads'])
voices=[dict(line=i,slot=int(m[1]),tick=int(m[2]),seq=int(m[3]),alias=m[4])for i,m in matches(r'^\[voice start\] owner=(\d+) tick=(\d+) seq=(\d+) alias=(training_elder[12])')]
assert [v['alias']for v in control['voices']]==['training_elder1','training_elder2']
assert [v['alias']for v in voices]==['training_elder1'] and voices[0]['slot']==223
assert voices[0]['tick']==47650 and voices[0]['line']<min(v['updates'][0]['line'] for v in details)
save_refusal=matches(r'^CoD1 save refused: GSC VM/Session state is not serialized')
tags=matches(r'^\[379 source tag\] .* tag=TAG_EYE ')
ego=matches(r'^\[398 aim position\].*six_effects=1')
assert not ego
assert len(matches(r'^\[E0330 ROUTE\] sample seq='))==sum(f.read_bytes()==b'P000\n' for f in actions)
facts=dict(experiment=pair['experiment'],arm=which,subject=pair['artifacts']['qagamex86.dll'],
    src=pair['candidate'],origin=starts[0][1],ui_click_line=buttons[0],shutdown_line=shutdown,checks=checks,
    timing_scope='owned process only, not a paired game time comparison',process=r['process'],loaded_samples=seen,artifacts=retained,
    inputs=inputs,sv_fps=20,controls=len(actions),control_sequence=pin(b''.join(p.read_bytes()for p in actions)),
    route=track,course_driver_exit=log[7]['exit_code'],gate_completed=True,course_completed=True,
    whole_training=False,successful_update_observed=True,updates=28,owners=details,
    source_tag_eye=len(tags),reports_398=len(ego),reports_397=len(matches(r'^\[397 ')),save_refusals=len(save_refusal),voices=voices,
    voice_sequence_equal=False,control_voices=control['voices'],
    reports_417=len(events),events_sha256=pin(json.dumps(events,sort_keys=True).encode()),
    partial_progress=progress['prefix'],wall_performance_accepted=False,
    leaf_ordinals_in_live_log=False,previous_tree_clock_in_live_log=False,revision_recorded_in_live_log=False,
    retired=retired,first_carbine=dict(press=a['press'],script_line=got,moody_line=moody),
    instructor=dict(lease=[slot,gen],transaction=tx,tick=tick,line=release,first=foley),
    second_carbine=dict(press=b['press'],script_line=success),range_passed=True,range_driver_exit=log[12]['exit_code'],
    control_failure=control['failure'],failure=None)
put(w/'ENTRY.json',facts)
print('GAME',len(actions),'orders,',len(events),'417 reports,',facts['updates'],'updates,',len(details),'owners,',track['course_complete'],len(retired),'retired')
print('tick',tick,'transaction',tx,'rounds',len(shots),'final',track['phases'][-1],'driver exit',log[12]['exit_code'],'process exit',r['process']['exit_code'],'evidence',retained['console.log'])
