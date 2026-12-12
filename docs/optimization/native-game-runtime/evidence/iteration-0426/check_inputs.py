from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0426').resolve()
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
assert len(source['changed'])==8 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='9d501677936c5f1feaa4922f92998613c96ea9fa93d02d5cf575d203e98f2cc8'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0428','parent':'8d2f7afc09152b2fd9ae6de58236f6a76f5c18d8','source':source,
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
for name in ['prepare.py','extract.py']:
    path=Path(__file__).with_name(name)
    exec(path.read_text(encoding="utf-8-sig"),{'__file__':str(path.resolve()),'__name__':'verify'})
for module,required in [('bank',['vm.c','candidate-src/src/game/cod1_gsc/gsc_session.c','candidate-src/src/game/cod1_gsc/gsc_session_animation_namespace.inc','bank.c','base.inc','banks.inc','routes.inc','candidate-src/src/game/gsc_host/g_cod1_campaign_features47.h','candidate-src/src/game/cod1_gsc/gsc_animation_catalog.inc'])]:
    for mode in ['plain','asan']:
        k=module+'-'+mode
        inputs={}
        deps=list((w/k/'deps').glob('*.json'))
        assert len(deps)==4
        for p in deps:
            data=json.loads(p.read_bytes())['Data']
            for a in [data['Source'],*data['Includes']]:
                path=Path(a)
                if path.is_relative_to(w):
                    inputs[path.relative_to(w).as_posix().lower()]=pin(path.read_bytes())
        assert set(required)<=inputs.keys(),set(required)-inputs.keys()
        log=(w/k/'compile.log').read_bytes()
        assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log and b'error LNK' not in log
        r['components'][k]={'tu':len(deps),'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C'),'unused_labels':log.count(b'warning C4102')}
        write(w/(k+'-inputs.json'),inputs)
        r['artifacts'][k]=pin((w/k/'bank.exe').read_bytes())
    print(module,r['components'][module+'-plain'])
    assert r['components'][module+'-plain']==r['components'][module+'-asan']
assert (w/'bank-plain.json').read_bytes()==(w/'bank-asan.json').read_bytes()
bank=json.loads((w/'bank-plain.json').read_bytes())
order=bank['read_order']
summary=bank['summary']
prior=json.loads((w.parent/'iteration-0425/BUILD_INPUTS.json').read_bytes())['comparisons']
assert len(order)==791 and order[:263]==order[263:526]==order[526:789] and order[-2:]==[order[0]]*2
assert len(set(order))==len(bank['resources'])==263
assert sum(x['bytes'] for x in bank['resources'].values())==1475285
assert aggregate(bank['resources'])==prior['clip_set'] and pin('\n'.join(order[:263]).encode())==prior['ordered_reads']
for name,line in zip(['legacy','session'],summary[:2]):
    assert line==f'mode={name} reads=263 cells=263 borrowed=107 owned=156 authored=185 warm=0'
assert summary[2].startswith('entries=2077 equal=1 collision=refused oldPermit=0 consumed=1 nested=1 ')
assert summary[3:]==[f'retire={k} reads={263 if k==2 else 1} delta=0 loader=refused' for k in (2,3,4)]+['reads=791 closes=791 replaced=refused destroyInCert=refused']
if (w/'first'/'bank-plain.json').exists():
    first=w/'first'
    raw=(first/'bank-plain.json').read_bytes()
    delta=json.loads(raw)
    assert delta['resources']==bank['resources'] and delta['read_order'][:789]==order[:789]
    assert delta['summary'][2].endswith('coldOwnerCalls=350 warmOwnerCalls=233')
    assert all('delta=41' in line for line in delta['summary'][4:6])
    start=json.loads((w/'source-first.json').read_bytes())
    assert start['source_hash_set']['sha256']=='5e692fdb24447e1e197ea2eb8b065dedc93468b08ee2ca4af43234f25c7f4119'
    r['superseded']={'set':start['source_hash_set'],'summary':delta['summary'],'report':pin(raw),'plain':pin((first/'bank.exe').read_bytes())}
r['comparisons']={'clip_set':prior['clip_set'],'clip_bytes':1475285,'ordered_reads':prior['ordered_reads'],'summary':summary}
print('Matched E0427 clips, source order and typed ownership',summary[2])
assert (w/'ABI_CHECKED.txt').read_text().strip()=='PASS configured GAME ABI=82 paired location request=64 result=112 point=28 calls=0'
assert (w/'ABI_PAIR.txt').read_text().strip()=='GAME=82 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0'
for name in ['../iteration-0418/human.atr','../iteration-0418/other.atr',]:
    r['inputs'][name]=pin((w/name).read_bytes())
    ref=json.loads((w.parent/'iteration-0419/BUILD_INPUTS.json').read_bytes())['inputs']
    assert r['inputs'][name]==ref[name]
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['../iteration-0425/frame.cmd','../iteration-0425/vm.c','base.inc','banks.inc','routes.inc','bank.c','bank.cmd','bank-plain.json','bank-asan.json','vm.c','compile.inc','final.cmd','../iteration-0386/location_abi_probe.c','../iteration-0417/check_abi82.c','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['game-final/bin/qagamex86.dll','../iteration-0335/weapon-observer-cgame/bin/cgamex86.dll','../iteration-0417/check_abi82.exe','abi.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(r['artifacts']['game-final/bin/qagamex86.dll'])
write(w/'BUILD_INPUTS.json',r)
