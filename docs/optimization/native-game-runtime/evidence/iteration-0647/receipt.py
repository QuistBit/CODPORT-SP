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
w=root/'iteration-0647'
origin=root/'iteration-0605'
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0649' and trial=='e0649-placed-loop'
approved=read(w/'BUILD_INPUTS.json')
assert pair==approved and pair['candidate']==approved['observed_source']['after']['sha256']
ground_base=previous(636,'BUILD_INPUTS.json')
base=previous(646,'BUILD_INPUTS.json')
before=previous(605,'ENTRY.json')
assert pair['previous']==before['source_set']['sha256']
assert approved['source']['before']==approved['source']['after']==base['source']['after']
earlier=previous(640,'ENTRY.json')
assert earlier['source_set']==previous(641,'BUILD_INPUTS.json')['source']['before'] and base['source']['before']==previous(644,'BUILD_INPUTS.json')['source']['after'] and approved['observed_source']['before']==base['source']['after']
assert earlier['failed']['select']==21 and earlier['failed']['tick']==24700 and earlier['failed']['slot']==178
assert approved['game']['linked_old_objects']==55 and len(approved['game']['compiled'])==5
assert read(source/'PEERS.json')==read(w/'PEERS.json')
assert not approved['source']['changes'] and approved['game']['source']==approved['observed_source']
assert before['failed'] is None and not before['pathfinder']['ambience_refused']
assert {k for k in pair['artifacts']if pair['artifacts'][k]!=before['runtime_inputs'][k]}=={'qagamex86.dll','WolfSP.exe','uix86.dll','cgamex86.dll'}
for f in ["QUESTION.txt","LIVE_QUESTION.txt","PEERS.json","observe.py","early.inc","node.inc","A10.json","enable.py","enable.cmd","ABI_A06_GAME.txt","ABI_A06_PAIR.txt","GAME_A06.json","audio-a13/interpret.py","prepare.py","source.json","game.py","game.cmd","GAME.json","ABI_GAME.txt","ABI_PAIR.txt","ABI_OBSERVER.txt","live.py","timeline.py","inputs.py","PAIR.json","BUILD_INPUTS.json","receipt.py"]:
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
    if name=='qagamex86.dll':assert h==approved['game']['artifacts'][name]==digest(w/'game-a06/bin'/name)
    else:assert digest(w/'audio/bin'/name)==h==approved['audio']['unchanged'][name]
assert len(r['runtime_inputs'])==4
assert approved['game']['audio_build']['enabled_marker'] and approved['game']['audio_build']['added']=='/DCODPORT_A06=1'
assert approved['game']['audio_build']['objects']==59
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
assert rows[pf_steps[-1]]=='[X10] unavailable'
assert rows[pf_steps[-1]+1].startswith('[X12] entry=')
assert all(s.startswith('[X12] root=') for s in rows[pf_steps[-1]+2:pf_steps[-1]+5])
start_of_loader=pf_steps[-1]+5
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
assert digest(draw)==approved['audio']['outputs']['src/cgame/cg_draw.c']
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
assert all(not matches(x) for x in (r'^\[M07 LIMIT\]',r'^\[E0649 LIMIT\]',r'^\[X01 ',r'^\[E064[12] '))
assert base['observed']['event']['assignments']==86 and base['observed']['event']['closed']==12
prev(642,'motion-m07/observe.py')
prev(642,'motion-m07/pins.json')
m=runpy.run_path(str(docs/'iteration-0642/motion-m07/observe.py'),run_name='verify')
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
    for i,match in matches(r'^\[E0649 '+label+r'\] (.*)'):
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
review=read(w/'PEERS.json')
assert all(pin(lf(source/f))=={k:h[k]for k in ('bytes','sha256')} for f,h in review.items())
assert review['x12/strict.inc']['sha']=='3b968e56788746dee7299041d57e0a13aa0682de'
assert pin(lf(source/'audio-a13/interpret.py'))['sha256']=='aa3f1f1bbac4a6f091bd77059ecaa6f61a48e0705d52a4373ae09fe17212a5b7'
review=previous(645,'PEERS.json')
assert review['x11/main.inc']['sha']=='0941227c9eaef459f57525e62e94ae8182bb42c8' and review['x10/observe.inc']['sha']=='d89d52880093ff72f3f33785503dd3c063e83e57'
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
    '[E0649 RETURN]', 'if(!a->scriptedController.entered||a->scriptedController.invalid||a->scriptedController.resumed4||',
    'a->scriptedController.actorSerial!=lease.serial','a->turretMount.currentTop!=1',
    'a->turretMount.currentStack[1]!=9)return -1;')
