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
w=root/'iteration-0655'
previous_live=previous(653,'PAIR.json')
prev_pair=previous(647,'PAIR.json')
prior=docs/'iteration-0647'
peers=root/'iteration-0647'
origin=root/'iteration-0605'
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0657' and trial=='e0657-training-prone'
approved=read(w/'BUILD_INPUTS.json')
assert pair==approved and pair['candidate']==approved['observed_source']['after']['sha256']
assert previous(652,'pose-source.json')==pair['source'] and len(approved['source']['changes'])==5
assert approved['game']['linked_old_objects']==56 and len(approved['game']['compiled'])==4
assert len(approved['observed_source']['changes'])==17 and approved['game']['source']==approved['observed_source']
assert pair['observed_source']['before']==pair['source']['after']
assert set(pair['artifacts'])==set(prev_pair['artifacts']) and pair['abi']==[86,61] and pair['protocol']==61
assert {k for k in pair['artifacts']if pair['artifacts'][k]!=prev_pair['artifacts'][k]}=={'cgamex86.dll','qagamex86.dll','WolfSP.exe'}
assert pair['candidate']=='80daa633a2ef5313bb4592919dc593716a3cc7344a42388d857096ed8b00d12c' and pair['artifacts']['qagamex86.dll']['sha256']=='b1a33e784ac408b3c2f716018f23bc3f89a9494eb6a173f0b30a7c1c7a0f4120'
tr=read(source/'TRANSFER.json')
cap=read(source/'CAPACITY.json')
assert tr==pair['audio']['provenance'] and not any(tr['codes'].values())
assert cap['previous_rejected']==2 and not cap['used_in_game'] and cap['module']!=tr['modules']['cgamex86.dll']
assert cap['interval']=='25b5361cf929b6ef03a33a8801d292c34810c2c0635c7606d530bc4b656402ba'
for k,item in cap['drivers'].items():assert pin(lf(source/k))==item,k
for name in ('course.py','windows.py','RESULT.json','pack.py'):
    assert lf(source/'audio-a35'/name).rstrip()==lf(w/'audio-a35'/name).rstrip()
for f in ['QUESTION.txt','prepare.py','source.json','game.py','game.cmd','GAME.json','ABI_GAME.txt','ABI_PAIR.txt','ABI_OBSERVER.txt',
          'live.py','timeline.py','controls.py','inputs.py','PAIR.json','BUILD_INPUTS.json','receipt.py','phase.py','parse.py',
          'TRANSFER.json','CAPACITY.json','LIVE_QUESTION.txt','launch_local.py',*tr['carried'],*pair['observed_source']['additional']['git_lf']]:
    assert lf(source/f).rstrip()==lf(w/f).rstrip(),f
