"""Verify one owned Training run and its actual map boundary against its pinned inputs."""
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
work=root/'iteration-0664'
which=sys.argv[2]
assert which in ('candidate',) and __debug__
w=work/which
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
session=w/'session'
assert pair['side']==which and trial=='e0666-ordinary-'+which
assert pair['experiment']=='E0666'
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
assert r['production_src_tree']=='5ce825f4a3a0d8ca2055551ee51560e830866e92'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='training'
assert r['command'][-2:]==['+spmap','training'] and r['command'].count('+spmap')==1
assert r['settings']['s_e0331Pcm']=='1'
assert r['settings']['ui_e0337ClickPregame']=='1' and r['settings']['sv_fps']=='20'
assert r['termination_reason'] is None and r['process_outcome']=='natural_clean_exit'
assert r['process']['owned_child_reaped'] and not r['process']['terminated'] and r['process']['exit_code']==0
assert r['owner']==snap[0]['owner'] and r['owner']['pid']>0
assert Path(r['owner']['image']).resolve()==(rdir/'runtime/WolfSP.exe').resolve()
assert len(snap)>=4 and pair['parent']=='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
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
budget=5400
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


retained={f.name:digest(f) for f in [console,rdir/'report.json',*session.iterdir()] if f.is_file()}
retained.update({q.relative_to(session).as_posix():digest(q)for q in session.rglob('*') if q.is_file()and q.parent!=session})
assert not retained['run.err']['bytes']
assert maps and maps==['training','us_intro','pathfinder'][:len(maps)] and starts[0][1]==950 and buttons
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
actions=sorted([*steps.glob('*'),*(session/'training-queue').glob('*')],key=lambda p:p.name)
assert len(actions)==1359
assert sequence[6:15]==['course_running','course_end','course_tail','after_first','range_start','range_running','range_end','range_tail','final_sample']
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
console_bytes=console.read_bytes()
for point in [read(p)for p in session.glob('progress-*.json')]+[x for x in log if 'prefix'in x]:
    h=point['prefix']
    assert pin(console_bytes[:h['bytes']])==h
assert progress['prefix']['bytes']<log[8]['prefix']['bytes']

all_actions=actions
all_rows=rows
last_action=log[14]['pose']['seq']
actions=all_actions[:last_action]
assert len(actions)==last_action
boundary=log[14]['prefix']
assert pin(console_bytes[:boundary['bytes']])==boundary
rows=console_bytes[:boundary['bytes']].decode('cp1252','replace').splitlines()
assert [l for l in rows if l.startswith('Server: ')]==['Server: training']
assert not matches(r'^(?:ERROR:|\[GSC R77\] start failed:|\[E0330 ROUTE\] refused)')
assert len(matches(r'^\[E0337 UI\] stock pregame click start=1 pause=0 catcher=0'))==1
track=runpy.run_path(str(source/'route.py'))['route'](rows,actions)
assert track['final']['seq']==log[14]['pose']['seq']

control=previous(661,'candidate/ENTRY.json')
assert control['origin']==950 and control['sv_fps']==20 and control['course_completed'] and control['range_passed']
assert control['src']==r['production_src_tree'] and control['subject']!=pair['artifacts']['qagamex86.dll']
assert read(w/'PAIR.json')['controls']['source']=='e0663-ordinary-candidate'

assert not matches(r'^\[Foley private\] GscTestTurretActorInvoke typed host refused')
assert not matches(r'^\[R227\] sound completion failed:')
assert not matches(r'^.*generic core line=499')
events=[dict(line=i,owner=int(m[1]),tick=int(m[2]),method=int(m[3]),start=int(m[4]),duration=int(m[5]),fit=int(m[6]),traces=int(m[7]))
    for i,m in matches(r'^\[417 prone\] owner=(\d+) tick=(\d+) method=(\d+) start=(-?\d+) duration=(-?\d+) fit=(\d+) terrain=\S+ traces=(\d+)')]
