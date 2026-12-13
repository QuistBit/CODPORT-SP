from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0445').resolve()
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
assert len(source['changed'])==2 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='9614f8435c7f262303b7d44cf84931e99cfb6a40fcf52e60e47eecc97c40b7c6'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0447','parent':'a4bab1ebecef63f5610267ff782a8f2719d448a2','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for k,digest in source['revision_headers'].items():
    assert pin((s/k).read_bytes())==digest==files['src/game/q_shared.h']
for name in ('game','cgame'):
    dest=w/'pair'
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
            if local=='src/game/q_shared.h':assert (s/actual).read_bytes()==(s/local).read_bytes()
            if actual not in seen:
                digest=pin((s/actual).read_bytes())
                if all(local not in {x.lower() for x in hset.keys()} for hset in sets.values()):
                    assert pin(path.read_bytes())==digest
                seen[actual]=digest
            if actual in source['changed']:
                assert seen[actual]==source['changed'][actual]
                used.add(actual)
    assert not groups,groups
    assert 'src/game/bg_cod1_stance_move.h' in seen
    log=b'\n'.join(p.read_bytes() for p in sorted(obj.glob('*.log')))
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    r['targets'][name]={'tu':len(list((obj/'dependencies').glob('*.json'))),'local_inputs':len(seen),
                        'revision_aware_inputs':aggregate(seen),'warnings':log.count(b'warning C')}
    write(w/(name+'-inputs.json'),seen)
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert used==set(source['changed']),set(source['changed'])-used
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[84,60]
base=w.parent/'iteration-0443'
p=json.loads((d/'iteration-0443/BUILD_INPUTS.json').read_bytes())
r['artifacts']['qagamex86.dll']=pin((w/'pair/bin/qagamex86.dll').read_bytes())
r['artifacts']['cgamex86.dll']=pin((w/'pair/bin/cgamex86.dll').read_bytes())
assert r['artifacts']['cgamex86.dll']!=p['artifacts']['cgamex86.dll']
assert source['revision_headers']==p['source']['revision_headers']
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
for k in ('../iteration-0443/abi.exe','../iteration-0443/pair.exe','msg.inc'):
    r['inputs'][k]=pin((w/k).read_bytes())
    assert r['inputs'][k]==p['inputs'][Path(k).name]
assert b'GAME=84 CGAME=60 player=1560 usercmd=40 bad_sizes=6 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=84' in (w/'ABI_GAME.txt').read_bytes()
import runpy
for helper in ('prepare','extract','joint'):
    runpy.run_path(str(Path(__file__).parent/(helper+'.py')),run_name='verify')
j=w/'joint'
prev=w.parent/'iteration-0443/joint'
def compare(name):
    folder=j/('paired-'+name)
    rows=(j/('paired-'+name+'.txt')).read_text().splitlines()
    baseline=(prev/('paired-'+name+'.txt')).read_text().splitlines()
    assert len(rows)==len(baseline)==164 and rows[-1]=='tag before=16 after=18'
    assert rows[-2]=='player spawn=16 committed=8 dead=2 noclip=2 rejected=6 detached=16 preCopy=12'
    assert rows==baseline
    if name=='plain' and (folder/'increment.log').exists():assert (folder/'increment.log').read_text().strip()=='host.c'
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
    assert all(any(k.endswith('/'+x) for k in local) for x in ('gsc_fixture.c','gsc_session.c','g_syscalls.c','g_cod1_entity_playback.inc','extracted.inc','frame.inc','g_cod1_entity_links.inc','bg_cod1_entity_link_math.h','sv_cod1_play_api.inc','dispatch.inc','probe.inc','bank.inc','cod1_actor_sample_bones14.h','g_cod1_player_lifetime.inc','player.inc','endframe.inc','dimensions.inc'))
    assert not any(key.endswith('/bg_cod1_stance_move.h') for key in local)
    log=(folder/'compile.log').read_bytes()
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    return dict(binary=pin((folder/'test.exe').read_bytes()),count=len(local),inputs=aggregate(local),baseline=pin((prev/('paired-'+name+'.txt')).read_bytes()),log=pin((j/('paired-'+name+'.txt')).read_bytes()),tapes=tapes,warnings=log.count(b'warning C'))
r['components']['joint']={k:compare(k) for k in ('plain','asan')}
r['components']['wire']={}
for k in ('plain','asan'):
    obj=w/('wire-'+k)
    local={}
    deps=list((obj/'deps').glob('*.json'))
    assert len(deps)==4
    for p in deps:
        data=json.loads(p.read_bytes())['Data']
        for name in [data['Source']]+data['Includes']:
            entry=Path(name).resolve()
            if entry.is_relative_to(w):
                local[entry.relative_to(w).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in name.lower() or 'windows kits' in name.lower()
    assert not any(key.endswith('/bg_cod1_stance_move.h') for key in local)
    log=(obj/'compile.log').read_bytes()
    assert b'C4013' not in log and b'error C' not in log
    rows=(w/('wire-'+k+'.txt')).read_bytes()
    assert rows.decode().splitlines()[-1]=='input=16 live=12 noclip=2 dead=2 series=10/10/2 paired=194 transfers=226'
    assert all(f in local for f in ('candidate-src/src/qcommon/huffman.c','msg.inc','wire.c','client.c','server.c','consume.inc','mode.inc','bg_cod1_link_cmd.h','bg_cod1_link_stance.h','bg_cod1_posture_state.h'))
    ps=(j/('paired-'+k)/'input.bin').read_bytes()
    assert len(ps)==16*1560
    r['components']['wire'][k]=dict(binary=pin((obj/'test.exe').read_bytes()),count=len(local),inputs=aggregate(local),log=pin(rows),tape=pin(ps),warnings=log.count(b'warning C'))
for group in r['components'].values():
    for key in ('log','inputs','tapes','tape'):
        if key in group['plain']:assert group['plain'][key]==group['asan'][key],key
r['components']['switch']={}
for k in ('prior','plain','cgame','asan'):
    obj=w/('switch-'+k)
    local={}
    deps=json.loads((obj/'deps/switch.c.json').read_bytes())['Data']
    for name in [deps['Source']]+deps['Includes']:
        path=Path(name).resolve()
        if path.is_relative_to(w.parent):
            local[path.relative_to(w.parent).as_posix()]=pin(path.read_bytes())
        else:assert 'microsoft visual studio' in name.lower() or 'windows kits' in name.lower()
    key=('iteration-0443' if k=='prior' else 'iteration-0445')+'/candidate-src/src/game/bg_cod1_stance_move.h'
    assert key in local
    assert (local[key]==source['changed']['src/game/bg_cod1_stance_move.h'])==(k!='prior')
    log=(obj/'compile.log').read_bytes()
    assert b'error' not in log and b'warning' not in log
    obs=(w/('switch-'+k+'.txt')).read_bytes()
    if k!='prior':assert obs==(w/'switch-plain.txt').read_bytes()
    r['components']['switch'][k]=dict(binary=pin((obj/'test.exe').read_bytes()),count=len(local),inputs=aggregate(local),log=pin(obs))
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
r['observed']=rows.decode().splitlines()[-1]
runpy.run_path(str(Path(__file__).parent/'compare.py'))
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed'])
