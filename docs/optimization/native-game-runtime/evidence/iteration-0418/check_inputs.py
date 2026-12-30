from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0418').resolve()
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
assert source['source_hash_set']['sha256']=='50136f799f2c7150bd80b726c9f02ff3101b43fa6291d62d5a59457b834ee80c'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0420','parent':'2c78e324a2091926cb370cdead169612e9117eba','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['game']:
    dest=w/'game-placed'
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
    final={'probe.c.json','inspect.c.json','gsc_native_imports.c.json'}
    deps=[p for p in deps if p.name in final]
    assert len(deps)==3
    for p in deps:
        data=json.loads(p.read_bytes())['Data']
        for a in [data['Source'],*data['Includes']]:
            path=Path(a)
            if path.is_relative_to(w):
                inputs[path.relative_to(w).as_posix()]=pin(path.read_bytes())
    for path in source['changed']:
        if not path.startswith('src/game/cod1_gsc/'):
            assert 'candidate-src/'+path not in inputs
            continue
        assert inputs['candidate-src/'+path]==source['changed'][path]
    assert {'probe.c','inspect.c'}<=inputs.keys()
    log=(w/('paired-'+k)/'compile.log').read_bytes()
    assert b'C4013' not in log and b'error C' not in log
    r['components'][k]={'tu':len(deps),'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/(k+'-inputs.json'),inputs)
assert r['components']['plain']==r['components']['asan']
print(r['components']['plain'])
assert r['components']['plain']['inputs']['sha256']=='016458a7d68bc8273b1984e49600382667f5cbf535dd3fc2f642d1a0fc5c62c6'
t=Path(__file__).parent/'extract.py'
exec(t.read_text(encoding="utf-8-sig").replace("(w/'placed_bodies.inc').write_bytes(","assert (w/'placed_bodies.inc').read_bytes()==("),{})
for k in ('row-plain','row-asan'):
    data=json.loads((w/k/'deps/placed.c.json').read_bytes())['Data']
    inputs={}
    for a in [data['Source'],*data['Includes']]:
        path=Path(a)
        if path.is_relative_to(w):
            inputs[path.relative_to(w).as_posix()]=pin(path.read_bytes())
    assert {'placed.c','placed_bodies.inc','candidate-src/src/game/g_cod1_actor_bootstrap.h'}<=inputs.keys()
    log=(w/k/'compile.log').read_bytes()
    assert b'C4013' not in log and b'error C' not in log
    r['components'][k]={'tu':1,'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/(k+'-inputs.json'),inputs)
    assert (w/(k+'.txt')).read_text().strip()=='rows=1..32 rowBytes=192 snapshotBytes=6496 comparisons=10560 oldAllocFree=1/1 newAllocFree=0/0 oldOwner=1 newOwner=1'
assert r['components']['row-plain']==r['components']['row-asan']
print(r['components']['row-plain'])
assert (w/'paired-plain.txt').read_bytes()==(w/'paired-asan.txt').read_bytes()
lines=(w/'paired-plain.txt').read_text().splitlines()
assert len(lines)==28
for j,line in enumerate(lines):
    vm,n=divmod(j,14)
    roles=1 if n==11 else 4 if n in [0,1,9,12] else 3
    expect=f'vm={vm} case={n} ok={int(n in [0,1,13])} roles={roles} model=1/1/{int(n!=11)} prefix={int(n in [0,1,2,3,4,9,10,12])} direct={int(n in [0,1,9,12,13])}'
    if n in [0,1,13]:assert line==expect
    else:assert line.startswith(expect+' line ')
    assert line[4:]==lines[n][4:]
assert (w/'ABI_CHECKED.txt').read_text().strip()=='PASS configured GAME ABI=82 paired location request=64 result=112 point=28 calls=0'
assert (w/'ABI_PAIR.txt').read_text().strip()=='GAME=82 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0'
for name,h in [('human.atr','9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c'),
               ('other.atr','6be7cbc652b89cf8e5ee74c7b11ea9c1b9e746c5b149d2e3df462e35f21fb8f8'),
               ('scripted.txt','f5142905752de4f837297e30142cfdb2f0439477ecf37fd4aa686564fd5b6558')]:
    r['inputs'][name]=pin((w/name).read_bytes())
    assert r['inputs'][name]['sha256']==h
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['placed_bodies.inc','placed.c','placed.cmd','row-plain.txt','row-asan.txt','probe.c','inspect.c','probe.cmd','build_game.cmd','paired-plain.txt','paired-asan.txt','../iteration-0386/location_abi_probe.c','../iteration-0417/check_abi82.c','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['row-plain/test.exe','row-asan/test.exe','game-placed/bin/qagamex86.dll','../iteration-0335/weapon-observer-cgame/bin/cgamex86.dll','../iteration-0417/check_abi82.exe','abi.exe','paired-plain/test.exe','paired-asan/test.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(r['artifacts']['game-placed/bin/qagamex86.dll'])
write(w/'BUILD_INPUTS.json',r)
