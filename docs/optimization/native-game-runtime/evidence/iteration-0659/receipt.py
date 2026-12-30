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
work=root/'iteration-0659'
which=sys.argv[2]
assert which in ('baseline','candidate') and __debug__
control=which=='baseline'
w=work/which
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
session=w/'session'
assert pair['side']==which and trial=='e0661-ordinary-'+which
assert pair['experiment']=='E0661'
manifest=read(rdir.with_name(trial+'-build-manifest.json'))
assert manifest['variant_src_tree']==pair['candidate'] and manifest['source_head']==pair['parent']
assert manifest['recipe']==pin(lf(w/'PAIR.json'))
assert pair['candidate']==(read(work/'PRIOR.json')['src'] if control else read(work/'GAME.json')['src_tree'])
assert pair['artifacts']['qagamex86.dll']==(read(work/'PRIOR.json')['old_dll'] if control else read(work/'GAME.json')['dll'])
for name,h in previous(335,'NATURAL_TRAINING_RECEIPT.json')['arms']['e0330-full-route']['raw_modules'].items():
    if name!='qagamex86.dll':assert h==pair['artifacts'][name]
report=r=read(rdir/'report.json')
snap=[json.loads(line) for line in (session/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed'
assert r['status']=='executed' and r['experiment']==pair['experiment'] and r['source_head']==pair['parent']
assert r['production_src_tree']=='3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='training'
assert r['command'][-2:]==['+spmap','training'] and r['command'].count('+spmap')==1
assert r['settings']['s_e0331Pcm']=='1'
assert r['settings']['ui_e0337ClickPregame']=='1' and r['settings']['sv_fps']=='20'
assert r['termination_reason'] is None and r['process_outcome']=='natural_clean_exit'
assert r['process']['owned_child_reaped'] and not r['process']['terminated'] and r['process']['exit_code']==0
assert r['owner']==snap[0]['owner'] and r['owner']['pid']>0
assert Path(r['owner']['image']).resolve()==(rdir/'runtime/WolfSP.exe').resolve()
assert len(snap)>=4 and pair['parent']=='3783b4f67fa11f67f9269726a6442b6203378b70'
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
for i,f in enumerate(actions,1):
    assert f.name==f'step{i:04d}.bin'
    assert re.fullmatch(rb'(?:P000|[ULRDFBASlrud][0-9]{3})\n',f.read_bytes())
for n in log:
    if n['event']=='neutral':
        assert actions[n['seq']-1].read_bytes()==b'P000\n'
        i,m=one(r'^\[E0330 ROUTE\] sample seq=%d time=\d+ snap=(\d+) '%n['seq'])
        assert int(m[1])==n['tick'] and i<shutdown
from collections import Counter
import subprocess
def ordinal(parts):
    return [int(x)for x in parts]
def gitold(name):
    return subprocess.check_output(['git','show',pair['parent']+':'+name])
core='src/game/gsc_host/g_cod1_actor_generic_host.inc'
parent_core=gitold(core)
assert (work/'ordinary-src'/core).read_bytes().replace(b'\r\n',b'\n')==parent_core
assert b'if(ActorFaceClockSelected(lease.actorIndex)&&stage.tick!=now)' in parent_core.splitlines()[498]
assert sequence[-4:-2]==['refusal','refusal_tail']
assert set(sequence[6:-4])=={'neutral'}
assert not log[-4]['arrivals']
for idx in (-4,-3):
    prefix=log[idx]['prefix']
    assert pin(console.read_bytes()[:prefix['bytes']])==prefix
assert log[-3]['elapsed']-log[-4]['elapsed']>=2.95
assert not matches(r'^\[R227\] sound completion failed:')
ci,cmd=one(r'^\[Foley private\] GscTestTurretActorInvoke typed host refused request=(\d+) actual=(\d+) method=9 node=282 reason=generic core line=499')
fi,frm=one(r'^\[native frame\] tick=(\d+) failed phase=1')
ei,fail=one(r'^\[GSC R77\] frame failed: line 1062: actor animation host refused or changed command: slot=(\d+) generation=(\d+) method=9 ordinal=282 notify= precision=53 rounding=0 generic core line=499 \[animscripts/setposemovement::CrouchRunToProne/7501\]')
assert len(matches(r'^\[GSC R77\] frame failed:'))==1
slot,gen=ordinal(fail.groups())
logical,tick=ordinal(cmd.groups())
assert slot in (141,220,221,222,223,224,225) and gen==1
assert logical+starts[0][1]==tick==int(frm[1]) and tick%50==0
assert buttons[0]<ci<fi<ei<shutdown
events=[dict(line=i,owner=int(m[1]),tick=int(m[2]),method=int(m[3]),start=int(m[4]),duration=int(m[5]),fit=int(m[6]),traces=int(m[7]))
    for i,m in matches(r'^\[417 prone\] owner=(\d+) tick=(\d+) method=(\d+) start=(-?\d+) duration=(-?\d+) fit=(\d+) terrain=\S+ traces=(\d+)')]
last=[v for v in events if v['tick']==tick and v['owner']==slot and v['line']<ci]
assert [v['method'] for v in last]==[3,4] and last[-1]['start']==tick and last[-1]['fit']==1
assert not matches(r'^\[417 prone\].* method=9 ')
voices=[dict(line=i,slot=int(m[1]),tick=int(m[2]),seq=int(m[3]),alias=m[4])for i,m in matches(r'^\[voice start\] owner=(\d+) tick=(\d+) seq=(\d+) alias=(training_elder[12])')]
assert [v['alias'] for v in voices]==['training_elder1','training_elder2'] and voices[1]['line']<ci
objectives=[dict(line=i,seq=int(m[1]),index=int(m[2]),state=int(m[3]))for i,m in matches(r'^\[E0330 OBJ\] seq=(\d+) index=([1234]) state=(\d+) ')]
final=max(e['seq']for e in objectives)
assert {e['index']:e['state']for e in objectives if e['seq']==final}=={1:3,2:3,3:3,4:4}
detailed=[]
for k in range(1,5):
    rows_k=[e for e in objectives if e['index']==k]
    d=[]
    for row in rows_k:
        if not d or d[-1]['state']!=row['state']:d.append(row)
    detailed.append(d)
save_refusal=matches(r'^CoD1 save refused: GSC VM/Session state is not serialized')
tags=matches(r'^\[379 source tag\] .* tag=TAG_EYE ')
ego=matches(r'^\[398 aim position\].*six_effects=1')
assert not ego
assert len(matches(r'^\[E0330 ROUTE\] sample seq='))==sum(f.read_bytes()==b'P000\n' for f in actions)
facts=dict(experiment=pair['experiment'],arm=which,subject=pair['artifacts']['qagamex86.dll'],
    src=pair['candidate'],origin=starts[0][1],ui_click_line=buttons[0],shutdown_line=shutdown,checks=checks,
    timing_scope='owned process only, not a paired game time comparison',process=r['process'],loaded_samples=seen,artifacts=retained,
    inputs=inputs,sv_fps=20,controls=len(actions),control_sequence=pin(b''.join(p.read_bytes()for p in actions)),
    commands=dict(Counter(p.read_bytes()[:1].decode() for p in actions)),objectives=detailed,final=[3,3,3,4],voices=voices,
    reports_417=events,source_tag_eye=len(tags),reports_398=len(ego),reports_397=len(matches(r'^\[397 ')),save_refusals=len(save_refusal),
    refusal=dict(slot=slot,generation=gen,logical=logical,tick=tick,phase=1,ordinal=282,method=9,core_line=499,
         script_line=1062,issuer='SetPoseMovement::CrouchRunToProne',command_line=ci,frame_line=fi,refusal_line=ei,
         earlier_same_tick=last,core_sha256=pin(parent_core)['sha256'],core_reason='ActorFaceClockSelected and stage.tick != now'),
    gate_completed=True,course_completed=False,whole_training=False,successful_update_observed=False,component_mutation_observed_in_live=False,
    wall_performance_accepted=False,frame_or_surface_weight_calls='not instrumented')
dest=w/'ENTRY.json'
if dest.exists():assert read(dest)==facts
else:put(dest,facts)
print(which,slot,tick,logical,len(rows),len(actions),len(seen),len(events),len(tags),len(save_refusal),retained['console.log'])
