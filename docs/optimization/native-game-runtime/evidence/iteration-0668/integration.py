from pathlib import Path
import json, hashlib, subprocess, re, sys, os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0668'
where=Path(__file__).resolve().parent
parent='de7e0f8b1960eb413ae8cfbe9f4e4ffd847c3f49'
active='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
proposal='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
old='68afe4878cfd6a3533fe6a4725dbdac09ba9ed0a'
prev='9ac023f63f760d4de3f3733bccf8baa3caafea53'
lab=w/'lab'
worker=lab/'build/worker'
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
prior=historic(667,'BUILD_INPUTS.json')
source=historic(666,'BUILD_INPUTS.json')
assert active==rev(parent+':src')==rev(prev+':src')==source['src_tree']==prior['src_tree']
assert tools==rev(parent+':tools')==source['tools_tree']==prior['tools_tree']
assert proposal==prior['proposed_src']==source['proposed_src']
assert prior['game']==source['game'] and not prior['integrated'] and not prior['gameplay_accepted']
assert prior['whole_training'] and not prior['matched_work'] and not prior['animation_equivalence']

def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
paths=["src/game/gsc_host/g_cod1_actor_named_notify.inc","src/game/gsc_host/g_cod1_actor_scripted_record.inc"]
anchors=["src/game/gsc_host/g_cod1_actor_generic_host.inc","src/game/gsc_host/g_cod1_actor_current_root.inc","src/qcommon/cod1_actor_prepared_order14.h","src/qcommon/cod1_actor_source_order14.h","src/qcommon/cod1_actor_generic_tree14.h","src/qcommon/cod1_actor_active_paths37.h","src/qcommon/cod1_actor_tree_clock14.h","src/game/gsc_host/g_cod1_actor_notify_names.inc","src/game/gsc_host/g_cod1_actor_xanim.inc"]
built=w.parent/'iteration-0666'
played=w.parent/'iteration-0667'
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



change,game,abi,reuse,oldtest=[historic(666,f+'.json')for f in ('CHANGE','GAME','ABI','REUSE','COMPONENT')]
pair,entry,compare=[historic(667,f+'.json')for f in ('candidate/PAIR','candidate/ENTRY','COMPARISON')]
unit='src/game/gsc_host/g_cod1_entity_host.c'
def review():
    assert tree_for('src',change['files'])==game['src_tree']==change['src_tree']==proposal!=active
    assert change['before']==active and change['before_tools']==change['tools_tree']==tools
    assert sorted(change['files'])==source['files']==paths and change['source_count']==1870
    assert change['previous_game']==prior['control']!=game['dll']
    assert change['game']==game['command_inputs']==source['game_inputs']
    assert change['consumers']==game['consumers']==[unit]and unit not in reuse
    assert game['reused']==aggregate(reuse) and game['reused_count']==len(reuse)==59
    assert game['toolchain']==prior['toolchain']==source['toolchain']
    assert game['normalized']==source['normalized']
    for k,j in change['files'].items():assert rev(parent+':'+k)==j['old_blob'] and j['origin']=='ordinary-src/'+k
    g,=game['groups']
    assert list(g['units'])==[unit] and g['units'][unit]['files']==g['files']==387
    assert g['compile']['exit_code']==game['link']['exit_code']==0
    assert g['warnings']==2077 and game['warning_sites_subset_of_prior_group'] and not g['changed_files_reporting']
    objects=dict(reuse)
    objects[unit]=g['compile']['outputs']['g_cod1_entity_host.obj']
    assert aggregate(objects)==game['link']['inputs']['data']['objects']
    assert game['link']['outputs']['qagamex86.dll']==abi['inputs']['qagamex86.dll']==game['dll']==prior['game']
    assert abi['exit_code']==0 and abi['stderr']==pin(b'')
    assert abi['result']==prior['abi']==source['abi']==pair['observer_abi']['result'] and not pair['observer_abi']['status']
    assert abi['result']=='PASS module_load_exports GAME_ABI=77 CGAME_ABI=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0 no_GAME_init no_audio_device'
    assert oldtest['X87']['total']==420 and oldtest['X93']['pre_set_equal'] and oldtest['X93']['lost_lease_commit']==0
    assert entry['subject']==game['dll']==pair['artifacts']['qagamex86.dll']==entry['inputs']['qagamex86.dll']
    assert pair['artifacts']==prior['modules']==entry['inputs']
    assert pair['trial']==prior['trial']=='e0669-clear' and pair['candidate']==entry['src']==proposal
    assert pair['production_src_tree']==active and pair['parent']==prev
    assert not entry['failure'] and not entry['process']['terminated']
    assert entry['process']['exit_code']==0 and entry['process']['owned_child_reaped']
    assert all(entry['checks'].values()) and entry['sv_fps']==20
    assert entry['whole_training'] and entry['clean_handover'] and entry['range_passed']
    assert entry['posted']==sum(entry['consumed'].values())==entry['training']['last_seq']==1329
    assert entry['training']['done']==11 and entry['replay']['count']==0
    assert entry['voice_delivery']['briefing']==20 and not entry['pathfinder_gsc']
    assert not prior['performance_accepted'] and not prior['strict_charge_accepted']
    assert entry['artifacts']['console.log']==prior['console']
    assert source['proposed_source_sha256']==change['source_sha256']==prior['proposed_source_sha256']
    assert change['source_sha256']['sha256']=='eecb2ae1f1249d16be9d57521af7bb1547fb05c5c9b1b6cbff1b3eeb0d039d41'
    texts={k:git('show',parent+':'+k)for k in anchors}
    levels=texts[anchors[0]].decode()
    retire=levels.index('C1AGO14_Retire(&cod1GenericSourceOrder)')
    clear=levels.index('memset(cod1GenericDefinitions,0,sizeof(cod1GenericDefinitions))')
    prep=levels.index('C1AGO14_Prepare(&cod1GenericSourceOrder,d,C1GA_COUNT,epoch,receipt)')
    store=levels.index('memcpy(cod1GenericDefinitions,d,C1GA_COUNT*sizeof(*d))')
    publish=levels.index('cod1GenericEpoch=epoch;cod1GenericReceipt=receipt;ok=1;')
    assert retire<clear<prep<store<publish and 'trap_' not in levels[prep:store]
    assert b'C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,cod1GenericEpoch,cod1GenericReceipt)' in texts[anchors[1]]
    assert b'C1AGO14_Retire(p);' in texts[anchors[2]]
    result=read(where/'RESULTS.json')
    assert result['lifetime']==dict(comparisons=12,prepared=6,fallback=6,identical_masks=31,removal_calls_per_implementation=8917)
    assert result['implicit']['per_implementation']['delivered']==34 and result['authored']['per_implementation']['delivered']==38
    return dict(parent=parent,before=active,src_tree=proposal,tools_tree=tools,source_sha256=change['source_sha256'],
                files=change['files'],game=game['dll'],toolchain=game['toolchain'],game_inputs=game['command_inputs'],
                objects=aggregate(objects),consumers=[unit],reused=59,flags=source['flags'],abi=abi['result'],
                contracts={k:pin(v)for k,v in texts.items()},modules=prior['modules'],trial=prior['trial'],
                console=prior['console'],events=pin(lf((where/'RESULTS.json').read_bytes())),whole_training=True,
                clean_handover=True,matched_work=False,performance_accepted=False,animation_equivalence=False,
                pathfinder_gsc=False,gameplay_accepted=False,strict_charge_accepted=False,gameplay_performance_accepted=False)

