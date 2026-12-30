from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0664'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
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


prev=w.parent/'iteration-0661'
retained=w.parent/'iteration-0659'
prior_ev=ev/'iteration-0661'
cadence=w.parent/'iteration-0663'
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
paths=["src/game/gsc_host/g_cod1_native_thread_frame.inc","tools/tests/actor_read_phase_test.c","tools/tests/run_actor_pose_read_test.py"]
frame,ctest,ptest=paths
where=Path(__file__).resolve().parent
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
prior=previous(661,'BUILD_INPUTS.json')
if where==w:assert prior==read(prev/'BUILD_INPUTS.json')
assert prior['src_tree']==active and prior['tools_tree']==tools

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


reports=["CHANGE.json","GAME.json","ABI.json","REUSE.json","CENSUS.json","PAIRED.json","GUARDS.json","MOTION_INPUTS.json","REVIEW_INPUTS.json","candidate/ENTRY.json","candidate/PAIR.json"]
def validate(docs):
    def get(x):return read(docs/(x+'.json'))
    plan=get('CHANGE')
    assert set(plan['files'])==set(paths) and plan['before']==active and plan['before_tools']==tools
    assert plan['parent']==parent and plan['previous_game']==prior['game']
    assert plan['src_tree']=='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda' and plan['tools_tree']=='64114127239f95ea5791c6d63b043c0b4ff78b53'
    assert plan['source_sha256']['sha256']=='eb6b818b2b27dd15fd96ac60969a2f1376bb519f018450fefa41c34973b6aa70'
    assert plan['source_count']==1870 and plan['consumers']==['src/game/gsc_host/g_cod1_gsc_test.c']
    for folder in ('src','tools'):assert tree_for(folder,plan['files'])==plan[folder+'_tree']
    for k in ('MOTION_INPUTS','REVIEW_INPUTS'):
        for name,v in get(k).items():
            data=lf((docs/name).read_bytes())
            assert pin(data)==dict(bytes=v['bytes'],sha256=v['sha256']) and blob(data)==v['blob']
    c=get('CENSUS')
    assert c['base']==active and c['tools']==tools
    assert c['sites']==dict(FULL=13,M89=1,M90=2,fields=38)
    assert c['fields']==['session_id','origin_host_ms','last_host_ms','state','logical_ms','busy','has_error']
    assert c['m90']==plan['files'][frame]['result']
    assert not c['executed_in_current_game'] and not c['frame_or_thread_cpu_proven']
    pairs=get('PAIRED')['comparisons']
    assert set(pairs)=={'89','90'}
    assert all(v['compiled']['exit_code']==v['ran']['exit_code']==0 for v in pairs.values())
    assert pairs['89']['output'].endswith('matched=36 accepted=16 current=9 extra_tasks=137 sizes=680/40')
    assert pairs['90']['output']=='matched=52 ordinary_reads=2 completion_pause=1 errors=1 order=1'
    g=get('GUARDS')
    assert g['current_valid'] and g['stage_count']==10 and g['upper_reject'] and g['null_output_reject']
    assert g['before']['provider']=='snapshot' and g['after']['provider']=='timing'
    assert g['before']['output']==g['after']['output']=='ACTOR_READ_PHASE_RESULT cases=38 stages=10 rejected_output_unchanged=1 instance_identity=1'
    for k in ('before','after'):assert g[k]['compile_exit']==g[k]['exit_code']==0
    game,abi,reuse=get('GAME'),get('ABI'),get('REUSE')
    assert game['parent']==parent and game['experiment']=='E0666' and game['src_tree']==plan['src_tree']
    assert game['tools_tree']==plan['tools_tree'] and game['toolchain']==prior['toolchain']
    assert game['command_inputs']==plan['game'] and game['consumers']==plan['consumers']
    assert game['reused']==aggregate(reuse) and game['reused_count']==len(reuse)==59
    assert sorted(reuse)==plan['reused'] and game['link']['exit_code']==0
    assert game['exports']==['dllEntry','vmMain'] and game['machine']=='x86'
    assert game['warnings']=={'C4005':1} and game['warning_sites_subset_of_prior_group']
    group,=game['groups']
    assert group['compile']['exit_code']==0 and group['files']==240 and list(group['units'])==game['consumers']
    assert abi['result']==prior['abi'].strip() and abi['exit_code']==0
    assert game['dll']==abi['inputs']['qagamex86.dll'] and game['dll']['sha256']=='7917dfa1c225fb0d071ccf9ce3a00e03967b2b71fa69ad75e85907ff55399060'
    pair=get('candidate/PAIR')
    entry=get('candidate/ENTRY')
    assert pair['candidate']==entry['src']==plan['src_tree'] and pair['parent']==parent
    assert pair['observer_abi']['status']==0 and pair['observer_abi']['result']==abi['result']
    assert entry['subject']==game['dll'] and entry['inputs']==pair['artifacts']
    assert entry['failure'] is None and entry['sv_fps']==20 and entry['origin']==950 and entry['updates']==28
    assert entry['reports_417']==130 and len(entry['retired'])==9 and len(entry['owners'])==7
    instructor=entry['instructor']
    assert instructor['lease']==[199,228] and instructor['transaction']==2 and instructor['tick']==200450
    assert entry['course_completed'] and entry['range_passed'] and len(entry['route']['rounds'])==12
    assert entry['whole_training'] and entry['training']['done']==11 and entry['training']['last_seq']==1358
    assert entry['transfer']['status']=='stop' and not entry['clean_handover'] and entry['replay']['count']==143
    assert entry['voice_delivery']['briefing']==20 and entry['queue_pathfinder']==802850 and not entry['pathfinder_gsc']
    assert not entry['wall_performance_accepted'] and entry['process']['exit_code']==0 and all(entry['checks'].values())
    assert entry['artifacts']['console.log']['sha256']=='3c6e6a17e27247db89f3f71ad369b78cf36361b9ae09c951835e4eb6a48cb868'
    trials={'candidate':dict(modules=entry['inputs'],console=entry['artifacts']['console.log'],trial=pair['trial'],subject=entry['subject'])}
    return dict(**plan,experiment='E0666',trials=trials,range_passed=True,instructor=instructor,
        acceptance='Three timing reads. Reviewed x86 component pairs, unchanged ABI, all 11 Training objectives and stock handover request. No acceptance of clean briefing or Pathfinder GSC.',
        whole_training=True,clean_handover=False,pathfinder_gsc=False,
        receipts={f:pin(lf((docs/f).read_bytes()).rstrip()+b'\n')for f in reports})
if __name__=='__main__':
    check_base()
    plan=validate(w)
    game=read(w/'ordinary-inputs.json')['game']
    assert aggregate(game)==plan['game'] and len(game)==1011
    assert tree_for('src',plan['files'])==plan['src_tree'] and tree_for('tools',plan['files'])==plan['tools_tree']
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
