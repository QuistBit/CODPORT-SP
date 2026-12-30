from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0667'
parent='9ac023f63f760d4de3f3733bccf8baa3caafea53'
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def put(p,b):
    if p.exists():assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
def write(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())


prev=w.parent/'iteration-0665'
prior_ev=ev/'iteration-0665'
active='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
game_hash='2620b4488769c6158092d1f812364830177238f356e9dba60285ce0efb12b394'
where=Path(__file__).resolve().parent
trial='e0669-clear'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def previous(n,f):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/f).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][f],f
    return json.loads(data)
candidate=w.parent/'iteration-0666'
prior=previous(665,'BUILD_INPUTS.json')
proposed=previous(666,'BUILD_INPUTS.json')
if where==w:
    assert prior==read(prev/'BUILD_INPUTS.json') and proposed==read(candidate/'BUILD_INPUTS.json')
assert prior['src_tree']==active==proposed['src_tree'] and prior['tools_tree']==tools==proposed['tools_tree']
assert prior['game']==proposed['control'] and proposed['game']['sha256']==game_hash
assert proposed['parent']=='6f6fb90292e7eacb4079e243cd036807c41bdff9'
assert proposed['proposed_src']=='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
assert proposed['proposed_source_sha256']['sha256']=='eecb2ae1f1249d16be9d57521af7bb1547fb05c5c9b1b6cbff1b3eeb0d039d41'
assert not proposed['integrated'] and not proposed['gameplay_accepted']
assert prior['toolchain']==proposed['toolchain'] and prior['guarded_client']==proposed['observer']
assert prior['whole_training'] and prior['clean_handover'] and prior['brief_replayed']==0

import argparse, ast
cli=argparse.ArgumentParser()
mode=cli.add_mutually_exclusive_group(required=True)
mode.add_argument('--record-local',action='store_true')
mode.add_argument('--check',action='store_true')
cli.add_argument('--dll',type=Path)
opts=cli.parse_args()
def public(name):return pin(lf((where/name).read_bytes()))
pair=read(where/'candidate/PAIR.json')
entry=read(where/'candidate/ENTRY.json')
comp=read(where/'COMPARISON.json')
supp=read(where/'SUPPLEMENT.json')
ctx=read(where/'CONTEXT.json')
visible=read(where/'VISIBILITY.json')
modules=pair['artifacts']
old_entry=previous(665,'candidate/ENTRY.json')
expected=dict(prior['modules'])
expected['qagamex86.dll']=proposed['game']
assert modules==expected and proposed['game']!=prior['game']
assert entry['subject']==proposed['game'] and pair['trial']==trial
assert pair['parent']==parent and pair['production_src_tree']==active
assert pair['candidate']==entry['src']==proposed['proposed_src']
assert not pair['observer_abi']['status'] and pair['observer_abi']['result']==prior['abi']
assert pair['controls']['source']==prior['trial'] and pair['controls']['trial']==trial
assert len(pair['controls']['generated'])==13
assert pin(lf((ev/'iteration-0665/candidate/ENTRY.json').read_bytes()))==comp['before']
assert comp['after']==public('candidate/ENTRY.json') and comp['inputs']==public('SUPPORT.json')
assert not entry['failure'] and not entry['process']['terminated']
assert entry['process']['exit_code']==0 and entry['process']['owned_child_reaped']
assert all(entry['checks'].values()) and entry['sv_fps']==20
session=w/'candidate/session'
runtime=root/'build/native-campaign-runtime'/trial
operation=w/'recovery/training'
def simple(row):return {k:row[k] for k in ('bytes','sha256')}
def record():
    assert where==w
    check_base()
    r=read(runtime/'report.json')
    assert r['status']=='executed' and r['experiment']=='E0669'
    assert r['source_head']==parent and r['production_src_tree']==active
    assert r['owned_child_reaped'] and r['process']==entry['process'] and not r['termination_reason']
    assert all(r[k] is True for k in entry['checks'])
    assert {v['name']:simple(v) for v in r['runtime_inputs']}==modules
    for name,p in modules.items():
        assert seal(root/pair['files'][name])==seal(runtime/'runtime'/name)==p
    assert len(r['original_archives'])==16 and r['original_archives_after']==r['original_archives']
    archives={Path(t['path']).name:simple(t) for t in r['original_archives']}
    assert len(archives)==16
    required=sorted(name for name in modules if name.endswith('.dll'))
    measured={Path(t['path']).name:simple(t) for t in r['loaded_modules']['modules']}
    assert all(measured[name]==modules[name] for name in required)
    timeline=[json.loads(line) for line in (session/'plan.txt').read_text('utf-8-sig').splitlines()]
    sampled=[]
    for row in timeline[1:-1]:
        if row['status']!='running':continue
        assert row['owner']==r['owner']
        found={m['module']:m['sha256'] for m in row['loaded_modules']['modules'] if m['module'] in modules}
        assert found=={name:modules[name]['sha256'] for name in required}
        sampled.append(found)
    assert len(sampled)==3
    result=read(operation/'result.json')
    assert result['status']=='completed' and result['stage_log_complete'] and result['stage_errors']==[]
    assert result['stage_event']=='quit_posted' and result['exit_code']==0
    assert read(operation/'exit.json')['exit_code']==0
    inputs=read(operation/'inputs.json')
    outputs=read(operation/'outputs.json')
    for f,h in entry['artifacts'].items():
        file={'console.log':runtime/'profile/main/console.log','report.json':runtime/'report.json'}.get(f,session/f)
        assert outputs[file.relative_to(root).as_posix()]==seal(file)==h
    assert r['original_assets_verified_at_plan'] is True
    for row in r['original_archives']:
        path=Path(row['path']).as_posix().casefold()
        match=[v for k,v in inputs.items() if k.replace(chr(92),'/').casefold()==path]
        if Path(path).name.startswith('localized_english_'):
            assert not match
        else:assert match==[simple(row)]
        assert seal(Path(row['path']))==simple(row)
    stages=[{k:t[k]for k in ('stage','exit_code','output')} for t in result['stage_results']]
    return dict(experiment='E0669',trial=trial,process_exit=0,
        archives=archives,stages=stages,loaded=sampled,stage_log=entry['checkpoint_log'],
        recovery={k:seal(operation/k) for k in ('inputs.json','outputs.json','result.json','exit.json','stdout-stderr.log')},
        input_count=len(inputs),plan_count=len(read(operation/'plan.json')['inputs']),plan_pk3=11,launcher_pk3=16,output_count=len(outputs),raw_files_public=False)
