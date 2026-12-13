from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0434').resolve()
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
assert len(source['changed'])==11 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='1fbab070158fbffe8cf5c22135062677e996486000c7f92055705677cb40afc0'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0436','parent':'038259e213f3f843875d1dadba412bc64d670de5','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['game','botlib','renderer','splines','wolf']:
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
    other=json.loads((folder/'bridge.json').read_text(encoding="utf-8-sig"))['Data']
    assert b'warning' not in (folder/'bridge.log').read_bytes()
    inputs={}
    for path in [deps['Source']]+deps['Includes']+[other['Source']]+other['Includes']:
        p=Path(path).resolve()
        if p.is_relative_to(s):
            name=p.relative_to(s).as_posix().lower()
            assert pin(p.read_bytes())==files[name]
            inputs['candidate/'+name]=files[name]
        elif p.is_relative_to(w):
            assert p.name in ['rig.c','query.inc','game_body.inc','bridge.c','dispatch.inc']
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
assert counts['tag_pairs']==counts['copied_rows']==433 and counts['late_refusals']==9
prior=json.loads((d/'iteration-0433/BUILD_INPUTS.json').read_bytes())
engine['abi']=[83,59]
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    engine['inputs'][k]=pin((s/k).read_bytes())
for k in ('../iteration-0386/build_proposal_engine.py','../iteration-0386/location_abi_probe.c','check_abi83.c'):
    engine['inputs'][k]=pin((w/k).read_bytes())
engine['inputs']['build_proposal_game.py']=pin((d/'iteration-0101/build_proposal_game.py').read_bytes())
engine['reference']=prior['reference']
engine['resources']=prior['resources']
engine['fixtures_lf']=dict(prior['fixtures_lf'])
for filename in ('joined.json','separated.json','read.inc'):
    key='iteration-0433/'+filename
    engine['fixtures_lf'][key]=pin((d/key).read_bytes().replace(b'\r\n',b'\n'))
engine['artifacts']['game']=pin((w/'game-final/bin/qagamex86.dll').read_bytes())
engine['artifacts']['cgame']=pin((w.parent/'iteration-0335/weapon-observer-cgame/bin/cgamex86.dll').read_bytes())
assert b'GAME=83 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=83' in (w/'ABI_CHECKED.txt').read_bytes()
j=w/'joint'
prev=w.parent/'iteration-0417'
import re
def compare(name):
    folder=j/('paired-'+name)
    rows=(j/('paired-'+name+'.txt')).read_text().splitlines()
    baseline=(prev/('paired-'+name+'.txt')).read_text().splitlines()
    assert len(rows)==len(baseline)+1==161 and rows[-1]=='tag before=16 after=18'
    delta=[]
    for a,b in zip(baseline,rows):
        if a==b:continue
        assert a.startswith('physical=') and a.split(' alloc=')[0]==b.split(' alloc=')[0]
        x,y=[list(map(int,re.findall(r'(?:alloc|free)=(\d+)',r))) for r in (a,b)]
        assert x[0]==x[1] and y[0]==y[1]
        delta.append(y[0]-x[0])
    assert len(delta)==16 and [b-a for a,b in zip([0]+delta,delta)]==[3,2,2,3,3,3,3,2]*2
    assert (x[0],y[0])==(192,234)
    tapes={}
    for path in folder.glob('trajectory*.bin'):
        assert path.read_bytes()==(prev/folder.name/path.name).read_bytes()
        tapes[path.name]=pin(path.read_bytes())
    assert len(tapes)==4
    local={}
    deps=list((folder/'deps').glob('*.json'))
    assert len(deps)==6
    for p in deps:
        data=json.loads(p.read_bytes())['Data']
        for k in [data['Source']]+data['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w):
                local[entry.relative_to(w).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    assert all(any(k.endswith('/'+x) for k in local) for x in ('gsc_fixture.c','gsc_session.c','g_syscalls.c','g_cod1_entity_playback.inc','extracted.inc','sv_cod1_play_api.inc','dispatch.inc'))
    log=(folder/'compile.log').read_bytes()
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    return dict(binary=pin((folder/'test.exe').read_bytes()),count=len(local),inputs=aggregate(local),baseline=pin((prev/('paired-'+name+'.txt')).read_bytes()),log=pin((j/('paired-'+name+'.txt')).read_bytes()),tapes=tapes,warnings=log.count(b'warning C'))
joint={key:compare(key) for key in ('plain','asan')}
assert joint['plain']['inputs']==joint['asan']['inputs'] and joint['plain']['log']==joint['asan']['log']
joint['vfs']={p.relative_to(j).as_posix():pin(p.read_bytes()) for p in [j/'first.atr',j/'second.atr',*(j/'vfs').rglob('*')] if p.is_file()}
joint['observed']=dict(cases=16,tree_tag_and_pose=16,start_tag=18,shared_baseline_lines=144,zone_baseline=192,zone_candidate=234)
engine['joint']=joint
print('two VMs',joint['plain']['count'],joint['plain']['warnings'],joint['asan']['warnings'])
write(w/'BUILD_INPUTS.json',engine)
e=Path(__file__).parent.resolve()
if e!=w:
    for name in ['joint.py','joint.cmd','BUILD_INPUTS.json','rig-plain.json','rig.c','select_body.py','prepare.py','server.inc','api.inc','owner.inc','game.inc','bridge.c','rig.cmd','measure.py','engine.cmd','game.cmd','check_abi83.c','ABI_PAIR.txt','ABI_CHECKED.txt','check.py']:
        assert (w/name).read_bytes().replace(b'\r\n',b'\n')==(e/name).read_bytes().replace(b'\r\n',b'\n'),name
    import runpy
    runpy.run_path(str(e/'joint.py'),run_name='verify')
    runpy.run_path(str(e/'prepare.py'),run_name='verify')
print('PASS',len(inputs),engine['artifacts']['engine'],counts)
