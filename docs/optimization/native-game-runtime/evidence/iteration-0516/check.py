from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0516').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","scan.py","SITES.json","original.py","ORIGINAL.json","api.inc","params.inc","session.inc","frame.inc","actor.inc","graph.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","cases.py","CASES.json","fixture.py","matrix.inc","observer.inc","parts.json","objects.json","assets.json","probe.cmd","plain-clips.json","plain.txt","routes.py","route.cmd","path.inc","plain-path.txt","plain-path-clips.json","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
samples=runpy.run_path(str(where/'cases.py'),run_name='verify')
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
routes=runpy.run_path(str(where/'routes.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0518',parent='21e3553611139f07153fc95ca1538be77cb0f2f0',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==8 and len(compiled)==1938
assert len(read(w/'objects.json'))==57
assert read(w/'assets.json')==read(ev/'iteration-0513/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
sites=read(w/'SITES.json')
assert sites['scripts']==809 and len(sites['paths'])==31 and sites['forms']==16 and sites['stats']==dict(allowedstances=107,isstanceallowed=38)
original=read(w/'ORIGINAL.json')
assert original['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577' and original['summary']==dict(total=359,errors=12,setters=47,routes=78,occupied=205)
assert len(original['rows'])==359 and original['methods']==dict(allowedstances=0x200682B0,isstanceallowed=0x200683A0)
assert [original[k] for k in ('engine','api')]==[read(ev/'iteration-0512/REFERENCE.json')[k] for k in ('engine','api')]
r['generated']={f:pin((w/f).read_bytes()) for f in ('route_map.c','route_actor.c','route_stage.c','routes_vfs.py','route.rsp','map.c','probe.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','trace.inc','vfs.py','objects.rsp','objects.json','parts.json')}
for n,f in [(515,'BUILD_INPUTS.json'),(506,'stage.c'),(504,'SORT.json'),(513,'parts.json'),(512,'REFERENCE.json'),(508,'REFERENCE.json'),(500,'original.py'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py'),(420,'compiler.py')]:
    p=ev/f'iteration-{n:04d}'/f
    q=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert q==read(p.parent/'MANIFEST.json')['files'][f]
    r['tools'][f'{n}/{f}']=q
r['tools']['E0081']=pin((ev/'iteration-0079/original-getfloat-contract.json').read_bytes().replace(b'\r\n',b'\n'))
def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            elif entry==Path('tools/tests/xanim_commands_test.c').resolve():local['tools/tests/xanim_commands_test.c']=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local

for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==4,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','stance-vm.inc','stance-session.inc','stance-descriptor.inc','stance-profile.h','g_cod1_r243_stance.inc','cod1_actor_path_stance14.h','samples.inc','trace.inc','matrix.inc','observer.inc'}
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==174 and lines[-1]=='PASS 86',lines[-2:]
    matrix={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',lines[0])}
    assert matrix['stores']==sum(len(x['stores']) for x in original['rows'])
    assert matrix['rows']==359 and matrix['paths']==78 and matrix['occupied']==205 and matrix['bounds']==5
    assert matrix['old_payload']>matrix['frame']
    runs=lines[1:-1:2];observations=lines[2:-1:2]
    assert len(runs)==86 and len(observations)==86
    counters=Counter()
    for i,(sample,line,v) in enumerate(zip(samples['cases']*2,runs,observations)):
        tag,success,count,fault=[sample[k] for k in ('name','ok','count','fault')]
        row=original['rows'][samples['calls'][sample['first']]]
        early=not success and not fault and not row['setter']
        expected=(1,4) if fault==3 else (success,3 if success else 5)
        assert line.startswith(f'vm={i//43} case={i%43} name={tag} rc={expected[0]} state={expected[1]} reason='),line
        vals={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
        assert v.startswith('observed name='+tag+' ')
        assert vals['fault']==fault and vals['injected']==int(fault>0)
        assert vals['calls']==count-early and vals['same']==(count-early if not fault else 0)
        assert vals['copies']==(count-early)*5 and vals['repeated']==(count if success else 0)
        if fault in (2,3,4,7,8,10,12,13):assert vals['checks']>0
        assert vals['malloc']==0
        counters.update(vals)
    assert counters['calls']==184 and counters['same']==140 and counters['repeated']==128
    clips=read(w/(name+'-clips.json'))
    assert clips==dict(read(ev/'iteration-0488/plain-clips.json'),cases=86),clips
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==4 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=86,source_script_paths=31,authored_sites=145,
    original=original['game'],original_calls=359,original_errors=12,components=matrix,
    calls=counters['calls'],compared=counters['same'],accepted=counters['repeated'],
    copied_refusals=counters['copies'],repeat_refusals=counters['repeated'],faults=44,
    map_checks_inside_host=counters['checks'],early_invalid_query_refusals=6,
    entity_host_malloc_calls=counters['malloc'],retired_main_no_wait=4,exact_slot_reuse=4,
    real_actor_allocation=True,vm_scope=True,instrumented_tu=4,other_game_objects=57,
    risk='Controlled roots and route nodes. Physical path selector checked separately from VM. No accepted graph pin, occupied node or six-point playback claim.',
    live_activation=False)
r['paths']={}
for name in ('plain','asan'):
    k=name+'-path'
    folder=w/k
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==3
    combined=deps([*items,w/name/'deps/gsc_fixture.c.json',w/name/'deps/gsc_session.c.json'])
    for file,v in combined.items():
        if '/candidate-src/' in file:assert compiled[file.split('/candidate-src/')[1]]==v,file
    assert {Path(p).name for p in combined}>={'route_actor.c','route_stage.c','route_map.c','gsc_fixture.c','gsc_session.c','g_cod1_node_graph_stage.inc','g_spawn.c','g_cod1_entity_host.c','g_cod1_r243_stance.inc','stance-session.inc','stance-vm.inc','path.inc'}
    write(w/(k+'-inputs.json'),combined)
    logs={p.name:pin(p.read_bytes())for p in folder.glob('*.log')}
    for p in folder.glob('*.log'):
        v=p.read_bytes()
        assert b'error C' not in v and b'error LNK' not in v and b'C4013' not in v and b'C4098' not in v
    out=(w/(k+'.txt')).read_bytes();lines=out.decode().splitlines()
    assert len(lines)==55 and lines[-1]=='PASS 18'
    for i in range(18):
        row=i%9;ok=int(not row)
        assert lines[i*3].startswith(f'vm={i//9} case={row} rc={ok} state={3 if ok else 5} reason=')
        assert lines[i*3+1]==f'observed calls={12 if ok else 1} changed={int(row==4)} malloc=0'
        assert lines[i*3+2]==f'resources={12 if ok else int(row<6)} retired=1'
    clips=read(w/(k+'-clips.json'))
    assert clips==dict(read(ev/'iteration-0488/plain-clips.json'),cases=18)
    r['paths'][name]=dict(objects={p.name:pin(p.read_bytes())for p in folder.glob('*.obj')},
        inputs=aggregate(combined),count=len(combined),clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(out),logs=logs)
    assert len(r['paths'][name]['objects'])==3
    print(k,len(combined))
for k in ('inputs','output','clips'):assert r['paths']['plain'][k]==r['paths']['asan'][k]
r['observed'].update(path_sessions=18,path_calls=40,path_accepted=24,path_faults=16,path_resource_checks=34,
    path_host_malloc=0,path_retires=18,path_instrumented_tu=5,path_other_game_objects=56,
    path_resource=routes['model']['sorted'],path_order=routes['model']['order'],
    risk='Controlled script roots, two-point inputs, registry publication and resource callback. Real gameplay graph creation, positive occupied node +40 and six-point playback pending.')
files={k.lower():v for k,v in compiled.items()}
source={'changed':{k.lower():v for k,v in changes.items()},
        'revision_headers':read(ev/'iteration-0449/BUILD_INPUTS.json')['source']['revision_headers']}
r.update(targets={},inputs={},artifacts={})
r['inputs']['build_proposal_game.py']=pin((ev/'iteration-0101/build_proposal_game.py').read_bytes())
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
used=set()
for k,digest in source['revision_headers'].items():
    assert pin((s/k).read_bytes())==digest==files['src/game/q_shared.h']
for name in ['game']:
    dest=w/'game-fields'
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
            if local=='src/game/q_shared.h':assert (s/actual).read_bytes()==(s/local).read_bytes()
            if actual not in seen:
                digest=pin((s/actual).read_bytes())
                if all(local not in {x.lower() for x in hset.keys()} for hset in sets.values()):
                    assert pin(path.read_bytes())==digest
                seen[actual]=digest
            if actual in source['changed']:
                assert seen[actual]==source['changed'][actual]
                used.add(actual)
    assert not groups,groups
    if name in ('game','cgame'):assert 'src/game/bg_cod1_prone_pitch.h' in seen and 'src/game/bg_public.h' in seen
    if name=='wolf':assert 'src/client/cl_cod1_stance.h' in seen
    log=b'\n'.join(p.read_bytes() for p in sorted(obj.glob('*.log')))
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    r['targets'][name]={'tu':len(list((obj/'dependencies').glob('*.json'))),'local_inputs':len(seen),
                        'revision_aware_inputs':aggregate(seen),'warnings':log.count(b'warning C')}
    write(w/(name+'-inputs.json'),seen)
    print(name,r['targets'][name]['tu'],len(seen),r['targets'][name]['warnings'])
assert set(source['changed'])==used
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[85,61]
r['artifacts']['qagamex86.dll']=pin((w/'game-fields/bin/qagamex86.dll').read_bytes())
r['artifacts']['cgamex86.dll']=pin((w.parent/'iteration-0499/final/bin/cgamex86.dll').read_bytes())
assert r['artifacts']['cgamex86.dll']==scope['b']['artifacts']['cgamex86.dll']
for binary in ('WolfSP.exe','uix86.dll'):
    r['artifacts'][binary]=pin((prior/'pair/bin'/binary).read_bytes())
    assert r['artifacts'][binary]==base['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert r['targets']['game']['local_inputs']==b['targets']['game']['local_inputs']
assert b'#define COD1_STATE_PROTOCOL 60 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=60
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_utils.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])
