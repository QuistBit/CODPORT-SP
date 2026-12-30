"""Verify a direct entry check locally without embedding user assets."""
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
    m=read(f.parent/'MANIFEST.json')
    b=lf(f)
    assert pin(b)==m.get('files',m)[f.name],f
    return b
def previous(n,name):return json.loads(prev(n,name))
def put(p,d):p.write_bytes((json.dumps(d,indent=2,sort_keys=True)+'\n').encode())
w=root/'iteration-0605'
origin=w
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0607' and trial=='e0607-ambient-loop'
game=w
approved=read(w/'BUILD_INPUTS.json')
assert pair['candidate']==approved['source']['after']['sha256']
assert approved['components']['plain']['run']==approved['components']['asan']['run']
before=previous(604,'ENTRY.json')
assert pair['previous']==before['source_set']==approved['source']['before']
assert before['failed'] is None and len(before['pathfinder']['ambience_refused'])==1
assert {k for k in pair['artifacts']if pair['artifacts'][k]!=before['runtime_inputs'][k]}>=set(['WolfSP.exe','cgamex86.dll'])
assert pair['artifacts']['qagamex86.dll']==before['runtime_inputs']['qagamex86.dll']
for f in ('inputs.py','observer.py','observe.cmd','live.py','LIVE_QUESTION.txt','PAIR.json','ABI_OBSERVER.txt','receipt.py'):
    assert lf(source/f).rstrip()==lf(w/f).rstrip(),f