actors=[141,220,221,222,223,224,225]
assert len(events)==len(matches(r'^\[417 prone\]'))==130
assert {m:sum(v['method']==m for v in events) for m in (3,4,5,9)}=={3:21,4:28,5:53,9:28}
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
assert a['press']<a['selected_line']<got<moody<min(v['line']for v in retired)<=max(v['line']for v in retired)<release<b['press']
rig=[i for i,m in matches(r'^\[tower rig pose\] tick='+str(tick)+r' owner=')if moody<i<release]
assert len(rig)==2 and max(v['line']for v in retired)<min(rig)
assert [v['slot']for v in retired]==[141,199,220,221,222,223,224,225,233]
assert tx==2 and foley['gen']==228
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
assert [v['alias']for v in control['voices']]==['training_elder1']
assert [v['alias']for v in voices]==['training_elder1'] and voices[0]['slot']==223
assert voices[0]['tick']==47450 and voices[0]['line']<min(v['updates'][0]['line'] for v in details)
save_refusal=matches(r'^CoD1 save refused: GSC VM/Session state is not serialized')
tags=matches(r'^\[379 source tag\] .* tag=TAG_EYE ')
ego=matches(r'^\[398 aim position\].*six_effects=1')
assert not ego
assert len(matches(r'^\[E0330 ROUTE\] sample seq='))==sum(f.read_bytes()==b'P000\n' for f in actions)



assert sequence[-5:]==['boundary','handover','handover_end','quit_requested','quit_posted']
assert log[-5]['reason']=='transition' and log[-5]['steps']==log[-4]['end_input']==log[-3]['end_input']==len(all_actions)
stages=[]
orders=[]
last=last_action
for pos in range(15,len(log)-5):
    q=log[pos]
    e=q['event']
    if e=='step_start':
        launch,end=log[pos+1:pos+3]
        desc=q['label']
        assert launch['event']=='step_running' and launch['pid']>0 and end['event']=='step_end'
        assert launch['label']==end['label']==desc and end['output']==retained[desc+'.log']
        assert q['steps']==last and end['steps']>last
        assert q['argv'][5]==trial and q['argv'][4] in pair['controls']['generated']
        assert q['source']==digest(w/'controls'/q['argv'][4])
        last=end['steps']
        stages.append([desc,end['exit_code'],q['steps'],last])
    elif e=='continuation':
        v=log[pos-1]
        assert v['event']=='observing' and v['steps']==last and v['order']==q['order']
        name='continuations/order-%03d.json'%q['order']
        order=read(session/name)
        assert q['request']==retained[name]
        assert order['trial']==trial and order['parent']==pair['parent']
        assert order['seq']==last and q['then']==order['then'] and order['order']==q['order']
        orders.append(dict(order=q['order'],then=q['then'],seq=last,inputs=order['actions'],pin=q['request']))
    else:assert e in ('step_running','step_end','observing')
assert last==len(all_actions)==1359
assert [v['order']for v in orders]==[9,11,15,18,21]
assert len(stages)==20 and [(k,c)for k,c,_,_ in stages if c]==[('auto-008-charge',1),('auto-020-exit',1),('auto-025-exit',1)]
assert b'Objective 9 did not reach state 3' in (session/'auto-008-charge.log').read_bytes()
assert b'Movement stopped toward' in (session/'auto-020-exit.log').read_bytes()
assert b'Missing ordinary input snapshot 1359' in (session/'auto-025-exit.log').read_bytes()

assert pin(lf(source/'route.py'))==pin(prev(661,'route.py'))
assert retained['console.log']==dict(bytes=12758660,sha256='3c6e6a17e27247db89f3f71ad369b78cf36361b9ae09c951835e4eb6a48cb868')
op=read(work/'recovery/training/result.json')
assert op['stage_log_complete'] is True and op['stage_errors']==[] and op['status']=='completed'
assert op['stage_event']=='quit_posted' and op['exit_code']==0 and len(op['stage_results'])==23
assert op['stage_log']['records']==len(log)
assert all(op['stage_log'][key]==val for key,val in retained['startup.jsonl'].items())
for row in op['stage_results']:
    assert retained[row['stage']+'.log']==row['output']
