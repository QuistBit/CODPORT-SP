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
w=root/'iteration-0602'
origin=root/'iteration-0593'
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0604' and trial=='e0604-placed-controller'
game=w
approved=read(w/'BUILD_INPUTS.json')
assert pair['candidate']==approved['source']['after']['sha256']
assert approved['components']['plain']['output']==approved['components']['asan']['output']
before=previous(601,'ENTRY.json')
assert pair['previous']==before['source_set']==approved['source']['before']
assert before['failed']['helper']=='ActorControllerMapCapture'
assert {k for k in pair['artifacts'] if pair['artifacts'][k]!=before['runtime_inputs'][k]}=={'qagamex86.dll'}
for f in ('inputs.py','observe.cmd','live.py','LIVE_QUESTION.txt','PAIR.json','ABI_OBSERVER.txt','receipt.py'):
    assert lf(source/f).rstrip()==lf(w/f).rstrip(),f
r=read(rdir/'report.json')
snap=[json.loads(line) for line in (w/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed'
assert r['status']=='executed' and r['experiment']==pair['experiment'] and r['source_head']==pair['parent']
assert r['production_src_tree']=='3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='pathfinder'
assert r['command'][-2:]==['+spmap','pathfinder'] and r['command'].count('+spmap')==1
assert r['settings']['s_e0331Pcm']=='1'
assert r['settings']['ui_e0337ClickPregame']=='1' and r['settings']['sv_fps']=='20'
assert r['termination_reason']=='owned deadline'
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
    elif name=='WolfSP.exe':assert h==digest(root/'iteration-0596/pcm/bin/WolfSP.exe')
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
stderr=(w/'run.err').read_text(encoding="utf-8-sig",errors="replace")
assert "(read_commands)" in stderr and "PermissionError: [Errno 13]" in stderr
orders=rdir.with_name(trial+'-commands')
recent=sorted(orders.glob('*.cmd'))[-2:]
assert [f.read_bytes() for f in recent]==[b'status',b'stop'] and recent[0].name in stderr
assert r['process']['exit_code']==1 and budget==8400 and budget<=r['process']['wall_seconds']<budget+5
result['command_reader']=dict(eof=False,read_error=13,operation='status',subsequent_stop_confirmed=False,
    later_orders=[digest(f) for f in recent],game_exit=r['process']['exit_code'])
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
        data={k:(list(map(float,v.split(','))) if k=='pos' else int(v))for k,v in (w.split('=',1) for w in m[1].split())}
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
assert len(ss)==32 and all(row['ui']==0 and row['fog']==1 and row['state']==4 and row['org']==row['key']==1 for row in ss)
assert not any(row['flight'] for row in ss)
prior=previous(600,'ENTRY.json')
old_delta=prior['failed']['adjacent_client_snapshot']-prior['starts'][0][1]
new_delta=ss[-1]['snap']-starts[0][1]
assert (old_delta,new_delta)==(6900,6900)
events=[(i,int(m[1]),int(m[2]),int(m[3])) for i,m in matches(r'^\[GSC R86\] entity event entity=(\d+) generation=(\d+) name=trigger awakened=(\d+)$')]
assert [z[1:] for z in events]==[(283,1,1),(282,1,1)]
fail,why=one(r'^\[GSC R77\] frame failed: (.*)')
assert why[1]=='line 1568: loop sound transaction refused or owner changed: loop sound prepare refused: allocation/Session/registry/resource admission changed [maps/pathfinder::piss/4330]'
post_trigger=prefix('[Foley private] original scripted init returned slot=178 gen=1 ordinal=914 admitted=1 argc=4')
assert events[1][0]<post_trigger<fail
assert not matches('frame failed: line 24:|init rejected ActorControllerMapCapture|start failed: placed currentstate')
assert not matches('entity target/targetname metadata is read-only|frame failed: line 2519:|weapon classname refused:|spawn native dispatch: R84')
owner=one(r'^ERROR: CoD script record lost its current owner')[0]
shutdown=one('^----- Server Shutdown -----')[0]
assert ss[-1]['line']<events[0][0]<events[1][0]<fail<owner<shutdown
fx=matches(r'^CoD1 SCRIPT_FX_R115: definition refused ')
save=matches(r'^CoD1 save refused: GSC VM/Session state is not serialized')
ambient=one(r'^CoD1 ambience: sound engine refused opening track')[0]
assert len(fx)==14 and len(save)==3 and ambient<fail
with zipfile.ZipFile(assets/'pak4.pk3') as z:
    anim=z.read('maps/_anim.gsc')
assert pin(anim)['sha256']=='47ff164b8e5e3f65100129fd904058434bca13ec10eabc2f0216f5de07e879b7'
assert b'spawn (getWeaponClassname (guy.weapon)' in anim.splitlines()[569]
assert b'gun_leave_behind' in mission[1551]
assert b'preSpawnAlive' in mission[102] and b'spawnTrigger.target = "null";' in mission[2518]
assert b'waittill' in mission[2520]
assert b'gun.origin = self gettagOrigin' in anim.splitlines()[572]
assert b'gun.angles = self gettagAngles' in anim.splitlines()[573]
assert b'gun linkto' in anim.splitlines()[576]
assert b'guy animscripts\\shared::putGunInHand ("none");' in anim.splitlines()[585]
with zipfile.ZipFile(assets/'pak5.pk3') as z:
    shared=z.read('animscripts/shared.gsc')
assert pin(shared)['sha256']=='f44705b1df96f7697cf589bcd2b766819d694fe733453cde8fb95784115ac1ef'
assert b'hand == self.anim_gunHand' in shared.splitlines()[23] and b'weaponModel == self.anim_gunInHand' in shared.splitlines()[23]
assert not before['starts'] and before['experiment']=='E0603'
assert b'ai playloopsound ("Pissing_Guy");' in mission[1567]
assert b'waittill ("stop trigger")' in mission[1572]
assert list(map(int,late.groups()))==prior['pathfinder']['owners_dynamic_links_traces_blocked_tick']
effects.update(actor_script=pin(shared),after_shared=True,placed_init_returned=True,post_trigger_return=post_trigger)
effects.update(animation_script=pin(anim),after_spawn=True,actual_class_recorded=False,tag_coordinates_measured=False)
effects.update(first_client_delay=ss[0]['snap']-starts[0][1],last_client_delay=new_delta,previous_last_client_delay=old_delta,
    post_draw=ss,objective='PATHFINDER_OBJ0',snapshots=len(ss),triggers=events,fx_refusals=len(fx),save_refusals=len(save),
    ambience_refused=ambient,metadata_refusal_repeated=False,exact_assignment_traced_in_live_run=False,plane_present_in_snapshots=False)
result.update(status='PLACED_CONTROLLER_PASSED_THEN_LOOP_SOUND_PREPARE_REFUSED',pathfinder=effects,first_failure_changed=True,
    accept_for_preview=False,failed=dict(log_line=fail,script='maps/pathfinder.gsc',script_line=1568,helper='PlayLoopSound',phase='prepare',
    reason_not_discriminated=True,owner_error=owner,shutdown=shutdown,adjacent_client_snapshot=ss[-1]['snap']))

for f in ('footprint.c','footprint.cmd','footprint.py','footprint.json'):
    assert lf(source/f).rstrip()==lf(w/f).rstrip(),f
layout=read(w/'footprint.json')
assert layout=={"field":456,"value":280,"containers":52224,"entries":1736704,"task":14760,"results":476808,"classic":11776,"min_fields":256,"max_fields":8192}
min_bytes=layout['value']+layout['containers']+layout['entries']+layout['min_fields']*layout['field']
assert min_bytes==1905944
graph=prefix('[GSC R110] pre-player graph published receipt=1 nodes=1057 links=5655 BeginRefs=8;')
reference=previous(600,'ENTRY.json')['pathfinder']['owners_dynamic_links_traces_blocked_tick']
assert reference==[536,3,5655,16965,20,1150]
refs=8
traces=reference[3]
scans=2*(2+2*refs)*4
assert scans==144 and min_bytes*scans*traces==4656144954240
result['layout_estimate']=dict(storage_width_min=min_bytes,abi=layout,references=refs,graph_line=graph,checks_per_trace=scans,
    previous_full_trace_count=traces,bytes_per_operand_if_complete=traces*scans*min_bytes,
    basis='E0602 complete count; E0604 placed source and x86 layout; no traffic or CPU measurement',excludes_retained_tasks=True)

study=read(w/'OWNER_STUDY.json')
assert study['source_set']==approved['source']['after']
assert study['baseline']['checks'][-1]['full_checks']==scans
assert study['baseline']['native_comparison']==dict(calls=300,states=35,failures=75,stale=10)
result['layout_estimate']['controlled']=study['baseline']['checks']
if source.resolve()==w and not (w/'ENTRY.json').exists():put(w/'ENTRY.json',result)
assert read(w/'ENTRY.json')==json.loads(json.dumps(result))
print(result['status'],len(ss),events,fail,owner,shutdown)
