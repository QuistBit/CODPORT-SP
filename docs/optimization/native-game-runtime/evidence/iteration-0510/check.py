from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0510').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","prepare.py","action.inc","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","ranges.json","objects.json","refs.json","probe.c","pair.inc","method.c","stage.c","seams.inc","hooks.inc","probe.cmd","gsc_fixture.c","gsc_session.c","plain.txt","check.py","LIVE_QUESTION.txt","live.py","receipt.py","ENTRY.json"]:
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
r=dict(experiment='E0512',parent='61b0b0b00ed2e7cad1fe3fce953b8d24f57c040b',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==6 and len(compiled)==1938
orig=read(w/'REFERENCE.json')
assert orig['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert len(orig['rows'])==21 and orig['allocations']==[[0,0,0],[150,150,0]]
assert orig['counts']=={'time':15,'asset':14,'index':14,'prepare':14,'flash':14,'tag':26,'matrix':25,'eye':15,
    'publication':14,'world':14,'trace':14,'segment':14,'area':14,'shoot-body-boundary':1,'receiver-error':2,
    'foe':3,'event':5,'random':2,'damage':2,'nested-enter':1,'nested-return':1}
assert len(read(w/'objects.json'))==54
assert pin((s/'src/game/g_client.c').read_bytes())==read(w/'ranges.json')['source']
r['generated']={f:pin((w/f).read_bytes()) for f in ('player.c','map.c','entity.inc','support.inc','select.inc','admit.inc','pair.inc','samples.inc','names.inc','switches.inc','harness.inc','test-look.inc','objects.rsp','objects.json','refs.json')}
for n,f in [(509,'BUILD_INPUTS.json'),(508,'SITES.json'),(508,'BUILD_INPUTS.json'),(79,'original-getfloat-contract.json'),(500,'original.py'),(475,'REFERENCE.json'),(477,'REFERENCE.json'),(420,'compiler.py'),(401,'run_contact_entry.py')]:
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
    assert {Path(p).name for p in local}>={'probe.c','player.c','stage.c','map.c','method.c','pair.inc','samples.inc','names.inc','switches.inc','gsc_fixture.c','gsc_session.c','harness.inc','test-look.inc','g_cod1_actor_registry.inc','g_cod1_actor.h','g_cod1_actor_shoot.inc','g_cod1_actor_action.inc','seams.inc','gsc_vm_r232_actor_look.inc','gsc_session_map_actor_look.inc'}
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
    earlier=read(ev/'iteration-0508/BUILD_INPUTS.json')['observed']
    assert list(descriptors)==read(ev/'iteration-0507/SITES.json')['order']
    missing=[k for k,(d,v) in descriptors.items() if d<0]
    assert missing==[k for k in earlier['unresolved'] if k!='melee']
    assert descriptors['melee']==[1215,0]
    assert lines[-1]=='PASS 94' and len(lines)==248,len(lines)
    for i,line in enumerate(lines[59:-1:2]):
        k=i%47
        ok=k<11 or k>=45
        assert line.startswith(f"vm={i//47} case={k} rc={int(ok)} state={3 if ok else 5} reason="),line
    summary=[line.split()[1:] for line in lines[60:-1:2]]
    assert len(summary)==94 and summary[:47]==summary[47:]
    assert sum('rc=1 ' in line for line in lines)==26
    cases={row[1]:list(map(int,row[2:])) for row in summary[:47]}
    assert len(cases)==47
    assert cases['first']==cases['same']==cases['cross']==[17050,1,1,1,1,1,1,1,0]
    assert cases['previous']==cases['shoot-prior']==[17050,4,0,0,0,0,0,0,0]
    assert cases['reused-during-trace']==[0,0,1,1,1,1,1,0,1]
    assert cases['reallocated']==[17050,1,1,1,1,1,1,1,1]
    assert cases['cached']==[17050,1,1,0,0,0,1,1,0]
    assert cases['no-bank']==[17000,4,0,0,0,0,0,0,0]
    assert cases['changed-owner'][1]==66
    assert cases['trigger'][-2]==1
    result['objects']={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')}
    assert len(result['objects'])==7
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    assert not any(b'warning C' in line and any(k in line for k in (b'g_cod1_actor_action.inc(',b'g_cod1_actor_shoot.inc(',b'seams.inc(',b'hooks.inc(',b'pair.inc(')) for line in log.splitlines())
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(original=orig['game'],engine=orig['engine'],api=orig['api'],original_counts=orig['counts'],
    session_backends=2,positive_sessions=26,negative_sessions=68,columns='stamp resource assets pose flash eye trace area reuse',cases=cases,
    descriptor_envelope=len(descriptors),unresolved=missing,actual_selection_proved=False,
    action_domain='clear or no-impact world and no matching trigger, known empty enemy or current cached Actor target',
    real_actor_allocation=True,vm_scope=True,instrumented_tu=7,other_game_objects=54,
    original_shoot_body=False,real_bank_and_pose=False,live_activation=False)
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
assert r['targets']['game']['local_inputs']==1+b['targets']['game']['local_inputs']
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
print(r['total_units'],r['warnings'],r['observed']['unresolved'])
