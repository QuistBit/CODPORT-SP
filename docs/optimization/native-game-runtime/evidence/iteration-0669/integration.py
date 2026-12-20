from pathlib import Path
import sys, hashlib, subprocess, json, os, re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0669'
base=w.parent/'iteration-0658/baseline'
pristine=base/'profile-src'
last=w.parent/'iteration-0663'
where=Path(__file__).resolve().parent
active='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
parent='ac1e34c646884d38b09a506803e1b15213ea0c71'
historical='de7e0f8b1960eb413ae8cfbe9f4e4ffd847c3f49'
proof_src='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
stage=w/'compile-game'
gfields=w/'game-fields'
kit=w/'kit'
def git(*args):return subprocess.check_output(['git',*args])
def value(*args):return git(*args).decode().strip()
def rev(item):return value('rev-parse',item)
def hashbytes(data):return hashlib.sha256(data).hexdigest()
def pin(data):return dict(bytes=len(data),sha256=hashbytes(data))
def seal(path):return pin(path.read_bytes())
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def lf(data):return data.replace(b'\r\n',b'\n')
def read(path):return json.loads(path.read_bytes())
def put(path,data):
    if path.exists():assert path.read_bytes()==data,path
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:f.write(data)
def write(path,record):put(path,(json.dumps(record,indent=2,sort_keys=True)+'\n').encode())
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert value('branch','--show-current')=='optimization/native-game-runtime'
    assert not git('status','--porcelain')
def historic(n,name):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/name).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][name],name
    return json.loads(data)

def scan(folder):return {p.relative_to(folder).as_posix():seal(p) for p in folder.rglob('*') if p.is_file()}
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())

edits=["src/game/gsc_host/g_cod1_actor_observation.inc","src/game/gsc_host/g_cod1_actor_registry.inc"]
additions=["tools/tests/actor_retirement_links_test.c","tools/tests/run_actor_retirement_links_test.py"]
proposal='dcc17d5ce92a5a5c0fa4021db9c4eee4188646ec'
target_tools='d9507c8fd58f6b60dd0bab4bd22b90f9028bf961'
program='5fe8f957e6008ed52c44d6f6485fc1a694a03ae3ad8266f8c3420dbc1231fc89'
observer='4b2f5a91d91c3ca13eb27e560bac6f28fc61b80259fbd011ea96ebed176e472f'
unit='src/game/gsc_host/g_cod1_entity_host.c'
def head():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert value('branch','--show-current')=='optimization/native-game-runtime'
def require(plan):
    assert plan['iteration']==669 and plan['experiment']=='E0671'
    assert plan['parent']==parent and plan['before']==active and plan['before_tools']==tools
    assert plan['src_tree']==proposal and plan['tools_tree']==target_tools
    assert plan['game']['sha256']==program and plan['modules']['qagamex86.dll']['sha256']==observer
    assert sorted(plan['files'])==edits and sorted(plan['added'])==additions
    return {**plan['files'],**plan['added']}

