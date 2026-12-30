from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0492').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","owner.inc","server.c","ranges.json","fixture.py","compare.inc","assets.json","parts.json","objects.json","plain.txt","plain-clips.json","check.py"]:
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
r=dict(experiment='E0494',parent='ac816ebe4143a633fdebc0f382e68e311f25637b',source=dict(before=b['source']['after'],after=b['source']['after'],changes={}),components={},tools={})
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
    assert {Path(p).name for p in local}>={'server.c','owner.inc','sv_cod1_dobj_pool.h','sv_cod1_model_collision.h','server.inc','history.inc','frame.inc','cod1_dobj_topology.h','cod1_model_resource.h','g_cod1_shared_dobj.inc','cod1_shared_dobj_export.h','g_cod1_actor_spatial.inc','g_cod1_actor_dobj.inc','probe.c','map.c','compare.inc','g_cod1_actor_reserve.inc','g_cod1_actor_notify_names.inc','g_cod1_actor_active_prone.inc','g_cod1_actor_look_host.inc','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc',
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
    assert len(lines)==48
    trace=iter(lines)
    for wide in (0,1):
        for fault in range(8):
            assert next(trace)==f'vm={wide} case=3 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=3 accepted=3 invokes=3 injected=0 rc=1 state=3 reason='
            accept=fault in (0,3,7)
            checks=0 if fault==6 else 1 if fault in (1,2,5) else 2
            assert next(trace)==f'binding {wide} {fault} {checks} {45 if fault==6 else 46} {4 if fault in (1,2) else 3} {46 if accept else 0}'
            rc=-1 if fault==6 else -4 if fault==2 else 1
            reads=2 if fault in (6,7) else 3 if fault==2 else 4
            assert next(trace)==f'owner {wide} {fault} {int(accept)} {rc} {reads} {1 if fault==6 else 2} {int(fault==2)} 3 1'
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),resources=read(w/(name+'-clips.json')))
    resources=result['resources']
    assert resources['cases']==16 and resources['clips']==b['components']['plain']['resources']['sequence']
    assert resources['reads']==[267,267,266,267,267,267,265,265]*2
    assert resources['unique']==266
    models=resources['models']
    assert len(models)==8 and models[0][1]==models[0][3] and len(models[0])==4 and all(models[0][:len(x)]==x for x in models)
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','resources'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(cases_per_mode=16,vm_invokes=48,actor_model_builds=16,body_exchanges=16,body_binds=6,
    stable_entity_generation_on_success=True,second_snapshot=6,stale_releases_refused_after_build=12,
    generation_change=4,birth_without_pre_cancel=2,birth_with_pre_cancel=2,detached_solid_refused=2,
    reentry_cancelled=2,late_current_refused=2,cache_hits=2,
    integrated_owner=False,authentic_game_conversion=False,client_rendered=False)
write(w/'BUILD_INPUTS.json',r)
print(r['source_ranges'],r['observed'])
