from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0408').resolve()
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
assert source['source_hash_set']['sha256']=='94a57f4672afc8666a63cfb1a2525d07821f4d0975797a1d22b9aedbb6c8b654'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0410','parent':'34e5a125cc103094ea2e15024bc016e4fbe337c3','source':source,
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
    for name in ['host.c','engine.c','wrapper.c','candidate-src/src/game/cod1_gsc/gsc_fixture.c','candidate-src/src/game/cod1_gsc/gsc_vm_animation_namespace.inc','extracted.inc','frame.inc','session_fixture.inc','model_fixture.inc','dispatch.inc',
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
original=json.loads((w/'ORIGINAL.json').read_bytes())
cases=original['cases']
assert len(cases)==16 and len(all_lines)==33
for i,(key,item) in enumerate(cases.items()):
    count=item['count']
    expected=f'case {i} nodes {count}'
    assert count==len(item['order'])+1==len(item['parents'])
    if count<=32:
        for index,ordinal in enumerate([0]+item['order']):
            kids=[k for k,parent in enumerate(item['parents']) if k and parent==index]
            first=kids[0] if kids else 0
            assert kids==list(range(first,first+len(kids)))
            oid={'void':65534,'void_loop':65535}.get(ordinal,ordinal)
            expected+=f"/{oid}/{item['parents'][index]}/{first}/{len(kids)}".replace('/',' ',1)
    assert all_lines[i]==expected,(key,expected,all_lines[i])
print('MATCH',len(cases),'layouts including oversize refusal')
assert all_lines[16]=='layout=272 work=8 request=128'
lines=all_lines[17:29]
for backend in (0,1):
    assert all_lines[29+backend*2]==f'backend={backend} retained=31 ok=1 calls=2'
    assert all_lines[30+backend*2]==f'backend={backend} retained=32 ok=0 calls=0'
assert len(lines)==12
for backend in (0,1):
    for case,(prefix,count,visits) in enumerate([('areas=0,1,1,1 links=7 entries=13',3,7),
        ('retired in FS entries=5',1,3),('model-first stop-keeps-topology entries=4',2,4)]):
        i=backend*6+case*2
        assert lines[i].startswith(prefix+' alloc=')
        assert lines[i+1]==f'backend={backend} case={case} calls={count} visits={visits} abi=80'
assert lines[-2].endswith('alloc=36 free=36')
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
for path in ['inputs.txt','check_abi80.c','../iteration-0386/location_abi_probe.c','paired-plain.txt','paired-asan.txt','ORIGINAL.json','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['game-final/bin/qagamex86.dll','../iteration-0407/engine-paired/bin/WolfSP.exe','../delivery-fa1c2ac/windows-x86/bin/cgamex86.dll','paired-plain/test.exe','paired-asan/test.exe','check_abi80.exe','abi.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
assert r["artifacts"]["../iteration-0407/engine-paired/bin/WolfSP.exe"]["sha256"]=="e26c25171d009a23704d00e1c5d3230d88f84470cd42f701ee98b3b0eb529071"
print(list(r['artifacts'].values())[:2])
write(w/'BUILD_INPUTS.json',r)