ordered(actor_src('actor_map_ready'),'int G_Cod1MapControllerReady(',
    '!G_Cod1EntitySameAllocation','!ActorGoalLease','f->gameFrame!=level.framenum','f->frame!=generation','if(!f->done)return 0;',
    'ready=FoleyPrivateQueuedController(', 'return ready==1&&serial!=row->lease.serial?-1:ready;')
ordered(actor_src('map_controller_frame'),'static int GscMapControllerFrames(','int ready=G_Cod1MapControllerReady(',
    '[E0649 REFUSE]','E0649ControllerEvidence(&row.lease,c->q.generation,ready,NULL);','if(ready<0)return 0;',
    'if(!gsc_session_r243_controller_prefix(', 'E0649ControllerEvidence(&row.lease,c->q.generation,ready,&run);')

assert len(vm)==2 and len(groups)==5
for v,(script_line,node) in zip(vm,[(1666,1007),(1670,996)]):
    expect(v,logical=23550,clock=471,runtime=1,epoch=1,slot=178,birth=1,ne=1,ng=1,node=node,line=script_line,
           task=606,main=694,receipt=31,selection=3,lease=1)
    assert v['logical']+starts[0][1]==24700
    assert v['task']!=v['main']
assert vm[0]['logline']<groups[0]['I']['logline']<groups[1]['A']['logline']<vm[1]['logline']<groups[2]['I']['logline']<groups[3]['A']['logline']
first_goal=[92.,750.,struct.unpack('>f',bytes.fromhex('bfa718a0'))[0]]
last_goal=[1253.,950.,struct.unpack('>f',bytes.fromhex('417c6160'))[0]]
def fp(keys):return list(struct.unpack('>fff',bytes.fromhex(keys)))
position=fp('43180178 4484af69 40e7a788')
raw_goal=fp('43690000 448ce000 40abc3e0')
expected_goals=[[0.]*3,first_goal,first_goal,last_goal,last_goal]
for n,(g,(seq,stage,number,node)) in enumerate(zip(groups,[(1,0,0,0),(1,1,1,1007),(2,0,1,1007),(2,1,2,996),(2,2,2,996)])):
    i,p,a=[g[k]for k in 'IPA']
    expect(i,id=seq,stage=stage,t=24700,game=490,clock=471,tick=24700,opened=int(stage!=2),done=int(stage==2),
           epoch=1,slot=178,birth=1,lease=1,actor=0,sent=0,assigned=int(n!=0),assignment=number,changed=int(n!=0),
           ne=int(n!=0),ng=int(n!=0),node=node,stationary=0,runtime=1,init=101)
    assert vector(p,'world')==vector(p,'native')==position
    assert vector(p,'goal')==expected_goals[n] and vector(p,'raw')==(raw_goal if not n else expected_goals[n])
    assert p['yaw']['value']==[66.,-1.,-1.,90.,90.][n]
    assert p['radius']['value']==512. and p['square']['value']==512.**2
    expect(p,inRange=int(n<=2))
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
           names=int(j==0),generation=3,main=j%2,task=694*(j%2),receipt=31*(j%2),changed=0,
           result=[0,5,0,2,0][j],present=int(j==1))
