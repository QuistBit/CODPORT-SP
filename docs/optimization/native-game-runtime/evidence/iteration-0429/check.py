from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0429').resolve()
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
assert len(source['changed'])==4 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='7d5b51400ad33eb4f3d46acd6e8586486573faf4e48969489a3c5cb8cb8e00aa'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0431','parent':'e6165e658827d38af236092d7e448a287fc93877','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['game']:
    dest=w/'game-final'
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
for name in ['prepare.py','extract.py','make_frame.py']:
    path=Path(__file__).resolve().parent/name
    exec(path.read_text(encoding="utf-8-sig"),{'__file__':str(path.resolve()),'__name__':'verify'})
assert (w/'ABI_CHECKED.txt').read_text().strip()=='PASS configured GAME ABI=82 paired location request=64 result=112 point=28 calls=0'
assert (w/'ABI_PAIR.txt').read_text().strip()=='GAME=82 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0'
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['final.cmd','../iteration-0386/location_abi_probe.c','../iteration-0417/check_abi82.c','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
engine='engine-paired/bin/WolfSP.exe'
ref=json.loads((w.parent/'iteration-0417/BUILD_INPUTS.json').read_bytes())['artifacts']
r['artifacts'][engine]=pin((w.parent/'iteration-0417'/engine).read_bytes())
assert r['artifacts'][engine]==ref[engine]
for path in ['game-final/bin/qagamex86.dll','../iteration-0335/weapon-observer-cgame/bin/cgamex86.dll','../iteration-0417/check_abi82.exe','abi.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(r['artifacts']['game-final/bin/qagamex86.dll'])
d=Path("docs/optimization/native-game-runtime/evidence/iteration-0428")
original=json.loads((d/'PLACEMENT.json').read_bytes())
prior=json.loads((d/'COMPARISON.json').read_bytes())
life=json.loads((w/'LIFETIME.json').read_bytes())
assert life['game']==original['game']==prior['original_sha256']
assert life['unicorn']==original['unicorn']
for name in ['frame.cmd','frame.c','support.inc','lifetime.inc','frame.inc','frame-plain.txt','frame-asan.txt']:
    r['inputs'][name]=pin((w/name).read_bytes())
assert (w/'frame-plain.txt').read_bytes()==(w/'frame-asan.txt').read_bytes()
for suffix in ['plain','asan']:
    name='frame-'+suffix
    dest=w/name
    data=json.loads((dest/'deps.json').read_bytes())['Data']
    log=(dest/'compile.log').read_bytes()
    assert b'error C' not in log and b'warning C' not in log
    seen={}
    for entry in [data['Source'],*data['Includes']]:
        path=Path(entry)
        if path.is_relative_to(w):
            seen[path.relative_to(w).as_posix().lower()]=pin(path.read_bytes())
    for item in ['frame.c','frame.inc','lifetime.inc','support.inc','candidate-src/src/game/gsc_host/g_cod1_entity_links.inc','candidate-src/src/game/g_cod1_entity_host.h']:
        assert item in seen,item
    for item in source['changed']:
        if 'candidate-src/'+item in seen:assert seen['candidate-src/'+item]==source['changed'][item]
    write(w/(name+'-inputs.json'),seen)
    r['components'][name]=dict(tu=1,warnings=0,local_inputs=len(seen),inputs=aggregate(seen))
    r['artifacts'][name]=pin((dest/'frame.exe').read_bytes())
assert r['components']['frame-plain']==r['components']['frame-asan']
results={};outcomes={};invalid=[]
for line in (w/'frame-plain.txt').read_text().splitlines():
    fields=line.split()
    if fields[0]=='life':
        k,partial,paused=map(int,fields[1:4])
        key=['remove','replace','self','sibling','late'][k]+('_sliced' if partial else '_whole')
        observed=[list(map(int,f.split(':'))) for f in fields[4:]]
        assert key not in outcomes and paused==partial
        assert observed==[v[:3] for v in life['cases'][key]['callbacks']]
        outcomes[key]=len(observed)
    elif fields[0]=='fence':
        assert fields[2]=='refused'
        invalid.append(int(fields[1]))
    else:
        mode,partial,paused,*rest=map(int,fields)
        key=['higher','lower','chain'][mode]+('_sliced' if partial else '_whole')
        target=original['cases'][key]
        assert rest[:6]==[v[1] for v in target['callbacks']] and paused==partial*2
        assert rest[6:]==[n for _,slot,x in target['published'] for n in (slot,x)]
        assert key not in results
        results[key]=dict(callbacks=6,publications=4,previous_mismatches=prior['measurements'][key]['different'],new_mismatches=0)
assert len(results)==6 and len(outcomes)==10 and invalid==[5,6,7]
r['results']=dict(placement=results,lifetime=outcomes,rejected_changes=['time','epoch','frame'],game_reference=life['game'])
print('PASS',r['components']['frame-plain'],len(results),len(outcomes),len(invalid))
assert (w/'track-plain.json').read_bytes()==(w/'track-asan.json').read_bytes()
for suffix in ['plain','asan']:
    name='track-'+suffix
    dest=w/name
    data=json.loads((dest/'deps.json').read_bytes())['Data']
    log=(dest/'compile.log').read_bytes()
    assert b'error C' not in log and b'warning C' not in log
    seen={}
    for entry in [data['Source'],*data['Includes']]:
        path=Path(entry)
        if path.is_relative_to(w):seen[path.relative_to(w).as_posix().lower()]=pin(path.read_bytes())
    for item in ['track.c','candidate-src/src/qcommon/cod1_actor_bone14.h','candidate-src/src/qcommon/cod1_actor_root14.h']:
        assert item in seen,item
    write(w/(name+'-inputs.json'),seen)
    r['components'][name]=dict(tu=1,warnings=0,local_inputs=len(seen),inputs=aggregate(seen))
    r['artifacts'][name]=pin((dest/'track.exe').read_bytes())
assert r['components']['track-plain']==r['components']['track-asan']
for path in ['track.c','track.cmd','track-plain.json','track-asan.json']:
    r['inputs'][path]=pin((w/path).read_bytes())
for name in ['server/sv_cod1_dobj.inc','server/sv_cod1_play_api.inc','server/sv_cod1_dobj_query.inc','server/sv_cod1_dobj_pose.inc','server/sv_cod1_dobj_pool.h','game/gsc_host/g_cod1_script_model_thread.inc','game/cod1_dobj.h','qcommon/cod1_actor_bone14.h','qcommon/cod1_actor_root14.h']:
    r['inputs']['src/'+name]=files['src/'+name]
counts=json.loads((w/'track-plain.json').read_bytes())['counts']
assert counts['player_landing_roll']==dict(intervals=200,bones=30,found=1,rotation_keys=1,translation_keys=122,changed_rotation=0,changed_translation=126)
assert counts['parachute_landing_roll']['changed_translation']==457 and not counts['parachute_landing_firm']['found']
print('track',r['components']['track-plain'])
write(w/'BUILD_INPUTS.json',r)
