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
w=root/'iteration-0601'
origin=root/'iteration-0593'
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0603' and trial=='e0603-placed-entry'
game=w
approved=read(w/'BUILD_INPUTS.json')
assert pair['candidate']==approved['source']['after']['sha256']
assert approved['components']['plain']['output']==approved['components']['asan']['output']
before=previous(600,'ENTRY.json')
assert pair['previous']==before['source_set']==approved['source']['before']
assert before['failed']['script_line']==24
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
    elif name=='WolfSP.exe':assert h==digest(root/'iteration-0596/pcm/bin/WolfSP.exe')
    else:assert digest(origin/'observer/bin'/name)==h
seen=[]
assert r['process']==snap[-1]['process'] and digest(rdir/'report.json')['sha256']==snap[-1]['report']['sha256']
assert all(a['elapsed_seconds']<b['elapsed_seconds'] for a,b in zip(snap[1:-2],snap[2:-1]))
for n,item in enumerate(snap[1:-1]):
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
    private_hashes=retained,performance_measured=False,full_transition=False,natural_entry_before=previous(596,'ENTRY.json')['natural_entry'])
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
    'CL_InitCGame:')]
assert pf_steps==sorted(pf_steps),pf_steps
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
assert maps==['pathfinder'] and not starts and len(buttons)==1
prepared=prefix('[Campaign] prepared 288 ordinary BSP script fields')
rejection=prefix('[Foley private] init rejected ActorControllerMapCapture(o)')
failure=prefix('[GSC R77] start failed: placed currentstate callback failed or retired')
assert pf_steps[-1]<prepared<rejection<failure<buttons[0]
assert rejection==prepared+1 and failure==rejection+1
assert not matches(r'^(?:level.script: pathfinder|\[GSC R203\] ACTOR_PREFIX_COMPLETE|\[Campaign\] late owners=|\[GSC R77\] frame failed:)')
assert not matches(r'^\[GSC R86\] entity event .* name=trigger awakened=')
ss=scenes(buttons[0])
assert len(ss)==96 and all(row['ui']==0 and row['fog']==0 and row['state']==-1 and row['key']==row['org']==0 for row in ss)
assert (ss[0]['snap'],ss[-1]['snap'])==(1300,24050)
assert not matches(r'^CoD1 SCRIPT_FX_R115: definition refused |^CoD1 save refused: GSC VM/Session state is not serialized')
assert before['failed']['actual_undefined_operand_unknown'] and before['experiment']=='E0602'
assert approved['observed']['bsp_guards']==26 and approved['observed']['loader_guards']==14
p=w/'candidate-src/src/game/gsc_host'
def current(name):
    rel='src/game/gsc_host/'+name
    path=p/name
    stamps=read(w/'game-inputs.json')
    assert digest(path) in stamps.values(),rel
    return path.read_text('utf-8-sig')
c=current('g_cod1_actor_placed_init.inc')
control=current('g_cod1_actor_scripted_controller.inc')
assert 'o->context!=f||o->current!=ActorSpawnControllerCurrent' in c
assert 'ActorControllerInitReturnSelected(NULL,&q,error,cap,ActorPlacedControllerCurrent,f,2)' in c
assert 'C1ObserveInit("ActorControllerMapCapture(o)",ActorControllerMapCapture(o))' in control
assert control.index('ActorControllerMapCapture(o)')<control.index('ActorControllerInitClock(o)')
src_bank=prefix('[Actor catalog] resources=1 peer=1 verified=1 mapProgram=1 legacy=0 clips=782')
assert src_bank<pf_steps[2]
orig=read(w/'ORIGINAL.json')
for k,v in orig['assets'].items():
    with zipfile.ZipFile(assets/('pak5.pk3' if k.startswith('animscripts') else 'pak4.pk3')) as z:
        assert pin(z.read(k))=={key:v[key] for key in ('sha256','bytes')}
effects=dict(ordered=pf_steps,vehicle_catalog=vehicle_prefix,ordinals=len(ordinals),map_bank=src_bank,fields_prepared=prepared,
             client_observer=digest(draw),post_draw=ss,objective=None,snapshots=len(ss),triggers=[],actual_script_start=False,
             pixels_read_back=False,complete_pathfinder=False,comparison_with_retail=False)
result.update(status='PLACED_INIT_RETURNED_THEN_CONTROLLER_MAP_CAPTURE_REFUSED',
    pathfinder=effects,first_failure_changed=True,earlier_than_previous=True,accept_for_preview=False,
    failed=dict(log_line=failure,rejected_line=rejection,phase='placed currentstate callback',
                helper='ActorControllerMapCapture',script_line=None,main_not_started=True,root_error_repeated_testable=False))
if source.resolve()==w and not (w/'ENTRY.json').exists():put(w/'ENTRY.json',result)
assert read(w/'ENTRY.json')==json.loads(json.dumps(result))
print(result['status'],len(ss),rejection,failure,buttons[0])