expect(resumed[0],t=24800,clock=473,slot=178,serial=1,entered=1,invalid=0,resumed=1,source=4,stack=0,base=4,assigned=1,path=0,moving=0)
expect(negative[0],t=24800,clock=473,cursor=0,slot=178,lease=1,result=-1)
assert ctrl[3]['logline']<resumed[0]['logline']<negative[0]['logline']==ctrl[4]['logline']-1
host_error,reason=one(r'^\[Campaign\] map Actor controller refused: *$')
assert len(failures)==1 and failures[0][1].strip()=='ERROR: CoD script record lost its current owner'
assert ctrl[4]['logline']<host_error<failures[0][0]<shutdown[0]
assert len(fx)==14 and len(save)==3 and len(events)==2
assert not matches(r'^\[Foley private\] init rejected ActorControllerMapCapture\(o\)$')
assert len(ss)==87 and len(init)==37 and len(after_ground)==55 and effects['stop_observed']
assert read(w/'owner-results.json')==dict(supervisor=0,timeline=0,child=1,reaped=True,status='executed')
owner=read(w/'owner-launch.json')
exit=read(w/'launcher-exit.json')
assert owner['trial']==trial and owner['parent']==r['source_head']
assert exit['launcher']==owner['launcher'] and exit['exit_code']==0 and exit['ended']>=owner['started']
assert retained['console.log']['sha256']=='265c8ce9588dd3e97fe60c4e077d712e9d23f9765308da17c9b11aa4bdfb931b'
for name in ('owner-launch.json','owner-results.json','launcher-exit.json','startup.log'):retained[name]=digest(w/name)

stop_line,_=one(r'^\[E0607 STOP\] time=18178 owner=178 gen=1 ok=0 active=1 audible=1 newer=1$')
retire_line,_=one(r'^\[E0607 RETIRE\] time=18178 owner=178 gen=1 state=1 active=0 audible=0$')
assert sample<stop_line<retire_line<vm[0]['logline']
effects.update(loop_retirement=dict(stop=stop_line,retire=retire_line,ok=0,newer=1),
    observed_goals=dict(vm=vm,groups=groups,position=position,previous_raw_goal=raw_goal,first=first_goal,last=last_goal,
        distances=distances,radius=512,adoption_observed=True,motion_adoption=False,route_proved=False),
    controller=dict(samples=ctrl,returned=resumed[0],refusal=negative[0],first_goal_task=606,main_task=694,main_receipt=31,
        end_mark=471,record_released=472,changed_source=False,subsequent_main_observed=False,
        signed_inserts=checked,first_post_resume_think_completed=False))
result.update(status='PATHFINDER_PLACED_GOAL_YAW_AND_SEVEN_ROUTE_POINTS_BEFORE_READY_REFUSAL',pathfinder=effects,first_failure_changed=False,diagnostic_output=audio,
    complete_mission=False,observed_source=pair['observed_source']['after'],observer_cgame_module_observed=True,
    failed=dict(line=negative[0]['logline'],text=rows[host_error-1].strip(),tick=24800,clock=473,slot=178,phase='readiness',
        branch='FoleyPrivateQueuedController',exact_predicate=True,guard='a->scriptedController.resumed4',
        assignment=2,node=996,cursor=0,reason_line=host_error,terminal=failures[0][0],error=failures[0][1].strip(),shutdown=shutdown[0]),
    stop='controlled shutdown after the valid return to state 4 and subsequent map controller readiness refusal')
def dyad(label):
    output=[]
    key=label+' '
    for n,line in enumerate(rows,1):
        if not line.startswith(key):continue
        row=dict(logline=n)
        for word in line[len(key):].split():
            k,eq,v=word.partition('=')
            assert eq and v and k not in row,(n,k,v)
            row[k]=int(v) if re.fullmatch(r'-?\d+',v) and k!='value' and not (label=='[E0649 vectors]' and k not in ('t','frame')) else v
        output.append(row)
    return output
def observed(label):return dyad('[E0649 '+label+']')
def route_record(label):
    row,=observed(label)
    return row
def floats(v):
    seq=[float(x) for x in v.split(',')]
    assert all(map(math.isfinite,seq))
    return seq
def bitfloat(v):return struct.unpack('<f',struct.pack('<f',float(v)))[0]
def vec32(v):return [bitfloat(x) for x in floats(v)]
history=observed('HISTORY')
entries=dyad('[X11]')
held=[v for v in entries if v['slot']==178]
assert entries and entries[0]['logline']==timeline['main_state']['line']
assert history and history[0]['logline']==timeline['history']['line']
assert [v['frame']for v in history]==list(range(history[0]['frame'],474))
for v in history:
    expect(v,slot=178,missing=0,birth=1,epoch=1,serial=1,actor=0,alive=1,invalid=0,t=1150+50*v['frame'])
