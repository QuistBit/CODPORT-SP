from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0508').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","scan.py","SITES.json","prepare.py","queue.inc","boolean.inc","directive.inc","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","states.c","states.cmd","states-plain.txt","fixture.py","ranges.json","objects.json","refs.json","probe.c","pair.inc","method.c","stage.c","hooks.inc","probe.cmd","gsc_fixture.c","gsc_session.c","plain.txt","check.py"]:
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
r=dict(experiment='E0510',parent='363a598761f500b2b5ee295f89f46d2cee062727',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==11 and len(compiled)==1937
orig=read(w/'REFERENCE.json')
assert orig['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert orig['pairs']==8150 and len(orig['mask'])==112 and len(orig['custom_subset'])==19
assert sum(count['pruned'] for count in orig['direct'].values())==4700
site=read(w/'SITES.json')
assert site['counts']==dict(animcustom=15,pushplayer=7,melee=1)
assert len(read(w/'objects.json'))==54
assert pin((s/'src/game/g_client.c').read_bytes())==read(w/'ranges.json')['source']
r['generated']={f:pin((w/f).read_bytes()) for f in ('player.c','map.c','entity.inc','support.inc','select.inc','admit.inc','pair.inc','samples.inc','names.inc','switches.inc','surround.inc','states.bin','objects.rsp','objects.json','refs.json')}
for n,f in [(507,'BUILD_INPUTS.json'),(79,'original-getfloat-contract.json'),(500,'original.py'),(475,'REFERENCE.json'),(477,'REFERENCE.json'),(420,'compiler.py')]:
    p=ev/f'iteration-{n:04d}'/f
    r['tools'][f'{n}/{f}']=pin(p.read_bytes().replace(b'\r\n',b'\n'))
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

r['states']={}
for key in ('plain','asan'):
    route=w/('states-'+key)
    inputs=deps((route/'deps').glob('*.json'))
    assert {Path(p).name for p in inputs}>={'g_cod1_actor_critical_core.h','g_cod1_script_damage_plan.h','g_cod1_actor_scripted_queue_core.h','g_cod1_actor_traverse_core.h','states.c'}
    for k,v in inputs.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    log=(route/'compile.log').read_bytes()
    assert b'warning C' not in log and b'error C' not in log
    result=(w/('states-'+key+'.txt')).read_bytes()
    lines=result.decode().splitlines()
    for i,k in enumerate(range(7,12)):
        counts=orig['direct'][str(k)]
        assert lines[i].split()==['queue',str(k),'1630',str(counts['blocked']),str([1380,1630,1630,0,1630][i])]
    assert lines[-1]=='PASS 8150 + 28'
    r['states'][key]=dict(inputs=aggregate(inputs),count=len(inputs),log=pin(log),binary=pin((route/'states.exe').read_bytes()),output=pin(result))
for k in ('inputs','output'):assert r['states']['plain'][k]==r['states']['asan'][k]
for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==7
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','player.c','stage.c','map.c','method.c','pair.inc','samples.inc','names.inc','switches.inc','gsc_fixture.c','gsc_session.c','g_cod1_entity_host.c','g_cod1_actor_registry.inc','g_cod1_actor_methods_game.inc','g_cod1_actor_critical.inc','gsc_vm_actor_methods.inc','gsc_session_actor_methods.inc'}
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
    descriptors={p.split()[1]:list(map(int,p.split()[2:])) for p in lines if p.startswith('descriptor ')}
    earlier=read(ev/'iteration-0507/BUILD_INPUTS.json')['observed']
    assert list(descriptors)==read(ev/'iteration-0507/SITES.json')['order']
    missing=[k for k,(d,v) in descriptors.items() if d<0]
    assert missing==[k for k in earlier['unresolved'] if k not in ('animcustom','pushplayer')]
    assert descriptors['animcustom']==[1320,0] and descriptors['pushplayer']==[1321,0]
    assert lines[-1]=='PASS 290' and len(lines)==640,len(lines)
    for i,line in enumerate(lines[59:-1:2]):
        k=i%145
        ok=k<134 and (k>=112 or orig['mask'][k][2]!=None)
        assert line.startswith(f"vm={i//145} case={k} rc={int(ok)} state={3 if ok else 5} reason="),line
        if k<112 and not ok:assert 'boolean argument' in line
        if k in (134,135,140,141):assert 'current Actor' in line
        if k in (137,144):assert 'current script function' in line
        if k==139:assert 'capacity' in line
    summary=[line.split()[1:] for line in lines[60:-1:2]]
    assert len(summary)==290 and summary[:145]==summary[145:]
    assert sum('rc=1 ' in line for line in lines)==212
    for i,row in enumerate(orig['mask']):assert int(summary[i][1],16)==row[4]
    assert sum(row[-1] in ('first','second') for row in summary)==28
    result['objects']={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')}
    assert len(result['objects'])==7
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    assert not any(b'warning C' in line and any(k in line for k in (b'g_cod1_actor_registry.inc(',b'g_cod1_actor_methods_game.inc(',b'gsc_vm_actor_methods.inc(',b'gsc_session_actor_methods.inc(',b'pair.inc(',b'hooks.inc(',b'g_cod1_actor_route.inc(',b'g_cod1_node_graph_stage.inc(',b'bg_cod1_path_navigation.h(')) for line in log.splitlines())
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(original=orig['game'],engine=orig['engine'],api=orig['api'],direct=orig['direct'],
    state_pairs=8150,private_controls=28,consumer_comparisons=6270,mask_inputs=112,
    session_backends=2,positive_sessions=212,negative_sessions=78,selected_callables=28,
    descriptor_envelope=len(descriptors),unresolved=missing,actual_selection_proved=False,
    vm_scope=True,entered_state_10=False,live_prediction_mask=False,instrumented_tu=7,other_game_objects=54,
    original_controller_dispatch=False,live_activation=False)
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
component='src/game/g_cod1_actor_traverse_core.h'
assert set(source['changed'])-used=={component}
assert inputs['iteration-0508/candidate-src/'+component]==compiled[component]
r['component_only']=[component]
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
print(r['total_units'],r['warnings'],r['observed'])