if opts.record_local:write(where/'COLLECT.json',record())
receipt=read(where/'COLLECT.json')
assert receipt['plan_count']==67 and receipt['input_count']==127 and receipt['output_count']>=1329 and len(receipt['archives'])==16
assert all(re.fullmatch('[a-zA-Z0-9_]+[.]pk3',f) and v['bytes']>0 and re.fullmatch('[0-9a-f]{64}',v['sha256'])
           for f,v in receipt['archives'].items())
assert receipt['loaded']==[{k:p['sha256'] for k,p in modules.items() if k.endswith('.dll')}]*3
names=[['gate',0],['course',0],['range',0]]+[s[:2]for s in entry['stages']]+[['menu',0]]
assert len(names)==19 and names==[[v['stage'],v['exit_code']] for v in receipt['stages']]
assert [t for t in names if t[1]]==entry['controller_interruptions']==[
    ['auto-008-charge',1],['auto-013-exit',1],['auto-018-exit',4]]
assert all(entry['artifacts'][s['stage']+'.log']==s['output'] for s in receipt['stages'])
assert receipt['stage_log']==entry['checkpoint_log'] and receipt['process_exit']==0
t=entry['training']
done=t['completed']
assert entry['whole_training'] and entry['clean_handover'] and entry['range_passed']
assert t['status']=='us_intro' and t['done']==len(done)==11
assert [done[str(i)][0]for i in range(1,12)]==[44,54,71,352,548,757,847,897,1027,1215,1329]
assert [done[str(i)][2:5]for i in (9,10,11)]==[[14,0,1]]*3
assert entry['posted']==sum(entry['consumed'].values())==t['last_seq']==1329
assert not entry['control_failure'] and entry['last_unanswered_sample'] is None
assert entry['guard']['training']==dict(paired=430,requests=7,samples=892,steps=1329)
assert not any(entry['guard']['intro'].values()) and entry['replay']['count']==0
assert entry['guard']['completions']==entry['voice_delivery']['briefing']==20
assert not entry['pathfinder_gsc'] and entry['guard']['pf_script_start']==0
assert entry['instructor']['lease']==[199,228] and entry['instructor']['tick']==212050
assert len(entry['retired'])==9 and entry['updates']==28 and entry['reports_417']==132
assert entry['save_refusals']==4 and entry['transfer']['refusals']==dict(training=5,transition=0,intro=2)
assert entry['final_display_context_release_failed'] is True
assert not entry['leaf_ordinals_in_live_log'] and not entry['revision_recorded_in_live_log']
assert not entry['previous_tree_clock_in_live_log']
assert entry['artifacts']['console.log']==supp['sha']==ctx['comparison'][-1]['console']
assert [row[1] for row in supp['m100']['blast_line_slot_gen_damage_wake_before']]==[185,186,184]
assert entry['m83_original']=='charge interval' and entry['weapons']['charge'][-1]==9950
assert not entry['weapons']['selection_bounds']['m83_passed']
assert ctx['clocks']['deltas']==[9965,9950,10145,10000] and not ctx['script_timer_recorded']
assert visible['synthetic'] and not visible['server_write_identified'] and visible['sources']==21
assert visible['on_log']==ctx['clocks']['line_cg_snap_cmd_last_pose'][1:]
assert visible['possible_model_carriers']==list(range(528650,528851,50))
assert [(v['clip'],v['pickup_to_selection_ms'])for v in ctx['comparison']]==[
    (887,[-1500,-1450]),(887,[1150,1200]),(888,[2750,2800])]