transitions=[]
for v in history:
    key=('alive','init','entered','selection','match','queued','source','resumed','depth','top','current','commands','record','goal','path')
    if not transitions or any(transitions[-1]['start'][k]!=v[k]for k in key):transitions.append(dict(start=v))
    transitions[-1]['through']=v['frame']
    transitions[-1]['end_time']=v['t']
session=observed('SESSION')
cursor=route_record('CURSOR')
state=route_record('STATE')
expect(cursor,t=24750,frame=472,slot=178,cursor=0,current=1)
assert len(session)==2 and session[0]['logline']<state['logline']<session[1]['logline']<cursor['logline']
for n,v in enumerate(session):
    expect(v,frame=472,slot=178,after=n,same=1,busy=0,state=3,pin=0,valid=1)
    assert v['id']==v['graphID'] and v['graph']>0 and v['phase']==3
assert {k:v for k,v in session[0].items()if k not in ('after','logline')}=={k:v for k,v in session[1].items()if k not in ('after','logline')}
assert ctrl[3]['logline']<session[0]['logline']<cursor['logline']<resumed[0]['logline']
expect(state,t=24750,frame=472,slot=178,birth=1,serial=1,selection=3,task=694,receipt=31,current=1,
    valid=1,assigned=2,node=996,raw=1,match=1,pathnode=1,empty=1,settled=1,contact=1,
    sentient=0,timerKnown=0,modeKnown=0,small=3,radius=512,near0=0,near1=0,inRange=0)
assert timeline['route']['line']==state['logline']
req=route_record('REQUEST')
response=route_record('RESULT')
assert state['logline']<req['logline']<response['logline']<session[1]['logline']
expect(req,now=24750,slot=178,linked=0,allowance=25,traverse=1)
assert vec32(req['origin'])==position and vec32(req['target'])==last_goal
expect(response,t=24750,slot=178,refused=0,unchanged=1,published=0)
assert timeline['result']['line']==response['logline']
sights=observed('SIGHT')
traces=observed('TRACE')
for events1,key in ((sights,'sights'),(traces,'traces')):
    assert len(events1)==response[key]
    for j,item in enumerate(events1,1):
        expect(item,n=j)
        assert req['logline']<item['logline']<response['logline']
        assert len(floats(item['from']))==len(floats(item['to']))==3
plan=route_record('PLAN')
path=route_record('PATH')
points=observed('POINT')
words=observed('WORD')
assert response['ok'] and response['checks']>0 and plan['logline']==timeline['plan']['line']
assert response['logline']<plan['logline']<path['logline']<session[1]['logline']
assert plan['topology']>0 and plan['receipt']==session[0]['graph']
assert plan['sights']+plan['rays']==len(sights)
assert all(x['ok']==1 for x in sights+traces)
indices=[x['n'] for x in words]
assert indices==sorted(set(indices)) and all(0<=j<246 for j in indices)
buf=bytearray(984)
for word in words:
    assert path['logline']<word['logline']<session[1]['logline']
    assert re.fullmatch('[0-9a-f]{8}',word['value']) and int(word['value'],16)
    struct.pack_into('<I',buf,4*word['n'],int(word['value'],16))
def get(fmt,offset):return struct.unpack_from('<'+fmt,buf,offset)[0]
assert [get('h',k) for k in (0x380,0x382,0x386)]==[path[k] for k in ('count','total','lower')]
assert [get('I',k) for k in (0x3d4,0x3b8,0x3bc,0x3c0)]==[path[k] for k in ('deadline','flags','when','team')]
assert path['total']==len(points)<=32
for j,v in enumerate(points):
    assert path['logline']<v['logline']<session[1]['logline']
    x=struct.unpack_from('<6fi',buf,28*j)
    assert v['n']==j and v['node']==x[6]
    assert [*vec32(v['pos']),*vec32(v['dir']),bitfloat(v['length'])]==list(x[:6])
assert len(history)==473 and len(held)==16
for v in history:
    k=v['frame']
    expect(v,init=1,entered=1,done=1,clock=k,row=0,match=1,path=0,queued=int(k in (141,341,391)),
        selection=int(k>141)+int(k>341)+int(k>391),source=4*int(k>141),resumed=int(k==473),
        depth=int(141<k<473),top=9 if 141<k<473 else 4,current=9 if 141<=k<473 else 4,
        commands=int(k in (141,341,391)),record=int(141<k<473),goal=2*int(k>=471))
