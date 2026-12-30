from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0446').resolve()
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
assert len(source['changed'])==6 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='af09a94a8970646dd85c01fd69b4f837b9e8a0a264462edea0e5249bbc8bae80'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0448','parent':'7796326f03082771227e124a634598b8cf69e100','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for k,digest in source['revision_headers'].items():
    assert pin((s/k).read_bytes())==digest==files['src/game/q_shared.h']
for name in targets:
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
    if name in ('game','cgame'):assert 'src/game/bg_cod1_stance_move.h' in seen and 'src/game/bg_public.h' in seen
    if name=='wolf':assert 'src/client/cl_cod1_stance.h' in seen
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
for binary in ('WolfSP.exe','uix86.dll'):
    r['artifacts'][binary]=pin((w/'pair/bin'/binary).read_bytes())
assert source['revision_headers']==p['source']['revision_headers']
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
for k in ('../iteration-0443/abi.exe','../iteration-0443/pair.exe'):
    r['inputs'][k]=pin((w/k).read_bytes())
    assert r['inputs'][k]==p['inputs'][Path(k).name]
assert b'GAME=84 CGAME=60 player=1560 usercmd=40 bad_sizes=6 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=84' in (w/'ABI_GAME.txt').read_bytes()
import runpy
for helper in ('prepare','extract','before'):
    runpy.run_path(str(Path(__file__).parent/(helper+'.py')),run_name='verify')
runpy.run_path(str(Path(__file__).parent/'compare.py'))
for name in ('client/cl_input.c','client/cl_cgame.c','game/bg_misc.c','cgame/cg_event.c','cgame/cg_playerstate.c','cgame/cg_syscalls.c','qcommon/cvar.c','qcommon/msg.c'):
    r['inputs']['src/'+name]=pin((s/'src'/name).read_bytes())
for name in ('plain','asan'):
    obj=w/('test-'+name)
    local={}
    deps=list((obj/'deps').glob('*.json'))
    assert len(deps)==5
    for p0 in deps:
        dep=json.loads(p0.read_bytes())['Data']
        for k in [dep['Source']]+dep['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w):
                local[entry.relative_to(w).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    assert all(any(k.endswith(x) for k in local) for x in ('cases.inc','main.c','predict.c','engine.c','wire.c','huffman.c','keys.inc','cvars.inc','traps.inc','route.inc','events.inc','linked.inc','msg.inc','add.inc','cl_cod1_stance.h','bg_cod1_stance_move.h'))
    log=(obj/'compile.log').read_bytes()
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    obs=(w/('test-'+name+'.txt')).read_bytes()
    assert obs==(w/'test-plain.txt').read_bytes()
    write(w/(name+'-inputs.json'),local)
    r['components'][name]=dict(binary=pin((obj/'test.exe').read_bytes()),count=len(local),inputs=aggregate(local),log=pin(obs),warnings=log.count(b'warning C'))
assert r['components']['plain']['inputs']==r['components']['asan']['inputs']
obj=w/'prior'
dep=json.loads((obj/'deps/baseline.c.json').read_bytes())['Data']
local={}
for name in [dep['Source']]+dep['Includes']:
    path=Path(name).resolve()
    if path.is_relative_to(w.parent):local[path.relative_to(w.parent).as_posix()]=pin(path.read_bytes())
assert 'iteration-0445/candidate-src/src/client/cl_cod1_stance.h' in local and 'iteration-0446/before.inc' in local
r['components']['prior']=dict(binary=pin((obj/'test.exe').read_bytes()),count=len(local),inputs=aggregate(local),log=pin((w/'prior.txt').read_bytes()))
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
r['observed']=obs.decode().splitlines()[-1]
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed'])
