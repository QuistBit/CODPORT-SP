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
aggregate=scope['old']['inputs']['aggregate']
compiled=scope['compiled']
base=scope['base']
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ['QUESTION.txt','fixture.py','evaluate.inc','collect.inc','check.py','plain.txt','plain-clips.json','pose.json']:
    assert scope['text'](w/name)==scope['text'](where/name)
for name in ['client.c','fixture.py','consumer.json','BUILD_INPUTS.json']:
    assert get(name)==scope['text'](prev/name)
prev=scope['old']['prev']
get=scope['old']['get']
for name in ['ABI_GAME.txt','ABI_PAIR.txt','BUILD_INPUTS.json','objects.json','ranges.json','parts.json']:
    assert get(name)==scope['text'](prev/name)
assert pin((prev/'game-fields/bin/qagamex86.dll').read_bytes())==base['artifacts']['qagamex86.dll']
assert read(prev/'objects.json')=={p.name:pin(p.read_bytes()) for p in (prev/'game-fields/obj/game').glob('*.obj') if p.stem!='g_cod1_entity_host'}
assert len(read(prev/'objects.json'))==59
r=dict(experiment='E0500',parent='e318bc9ef6c72bfaf390b7ccbee15be6d0283656',source=dict(before=base['source']['after'],after=base['source']['after'],changes={}),
       components={},reuse='E0498',objects=base['objects'],abi=base['abi'],protocol=base['protocol'],artifacts=base['artifacts'])
r['reader_sources']={}
for key,start,end in [('cgame/cg_main.c',71,78),('cgame/cg_snapshot.c',391,397),('cgame/cg_view.c',1647,1653),
                      ('cgame/cg_cod1_shared_unmounted.inc',1,44),('game/gsc_host/g_cod1_shared_dobj.inc',141,152),
                      ('server/sv_cod1_shared_dobj.inc',249,330),('server/sv_init.c',986,986),
                      ('cgame/cg_main.c',434,436),('client/cl_cgame.c',1164,1171),
                      ('cgame/cg_cod1_unmounted_actor.inc',111,121),('qcommon/cod1_xanim_instance.h',338,369),
                      ('game/gsc_host/g_cod1_actor_xanim.inc',176,191),
                      ('game/gsc_host/g_cod1_actor_source_pose.inc',1,34),
                      ('game/gsc_host/g_cod1_actor_unmounted_publisher.inc',150,174),
                      ('cgame/cg_cod1_face_unmounted_actor.inc',350,366),('cgame/cg_cod1_face_unmounted_actor.inc',417,420)]:
    path='src/'+key
    data=(scope['s']/path).read_bytes()
    assert pin(data)==compiled[path]
    r['reader_sources'][path+":"+str(start)]=[start,end,pin(b''.join(data.splitlines(keepends=True)[start-1:end]))]
r['consumer']=read(w/'pose.json')
r['generated']={name:pin((w/name).read_bytes()) for name in ['probe.cmd','vfs.py','compare.inc','filesystem.inc','map.c','server.c','client.c','pose.inc','consumer.inc','render.inc']}
r['base_manifest']=pin((scope['d']/'MANIFEST.json').read_bytes().replace(b'\r\n',b'\n'))
# Join by slot only. The first client message has no generation or epoch.
import re
archive=ev/'iteration-0420'
data=read(archive/'LIVE.json')
assert pin((archive/'LIVE.json').read_bytes().replace(b'\r\n',b'\n'))==read(archive/'MANIFEST.json')['files']['LIVE.json']
p=Path('build/native-campaign-runtime')/data['trial']
for name,sha in data['proof'].items():
    assert pin((p/name).read_bytes())['sha256']==sha
modules=read(p/'report.json')['loaded_modules']['modules']
mod=next(m for m in modules if Path(m['path']).name=='cgamex86.dll')
dll=Path(mod['path']).read_bytes()
assert pin(dll)['sha256']==mod['sha256']==data['loaded']['cgamex86.dll'] and b'[378 client arrived]' in dll
log=(p/'profile/main/console.log').read_bytes()
arrivals=[(int(a),int(t)) for a,t in re.findall(rb'\[378 client arrived\] owner=(\d+) tick=(\d+)',log)]
assert b'[378 source render]' not in log and b'[378 source pose]' not in log
rows=[x.split() for x in (p/'stderr.log').read_text(errors='replace').splitlines() if x.startswith('[E0422] ')]
moves=[x for x in rows if x[1]=='move' and x[7]=='1087']
observed=[]
for move in moves:
    slot=int(move[3])
    first=[t for a,t in arrivals if a==slot]
    assert first==[2100]
    cmds=[x for x in rows if x[1]=='anim' and x[3:7]==move[3:7] and x[7]=='1186']
    assert [int(x[9]) for x in cmds[:2]]==[229,273]
    assert int(cmds[0][2])==int(move[2]) and int(cmds[1][2])-int(move[2])==1450
    observed.append(dict(slot=slot,first_client_tick=first[0],vm_229=int(cmds[0][2]),vm_273=int(cmds[1][2])))