assert [d['start']['frame'] for d in transitions]==[1,141,142,341,342,391,392,471,473]
for j,v in enumerate(held):
    q,k=divmod(j,5)
    frame=470+q
    edge=['ready','prefix.in','update.in','update.out','prefix.out'][k]
    expect(v,edge=edge,rc=([-1 if frame==473 else 1,-2,-2,1,1][k]),
        frontier=(2 if frame==472 else 5) if k>=3 else -1,t=frame*50,clock=frame,vmClock=frame,
        epoch=1,slot=178,birth=1,serial=1,vm=1,n=1,ownVM=1,actor=1,map=1,selection=3,receipt=31,
        task=694,last=frame-int(k<4),stop=0,ordinary=0,member=1,identity=1,self=1,cert=1,mapMatch=1,
        state=2,retired=0,depth=1,pins=0,refs=1,archive=0,event=1,entity=1,name=1,target=1,wait=1,
        match=0,filters=0,endons=1,killEndons=0,queued=0,wake=0)
assert len(entries)==46 and all(len(row)==44 for row in entries)
assert held[-1]['logline']==negative[0]['logline']-1==resumed[0]['logline']+1
assert held[10]['logline']<ctrl[2]['logline']<held[11]['logline']<held[14]['logline']<ctrl[3]['logline']
assert held[4]['logline']<vm[0]['logline']<vm[1]['logline']<held[5]['logline']
lookup=one(r'^\[X10\] unavailable$')[0]
assert len(matches(r'^\[X10\]'))==1 and timeline['admission']['line']==lookup
assert lookup<map_effect
for key,h in approved['observed_source']['changes'].items():
    assert digest(w/'candidate-src'/key)==h
body=actor_src('actor_goal')
ordered(body,'M07Read(&lease,&prior07);','if(applyPosition){','memcpy(s->rawGoal.position,applied.goal,12);',
        'cod1Actors[lease.actorIndex].goal=goal;','M07Read(&lease,&final07);')
body=actor_src('actor_map_ready')
ordered(body,'static int E0649Stage(','actor->pathPlanning=1;','G_Cod1NodeGraphPlanActorPath(',
        '*out=plan;','actor->pathPlanning=0;','void E0649Preview(','E0649Stage(s,id,&request,','int same=E0649OwnerCurrent(proof);')
assert 'G_Cod1ActorRoutePublish(' not in body
body=actor_src('map_controller_frame')
ordered(body,'static int GscMapControllerFrames(','E0649History(c->owners','int ready=G_Cod1MapControllerReady(',
    'X11Ready(gscTestSession','[E0649 REFUSE]','if(ready<0)return 0;','gsc_session_r243_controller_prefix(',
    'E0649Preview(gscTestSession','++c->controller;')
expect(state,hit=2047,walkdist=128)
expect(req,team=1,planes=0,graph=0,path=0,cache=0,rawIndex=0,nearest=-1,valid=0,fallback=0)
expect(plan,receipt=1,topology=3,action=2,startQueries=1,goalQueries=1,start=96,geometric=96,
    candidates=9,sights=1,cache=96,valid=1,fallback=0,goal=1,closest=1,targets=3,rays=0,
    found=1,expanded=10,relaxed=36,reopened=0)
assert len(sights)==1 and len(traces)==2 and not sights[0]['blocked']
assert vec32(sights[0]['from'])==position and vec32(sights[0]['to'])==[182.,1072.,bitfloat(6.80480957)]
expect(path,count=7,total=7,lower=0,deadline=0,flags=18,when=24750,team=1,valid=1)
assert [v['node'] for v in points]==[1,994,993,991,990,878,96] and vec32(points[0]['pos'])==last_goal
assert all(not v['solid'] and not v['all'] for v in traces) and traces[0]['fraction']==1 and 0<float(traces[1]['fraction'])<1
assert vec32(traces[0]['from'])==position and vec32(traces[0]['to'])==vec32(traces[1]['from'])
assert r['process']['exit_code']==1 and r['process']['owned_child_reaped']
prior=previous(645,'ENTRY.json')
assert prior['failed']['tick']==result['failed']['tick'] and prior['failed']['guard']==result['failed']['guard']
previous_goal=prior['pathfinder']['observed_goals']
assert previous_goal['position'][:2]==position[:2] and previous_goal['position'][2]!=position[2]
assert previous_goal['last'][:2]==last_goal[:2] and previous_goal['last'][2]==103.
assert previous_goal['first'][:2]==first_goal[:2] and previous_goal['first'][2]==40.
assert prior['pathfinder']['staged_route']['plan']['targets']==0
checked['src/game/cod1_gsc/gsc_vm_r243_controller_driver.inc']=digest(w/'candidate-src/src/game/cod1_gsc/gsc_vm_r243_controller_driver.inc')
effects['observed_goals'].update(sentient_commits=2,range_after=[1,0])
effects['loop_retirement']['client_time']=18178
effects['history']=dict(count=len(history),spans=transitions,no_preselection_source=140,
    input=pin(json.dumps(history,sort_keys=True).encode()),original_think_proved=False)
