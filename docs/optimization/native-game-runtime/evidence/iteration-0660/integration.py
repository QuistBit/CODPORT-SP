from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0660'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='21261380a0a5f9ffd073d6816bad47887ae8cafd'
original='136ba3d3267c61b9bd5e00014de171c0ce730218'
host='src/game/gsc_host/g_cod1_entity_host.c'
aim,weight='src/game/gsc_host/g_cod1_actor_aim_at_pos.inc','src/qcommon/cod1_actor_aim_weight14.h'
test='tools/tests/xanim_commands_test.c'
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

prev=w.parent/'iteration-0659'
prior_ev=ev/'iteration-0659'
active='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
tools='9e010f493cc7c59cb460b787ce3d5fddffbe8698'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def tree_for(path,changes):
    """Replace only the selected leaf identifiers, preserving parent tree mode and order."""
    tree=git('cat-file','tree',parent+':'+path)
    parent_files={k:v for k,v in changes.items()if k.startswith(path+'/')}
    assert parent_files
    children=sorted({path+'/'+k[len(path)+1:].split('/',1)[0]for k in parent_files})
    for k in children:
        new=changes[k]['new_blob']if k in changes else tree_for(k,changes)
        old=rev(parent+':'+k)
        tail=('/'+k).split('/')[-1].encode()+b'\0'
        target=tail+bytes.fromhex(old)
        assert tree.count(target)==1,k
        tree=tree.replace(target,tail+bytes.fromhex(new))
    return hashlib.sha1(b'tree '+str(len(tree)).encode()+b'\0'+tree).hexdigest()