def verify_local(after):
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert value('branch','--show-current')=='optimization/native-game-runtime'
    current={k:seal(root/k)for k in git('ls-files','--','src').decode().splitlines()}
    assert len(current)==change['source_count']==1870
    assert aggregate(current)==(change['source_sha256']if after else source['source_sha256'])
    for k,item in change['files'].items():
        candidate=built/item['origin']
        assert seal(candidate)==item['result'] and blob(lf(candidate.read_bytes()))==item['new_blob']
        assert current[k]==item['result'if after else 'input']
        current[k]=seal(candidate)
    assert aggregate(current)==change['source_sha256']
    for k,v in review()['contracts'].items():assert pin(lf((root/k).read_bytes()))==v
    c=read(built/'ordinary-inputs.json')
    assert aggregate(c['game'])==game['command_inputs'] and len(c['game'])==1011
    assert aggregate(c['groups'])==change['groups']
    for k,h in c['game'].items():assert (current[k]if k in current else seal(root/k))==h,k
    f=c['groups'][1]
    assert len(f['stage'])==387 and f['sources']==[unit]
    d=built/'compile-1'
    for k,item in f['stage'].items():assert seal(d/k)==item==c['game'][f['origins'][k]],k
    held=read(w.parent/'iteration-0659/retained.json')
    assert [k for k,v in held['dependencies'].items()if set(paths).intersection(v['inputs'].values())]==[unit]
    assert held['dependencies'][unit]['inputs']==f['origins']
    assert all(seal(Path(k))==v for k,v in held['external'].items())
    o=built/'ordinary/obj/game'
    group=game['groups'][0]
    assert aggregate(f['stage'])==group['compile']['inputs']['data']['source']
    for label,record in [('compile-1',group['compile']),('link',game['link'])]:
        assert read(o/(label+'.receipt.json'))==record
        for k,item in record['outputs'].items():
            folder=o/'dependencies' if k.endswith('.json') else built/'ordinary/bin' if k.startswith('qagamex86.') else o
            assert seal(folder/k)==item,k
    deps=read(o/'dependencies/g_cod1_entity_host.c.json')['Data']
    present={Path(k)for k in [deps['Source']]+deps['Includes']if Path(k).is_relative_to(d)}
    assert present=={d/k for k in f['stage']}
    assert all(Path(p).is_file()for p in deps['Includes'])

    obs={}
    for k,n in game['reuse_iteration'].items():
        z=w.parent/f'iteration-{n:04d}'/('game/windows-x86/obj/game'if n==301 else 'ordinary/obj/game')
        obs[k]=seal(z/(Path(k).stem+'.obj'))
    assert obs==reuse
    obs[unit]=seal(o/'g_cod1_entity_host.obj')
    assert aggregate(obs)==game['link']['inputs']['data']['objects']
    assert seal(built/'ABI.out')==abi['stdout'] and seal(built/'ABI.err')==abi['stderr']
    runtime=root/'build/native-campaign-runtime'/pair['trial']
    for k,path in pair['files'].items():
        assert seal(root/path)==seal(runtime/'runtime'/k)==pair['artifacts'][k]
    assert seal(runtime/'profile/main/console.log')==prior['console']
    assert seal(runtime/'report.json')==entry['artifacts']['report.json']
    print('physical src',len(current),'GAME',len(c['game']),'changed consumer',len(present),'linked objects',len(obs),'modules',len(pair['files']))
if __name__=='__main__':
    check_base()
    plan=review()
    verify_local(False)
    write(where/'INTEGRATION.json',plan)
    print('eligible',proposal,'trial',plan['trial'],'only two files and private constructor')