effects['held_main']=dict(tracked=held,all_edges=len(entries),other_actors_measured=False,
    wait='killanimscript',X10=dict(line=lookup,available=False,root_result_unknown=True))
effects['staged_route']=dict(request=req,response=response,plan=plan,path=path,session=session,cursor=cursor,state=state,
    sights=sights,traces=traces,points=points,nonzero=words,generated_path=pin(buf),
    live_graph=True,native_gate_known=False,committed=False,ordinary_think_run=False)
assign=observed('assign')
assert len(assign)==2 and timeline['placed']['line']==assign[0]['logline']
for n,(v,node,xyz) in enumerate(zip(assign,[1007,996],[first_goal,last_goal])):
    expect(v,t=24700,frame=490,slot=178,serial=1,n=n+1,authored=node,status=1,receipt=1,current=1)
    assert 0<=v['physical']<1057 and vec32(v['raw'])==vec32(v['xyz'])==xyz
    assert bitfloat(v['yaw'])==bitfloat(v['stored'])==groups[2*n+1]['P']['yaw']['value']
    assert vm[n]['logline']<v['logline']<groups[2*n]['I']['logline']
assert assign[0]['physical']!=assign[1]['physical']
m13=dyad('[M13]')
assert len(m13)==3 and timeline['neighbor']['line']==m13[0]['logline']
assert [v['id'] for v in m13]==[995,996,997] and len({v['physical'] for v in m13})==3
for v in m13:
    expect(v,tick=24750,receipt=plan['receipt'],topology=plan['topology'],back=1,same=1,tree=1)
    assert 0<=v['physical']<1057 and v['why1']>0
    assert req['logline']<v['logline']<response['logline']
assert m13[1]['physical']==assign[1]['physical'] and vec32(m13[1]['xyz'])==last_goal
m15,agrees=runpy.run_path(str(source/'motion-m15/audit.py'))['parse']('\n'.join(rows))
assert agrees and [bitfloat(f)for f in m15['xyz']]==last_goal
expect(m15,tick=24750,receipt=plan['receipt'],topology=plan['topology'],planes=req['planes'],n=1057,valid=1)
assert all(m15[k]==plan[k] for k in ('targets','closest','rays','goal'))
assert req['logline']<timeline['area']['line']<timeline['filter']['line']<timeline['candidates']['line']<response['logline']
effects['physical_goals']=dict(commits=assign,neighbors=m13,search=m15,counts_match=agrees)
birth=observed('birth')
contacts=observed('contact')
vec=observed('vectors')
details=observed('goal')
peers=observed('peer')
assert len(birth)==len(contacts)==len(vec)==len(details)>0
assert birth[0]['logline']==timeline['early']['line']
samples_early=[]
for b,v,d,c in zip(birth,vec,details,contacts):
    frame=b['frame']
    expect(b,slot=178,epoch=1,birth=1,serial=1,actor=0,sent=0,valid=1,t=1150+frame*50)
    for j,x in enumerate((v,d,c),1):
        expect(x,t=b['t'],frame=frame,logline=b['logline']+j)
    for k,item in list(v.items()):
        if k in ('t','frame','logline'):continue
        assert re.fullmatch('[0-9a-f]{8}',item)
        v[k]=struct.unpack('>f',bytes.fromhex(item))[0]
        assert math.isfinite(v[k])
    assert history[frame-1]['logline']<b['logline']
    assert v['square']==v['radius']**2
    for j,key in enumerate(('small','radius')):
        dx,dy,dz=[v['world'+k]-v['raw'+k]for k in 'XYZ']
        assert d['near'+str(j)]==int(dx*dx+dy*dy<=v[key]**2 and dz*dz<=6400.)
    samples_early.append(dict(birth=b,vectors=v,goal=d,contact=c))
