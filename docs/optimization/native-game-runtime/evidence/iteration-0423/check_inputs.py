from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0423').resolve()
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
assert len(source['changed'])==4 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='2add8bfeab96f0649e73166aa4c789bf7ae60608c0a33c8d6a56196a898f59a5'
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
r={'experiment':'E0425','parent':'b1b367c099db8c56715680e3ebcee265f1e0d12c','source':source,
   'targets':{},'components':{},'inputs':{},'artifacts':{}}
used=set()
for name in ['game']:
    dest=w/'game-record'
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
assert lines[-1]=='checked_in_callback=12 tokens=186',lines[-1]
mid=(len(lines)-1)//2
assert [s[4:] for s in lines[:mid]]==[s[4:] for s in lines[mid:-1]]
for v in [0,1]:
    rows=[s for s in lines if s.startswith('vm='+str(v))]
    assert len(rows)==66
    for n,line in enumerate(rows):
        assert line.startswith(f'vm={v} case={n} ok={int(n in (0,1,13,14,20,65) or 33<=n<=40 or 49<=n<=57)} '),line
import struct
trace=json.loads((w/'TRACE.json').read_bytes())
assert len(trace['cases'])==8
def bits(vals):
    return struct.pack('<15f',*map(float,vals))
for k,row in enumerate(trace['cases']):
    assert (row['leaf'],row['goal'],row['stop'])==(3+(k>=4),.5 if k&2 else 0,bool(k&1))
    leaf,parent=row['after']
    expected=bits([leaf[0],-1 if leaf[1]==65535 else leaf[1],*leaf[2:],parent[0],*parent[6:]])
    samples=[s.split() for s in lines if s.startswith(f'vector {k} ')]
    assert [bits(s[2:17]) for s in samples]==[expected]*2,k
    assert all(s[17:]==['alloc=3','bytes=149616','edits='+str(1 if k&2 else 2)] for s in samples)
ref=Path('docs/optimization/native-game-runtime/evidence/iteration-0412/uninterrupted.json')
prior=json.loads(ref.read_bytes())
assert prior['events'][-2:]==[[134,i,prior['owner'],42,64] for i in [0,1]]
assert prior['no_waiter_lookup_ticks'][-2:]==[134,134]
for num in [56,57]:
    for j in [0,1]:
        assert sum(s.startswith(f'advance={num} round={j} resume={1-j} count={int(j==0 or num==57)} ') for s in lines)==2
r['comparisons']={'per_vm_cases':66,'native_leaf_parent_vectors':8,'components_per_vector':15,'untouched_nonloop_reference':pin(ref.read_bytes().replace(b'\r\n',b'\n'))}
print('Matched x86 values and preserved end packet multiplicity')
assert (w/'ABI_CHECKED.txt').read_text().strip()=='PASS configured GAME ABI=82 paired location request=64 result=112 point=28 calls=0'
assert (w/'ABI_PAIR.txt').read_text().strip()=='GAME=82 CGAME=59 player=1544 usercmd=40 bad_sizes=4 syscalls=0'
for name in ['../iteration-0418/human.atr','../iteration-0418/other.atr','../iteration-0418/scripted.txt']+['../iteration-0419/'+str(n)+'.bin' for n in (887,888,889,899,900)]:
    r['inputs'][name]=pin((w/name).read_bytes())
    ref=json.loads((w.parent/('iteration-0418' if name.endswith('.txt') else 'iteration-0419')/'BUILD_INPUTS.json').read_bytes())['inputs']
    assert r['inputs'][name]==ref[name if name.endswith('.atr') else Path(name).name]
for path in ['tools/windows-x86.json','tools/windows-headers.json']:
    r['inputs'][path]=pin((s/path).read_bytes())
for path in ['common.inc','types.inc','ops.inc','controller.inc','frame.inc','record.inc','loco.inc','sparse.inc','mutate.inc','decode.inc','clock-source.inc','physical.c','integrate.c','inspectB.c','join.cmd','final.cmd','joined-plain.txt','joined-asan.txt','../iteration-0386/location_abi_probe.c','../iteration-0417/check_abi82.c','ABI_PAIR.txt','ABI_CHECKED.txt']:
    r['inputs'][path]=pin((w/path).read_bytes())
for path in ['game-record/bin/qagamex86.dll','../iteration-0335/weapon-observer-cgame/bin/cgamex86.dll','../iteration-0417/check_abi82.exe','abi.exe','joined-plain/test.exe','joined-asan/test.exe']:
    r['artifacts'][path]=pin((w/path).read_bytes())
print(r['artifacts']['game-record/bin/qagamex86.dll'])
write(w/'BUILD_INPUTS.json',r)
