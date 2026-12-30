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
w=root/'iteration-0642'
origin=root/'iteration-0605'
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0644' and trial=='e0644-retained-goal'
approved=read(w/'BUILD_INPUTS.json')
assert pair==approved and pair['candidate']==approved['observed_source']['after']['sha256']
ground_base=previous(636,'BUILD_INPUTS.json')
base=previous(641,'BUILD_INPUTS.json')
before=previous(605,'ENTRY.json')
assert pair['previous']==before['source_set']['sha256']
assert approved['source']['before']==approved['source']['after']==base['source']['after']
earlier=previous(640,'ENTRY.json')
assert earlier['source_set']==base['source']['before'] and approved['observed_source']['before']==base['source']['after']
assert earlier['failed']['select']==21 and earlier['failed']['tick']==24700 and earlier['failed']['slot']==178
assert approved['game']['linked_old_objects']==57 and len(approved['game']['compiled'])==3
assert read(source/'REVIEW.json')==read(w/'REVIEW.json')
assert not approved['source']['changes'] and approved['game']['source']==approved['observed_source']
assert before['failed'] is None and not before['pathfinder']['ambience_refused']
assert {k for k in pair['artifacts']if pair['artifacts'][k]!=before['runtime_inputs'][k]}=={'qagamex86.dll','WolfSP.exe'}
for f in ('inputs.py','live.py','LIVE_QUESTION.txt','PAIR.json','ABI_OBSERVER.txt','receipt.py','observe.py','post.inc','queue.inc','gate.inc','REVIEW.json','prepare.py','timeline.py','motion-m07/observe.py','motion-m07/pins.json','x07/oracle.py','x07/inputs.json','game.py','source.json','BUILD_INPUTS.json'):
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
    ambience_refused=[a for a,_ in ambient],old_failure_reached=False,exact_assignment_traced_in_live_run=True,input_tested=False)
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
assert all(not matches(x) for x in (r'^\[M07 LIMIT\]',r'^\[E0644 LIMIT\]',r'^\[X01 ',r'^\[E064[12] '))
assert base['observed']['event']['preserved']==10 and base['observed']['event']['closed']==12
m=runpy.run_path(str(w/'motion-m07/observe.py'),run_name='verify')
parts=[]
vm=[]
for n,s in enumerate(rows,1):
    if '[M07 ' not in s:continue
    assert s.startswith('[M07 ')
    value=m['parse'](s)
    assert 'limit' not in value
    record=dict(logline=n,**value)
    if value['tag']=='V':
        vm.append(record)
    else:
        parts.append(record)
def triple(i):
    a=parts[i:i+3]
    assert len(a)==3 and [q['tag'] for q in a]==['I','P','A']
    assert [q['logline'] for q in a]==list(range(a[0]['logline'],a[0]['logline']+3))
    assert len({(q['id'],q['stage']) for q in a})==1
    return {q['tag']:q for q in a}
assert len(parts)%3==0
groups=[triple(j) for j in range(0,len(parts),3)]
def records(label):
    output=[]
    for i,match in matches(r'^\[E0644 '+label+r'\] (.*)'):
        row={'logline':i}
        for word in match[1].split():
            key,eq,number=word.partition('=')
            assert eq and key not in row and re.fullmatch(r'-?\d+',number)
            row[key]=int(number)
        output.append(row)
    return output
ctrl=records('CTRL')
resumed=records('RETURN')
negative=records('REFUSE')
failures=[(i,m.group())for i,m in matches(r'^\[GSC R77\] (?:frame|start) failed:.*|^ERROR: .*')]
shutdown=[i for i,m in matches('^----- Server Shutdown -----')]
def expect(record,/,**facts):
    for k,v in facts.items():assert record[k]==v,(k,record[k],v)
def vector(row,name):
    f=[row[name+k]['value'] for k in 'XYZ']
    assert all(map(math.isfinite,f))
    return f
def absent(record,*keys):
    expect(record,**dict.fromkeys(keys,0))
for k,vs in [('identity',parts),('position',parts[1:]),('node_vm',vm),('ctrl',ctrl),('return4',resumed),('refuse',negative)]:
    if vs:assert timeline[k]['line']==vs[0]['logline']
    else:assert k not in timeline
assert len(shutdown)==1 and timeline['shutdown']['line']==shutdown[0] and len(failures)>=1
review=read(w/'REVIEW.json')
assert all(pin(lf(source/f))['sha256']==h for f,h in review['files'].items())
assert review['motion']=='1bed23440e8760b2aca96b150837749b31618d08' and review['animation']=='11a00fc7d801561f027b72873347ed7ce258e7c7'
assert all(b'setgoalnode' in mission[n-1] for n in (1666,1670))
assert b'wait' not in b''.join(mission[1665:1670]) and b'wait (10)' in mission[1670]
assert any(b'target' in ll for ll in mission[1666:1669])