r=read(rdir/'report.json')
snap=[json.loads(line) for line in (w/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed'
assert r['status']=='executed' and r['experiment']==pair['experiment'] and r['source_head']==pair['parent']
assert r['production_src_tree']=='3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='pathfinder'
assert r['command'][-2:]==['+spmap','pathfinder'] and r['command'].count('+spmap')==1
assert r['settings']['s_e0331Pcm']=='1' and pair['diagnostic_engine']
assert r['settings']['ui_e0337ClickPregame']=='1' and r['settings']['sv_fps']=='20'
assert r['termination_reason']=='owned supervisor request'
assert r['process']['owned_child_reaped'] and r['process']['terminated']
assert r['owner']==snap[0]['owner'] and r['owner']['pid']>0
assert Path(r['owner']['image']).resolve()==(rdir/'runtime/WolfSP.exe').resolve()
assert len(snap)>=4
checks={k:r[k] for k in ('original_assets_unchanged','original_runtime_unchanged','runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged')}
assert all(v is True for v in checks.values())
inputs={v['name']:{k:v[k] for k in ('bytes','sha256')} for v in r['runtime_inputs']}
assert inputs==pair['artifacts']
for name,h in inputs.items():
    assert digest(rdir/'runtime'/name)==h
    if name=='qagamex86.dll':assert h==approved['artifacts'][name]
    elif name=='WolfSP.exe':assert h==read(w/'ENGINE.json')['pcm']==digest(w/'pcm/bin/WolfSP.exe')
    else:assert digest(origin/'observer/bin'/name)==h
seen=[]
assert r['process']==snap[-1]['process'] and digest(rdir/'report.json')['sha256']==snap[-1]['report']['sha256']
items=snap[1:-1]
exts=[x for x in items if x['status']=='watchdog_extended']
record=r.get('watchdog_extensions',[])
assert len(exts)==len(record)
budget=900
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
assert ['cgamex86.dll','qagamex86.dll','uix86.dll'] in seen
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
retained={f.name:digest(f) for f in [console,rdir/'report.json',w/'plan.txt',w/'run.err']}
result=dict(experiment=pair['experiment'],parent=pair['parent'],source_set=approved['source']['after'],candidate_build=pair['game_iteration'],
    active_src=r['production_src_tree'],runtime_inputs=inputs,checks=checks,reaped=True,termination=r['termination_reason'],
    module_observations=seen,maps=maps,starts=starts,stock_buttons=buttons,
    watchdog_extensions=record,deadline_seconds=budget,private_hashes=retained,performance_measured=False,full_transition=False,natural_entry_before=previous(596,'ENTRY.json')['natural_entry'])
map_rows=[i for i,m in matches(r'^Server: (\w+)')]
def scope_rows(a,b,pattern):return [(i,m) for i,m in matches(pattern) if a<=i<b]
def scoped(a,b,pattern):
    found=scope_rows(a,b,pattern)
    assert len(found)==1,(pattern,len(found))
    return found[0]
import zipfile
expected=previous(336,'NATURAL_CAMPAIGN.json')['e0330-full-continuous']
assets=Path(sys.argv[1])
scripts={}
for arch in sorted(assets.glob("pak*.pk3"),reverse=True):
    with zipfile.ZipFile(arch) as pack:
        for path in pack.namelist():
            k=path.casefold()
            if k in expected['original_roots'] and k not in scripts:
                scripts[k]=pack.read(path)
    if len(scripts)==3:break
assert {k:pin(v)['sha256'] for k,v in scripts.items()}==expected['original_roots']
mission=scripts['maps/pathfinder.gsc'].splitlines()
assert b'thread objectives();' in mission[70] and b'thread plane_intro();' in mission[73]
assert b'objective_add(0, "active",' in mission[1211] and b'objective_current(0);' in mission[1212]
result['original_roots']=expected['original_roots']

def scenes(first):
    items=[]
    for i,m in matches(r'^\[E0595 SCENE\] (.*)'):
        assert i>first
        data={k:(list(map(float,v.split(','))) if k in ('pos','player') else int(v))for k,v in (w.split('=',1) for w in m[1].split())}
        assert data['n']==len(items)+1 and data['flight']<=data['vehicles']
        assert not items or items[-1]['snap']<data['snap']
        items.append(dict(line=i,**data))
    return items

first=map_rows[0]
def prefix(s):return scoped(first,len(rows)+1,r'^'+re.escape(s))[0]
def star(n):
    padding=[' '*9]*3
    return padding+[' '*(n-i-1)+'*'*(2*i+1) for i in list(range(n))+list(range(n-2,-1,-1))]+padding
pf_steps=[prefix(p) for p in ('[Campaign] map Actor providers selected with loaded damage table',
    '[GSC R76] program compiled before BSP allocation',
    '[Actor catalog] prepared=1','[GSC R77] prepared maps/pathfinder.gsc','[GSC R109] retained BSP runtime promoted in place',
    '[GSC R110] native constructors complete','[GSC R104] prepared startup awaits completed ClientBegin; no script executed',
    '[GSC R110] pre-player graph published receipt=1 nodes=1057 links=5655 BeginRefs=8; acquisition world consumed',
    'CL_InitCGame:', '[GSC R203] ACTOR_PREFIX_COMPLETE placed=1 returned=1 resources=7 hooks=99; controller/postinit/publication held')]
assert pf_steps==sorted(pf_steps),pf_steps
pos,late=scoped(first,len(rows)+1,r'^\[Campaign\] late owners=(\d+) dynamic=(\d+) links=(\d+) traces=(\d+) blocked=(\d+) tick=(\d+)')
prepared=prefix('[Campaign] prepared 288 ordinary BSP script fields')
returned=prefix('[Training startup] completed late path scan after 1 placed actors')
assert pf_steps[-2]<prepared<pos<returned<pf_steps[-1]
assert not matches(r'init rejected ActorControllerMapCapture|start failed: placed currentstate')
start_of_loader=pf_steps[-1]
sizes=[n for n in range(4,8) if rows[start_of_loader:start_of_loader+len(star(n))]==star(n)]
assert len(sizes)==1
starLast=start_of_loader+len(star(sizes[0]))
map_effect=prefix('level.script: pathfinder')
assert starLast<map_effect
ordinals=[int(m[1]) for i,m in scope_rows(first,len(rows)+1,r'\[377 locomotion resource\] ordinal=(\d+)')]
assert len(ordinals)==782 and ordinals==previous(592,'ENTRY.json')['resource_ordinals']
vehicle_prefix=prefix('CoD1 vehicle node catalog: 199 class3 nodes; ready')
with zipfile.ZipFile(assets/'pak4.pk3') as z:
    loader=z.read('maps/_load.gsc')
    assert z.read('maps/pathfinder.gsc')==scripts['maps/pathfinder.gsc']
assert pin(loader)['sha256']=='b80902856e2e266fc7eecb9b7f5edcf2a7e3f0ed1ec3d22def8f454157e2daff'
assert mission[2].strip()==b'maps\\_load::main();'
assert b'star (4 + randomint(4))' in loader.splitlines()[3] and b'level.script: ' in loader.splitlines()[59]
assert b'PATHFINDER_OBJ0' in mission[1211] and b'legbag.origin' in mission[1211]
assert b'wait (0.05);' in mission[2313] and b'"xmodel/c47"' in mission[2314]
assert b'getvehiclenode ("player plane","targetname")' in mission[2315]
assert b'plane attachPath(' in mission[2316] and b'plane startPath();' in mission[2318]
assert b'plane waittill ("reached_end_node");' in mission[2319]
assert b'plane delete();' in mission[2320]
assert previous(592,'BUILD_INPUTS.json')['catalog']['row']==1606
assert previous(591,'ENTRY.json')['effect']['vehicle_node_refused']
draw=origin/'observer/obj/inputs/src/cgame/cg_draw.c'
view=draw.read_text('utf-8-sig')
assert view.index('trap_R_RenderScene(',view.rindex('void CG_DrawActive('))<view.rindex('CG_Draw2D(')<view.rindex('CG_E0595Scene();')
assert 'cg_norender.integer' in view and 'SNAPFLAG_NOT_ACTIVE' in view
assert 'PATHFINDER_OBJ0' in view and '"xmodel/c47"' in view and 'CS_COD1_OBJECTIVES' in view
effects=dict(loader=pin(loader),ordered=pf_steps,vehicle_catalog=vehicle_prefix,ordinals=len(ordinals),late_owners_line=pos,
             owners_dynamic_links_traces_blocked_tick=list(map(int,late.groups())),
             loader_star_size=sizes[0],placed_return=returned,field_preparation=prepared,loader_first=start_of_loader+1,loader_last=starLast,level_script=map_effect,client_observer=digest(draw),
             pixels_read_back=False,complete_pathfinder=False,comparison_with_retail=False)
assert maps==['pathfinder'] and len(starts)==1 and len(buttons)==1
assert map_effect<starts[0][0]<buttons[0]
assert starts[0][1]==int(late.groups()[-1])
ss=scenes(buttons[0])
assert ss and all(len(row['player'])==3 for row in ss)
assert all(row['ui']==0 and row['fog']==1 and row['state']==4 and row['org']==row['key']==1 for row in ss)
assert not any(row['flight'] for row in ss)
assert b'waittillmatch ("scriptedanimdone", "detach player")' in mission[849]
assert b'level.player unlink();' in mission[856]
assert b'trigger waittill ("trigger");' in mission[1215]
before_elapsed=before['pathfinder']['last_client_delay']
new_delta=ss[-1]['snap']-starts[0][1]
assert before_elapsed>100000
events=[(i,int(m[1]),int(m[2]),int(m[3])) for i,m in matches(r'^\[GSC R86\] entity event entity=(\d+) generation=(\d+) name=trigger awakened=(\d+)$')]
assert [z[1:] for z in events[:2]]==[(283,1,1),(282,1,1)]
post_trigger=prefix('[Foley private] original scripted init returned slot=178 gen=1 ordinal=914 admitted=1 argc=4')
assert events[1][0]<post_trigger
assert not matches('frame failed: line 24:|init rejected ActorControllerMapCapture|start failed: placed currentstate')
assert not matches('entity target/targetname metadata is read-only|frame failed: line 2519:|weapon classname refused:|spawn native dispatch: R84')
fx=matches(r'^CoD1 SCRIPT_FX_R115: definition refused ')
save=matches(r'^CoD1 save refused: GSC VM/Session state is not serialized')
ambient=matches(r'^CoD1 ambience: sound engine refused opening track')
assert b'ai playloopsound ("Pissing_Guy");' in mission[1567]
assert b'waittill ("stop trigger")' in mission[1572]
assert list(map(int,late.groups()))==before['pathfinder']['owners_dynamic_links_traces_blocked_tick']
assert previous(602,'ENTRY.json')['failed']['script_line']==1568
assert mission[1551].find(b'gun_leave_behind')!=-1
feed=matches(r'^\[E0606 SAMPLE\] time=(\d+) owner=(\d+) gen=(\d+) state=(\d+) active=(\d+) audible=(\d+)$')
samples=[(i,*map(int,m.groups()))for i,m in feed]
assert len(samples)==len(matches(r'^\[E0606 SAMPLE\]'))
for f in ('src/game/q_shared.h','src/game/bg_cod1_link_move.h','src/game/bg_public.h'):
    assert digest(w/'candidate-src'/f)==read(w/'game-inputs.json')[f]
q=(w/'candidate-src/src/game/q_shared.h').read_bytes()
assert b'#define ENTITYNUM_NONE      ( MAX_GENTITIES - 1 )' in q and b'#define GENTITYNUM_BITS     10' in q
assert b'#define ENTITYNUM_WORLD     ( MAX_GENTITIES - 2 )' in q
assert b'enum { C1LINK_FREE=0, C1LINK_BOUND=1,' in (w/'candidate-src/src/game/bg_cod1_link_move.h').read_bytes()
assert b'#define PMF_IGNORE_INPUT    2048' in (w/'candidate-src/src/game/bg_public.h').read_bytes()
player=[dict(line=z['line'],snapshot=z['snap'],link=z['link'],ground=z['ground'],blocked=z['ignore'],mode=z['pm']) for n,z in enumerate(ss)
    if n==0 or any(z[k]!=ss[n-1][k]for k in ('ground','ignore','pm','link'))]
effects.update(first_client_delay=ss[0]['snap']-starts[0][1],last_client_delay=new_delta,previous_last_client_delay=before_elapsed,
    post_draw=ss,objective='PATHFINDER_OBJ0',snapshots=len(ss),triggers=events,fx_refusals=len(fx),save_refusals=len(save),
    ambience_refused=[a for a,_ in ambient],metadata_refusal_repeated=False,exact_assignment_traced_in_live_run=False,plane_present_in_snapshots=False,
    player_transitions=player,input_tested=False,post_trigger_return=post_trigger)
assert lf(source/'timeline.py').rstrip()==lf(w/'timeline.py').rstrip()
probe=runpy.run_path(str(w/'timeline.py'),run_name='verify')
assert probe['r']==rdir
watch=[json.loads(line) for line in (w/'startup.jsonl').read_text('ascii').splitlines()]
assert watch[0]==dict(pid=r['owner']['pid'],creation=r['owner']['creation_filetime'],trial=trial)
raw=console.read_bytes()
timeline={}
ticks=[]
for rec in watch[1:-1]:
    event=rec['event']
    assert event in probe['markers'] and event not in timeline
    offset=rec['offset']
    assert offset==raw.index(probe['markers'][event])
    stop=rec['length']
    assert offset<stop<=len(raw)
    assert rec['sha256']==pin(raw[:stop])['sha256']
    assert rec['lower_ns'] is None or rec['lower_ns']<rec['upper_ns']
    ticks.append(rec['upper_ns'])
    rel=rec['when_utc_ns']//10**6-(r['owner']['creation_filetime']//10000-11644473600000)
    assert -1000<=rel<=r['process']['wall_seconds']*1000+1000
    timeline[event]=dict(line=raw.count(b'\n',0,offset)+1,observed_ms=rel)
assert ticks==sorted(ticks)
assert sorted(set(probe['markers'])-set(timeline))==watch[-1]['pending']
def estimate(a,b):
    first,second=[next(row for row in watch[1:-1]if row['event']==k)for k in (a,b)]
    assert first['upper_ns']<=second['upper_ns']
    if first['lower_ns'] is None or second['lower_ns'] is None:return None
    return dict(minimum=max(0,(second['lower_ns']-first['upper_ns'])//10**6),maximum=(second['upper_ns']-first['lower_ns']+999999)//10**6)
retained['startup.jsonl']=digest(w/'startup.jsonl')
result['observations']=dict(first_visible=timeline,
    graph_interval_ms=estimate('fields','late'),game_cpu=False,
    scope='First sightings in the flushed local log at half-second intervals, including scheduling and output latency.')
assert timeline['fields']['line']==prepared and timeline['late']['line']==pos
assert timeline['main']['line']==starts[0][0] and timeline['button']['line']==buttons[0]
assert not (w/'run.err').read_bytes() and r['process']['exit_code']==1
assert not matches(r'^\[GSC R77\] (?:frame|start) failed:|^ERROR:|^----- Server Shutdown -----|lost its current owner')

assert len(fx)==14 and len(save)==3 and len(events)==2
after_ground=[z for z in ss if z['ground']==1022]
assert not any(z['link'] or z['ignore'] for z in after_ground)
altitudes=[z['player'][2] for z in ss]
assert max(altitudes)>2100 and min(altitudes)<-160
audio=one(r'^\[E0331 PCM\] software output active rate=22050 channels=2 bits=16 frames=16384$')[0]
assert not matches('^Initializing DirectSound')
stale=one(r'^\[Foley private\] current trigger_multiple thread slot=212 generation=1 stale rejected')[0]
vehicle=one(r'^\[vehicle path\] tick=12750 owner=543 event=reached_end_node woken=1 result=1')[0]
assert post_trigger<stale<vehicle<ss[-1]['line']
assert not matches(r'frame failed: line 1568:')
effects.update(first_ground=after_ground[0]['snap'],ground_samples=len(after_ground),
    last_ground=after_ground[-1]['snap'],start_z=altitudes[0],highest_z=max(altitudes),
    lowest_z=min(altitudes),vehicle_woken=vehicle,stale_rejected=stale)
loop=origin/'observer/obj/inputs/src/cgame/cg_cod1_loop_sound.inc'
assert digest(loop)==pair['overlay']['changes']['src/cgame/cg_cod1_loop_sound.inc']
code=loop.read_text('utf-8-sig')
assert code.count('[E0606 SAMPLE]')==1
marker=code.index('[E0606 SAMPLE]')
assert code.rindex('if(!trap_Cod1LoopStream(&r)',0,marker)<code.rindex('trap_SendClientCommand(wire)',0,marker)<marker
assert 'C1L_SAMPLE' in code[code.rindex('trap_SendClientCommand(wire)',0,marker):marker]
enum=(w/'candidate-src/src/game/bg_cod1_loop_receipt.h').read_bytes()
assert b'C1P_REJECTED=0,C1P_ACCEPTED=1,C1P_LOST=2,C1P_SUSPENDED=3,C1P_DEFERRED=4' in enum
assert pin(enum)==read(w/'game-inputs.json')['src/game/bg_cod1_loop_receipt.h']
assert pair['diagnostic_record']==digest(w/'ENGINE.json')
base=read(w/'ENGINE.json')
assert base['legacy_ring']==previous(604,'PCM.json')['rebuilt']
assert pair['artifacts']['WolfSP.exe']==base['pcm']
result.update(audio_device=False,diagnostic_output=audio,base_engine=base['engine'],
    accepted_by_game_not_measured=True,physical_audibility=False,measured_output=before['measured_output'])
assert [(z['snapshot'],z['link'],z['ground'],z['mode'],z['blocked'])for z in player]==[
    (2250,1,1023,0,1),(4000,1,1023,0,0),(8250,0,1023,0,0),(8600,0,1022,0,0)]
assert len(ss)==384 and len(after_ground)==353 and ss[-1]['snap']==109700
assert not ambient and not matches('^CoD1 ambience:')
opening,evt=one(r'^\[E0607 AMBIENT\] time=(\d+) accepted=(\d+) loop=(\d+) gain=([.\d]+) fade=(\d+) alias=(\w+)$')
assert evt.groups()==('2450','1','1','0.500','900','ambient_pathfinder_quiet')
assert ss[0]['line']<opening<events[0][0]
assert samples==[(2348,8220,178,1,1,1,1)]
assert timeline['sample']['line']==samples[0][0] and timeline['ambient']['line']==opening
assert stale<samples[0][0]<player[-2]['line']<player[-1]['line']<vehicle
assert not matches(r'^\[E0607 (STOP|RETIRE)\]') and watch[-1]['pending']==['failure','retire','shutdown','stop']
assert code.count('[E0607 STOP]')==code.count('[E0607 RETIRE]')==1
assert code.index('r.operation=C1L_STOP;')<code.index('[E0607 STOP]')<code.index('[E0607 RETIRE]')
amb=loop.with_name('cg_cod1_ambient.inc')
assert digest(amb)==pair['overlay']['changes']['src/cgame/cg_cod1_ambient.inc']
assert amb.read_text('utf-8-sig').count('trap_Cod1ScriptAmbient(&play)')==1
cue=read(w/'CUES.json')
assert cue==runpy.run_path(str(source/'cues.py'),run_name='verify')['record']
mix=[(i,int(m[1]),int(m[2]),int(m[3]),m[4])for i,m in matches(r'^\[E0331 PCM\] played=(\d+) committed=(\d+) nonzero=(\d+) digest=([0-9a-f]{1,16})$')]
assert len(mix)==24 and opening<mix[0][0]<samples[0][0]<mix[1][0]
assert all(a[1]<b[1] and a[2]<b[2] and a[3]<b[3] for a,b in zip(mix,mix[1:]))
assert all(0<=nz<=n<=submitted<=n+16384 for i,n,submitted,nz,h in mix)
assert mix[-1][1:4]==(2663970,2673500,2604344)
earlier=before['pathfinder']['mixed_output']
assert all(it[3]==339729 for it in earlier[3:])
assert (mix[-1][1]-mix[3][1])*cue['ambient_rate']>6*cue['ambient_frames']*22050
effects.update(actual_pcm_response=True,sample_receipts=samples,mixed_output=mix,isolated_audibility_confirmed=False,
    device_active=False,hardware_measurement=False,opening_ambient=dict(line=opening,accepted=True,loop=True,cg_time=2450,
    fade=900,alias=evt[6],gain=.5),prior_nonzero_plateau=339729,stop_observed=False,retire_observed=False,
    stationary_ground_ms=after_ground[-1]['snap']-after_ground[0]['snap'],cue_check=digest(w/'CUES.json'))
result.update(status='PATHFINDER_AMBIENT_ACCEPTED_MIX_ADVANCES_STOP_UNOBSERVED',pathfinder=effects,first_failure_changed=True,
    complete_mission=False,failed=None,stop='observation limit reached with stationary player and continuing output')
if source.resolve()==w and not (w/'ENTRY.json').exists():put(w/'ENTRY.json',result)
assert read(w/'ENTRY.json')==json.loads(json.dumps(result))
print(result['status'],len(ss),effects['stationary_ground_ms'],len(mix),mix[-1][3])
