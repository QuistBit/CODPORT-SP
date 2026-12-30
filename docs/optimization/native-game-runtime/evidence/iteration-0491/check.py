from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0491').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","server.c","ranges.json","fixture.py","compare.inc","assets.json","parts.json","objects.json","plain.txt","plain-clips.json","check.py"]:
    assert text(w/name)==text(where/name)
runpy.run_path(str(where/'fixture.py'),run_name='verify')
scope=runpy.run_path(str(ev/'iteration-0490/prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=w.parent/'iteration-0490'
compiled=scope['after']
b=read(ev/'iteration-0490/BUILD_INPUTS.json')
assert aggregate(compiled)==b['source']['after']
assert len(compiled)==1936
r=dict(experiment='E0493',parent='471fcf8129079359b0f2f71ee3bc1175388da508',source=dict(before=b['source']['after'],after=b['source']['after'],changes={}),components={},tools={})
for k in ('artifacts','abi','protocol'):
    r[k]=b[k]
r['reuse']='E0492'
for name in ('ABI_GAME.txt','ABI_PAIR.txt'):
    assert text(prev/name)==text(ev/'iteration-0490'/name)
for f,a,z,p in read(w/'ranges.json')+read(w/'parts.json'):
    q=(prev/'candidate-src/src/game/gsc_host'/f).resolve()
    k=q.relative_to(prev/'candidate-src').as_posix()
    assert pin(q.read_bytes())==compiled[k]
    assert pin(b''.join(q.read_bytes().splitlines(keepends=True)[a-1:z]))==p
r['source_ranges']=len(read(w/'ranges.json'))+len(read(w/'parts.json'))
assert read(w/'objects.json')=={p.name:pin(p.read_bytes()) for p in (prev/'game-fields/obj/game').glob('*.obj') if p.stem not in {'g_cod1_entity_host'}}

assert pin((prev/'game-fields/bin/qagamex86.dll').read_bytes())==b['artifacts']['qagamex86.dll']
r['objects']=aggregate(read(w/'objects.json'))
assert len(read(w/'objects.json'))==59
for name in ('assets.json','parts.json'):
    assert read(w/name)==read(ev/'iteration-0481'/name)
for f in ['iteration-0418/probe.c','iteration-0471/probe.c','iteration-0476/REFERENCE.json','iteration-0477/REFERENCE.json','iteration-0477/g_cod1_body_animation.h','iteration-0478/map.c','iteration-0490/BUILD_INPUTS.json','iteration-0490/prepare.py','iteration-0490/body_transfer.inc','iteration-0490/ABI_GAME.txt','iteration-0490/ABI_PAIR.txt','iteration-0449/BUILD_INPUTS.json','iteration-0458/BUILD_INPUTS.json','iteration-0481/BUILD_INPUTS.json','iteration-0481/assets.json','iteration-0481/parts.json']+['iteration-0480/'+name for name in ('probe.c','map.c','fixture.py','filesystem.inc','vfs.py','probe.cmd')]:
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    r['tools'][f]=entry
    assert entry==read(p.parent/'MANIFEST.json')['files'][p.name]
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
    assert {Path(p).name for p in local}>={'server.c','server.inc','history.inc','frame.inc','boundary.inc','g_cod1_shared_dobj.inc','cod1_shared_dobj_export.h','g_cod1_actor_spatial.inc','g_cod1_actor_dobj.inc','probe.c','map.c','compare.inc','g_cod1_actor_reserve.inc','g_cod1_actor_notify_names.inc','g_cod1_actor_active_prone.inc','g_cod1_actor_look_host.inc','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc',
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
    assert len(lines)==36
    trace=iter(lines)
    for wide in (0,1):
        for fault in range(6):
            count=3 if fault==5 else 1
            assert next(trace)==f'vm={wide} case=3 constructed=1 hooks=1 entries=1 init=1 returned=1 checks={count} accepted={count} invokes={count} injected=0 rc=1 state=3 reason='
            assert next(trace)==f'release {wide} {fault} {count} {1+int(fault==2)} {1+int(fault==3)} {int(fault==4)} {int(fault==5)}'
            assert next(trace)==f'reader {wide} {fault} {int(fault!=0)} {10 if fault==5 else 6} 3 {int(fault!=4)} {32 if fault not in (0,4) else 0} {1 if fault==4 else 2}'
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),resources=read(w/(name+'-clips.json')))
    assert result['resources']==dict(b['components']['plain']['resources'],cases=12)
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','resources'):
    assert r['components']['plain'][k]==r['components']['asan'][k]

r['observed']=dict(cases_per_mode=12,vm_invokes=16,server_entries=36,done=10,transfer_calls=10,
    reserve_boundary_errors=2,transfer_on_incomplete=0,model_free_requests=14,unlink_requests=14,
    optional_manifests=10,retained_through_done=8,packet_distance_to_expiry=32,
    scene_reset_after_error=2,replacement_stale_pairs=10,disabled_immediate_free=2,
    detached_exchanges=2,authentic_game_conversion=False,client_rendered=False)
write(w/'BUILD_INPUTS.json',r)
print(r['source_ranges'],r['observed'])
