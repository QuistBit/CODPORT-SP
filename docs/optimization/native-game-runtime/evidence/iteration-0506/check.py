from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0506').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","prepare.py","actor.inc","api.inc","graph.inc","session.inc","game.inc","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","ranges.json","objects.json","refs.json","probe.c","extra.inc","method.c","stage.c","hooks.inc","probe.cmd","plain.txt","check.py","LIVE_QUESTION.txt","live.py","receipt.py","ENTRY.json"]:
    if '--build' in sys.argv and name in ('receipt.py','ENTRY.json'):continue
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
r=dict(experiment='E0508',parent='d2804d2d126c7909aa7e359599d9b77dcee145f1',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==9 and len(compiled)==1937
orig=read(w/'ORIGINAL.json')
assert orig['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert len(orig['cases'])==18
for i,row in enumerate(orig['cases']):
    assert row['start']==[0,25,4][i//6] and row['slot']==4
    ops=[68]+([76] if i<12 else [])+([24,28] if i%6 else [])
    assert row['writes']==[['sentient',n,4] for n in ops]
assert len(read(w/'objects.json'))==54
assert pin((s/'src/game/g_client.c').read_bytes())==read(w/'ranges.json')['source']
r['generated']={f:pin((w/f).read_bytes()) for f in ('player.c','map.c','entity.inc','support.inc','select.inc','admit.inc','trace.inc','secondary.inc','surround.inc','cases.inc','objects.rsp','objects.json','refs.json')}
for n,f in [(505,'BUILD_INPUTS.json'),(504,'original.py'),(504,'sort.py'),(500,'original.py'),(475,'REFERENCE.json'),(477,'REFERENCE.json'),(420,'compiler.py'),(401,'run_contact_entry.py'),(315,'run_partial_child.py')]:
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

for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==7
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','player.c','stage.c','map.c','method.c','trace.inc','secondary.inc','gsc_fixture.c','gsc_session.c','g_cod1_entity_host.c','g_cod1_actor_registry.inc','g_cod1_actor_methods_game.inc','g_cod1_node_graph_stage.inc','gsc_vm_actor_methods.inc','gsc_session_actor_methods.inc'}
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
    assert lines[:2]==['sorted=23','secondary=18 claims=18 contact_storage=18'] and lines[-1]=='PASS 24' and len(lines)==27
    for i,line in enumerate(lines[2:-1]):
        k=i%12
        assert line.startswith(f"vm={i//12} case={k} rc={int(k<2)} state={3 if k<2 else 5} reason=")
        if k in (2,3):assert 'expects exactly one path node' in line
        if k in (4,5,6,7,10,11):assert 'requires a current published chain node' in line
    result['objects']={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')}
    assert len(result['objects'])==7
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    assert not any(b'warning C' in line and any(k in line for k in (b'g_cod1_actor_registry.inc(',b'g_cod1_actor_methods_game.inc(',b'gsc_vm_actor_methods.inc(',b'gsc_session_actor_methods.inc(',b'trace.inc(',b'extra.inc(')) for line in log.splitlines())
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(original=orig['game'],secondary_without_claim=18,claim_refusals=18,controlled_contact_storage=18,
    actual_sorted_targets=23,session_backends=2,commands=8,positive_sessions=4,negative_sessions=20,
    vm_scope=True,graph_publication_controlled=True,instrumented_tu=7,other_game_objects=54,
    release_of_prior_live_claim=False,actual_contact=False,live_activation=False)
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