def review(changed=False):
    head()
    if not changed:check_base()
    change=read(w/'CHANGE.json')
    proof=read(w/'D04.json')
    prior=historic(668,'BUILD_INPUTS.json')
    assert prior['src_tree']==change['before']==proof['base']==active
    assert change['parent']==proof['parent']==parent
    assert change['before_tools']==prior['tools_tree']==tools
    assert change['src_tree']==proposal and change['tools_tree']==target_tools
    assert change['previous_game']==prior['game']
    files,added=change['files'],change['added']
    assert sorted(files)==edits and sorted(added)==additions
    assert all(proof['current'][k]==files[k]['result'] for k in files)
    assert seal(w/'D04.patch')==change['patch']
    sources={**files,**added}
    if changed:
        assert not git('diff','--cached','--name-only')
        assert sorted(value('diff',parent,'--name-only').splitlines())==edits
        assert sorted(value('ls-files','--others','--exclude-standard').splitlines())==additions
    for k,m in sources.items():
        dest=root/k
        src=w/m['origin']
        assert m['origin']=='ordinary-src/'+k and not dest.is_symlink() and dest.parent.resolve()==dest.parent
        assert src.resolve(strict=True)==src and seal(src)==m['result']
        assert blob(src.read_bytes())==m['new_blob'] and lf(src.read_bytes())==src.read_bytes()
        if k in files:
            assert rev(parent+':'+k)==m['old_blob'] and pin(git('show',parent+':'+k))==m['canonical_before']
            if not changed:assert seal(dest)==m['input'] and blob(lf(dest.read_bytes()))==m['old_blob']
        else:
            assert not git('ls-tree',parent,'--',k)
            if not changed:assert not dest.exists()
        if changed:assert seal(dest)==m['result'] and blob(dest.read_bytes())==m['new_blob']
    def final(k):
        return root/k if changed or k not in sources else w/sources[k]['origin']
    source={k:seal(final(k)) for k in value('ls-files','--','src').splitlines()}
    assert len(source)==change['source_count']==1870 and aggregate(source)==change['source_sha256']
    kernel=proof['kernel']
    assert kernel==dict(bytes=3655,sha256='7039f28bca4af34b541d6acfec5e12d9573162c5b1474443a5d5791c03ff7ac7')
    for k,v in proof['paired'].items():assert seal(w/'p0-retire'/k)==v
    for p in (final(edits[1]),w/'p0-retire'/edits[1]):
        block=lf(p.read_bytes())
        begin=block.index(b'static int32_t ActorThreatSigned(')
        limit=block.index(b'static void ActorRetireActor(' if p==final(edits[1]) else b'static int ActorMapTreeReserve(',begin)
        assert pin(block[begin:limit])==kernel
        assert block.count(b'ActorThreatRelease(s, other, i, index)')==1
        assert block.count(b'Cod1ActorSuppressionPlane suppressionPlanes[4]')==1
    cases={}
    for mode in ('plain','asan'):
        folder=w/f'ordinary-src/build/m75-{mode}'
        trial=read(folder/'verified.json')
        assert trial['asan']==(mode=='asan') and seal(folder/'verified.json')==change['reviews']['m75-'+mode]
        assert trial['executable']==seal(folder/'retire.exe')['sha256']
        for field in ('inputs','headers'):
            assert all(hashbytes(lf(final(k).read_bytes()))==v for k,v in trial[field].items())
        assert all(seal(folder/k)['sha256']==v for k,v in trial['fragments'].items())
        runs={}
        for job in ('compile','test'):
            req=read(folder/(job+'.json'))
            output=seal(folder/(job+'.log'))
            assert req['exit_code']==0 and output['sha256']==req['output_sha256']
            runs[job]=dict(exit_code=0,output=output)
        data=(folder/'test.log').read_bytes()
        assert hashbytes(data)==trial['output'] and data.count(b'failure=')==4
        assert data.count(b'D04 dependent=512 rejected=4 masks=16 expired=1 preserved_geometry=1')==1
        assert data.count(b'success x86=1 real_free=1 real_commit=1')==1
        cases[mode]=dict(record=trial,runs=runs)
    assert cases['plain']['record']['fragments']==cases['asan']['record']['fragments']
    for k in ('inputs','headers','output'):assert cases['plain']['record'][k]==cases['asan']['record'][k]
    game=read(w/'GAME.json')
    abi=read(w/'ABI.json')
    stage=read(w/'ordinary-inputs.json')
    assert game['src_tree']==proposal and game['tools_tree']==target_tools
    assert game['dll']==seal(w/'ordinary/bin/qagamex86.dll')==abi['inputs']['qagamex86.dll']
    assert game['dll']['sha256']==program and game['machine']=='x86' and game['exports']==['dllEntry','vmMain']
    assert abi['result']==prior['abi'] and abi['exit_code']==0 and not abi['stderr']['bytes']
    assert seal(w/'ABI.out')==abi['stdout'] and seal(w/'ABI.err')==abi['stderr']
    assert len(stage['game'])==1011 and all(seal(final(k))==v for k,v in stage['game'].items())
    assert aggregate(stage['game'])==game['command_inputs']==change['game']
    assert change['consumers']==game['consumers']==[unit]
    assert aggregate(stage['groups'])==change['groups']
    f=stage['groups'][1]
    d=w/'compile-1'
    o=w/'ordinary/obj/game'
    assert scan(d)==f['stage'] and len(f['stage'])==387
    dep=read(o/'dependencies/g_cod1_entity_host.c.json')['Data']
    present={Path(p)for p in [dep['Source']]+dep['Includes']if Path(p).is_relative_to(d)}
    assert present=={d/k for k in f['stage']}
    assert all(Path(p).is_file()for p in dep['Includes'])
    assert all(seal(final(k))==f['stage'][q] for q,k in f['origins'].items())
    for label,record in [('compile-1',game['groups'][0]['compile']),('link',game['link'])]:
        assert read(o/(label+'.receipt.json'))==record and record['exit_code']==0
        for k,item in record['outputs'].items():
            folder=o/'dependencies' if k.endswith('.json') else w/'ordinary/bin' if k.startswith('qagamex86.') else o
            assert seal(folder/k)==item,k
    objects={}
    for k,n in game['reuse_iteration'].items():
        z=w.parent/f'iteration-{n:04d}'/('game/windows-x86/obj/game'if n==301 else 'ordinary/obj/game')
        objects[k]=seal(z/(Path(k).stem+'.obj'))
    assert objects==read(w/'REUSE.json') and len(objects)==59
    objects[unit]=seal(o/'g_cod1_entity_host.obj')
    assert aggregate(objects)==game['link']['inputs']['data']['objects']
    assert game['toolchain']==prior['toolchain']
    assert sum(game['warnings'].values())==2077 and game['warning_sites_subset_of_prior_group']
    print('M75 normal and ASan',len(cases),'src',len(source),'inputs',len(stage['game']),'objects',len(objects))
    paired=read(w/'GAME_LINKED.json')
    direct=read(w/'DIRECT_ENTRY.json')
    route=read(w/'candidate/ENTRY.json')
    request=read(w/'candidate/PAIR.json')
    trial=root/'build/native-campaign-runtime'/request['trial']
    assert request['parent']==paired['parent']==parent
    assert route['subject']==paired['result'] and route['subject']['sha256']==observer
    assert route['inputs']==request['artifacts'] and route['src']==request['candidate']
    assert route['artifacts']['console.log']==seal(trial/'profile/main/console.log')
    assert route['artifacts']['report.json']==seal(trial/'report.json')
    assert route['whole_training'] and route['clean_handover'] and route['training']['done']==11
    assert route['pathfinder_gsc'] and route['training']['last_seq']==route['posted']==1265
    assert route['guard']['matched_prefix']==0 and route['guard']['completions']==20
    assert route['voice_delivery']['six_stage_delivery_accepted'] is False
    assert not route['voice_delivery']['A74']['passed'] and not route['voice_delivery']['A86']['passed']
    assert route['pathfinder']['snapshots']==384==direct['snapshots']
    assert route['pathfinder']['natural_transition'] and not direct['natural_transition']
    assert not route['pathfinder']['complete_mission'] and not route['pathfinder']['after_landing_input']
    assert route['process']['exit_code']==0 and route['process']['owned_child_reaped']
    for k,path in request['files'].items():assert seal(root/path)==seal(trial/'runtime'/k)==route['inputs'][k]
    record=dict(experiment='E0671',iteration=669,parent=parent,before=active,before_tools=tools,
        src_tree=proposal,tools_tree=target_tools,files=files,added=added,source_count=len(source),source_sha256=aggregate(source),
        kernel=kernel,game=game['dll'],toolchain=game['toolchain'],normalized=game['normalized'],objects=aggregate(objects),
        consumers=game['consumers'],reused=game['reused_count'],game_inputs=game['command_inputs'],flags=prior['flags'],game_owner=669,
        abi=abi['result'],original_manifest=prior['original_manifest'],physical_game_trial=False,
        source_acceptance='D04 retirement only. M75 uses the real free commit. No production input or map change.',
        modules=route['inputs'],trial=request['trial'],trial_owner=669,trial_profile='isolated GAME 85 / CGAME 61, observer on Training and Pathfinder',
        trial_sources=route['src'],console=route['artifacts']['console.log'],whole_training=route['whole_training'],
        transition=route['training']['last'],course=route['route']['course_complete'],clean_handover=route['clean_handover'],
        brief_replayed=route['guard']['matched_prefix'],brief_completions=route['guard']['completions'],
        pathfinder_gsc=route['pathfinder_gsc'],published_pair_has_pathfinder=False,landing=route['pathfinder']['player'],
        save_refusals=dict(training_prefix=route['save_refusals'],pathfinder=route['pathfinder']['save_refusals']),
        gameplay_performance_accepted=False,performance_accepted=False,gameplay_accepted=False,matched_work=False,
        animation_equivalence=False,six_stage_voice_accepted=False,release_timer_accepted=True,
        tests=aggregate(cases),reference=proof['reference'],specialist=proof['M75'])
    assert len(require(record))==4
    return record,cases
if __name__=='__main__':
    plan,cases=review()
    write(w/'M75.json',cases)
    write(w/'INTEGRATION.json',plan)
    print('admission',plan['src_tree'],plan['tools_tree'],plan['trial_profile'])