checked={}
def actor_src(name):
    key='src/game/gsc_host/g_cod1_'+name+'.inc'
    f=w/'candidate-src'/key
    checked[key]=digest(f)
    assert checked[key]==approved['observed_source']['changes'][key]
    return f.read_text('utf-8-sig')
def ordered(s,*tokens):
    past=-1
    for t in tokens:past=s.index(t,past+1)
f=actor_src('turret_host').split('int FoleyPrivateQueuedController(',1)[1]
ordered(f,'!ActorGoalLease(ref,&lease)','!ActorScriptedClockSelected(lease.actorIndex)',
    'scriptedAux.prefix!=FRESH_PREFIX_QUEUE_COMMITTED','!a->scriptedController.selectionSerial',
    'a->scriptedController.currentSource==1||a->scriptedController.currentSource==2',
    '[E0644 RETURN]', 'if(!a->scriptedController.entered||a->scriptedController.invalid||a->scriptedController.resumed4||',
    'a->scriptedController.actorSerial!=lease.serial','a->turretMount.currentTop!=1',
    'a->turretMount.currentStack[1]!=9)return -1;')
ordered(actor_src('actor_map_ready'),'int G_Cod1MapControllerReady(',
    '!G_Cod1EntitySameAllocation','!ActorGoalLease','f->gameFrame!=level.framenum','f->frame!=generation','if(!f->done)return 0;',
    'ready=FoleyPrivateQueuedController(', 'return ready==1&&serial!=row->lease.serial?-1:ready;')
ordered(actor_src('map_controller_frame'),'static int GscMapControllerFrames(','int ready=G_Cod1MapControllerReady(',
    '[E0644 REFUSE]','E0644ControllerEvidence(&row.lease,c->q.generation,ready,NULL);','if(ready<0)return 0;',
    'if(!gsc_session_r243_controller_prefix(', 'E0644ControllerEvidence(&row.lease,c->q.generation,ready,&run);')

assert len(vm)==2 and len(groups)==5
for v,(script_line,node) in zip(vm,[(1666,1007),(1670,996)]):
    expect(v,logical=23550,clock=471,runtime=1,epoch=1,slot=178,birth=1,ne=1,ng=1,node=node,line=script_line,
           task=606,main=706,receipt=35,selection=3,lease=1)
    assert v['logical']+starts[0][1]==24700
    assert v['task']!=v['main']
assert vm[0]['logline']<groups[0]['I']['logline']<groups[1]['A']['logline']<vm[1]['logline']<groups[2]['I']['logline']<groups[3]['A']['logline']
first_goal=[92.,750.,40.]
last_goal=[1253.,950.,103.]
def fp(keys):return list(struct.unpack('>fff',bytes.fromhex(keys)))
position=fp('43180178 4484af69 41b379a2')
raw_goal=fp('43690000 448ce000 40abc3e0')
expected_goals=[[0.]*3,first_goal,first_goal,last_goal,last_goal]
for n,(g,(seq,stage,number,node)) in enumerate(zip(groups,[(1,0,0,0),(1,1,1,1007),(2,0,1,1007),(2,1,2,996),(2,2,2,996)])):
    i,p,a=[g[k]for k in 'IPA']
    expect(i,id=seq,stage=stage,t=24700,game=490,clock=471,tick=24700,opened=int(stage!=2),done=int(stage==2),
           epoch=1,slot=178,birth=1,lease=1,actor=0,sent=0,assigned=int(n!=0),assignment=number,changed=int(n!=0),
           ne=int(n!=0),ng=int(n!=0),node=node,stationary=0,runtime=1,init=101)
    assert vector(p,'world')==vector(p,'native')==position
    assert vector(p,'goal')==expected_goals[n] and vector(p,'raw')==raw_goal
    assert p['yaw']['value']==(66.0 if n==0 else -1.0)
    assert p['radius']['value']==512. and p['square']['value']==512.**2
    expect(p,inRange=1)
    absent(p,'path','cursor','claim','chain','destination','active','moving','arrived','blocked','adopted','notified','route','length','next')
    expect(a,source=4,selection=3,selectedFrame=391,depth=1,queue=0,record=1,clip=912,end=0,queued=0,tree=1,leaseMatch=1,
           bound=1,boundReg=3,boundGen=8,leaf=912,present=1,row=6,generation=8,reg=3,flags=163840,mode=0)
    assert all(a[k]['value']==1. for k in ('phase','weight','target'))
for label in 'IPA':
    def retained_fields(row):return {k:v for k,v in row[label].items()if k not in ('id','stage','logline','opened','done')}
    assert retained_fields(groups[1])==retained_fields(groups[2])
    assert retained_fields(groups[3])==retained_fields(groups[4])
distances={key:{axes:round(math.dist(position[:n],vec[:n]),6) for n,axes in [(2,'xy'),(3,'xyz')]}for key,vec in
           [('raw',raw_goal),('first',first_goal),('last',last_goal)]}
