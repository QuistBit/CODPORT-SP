"""Verify E0404 script dispatch and VM boundaries."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0402')
e=Path('docs/optimization/native-game-runtime/evidence')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(name,obj):
    (w/name).write_bytes((json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode())
source=json.loads((w/'source.json').read_bytes())
stage=w/'candidate-src'
files={p.relative_to(stage).as_posix():pin(p.read_bytes()) for p in (stage/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1907
assert aggregate(files)==source['source_hash_set']
assert len(source['changed'])==5
assert source['source_hash_set']['sha256']=='055f6bd27fbcf39e6b13e1d690b6f0c7fa6876b9e9337c688141507edf8d8b42'
game=w/'game-final'
root=(game/'obj/inputs').resolve()
inputs=set()
deps=list((game/'obj/game/dependencies').glob('*.json'))
assert len(deps)==60
for p in deps:
    data=json.loads(p.read_bytes())['Data']
    inputs.update(Path(k) for k in [data['Source'],*data['Includes']] if Path(k).is_relative_to(root))
used={p.relative_to(root).as_posix():pin(p.read_bytes()) for p in inputs}
assert all(used[k]==v==files[k] for k,v in source['changed'].items())
logs=list((game/'obj/game').glob('*.log'))
lines=[line for p in logs for line in p.read_bytes().splitlines() if b'warning C' in line]
assert not any(b'C4013' in line for line in lines)
plain=(w/'PLAIN.txt').read_bytes()
assert plain==(w/'ASAN.txt').read_bytes()
assert b'PASS configured GAME ABI=78' in (w/'ABI_CHECKED.txt').read_bytes()
retail=json.loads((w/'RETAIL.json').read_bytes())
binding=json.loads((w/'BINDINGS.json').read_bytes())
assert binding['game']==retail['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert binding['unique_folded']==59 and binding['table_hits']==64 and binding['literal_hits']==38
assert sum(s['verbatim'] for s in binding['sites'])==26
assert binding['sites'][2]['lookup']==['0x200388c0','0x20031f30']
assert binding['sites'][3]['lookup']==['0x20069e10','0x20066b80']
assert retail['resource']==pin((w.parent/'iteration-0349/fraggrenade').read_bytes())['sha256']
assert len(retail['cases'])==9 and retail['actor_unchanged']
assert len(plain.splitlines())==27 and plain.endswith(b'PASS actor statement\r\n')
for backend in (0,1):
    for case in range(13):
        deadline=retail['cases'][case]['deadline'] if case<5 else 0
        generations=2 if case==10 else int(case<5 or case in (9,11))
        links=int(case<5 or case in (10,11))
        unlinks=int(case in (9,11))
        line=f'backend={backend} case={case} complete={int(case<5)} time={deadline} generations={generations} links={links} unlinks={unlinks}'
        assert plain.count(line.encode())==1
witness={}
for family in ('plain','asan'):
    obj=w/family/'obj'
    tree=(obj/'inputs').resolve()
    inputs=set()
    deps2=list((obj/'game/dependencies').glob('*.json'))
    assert len(deps2)==60
    for p in deps2:
        data=json.loads(p.read_bytes())['Data']
        inputs.update(Path(k) for k in [data['Source'],*data['Includes']] if Path(k).is_relative_to(tree))
    seen={p.relative_to(tree).as_posix():pin(p.read_bytes()) for p in inputs}
    assert used.keys()==seen.keys()
    different={k:v for k,v in seen.items() if used[k]!=v}
    assert set(different)=={'src/game/'+name for name in ['g_spawn.c','cod1_gsc/gsc_session.c','gsc_host/g_cod1_entity_host.c','gsc_host/g_cod1_gsc_test.c']}
    assert all(pin((w/(family+'-src')/k).read_bytes())==v for k,v in different.items())
    all_logs=list((obj/'game').glob('*.log'))
    assert all(b'C4013' not in p.read_bytes() for p in all_logs)
    witness[family]=dict(input_count=len(seen),inputs=aggregate(seen),injected=different,
        C5073=sum(p.read_bytes().count(b'C5073') for p in all_logs),recipe=pin((w/(family+'-src')/'tools/windows-x86.json').read_bytes()))
assert witness['plain']['inputs']==witness['asan']['inputs']
source.update({"parent":"e8e42c579c2ee9416d2a03715f7923e9f8d9fde1","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,"witness_builds":witness,
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-final/bin/qagamex86.dll','plain/bin/qagamex86.dll','asan/bin/qagamex86.dll',
                       'plain/driver.exe','asan/driver.exe','driver.c','plain.txt','asan.txt','RETAIL.json','BINDINGS.json','../iteration-0386/location_abi_probe.exe']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-final/bin/qagamex86.dll'])
