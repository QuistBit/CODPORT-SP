from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0425').resolve()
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
assert source['source_hash_set']['sha256']=='0910ff00862d7b62b5ce7e268b7cb5eaea8dceb92779b19c73137248a7cda39e'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0427','parent':'3571ce65dff3d7d811e737952437a37a693380de','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['game']:
    dest=w/'game-bank'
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
for name in ['extract.py','framegen.py']:
    path=Path(__file__).with_name(name)
    exec(path.read_text(encoding="utf-8-sig"),{'__file__':str(path.resolve()),'__name__':'verify'})
for module,required in [('bank',['bank.c','base.inc','banks.inc','routes.inc','candidate-src/src/game/gsc_host/g_cod1_campaign_features47.h','candidate-src/src/game/cod1_gsc/gsc_animation_catalog.inc']),('frame',['frame.c','vm.c','e0426-record.inc','e0426-placed.inc','vehicle-head.inc','vehicle-tail.inc','candidate-src/src/game/cod1_gsc/gsc_session.c'])]:
    for mode in ['plain','asan']:
        k=module+'-'+mode
        inputs={}
        deps=[w/k/'deps.json'] if module=='bank' else list((w/k/'deps').glob('*.json'))
        assert len(deps)==(1 if module=='bank' else 4)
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
        r['artifacts'][k]=pin((w/k/('bank.exe' if module=='bank' else 'test.exe')).read_bytes())
    print(module,r['components'][module+'-plain'])
    assert r['components'][module+'-plain']==r['components'][module+'-asan']
assert (w/'bank-plain.json').read_bytes()==(w/'bank-asan.json').read_bytes()
assert (w/'frame-plain.txt').read_bytes()==(w/'frame-asan.txt').read_bytes()
rows=(w/'frame-plain.txt').read_text().splitlines()
assert rows[:4]==rows[5:9] and rows[4]=='vm=0 waiting=1 roles=3' and rows[9]=='vm=1 waiting=1 roles=3' and len(rows)==11
for i in range(4):
    assert rows[i]==f'host={17050+50*i} generation={1+i} phases=4 scans=2 duplicate=0 actorTick={17100 if i else 0} actorFrame=0 revision={2 if i else 0}'
bank=json.loads((w/'bank-plain.json').read_bytes())
order=bank['read_order']
summary=bank['summary']
assert len(order)==875 and order[-263:]==order[-526:-263]==order[-789:-526]
assert len(set(order[-263:]))==len(bank['resources'])==263
assert sum(x['bytes'] for x in bank['resources'].values())==1475285
assert summary[0].startswith('profile=training prefix=1 threads=1 init=1 state=1 cohort=1')
assert summary[1].startswith('profile=us_intro prefix=0 threads=0 init=0 state=0 cohort=0')
assert summary[2].startswith('profile=pathfinder prefix=1 threads=0 init=0 state=0 cohort=0')
for name,line in zip(['cold','prior'],summary[3:5]):
    assert line==f'mode={name} reads=263 cells=263 borrowed=107 owned=156 authored=185 warm=0'
r['comparisons']={'clip_set':aggregate(bank['resources']),'clip_bytes':1475285,'ordered_reads':pin('\n'.join(order[-263:]).encode()),'summary':summary,'r237_per_backend_frames':4,'r237_per_backend_duplicates':4,'direct_record_final_tick':17100,'last_host_time':17200,'actor_frame_generation':0}
print('Matched resource order, clock and open/closed owner checks')
assert (w/'ABI_CHECKED.txt').read_text().strip()=='PASS configured GAME ABI=82 paired location request=64 result=112 point=28 calls=0'
assert (w/'ABI_PAIR.txt').read_text().strip()=='GAME=82 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0'
for name in ['../iteration-0418/human.atr','../iteration-0418/other.atr','../iteration-0418/scripted.txt']+['../iteration-0419/'+str(n)+'.bin' for n in (887,888,889,899,900)]:
    r['inputs'][name]=pin((w/name).read_bytes())
    ref=json.loads((w.parent/('iteration-0418' if name.endswith('.txt') else 'iteration-0419')/'BUILD_INPUTS.json').read_bytes())['inputs']
    assert r['inputs'][name]==ref[name if name.endswith('.atr') else Path(name).name]
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['base.inc','banks.inc','routes.inc','bank.c','bank.cmd','bank-plain.json','bank-asan.json','frame.c','vm.c','vehicle-head.inc','vehicle-tail.inc','inspectB.c','frame.cmd','frame-plain.txt','frame-asan.txt','final.cmd','../iteration-0386/location_abi_probe.c','../iteration-0417/check_abi82.c','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['game-bank/bin/qagamex86.dll','../iteration-0335/weapon-observer-cgame/bin/cgamex86.dll','../iteration-0417/check_abi82.exe','abi.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(r['artifacts']['game-bank/bin/qagamex86.dll'])
write(w/'BUILD_INPUTS.json',r)