observed_frames=[b['frame']for b in birth]
assert observed_frames==sorted(set(observed_frames)) and {1,2,140,141,142,470,471,472,473}<=set(observed_frames)
for frame in (1,140,472):
    active=[v for v in peers if v['frame']==frame]
    assert len({v['actor']for v in active})==len(active)
    own,=[v for v in active if v['slot']==178]
    expect(own,birth=1,epoch=1,serial=1,actor=0,init=0,alive=1)
    assert vec32(own['xyz'])==[next(row for row in vec if row['frame']==frame)['world'+k]for k in 'XYZ']
first_input=samples_early[0]
expect(first_input['birth'],init=0,data=1,native=1,post=1,placed=1,tried=1,inuse=1,aiOff=0,health=1,team=1,think=1150,handler=2)
expect(first_input['vectors'],vx=0.,vy=0.,vz=0.,body=66.,yaw=66.,small=3.,radius=512.,square=262144.)
assert all([first_input['vectors'][kind+key]for key in 'XYZ']==raw_goal for kind in ('raw','native','world'))
expect(first_input['goal'],valid=1,egoal=0,node=0,dest=0,known=1,enemy=0,assigned=0,assignment=0,graph=0,range=1,near0=1,near1=1,path=0,cursor=0)
expect(first_input['contact'],unrouted=1,active=0,moving=0,blockedKnown=1,blocked=0,claimKnown=1,claim=0,mount=0,request=0,occupied=0,grenade=0,fav=0,threats=0,visibility=0,state=1,category=0,settled=1,hit=2047,current=1,other=0)
effects['early_inputs']=dict(samples=samples_early,active_peers=peers,mode_known=False,timer_known=False,observed_after_ranking=False)

strict=dyad('[X12]')
assert len(strict)==4 and timeline['strict']['line']==strict[0]['logline']==lookup+1
expect(strict[0],entry='maps/pathfinder',program=1,started=1,linked=1,invalid=0,count=1033,entryFn=133,
       mapDev=1,dev=0,mapActors=1,turret=0,selected=0,programToken=0,runtimeToken=0)
for i,(v,name,h) in enumerate(zip(strict[1:],('run','stop','walk'),(95,101,130)),2):
    expect(v,logline=lookup+i,root='animscripts/'+name,handle=h,fn=h-1,gate=1,params=0,float=7,stance=1)
assert strict[-1]['logline']==start_of_loader
effects['strict']=dict(rows=strict,individual_selection=False,called=False)
effects['held_main']['X10'].update(root_result_unknown=False,strict_alternative=True)

# DMA, CGAME and GAME are independently numbered. Stamp retained inputs before reading.
assert one(r'^CL_InitCGame:')[0]==timeline['cgame']['line']
assert one(r'^\[GSC R77\] prepared maps/pathfinder.gsc')[0]==pf_steps[3]
assert one(r'^\[Campaign\] map Actor providers selected with loaded damage table')[0]==pf_steps[0]
assert len(seen)>=3 and all(set(x)=={'cgamex86.dll','qagamex86.dll','uix86.dll'}for x in seen)
assert len(starts)==1 and len(shutdown)==1
for key,tag in [('game_loop','A06 G'),('cg_loop','A06 CG'),('dma_loop','A07')]:
    first_event=matches(r'^\['+tag+r'\]')[0][0]
    assert first_event==timeline[key]['line'] and first_event>timeline['cgame']['line']
reader=runpy.run_path(str(source/'audio-a13/interpret.py'),run_name='verify')
args=(raw,retained,watch,(rdir/'report.json').read_bytes(),pair)
from collections import Counter
# One-interval verification is intentionally inapplicable to this trace.
for fn in ('review','interpret'):
    try:reader[fn](*args)
    except ValueError as exc:
        single_reason=str(exc)
    else:raise AssertionError(fn)
