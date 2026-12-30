from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0409').resolve()
s=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,m):
    p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
files={p.relative_to(s).as_posix().lower():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1907
assert aggregate({p.relative_to(s).as_posix():files[p.relative_to(s).as_posix().lower()] for p in (s/'src').rglob('*') if p.is_file()})==source['source_hash_set']
assert len(source['changed'])==4 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='edfb602b52da72d20af62228e73d5d66f5866a12b0f1716e67b5d1a636fa58e7'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0411','parent':'14b5aead4921b45716a626577b972d96bf5eb950','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['game']:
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
    assert b'C4013' not in log and b'error C' not in log
    r['targets'][name]={'tu':len(list((obj/'dependencies').glob('*.json'))),'local_inputs':len(seen),
                        'revision_aware_inputs':aggregate(seen),'warnings':log.count(b'warning C')}
    write(w/(name+'-inputs.json'),seen)
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert used==set(source['changed']),set(source['changed'])-used
for k in ['plain','asan']:
    inputs={}
    deps=list((w/('paired-'+k)/'deps').glob('*.json'))
    assert len(deps)==6
    for p in deps:
        data=json.loads(p.read_bytes())['Data']
        for a in [data['Source'],*data['Includes']]:
            path=Path(a)
            if path.is_relative_to(w):
                inputs[path.relative_to(w).as_posix()]=pin(path.read_bytes())
    for name in ['host.c','engine.c','candidate-src/src/game/bg_cod1_vehicle_resources14.h','candidate-src/src/game/bg_cod1_vehicle14.h','candidate-src/src/game/cod1_gsc/gsc_fixture.c','candidate-src/src/game/cod1_gsc/gsc_vm_animation_namespace.inc','extracted.inc','frame.inc','session_fixture.inc','model_fixture.inc','dispatch.inc',
                 'candidate-src/src/game/g_syscalls.c','candidate-src/src/game/cod1_gsc/gsc_session.c',
                 'candidate-src/src/server/sv_cod1_dobj.inc']:
        assert name in inputs,name
    log=(w/('paired-'+k)/'compile.log').read_bytes()
    assert b'C4013' not in log
    r['components'][k]={'tu':len(deps),'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/(k+'-inputs.json'),inputs)
assert r['components']['plain']==r['components']['asan']
print(r['components']['plain'])
assert (w/'paired-plain.txt').read_bytes()==(w/'paired-asan.txt').read_bytes()
all_lines=(w/'paired-plain.txt').read_text().splitlines()
assert len(all_lines)==21 and all_lines[-1]=='request=136 row=1064'
for backend in (0,1):
    part=all_lines[10*backend:10*backend+10]
    assert part[0].startswith('areas=0,1,1,1 links=7 entries=13 ')
    assert part[1]==f'backend={backend} case=0 calls=3 visits=7 abi=80'
    assert part[2].startswith('physical=11 builds=2 requests=7 drops=2 ')
    assert part[3]==f'backend={backend} vehicle=1 calls=7 guards=9 childFree=4'
    for k in (2,3,4):
        assert part[2*k].startswith(f'physical=1 builds=1 requests={int(k==4)} drops=1 ')
        assert part[2*k+1]==f'backend={backend} vehicle={k} calls=1 guards=0 childFree=2'
    for line in part[::2]:
        assert line.split('alloc=')[1].split(' ')[0]==line.split('free=')[1]
assert all_lines[-3].endswith('alloc=56 free=56')
assert pin((w/'C47.def').read_bytes())['sha256']=='e566983a0da3858f1046be948e6b93e9fd89b3ffe3bcda0b09d16e38d0595a91'
assert json.loads((w/'SITES.json').read_bytes())['sites']==[646,1105,1170,1407]
assert 'GAME=80 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0' in (w/'ABI_PAIR.txt').read_text()
assert 'PASS configured GAME ABI=80' in (w/'ABI_CHECKED.txt').read_text()
assets=sorted(p.relative_to(w).as_posix() for p in (w/'vfs').rglob('*') if p.is_file())
assert len(assets)==4
for path in ['first.atr','second.atr',*assets]:
    raw=(w/path).read_bytes()
    assert raw==(w.parent/('iteration-0404' if path.endswith('.atr') else 'iteration-0405')/path).read_bytes()
    r['inputs'][path]=pin(raw)
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['C47.def','check_abi80.c','../iteration-0386/location_abi_probe.c','paired-plain.txt','paired-asan.txt','SITES.json','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['game-final/bin/qagamex86.dll','../iteration-0407/engine-paired/bin/WolfSP.exe','../delivery-fa1c2ac/windows-x86/bin/cgamex86.dll','paired-plain/test.exe','paired-asan/test.exe','check_abi80.exe','abi.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
assert r["artifacts"]["../iteration-0407/engine-paired/bin/WolfSP.exe"]["sha256"]=="e26c25171d009a23704d00e1c5d3230d88f84470cd42f701ee98b3b0eb529071"
print(list(r['artifacts'].values())[:2])
write(w/'BUILD_INPUTS.json',r)