assert len(observed)==len({a['slot'] for a in observed})==7
r['archive']=dict(source='E0422',proof=data['proof'],cgame=mod['sha256'],join='slot only, distinct clock domains',
                  markers=observed,transition_wire_version_verified=False)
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
    assert {Path(p).name for p in local}>={'collect.inc','evaluate.inc','pose.inc','cg_cod1_face_resource40.inc','cg_cod1_source_pose.inc',
        'cod1_actor_source_pose_profile14.h','cod1_xanim_pose.h','source_pose_wire.h','cod1_actor_dobj_pose14.h','cod1_actor_prone_pose_apply14.h',
        'client.c','cg_local.h','consumer.inc','render.inc','cg_cod1_shared_binding.inc','cg_cod1_shared_pose_rows.h','cod1_shared_dobj_transfer.h','cod1_shared_dobj_clock.h','server.c','publish.inc','send.inc','sv_cod1_shared_api.h','sv_cod1_client_clock.h','sv_cod1_dobj_pool.h','sv_cod1_model_collision.h','server.inc','history.inc','frame.inc','cod1_dobj_topology.h','cod1_model_resource.h','g_cod1_shared_dobj.inc','cod1_shared_dobj_export.h','g_cod1_actor_spatial.inc','g_cod1_actor_dobj.inc','probe.c','map.c','compare.inc','g_cod1_actor_reserve.inc','g_cod1_actor_notify_names.inc','g_cod1_actor_active_prone.inc','g_cod1_actor_look_host.inc','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc',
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
        for fault in (0,4,7):
            assert next(trace)==f'vm={wide} case=3 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=4 accepted=4 invokes=4 injected=0 rc=1 state=3 reason='
            for slot,n in [(144,10),(145,6)]:assert next(trace)==f'catalog {slot} {n} 263 6 1 219'
            mode=1
            ends=0 if fault==4 else len(str(mode))
            fails=int(fault==7)
            ready=int(fault==0)
            current=int(fault==0)
            hot=ready*current
            assert next(trace)==f'publish {wide} {fault} 3 1 {mode} {ends} {fails} {ready} {current} {hot} {12 if fault==4 else 8}'
            for side in ([0,1] if hot else [1] if fault==4 else [0]):
                assert next(trace)=='base 73 0 1 10 49'
                assert next(trace)=='active 73 73 97280 60'
                tail='-1 -1 -1 -1 -1 -1' if fault==4 else '97 97 -1 -1 -1 -1' if side else '97 97 2 87 2 87'
                assert next(trace)==f'pose {wide} {fault} {side} 219 98 {tail}'
            sample={0:'13 13 2 69',4:'2 2 1 58',7:'8 8 1 61'}[fault]
            assert next(trace)==f'sample {wide} {fault} {sample}'
            if fault!=4:
                for count in ([10,6] if hot else [10]):
                    for client in (0,1):
                        if not fault:
                            for node in ([254,284,282,255,273] if count==10 else [254,255,273]):
                                inSource=int(node not in (282,284))
                                assert next(trace)==f'outside {client} {count} {node} {inSource} {-1 if inSource else node-1}'
                        valid=1
                        nonzero=valid*(8 if count==10 else 6)
                        missing=valid*(5 if count==10 else 3)
                        assert next(trace)==f'projection {client} {count} {valid} {valid} {6*valid} 1 {nonzero} {missing} {valid} 0 0 60'
            stats='4 4 5 0 3 2 0 2 0' if hot else {
                  4:'0 0 0 0 0 0 0 0 0',
                  7:'1 2 3 0 1 1 1 0 0'}[fault]
            assert next(trace)==f'client {wide} {fault} {hot} {stats}'
    assert next(trace,None) is None
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),resources=read(w/(name+'-clips.json')))
    resources=result['resources']
    prior=base['components']['plain']['resources']
    assert resources['cases']==6 and resources['clips']==prior['clips']
    assert resources['reads']==[340,333,332]*2 and resources['unique']==270
    a,b,c=resources['extra']
    assert a[:8]==c[:8]==b[:8] and a[6:8]==prior['extra'][0][2:]
    assert b[8:12]==a[2:6] and a[:2]==prior['extra'][0][:2]
    result['resources']=dict(cases=6,clips=resources['clips'],unique=270,reads=resources['reads'],order=aggregate(resources))
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','resources'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(cases_per_mode=6,vm_invokes=24,model_builds=12,wire_equal_dense_sparse=12,
    catalog_names_per_body=263,pose_bindings=8,shared_history_equal_to_packet=6,shared_history_after_failed_end=2,
    wire_without_sidecar=2,profile_trees=46,profile_skeletons=46,generation_change_during_read=4,stale_wire_refusals=8,
    leaf=273,resource=219,full_bones=98,base_bones=73,missing_static_clips=10,static_clip_count=49,
    controlled_simulation_and_export=True,actual_game_body_publisher=False,live_release_permission=False,client_rendered=False)
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])
