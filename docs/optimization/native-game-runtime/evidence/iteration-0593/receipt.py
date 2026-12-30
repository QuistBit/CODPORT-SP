"""Verify an owned native campaign run locally without embedding user assets."""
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
w=root/'iteration-0593'
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0595' and trial=='e0595-natural-entry'
game=root/pair['game_iteration']
assert game.parent==root and game.name=='iteration-0592'
approved=previous(592,'BUILD_INPUTS.json')
assert pair['candidate']==approved['source']['after']['sha256']
assert read(game/'BUILD_INPUTS.json')==approved and pair['overlay']==read(w/'observer/overlay.json')
assert pair['overlay']['before']==approved['source']['after']
assert len(pair['overlay']['changes'])==5
assert [pair['targets'][n]['tu'] for n in ('cgame','ui')]==[33,10]
assert [pair['targets'][n]['warnings'] for n in ('cgame','ui')]==[3,0]
assert 'GAME=85 CGAME=61 player=1568 usercmd=40' in (w/'ABI_PAIR.txt').read_text('utf-8-sig')
for f in ('observer.py','inputs.py','controls.py','build.cmd','live.py','QUESTION.txt','PAIR.json','ABI_PAIR.txt','receipt.py'):
    assert lf(source/f).rstrip()==lf(w/f).rstrip(),f
for name,x in pair['targets'].items():
    deps=read(w/(name+'-inputs.json'))
    assert pin(json.dumps(deps,sort_keys=True,separators=(',',':')).encode())==x['revision_aware_inputs']
    for k,h in deps.items():
        path=w/'observer/obj/inputs'/k if k in pair['overlay']['changes'] else game/'candidate-src'/k
        assert digest(path)==h,k
    for k,h in pair['overlay']['changes'].items():
        if k.startswith('src/'+name+'/'):assert k in deps and deps[k]==h
