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
w=root/'iteration-0654'
previous_live=previous(653,'PAIR.json')
prev_pair=previous(647,'PAIR.json')
prior=docs/'iteration-0647'
peers=root/'iteration-0647'
origin=root/'iteration-0605'
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0656' and trial=='e0656-origin-entity'
approved=read(w/'BUILD_INPUTS.json')
assert pair==approved and pair['candidate']==approved['observed_source']['after']['sha256']
ground_base=previous(636,'BUILD_INPUTS.json')
base=previous(646,'BUILD_INPUTS.json')
before=previous(605,'ENTRY.json')
assert pair['previous']==previous(653,'source.json')['after']['sha256'] and prev_pair['previous']==before['source_set']['sha256']
assert approved['source']==previous(653,'source.json') and approved['source']['before']==previous(652,'pose-source.json')['after'] and previous(652,'pose-source.json')['before']==base['source']['after']
earlier=previous(640,'ENTRY.json')
assert earlier['source_set']==previous(641,'BUILD_INPUTS.json')['source']['before'] and base['source']['before']==previous(644,'BUILD_INPUTS.json')['source']['after'] and approved['observed_source']['before']==approved['source']['after'] and prev_pair['observed_source']['before']==base['source']['after']
assert earlier['failed']['select']==21 and earlier['failed']['tick']==24700 and earlier['failed']['slot']==178
assert approved['game']['linked_old_objects']==57 and len(approved['game']['compiled'])==3
assert previous(647,'PEERS.json')==read(peers/'PEERS.json')
assert {k for k,v in pair['artifacts'].items()if v!=prev_pair['artifacts'][k]}=={'qagamex86.dll','WolfSP.exe'}
assert len(approved['source']['changes'])==7 and len(approved['observed_source']['changes'])==5 and approved['game']['source']==approved['observed_source']
assert before['failed'] is None and not before['pathfinder']['ambience_refused']
assert {k for k in pair['artifacts']if pair['artifacts'][k]!=before['runtime_inputs'][k]}=={'qagamex86.dll','WolfSP.exe','uix86.dll','cgamex86.dll'}
for f in ['QUESTION.txt','prepare.py','source.json','game.py','game.cmd','GAME.json','ABI_GAME.txt','ABI_PAIR.txt','ABI_OBSERVER.txt','live.py','timeline.py','inputs.py','PAIR.json','BUILD_INPUTS.json','receipt.py','members.inc','pose.inc','tail.inc','session.inc','frame.inc','origin.py','TRANSFER.json','cvars.py','LIVE_QUESTION.txt','launch_local.py','measures.py','sound.py',*read(w/'TRANSFER.json')['carried']]:
    assert lf(source/f).rstrip()==lf(w/f).rstrip(),f