def validate(docs):
    def get(f):return read(docs/(f+'.json'))
    plan=get('CHANGE')
    assert plan['parent']==parent and plan['before']==active and plan['before_tools']==tools
    assert {k:len(v)for k,v in plan['hunks'].items()}==dict(E0333=6,x61=3,x63=5)
    assert sorted(plan['files'])==sorted(["src/game/gsc_host/g_cod1_actor_active_prone.inc","src/game/gsc_host/g_cod1_actor_aim_at_pos.inc","src/game/gsc_host/g_cod1_actor_generic_host.inc","src/game/gsc_host/g_cod1_actor_immediate_host.inc","tools/tests/actor_setanim_transaction_test.c","tools/tests/run_actor_look_phase_test.py","tools/tests/run_actor_setanim_transaction_test.py"])
    assert plan['src_tree']=='9d66bea94e061e91efea75827a624a7f76b5706e' and plan['tools_tree']=='e2aeb4adb7c33cf432dc95191586918807836693'
    assert plan['source_sha256']['sha256']=='6fef1d1ee5c0202bb5aab59ea9612e524b645e621a10896ed4f2bc90f9548049' and plan['source_count']==1870
    workers=get('WORKERS')
    assert workers['x63']['source_count']==plan['staged_files']==495 and plan['test_fixture']==workers['x63']['sources']
    assert workers['x63']['stage_exit']==[0,0] and workers['x63']['expected_cases']==193
    assert {k:v['commit']for k,v in workers['inputs'].items()}=={"58":"d654970411b27ce2aebd9238b69d9cab0b76c4f2","59":"2a072f734d4b50060d944d513a3debf9993113b9","x61":"2569fe9cf81fe8c7132b6a83c448f65d1aeff7e6","x63":"c55535424e51cfa4f1eba6fee1c0e66520a4a6ae"}
    assert len(workers['cases'])==20 and sum(v[3]for v in workers['cases'])==12
    supplement=get('SUPPLEMENT')
    assert supplement['phase_compilation_only'] and not supplement['eye_benchmark_passed']
    assert len(supplement['A61']['rows'])==10
    review=get('REVIEW')
    assert review['parent']==parent and review['proposed']['edges']==201 and review['npc']['edges']==59
    prior=read(prior_ev/'BUILD_INPUTS.json')
    assert prior['src_tree']==active and prior['game']==plan['previous_game']
    assert prior['tools_tree']==tools and prior['shared_boundary']['ordinal']==282
    game=get('GAME')
    observer=get('OBSERVER')
    assert game['src_tree']==plan['src_tree'] and game['tools_tree']==plan['tools_tree']
    assert game['command_inputs']==plan['game'] and game['consumer']==host
    assert game['dll']['sha256']=='98089d8cf91c9b2fb17f125ace432110f754c25bb153f9f2053364a9f0f689f9' and game['normalized']['sha256']=='6ea68102d8d3c4eb05bda94cc44504bf57770c03899a4aefb819fd80a705c439'
    assert game['normalized']!=prior['normalized']
    assert observer['ordinary_game']==game['dll'] and observer['ordinary_src_tree']==plan['src_tree']
    assert observer['source']['sha256']=='074d6b847958eb448d13a7789a4ee72fcc3a3fe7c1bea90128910c45b9b85a46' and list(observer['delta'])==['src/game/gsc_host/g_cod1_actor_active_prone.inc']
    assert observer['maximum_including_nul']<=observer['buffer_limit']==1024
    trace=get('TRACE_GAME')
    assert trace['dll']['sha256']=='569fe3cf2822aca9018d732215ea6633fe673c1ee18e02fbf5df77fcbc3ea081' and trace['command_inputs']==observer['command_inputs']
    assert trace['consumed']!=game['consumed'] and trace['external']==game['external']
    assert trace['warnings']==game['warnings'] and sum(game['warnings'].values())==2077
    assert game['toolchain']==prior['toolchain']==trace['toolchain']
    assert aggregate(get('REUSE'))==game['reused']==trace['reused'] and len(get('REUSE'))==59
    trials={}
    for side,build,abi,tree in [('candidate',game,get('ABI'),plan['src_tree']),('observer',trace,get('TRACE_ABI'),'af3e39f0b87ab0a43b425a0ad0ab1d1257f125c7')]:
        assert build['files']==387 and build['compile']['exit_code']==build['link']['exit_code']==build['changed_headers_warnings']==0
        assert build['exports']==['dllEntry','vmMain'] and build['machine']=='x86'
        entry=get(side+'/ENTRY')
        bind=get(side+'/PAIR')
        assert entry['experiment']==bind['experiment']=='E0662' and entry['arm']==bind['side']==side
        assert bind['parent']==parent and bind['candidate']==entry['src']==tree
        assert bind['production_src_tree']==active and entry['inputs']==bind['artifacts']
        assert entry['subject']==build['dll']==bind['artifacts']['qagamex86.dll']==abi['inputs']['qagamex86.dll']
        assert abi['result']==bind['observer_abi']['result']==prior['abi']
        assert abi['exit_code']==bind['observer_abi']['status']==0
        assert entry['origin']==950 and entry['sv_fps']==20 and all(entry['checks'].values())
        assert len(entry['owners'])==7 and not entry['whole_training'] and entry['gate_completed']
        assert entry['process']['exit_code']==0 and entry['process']['owned_child_reaped'] and not entry['process']['terminated']
        for actor in entry['owners']:
            start=actor['first_commands']
            ticks=[v['tick']for v in actor['updates']]
            assert [v['method']for v in start]==[3,4,9] and len(ticks)==4
            assert ticks[:3]==[ticks[0],ticks[0]+700,ticks[0]+2350] and ticks[2]<ticks[3]<actor['arrival24']['tick']
        trials[side]=dict(src=tree,modules=bind['artifacts'],console=entry['artifacts']['console.log'],actions=entry['controls'],
            arrivals=len(entry['owners']),process_exit=entry['process']['exit_code'],reports=entry['reports_417'])
    assert [k for k,h in trials['candidate']['modules'].items()if trials['observer']['modules'][k]!=h]==['qagamex86.dll']
    c=get('candidate/ENTRY')
    assert c['course_completed'] and c['successful_update_observed'] and c['updates']==28 and c['controls']==426
    assert c['route']['course_complete']==dict(seq=284,state=[3,3,3,3,4,1],tick=152950)
    assert c['course_driver_exit']==1 and c['failure']['tick']==199950 and c['failure']['phase']==6
    assert not c['failure']['cause_established'] and len(c['retired'])==9 and c['save_refusals']==3
    assert [v['weapon']for v in c['route']['pickup']]==[0,36,36]
    assert [v['reserve']for v in c['route']['pickup']]==[0,75,75]
    assert [v['clip']for v in c['route']['pickup']]==[0,15,15]
    assert not c['leaf_ordinals_in_live_log'] and not c['previous_tree_clock_in_live_log']
    t=get('observer/ENTRY')
    assert t['diagnostic_only'] and t['successful_updates']==28 and t['set_anim_calls']==56 and t['set_weight_calls']==84
    assert t['src']!=c['src'] and t['analysis']['original_rejection']=='SetAnim'
    assert len(t['analysis']['negative_cases'])==10 and t['analysis']['resource']['nodes']==2078
    audit=t['audit']
    assert [v['previous']for v in t['by_order']]==[7,0,0,7] and audit['prior_delta_ms']=={'0':14,'50':14}
    assert audit['weight_targets']==[[283,255,281]] and not audit['pose_time_changed']
    for node,row in audit['leaves'].items():
        assert row['net_weight_change']==row['net_goal_change']==(21 if node=='255'else 7)
        assert row['intermediate_only']==(21 if node in ('281','283')else 0)
        assert row['zero_phase_both']==28 and not row['phase_or_cycle_on_set'] and not row['phase_or_cycle_on_weight']
    assert not any(t['ordinary_comparison'].values())
    return dict(**plan,experiment='E0662',trials=trials,gate=prior['shared_boundary'],next_failure=c['failure'],
        admission='ActorPhaseCommandBegin only for VM commands. No grant to direct frames or Aim.',
        observer_only=True,ordinary_game=game['dll'],receipts={f:pin(lf((docs/f).read_bytes()).rstrip()+b'\n')for f in ["CHANGE.json","GAME.json","ABI.json","REUSE.json","WORKERS.json","SUPPLEMENT.json","PATCHES.json","REVIEW.json","candidate/ENTRY.json","candidate/PAIR.json","TRACE_GAME.json","TRACE_ABI.json","OBSERVER.json","observer/ENTRY.json","observer/PAIR.json"]})
if __name__=='__main__':
    check_base()
    plan=validate(w)
    game=read(w/'ordinary-inputs.json')['game']
    assert aggregate(game)==plan['game'] and len(game)==1011
    for name in ('src','tools'):assert tree_for(name,plan['files'])==plan[name+'_tree']
    for k,item in plan['files'].items():
        source=w/'ordinary-src'/k
        assert source==w/item['origin'] and seal(source)==item['result']
        assert seal(root/k)==item['input'] and rev(parent+':'+k)==item['old_blob']
        assert blob(lf(source.read_bytes()))==item['new_blob']
    for k,h in game.items():assert seal((w/'ordinary-src' if k in plan['files']else root)/k)==h,k
    for side,trial in plan['trials'].items():
        pair=read(w/side/'PAIR.json')
        assert all(seal(root/v)==trial['modules'][k] for k,v in pair['files'].items())
        assert seal(root/'build/native-campaign-runtime'/pair['trial']/'profile/main/console.log')==trial['console']
    write(w/'INTEGRATION.json',plan)
    print('ordinary source verified',plan['src_tree'],len(plan['files']),'changed paths, ledger',len(plan['receipts']))