assert [(q['stage'],q['exit_code'])for q in op['stage_results'][3:]]==[(v[0],v[1])for v in stages]
def stream(name):
    stream=[json.loads(line) for line in (session/name).read_bytes().splitlines()]
    assert all(f['when_utc_ns']<g['when_utc_ns']for f,g in zip(stream,stream[1:]))
    assert stream[0]['pid']==log[0]['pid'] and stream[0]['creation']==log[0]['creation']
    assert log[-4]['when_utc_ns']<stream[0]['when_utc_ns']<stream[-1]['when_utc_ns']<log[-3]['when_utc_ns']
    assert stream[-1]['code']==0
    for point in stream:
        if 'prefix'in point:
            h=point['prefix']
            assert pin(console_bytes[:h['bytes']])==h
    return stream
ui=stream('victory-ui.jsonl')
queue=stream('queue-close.jsonl')
assert ui[0]['script']==digest(work/'victory_ui.py') and queue[0]['script']==digest(work/'close_queue.py')
assert [v['event']for v in ui]==['verified','request','posted','posted','request','posted','posted','returned']
assert [(v['key'],v['msg'])for v in ui if v['event']=='posted']==[('TAB',256),('TAB',257),('ENTER',256),('ENTER',257)]
menu_prefix=console_bytes[:ui[4]['prefix']['bytes']]
assert b'ORIGINAL_VICTORY_SCREEN_REQUESTED' in menu_prefix and b'ORIGINAL_NEXT_MAP_QUEUED' not in menu_prefix
assert b'ORIGINAL_NEXT_MAP_QUEUED us_intro' in console_bytes[:ui[-1]['prefix']['bytes']]
assert ui[-1]['when_utc_ns']<queue[0]['when_utc_ns']
assert queue[0]['last_seen']==132
assert [v['event']for v in queue]==['handover_replay','disable_old_step','retained','disable_old_step','retained','closed']
for j,idx in [(1,1),(3,144)]:
    p=all_actions[idx-1]
    assert p.name==queue[j]['name']==queue[j+1]['name']==f'step{idx:04d}.bin'
    assert queue[j]['command']==queue[j+1]['command']==digest(p)
    assert p.parent==session/'training-queue' and not (steps/p.name).exists()
assert all(b'EXIT 0'in (session/k).read_bytes().replace(b'\0',b'')for k in ['menu-request-1.log','queue-close.log'])
assert len(maps)==3 and len(buttons)==3 and len(starts)==2
assert not any('frame failed:'in l or 'sound completion failed:' in l or 'finale frame refused' in l for l in all_rows)
mr=[i for i,l in enumerate(all_rows)if l.startswith('Server: ')]
train,brief,land=all_rows[:mr[1]],all_rows[mr[1]:mr[2]],all_rows[mr[2]:]
assert not any(l.startswith(('[E0330 ROUTE]','[E0334 STANCE] request'))for l in land)
def consume(section,last):
    truth={}
    for i,p in enumerate(all_actions,1):
        assert p.name==f'step{i:04d}.bin'
        m=re.fullmatch(rb'([PCNTWYHULRDFBASJVXQMlrud])(\d{3})\n',p.read_bytes())
        assert m
        action,dt=m[1].decode(),int(m[2])*10
        assert (dt==0 if action in 'PCNTWYH' else 20<=dt<=3000)
        truth[i]=action,dt
    prev_seq=0
    pending=None
    counters={}
    for i,line in enumerate(section,1):
        if line.startswith('[E0334 STANCE] request') or line.startswith('[E0330 ROUTE]'):
            m=re.match(r'^\[(?:E0334 STANCE|E0330 ROUTE)\] (request|sample|press|release) seq=(\d+) time=(\d+) ',line)
            assert m,line[:80]
            how,key,ts=m[1],int(m[2]),int(m[3])
            assert key==prev_seq+1
            action,duration=truth[key]
            if how=='release':
                assert pending and pending[0]==key and duration and ts>=pending[1]+duration
                pending=None
            else:
                assert not pending
                if how=='press':
                    assert duration and f'button={action} duration={duration}' in line
                    pending=key,ts
                    continue
                if how=='request':
                    assert action in 'CNTWYH' and f'button={action}'in line and not duration
                else:assert action=='P' and not duration
            prev_seq+=1
            counters[action]=counters.get(action,0)+1
    assert prev_seq==last and not pending
    return counters