r=read(rdir/'report.json')
snap=[json.loads(line) for line in (w/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed'
assert r['status']=='executed' and r['experiment']==pair['experiment'] and r['source_head']==pair['parent']
assert r['production_src_tree']=='3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='training'
assert r['command'][-2:]==['+spmap','training'] and r['command'].count('+spmap')==1
assert r['settings']['cg_e0330Route']=='maps/training.bsp'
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
    if name in ('WolfSP.exe','qagamex86.dll'):assert h==approved['artifacts'][name]
    else:assert digest(w/'observer/bin'/name)==h
for item in snap[1:-1]:
    assert item['status']=='running' and item['owner']==r['owner']
    modules={x['module']:x['sha256'] for x in item['loaded_modules']['modules']}
    for name in ('qagamex86.dll','uix86.dll','cgamex86.dll'):
        assert modules[name]==inputs[name]['sha256']
controls=w/'controls'
record=read(controls/'inputs.json')
rebuilt=runpy.run_path(str(source/'controls.py'),run_name='verify')['compose'](trial)
assert record['trial']==trial and record['changes']==['range_driver.py','send_route_step.py']
assert set(record['generated'])==set(rebuilt)
for k,raw in rebuilt.items():
    assert (controls/k).read_bytes()==raw and pin(raw)['sha256']==record['generated'][k]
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
states={}
for i,m in matches(r'^\[E0330 OBJ\] seq=(\d+) index=(\d+) state=(\d+) '):
    seq,index,value=map(int,m.groups())
    x=states.setdefault(str(index),[])
    if not x or x[-1][2]!=value:x.append((i,seq,value))
assert [states[str(k)][-1][2]for k in range(1,4)]==[3,3,3]
retained={f.name:digest(f) for f in [console,rdir/'report.json',w/'plan.txt',w/'driver-first.txt',w/'driver-first.err',w/'run.err',controls/'inputs.json',*sorted(controls.glob(trial+'-*.log'))]}
result=dict(experiment=pair['experiment'],parent=pair['parent'],source_set=approved['source']['after'],candidate_build=pair['game_iteration'],
    active_src=r['production_src_tree'],runtime_inputs=inputs,checks=checks,reaped=True,termination=r['termination_reason'],
    module_observations=len(snap)-2,maps=maps,starts=starts,stock_buttons=buttons,states=states,
    private_hashes=retained,performance_measured=False)
assert maps==['training'] and starts==[(1464,950)] and buttons==[1592]
assert not matches(r'^ERROR:|^----- Server Shutdown|^\[E0595 SCENE\]')
assert (w/'driver-first.txt').read_text('utf-8-sig').splitlines()==[
    'Starting gate, ordinary input','Completed driver stage gate exit=0',
    'Starting course, ordinary input','Completed driver stage course exit=1']
assert (controls/(trial+'-course.log')).read_text('utf-8-sig').splitlines()[-1].endswith('GAME reported a frame failure before the expected snapshot')
assert [states[str(k)][-1][1:] for k in range(1,5)]==[(62,3),(75,3),(95,3),(95,4)]
arrival,m=one(r'^\[Lawrence route\] owner=220/1 tick=73850 .*arrived=1 notified=15 ')
command,m=one(r'^\[Foley private\] GscTestTurretActorInvoke typed host refused request=(\d+) actual=(\d+) method=(\d+) node=(\d+) reason=generic core line=(\d+)$')
request,actual,method,node,core=map(int,m.groups())
assert (request,actual,method,node,core)==(73000,73950,9,282,771)
assert request+starts[0][1]==actual
phase,m=one(r'^\[native frame\] tick=73950 failed phase=1$')
failed,m=one(r'^\[GSC R77\] frame failed: line 1062: .*slot=220 generation=1 method=9 ordinal=282 .*generic core line=771 \[animscripts/setposemovement::CrouchRunToProne/7501\]')
assert buttons[0]<arrival<command<phase<failed==4248
assert not matches(r'^\[GSC R77\] start failed:')
host=game/'candidate-src/src/game/gsc_host'
def body(n):return (host/('g_cod1_'+n+'.inc')).read_text('utf-8-sig')
generic=body('actor_generic_host')
line=generic.splitlines()[core-1]
assert 'if(ActorFaceClockSelected(lease.actorIndex)&&stage.tick!=now)' in line
assert 'stage.tick>now||stage.revision==UINT64_MAX' in generic
assert 'const int animationCommand=user&&(mutate==ActorGenericMutate||mutate==ActorScriptedMutate||mutate==ActorFaceMutate);' in generic
assert 'ActorProneFence,m,ActorProneApply,&v))goto done;' in body('actor_active_prone')
assert 'G_Cod1ActorBootstrapReadCommittedDelete' not in body('actor_delete_receipts')
assert 'instructorDeleteTransaction' not in body('training_turret_host')
assert 'q.now_ms=t.actual;' in body('training_turret_host')
assert 'GscTestDrop();' in (host/'g_cod1_gsc_test.c').read_text('utf-8-sig').split('G_Printf("[GSC R77] frame failed:')[1]
chart=previous(336,'PATCH_COMPATIBILITY.json')
patches=chart['campaign_sequence']
assert [Path(x['patch']).name for x in patches]==['prone-command.patch','course-retirement.patch']
old=previous(336,'NATURAL_CAMPAIGN.json')['e0330-full-continuous']
assert old['maps']==['training','us_intro','pathfinder'] and len(old['authored_sounds'])==20
assert b'ActorProneApply,&v,!frame' in prev(331,'prone-command.patch')
assert b'instructorDeleteTransaction' in prev(334,'course-retirement.patch')
result.update(status='TRAINING_COURSE_UPDATE_PRONE_REFUSED',completed_training=False,briefing=False,pathfinder=False,
    failed=dict(physical_ms=actual,logical_ms=request,session_origin=starts[0][1],request_time_matches=True,
      phase=1,slot=220,generation=1,method=method,leaf=node,script_line=1062,pc=7501,core_line=core,
      route_line=arrival,command_line=command,failure_line=failed,selected_tree_older_inferred=True,
      tree_tick_not_measured=True,missing_command_class=True,clip_restart_not_measured=True),
    previous_campaign_patch_hashes=[pin(prev(331,'prone-command.patch')),pin(prev(334,'course-retirement.patch'))],
    instructor_retirement_not_reached=True)
put(w/'ENTRY.json',result)
print(maps,starts,buttons,failed,result['status'])