session=w/'session'
report=r=read(rdir/'report.json')
snap=[json.loads(line) for line in (session/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed'
assert r['status']=='executed' and r['experiment']==pair['experiment'] and r['source_head']==pair['parent']
assert r['production_src_tree']=='3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='training'
assert r['command'][-2:]==['+spmap','training'] and r['command'].count('+spmap')==1
assert r['settings']['s_e0331Pcm']=='1' and prev_pair['engine']['legacy_ring']==previous(604,'PCM.json')['legacy_ring']
assert r['settings']['ui_e0337ClickPregame']=='1' and r['settings']['sv_fps']=='20'
assert r['termination_reason'] is None and r['process_outcome']=='natural_clean_exit'
assert r['process']['owned_child_reaped'] and not r['process']['terminated'] and r['process']['exit_code']==0
assert r['owner']==snap[0]['owner'] and r['owner']['pid']>0
assert Path(r['owner']['image']).resolve()==(rdir/'runtime/WolfSP.exe').resolve()
assert len(snap)>=4 and pair['parent']=='d7a433efb4904ca258fe7dae78998220418464a7'
checks={k:r[k] for k in ('original_assets_unchanged','original_runtime_unchanged','runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged')}
assert all(v is True for v in checks.values())
inputs={v['name']:{k:v[k] for k in ('bytes','sha256')} for v in r['runtime_inputs']}
assert inputs==pair['artifacts']
for name,h in inputs.items():
    assert digest(rdir/'runtime'/name)==h
    if name=='qagamex86.dll':assert h==approved['game']['artifacts'][name]==digest(w/'game-fields/bin'/name)
    else:assert h==tr['modules'][name]==digest(w/'observer/bin'/name)
assert previous_live['artifacts']['WolfSP.exe']==pair['engine']['plan']['base']
assert r['settings']['cg_e0330Route']=='maps/training.bsp' and r['settings']['cl_anglespeedkey']=='0.1'
assert r['settings']['logfile']=='2'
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
retained={f.name:digest(f) for f in [console,rdir/'report.json',*session.iterdir(),w/'full34.json',w/'read34.json']}
assert retained['console.log']['sha256']==cap['interval']
assert not retained['run.err']['bytes']
assert maps==['training'] and len(starts)==1 and starts[0][1]==950 and len(buttons)==1
assert not matches(r'^(?:ERROR:|\[GSC R77\] (?:frame|start) failed:|\[native frame\].*failed|\[R227\] sound completion failed:)')
assert not matches(r'^\[(OPT_FRAME|OPT_ANIM)\]')
shutdown,_=one(r'^----- Server Shutdown -----')
assert starts[0][0]<buttons[0]<shutdown
log=[json.loads(line)for line in (session/'startup.jsonl').read_text('ascii').splitlines()]
assert all(u['elapsed']<v['elapsed'] for u,v in zip(log,log[1:]))
sequence=[x['event']for x in log]
assert sequence[:6]==['launch','click','gate_start','gate_running','gate_end','course_start']
assert sequence[-3:]==['course_end','quit_requested','quit_posted']
assert set(sequence[6:-3])=={'arrival24','neutral'} and sequence.count('arrival24')==7
assert log[0]['pid']==log[-1]['pid']==log[-2]['pid']==r['owner']['pid']
assert log[0]['creation']==r['owner']['creation_filetime'] and log[0]['trial']==trial
assert log[-2]['cls']=='Wolfenstein' and log[-2]['action']=='WM_CLOSE'
assert log[1]['prefix']==pin(console.read_bytes()[:log[1]['prefix']['bytes']])
assert log[2]['source']==digest(w/'controls/inputs.json') and log[3]['pid']>0
assert not log[4]['exit_code'] and log[4]['output']==retained['gate.log']
assert (session/'gate.log').read_bytes().splitlines()[-1]==b'Final snapshot objective states: [3, 3, 3, 4]'
assert log[5]['source']==digest(w/'controls/range_driver.py') and not log[-3]['exit_code']
steps=console.parent/'e0330route'
actions=sorted(steps.glob('*'))
assert len(actions)==log[-3]['inputs']==81
for i,f in enumerate(actions,1):
    assert f.name==f'step{i:04d}.bin'
    assert re.fullmatch(rb'(?:P000|[ULRDFBASlrud][0-9]{3})\n',f.read_bytes())
for n in log:
    if n['event']=='neutral':
        assert actions[n['seq']-1].read_bytes()==b'P000\n'
        i,m=one(r'^\[E0330 ROUTE\] sample seq=%d time=\d+ snap=(\d+) '%n['seq'])
        assert int(m[1])==n['tick'] and i<shutdown
d=read(w/'full34.json')
record34=read(w/'read34.json')
assert record34['exit_code']==2 and record34['inputs']['console.log']==retained['console.log']
assert record34['output']==retained['full34.json']==cap['unchanged_result']
assert d['interval_sha256']==retained['console.log']['sha256'] and d['failures']==['A28C']
course=d['course']
assert course['click']==buttons and not course['sequence_gaps'] and not course['match_failures']
assert [x['snap']for x in course['tail']]==log[-3]['tail'] and course['last24']==104850
assert log[-3]['arrival']=={str(x['slot']):x['tick']for x in log if x['event']=='arrival24'}
assert all(course['owners'][str(k)]['route']['24'][1]==t for k,t in log[-3]['arrival'].items())
assets=Path(sys.argv[1])
import zipfile
expected=previous(336,'NATURAL_CAMPAIGN.json')['e0330-full-continuous']['original_roots']
scripts={}
k='animscripts/setposemovement.gsc'
for arch in sorted(assets.glob("pak*.pk3"),reverse=True):
    with zipfile.ZipFile(arch) as pack:
        for path in pack.namelist():
            key=path.casefold()
            if key not in scripts and key in {*expected,k}:scripts[key]=(arch.name,pack.read(path))
assert {key:pin(scripts[key][1])['sha256']for key in expected}==expected
pak,body=scripts[k]
assert pak=='pak5.pk3' and pin(body)['sha256']=='bfbda770825e513c19be2d0cd5200bf70a9421e2ec70bd9c0fe40b593e78bb56'
src=body.splitlines()
line_keys=[895,982,1062,1233]
for n in line_keys:
    row=src[n-1].lower().split()
    assert row[1].startswith(b'updateprone(') and b'45up' in row[1] and b'45down' in row[2]
assert b'setflaggedanimknoball' in src[1185].lower()
assert b'maymovetopoint' in src[1086].lower() and src[1088].strip()==b'else'
assert src[1089].strip().startswith(b'/#') and src[1089].strip().endswith(b'#/')
assert b'diveanim' in src[1087] and b'crouch2prone_gunsupport' in src[1090]
branch=previous(420,'BRANCH.json')['retail']
assert branch['lines']==[1087,1088,1090,1091] and branch['kinds']==[33,21,41,21]
assert branch['true_until_entry']['return_pc']==branch['separate_after_normal_return']['offsets'][0]==6756
assert branch['separate_after_normal_return']['return_pc']==6794
previous_trace=previous(420,'LIVE.json')
resources={}
for node,frames in [(229,45),(273,26),(276,51),(282,1),(284,1)]:
    _,m=one(r'^\[377 locomotion resource\] ordinal=%d name=(\w+) frames=(\d+) intervals=(\d+) fps=(\d+) notes=(\d+)'%node)
    assert list(map(int,m.groups()[1:4]))==[frames,frames-1,30]
    resources[str(node)]=dict(name=m[1],frames=frames,fps=30,notes=int(m[5]))
phase=runpy.run_path(str(source/'phase.py'))
raw=console.read_bytes().splitlines(True)
v=phase['examine'](raw,d,previous_trace)
assert shutdown<v['order'][1][1] and v['order'][0][1]<buttons[0]
result=dict(experiment=pair['experiment'],parent=pair['parent'],source_set=approved['source']['after'],
    candidate=pair['observed_source']['after'],active_src=r['production_src_tree'],runtime_inputs=inputs,checks=checks,
    module_observations=seen,process=r['process'],maps=maps,starts=starts,stock_buttons=buttons,
    actions=len(actions),gates=[3,3,3,4],action_bytes=pin(b''.join(p.read_bytes()for p in actions)),
    arrivals=log[-3]['arrival'],last24=course['last24'],tail=log[-3]['tail'],shutdown=shutdown,
    original_roots=expected,script=dict(name=k,pak=pak,metadata=pin(body),lines=line_keys),
    resources=resources,private_hashes=retained,full_chain=False,analyst_exit=2,measures=v)
if source.resolve()==w and not (w/'ENTRY.json').exists():put(w/'ENTRY.json',result)
assert read(w/'ENTRY.json')==json.loads(json.dumps(result))
assert read(source/'ENTRY.json')==read(w/'ENTRY.json')
print('verified GAME, route and timings',v['server_rows'],v['selected_wakes'],v['pairs_held_targets'],'A28C refused',v['rejected']['rows'])
