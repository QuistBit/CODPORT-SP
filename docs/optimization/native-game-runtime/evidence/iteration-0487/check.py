from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0487').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","map_set_review.inc","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","inspect.inc","compare.inc","assets.json","parts.json","objects.json","plain.txt","plain-clips.json","check.py"]:
    assert text(w/name)==text(where/name)
runpy.run_path(str(where/'fixture.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0489',parent='93a35c13c8cffee5d3541c2521fc4b113784f0cd',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==2
assert read(w/'objects.json')=={p.name:pin(p.read_bytes()) for p in (prev/'game-fields/obj/game').glob('*.obj') if p.stem!='g_cod1_entity_host'}

assert pin((prev/'game-fields/bin/qagamex86.dll').read_bytes())==b['artifacts']['qagamex86.dll']
r['objects']=aggregate(read(w/'objects.json'))
assert len(read(w/'objects.json'))==59
for name in ('assets.json','parts.json'):
    assert read(w/name)==read(ev/'iteration-0481'/name)
for f in ['iteration-0418/probe.c','iteration-0471/probe.c','iteration-0482/REFERENCE.json','iteration-0478/map.c','iteration-0486/BUILD_INPUTS.json','iteration-0449/BUILD_INPUTS.json','iteration-0458/BUILD_INPUTS.json','iteration-0481/BUILD_INPUTS.json','iteration-0481/assets.json','iteration-0481/parts.json']+['iteration-0480/'+name for name in ('probe.c','map.c','fixture.py','filesystem.inc','vfs.py','probe.cmd')]:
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
assert text(ev/'iteration-0480/filesystem.inc')==text(w/'filesystem.inc')
for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==2
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','compare.inc','inspect.inc','g_cod1_actor_reserve.inc','g_cod1_actor_notify_names.inc','g_cod1_actor_active_prone.inc','g_cod1_actor_look_host.inc','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc',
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
    rows=[x for x in lines if x.startswith('review ')]
    vm=[x for x in lines if x.startswith('vm=')]
    cases=[(backend,fault) for backend in range(2) for fault in range(15)]
    retired=[x for x in lines if x.startswith('retired ')]
    assert len(vm)==len(rows)==len(cases)==len(retired) and len(lines)==90
    for (wide,fault),line,control in zip(cases,rows,vm):
        nodes=6+47*wide
        previous_rows=0 if fault==0 else 15 if fault==9 else 10 if fault in (10,14) else 8
        assert retired[wide*15+fault]==f'retired native=1 dobj=0 record={int(bool(fault))} rows={previous_rows} retained=1'
        entered=int(fault not in (7,8,10))
        views=3+int(entered and fault!=11)
        changed=int(fault in (2,3,4,5,6,11,13))
        valid=int(fault in (0,1,9,12,13,14))
        visited=entered*(6 if not fault else 17 if fault==9 else 10)
        weights=entered*(1 if not fault else 7 if fault==9 else 2 if fault in (12,13) else 3)
        registered=int(entered and fault not in (0,13))
        deps_count=weights+int(fault==12)
        assert line==f'review wide={wide} case={fault} nodes={nodes} prior={previous_rows} views={views} entered={entered} changed={changed} valid={valid} rows={visited} weights={weights} names={registered} deps={deps_count} spill={int(fault==9)} untouched={int(bool(fault) and entered)} guard=1',line
        assert control.startswith(f'vm={wide} case=3 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc=0 state=5 reason=')
        assert 'actor animation host refused or changed command: slot=144 generation=3 method=2 ordinal=273 ' in control
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),resources=read(w/(name+'-clips.json')))
    assert result['resources']==dict(b['components']['plain']['resources'],cases=30)
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','resources'):
    assert r['components']['plain'][k]==r['components']['asan'][k]

r['observed']=dict(cases_per_mode=30,program_sizes=[6,53],expired=30,host_commits=0,
    prior_controlled=28,native_data=30,registry_retired=30,entered=24,reviews_valid=12,early_refusals=6,after_current_refusals=12,
    unchanged_284_outside_edits=22,dependencies_by_case=[1,3,3,3,3,3,3,None,None,7,None,3,3,2,3],
    review_spill=2,live_playback=False,client_measured=False,reserve_resume_measured=False)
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
assert used==set(source['changed']),set(source['changed'])-used
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[85,61]
r['artifacts']['qagamex86.dll']=pin((w/'game-fields/bin/qagamex86.dll').read_bytes())
r['artifacts']['cgamex86.dll']=pin((w.parent/'iteration-0460/pair/bin/cgamex86.dll').read_bytes())
assert r['artifacts']['cgamex86.dll']==scope['b']['artifacts']['cgamex86.dll']
for binary in ('WolfSP.exe','uix86.dll'):
    r['artifacts'][binary]=pin((prior/'pair/bin'/binary).read_bytes())
    assert r['artifacts'][binary]==base['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert r['targets']['game']['local_inputs']==scope['b']['targets']['game']['local_inputs']
assert b'#define COD1_STATE_PROTOCOL 60 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=60
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed'])