for axis in ('xy','xyz'):
    assert 0<distances['raw'][axis]<distances['first'][axis]<512<distances['last'][axis]
assert len(ctrl)==5 and len(resumed)==len(negative)==1
assert groups[3]['A']['logline']<ctrl[0]['logline']<groups[4]['I']['logline']<groups[4]['A']['logline']<ctrl[1]['logline']
for j,row in enumerate(ctrl):
    frame=471+j//2
    expect(row,t=24700+50*(frame-471),game=frame+19,clock=frame,slot=178,birth=1,serial=1,after=j%2,
           ready=-1 if j==4 else 1,assigned=1,number=2,node=996,moving=0,path=0,queue=0,commands=0,top=int(j<3),
           current=9 if j<3 else 4,source=4,resumed=int(j>=3),force=0,selection=3,record=int(j<3),
           clip=912 if not j else 0,end=912 if j in (1,2) else 0,marked=471 if j in (1,2) else 0,reg=3 if j in (1,2) else 0,
           names=int(j==0),generation=3,main=j%2,task=706*(j%2),receipt=35*(j%2),changed=0,
           result=[0,5,0,2,0][j],present=int(j==1))
expect(resumed[0],t=24800,clock=473,slot=178,serial=1,entered=1,invalid=0,resumed=1,source=4,stack=0,base=4,assigned=1,path=0,moving=0)
expect(negative[0],t=24800,clock=473,cursor=0,slot=178,lease=1,result=-1)
assert ctrl[3]['logline']<resumed[0]['logline']==negative[0]['logline']-1==ctrl[4]['logline']-2
host_error,reason=one(r'^\[Campaign\] map Actor controller refused: *$')
assert len(failures)==1 and failures[0][1].strip()=='ERROR: CoD script record lost its current owner'
assert ctrl[4]['logline']<host_error<failures[0][0]<shutdown[0]
assert len(fx)==14 and len(save)==3 and len(events)==2
assert not matches(r'^\[Foley private\] init rejected ActorControllerMapCapture\(o\)$')
assert len(ss)==90 and len(init)==41 and effects['stop_observed']
assert read(w/'owner-results.json')==dict(supervisor=0,timeline=0,child=1,reaped=True,status='executed')
owner=read(w/'owner-launch.json')
exit=read(w/'launcher-exit.json')
assert owner['trial']==trial and owner['parent']==r['source_head']
assert exit['launcher']==owner['launcher'] and exit['exit_code']==0 and exit['ended']>=owner['started']
assert retained['console.log']['sha256']=='9d6ec0750ee07602711169210e52d52b8dbc9e880b4c0e3c73016276a0131f1d'
for name in ('owner-launch.json','owner-results.json','launcher-exit.json','startup.log'):retained[name]=digest(w/name)

stop_line,_=one(r'^\[E0607 STOP\] time=18200 owner=178 gen=1 ok=0 active=1 audible=1 newer=1$')
retire_line,_=one(r'^\[E0607 RETIRE\] time=18200 owner=178 gen=1 state=1 active=0 audible=0$')
assert sample<stop_line<retire_line<vm[0]['logline']
effects.update(loop_retirement=dict(stop=stop_line,retire=retire_line,ok=0,newer=1),
    observed_goals=dict(vm=vm,groups=groups,position=position,previous_raw_goal=raw_goal,first=first_goal,last=last_goal,
        distances=distances,radius=512,adoption_observed=False,route_proved=False),
    controller=dict(samples=ctrl,returned=resumed[0],refusal=negative[0],first_goal_task=606,main_task=706,main_receipt=35,
        end_mark=471,record_released=472,changed_source=False,subsequent_main_observed=False,
        signed_inserts=checked,first_post_resume_think_completed=False))
result.update(status='PATHFINDER_CURRENT_GOAL_RELEASED_RECORD_RETURN4_NEXT_READY_REFUSED',pathfinder=effects,first_failure_changed=True,diagnostic_output=audio,
    complete_mission=False,observed_source=pair['observed_source']['after'],observer_cgame_module_observed=True,
    failed=dict(line=negative[0]['logline'],text=rows[host_error-1].strip(),tick=24800,clock=473,slot=178,phase='readiness',
        branch='FoleyPrivateQueuedController',exact_predicate=True,guard='a->scriptedController.resumed4',
        assignment=2,node=996,cursor=0,reason_line=host_error,terminal=failures[0][0],error=failures[0][1].strip(),shutdown=shutdown[0]),
    stop='controlled shutdown after the valid return to state 4 and subsequent map controller readiness refusal')
if source.resolve()==w and not (w/'ENTRY.json').exists():put(w/'ENTRY.json',result)
assert read(w/'ENTRY.json')==json.loads(json.dumps(result))
assert read(source/'ENTRY.json')==read(w/'ENTRY.json')
print(result['status'],len(seen),len(ss),len(init),distances,estimate('fields','late'),estimate('map','main'))
