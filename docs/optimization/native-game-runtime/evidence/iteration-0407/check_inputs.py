from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0407').resolve()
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
assert len(source['changed'])==12 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='46aa64d8b310d9081b5fed6deefc91b7f5a89f8dc08d3e203db4a46a49d2553c'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0409','parent':'eff0bc3572be50dbdcbe87f0f6abc18ddbea6d19','source':source,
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
    for name in ['host.c','engine.c','extracted.inc','frame.inc','session_fixture.inc','model_fixture.inc','dispatch.inc',
                 'candidate-src/src/game/g_syscalls.c','candidate-src/src/game/cod1_gsc/gsc_session.c',
                 'candidate-src/src/server/sv_cod1_dobj.inc']:
        assert name in inputs,name
    log=(w/('paired-'+k)/'compile.log').read_bytes()
    assert b'C4013' not in log
    r['components'][k]={'tu':len(deps),'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/(k+'-inputs.json'),inputs)
assert r['components']['plain']==r['components']['asan']
print(r['components']['plain'])
for k in ['plain','asan']:
    inputs={}
    deps=list((w/('history-'+k)/'deps').glob('*.json'))
    assert len(deps)==1
    data=json.loads(deps[0].read_bytes())['Data']
    for a in [data['Source'],*data['Includes']]:
        path=Path(a)
        if path.is_relative_to(w):
            inputs[path.relative_to(w).as_posix()]=pin(path.read_bytes())
    assert 'history.c' in inputs and 'candidate-src/src/server/sv_cod1_dobj.inc' in inputs
    log=(w/('history-'+k)/'compile.log').read_bytes()
    assert b'C4013' not in log
    r['components']['history-'+k]={'tu':1,'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/('history-'+k+'-inputs.json'),inputs)
assert r['components']['history-plain']==r['components']['history-asan']
for label in ['paired','history']:
    assert (w/(label+'-plain.txt')).read_bytes()==(w/(label+'-asan.txt')).read_bytes()
lines=(w/'paired-plain.txt').read_text().splitlines()
assert len(lines)==12
for backend in (0,1):
    for case,(prefix,count,visits) in enumerate([('areas=0,1,1,1 links=7 entries=13',3,7),
        ('retired in FS entries=5',1,3),('model-first stop-keeps-topology entries=4',2,4)]):
        i=backend*6+case*2
        assert lines[i].startswith(prefix+' alloc=')
        assert lines[i+1]==f'backend={backend} case={case} calls={count} visits={visits} abi=80'
assert lines[-2].endswith('alloc=36 free=36')
assert (w/'history-plain.txt').read_text().splitlines()[-1]=='PASS pointer=4 slotsBytes=83968 FS=26 Zalloc=50 Zfree=50'
original=json.loads((w/'ORIGINAL.json').read_bytes())
assert len(original['rows'])==17 and original['allocation_bytes']==[138]
assert [a['offset'] for a in original['rows'] if 'offset' in a]==[40,89,89,89]
assert original['created']==[2,3,4,5] and original['disposed']==[3,2,4,5]
assert 'GAME=80 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0' in (w/'ABI_PAIR.txt').read_text()
assert 'PASS configured GAME ABI=80' in (w/'ABI_CHECKED.txt').read_text()
assets=sorted(p.relative_to(w).as_posix() for p in (w/'vfs').rglob('*') if p.is_file())
assert len(assets)==10
for path in ['first.atr','second.atr',*assets]:
    raw=(w/path).read_bytes()
    assert raw==(w.parent/('iteration-0404' if path.endswith('.atr') else 'iteration-0405')/path).read_bytes()
    r['inputs'][path]=pin(raw)
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['../iteration-0386/build_proposal_engine.py','../iteration-0386/location_abi_probe.c','paired-plain.txt','paired-asan.txt','history-plain.txt','history-asan.txt','ORIGINAL.json','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['game-final/bin/qagamex86.dll','engine-paired/bin/WolfSP.exe','../delivery-fa1c2ac/windows-x86/bin/cgamex86.dll','paired-plain/test.exe','paired-asan/test.exe','history-plain/test.exe','history-asan/test.exe','check_abi80.exe','abi.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(list(r['artifacts'].values())[:2])
write(w/'BUILD_INPUTS.json',r)
