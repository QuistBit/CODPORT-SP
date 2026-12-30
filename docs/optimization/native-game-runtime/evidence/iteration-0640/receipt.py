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
    m=read(f.parent/'MANIFEST.json')
    b=lf(f)
    assert pin(b)==m.get('files',m)[f.name],f
    return b
def previous(n,name):return json.loads(prev(n,name))
def put(p,d):p.write_bytes((json.dumps(d,indent=2,sort_keys=True)+'\n').encode())
w=root/'iteration-0640'
origin=root/'iteration-0605'
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0642' and trial=='e0642-controller-grant'
approved=read(w/'BUILD_INPUTS.json')
assert pair==approved and pair['candidate']==approved['observed_source']['after']['sha256']
ground_base=previous(636,'BUILD_INPUTS.json')
base=previous(638,'BUILD_INPUTS.json')
before=previous(605,'ENTRY.json')
assert pair['previous']==before['source_set']['sha256']
assert approved['source']['before']==approved['source']['after']==base['source']['after']
earlier=previous(639,'ENTRY.json')
assert earlier['observed_source']==approved['observed_source']['before']
assert earlier['failed']['select']==21 and earlier['failed']['tick']==24700 and earlier['failed']['slot']==178
assert approved['game']['linked_old_objects']==59 and len(approved['game']['compiled'])==1
assert read(source/'ORDER.json')['combinations']==4096
assert not approved['source']['changes'] and approved['game']['source']==approved['observed_source']
assert before['failed'] is None and not before['pathfinder']['ambience_refused']
assert {k for k in pair['artifacts']if pair['artifacts'][k]!=before['runtime_inputs'][k]}=={'qagamex86.dll','WolfSP.exe'}
for f in ('inputs.py','live.py','LIVE_QUESTION.txt','PAIR.json','ABI_OBSERVER.txt','receipt.py','observe.py','ordered.py','ordered.cmd','terms.json','ORDER.json','verify_delete.py','R204.json','intervals_local.py','game.py','source.json','BUILD_INPUTS.json'):
    assert lf(source/f).rstrip()==lf(w/f).rstrip(),f