seq={}
for name,total in [('A06 G',17),('A06 CG',120),('A07',388)]:
    group=seq[name]=[]
    for line_no,s in enumerate(rows,1):
        if not s.startswith('['+name+']'):continue
        tag,*tokens=s[len(name)+3:].split()
        pairs=[v.split('=') for v in tokens]
        values={k:int(v)for k,v in pairs}
        assert len(values)==len(pairs)
        expect(values,id=178,e=2,a=1,g=1,n=len(group)+1,lost=0)
        if values['j']==1:
            if group:assert group[-1]['total']==group[-1]['j']
        else:
            assert group and group[-1]['j']+1==values['j'] and group[-1]['total']==values['total']
        group.append(dict(tag=tag,line=line_no,**values))
    assert len(group)==total and group[-1]['j']==group[-1]['total']
srv,cl,dma=seq.values()
assert [(v['s'],v['live'])for v in srv if v['tag']=='SEND']==[(5,1),(6,1),(7,1),(8,0)]
assert [(v['s'],v['live'])for v in cl if v['tag']=='ACK']==[(5,1),(6,1),(7,1),(8,0)]
for v in dma:expect(v,alias=2,res=123,slot=0,inc=3,total=2)
for k in range(0,len(dma),2):
    v,n=dma[k:k+2]
    assert (v['tag'],n['tag'])==(('PIN','PUBLISH')if k<=4 or k%4==0 else ('MIX','DROP'))
    assert v['j']==1 and n['j']==2 and v['line']+1==n['line']
    assert all(v[f]==n[f] for f in ('cookie','s','start','last'))
for j in range(3):
    expect(dma[2*j],cookie=1,s=5+j,start=232448,rev=29)
phases=Counter()
for j in range(96):
    p,q,m,d=dma[4+4*j:8+4*j]
    assert all(v['s']==7 and v['cookie']==1+j for v in (p,q,m,d))
    assert m['start']==p['start'] and p['last']<=m['last']
    assert m['old']==m['cookie'] and not d['old'] and d['rev']==m['rev']+1
    assert m['clock']==m['begin']==m['dev']+1102 and m['clock']<m['last']
    phases['before_start' if m['clock']<m['start']else 'revisit']+=1
    if j:
        prior_drop=dma[4*j+3]
        expect(p,old=0,start=prior_drop['end'],last=prior_drop['end'])
        assert prior_drop['line']<p['line']
assert phases==dict(before_start=88,revisit=8)
direct=one(r'^\[A01 STOP\] owner=178 gen=1 seq=7 floor=1 packet=1 matched=1 before=0 after=0 ok=0 cookie=96 overlap=1 drop=1 valid=1 device=529461 clock=530563 start=515858 previous=537908$')[0]
assert dma[-1]['line']<direct<stop_line<retire_line<cl[-1]['line']<srv[-1]['line']
expect(cl[-1],tag='ACK',s=8,live=0,c=1)
expect(srv[-1],tag='REPORT',s=8,live=0,c=1)
refresh=[v for v in cl if v['tag']=='REFRESH']
assert len(refresh)==106 and [v['f']for v in refresh]==[100,102]+list(range(104,208))
effects['loop_retirement']['diagnostic']=dict(single_interval='UNVERIFIED',single_reason=single_reason,
    counts={k:dict(Counter(v['tag']for v in a))for k,a in seq.items()},events=pin(json.dumps(seq,sort_keys=True).encode()),
    live=[5,6,7],stop=8,slot=0,resource=123,phases=dict(phases),replacements=95,first=dma[0],last=dma[-2:],direct=direct,
    ack=cl[-1],report=srv[-1],module_samples=len(seen),separate_module_load_stream=False,physical_audio=False,session_complete=False)

result['stop']='controlled shutdown following the same readiness refusal, after a seven-point isolated plan'
assert len(contacts)==27
if source.resolve()==w and not (w/'retained.json').exists():put(w/'retained.json',retained)
assert read(w/'retained.json')==retained
if source.resolve()==w and not (w/'ENTRY.json').exists():put(w/'ENTRY.json',result)
assert read(w/'ENTRY.json')==json.loads(json.dumps(result))
assert read(source/'ENTRY.json')==read(w/'ENTRY.json')
print(result['status'],len(seen),len(ss),len(init),distances,estimate('fields','late'),estimate('map','main'))