accepted=consume(train,1358)
assert all_actions[1358].read_bytes()==b'P000\n'
stale=consume(brief,143)
assert sum(stale.values())==143 and sum(accepted.values())==1358

assert console_bytes.rfind(b'[E0330 ROUTE] sample seq=143 ')>queue[-1]['prefix']['bytes']
assert console_bytes.rfind(b'[E0330 ROUTE]')==console_bytes.rfind(b'[E0330 ROUTE] sample seq=143 ')
assert console_bytes.rfind(b'[E0334 STANCE] request')<queue[0]['prefix']['bytes']
assert '...releasing DC: failed' in land
assert '[GSC R78] prepared initial fog projection maps/pathfinder.gsc calls=1 sourceBytes=62752 (mission GSC is not executed)' in land
assert not any(l.startswith(('[GSC R77] prepared maps/pathfinder.gsc','[GSC R77] started at game time'))for l in land)
assert not any('ORIGINAL_NEXT_MAP_QUEUED' in l for l in brief+land)
assert [l for l in brief if l.startswith('[Campaign] CHANGELEVEL_')]==['[Campaign] CHANGELEVEL_FADE target=pathfinder tick=801800 deadline=802800','[Campaign] CHANGELEVEL_QUEUED target=pathfinder tick=802850']


review=read(source/'REVIEW_INPUTS.json')
for name,v in review.items():
    assert pin(lf(source/name))=={k:v[k]for k in ('bytes','sha256')}
m91=runpy.run_path(str(source/'motion-m91/progress.py'))['scan'](all_rows)
assert m91['status']=='us_intro' and m91['done']==11 and m91['last_seq']==1358 and m91['gate']==4
assert set(m91['completed'])==set(range(1,12))
assert set(m91['ready'])==set(m91['slots'])=={6,7,8}
assert m91['completed'][11][1]==681800
reader=runpy.run_path(str(source/'arms.py'))
old=runpy.run_path(str(source/'motion-m83/audit.py'))['analyse']
def denied(callback,lines,why):
    try:callback(lines)
    except ValueError as exc:
        assert str(exc)==why,(str(exc),why)
        return
    raise AssertionError('missing refusal '+why)
denied(old,all_rows,'continued input')
denied(old,train+[brief[0]],'pickup hint or selection')
denied(reader['suffix'],all_rows,'continued input')
# Only claim M83-derived item and charge results through the exact change of world.
suffix=reader['suffix'](train+[brief[0]])
assert all(suffix['done'][k]==m91['completed'][k][:3]for k in range(5,12))
assert suffix['done'][5][0]<=last_action<suffix['done'][6][0]
assert suffix['requests']=={658:'H',762:'Y',867:'H'}
assert suffix['items']==[[648,172,36,36,36],[827,155,12,12,12]]
assert suffix['charge']==[1169,1233,1235,504.57,5400,10100]
assert suffix['blast_until']==[[992,186,1,0],[1033,184,1,1],[1073,185,1,0]]
assert [len(suffix['attack_to_drop'][k])for k in (6,7,8,9)]==[6,6,4,5]
original=runpy.run_path(str(source/'motion-m92/boundary.py'))['progress'](all_rows)
assert original['status']=='stop' and original['reason']=='unconfirmed last sample'
first=reader['handover'](all_rows)
assert first['status']=='stop' and first['reason']=='sample outside Training window'
assert first['seq']==1358 and first['snap']==681800 and first['started_intro']==683700
assert all_rows[first['line']-1].startswith('[E0335 PLAYER] sample seq=1 snap=683850 ')
voice=runpy.run_path(str(source/'audio-a83/reply.py'))
delivery=voice['a74']['check'](all_rows,True)
after=voice['analyze'](all_rows)
assert delivery['briefing']==20 and delivery['completion_before_finish']==0 and not delivery['missing_game']
assert after['windows']['complete']['new_ordered']==19 and after['windows']['complete']['woken']==21
assert after['windows']['complete']['other']==[([174,563],'W')]
assert len([l for l in brief if l.startswith('[sound completion]') and l.endswith('woken=1')])==20
assert not any('skip' in l.lower() for l in brief if l.startswith('[Campaign]'))
print('Training',m91['done'],sum(accepted.values()),'commands read, next P not sampled',suffix['done'][11])
print('Earlier Training records re-read by us_intro',sum(stale.values()),'handover guard',first['reason'],'voices',delivery['briefing'])

