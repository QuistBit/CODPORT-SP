"""Verify E0406 GAME inputs and component boundaries."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0404')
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
assert len(source['changed'])==7
assert source['source_hash_set']['sha256']=='883359152b84a7301b26bbea646066ebca572d3649f9f69a8e4c13bb1d242893'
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
assert b'PASS configured GAME ABI=78' in (w/'ABI_CHECKED.txt').read_bytes()
retail=json.loads((w/'EXCHANGE.json').read_bytes())
banks=json.loads((w/'BANKS.json').read_bytes())
sizing=json.loads((w/'SIZES.json').read_bytes())
assert sizing['engine']==banks['engine'] and len(sizing['sizes'])==10
assert sizing['sizes']['flat31']['within_limit'] and not sizing['sizes']['flat32']['within_limit']
assert banks['game']==retail['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert banks['engine']==retail['engine']=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
assert banks['disposed']==[3,2,4,5] and retail['allocation_bytes']==[138,266,18,34]
assert len(retail['rows'])==17 and retail['rows'][-2]['events']==[146,105,90,105,90,105]
assert [r['offset'] for r in banks['rows'] if 'offset' in r]==[89,89,40]
results=(w/'plain.txt').read_bytes()
assert results==(w/'asan.txt').read_bytes() and len(results.splitlines())==24
for backend in (0,1):
    for k in range(12):
        prepared=int(k not in (6,7,8,9))
        expected=f'backend={backend} case={k} prepared={prepared} started={int(not k)} advanced={int(not k)} calls={5 if not k else int(k<=5)}'
        assert expected.encode() in results.splitlines()
tests={}
root=stage.resolve()
for mode in ('plain','asan'):
    dep=list((w/mode/'deps').glob('*.json'))
    assert len(dep)==4
    seen={}
    for p in dep:
        data=json.loads(p.read_bytes())['Data']
        for k in [data['Source'],*data['Includes']]:
            path=Path(k)
            if path.is_relative_to(root):
                name=path.relative_to(root).as_posix()
                seen[name]=pin(path.read_bytes())
                assert seen[name]==files[name]
    assert all(seen[k]==v for k,v in source['changed'].items())
    log=(w/mode/'compile.log').read_bytes()
    assert b'C4013' not in log
    tests[mode]=dict(dependencies=len(seen),inputs=aggregate(seen),warnings=log.count(b'warning C'))
assert tests['plain']['inputs']==tests['asan']['inputs']
survey=['server/sv_cod1_dobj.inc','server/sv_cod1_dobj_pool.h','server/sv_cod1_shared_dobj.inc','server/sv_main.c',
        'game/gsc_host/g_cod1_shared_dobj.inc','game/gsc_host/g_cod1_map_animation_namespace.inc',
        'game/gsc_host/g_cod1_vehicle_host.inc','game/gsc_host/g_cod1_entity_host.c','game/cod1_dobj.h']
source.update({"parent":"df6ccca3bd9e487d9ecb716b46e71f6aa5b8082d","translation_units":len(deps),"compiler_input_count":len(used),"compiler_input_hash_set":aggregate(used),
            "compiler_warnings":len(lines),"C4013":0,"component":tests,
            "survey":{"src/"+k:files['src/'+k] for k in survey},
            "logs":{p.name:pin(p.read_bytes()) for p in sorted(logs)},
            "artifacts":{k:pin((w/k).read_bytes()) for k in ['game-final/bin/qagamex86.dll','../iteration-0386/location_abi_probe.exe','fixture.c','first.atr','second.atr',
             'plain/test.exe','asan/test.exe','plain.txt','asan.txt']}})
write('BUILD_INPUTS.json',source)
print('GAME',len(used),len(lines),source['artifacts']['game-final/bin/qagamex86.dll'],tests)