report=r=read(rdir/'report.json')
snap=[json.loads(line) for line in (w/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed'
assert r['status']=='executed' and r['experiment']==pair['experiment'] and r['source_head']==pair['parent']
assert r['production_src_tree']=='3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='pathfinder'
assert r['command'][-2:]==['+spmap','pathfinder'] and r['command'].count('+spmap')==1
assert r['settings']['s_e0331Pcm']=='1' and pair['engine']['legacy_ring']==previous(604,'PCM.json')['legacy_ring']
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
    elif name=='WolfSP.exe':assert h==pair['engine']['engine']==digest(root/'iteration-0626/pcm/bin/WolfSP.exe')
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
check,cover=one(r'^\[E0641 COVER\] t=(\d+) records=(\d+) matched=(\d+) sealed=(\d+) pending=(\d+) failed=(\d+) record=(\d+)$')
assert list(map(int,cover.groups()))==[0,4479,182,1,0,0,4479]
assert pf_steps[1]<check<pf_steps[3]
assert len(matches(r"^trigger_friendlychain doesn't have a spawn function"))==4
assert len(matches(r"^script_vehicle_collmap doesn't have a spawn function"))==2
effects['map_coverage']=dict(line=check,records=4479,matched=182,sealed=True,friendly_not_spawned=4,collmap_not_spawned=2)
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
assert timeline['fields']['line']==prepared and timeline['late']['line']==pos
assert timeline['coverage']['line']==check
assert not (w/'run.err').read_bytes() and r['process']['exit_code']==1
def all_event(label):
    output=[]
    for i,m in matches(r'^\[E0641 '+label+r'\] (.*)'):
        values={}
        for word in m[1].split(' '):
            k,sep,v=word.partition('=')
            if not sep or not k or k in values:continue
            values[k]=int(v,16) if k in ('mask','contents','bits') or (label=='ITEM' and k in ('raw','team')) else int(v) if re.fullmatch(r'-?\d+',v) else v
        if label=='EVENT':values['payload_full']=m[1].split(' payload=',1)[1].rsplit(' status=',1)[0]
        output.append(dict(line=i,**values))
    return output
wakes=all_event('WAKE')
applications=all_event('APPLY')
method_calls=all_event('METHOD')
visions=all_event('VISION')
targets=all_event('TARGET')
touches=all_event('TOUCH')
clocks=all_event('CLOCK')
controllers=all_event('CONTROL')
notes=all_event('EVENT')
rejected=all_event('FAIL')
queued=all_event('QUEUE')
replaced=all_event('REPLACE')
current=all_event('CURRENT')
items=all_event('ITEM')
links=all_event('LINK')
surfaces=all_event('GROUND')
aliases=all_event('ALIAS')
assert not all_event('OVERFLOW')
failures=[(i,m.group())for i,m in matches(r'^\[GSC R77\] (?:frame|start) failed:.*|^ERROR: .*')]
shutdown=[i for i,m in matches('^----- Server Shutdown -----')]
for tag,seq in [('touch',touches),('target',targets),('wake',wakes),('apply',applications),('method',method_calls),('clock',clocks),('control',controllers),('note',notes),('vision',visions),('reject',rejected),('queued',queued),('replaced',replaced),('current',current),('item',items),('item_link',links),('surface',surfaces),('alias',aliases)]:
    if seq:
        assert tag in timeline and timeline[tag]['line']==seq[0]['line']
    else:assert tag not in timeline
assert all(x['t']>=starts[0][1] for x in clocks+controllers+notes+rejected+visions+wakes+applications+method_calls+targets+touches+queued+replaced+current+items+links+surfaces+aliases)
effects.update(phase6_observations=wakes,model_applications=applications,model_calls=method_calls,clock_samples=clocks,controller_samples=controllers,events=notes,refusals=rejected,sight_checks=visions,enemy_checks=targets,contact_checks=touches,queued=queued,replaced=replaced,current=current,immediate_items=items,item_link_frames=links,surfaces=surfaces,aliases=aliases)
assert b'anim_loop ( guy, "idle", undefined, "player approaches", node)' in mission[1477]
def archive_data(pak,key):
    with zipfile.ZipFile(assets/pak) as z:
        names=[k for k in z.namelist() if k.lower().replace('\\','/')==key]
        assert len(names)==1
        return z.read(names[0])
plan=archive_data('pak4.pk3','maps/pathfinder_anim.gsc')
anim=archive_data('pak4.pk3','maps/_anim.gsc')
assert pin(plan)['sha256']=='758311517645a5d7906b5299d10a84525d9119a067e7aa46b3a8bc516c9c6fd1'
assert pin(anim)['sha256']=='47ff164b8e5e3f65100129fd904058434bca13ec10eabc2f0216f5de07e879b7'
assert b'anim_weight (guy, anime)' in anim.splitlines()[99] and b'randomint (total_anims)' in anim.splitlines()[598]
assert b'idleweight' not in plan.lower()
import struct
clips=[]
for n,person,which,row in ((928,'sit',0,54),(919,'stand',0,32),(927,'sit',1,55),(918,'stand',1,33)):
    spelling='chess_'+person+'guy_think'+('twitch'if which else 'idle')
    line=plan.splitlines()[row-1]
    assert ('["%s"]["idle"][%d]'%(person,which)).encode()in line and ('%'+spelling).encode()in line
    entry=archive_data('pak0.pk3','xanim/'+spelling)
    version,frames,bones,flags,fps=struct.unpack_from('<HHHBH',entry,0)
    assert (version,frames,bones,flags,fps)==(14,76 if which else 25,54,2 if which else 3,30)
    key='anim_gunhand = "'+('none' if person=='sit' else 'left')+'"'
    count=int(n!=927)
    if count:assert entry.endswith(b'\x01'+key.encode()+b'\0\x01\0')
    else:assert entry.endswith(b'\0')
    index,m=one(r'^\[377 locomotion resource\] ordinal='+str(n)+' name='+spelling+r' frames=(\d+) intervals=(\d+) fps=(\d+) notes=(\d+)$')
    assert index<pos and list(map(int,m.groups()))==[frames,frames-which,30,count]
    clips.append(dict(ordinal=n,actor=person,slot=which,resource=pin(entry),model_tracks=bones,
       frames=frames,intervals=frames-which,fps=30,loop=bool(flags&1),note_frame=count or None))
effects.update(idle_inputs=clips,script_choices=[pin(plan),pin(anim)])
prior_observation=previous(615,'ENTRY.json')
assert prior_observation['failed']['tick']==1200 and prior_observation['pathfinder']['controller']['clip']==927
assert prior_observation['original_roots']==result['original_roots']
def checked_source(unit):
    key='src/game/gsc_host/g_cod1_actor_'+unit+'.inc'
    f=w/'candidate-src'/key
    assert digest(f)==read(w/'game-inputs.json')[key]
    return f.read_text('utf-8-sig')
step=checked_source('map_step')
controller=checked_source('controller_animation')
methods=checked_source('model_methods')
model=checked_source('model_apply')
assert 'E641Gate(41,3,!!(memcmp(&a->dobj,&o->dobj,sizeof(o->dobj))))' in step
assert 'if(ran!=1||!ActorControllerAnimationCurrent(o))goto done;' in controller
assert controller.index('E641Mark(46,')<controller.index('ran=ActorMapMethodRun(o);')<controller.index('E641Mark(55,')
method=checked_source('map_attachment')
assert method.index('E641Command(0,')<method.index('E641Mark(81,1);')<method.index('E641Command(1,')<method.index('if(ok)ActorMapMethodCapture(w,a);')
assert method.index('ran=o->api.run_current(o->api.context);',method.index('o->map.wake=&w'))<method.index('E641Mark(82,ran);')<method.index('else o->dobj=w.dobj;')
assert methods.count('E641Mark(67,method)')==methods.count('E641Mark(72,')==methods.count('ActorApplyModel(')==2
assert methods.index('ActorMethodRemove(&composition,&attachments,found);')<methods.index('E641Mark(67,method)')<methods.index('if(!ActorApplyModel(&base,&composition,&attachments,0,&assigned,error,size,1))')<methods.index('E641Mark(72,')
assert methods.rindex('E641Mark(67,method)')<methods.index('if(!ActorApplyModel(&base,&composition,&attachments,relink')<methods.rindex('E641Mark(72,')
assert model.index('a->dobj.summary=result.topology;')<model.index('E641Mark(75,')<model.index('*out=assigned;accepted=1;')
assert methods.count('ActorApplyModel(')==2
assert 'result.disposition=COD1_ACTOR_METHOD_SCRIPT_ERROR;result.errorKind=COD1_ACTOR_METHOD_ERROR_DUPLICATE;' in methods
dispatch=checked_source('script_fields')
assert 'if(disposition==COD1_ACTOR_METHOD_VOID)return 1;' in dispatch
assert 'if(disposition==COD1_ACTOR_METHOD_SCRIPT_ERROR||disposition==COD1_ACTOR_METHOD_PARAMETER_ERROR)' in dispatch
shared=archive_data('pak5.pk3','animscripts/shared.gsc')
assert pin(shared)['sha256']=='f44705b1df96f7697cf589bcd2b766819d694fe733453cde8fb95784115ac1ef'
assert b'animscriptDoNoteTracksThread("looping anim")'in anim.splitlines()[145]
assert b'animscripts\\shared::DoNoteTracks(animstring)' in anim.splitlines()[308]
assert b'[[anim.PutGunInHand]]("none")'in shared.splitlines()[277]
for i in (42,46):assert b'self detach(self.anim_gunInHand,'in shared.splitlines()[i]
assert b'self.anim_gunHand = "none";' in shared.splitlines()[64]
assert previous(617,'ENTRY.json')['pathfinder']['controller']['clip']==928
assert previous(617,'ENTRY.json')['pathfinder']['controller']['compound_guard']==17
assert previous(620,'BUILD_INPUTS.json')['observed']['wake']['late_after']==0
assert previous(620,'BUILD_INPUTS.json')['observed']['attachments']['completed']==28
assert previous(619,'ENTRY.json')['pathfinder']['controller']['phase6_predicate']==3
effects.update(shared_script=pin(shared),method_id_directly_observed=bool(method_calls),task_named_by_observer=False)

assert maps==['pathfinder'] and starts==[(timeline['main']['line'],1150)]
assert map_effect<starts[0][0] and starts[0][1]==int(late.groups()[-1])
init=[(i,*map(int,m.groups()))for i,m in matches(r'^\[Foley private\] original scripted init returned slot=(\d+) gen=(\d+) ordinal=(\d+) admitted=1 argc=4$')]
assert [z[1:3]for z in init[:2]]==[(536,50),(537,1)]
assert init[0][3] in (927,928) and init[1][3] in (918,919)
assert map_effect<init[0][0]<init[1][0]<starts[0][0]
assert [tuple(a[k]for k in ('t','frame','slot','serial')) for a in clocks[:3]]==[(1200,1,178,1),(1200,1,536,3),(1200,1,537,4)]
capture_refusal,capture_match=one(r'^\[Foley private\] init rejected ActorControllerMapCapture\(o\)$')
def select_at(items,subject):
    return [x for x in items if x['slot']==subject and x['t']==1200]
audio=one(r'^\[E0331 PCM\] software output active rate=22050 channels=2 bits=16 frames=16384$')[0]

for subject,clip in [(x[1],x[3])for x in init[:2]]:
    hit=select_at(method_calls,subject)
    if not hit:continue
    marks=select_at(wakes,subject)
    apps=select_at(applications,subject)
    assert len(marks)==len(apps)==1
    wake=marks[0];applied=apps[0]
    assert wake['line']<applied['line'] and hit[-1]['line']<wake['line']
    assert [wake[k] for k in ('check','closed','note','accepted','round','ran','owner','cancelled','changed','result','steps')]==[0,0,subject,1,1,1,1,0,0,1,2]
    old_parts=list(map(int,wake['from'].split(',')))
    new_parts=list(map(int,wake['to'].split(',')))
    assert old_parts[0]<new_parts[0] and old_parts[4:]==new_parts[4:]
    assert old_parts[5:]==[1,0]
    for j,item in enumerate(hit):
        assert [item[k]for k in ('i','count','target','argc','returned','valid','started','vm','fail')]==[1+j,len(hit),subject,2,1,1,1,1,0]
        assert item['serial']>(old_parts[0]if not j else hit[j-1]['serial'])
    assert [applied[k]for k in ('methodOwner','argc','relink','change','applyOwner','new','owned','models','attachments')]==[subject,2,0,1,subject,new_parts[0],1,new_parts[1],new_parts[2]]
    assert hit[-1]['serial']==applied['serial']==new_parts[0]
    assert applied['old']==(old_parts[0]if len(hit)==1 else hit[-2]['serial'])
sight=checked_source('spawn_sight')
query=checked_source('point_sight')
rank=checked_source('threat_update')
watcher=checked_source('map_perception')
assert sight.index('enemy=ActorSightOwner(&o->from.enemy,t);')<sight.index('required=ActorSightRequired(')<sight.index('E641Mark(22,required+1);')
assert sight.index('if(!ActorSightQuery(o,&eye,end,&hit))goto done;')<sight.index('ActorSightStore(a->observations.row+j')<sight.index('E641Mark(30,')
assert 'E641Mark(23,enemy+1);' in sight and 'E641Mark(28,o->actor.observations.row[j].word[2]);' in sight
assert query.index('++a->nativeVisibilityQueriesF0;')<query.index('E641Mark(120,1);')<query.index('status=trap_Cod1SpatialPointSight(&sent,previous,&result);')<query.index('E641Mark(123,1);')
assert query.index('if(status!=COD1_SPATIAL_OK')<query.index('E641Mark(126,1);')<query.index('memcpy(hit,&result,sizeof(*hit));')
assert rank.index('E641Mark(128,')<rank.index('!ActorThreatScan(')<rank.index('E641Mark(129,1);')<rank.index('E641Mark(134,1);')<rank.index('ActorThreatRelay(l,&prior,&relay);')
assert watcher.index('E641Mark(35,')<watcher.index('if(!ActorThreatUpdate(')<watcher.index('E641Mark(139,')
assert 'if(method==GSC_ENTITY_METHOD_ATTACH)nativeMethod=COD1_ACTOR_METHOD_ATTACH;' in dispatch
assert 'if(method==GSC_ENTITY_METHOD_DETACH)nativeMethod=COD1_ACTOR_METHOD_DETACH;' in dispatch
assert 'tag_weapon_right' in method and 'tag_weapon_left' in method
def owner_source(key):
    path='src/game/'+key+'.inc'
    f=w/'candidate-src'/path
    assert digest(f)==read(w/'game-inputs.json')[path]
    return f.read_text('utf-8-sig')
shape=owner_source('g_cod1_contact_damage')
limits=owner_source('g_cod1_contact_world')
vm=owner_source('cod1_gsc/gsc_vm_map_touch')
game=owner_source('gsc_host/g_cod1_actor_map_touch')
assert limits.index('E641Mark(140,')<limits.index('narrow=Cod1ContactCapsule(')<limits.index('E641Mark(146,narrow)')
assert shape.index('E641Mark(148,1)')<shape.index('solid=trap_EntityContactCapsule(')<shape.index('E641Mark(149,solid+1)')
assert shape.index('E641Mark(150,1)')<shape.index('ok=notify(ctx,')<shape.index('E641Mark(151,ok+1)')
assert game.index('E641Mark(153,1)')<game.index('return MapSessionControllerTouch(')
assert vm.index('E641Mark(155,1)')<vm.index('for(side=0;side<2;side++)')<vm.index('E641Mark(156+side')<vm.index('matched=payload_deliver_guarded(')<vm.index('E641Mark(160+side')<vm.index('E641Mark(162,1)')
assert 'const GscEntityRef*owner=side?&p.actor:&p.brush;' in vm
assert 'value.entity=side?p.brush:p.actor;' in vm
reference=previous(626,'ENTRY.json')
assert reference['failed']['tick']==1200 and reference['failed']['slot']==536
assert not matches('ENGINE point sight raw result required')
assert previous(628,'BUILD_INPUTS.json')['observed']['contacts']['pairs']==240 and previous(628,'BUILD_INPUTS.json')['observed']['contacts']['replacements']==6
assert not ambient
effects.update(original_controller_inits=init,triggers=events,fx_refusals=len(fx),save_refusals=len(save),
    ambience_refused=[a for a,_ in ambient],old_failure_reached=False,exact_assignment_traced_in_live_run=False,input_tested=False)

assert b'array_thread (stop_triggers, ::trigger_stop, start_trigger);' in mission[1409]
assert b'self enableGrenadeTouchDamage();' in mission[1640]
assert b'self waittill ("trigger");' in mission[1641] and b'trigger notify ("stop trigger");' in mission[1642]
from collections import Counter
def contactBsp():
    with zipfile.ZipFile(Path(sys.argv[1])/'pak4.pk3') as z:
        path,=[k for k in z.namelist()if k.replace('\\','/').lower()=='maps/pathfinder.bsp']
        data=z.read(path)
    digest=pin(data)
    assert digest==dict(bytes=12537132,sha256='64afbf1369e174745630af4688548558838302af2c68151b6bedebade6e125c0')
    assert data[:8]==b'IBSP'+struct.pack('<I',59)
    n,start=struct.unpack_from('<ii',data,8+29*8)
    blocks=re.findall(r'\{([^}]*)\}',data[start:start+n].decode('cp1252'))
    rows=[dict(re.findall(r'"([^"]*)"\s*"([^"]*)"',x))for x in blocks]
    assert len(rows)==4480 and rows[0]['classname']=='worldspawn'
    assert all(r.get('classname') and 'notsingle' not in r and 'notfree' not in r for r in rows)
    inline=[r for r in rows if r.get('model','').startswith('*')]
    assert all(r in inline for r in rows if r['classname'].startswith('trigger_'))
    assert Counter(r['classname']for r in inline)=={'script_brushmodel':74,'trigger_damage':51,'trigger_multiple':41,
      'trigger_use':8,'trigger_friendlychain':4,'func_door_rotating':2,'script_vehicle_collmap':2}
    for r in inline:
        if r['classname']=='trigger_friendlychain':
            assert not 'spawnflags'in r and r['target'] and len([t for t in rows if t.get('targetname')==r['target']])==1
    assert Counter(int(r.get('spawnflags','0'))for r in inline if r['classname']=='trigger_multiple')=={0:31,2:5,10:3,24:1,3:1}
    return data,rows,inline,digest
scene,entities,models,map_pin=contactBsp()
assert map_pin==previous(627,'CONTACT.json')['map']
sv=w/'candidate-src/src/server/sv_game.c'
assert digest(sv)==read(w/'wolf-inputs.json')['src/server/sv_game.c']
assert 'ent->s.modelindex = atoi( name + 1 );' in sv.read_text('utf-8-sig')
node,=[r for r in entities if r.get('targetname')=='chess']
chess_targets=[r for r in entities if r.get('targetname')==node['target']]
starter,=[r for r in chess_targets if r['classname']=='trigger_multiple']
damage_row,=[r for r in models if r['classname']=='trigger_damage' and r.get('targetname')==starter['target']]
assert node['classname']=='node_scripted' and entities.index(node)==90 and starter['model']=='*23'
assert damage_row['model']=='*33' and entities.index(damage_row)==1261 and int(damage_row.get('spawnflags',0))==0
assert starter['target']=='auto1251'
assert sum(m['model']==damage_row['model']for m in models)==1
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
assert ground_base['observed']['event']['continued']==56 and ground_base['observed']['previous']['prior_refusals']==56
anchor=previous(629,'ENTRY.json')
assert anchor['failed']['text']=='[GSC R77] frame failed: map actor clock refused'
assert base['observed']['normal']==468 and base['observed']['vm_sessions_per_binary']==12
assert base['observed']['previous_failure']==previous(637,'ENTRY.json')['failed']
assert len(approved['observed_source']['changes'])==3
prefix=checked_source('map_previous')
choice=checked_source('scripted_controller')
record=checked_source('map_record')
driver=owner_source('gsc_host/g_cod1_map_clock_driver')
outer=owner_source('gsc_host/g_cod1_native_thread_frame')
assert prefix.index('ActorStateQueueCommit(a,&queue);')<prefix.index('ActorGenericNamedCancelCell(r,n);')<prefix.index('E641Queue(c->lease.entity.slot,n,')
assert choice.index('ActorNormalReleaseOwned(i,aux);')<choice.index('E641Mark(166,1);')
assert choice.index('E641Mark(165,')<choice.index('if(!Cod1ActorStateConsume(&actual,&queue,o->now,&cb) || o->replacing9')
assert record.index('ActorXAnimFrameMirror(r,&check.tx,0);')<record.index('record->mapSlot=')<record.index('E641Mark(167,')<record.index('cod1NormalRecords[i]=record;')
assert driver.index('ok=gsc_session_notify_entity_with_payload(')<driver.index('[E0641 EVENT]')<driver.index('return ok==1&&awakened>=0')
assert 'if(!result)return GscTestNativeFrameError(error,cap,"map actor clock refused");' not in outer
assert 'GscProfilePhase53(c->session,c->id,c->generation,0,NULL,error,cap,GSC53_CURRENT)!=1' in driver
assert driver.index('        if(error&&cap)error[0]=0;')<driver.index('E641Queues(q->slot);')<driver.index('if(error&&cap&&error[0])return 0;')

assert [(m['slot'],m['frame'],m['t'],m['serial']) for m in clocks[:6]]==[
    (slot,n,1150+50*n,serial) for n in (1,2) for slot,serial in ((178,1),(536,3),(537,4))]

assert len(init)>=2 and len(controllers)>=2
first_clips={slot:leaf for _,slot,gen,leaf in init[:2]}
assert first_clips in ({536:927,537:918},{536:928,537:919})
assert len(touches)>=4 and len(targets)>=4 and len(visions)>=4
for j,(contact,target,view) in enumerate(zip(touches[:4],targets[:4],visions[:4])):
    actor=536+j%2
    tick=1200+50*(j//2)
    assert contact['line']<target['line']<view['line']
    assert [contact[k]for k in ('t','slot','brush','model','generation','kind','mask','extra')]==[tick,actor,214,33,1,25,0x40000,0]
    assert [contact[k] for k in ('capsule','solid','sending','actor','vm','target1','arg1','matched1','target2','arg2','matched2')]==[1,1,1,1,1,214,actor,0,actor,214,0]
    assert [contact[k]for k in ('done','returned','areas','count','narrow','fail')]==[1,1,2,0,2,'0,0,0,0']
    assert [target[k]for k in ('t','slot','query','cache','attempts','back','status','raw','accepted','stored')]==[tick,actor,1,3845 if j>=2 else 0,1+j//2,1,1,3845,1,3845]
    assert [target[k]for k in ('stage','previous','scored','next','change','event','attackers','commit','peers','graph','after','due')]==[0,0,1,0,0,0,2,1,0,0,0,2150]
    assert [view[k]for k in ('t','slot','target','required','enemy','team','stamp','last','source')]==[tick,actor,0,1,1,1,tick,1150,first_clips[actor]]
    if j<2:
        ctl=controllers[j]
        assert view['line']<ctl['line'] and ctl['task']>0 and ctl['receipt']>0
        assert [ctl[k]for k in ('t','frame','slot','serial','call','change','selection','frontier','present','leaf')]==[1200,1,actor,3+j,1,1,1,5,1,view['source']]
assert controllers[0]['task']!=controllers[1]['task'] and controllers[0]['receipt']!=controllers[1]['receipt']
assert all(t['frame']*50+1150==t['t'] for t in controllers+clocks)
assert 'e641Queue[i].frame=frame;' in driver and 'level.time,e641Queue[i].frame,cursor' in driver
assert 'old->frame.open,old->frame.done,(unsigned)q->frame);' in prefix
assert all(z['exit'] and not z['refusal']for z in replaced)
assert len(queued)==len(replaced)>0
assert all(q['status']==1 for q in notes)
entered=[z for z in controllers if z['change']]
assert len(entered)==len(set(z['task']for z in entered))==len(set(z['receipt']for z in entered))
assert sorted(z['receipt']for z in entered)==list(range(1,1+len(entered)))
verified=[]
for old in queued:
    slot=old['slot']
    t=old['frame']*50+1150
    assert old['t']>=t
    if old['t']>t:
        following=next(x for x in notes if x['t']>t)
        assert following['t']==old['t'] and following['slot']==old['cursor']
        assert old['done']==1 and following['line']<old['line']
        assert not any(following['line']<x['line']<old['line'] for x in notes)
    assert old['revision']>0 and old['cursor'] in (178,536,537)
    assert (old['open'],old['done'])in ((1,0),(0,1))
    before,=[v for v in entered if v['slot']==slot and v['selection']==old['selection']]
    assert before['leaf']==old['old'] and before['t']<t
    assert old['selection']==old['serial']
    r,=[v for v in replaced if v['slot']==slot and v['t']==t]
    now,=[v for v in entered if v['slot']==slot and v['t']==t]
    assert before['task']!=now['task'] and before['receipt']!=now['receipt']
    assert [r[k]for k in ('old','selected','registration')]==[before['leaf'],before['selection']+1,old['serial']+1]
    assert [now[k]for k in ('frame','selection','leaf','frontier','present')]==[old['frame'],r['selected'],r['clip'],5,1]
    assert r['generation']==old['generation']+int(r['clip']!=r['old'])
    line,actor,gen,leaf=next(rec for rec in reversed(init) if rec[1]==slot and rec[0]<r['line'])
    assert [gen,leaf]==[50 if slot==536 else 1,r['clip']]
    assert line<r['line']<now['line'] and line<old['line']
    assert (old['line']>now['line'])==(old['t']>t)
    nxt,=[v for v in controllers if v['t']==t+50 and v['slot']==slot]
    assert nxt['change']==0 and nxt['line']>now['line'] and nxt['call']==now['call']+1
    assert all(nxt[k]==now[k]for k in ('slot','serial','task','receipt','selection','frontier','present'))
    verified.append(dict(slot=slot,tick=t,recorded=old['line'],emitted=old['t'],delay=old['t']-t,
        init=line,exited=r['line'],next_main=now['line'],next_tick=nxt['line'],same=r['old']==r['clip']))
assert len({(z['tick'],z['slot'])for z in verified})==len(replaced)
assert len({z['init']for z in verified})==len(verified)
assert set(z['slot']for z in verified)>={536,537}
effects['replacement_checks']=dict(pairs=verified,committed=len(verified),retained=len(verified),
    open_count=sum(z['open']for z in queued),finished_count=sum(z['done']for z in queued),
    same=sum(z['same']for z in verified),changed=sum(not z['same']for z in verified))
assert len(buttons)==1 and buttons[0]==timeline['button']['line']<events[0][0]
assert [ev[1:]for ev in events[:2]]==[(283,1,1),(282,1,1)]
assert ss and all(y['snap']>x['snap'] for x,y in zip(ss,ss[1:]))
opening,evt=one(r'^\[E0607 AMBIENT\] time=(\d+) accepted=(\d+) loop=(\d+) gain=([.\d]+) fade=(\d+) alias=(\w+)$')
assert evt.groups()[1:4]==('1','1','0.500') and evt[6]=='ambient_pathfinder_quiet'
samples=matches(r'^\[E0606 SAMPLE\] time=(\d+) owner=178 gen=1 state=1 active=1 audible=1$')
assert samples
sample,sample_evt=samples[0]
assert opening==timeline['ambient']['line'] and sample==timeline['sample']['line']
first=next(v for v in entered if v['slot']==178)
assert first['frontier']==5 and first['leaf']==914
gun=next(v for v in notes if v['slot']==178 and v['payload']=='anim_gunhand')
assert 'payload=anim_gunhand = "none"' in rows[gun['line']-1] and gun['wakes']==2
assert gun['t']==first['t']+100
ledger=previous(633,'ENTRY.json')
item_receipt=previous(634,'BUILD_INPUTS.json')
prior_ground=previous(635,'ENTRY.json')
assert ledger['failed']==item_receipt['observed']['previous_failure']
assert prior_ground['failed']==ground_base['observed']['previous_failure']
assert prior_ground['failed']['tick']==21250 and prior_ground['failed']['field']=='groundType'
assert ledger['failed']['tick']==8400 and ledger['failed']['slot']==178
assert ledger['failed']['last_overlap']==547 and not ledger['failed']['neighbor_type_known']
obs=item_receipt['observed']['items']
assert obs['accepted']==obs['base_refusals']==384 and obs['denied']==56
assert obs['named']==24 and obs['named_denied']==12
assert item_receipt['original']['contact']['item_read']==3024
assert item_receipt['original']['native']==0x407c0108 and item_receipt['original']['other_mask']==0x800000
itempath=owner_source('gsc_host/g_cod1_contact_item')
entitypath=owner_source('gsc_host/g_cod1_entity_links')
assert 'if(!touches)continue;E641Mark(11,i);' in limits
assert limits.index('E641Mark(11,i);')<limits.index('if(!Cod1ContactRow(i,')<limits.index('if(prepare)E641Mark(186,1)')
assert limits.index('if(e->s.eType==ET_ITEM')<limits.index('E641Mark(170,slot+1);')<limits.index('if(!G_Cod1ContactItemRead(&ref,item)||')<limits.index('out->kind=C1CW_IMMEDIATE_ITEM;')
assert limits.index('if(!Cod1ContactSweep(w,1))')<limits.index('trap_EntitiesInBox(')<limits.index('status=trap_Cod1SpatialArea(')<limits.index('E641Mark(185,1);continue;')<limits.index('narrow=Cod1ContactCapsule(')
assert itempath.index('!ScriptItemBody(&ref)')<itempath.index('row->immediate!=1')<itempath.index('!EntityLinkModelCurrent(parent,tag)')<itempath.index('E641Mark(174,v.index)')<itempath.index('*out=v;')
assert entitypath.index('(stage=2,!ScriptItemAttached(&ref))')<entitypath.index('(stage=4,!G_Cod1EntityLinkRunEntity(e))')<entitypath.index('(stage=5,!ScriptItemBody(&ref))')<entitypath.index('status=0 stage=%d')<entitypath.index('status=1 stage=6')
assert 'E641Mark(16,pass+1);E641Mark(17,n);' in limits
assert 'if(site==10&&!e641Hit[180])e641Hit[180]=line;' in driver
assert len(fx)==14 and len(save)==3 and not matches('^CoD1 ambience:')
assert len(verified)==34 and len(entered)==37 and len(init)==37
assert effects['replacement_checks']['same']==10 and effects['replacement_checks']['open_count']==17
assert Counter(z['slot']for z in queued)=={536:16,537:16,178:2}
assert [rec[3]for rec in init if rec[1]==178]==[914,913,912]
assert [(z['t'],z['leaf'])for z in entered if z['slot']==178]==[(8200,914),(18200,913),(20700,912)]
assert [(z['t'],z['payload'],z['wakes'])for z in notes if z['slot']==178]==[
    (8300,'anim_gunhand',2),(18200,'end',3),(18250,'anim_gunhand',2),(20700,'end',3),(21250,'step',2),(21450,'attach',2),
    (21500,'anim_gunhand',2),(21800,'anim_gunhand',2),(22600,'step',2),(24700,'end',3),(24700,'end',0)]
assert [(z['call'],z['t'])for z in links]==[(i,8150+50*i) for i in (1,2,3,4,100,200)]
assert all([z[k]for k in ('item','status','stage','parent','named')]==[547,1,6,405,1]for z in links)
assert links[0]['line']<gun['line']<links[2]['line']<items[0]['line']
assert [z['t']for z in items]==[8400,8450,8500,8550,13350,18350]
assert items[0]['item']==ledger['failed']['last_overlap']
for item in items:
    assert [item[k]for k in ('slot','item','generation','type','contents','index','weapon','serial','parent','named','model','revision')]==[178,547,1,2,0x40000100,14,37,2,405,1,6,37]
    assert [item[k]for k in ('raw','team','prepared','filtered','result','areas','cause','first','final')]==[0x407c0108,0x40000,1,1,2,2,0,0,0]
    ctl,=[c for c in controllers if c['slot']==item['slot']and c['t']==item['t']]
    twin,=[c for c in touches if c['slot']==item['slot']and c['t']==item['t']]
    assert item['line']<twin['line']<ctl['line'] and ctl['present'] and ctl['frontier']==5
assert Counter(z['slot'] for z in touches)=={536:39,537:39,178:26}
for z in touches:
    owner=z['slot']
    brush=213 if owner==178 else 214
    assert [z[k]for k in ('brush','model','generation','kind','mask','solid','done','areas','count','narrow','fail')]==[brush,brush-181,1,25,0x40000,1,1,2,0,2,'0,0,0,0']
    assert [z[k]for k in ('target1','arg1','matched1','target2','arg2','matched2')]==[brush,owner,0,owner,brush,0]
bounds,=[v for v in entities if v.get('model')=='*32']
assert bounds['classname']=='trigger_damage'
assert ss and after_ground and after_ground==ss[-len(after_ground):]
assert 8200<=after_ground[0]['snap']<9000 and 22600<ss[-1]['snap']<=24700
assert all(z['link']==0 and z['ignore']==0 for z in after_ground)
assert len({tuple(z['player'])for z in after_ground})==1
stop_line,end=one(r'^\[E0607 STOP\] time=(\d+) owner=178 gen=1 ok=(\d+) active=(\d+) audible=(\d+) newer=(\d+)$')
retired,ret=one(r'^\[E0607 RETIRE\] time=(\d+) owner=178 gen=1 state=(\d+) active=(\d+) audible=(\d+)$')
assert stop_line==timeline['stop']['line'] and retired==timeline['retire']['line'] and stop_line<retired
assert end.groups()[1:]==('0','1','1','1') and ret.groups()[1:]==('1','0','0') and end[1]==ret[1] and 17000<int(end[1])<19000
assert samples[-1][0]<stop_line<retired<items[-1]['line']
assert all(token in mission[i-1] for i,token in [(1660,b'"idle"'),(1661,b'"all done"'),(1662,b'"shakeout"'),(1663,b'"casual turn"')])
assert shared.splitlines()[317].strip()==b'case "step":' and b'isdefined(self.groundType)' in shared.splitlines()[318]
assert b'step_run_' in shared.splitlines()[319]
field=checked_source('script_fields')
assert 'if(runtime && !Q_stricmp(name,"groundtype"))' not in field
assert field.index('if(groundType){')<field.index('memcpy(&material,')<field.index('C1Surface14_Name(material)')<field.index('E641Read(level.time,')<field.index('*out=copy;',field.index('E641Read(level.time,'))
sound=owner_source('gsc_host/g_cod1_script_sound_notify_host')
assert sound.index('trap_SendServerCommand(0,command);')<sound.index('if(!GscSoundCurrent(&c)||gscTestQuake.sequence!=packet.sequence)')<sound.index('E641Alias(level.time,')
assert 'ground material configstring lookup unavailable' not in field
assert not matches('native actor field has no admitted readable provider .field=groundType')
assert surfaces and all(x['flushed']>=x['t'] for x in surfaces+aliases)
assert all(x['slot']==178 and x['generation']==1 and x['serial']==1 and x['runtime']==0 for x in surfaces)
assert not current and len(rejected)==len(failures)==len(shutdown)==1
assert len(surfaces)==2 and len(aliases)==4
value=surfaces[0]
assert [(e['slot'],e['seq'],e['alias'])for e in aliases]==[(543,1,'c47_fly_by'),(546,2,'parachute_land_player'),(178,3,'step_run_dirt'),(178,4,'step_run_dirt')]
sound_event=aliases[2]
actor_notes=[z for z in notes if z['slot']==178]
note,second=actor_notes[4:6]
assert 'payload=attach gun left status=1 wakes=2' in rows[second['line']-1]
assert b'hack_groundtype' in shared.splitlines()[320] and b'step_run_dirt' in shared.splitlines()[323]
for tick,ev,material,alias in zip((21250,22600),(note,actor_notes[8]),surfaces,aliases[2:]):
    assert [material[k]for k in ('t','cursor','material','type','value','flushed')]==[tick,178,0,0,'undefined',tick]
    assert [alias[k]for k in ('t','cursor','generation','flushed')]==[tick,178,1,tick]
    assert ev['line']<material['line']<alias['line']
assert sound_event['line']<second['line']<actor_notes[6]['line']<aliases[-1]['line']<ss[-1]['line']
assert failures[0][1].strip()=='ERROR: CoD script record lost its current owner'
assert not matches('CoD item link lost the current allocation')
assert anim.splitlines()[540].strip()==b'self.gun_on_ground delete();'
assert b'gun_pickup_left' in anim.splitlines()[535] and b'isdefined (self.gun_on_ground)' in anim.splitlines()[537]
assert b'guy.gun_on_ground = gun;' in anim.splitlines()[571] and b'gun linkto' in anim.splitlines()[576]
delete_run=runpy.run_path(str(source/'verify_delete.py'),run_name='verify')
proof=delete_run['record']
assert proof['sha256']==retained['console.log']['sha256']
effects['deletion']=proof
prev(639,'analyze.py')
x04=runpy.run_path(str(docs/'iteration-0639/analyze.py'),run_name='verify')
intervals=x04['analyze'](raw.decode('utf-8','replace').splitlines(),'E0641')
intervals['sha256']=pin(raw)['sha256']
assert json.loads(json.dumps(intervals))==read(w/'intervals.json')
effects['x01']=dict(classifications=dict(Counter(g['classification'] for g in intervals['groups'])),
    first_lines=intervals['paired_536_first_lines'],problems=intervals['problems'],
    issue_groups=sum(bool(g['issues']) for g in intervals['groups']),groups=len(intervals['groups']),
    digest=digest(w/'intervals.json'))
assert timeline['transaction']['line']==all_event('R204')[0]['line']
assert timeline['interval']['line']==matches(r'^\[X01\]')[0][0]
assert read(w/'owner-results.json')=={'supervisor':0,'timeline':0,'child':report['process']['exit_code'],'reaped':True,'status':'executed'}
retained['owner-results.json']=digest(w/'owner-results.json')
initial_transactions=[g for g in delete_run['ops'] if g[0]['t']==1150 and g[0]['slot']==536]
assert [g[0]['birth']for g in initial_transactions]==list(range(1,init[0][2]))
assert all([z['phase'] for z in g]==['request','death','validated','free','retired','result'] for g in initial_transactions)
assert all(g[-1]['ok']==1 and g[-1]['item']==0 and g[-1]['line']<init[0][0] and g[3]['live']==g[3]['linked']==0 for g in initial_transactions)
effects['early_reuse']=dict(slot=536,births=len(initial_transactions),next_birth=init[0][2],first_line=initial_transactions[0][0]['line'],last_line=initial_transactions[-1][-1]['line'])

assert proof['verified'] and proof['event']['line']==second['line']
assert proof['target'][-1]['line']<actor_notes[6]['line']
assert proof['target'][0]['slot']==547 and proof['target'][0]['birth']==1
assert proof['target'][1]['parent']==405
assert proof['first_subsequent_call']['t']==21900 and 21450<proof['first_subsequent_snapshot'][1]<=22150
assert all(f'payload=anim_gunhand = "{state}"' in rows[ev['line']-1] for state,ev in zip(('left','right'),actor_notes[6:8]))
assert proof['target'][-1]['line']<proof['first_subsequent_snapshot'][0]<proof['first_subsequent_call']['line']
assert proof['first_error_line']==rejected[0]['line']
assert len(intervals['groups'])==40 and not intervals['problems'] and not effects['x01']['issue_groups']
effects['x01']['subjects']=[536,537]
win=[]
for ev in actor_notes[-2:]:
    line=ev['line']+1
    assert rows[line-1].startswith('[X01] ')
    x=x04['parse'](rows[line-1][6:])
    assert [x[k] for k in ('t','frame','slot','birth','epoch','lease','tree','node','source','row','reg','token')]==[24700,471,178,1,1,1,1,912,912,8,3,913]
    assert x['old']=='3f7ffff5' and x['to']=='3f800000' and x['queued']==0 and x['count']==1 and x['index']==0
    win.append(dict(line=line,event=ev['line'],wakes=ev['wakes'],**x))
assert [(v['pass'],v['resume'],v['from'],v['leaf'],v['payload'],v['wakes'])for v in win]==[(0,1,'3f7ffff5',912,6,3),(1,0,'3f800000',0,0,0)]
select=checked_source('map_select')
generator=runpy.run_path(str(source/'observe.py'),run_name='verify')
assert select==generator['after']
assert select.index('static int ActorMapSelectGrant(')<select.index('E641Mark(3,14)')<select.index('e642Which=1,!!(!a->scriptedController.entered')<select.index('e642Which=7,!!(!ActorControllerFreshDomain(a)')<select.index('e642Which=9,!!(!ActorCriticalReady(l)')<select.index('f->identity!=o->treeOwnerIdentity')<select.index('E641Mark(3,21)')
def new_event(label):
    records=[]
    for line,m in matches(r'^\[E0642 '+label+r'\] (.*)'):
        d=delete_run['pairs'](m[1])
        assert all(type(v)==int for v in d.values())
        records.append(dict(d,line=line))
    if records:assert records[0]['line']==timeline[label.lower()]['line']
    else:assert label.lower() not in timeline
    return records
grant,=new_event('GRANT')
domain,=new_event('DOMAIN')
passes=new_event('PASS')
goals=new_event('GOAL')
assert not new_event('MODE')
assert len(passes)==len(replaced)==34
assert len({(v['slot'],v['t']) for v in passes})==len(passes)
for v in passes:
    pair_now,=[ev for ev in replaced if ev['t']==v['t'] and ev['slot']==v['slot']]
    assert v['line']<pair_now['line'] and v['queue']+1==pair_now['selected']
    assert v['assigned']==0 and v['flags']&0x10000==0
    assert (v['frame']*50+1150)==v['t']
subject=[q for q in passes if q['slot']==178]
assert [(q['t'],q['frame'],q['queue'],q['birth'],q['lease'])for q in subject]==[(18200,341,1,1,1),(20700,391,2,1,1)]
chronology=[]
for z,leaf,reg in zip(subject,[914,913],[1,2]):
    packet=[(number,x04['parse'](line[6:])) for number,line in enumerate(rows,1)
        if line.startswith('[X01] t=%d '%z['t']) and ' slot=178 ' in line]
    assert len(packet)==2
    (n,x),(nn,y)=packet
    assert n<nn<z['line'] and x['pass']==0 and y['pass']==1 and x['node']==y['node']==leaf
    assert x['reg']==reg and y['reg']==0 and y['queued']==leaf and x['count']==1 and y['count']==0
    assert x['lease']==y['lease']==z['lease']==x['birth']==y['birth']==z['birth']==1
    assert x['tree']==y['tree']==x['epoch']==y['epoch']==1
    chronology.append(dict(leaf=leaf,first=n,second=nn,queued=y['queued'],remaining=y['count'],grant=z['line']))
assert [grant[k] for k in ('t','slot','birth','epoch','lease','claim','first','frame','game','seen','next','tree','expected','select','stack','state','queue')]==[24700,178,1,1,1,1,7,471,490,490,0,1,1,3,1,4,0]
assert [domain[k]for k in ('t','slot','assignment','node','flags','mode','critical','ready','spawning','restarted')]==[24700,178,2,996,163840,0,0,1,0,0]
assert not domain['flags']&0x10000
assert [z['flags'] for z in subject]==[domain['flags']]*2
assert all([v[k]for k in ('t','slot','birth','epoch','lease')]==[grant[k]for k in ('t','slot','birth','epoch','lease')]for v in goals)
assert [(g['before'],g['assignment'],g['node'],g['changed'],g['placed'])for g in goals]==[(0,1,1007,1,0),(1,2,996,1,0)]
assert win[0]['line']<goals[0]['line']<goals[1]['line']<win[1]['event']
assert win[1]['line']<grant['line']<domain['line']<capture_refusal
assert len(goals)==2 and goals[-1]['node']==domain['node'] and goals[-1]['assignment']==domain['assignment']
assert all(v['t']<grant['t'] for v in queued if v['slot']==178)
# Compare all 19 input facts to the production expression, without invoking it again.
fun=choice[choice.index('static int ActorControllerFreshDomain(const cod1ActorRecord_t*a){'):]
fun=fun[:fun.index('\n}')]
terms=[x.strip()for x in fun.split('return ',1)[1].rstrip(';').split('&&')]
assert terms==['m->initialized','m->serial==a->serial','!m->mounted','!m->requestedGun.epoch','!m->occupiedGun.epoch',
    '!m->pendingOwnerNotify','!m->pendingStateNotify','!m->pendingStand','m->blocker1164Known','!m->blocker1164',
    'm->claimedNode40Known','!m->claimedNode40','!a->motion.active','!a->goal.assigned','a->dataInitialized',
    'a->nativeDataInitialized','a->alive','a->defaults.pathWords[(0x6f4-0x374)/4]==0','(a->defaults.pathWords[(0x6f8-0x374)/4]>>16)==0']
d0=domain
accepted=[d0['init'],d0['tm']==d0['actor'],not d0['mounted'],not d0['requested'],not d0['occupied'],
    not d0['notify'],not d0['pending'],not d0['stand'],d0['bk'],not d0['blocker'],d0['ck'],not d0['claimed'],
    not d0['active'],not d0['assigned'],d0['data'],d0['native'],d0['alive'],not d0['path'],not d0['path2']]
assert len(terms)==len(accepted)==19
assert [j for j,z in enumerate(accepted,1) if not z]==[14] and domain['assigned']==1
assert terms[13]=='!a->goal.assigned'
where_goal=checked_source('goal')
assert where_goal.index('goal.assignment=old.assignment+1;')<where_goal.index('cod1Actors[lease.actorIndex].goal=goal;')<where_goal.index('[E0642 GOAL]')
assert checked_source('placed_init').count('if(o->kind==C1CTRL_SELECT&&!ActorMapSelectGrant(o,1))return 0;')==1
assert earlier['failed']['tick']==grant['t'] and earlier['failed']['slot']==grant['slot']
effects['selection_proof']=dict(grant=grant,domain=domain,passes=passes,subject=chronology,committed_goals=goals,
    terms=len(terms),only_disagreement=14,guard=generator['terms'][6],condition=terms[13],
    mode_store_observed=False,transition_completed=False,evaluation=read(source/'ORDER.json'))
reason,why=one(r'^\[Campaign\] map Actor controller refused: line 0: controller select prefix refused:\s*$')
fail=rejected[0]
assert [fail[k]for k in ('t','slot','phase','select')]==[24700,178,'prefix',21]
assert all(v==0 for k,v in fail.items() if k not in ('t','slot','line','phase','select'))
assert win[0]['line']<win[1]['event']<win[1]['line']<capture_refusal<fail['line']<reason<failures[0][0]<shutdown[0]
assert not any(rec[1]==178 and rec[0]>win[0]['event']for rec in init)
effects['last_interval_178']=win
effects.update(controller=dict(slots=[536,537],clips=list(first_clips.values()),serials=[3,4],tick=1200,
    point_query_returned=True,enemy_is_player=True,retained=True,attempts=[1,2],raw_first_four=3845,
    contact_slot=214,contact_generation=1,inline=33,map_record=entities.index(damage_row),damage_type=damage_row['classname'],
    team_mask=0x40000,sampled_pairs=len(touches),matched=[0,0],masks_completed=True,first_frontier=5,
    successful_replacements=len(verified),last_replacement=max(z['tick']for z in verified),
    script_listener='trigger',actor_event='touch',final_actor=178,final_brush=213,final_model=32,
    item_slot=547,item_generation=1,parent=405,named=True,first_pair=8400,last_pair=18350,paired=len(items),link_samples=len(links),
    end_events=[18200,20700,24700,24700],step=21250,clips_final=[914,913,912]),
    opening_ambient=dict(line=opening,accepted=True,loop=True,cg_time=int(evt[1]),gain=0.5,fade=int(evt[5])),
    scripted_sample=dict(line=sample,owner=178,active=True,cg_time=int(sample_evt[1]),audible_flag=True,
        sampled=[int(m[1]) for _,m in samples],stop_line=stop_line,cg_stop=int(end[1]),stop_result=int(end[2]),
        retired_line=retired,retired_active=False,retired_audible=False,isolated_output_verified=False))
effects.update(ground_read=dict(tick=note['t'],slot=value['slot'],generation=value['generation'],serial=value['serial'],
    material=value['material'],vm_type=value['type'],undefined=True,step_command=sound_event['alias'],same_tick=True,
    branch_distinguished=False,client_playback_measured=False,subsequent_note='attach gun left',next_note_tick=second['t']))
result.update(status='PATHFINDER_ORDERED_GRANT_REFUSED_AFTER_TWO_COMMITTED_NODE_GOALS',pathfinder=effects,first_failure_changed=False,diagnostic_output=audio,
    complete_mission=False,observed_source=pair['observed_source']['after'],observer_cgame_module_observed=True,
    failed=dict(line=fail['line'],text=rows[fail['line']-1].strip(),tick=24700,slot=178,phase='prefix',select=21,
        branch='ActorMapSelectGrant',exact_predicate=True,claim=1,first=7,guard='ActorControllerFreshDomain',condition='!a->goal.assigned',assignment=2,node=996,capture_line=capture_refusal,reason_line=reason,
        terminal=failures[0][0],error=failures[0][1].strip(),shutdown=shutdown[0]),
    stop='controlled shutdown after the controller select prefix refusal')
if source.resolve()==w and not (w/'ENTRY.json').exists():put(w/'ENTRY.json',result)
assert read(w/'ENTRY.json')==json.loads(json.dumps(result))
assert read(source/'ENTRY.json')==read(w/'ENTRY.json')
print(result['status'],seen,effects['map_coverage'],estimate('fields','late'),estimate('map','main'))
