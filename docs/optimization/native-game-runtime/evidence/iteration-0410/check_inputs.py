from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0410').resolve()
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
assert len(source['changed'])==5 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='435cfb9c5da9e977d9b26a5385fd50827bcc798e4be3c70e2ed4c35190dfd8c8'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0412','parent':'33b986eed2d831553a7698a0c98a94509d0bddf4','source':source,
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
assert len(all_lines)==17 and all_lines[0]=='authority=separate pending=0 reload=12,21,12 failures=4 releases=7 stale=refused'
for backend in (0,1):
    for intake in (0,1):
        a=1+backend*8+intake*4
        part=all_lines[a:a+4]
        assert part[0].startswith('areas=0,1,1,1 links=7 entries=13 ')
        assert part[1]==f'backend={backend} script={intake} requests=3 visits=7 reads={intake*2}'
        assert part[2].startswith('physical=11 builds=2 requests=7 drops=2 ')
        assert part[3]==f'backend={backend} vehicle={intake} requests=7 childFree=4 reads={intake*2}'
        for line in part[::2]:
            assert line.split('alloc=')[1].split(' ')[0]==line.split('free=')[1]
assert all_lines[-2].endswith('alloc=76 free=76')
assert (w/'host.c').read_text(encoding="utf-8").count((s/'src/game/gsc_host/g_cod1_map_animation_namespace.inc').read_text(encoding="utf-8").split('/* Only a certified map')[1].split('static int GscMapAnimationNamespace(')[0].strip())==1
assert pin((w/'C47.def').read_bytes())['sha256']=='e566983a0da3858f1046be948e6b93e9fd89b3ffe3bcda0b09d16e38d0595a91'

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
for path in ['C47.def','check_abi80.c','../iteration-0386/location_abi_probe.c','paired-plain.txt','paired-asan.txt','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['game-final/bin/qagamex86.dll','../iteration-0407/engine-paired/bin/WolfSP.exe','../delivery-fa1c2ac/windows-x86/bin/cgamex86.dll','paired-plain/test.exe','paired-asan/test.exe','check_abi80.exe','abi.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
assert r["artifacts"]["../iteration-0407/engine-paired/bin/WolfSP.exe"]["sha256"]=="e26c25171d009a23704d00e1c5d3230d88f84470cd42f701ee98b3b0eb529071"
print(list(r['artifacts'].values())[:2])
write(w/'BUILD_INPUTS.json',r)