report=r=read(rdir/'report.json')
snap=[json.loads(line) for line in (w/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed'
assert r['status']=='executed' and r['experiment']==pair['experiment'] and r['source_head']==pair['parent']
assert r['production_src_tree']=='3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='pathfinder'
assert r['command'][-2:]==['+spmap','pathfinder'] and r['command'].count('+spmap')==1
assert r['settings']['s_e0331Pcm']=='1' and prev_pair['engine']['legacy_ring']==previous(604,'PCM.json')['legacy_ring']
assert r['settings']['ui_e0337ClickPregame']=='1' and r['settings']['sv_fps']=='20'
assert r['termination_reason']=='owned supervisor request'
assert r['process']['owned_child_reaped'] and r['process']['terminated']
assert r['owner']==snap[0]['owner'] and r['owner']['pid']>0
assert Path(r['owner']['image']).resolve()==(rdir/'runtime/WolfSP.exe').resolve()
assert len(snap)>=4 and pair['parent']=='537fc954ea4d0aa60ed95e1a3a97f0b9eb76fa4c'
checks={k:r[k] for k in ('original_assets_unchanged','original_runtime_unchanged','runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged')}
assert all(v is True for v in checks.values())
inputs={v['name']:{k:v[k] for k in ('bytes','sha256')} for v in r['runtime_inputs']}
assert inputs==pair['artifacts']
for name,h in inputs.items():
    assert digest(rdir/'runtime'/name)==h
    if name=='qagamex86.dll':assert h==approved['game']['artifacts'][name]==digest(w/'game-tick/bin'/name)
    elif name=='WolfSP.exe':assert digest(w/'audio/bin'/name)==h==approved['engine']['engine']==previous_live['engine']['engine']
    else:assert digest(peers/'audio/bin'/name)==h==prev_pair['audio']['unchanged'][name]
assert len(r['runtime_inputs'])==4
assert previous_live['observed_source']==approved['source'] and previous_live['audio']==approved['audio']
assert {k for k,h in inputs.items() if h!=previous_live['artifacts'][k]}=={'qagamex86.dll'}
assert read(source/'TRANSFER.json')==pair['transfer']
assert pair['candidate']=='33f119722efae159e41baa9daa7f7d29989ac4e59ecfafaae4232736d131c9f6' and inputs['qagamex86.dll']['sha256']=='93fda06b9935ac4be7896bad41d3c953187ddb12981a9807725f98b97936966b'
assert prev_pair['game']['audio_build']['enabled_marker'] and prev_pair['game']['audio_build']['added']=='/DCODPORT_A06=1'
assert prev_pair['game']['audio_build']['objects']==59
assert read(w/'owner-results.json')=={'supervisor':0,'timeline':0,'child':1,'reaped':True,'status':'executed'}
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
assert not matches(r'start failed: placed currentstate')
assert not matches(r'^\[(?:X10|X11|X12|M07|E0649|A01|A07|A16|A18)\b')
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
assert digest(draw)==prev_pair['audio']['outputs']['src/cgame/cg_draw.c']
view=draw.read_text('utf-8-sig')
assert view.index('trap_R_RenderScene(',view.rindex('void CG_DrawActive('))<view.rindex('CG_Draw2D(')<view.rindex('CG_E0595Scene();')
assert 'cg_norender.integer' in view and 'SNAPFLAG_NOT_ACTIVE' in view
assert 'PATHFINDER_OBJ0' in view and '"xmodel/c47"' in view and 'CS_COD1_OBJECTIVES' in view
effects=dict(loader=pin(loader),ordered=pf_steps,vehicle_catalog=vehicle_prefix,ordinals=len(ordinals),late_owners_line=pos,
             owners_dynamic_links_traces_blocked_tick=list(map(int,late.groups())),
             loader_star_size=sizes[0],placed_return=returned,field_preparation=prepared,loader_first=start_of_loader+1,loader_last=starLast,level_script=map_effect,client_observer=digest(draw),
             pixels_read_back=False,complete_pathfinder=False,comparison_with_retail=False)
assert len(matches(r"^trigger_friendlychain doesn't have a spawn function"))==4
assert len(matches(r"^script_vehicle_collmap doesn't have a spawn function"))==2
assert list(map(int,late.groups()))==before['pathfinder']['owners_dynamic_links_traces_blocked_tick']
assert not matches(r'start failed: placed currentstate')
fx=matches(r'^CoD1 SCRIPT_FX_R115: definition refused ')
save=matches(r'^CoD1 save refused: GSC VM/Session state is not serialized')
ambient=matches(r'^CoD1 ambience: sound engine refused opening track')
events=[(i,int(m[1]),int(m[2]),int(m[3])) for i,m in matches(r'^\[GSC R86\] entity event entity=(\d+) generation=(\d+) name=trigger awakened=(\d+)$')]
assert not matches('entity target/targetname metadata is read-only|frame failed: line 2519:|weapon classname refused:|spawn native dispatch: R84')
assert b'ai playloopsound ("Pissing_Guy");' in mission[1567]
assert b'waittill ("stop trigger")' in mission[1572]
assert previous(602,'ENTRY.json')['failed']['script_line']==1568
assert mission[1551].find(b'gun_leave_behind')!=-1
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
assert not (w/'run.err').read_bytes() and r['process']['exit_code']==1
assert maps==['pathfinder'] and starts==[(timeline['main']['line'],1150)]
assert map_effect<starts[0][0] and starts[0][1]==int(late.groups()[-1])
init=[(i,*map(int,m.groups()))for i,m in matches(r'^\[Foley private\] original scripted init returned slot=(\d+) gen=(\d+) ordinal=(\d+) admitted=1 argc=4$')]
assert [z[1:3]for z in init[:2]]==[(536,50),(537,1)]
assert init[0][3] in (927,928) and init[1][3] in (918,919)
assert map_effect<init[0][0]<init[1][0]<starts[0][0]
assert not matches('ENGINE point sight raw result required')
assert previous(628,'BUILD_INPUTS.json')['observed']['contacts']['pairs']==240 and previous(628,'BUILD_INPUTS.json')['observed']['contacts']['replacements']==6
assert not ambient
effects.update(original_controller_inits=init,triggers=events,fx_refusals=len(fx),save_refusals=len(save),
    ambience_refused=[a for a,_ in ambient],old_failure_reached=False,exact_assignment_traced_in_live_run=False,input_tested=False)
ss=scenes(buttons[0] if buttons else 0)
after_ground=[z for z in ss if z['ground']==1022]
assert all(len(row['player'])==3 for row in ss)
assert all(row['ui']==0 and row['fog']==1 and row['state']==4 and row['org']==row['key']==1 for row in ss)
player=[dict(line=z['line'],snapshot=z['snap'],link=z['link'],ground=z['ground'],blocked=z['ignore'],mode=z['pm']) for n,z in enumerate(ss)
    if n==0 or any(z[k]!=ss[n-1][k]for k in ('ground','ignore','pm','link'))]
effects.update(first_client_delay=ss[0]['snap']-1150 if ss else None,last_client_delay=ss[-1]['snap']-1150 if ss else None,
    post_draw=ss,objective='PATHFINDER_OBJ0' if ss else None,snapshots=len(ss),player_transitions=player,
    first_ground=after_ground[0]['snap'] if after_ground else None,last_ground=after_ground[-1]['snap']if after_ground else None,ground_samples=len(after_ground),
    stop_observed=bool(matches(r'^\[E0607 STOP\]')),opening_ambient=None)
assert len(buttons)==1 and buttons[0]==timeline['button']['line']<events[0][0]
assert [ev[1:]for ev in events[:2]]==[(283,1,1),(282,1,1)]
assert ss and all(y['snap']>x['snap'] for x,y in zip(ss,ss[1:]))
opening,evt=one(r'^\[E0607 AMBIENT\] time=(\d+) accepted=(\d+) loop=(\d+) gain=([.\d]+) fade=(\d+) alias=(\w+)$')
assert evt.groups()[1:4]==('1','1','0.500') and evt[6]=='ambient_pathfinder_quiet'
samples=matches(r'^\[E0606 SAMPLE\] time=(\d+) owner=178 gen=1 state=1 active=1 audible=1$')
assert samples
sample,sample_evt=samples[0]
assert opening==timeline['ambient']['line'] and sample==timeline['sample']['line']
import math,struct
audio=one(r'^\[E0331 PCM\] software output active rate=22050 channels=2 bits=16 frames=16384$')[0]
effects.update(opening_ambient=dict(line=opening,time=int(evt[1]),alias=evt[6],loop=int(evt[3]),gain=float(evt[4]),fade=int(evt[5])),initial_sample=dict(line=sample,time=int(sample_evt[1])))
assert all(not matches(x) for x in (r'^\[M07 LIMIT\]',r'^\[E0649 LIMIT\]',r'^\[X01 ',r'^\[E064[12] '))
assert base['observed']['event']['assignments']==86 and base['observed']['event']['closed']==12
failures=[(i,m.group())for i,m in matches(r'^\[GSC R77\] (?:frame|start) failed:.*|^ERROR: .*')]
shutdown=[i for i,m in matches('^----- Server Shutdown -----')]
assert len(fx)==14 and len(save)==3 and len(events)==2
assert not matches(r'^\[Foley private\] init rejected ActorControllerMapCapture\(o\)$')
assert ss and init and after_ground and effects['stop_observed']
assert read(w/'owner-results.json')==dict(supervisor=0,timeline=0,child=1,reaped=True,status='executed')
owner=read(w/'owner-launch.json')
exit=read(w/'launcher-exit.json')
assert owner['trial']==trial and owner['parent']==r['source_head']
assert exit['launcher']==owner['launcher'] and exit['exit_code']==0 and exit['ended']>=owner['started']
for name in ('owner-launch.json','owner-results.json','launcher-exit.json','startup.log'):retained[name]=digest(w/name)
assert retained['console.log']['sha256']=='03668bb17d8e4117a75c243b8cb409ef4ab150732b3826278d3ed3ef4df8b881'
assert len(seen)==7 and all(set(x)=={'cgamex86.dll','qagamex86.dll','uix86.dll'}for x in seen)
assert len(starts)==1 and len(shutdown)==1 and len(failures)==1
assert watch[-1]['pending']==['failure']
assert failures[0][1].strip()=='ERROR: CoD script record lost its current owner'
host_error=one(r'^\[Campaign\] map Actor controller refused:\s*$')[0]
assert host_error<failures[0][0]<shutdown[0]==timeline['shutdown']['line']
assert all(b'setgoalnode' in mission[n-1] for n in (1666,1670))
assert b'wait' not in b''.join(mission[1665:1670]) and b'wait (10)' in mission[1670]
assert [v[3]for v in init if v[1]==178]==[914,913,912]
assert 0<len(after_ground)<len(ss)
assert not matches(r'^\[(?:A01|A07|A16|A18|M07|E0649|X10|X11|X12)\b')
candidate=w/'candidate-src/src/game'
main=lf(candidate/'g_main.c')
host=candidate/'gsc_host'
def order(text,*items):
    pos=0
    for item in items:pos=text.index(item,pos)+len(item)
order(main,b'vmCvar_t g_cod1AI = { -1 };',b'{ &g_cod1AI, "g_ai", "1", CVAR_CHEAT, 0, qfalse, qfalse }',
      b'void G_RunThink( gentity_t *ent ) {',b'E0655Entry(ent,3',b'G_Script_ScriptRun( ent );',b'thinktime = ent->nextthink;',
      b'E0655Entry(ent,4',b'if ( thinktime <= 0 ) {',b'return;',b'static void G_RunFrameEntity(',
      b'G_Cod1ScriptRecordVisit(ent)',b'E0655Entry(ent,1',b'G_Cod1ScriptMotionFrame(ent)',b'G_Cod1EntityLinkRunEntity(ent)',
      b'E0655Entry(ent,2',b'G_RunThink( ent );',b'static void G_RunFrameOwner(',b'g_frameSliceEntity=slot;',b'G_RunFrameEntity(slot,ent);',
      b'g_frameSliceEntity=-1;',b'static int G_RunFrameSliceImpl(',b'G_UpdateCvars();',b'g_frameSliceStage = G_FRAME_SCRIPT;',
      b'G_RunScriptSlice(levelTime',b'G_Cod1GscLoopSoundFrame();',b'g_frameSliceStage = G_FRAME_ENTITIES;',
      b'G_Cod1EntityFrameSlot(i,G_RunFrameOwner)')
order(lf(host/'g_cod1_actor_map_ready.inc'),b'if(!f->done)return 0;',b'ready=FoleyPrivateQueuedController',b'if(ready<0)',b'[E0655 refused]')
order(lf(host/'g_cod1_turret_host.inc'),b'int FoleyPrivateQueuedController(',b'if(!a->scriptedController.selectionSerial)return 0;',
      b'currentSource==1',b'currentSource==2',b'!a->scriptedController.entered||a->scriptedController.invalid||a->scriptedController.resumed4||')
order(lf(host/'g_cod1_actor_spawn_sight.inc'),b'if(limit&&(sq>limit||sq>fog))return 0;',b'return dot>=0&&',
      b'if(first){',b'ActorThreatAdvanceRow(',b'*out=next;ok=1;goto done;',b'cod1ActorEyes[i]=eye;',
      b'static int E0655Sample(',b'ok=ActorSightSample(',b'static int ActorFirstSightRead(',b'ActorFirstSightSame(&h)&&E0655Sample(',
      b'int G_Cod1MapFirstSightVisit(',b'int ok=ActorFirstSightRead(',b'if(ok){M33Arm(r);M31After(r,&result);}')
order(main,b'void G_RunThink( gentity_t *ent ) {',b'M37Visit(ent,2,',b'G_Script_ScriptRun( ent );',b'M37Visit(ent,3,',b'thinktime = ent->nextthink;',
      b'G_RunFrameOwner(',b'g_frameSliceEntity=slot;',b'M37Visit(ent,1,',b'G_RunFrameEntity(slot,ent);',b'M37Visit(ent,4,',b'g_frameSliceEntity=-1;',
      b'G_Cod1EntityFrameSlot(i,G_RunFrameOwner)',b'M37Visit(NULL,5,',b'g_frameSliceStage = G_FRAME_TAIL;')
order(lf(host/'g_cod1_actor_placed_init.inc'),b'cell01a4=(uint32_t)f->now;',b'cell01a8=2;f->completed=1;ok=1;',b'M37Placed(&f->lease,f->now);')
order(lf(host/'g_cod1_entity_host.c'),b'#include "g_cod1_entity_links.inc"',b'void M37Visit(',b'if(point==3)E0656Read(q,e,ai);',
      b'#include "g_cod1_actor_placed_init.inc"',b'#include "g_cod1_navigation_actor_input.inc"',b'static int M38Collect(',b'static void E0656Read(')
order(lf(host/'g_cod1_gsc_test.c'),b'#include "g_cod1_map_controller_frame.inc"',b'static int X32dObserve(',b'void E0656Session(',b'gsc_session_snapshot(',b'X32dObserve(')
initial=runpy.run_path(str(source/'origin.py'))['check'](raw)
visit=initial['rows']
for event,name in [('placed','M37'),('roster','M38'),('origin','session'),('pair','pair')]:
    assert timeline[event]['line']==visit[name][0]['line']
measure=runpy.run_path(str(source/'measures.py'))['check'](raw)
observed=measure['rows']
for event,name in [('pose','pose'),('sample_row','sample'),('rank','rank'),('suppression','suppression'),('decision','shadow'),
                   ('result','result'),('entity','entity'),('entry','entry'),('refuse','refused')]:
    assert timeline[event]['line']==observed[name][0]['line']
assert timeline['main']['line']<observed['pose'][0]['line']<observed['visit'][0]['line']<sample
assert observed['refused'][0]['line']<host_error
mix=runpy.run_path(str(source/'sound.py'))['verify'](raw,retained['console.log']['sha256'])
stop_line=mix['direct']['line']
retire_line=mix['retirement']['line']
assert sample<stop_line<retire_line<mix['report']['line']<observed['refused'][0]['line']
assert stop_line==timeline['stop']['line'] and retire_line==timeline['retire']['line']
assert mix['ack']['t']==18203 and mix['report']['t']==18400 and mix['counts']['A06 CG']['REFRESH']==116
assert starts[0][0]<visit['frame'][0]['line']<visit['M37'][-1]['line']<observed['pose'][0]['line']
assert observed['pose'][0]['line']<visit['pair'][0]['line']<observed['pose'][1]['line']
assert visit['frame'][0]['ai'].split(',')[0]==observed['entity'][0]['handle']
assert visit['M37'][-1]['mark']==observed['visit'][0]['prior']
assert visit['M37'][2]['due']==observed['entity'][0]['due']==observed['refused'][0]['due']
effects.update(first_visit=initial,loop_retirement=mix,first_observation=measure,
    controller=dict(refusal=observed['refused'][0],first_post_resume_think_completed=False,
        active_selection_observed=False,modeled_stop_only=True,prior_frame_visit=True))
result.update(status='PATHFINDER_PLACED_DUE_AT_SESSION_ORIGIN_BEFORE_POSITIVE_FRAME',pathfinder=effects,first_failure_changed=False,diagnostic_output=audio,
    complete_mission=False,observed_source=pair['observed_source']['after'],observer_cgame_module_observed=True,
    failed=dict(line=observed['refused'][0]['line'],text=rows[host_error-1].strip(),tick=24800,clock=473,slot=178,phase='readiness',
        branch='FoleyPrivateQueuedController',exact_predicate=True,guard='a->scriptedController.resumed4',
        reason_line=host_error,terminal=failures[0][0],error=failures[0][1].strip(),shutdown=shutdown[0]),
    stop='supervisor request after the server logged the real readiness failure and shutdown')
baseline=previous(651,'ENTRY.json')
assert baseline['failed']['tick']==result['failed']['tick']==24800 and baseline['failed']['guard']==result['failed']['guard']
assert baseline['pathfinder']['context']['distances'][0]['origin']==[233.,1127.,struct.unpack('<f',struct.pack('<f',5.36766052))[0]]
assert {k for k,h in baseline['runtime_inputs'].items()if h!=inputs[k]}=={'qagamex86.dll','WolfSP.exe'}
control=previous(653,'ENTRY.json')
assert {k for k,h in control['runtime_inputs'].items()if h!=inputs[k]}=={'qagamex86.dll'}
assert control['failed']['guard']==result['failed']['guard']
assert control['pathfinder']['first_observation']['order']==measure['order']
if source.resolve()==w and not (w/'retained.json').exists():put(w/'retained.json',retained)
assert read(w/'retained.json')==retained
if source.resolve()==w and not (w/'ENTRY.json').exists():put(w/'ENTRY.json',result)
assert read(w/'ENTRY.json')==json.loads(json.dumps(result))
assert read(source/'ENTRY.json')==read(w/'ENTRY.json')
print(result['status'],len(seen),len(ss),len(init),len(after_ground),measure['dot'],measure['distance_squared'],estimate('fields','late'),estimate('map','main'))
