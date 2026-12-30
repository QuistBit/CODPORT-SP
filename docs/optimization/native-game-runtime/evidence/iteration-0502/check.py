from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0502').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","pose_decl.inc","pose_transfer.inc","build.cmd","fixture.py","check_pose.inc","ABI_GAME.txt","ABI_PAIR.txt","check.py","plain.txt","ranges.json","source.json"]:
    assert text(w/name)==text(where/name)
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0504',parent='b331103c2a3b9993e57e86c7a5f23a4f5f8e1767',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==8
reuse=fixture['prior']
reuse(496,'fixture.py')
runpy.run_path(str(ev/'iteration-0496/fixture.py'),run_name='verify')
parts=json.loads(reuse(496,'parts.json'))+json.loads(reuse(496,'ranges.json'))
parts=[t for t in parts if t[0]!='../../server/sv_main.c']+read(w/'ranges.json')
for f,a,z,p in parts:
    q=(s/'src/game/gsc_host'/f).resolve()
    k=q.relative_to(s).as_posix()
    assert pin(q.read_bytes())==compiled[k]
    assert pin(b''.join(q.read_bytes().splitlines(keepends=True)[a-1:z]))==p
r['source_ranges']=len(parts)
ref=json.loads(reuse(501,'REFERENCE.json'))
pair=json.loads(reuse(500,'REFERENCE.json'))['pair']
assert pair['first']['cells']==ref['cases'][0]['final']
assert pair['calls']==[24,17,17] and pair['later_time']==17075 and pair['first']['time']==17050
r['generated']={f:pin((w/f).read_bytes()) for f in ('check_pose.inc','controller.h','pair.inc','publish.inc','probe.c','server.c','map.c','exercise.inc','cases.inc','compare.inc','vfs.py','probe.cmd','objects.rsp')}
assert read(w/'objects.json')=={p.name:pin(p.read_bytes()) for p in (w/'game-fields/obj/game').glob('*.obj') if p.stem!='g_cod1_entity_host'}
r['objects']=aggregate(read(w/'objects.json'))
for n,f in [(501,'REFERENCE.json'),(501,'exercise.inc'),(501,'BUILD_INPUTS.json'),(500,'controller.h'),(500,'REFERENCE.json'),(472,'REFERENCE.json'),(499,'BUILD_INPUTS.json'),(496,'BUILD_INPUTS.json'),(496,'fixture.py'),(496,'compare.inc')]:
    r['tools'][f'{n}/{f}']=pin(reuse(n,f).encode())
def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local

for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==3
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'check_pose.inc','pair.inc','controller.h','cases.inc','exercise.inc','g_cod1_pose_ground.inc','server.c','publish.inc','send.inc','sv_cod1_shared_api.h','sv_cod1_client_clock.h','sv_cod1_dobj_pool.h','sv_cod1_model_collision.h','server.inc','history.inc','frame.inc','cod1_dobj_topology.h','cod1_model_resource.h','g_cod1_shared_dobj.inc','cod1_shared_dobj_export.h','g_cod1_actor_spatial.inc','g_cod1_actor_dobj.inc','probe.c','map.c','compare.inc','g_cod1_actor_reserve.inc','g_cod1_actor_notify_names.inc','g_cod1_actor_active_prone.inc','g_cod1_actor_look_host.inc','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc',
        'g_cod1_entity_host.c','g_cod1_actor_generic_host.inc','g_cod1_actor_clone_storage45.h','g_cod1_actor_locomotion_resources.inc',
        'g_cod1_actor_immediate_host.inc','g_cod1_actor_registry.inc','cod1_actor_generic_metadata14.h','g_cod1_actor_xanim.inc','cod1_xanim_instance.h','cod1_actor_generic_tree14.h','cod1_actor_tree_clock14.h','g_cod1_actor_placed_init.inc'}
    log=(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==60
    trace=iter(lines)
    for wide in (0,1):
        for fault in range(6):
            assert next(trace)==f'vm={wide} case=3 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=4 accepted=4 invokes=4 injected=0 rc=1 state=3 reason='
            for j in [0,1]:
                n=ref['cases'][2*fault+j]['traces']
                assert next(trace)==f'pose {wide} {fault} {144+j} {n} {2*n+2} {9 if not fault and not j else 0}'
            nonzero=int(ref['cases'][2*fault+1]['final'][2]!=0)
            assert next(trace)==f'fields {wide} {fault} 1 {1+int(fault in [2,5])} 1 32 {nonzero} 0'
            mode=12 if fault in (2,5) else 1
            ends=0 if fault==4 else len(str(mode))
            fails=int(fault==2)
            ready=int(fault not in (2,4))
            current=int(fault not in (3,4))
            assert next(trace)==f'publish {wide} {fault} 3 1 {mode} {ends} {fails} {ready} {current} {ready*current} 4'
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),resources=read(w/(name+'-clips.json')))
    resources=result['resources']
    assert resources==fixture['base']['components']['plain']['resources']
    assert resources['reads']==[267]*12 and resources['unique']==266
    models=resources['models']
    assert len(models)==6 and len(models[0])==4 and models==[models[0]]*6
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','resources'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(mixed_sources=12,mixed_payload_bytes=48,pre_send_dispatches=12,snapshot_sends=16,raw_bytes_per_completion=24,delayed=2,additional_sends=4,controlled_rollback=6,controlled_swaps=12,retired_reads=12,two_time_pairs=2,timer_clears=10,poses=24,queries_on_success=158,interrupted=18,stale_key_checks=264,controlled_support=True,cases_per_mode=12,vm_invokes=48,body_model_builds=24,server_frame_callbacks=36,done_transfers=12,
    publish_dispatches=16,publication_end_calls_excluding_baseline=14,failed_end=2,replay_current_clock_unready=2,
    no_new_rows=2,sidecar_disabled=2,deferred_released=6,header_reused=6,reservations_after_release=192,
    controlled_simulation_and_export=True,actual_game_body_publisher=False,live_release_permission=False,client_rendered=False)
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
server=deps((w/'prod/deps').glob('*.json'))
for k,v in server.items():
    key=k.split('/candidate-src/')[1]
    assert v==compiled[key]
    if key.lower() in source['changed']:used.add(key.lower())
assert {Path(p).name for p in server}>={'server.h','sv_main.c','sv_game.c','g_public.h'}
log=(w/'prod/compile.log').read_bytes()
assert b'error' not in log and b'C4013' not in log
assert len(list((w/'prod/deps').glob('*.json')))==2
r['targets']['server']=dict(tu=2,local_inputs=len(server),inputs=aggregate(server),warnings=log.count(b'warning C'))
for n in ('sv_main.obj','sv_game.obj'):r['artifacts'][n]=pin((w/'prod'/n).read_bytes())
assert used==set(source['changed']),set(source['changed'])-used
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
assert r['targets']['game']['local_inputs']==fixture['base']['targets']['game']['local_inputs']+1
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
print(r['total_units'],r['warnings'],r['observed'])
