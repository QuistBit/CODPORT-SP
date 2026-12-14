from pathlib import Path
import runpy,hashlib,json
where=Path(__file__).parent
scope=runpy.run_path(str(where/'fixture.py'),run_name='verify')
w=scope['w'].resolve()
prev=scope['prev']
ev=scope['ev']
read=scope['read']
pin=scope['pin']
get=scope['get']
aggregate=scope['inputs']['aggregate']
compiled=scope['compiled']
base=scope['base']
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ['QUESTION.txt','fixture.py','client.c','retire.inc','check.py','plain.txt','plain-clips.json','consumer.json']:
    assert scope['text'](w/name)==scope['text'](where/name)
for name in ['ABI_GAME.txt','ABI_PAIR.txt','BUILD_INPUTS.json','objects.json','ranges.json','parts.json']:
    assert get(name)==scope['text'](prev/name)
assert pin((prev/'game-fields/bin/qagamex86.dll').read_bytes())==base['artifacts']['qagamex86.dll']
assert read(prev/'objects.json')=={p.name:pin(p.read_bytes()) for p in (prev/'game-fields/obj/game').glob('*.obj') if p.stem!='g_cod1_entity_host'}
assert len(read(prev/'objects.json'))==59
r=dict(experiment='E0499',parent='44e4c95a6701e2e50f4930981f2938bad7826477',source=dict(before=base['source']['after'],after=base['source']['after'],changes={}),
       components={},reuse='E0498',objects=base['objects'],abi=base['abi'],protocol=base['protocol'],artifacts=base['artifacts'])
r['reader_sources']={}
for key,start,end in [('cgame/cg_main.c',71,78),('cgame/cg_snapshot.c',391,397),('cgame/cg_view.c',1647,1653),
                      ('cgame/cg_cod1_shared_unmounted.inc',1,44),('game/gsc_host/g_cod1_shared_dobj.inc',141,152),
                      ('server/sv_cod1_shared_dobj.inc',249,330),('server/sv_init.c',986,986),
                      ('cgame/cg_main.c',434,436),('client/cl_cgame.c',1164,1171),
                      ('cgame/cg_cod1_unmounted_actor.inc',111,121),('qcommon/cod1_xanim_instance.h',338,369),
                      ('game/gsc_host/g_cod1_actor_xanim.inc',176,191)]:
    path='src/'+key
    data=(scope['s']/path).read_bytes()
    assert pin(data)==compiled[path]
    r['reader_sources'][path]=[start,end,pin(b''.join(data.splitlines(keepends=True)[start-1:end]))]
r['consumer']=read(w/'consumer.json')
r['generated']={name:pin((w/name).read_bytes()) for name in ['probe.cmd','vfs.py','compare.inc','filesystem.inc','map.c','server.c','consumer.inc','render.inc']}
r['base_manifest']=pin((scope['d']/'MANIFEST.json').read_bytes().replace(b'\r\n',b'\n'))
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
    assert len(items)==4
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'client.c','cg_local.h','consumer.inc','render.inc','cg_cod1_shared_binding.inc','cg_cod1_shared_pose_rows.h','cod1_shared_dobj_transfer.h','cod1_shared_dobj_clock.h','server.c','publish.inc','send.inc','sv_cod1_shared_api.h','sv_cod1_client_clock.h','sv_cod1_dobj_pool.h','sv_cod1_model_collision.h','server.inc','history.inc','frame.inc','cod1_dobj_topology.h','cod1_model_resource.h','g_cod1_shared_dobj.inc','cod1_shared_dobj_export.h','g_cod1_actor_spatial.inc','g_cod1_actor_dobj.inc','probe.c','map.c','compare.inc','g_cod1_actor_reserve.inc','g_cod1_actor_notify_names.inc','g_cod1_actor_active_prone.inc','g_cod1_actor_look_host.inc','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc',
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
    trace=iter(lines)
    for wide in (0,1):
        for fault in range(9):
            assert next(trace)==f'vm={wide} case=3 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=4 accepted=4 invokes=4 injected=0 rc=1 state=3 reason='
            mode=12 if fault in (2,5) else 1
            ends=0 if fault==4 else len(str(mode))
            fails=int(fault in (2,7))
            ready=int(fault not in (2,4,7))
            current=int(fault not in (3,4,6,7))
            hot=ready*current
            assert next(trace)==f'publish {wide} {fault} 3 1 {mode} {ends} {fails} {ready} {current} {hot} 4'
            if fault!=4:
                for count in ([10,6] if hot else [10]):
                    for client in (0,1):
                        if not fault:
                            for node in ([254,284,282,255,273] if count==10 else [254,255,273]):
                                inSource=int(node not in (282,284))
                                assert next(trace)==f'outside {client} {count} {node} {inSource} {-1 if inSource else node-1}'
                        valid=int(not(client and fault==8))
                        nonzero=valid*(8 if count==10 else 6)
                        missing=valid*(5 if count==10 else 3)
                        assert next(trace)==f'projection {client} {count} {valid} {valid} {6*valid} 1 {nonzero} {missing} {valid} 0 0 60'
            stats='4 4 5 0 3 2 0 2 0' if hot else {
                  2:'1 3 4 0 1 1 0 0 0',3:'3 2 3 0 1 1 1 0 0',4:'0 0 0 0 0 0 0 0 0',
                  6:'3 2 3 0 1 1 1 0 0',7:'1 2 3 0 1 1 1 0 0'}[fault]
            assert next(trace)==f'client {wide} {fault} {hot} {stats}'
    assert next(trace,None) is None
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),resources=read(w/(name+'-clips.json')))
    resources=result['resources']
    prior=base['components']['plain']['resources']
    assert resources['cases']==18 and resources['clips']==prior['clips']
    assert resources['reads']==[267]*18 and resources['unique']==266
    assert resources['extra']==[prior['models'][0]]*9
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','resources'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(cases_per_mode=18,vm_invokes=72,body_model_builds=36,server_frame_callbacks=54,done_transfers=18,
    publish_dispatches=22,publication_end_calls_excluding_baseline=20,failed_end=4,replay_current_clock_unready=2,
    pre_capture_retire=2,post_put_retire=2,sidecar_disabled=2,deferred_released=8,header_reused=8,
    first_endpoint_after_game_end=16,clock_steps=32,clock_inputs=24,current_borrow_new_slot=8,
    no_clock_projection_control=2,real_publish_old=14,real_publish_new=12,model_expired_after_handle_change=16,
    fixed50_omitted_273=True,source_projection_273=True,
    controlled_simulation_and_export=True,actual_game_body_publisher=False,live_release_permission=False,client_rendered=False)
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])
