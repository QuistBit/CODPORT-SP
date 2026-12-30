from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0661'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='5219a9106bc75feee7bd23c6887a3732bbeb7c91'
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

prev=w.parent/'iteration-0660'
prior_ev=ev/'iteration-0660'
active='9d66bea94e061e91efea75827a624a7f76b5706e'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
retained=w.parent/'iteration-0659'
historical=ev/'iteration-0334'
prior=read(prior_ev/'BUILD_INPUTS.json')
source_tree='5ce825f4a3a0d8ca2055551ee51560e830866e92'
def historical_bytes(k):
    file=historical/k
    data=lf(file.read_bytes())
    assert pin(data)==read(historical/'MANIFEST.json')['files'][k]
    return data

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
    paths=["src/game/g_cod1_entity_host.h","src/game/gsc_host/g_cod1_actor_delete_receipts.inc","src/game/gsc_host/g_cod1_native_thread_frame.inc","src/game/gsc_host/g_cod1_training_turret_host.inc","src/game/gsc_host/g_cod1_turret_host.inc"]
    assert sorted(plan['files'])==sorted(paths)
    assert len(plan['hunks'])==9 and set(x['file']for x in plan['hunks'])==set(paths)
    assert plan['src_tree']==source_tree and plan['tools_tree']==tools
    assert plan['source_sha256']['sha256']=='60efc661a160b7e9b5648fb1f09a72d0aa74d9035cda29c2f10d3801e885ab47' and plan['source_count']==1870
    assert plan['previous_game']==prior['game']
    assert plan['patch']==pin(historical_bytes('course-retirement.patch'))
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert tree_for('src',plan['files'])==source_tree
    game,abi,reuse=get('GAME'),get('ABI'),get('REUSE')
    assert game['dll']['sha256']=='6028b81be64c637499903df177b3017f8332554e40711454f18e58c8da64bdbd'
    assert game['dll']==abi['inputs']['qagamex86.dll'] and game['normalized']!=prior['normalized']
    assert abi['result']==prior['abi'].strip() and abi['exit_code']==0
    assert game['machine']=='x86' and game['exports']==['dllEntry','vmMain']
    assert game['src_tree']==source_tree and game['tools_tree']==tools and game['parent']==parent
    assert game['consumers']==plan['consumers'] and len(game['consumers'])==14
    assert [(g['header_set'],len(g['units']),g['files'],g['warnings'])for g in game['groups']]==[('609A',10,85,0),(None,3,540,2079),('713A',1,118,5)]
    assert game['command_inputs']==plan['game'] and game['warning_sites_subset_of_prior_group']
    assert game['reused']==aggregate(reuse) and sorted(reuse)==plan['reused'] and len(reuse)==46
    assert not set(reuse).intersection(plan['consumers'])
    proof=get('COMPONENT')
    assert proof['src']==source_tree and proof['early_only'] and proof['independent_producer']
    assert [z['asan']for z in proof['consumer']]==[False,True] and proof['cases_per_mode']==12
    assert all(z['status']=='passed'for z in proof['consumer'])
    cursor=get('CURSOR')
    assert cursor['src_tree']==source_tree and cursor['M79']['schedules']==25 and cursor['M79']['refusals']==11
    for owner in ('M68','M74','M75','M78','M79','M80'):
        record=(proof if owner in proof else cursor)[owner]
        for k,h in record['files'].items():
            f=docs/('motion-'+owner.lower())/k
            assert pin(lf(f.read_bytes()))==h or pin(lf(f.read_bytes()).rstrip()+b'\n')==h,(owner,k)
    for k,n in [('M75',12),('M79',26)]:
        record=(proof if k=='M75' else cursor)[k]
        assert len(record['artifacts'])==n
    pair=get('candidate/PAIR')
    entry=get('candidate/ENTRY')
    assert pair['candidate']==entry['src']==source_tree
    assert pair['parent']==parent and pair['production_src_tree']==active
    assert pair['artifacts']==entry['inputs'] and entry['subject']==game['dll']
    assert entry['experiment']=='E0663' and entry['sv_fps']==20
    assert entry['updates']==28 and len(entry['owners'])==7 and len(entry['retired'])==9
    assert entry['control_failure']['tick']==199950 and entry['control_failure']['phase']==6
    assert entry['failure'] is None and entry['course_completed'] and entry['range_passed']
    assert not entry['whole_training'] and not entry['wall_performance_accepted']
    instructor=entry['instructor']
    assert instructor['lease']==[199,228] and instructor['transaction']==2 and instructor['tick']==187350
    route=entry['route']
    assert entry['controls']==483 and route['triplets']==479 and route['samples']==327 and route['press']==152
    assert [p['item']for p in route['pickups']]==[171,152]
    assert len(route['rounds'])==12 and len(route['reloads'])==1 and route['final']['reserve']==159 and route['final']['clip']==9
    assert route['phases'][-1]==dict(state=[3,3,3,3,3,4],seq=481,tick=215450)
    assert entry['save_refusals']==4
    dialogue=get('DIALOGUE')
    for owner in ('A67','A70'):
        for k,h in dialogue[owner]['files'].items():
            f=docs/('audio-'+owner.lower())/k
            assert pin(lf(f.read_bytes()))==h or pin(lf(f.read_bytes()).rstrip()+b'\n')==h,(owner,k)
    assert dialogue['matching_branch'] and [d['gap']for d in dialogue['runner_observation']]==[800,-800]
    assert dialogue['evidence']['shots']==12 and dialogue['evidence']['open_seq']==560
    assert dialogue['negative']==9 and not dialogue['last_alias_complete']
    trials={'candidate':dict(modules=entry['inputs'],console=entry['artifacts']['console.log'],trial=pair['trial'],subject=entry['subject'])}
    return dict(**plan,experiment='E0663',trials=trials,range_passed=True,instructor=instructor,
        acceptance='Original instructor committed deletion, seven runners and carbine goal 5 in ordinary GAME',
        whole_training=False,no_new_late_path=True,receipts={f:pin(lf((docs/f).read_bytes()).rstrip()+b'\n')for f in ["CHANGE.json","GAME.json","ABI.json","REUSE.json","COMPONENT.json","CURSOR.json","DIALOGUE.json","candidate/ENTRY.json","candidate/PAIR.json"]})
if __name__=='__main__':
    check_base()
    plan=validate(w)
    game=read(w/'ordinary-inputs.json')['game']
    assert aggregate(game)==plan['game'] and len(game)==1011
    assert tree_for('src',plan['files'])==plan['src_tree'] and rev('HEAD:tools')==plan['tools_tree']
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
