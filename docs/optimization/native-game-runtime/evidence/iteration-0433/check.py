from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0433').resolve()
s=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
files={p.relative_to(s).as_posix().lower():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1912
assert aggregate({p.relative_to(s).as_posix():files[p.relative_to(s).as_posix().lower()] for p in (s/'src').rglob('*') if p.is_file()})==source['source_hash_set']
assert len(source['changed'])==1 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='51f82f3490f07feb33e2ea688478772bcc875eb3e7e0aca3c35f4894f37e4ee3'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0435','parent':'ddae5c675b014187e8b4bf82dad0069622183fcd','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['botlib','renderer','splines','wolf']:
    dest=w/('game-final' if name=='game' else 'engine-paired')
    obj=dest/'obj'/name
    root=dest/'obj/inputs'
    seen={}
    groups={}
    for i,group in enumerate(targets[name]['compile']):
        for a in group['sources']:
            assert a.lower() not in groups
            groups[a.lower()]=(i,group.get('headers'))
    for p in (obj/'dependencies').glob('*.json'):
        data=json.loads(p.read_bytes())['Data']
        key=Path(data['Source']).relative_to(root).as_posix().lower()
        i,h=groups.pop(key)
        headers={k.lower():v for k,v in sets.get(h,{}).items()}
        for entry in [data['Source'],*data['Includes']]:
            path=Path(entry)
            if not path.is_relative_to(root):continue
            local=path.relative_to(root).as_posix().lower()
            actual=headers.get(local,local)
            if actual not in seen:
                digest=pin((s/actual).read_bytes())
                if all(local not in {x.lower() for x in hset.keys()} for hset in sets.values()):
                    assert pin(path.read_bytes())==digest
                seen[actual]=digest
            if actual in source['changed']:
                assert seen[actual]==source['changed'][actual]
                used.add(actual)
    assert not groups,groups
    log=b'\n'.join(p.read_bytes() for p in sorted(obj.glob('*.log')))
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    r['targets'][name]={'tu':len(list((obj/'dependencies').glob('*.json'))),'local_inputs':len(seen),
                        'revision_aware_inputs':aggregate(seen),'warnings':log.count(b'warning C')}
    write(w/(name+'-inputs.json'),seen)
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert used==set(source['changed']),set(source['changed'])-used
r['artifacts']['engine']=pin((w/'engine-paired/bin/WolfSP.exe').read_bytes())
engine=r

records={}
for mode in ('plain','asan'):
    folder=w/('rig-'+mode)
    log=(folder/'compile.log').read_bytes()
    assert log.count(b'warning')==1 and b'cod1_actor_clock_ranges46.h(22): warning C4090' in log and b'error' not in log
    deps=json.loads((folder/'deps.json').read_text(encoding="utf-8-sig"))['Data']
    inputs={}
    for path in [deps['Source']]+deps['Includes']:
        p=Path(path).resolve()
        if p.is_relative_to(s):
            name=p.relative_to(s).as_posix().lower()
            assert pin(p.read_bytes())==files[name]
            inputs['candidate/'+name]=files[name]
        elif p.is_relative_to(w):
            assert p.name in ['rig.c','query.inc']
            inputs[p.name]=pin(p.read_bytes())
        else:
            assert 'microsoft visual studio' in p.as_posix().lower() or 'windows kits' in p.as_posix().lower(),p
    assert 'rig.c' in inputs and 'query.inc' in inputs and 'candidate/src/qcommon/cod1_actor_dobj_pose14.h' in inputs
    records[mode]=dict(prior_C4090=1,inputs=aggregate(inputs),count=len(inputs),binary=pin((folder/'rig.exe').read_bytes()),result=pin((w/('rig-'+mode+'.json')).read_bytes()))
    write(w/('deps-'+mode+'.json'),inputs)
assert records['plain']['inputs']==records['asan']['inputs']
assert records['plain']['result']==records['asan']['result']
bodies=json.loads((w/'bodies.json').read_bytes())
for name,item in bodies.items():assert item==files['src/'+name]
r=json.loads((w/'rig-plain.json').read_bytes())
assert all('candidate/src/server/'+inc in inputs for inc in ('sv_cod1_script_playback.inc','sv_cod1_play_api.inc'))
engine['components']=records
engine['inputs']=dict(inputs)
engine['bodies']=bodies
d=Path('docs/optimization/native-game-runtime/evidence')
previous=json.loads((d/'iteration-0431/rig-plain.json').read_bytes())
counts=r.pop('counts')
assert r==previous and list(counts[k] for k in ('clip_reads','model_reads','parts_reads','fresh_comparisons','repeated_reads'))==[4,7,7,408,410]
engine['counts']=counts
assert counts['rig_bytes']==25544 and counts['pose_bytes']==24496
assert counts['prior_resource_bytes']+48*16==counts['rig_bytes']
assert counts['selection_reads']==17 and counts['selection_cold']==8
prior=json.loads((d/'iteration-0432/BUILD_INPUTS.json').read_bytes())
engine['reused_abi']={'source':'E0434','pair':prior['abi'],'reason':'Only private sv_cod1_play_api.inc changed'}
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    engine['inputs'][k]=pin((s/k).read_bytes())
engine['inputs']['../iteration-0386/build_proposal_engine.py']=pin((w.parent/'iteration-0386/build_proposal_engine.py').read_bytes())
engine['reference']=prior['reference']
engine['resources']=prior['resources']
engine['fixtures_lf']=dict(prior['fixtures_lf'])
for it,name in [(413,'original.py'),(407,'original.py'),(404,'exchange.py'),(402,'audit.py'),(430,'original.py'),(432,'rows.inc'),(356,'verify_retail_dobj_pose_owner.py')]:
    key='iteration-%04d/'%it+name
    engine['fixtures_lf'][key]=pin((d/key).read_bytes().replace(b'\r\n',b'\n'))
pairs=[]
for label,n in [('joined',8),('separated',9)]:
    sample=json.loads((w/(label+'.json')).read_bytes())
    assert sample['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577' and sample['engine']=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
    assert sample['unique_rows']==1 and sample['allocations']==4 and len(sample['reads'])==n
    pairs.extend(sample['reads'])
assert sum(k['compose'] for k in pairs)==8 and sum(k['tree_visits'] for k in pairs)==4
assert all(k['stamp']==12 and k['mask']==5 for k in pairs)
trials=json.loads((w/'links.json').read_bytes())
assert len(trials)==12 and sum(x['success'] for x in trials)==8
assert sum(x['pose_ready'] for x in trials)==3
assert sum(x['calls'].count(132) for x in trials)==4
engine['original']={'reads':len(pairs),'cold':8,'warm':9,'tree_visits':4,'link_trials':12,'link_pose_reads':4}
write(w/'BUILD_INPUTS.json',engine)
e=Path(__file__).parent.resolve()
if e!=w:
    for name in ['BUILD_INPUTS.json','rig-plain.json','rig.c','select_body.py','prepare.py','read.inc','rig.cmd','measure.py','engine.cmd','original.py','joined.json','separated.json','link.py','links.json','check.py']:
        assert (w/name).read_bytes().replace(b'\r\n',b'\n')==(e/name).read_bytes().replace(b'\r\n',b'\n'),name
    import runpy
    runpy.run_path(str(e/'prepare.py'),run_name='verify')
print('PASS',len(inputs),engine['artifacts']['engine'],counts)
