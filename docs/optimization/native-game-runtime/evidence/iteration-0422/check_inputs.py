from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0422').resolve()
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
assert len(source['changed'])==10 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='f58113a36a06b42c9437ec27aad2fedcf11f8683a8f3593501b4a631be62e105'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0424','parent':'90d60448a5f43d8566815772191aba75146230a7','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['game']:
    dest=w/'game-exit'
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
extract=Path(__file__).parent/'extract.py'
exec(extract.read_text(encoding="utf-8-sig"),{'__name__':'verify'})
for k,n in [('joined-plain',4),('joined-asan',4)]:
    inputs={}
    deps=list((w/k/'deps').glob('*.json'))
    assert len(deps)==n
    for p in deps:
        data=json.loads(p.read_bytes())['Data']
        for a in [data['Source'],*data['Includes']]:
            path=Path(a)
            if path.is_relative_to(w):
                inputs[path.relative_to(w).as_posix()]=pin(path.read_bytes())
    assert {'integrate.c','inspectb.c','physical.c','types.inc','common.inc','ops.inc','record.inc','frame.inc',
            'candidate-src/src/game/cod1_gsc/gsc_fixture.c',
            'candidate-src/src/game/cod1_gsc/gsc_session.c',
            'candidate-src/src/game/gsc_host/g_cod1_actor_clone_storage45.h',
            'candidate-src/src/game/gsc_host/g_cod1_face_frame_workspace45.h'}<=inputs.keys(),list(inputs)[:7]
    for path in source['changed']:
        if path.startswith('src/game/cod1_gsc/'):assert inputs['candidate-src/'+path]==source['changed'][path]
    log=(w/k/'compile.log').read_bytes()
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log and b'error LNK' not in log
    r['components'][k]={'tu':len(deps),'local_inputs':len(inputs),'inputs':aggregate(inputs),'warnings':log.count(b'warning C')}
    write(w/(k+'-inputs.json'),inputs)
assert r['components']['joined-plain']==r['components']['joined-asan']
print(r['components']['joined-plain'])
assert (w/'joined-plain.txt').read_bytes()==(w/'joined-asan.txt').read_bytes()
lines=(w/'joined-plain.txt').read_text().splitlines()
assert len(lines)==199 and lines[-1]=='checked_in_callback=12 tokens=142',lines[-1]
assert [s[4:] for s in lines[:99]]==[s[4:] for s in lines[99:198]]
for v in [0,1]:
    rows=[s for s in lines if s.startswith('vm='+str(v))]
    assert len(rows)==55
    for n,line in enumerate(rows):
        assert line.startswith(f'vm={v} case={n} ok={int(n in (0,1,13,14,20) or 33<=n<=40 or n>=49)} ')
assert lines.count('frame=20 late=2 record=2 tree=3 alloc=1')==2
assert lines.count('frame=21 late=2 record=0 tree=2 alloc=1')==2
import struct
trace=json.loads((w/'TRACE.json').read_bytes())
turns=json.loads((w/'EXIT.json').read_bytes())
assert len(trace['cases'])==5 and len(turns)==2
def bits(vals):
    return struct.pack('<ffHH8f',*vals[:2],*map(int,vals[2:4]),*vals[4:])
for n,row in zip([33,34,35,36,50],trace['cases']):
    after=row['after']
    expected=bits(after[row['leaf']][2:]+after[1][6:])
    samples=[bits(list(map(float,s.split()[2:]))) for s in lines if s.startswith('sample '+str(n)+' ')]
    assert samples==[expected,expected],(n,samples,expected)
    assert row['before'][7-row['leaf']]==after[7-row['leaf']]
    assert after[row['leaf']][0]==(43 if n==50 else 0)
    if n!=50:assert row['observations'][0]['args']==[row['leaf'],0x3f800000,0x3e4ccccd,0x3f800000,0,0]
for n,row in enumerate(turns,50):
    assert [z['live'] for z in row['calls']]==[True,False]
    expected=f"exit={n} callbacks=2 consumed=1 retained=0 top={row['after']['top']} force={row['flags']} cell={row['cell774']}"
    assert lines.count(expected)==2
assert lines.count('exit=52 callbacks=1 consumed=0 retained=1 top=1 force=0 cell=13')==2
assert lines.count('exit=53 callbacks=2 consumed=0 retained=0 top=1 force=0 cell=13')==2
r['comparisons']={'per_vm_cases':55,'native_leaf_parent_vectors':5,'components_per_vector':12,'native_state_transitions':2}
print('Matched x86 values and state callback order')
assert (w/'ABI_CHECKED.txt').read_text().strip()=='PASS configured GAME ABI=82 paired location request=64 result=112 point=28 calls=0'
assert (w/'ABI_PAIR.txt').read_text().strip()=='GAME=82 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0'
for name in ['../iteration-0418/human.atr','../iteration-0418/other.atr','../iteration-0418/scripted.txt']+['../iteration-0419/'+str(n)+'.bin' for n in (887,888,889,899,900)]:
    r['inputs'][name]=pin((w/name).read_bytes())
    ref=json.loads((w.parent/('iteration-0418' if name.endswith('.txt') else 'iteration-0419')/'BUILD_INPUTS.json').read_bytes())['inputs']
    assert r['inputs'][name]==ref[name if name.endswith('.atr') else Path(name).name]
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['common.inc','types.inc','ops.inc','controller.inc','frame.inc','record.inc','physical.c','integrate.c','inspectB.c','join.cmd','final.cmd','joined-plain.txt','joined-asan.txt','../iteration-0386/location_abi_probe.c','../iteration-0417/check_abi82.c','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['game-exit/bin/qagamex86.dll','../iteration-0335/weapon-observer-cgame/bin/cgamex86.dll','../iteration-0417/check_abi82.exe','abi.exe','joined-plain/test.exe','joined-asan/test.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(r['artifacts']['game-exit/bin/qagamex86.dll'])
write(w/'BUILD_INPUTS.json',r)