facts=dict(experiment=pair['experiment'],arm=which,subject=pair['artifacts']['qagamex86.dll'],
    src=pair['candidate'],origin=starts[0][1],ui_click_line=buttons[0],shutdown_line=shutdown,checks=checks,
    timing_scope='owned process only, not a paired game time comparison',process=r['process'],loaded_samples=seen,artifacts=retained,
    inputs=inputs,sv_fps=20,controls=len(actions),control_sequence=pin(b''.join(p.read_bytes()for p in actions)),
    route=track,course_driver_exit=log[7]['exit_code'],gate_completed=True,course_completed=True,
    whole_training=True,clean_handover=False,scope="Training accepted through transition, replay on us_intro, fog only on Pathfinder",
    posted=len(all_actions),all_posted=pin(b''.join(p.read_bytes()for p in all_actions)),consumed=accepted,
    last_unanswered_sample=1359,stages=stages,orders=orders,training=m91,weapons=suffix,transfer=first,
    voice_delivery=delivery,late_voices=after,menu=dict(verified=ui[0]['menu'],keys=['TAB','ENTER']),
    replay=dict(count=sum(stale.values()),by_action=stale,removed_from_queue=[1,144],last=143,detected_at=132),
    maps=maps,server_starts=starts,ui_clicks=buttons,queue_pathfinder=802850,pathfinder_gsc=False,
    final_display_context_release_failed=True,checkpoint_log=retained['startup.jsonl'],successful_update_observed=True,updates=28,owners=details,
    source_tag_eye=len(tags),reports_398=len(ego),reports_397=len(matches(r'^\[397 ')),save_refusals=len(save_refusal),voices=voices,
    voice_sequence_equal=True,control_voices=control['voices'],
    reports_417=len(events),events_sha256=pin(json.dumps(events,sort_keys=True).encode()),
    partial_progress=progress['prefix'],wall_performance_accepted=False,
    leaf_ordinals_in_live_log=False,previous_tree_clock_in_live_log=False,revision_recorded_in_live_log=False,
    retired=retired,first_carbine=dict(press=a['press'],script_line=got,moody_line=moody),
    instructor=dict(lease=[slot,gen],transaction=tx,tick=tick,line=release,first=foley),
    second_carbine=dict(press=b['press'],script_line=success),range_passed=True,range_driver_exit=log[12]['exit_code'],
    control_failure=control['failure'],failure=None)
assert not (w/'ENTRY.json').exists()
put(w/'ENTRY.json',facts)
print('GAME',len(actions),'orders,',len(events),'417 reports,',facts['updates'],'updates,',len(details),'owners,',track['course_complete'],len(retired),'retired')
print('tick',tick,'transaction',tx,'rounds',len(shots),'final',track['phases'][-1],'driver exit',log[12]['exit_code'],'process exit',r['process']['exit_code'],'evidence',retained['console.log'])