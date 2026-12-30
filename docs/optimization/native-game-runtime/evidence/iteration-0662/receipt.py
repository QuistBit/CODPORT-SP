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
if not __debug__:raise RuntimeError('checks required')
def put(p,d):
    b=(json.dumps(d,indent=2,sort_keys=True)+'\n').encode()
    if __name__!='verify' and not p.exists():
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
w=root/'iteration-0662'
previous_live=previous(657,'BUILD_INPUTS.json')
prev_pair=previous(647,'PAIR.json')
prior=docs/'iteration-0647'
peers=root/'iteration-0647'
origin=root/'iteration-0605'
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0664' and trial=='e0664-first-contact'
approved=read(w/'BUILD_INPUTS.json')
assert pair==approved and pair['candidate']==approved['observed_source']['after']['sha256']
before=previous(657,'ENTRY.json')
assert pair['source']==previous_live['observed_source']
assert pair['previous']==previous_live['candidate']==pair['source']['after']['sha256']
assert pair['observed_source']==read(w/'source.json')==pair['game']['source']
assert pair['observed_source']['before']==pair['source']['after'] and len(pair['observed_source']['changes'])==12
assert pair['game']==read(w/'GAME.json') and len(pair['game']['compiled'])==10 and pair['game']['linked_old_objects']==50
assert pair['abi']==[86,61] and pair['protocol']==61
assert previous(647,'PEERS.json')==read(peers/'PEERS.json')
assert pair['engine']==previous_live['engine']
assert pair['transfer']==pin(lf(source/'TRANSFER.json'))
report=r=read(rdir/'report.json')
snap=[json.loads(line) for line in (w/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed'
assert r['status']=='executed' and r['experiment']==pair['experiment'] and r['source_head']==pair['parent']
assert r['production_src_tree']=='5ce825f4a3a0d8ca2055551ee51560e830866e92'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='pathfinder'
assert r['command'][-2:]==['+spmap','pathfinder'] and r['command'].count('+spmap')==1
assert r['settings']['s_e0331Pcm']=='1' and prev_pair['engine']['legacy_ring']==previous(604,'PCM.json')['legacy_ring']
assert r['settings']['ui_e0337ClickPregame']=='1' and r['settings']['sv_fps']=='20'
assert r['termination_reason']=='owned supervisor request'
assert r['process']['owned_child_reaped'] and r['process']['terminated']
assert r['owner']==snap[0]['owner'] and r['owner']['pid']>0
assert Path(r['owner']['image']).resolve()==(rdir/'runtime/WolfSP.exe').resolve()
assert len(snap)>=4 and pair['parent']=='f8d9b19797d97bb1bfe781534aa82006f28d86dc'
checks={k:r[k] for k in ('original_assets_unchanged','original_runtime_unchanged','runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged')}
assert all(v is True for v in checks.values())
inputs={v['name']:{k:v[k] for k in ('bytes','sha256')} for v in r['runtime_inputs']}
assert inputs==pair['artifacts']
for name,h in inputs.items():
    assert digest(rdir/'runtime'/name)==h
    if name=='qagamex86.dll':assert h==approved['game']['dll']==digest(w/'game-fields/bin'/name)
    elif name=='WolfSP.exe':assert digest(root/'iteration-0657/audio/bin'/name)==h==approved['engine']['engine']==previous_live['engine']['engine']
    else:assert digest(peers/'audio/bin'/name)==h==prev_pair['audio']['unchanged'][name]
assert len(r['runtime_inputs'])==4
assert {k for k,h in inputs.items() if h!=previous_live['artifacts'][k]}=={'qagamex86.dll'}
assert len(r['original_archives'])==16 and r['original_archives']==r['original_archives_after']
assert pair['candidate']=='b2f2b5dea36589d2f06729c69fb5b150c9b1df96f36a6b391ce7c9022aaca415' and inputs['qagamex86.dll']['sha256']=='0ab16c11eee9a2eff08243ea6fd167a95887ad3d789b44923bddc6f6128e193b'
assert prev_pair['game']['audio_build']['enabled_marker'] and prev_pair['game']['audio_build']['added']=='/DCODPORT_A06=1'
assert prev_pair['game']['audio_build']['objects']==59
assert len(approved['plain_game_loops'])==2 and all(x==digest(root/'iteration-0657/candidate-src'/k)for k,x in approved['plain_game_loops'].items())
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
result=dict(experiment=pair['experiment'],parent=pair['parent'],source_set=approved['observed_source']['after'],candidate_build=pair['game_iteration'],
    active_src=r['production_src_tree'],runtime_inputs=inputs,checks=checks,reaped=True,termination=r['termination_reason'],
    module_observations=seen,maps=maps,starts=starts,stock_buttons=buttons,
    watchdog_extensions=record,deadline_seconds=budget,private_hashes=retained,performance_measured=False,full_transition=False,natural_entry_before=previous(596,'ENTRY.json')['natural_entry'])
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
failures=[(i,m.group())for i,m in matches(r'^\[GSC R77\] (?:frame|start) failed:.*|^ERROR: .*')]
shutdown=[i for i,m in matches('^----- Server Shutdown -----')]
owner=read(w/'owner-launch.json')
exit=read(w/'launcher-exit.json')
assert owner['trial']==trial and owner['parent']==r['source_head']
assert exit['launcher']==owner['launcher'] and exit['exit_code']==0 and exit['ended']>=owner['started']
for name in ('owner-launch.json','owner-results.json','launcher-exit.json','startup.log'):retained[name]=digest(w/name)
assert retained['console.log']['sha256']=='07f867e5488041c1563bbcb8fdc224222e1a4294cb65861ec4e8a360e4ab40c6'
assert len(starts)==1 and len(shutdown)==1 and len(failures)==1
assert watch[-1]['pending']==['failure']
assert failures[0][1].strip()=='ERROR: CoD script record lost its current owner'
host_error=one(r'^\[Campaign\] map Actor controller refused:\s*$')[0]
assert host_error<failures[0][0]<shutdown[0]==timeline['shutdown']['line']
refusal,fields=one(r'^\[E0659 refused\] (.+)$')
names='t frame game slot serial done ready queued entered invalid resumed src top state selection due'.split()
assert [s.split('=')[0] for s in fields[1].split()]==names
failed={s.split('=')[0]:int(s.split('=')[1]) for s in fields[1].split()}
assert [failed[k]for k in names]==[24800,473,492,178,1,1,-1,0,1,0,1,4,0,4,3,1150]
assert refusal==timeline['refuse']['line']<host_error
assert maps==['pathfinder'] and starts==[(timeline['main']['line'],1150)]
assert buttons==[timeline['button']['line']]
assert retained['report.json']['sha256']=='346806b4472f8cd7b487c58841e52ec033941521296bdb21d8ab705958902741'
assert r['process']['exit_code']==1 and r['process']['wall_seconds']>runs[-1]['elapsed_seconds']
assert timeline['shutdown']['observed_ms']<runs[-1]['elapsed_seconds']*1000
assert any(set(t)=={'cgamex86.dll','qagamex86.dll','uix86.dll'}for t in seen)
ordered='main start holder orientation result m66 m65 m67_first gate sample_row finish m67_last button scene stop retire refuse shutdown'.split()
assert all(timeline[i]['line']<timeline[j]['line'] for i,j in zip(ordered,ordered[1:]))
prevlog=rdir.parent/'e0659-init-binding/profile/main/console.log'
assert digest(prevlog)==before['private_hashes']['console.log']
def section(buf,name):
    return [l for l in buf.splitlines() if l.startswith(b'['+name.encode()+b'] ')]
equal={}
for key,count in [('X42',5),('X48',2),('M48',1),('E0659',5)]:
    first=section(prevlog.read_bytes(),key)
    current=section(raw,key)
    assert len(first)==len(current)==count
    if key=='E0659':
        assert first[:4]==current[:4] and b'[E0659] held ' in current[-1]
        assert b'checks=150 ' in first[-1] and first[-1].replace(b'checks=150 ',b'checks=159 ')==current[-1]
        current=current[:-1]
    else:assert first==current
    equal[key]=dict(rows=len(current),body=pin(b'\n'.join(current)))
motion=read(w/'MOTION.json')
join=read(w/'JOINS.json')
assert motion['console']==retained['console.log'] and motion['complete']
assert len(read(w/'GUARDS.json')['mutations'])==24
assert join['motion']['log']==motion['console']['sha256']
assert join['timers']==[32768,34] and join['eye'][0]=='angle' and join['eye'][2]<0
visit=motion['visit']
assert visit['observer']==[178,1,1,1] and motion['player']==[1,0,2]
assert visit['status']=='correlated' and visit['target_ps_equal'] and visit['contactRc']==47
assert visit['projected_visible']==0 and visit['visibility'] is None and not visit['x52_held']
assert motion['touch']['trigger_calls_before_cut']==2 and motion['touch']['first_actor_pair'] is None
a=motion['windows']['earlier']
assert [r['moves'] for r in a['commands']]==[[1],[]]
assert [(r['frame'],r['t'],r['time'])for r in a['commands']]==[(18,1100,'0,1000'),(18,1100,'0,100')]
mv,=a['moves']
assert not mv['impacts'] and not mv['native'] and mv['resets']==[5,12] and mv['final_n']==0
assert len(mv['traces'])==len(mv['attempts'])==4 and not a['slot_events']
assert all(r['peer']==[1022,0,0,0] for r in mv['traces']+mv['attempts'])
assert all(r['before']==r['after']==0 for r in mv['attempts'])
sample=a['positions'][0]['samples']
assert {s['origin']for s in sample}=={'c4838000,c2880000,c336df58'}
assert [(s['i'],s['velocity'])for s in sample if s['velocity']!='00000000,00000000,00000000']==[(i,'00000000,00000000,3d584800') for i in [8,9]]
assert [s['time'] for s in sample if s['k']==12]==[[66,0],[100,66]]
for group in ('first','late_first','next'):
    q=motion['windows'][group]
    assert not any(q[x]for x in ('commands','moves','positions','full_lists','slot_events','observed_pm'))
    assert q['impact_pairs'] is None
def fields_at(pref):
    _,m=one('^'+re.escape(pref)+' (.+)$')
    parts=m[1].split()
    d=dict(p.split('=',1)for p in parts)
    assert len(d)==len(parts)
    return d
gate=fields_at('[M59]')
assert [gate[k] for k in 'h f slot blocks expired changed fx chosen x52 contactRc joined grant'.split()]==['1150','19','178','80','f','0','7','0','0','47','0','0']
assert one(r'^\[M59\] ')[0]<timeline['m66']['line']
mix=join['audio']['observed']
assert mix['cuts']==[timeline[k]['line']for k in ('m67_first','m67_last')]
assert mix['refusal_line']==refusal and {k:int(v)for k,v in mix['refusal'].items()}==failed
assert mix['stop_line']==timeline['stop']['line'] and mix['retire_line']==timeline['retire']['line']
assert mix['retire_line']<mix['acks'][-1]['line']<mix['init_lines'][-1]<refusal
assert mix['last_snapshot']<failed['t'] and not mix['game_delivery_observed']
assert mix['refusal']==join['audio']['baseline']['refusal'] and failed['slot']==before['failed']['slot']
assert failed['t']==before['failed']['tick'] and failed['frame']+19==failed['game']
assert failed['due']==int(gate['h']) and host_error==refusal+1
retained['startup.jsonl']=digest(w/'startup.jsonl')
result.update(status='PATHFINDER_WORLD_ONLY_BEFORE_VISIT_UNCHANGED_EXPIRY_BLOCKS_CONTACT',complete_mission=False,original_archives=len(r['original_archives']),
    stop=dict(child=1,supervisor=0,timeline=0,after_shutdown=True,timeline_pending=watch[-1]['pending']),
    failed=dict(tick=failed['t'],slot=failed['slot'],fields=failed,line=refusal,reason_line=host_error,
        terminal=failures[0][0],error=failures[0][1].strip(),shutdown=shutdown[0]),
    startup=timeline,earlier_equal=equal,held_checks=[150,159],visit=visit,gate=gate,audio=mix,
    pm=dict(command_count=2,pm_count=1,world_attempts=4,contact_pairs=0,delta_ms=[66,34],
       position_samples=len(sample),trace_actor_matches=0,frame=18,tick=1100,cuts=motion['cuts'],stream=motion['stream']),
    next_actor_observed=False,transition_granted=False,normal_exit=False)
put(w/'ENTRY.json',result)
print(result['status'],len(timeline),len(seen),len(sample),mix['frames'],refusal,host_error,shutdown[0])