assert ctx['comparison'][-1]['blocked'][0]['states'][-1]==[15259,35550,1,0,1]
assert not ctx['flag_recorded'] and ctx['check']['exit_code']==visible['exit_code']==0
m,x=comp['M104'],comp['X97']
assert comp['M103']['reason']=='order IDs' and m['reason']=='switch request' and m['secondary_limit']=='charge interval'
assert set(comp['exits'])=={'m103','m104','x96','x97'} and {v['exit_code']for v in comp['exits'].values()}=={1}
assert not any(comp[k] for k in ('same_actions','same_actor_signature','step_equivalence'))
assert m['batches']==[len(y['orders']) for y in (old_entry,entry)]==[8,3]
assert m['release_intervals']==[10150,9950] and m['first_slot'][0]==684 and m['first_ready'][0]==691
assert not x['exact'] and not x['x94_signature_equal'] and x['x94_events']['shared']==58
assert x['owner_ids']['shared']==15 and x['x94_owner_chains_shared']==19
for pins in (read(where/'SUPPORT.json'),ctx['inputs'],visible['files']):
    for name,p in pins.items():
        data=lf((where/name).read_bytes())
        assert blob(data)==p['blob'] and pin(data)==simple(p),name
for name,p in ctx['static_files'].items():
    assert pin(git('show',parent+':'+name))==p,name
assert public('x86/clear.patch')==proposed['receipts']['x86/clear.patch']
assert public('LIVE_QUESTION.txt')==pair['question']
files="""LIVE_QUESTION.txt
live.py
track.py
launch_local.py
late.py
victory_ui.py
timeline.py
bind.py
candidate/PAIR.json
candidate/ENTRY.json
SUPPLEMENT.json
COMPARISON.json
COLLECT.json
receipt.py
observation.py
live_ninth.py
ninth.py
supplement.py
verify.py
motion-m95/check.py
motion-m95/README.md
motion-m96/prepare.py
motion-m96/test.c
motion-m96/README.md
audio-a86/briefing.py
audio-a86/pins.json
audio-a86/test.py
audio-a86/README.md
motion-m83/audit.py
motion-m91/progress.py
motion-m92/boundary.py
audio-a83/reply.py
audio-a74/map.py
audio-a67/audio.py
audio-a74/pins.json
audio-a67/pins.json
arms.py
route.py
REVIEW_INPUTS.json
audio-a89/elder.py
audio-a89/test.py
audio-a89/README.md
audio-a70/voice.py
audio-a70/pins.json
motion-m100/check.py
motion-m100/receipt.json
motion-m100/README.md
x94/check.py
x96/verify.py
motion-m103/compare.py
motion-m103/README.md
SUPPORT.json
motion-m104/audit.py
motion-m104/README.md
x97/delta.py
x97/README.md
CONTEXT.json
x86/clear.patch
audio-a93/clocks.py
audio-a93/test.py
audio-a93/README.md
motion-m105/README.md
x98/README.md
x98/verify.py
study.py
trace.py
audio-a94/README.md
audio-a94/sources.json
audio-a94/visibility.py
VISIBILITY.json""".splitlines()
receipts={p:public(p) for p in files}
for f in files:
    if f.endswith('.py'):ast.parse((where/f).read_bytes(),filename=f)
if opts.dll:assert seal(opts.dll)==proposed['game']
b=dict(experiment='E0669',iteration=667,parent=parent,src_tree=active,tools_tree=tools,
       source_sha256=prior['source_sha256'],proposed_src=proposed['proposed_src'],
       proposed_source_sha256=proposed['proposed_source_sha256'],game=proposed['game'],
       control=prior['game'],guarded_client=prior['guarded_client'],modules=modules,
       toolchain=prior['toolchain'],receipts=receipts,trial=trial,whole_training=True,
       clean_handover=True,brief_replayed=0,pathfinder_gsc=False,course=entry['route']['course_complete'],
       transition=done['11'],save_refusals=4,abi=prior['abi'],console=entry['artifacts']['console.log'],
       integrated=False,matched_work=False,performance_accepted=False,gameplay_accepted=False,
       strict_charge_accepted=False,animation_equivalence=False,gameplay_performance_accepted=False)
if opts.record_local:write(where/'BUILD_INPUTS.json',b)
assert b==read(where/'BUILD_INPUTS.json')
print('E0669 verified',len(receipts),'evidence files. Training 11, briefing 20, no queue replay.')
print('M83, M103, M104, X96 and X97 do not establish parity. No integration.')