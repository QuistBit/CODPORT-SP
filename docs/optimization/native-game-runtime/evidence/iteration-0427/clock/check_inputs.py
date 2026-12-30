from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0427/clock').resolve()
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
assert source['source_hash_set']['sha256']=='d439d5f3276416e035054b14d9e4566e9cf831fc3e8ad02b9149d720b98deb00'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0429','parent':'5e962fd14867c0161f09e503db007fc0bff00429','source':source,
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
for name in ['prepare.py','probe.py','../joint/probe.py']:
    path=Path(__file__).resolve().parent/name
    exec(path.read_text(encoding="utf-8-sig"),{'__file__':str(path.resolve()),'__name__':'verify'})
assert (w/'ABI_CHECKED.txt').read_text().strip()=='PASS configured GAME ABI=82 paired location request=64 result=112 point=28 calls=0'
assert (w/'ABI_PAIR.txt').read_text().strip()=='GAME=82 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0'
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['final.cmd','../../iteration-0386/location_abi_probe.c','../../iteration-0417/check_abi82.c','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
engine='engine-paired/bin/WolfSP.exe'
ref=json.loads((w.parent.parent/'iteration-0417/BUILD_INPUTS.json').read_bytes())['artifacts']
r['artifacts'][engine]=pin((w.parent.parent/'iteration-0417'/engine).read_bytes())
assert r['artifacts'][engine]==ref[engine]
for path in ['game-final/bin/qagamex86.dll','../../iteration-0335/weapon-observer-cgame/bin/cgamex86.dll','../../iteration-0417/check_abi82.exe','abi.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(r['artifacts']['game-final/bin/qagamex86.dll'])
j=w.parent/'joint'
for directory in [j,w]:
    plain=(directory/'probe-plain.txt').read_bytes()
    assert plain==(directory/'probe-asan.txt').read_bytes()
    assert len(plain.splitlines())==(4 if directory==j else 16)
    assert plain.count(b'clock=0')==(2 if directory==j else 0)
    for path in ['probe.c','probe.cmd','context.inc','probe-plain.txt','probe-asan.txt']:
        r['inputs'][directory.name+'/'+path]=pin((directory/path).read_bytes())
    for flavour in ['plain','asan']:
        dest=directory/('probe-'+flavour)
        key=directory.name+'/'+dest.name
        data=json.loads((dest/'deps.json').read_bytes())['Data']
        seen={}
        for entry in [data['Source'],*data['Includes']]:
            path=Path(entry)
            if path.is_relative_to(directory):
                seen[path.relative_to(directory).as_posix().lower()]=pin(path.read_bytes())
        assert 'candidate-src/src/game/cod1_gsc/gsc_session_entity_links.inc' in seen
        log=(dest/'compile.log').read_bytes()
        assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
        r['components'][key]={'local_inputs':len(seen),'inputs':aggregate(seen),'warnings':log.count(b'warning C')}
        r['artifacts'][key]=pin((dest/'probe.exe').read_bytes())
        for obj in ['gsc_fixture.obj','gsc_native_imports.obj']:
            p=j/('bank-'+flavour)/obj
            r['inputs'][p.relative_to(w.parent).as_posix()]=pin(p.read_bytes())
        print(key,r['components'][key])
assert (j/'context.inc').read_bytes()==(w/'context.inc').read_bytes()
assert (j/'probe.c').read_bytes().split(b'/* Stop at the actual GAME')[0]==(w/'probe.c').read_bytes().split(b'/* Stop at the actual GAME')[0]
write(w/'BUILD_INPUTS.json',r)
