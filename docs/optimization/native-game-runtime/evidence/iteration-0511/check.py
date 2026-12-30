from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0511').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","original_queue.py","QUEUE.json","pairs.c","pairs.cmd","pairs-plain.txt","prepare.py","vm-drop.inc","session-drop.inc","game-drop.inc","diagnostic.inc","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","ranges.json","objects.json","refs.json","probe.c","pair.inc","method.c","stage.c","seams.inc","hooks.inc","probe.cmd","gsc_fixture.c","gsc_session.c","plain.txt","check.py","LIVE_QUESTION.txt","live.py","receipt.py","ENTRY.json"]:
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
r=dict(experiment='E0513',parent='8c9516fe1b735dbe25c1103a70291040864abda8',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==11 and len(compiled)==1938
orig=read(w/'REFERENCE.json')
assert orig['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert len(orig['rows'])==38 and orig['counts']=={'none':3,'argument':3,'receiver':2,'registry':2,'row':28}
q=read(w/'QUEUE.json')
assert q['game']==orig['game'] and q['fpcw']==639 and q['early_round_changes']==50
assert len(q['cases'])==163 and sum(i['original']!=i['early_round'] for i in q['cases'])==50
assert len(read(w/'objects.json'))==54
assert pin((s/'src/game/g_client.c').read_bytes())==read(w/'ranges.json')['source']
r['generated']={f:pin((w/f).read_bytes()) for f in ('player.c','map.c','entity.inc','support.inc','select.inc','admit.inc','pair.inc','samples.inc','names.inc','switches.inc','harness.inc','cases.inc','old.inc','queue.inc','objects.rsp','objects.json','refs.json')}
for n,f in [(510,'BUILD_INPUTS.json'),(507,'SITES.json'),(507,'BUILD_INPUTS.json'),(79,'original-getfloat-contract.json'),(500,'original.py'),(475,'REFERENCE.json'),(477,'REFERENCE.json'),(420,'compiler.py'),(401,'run_contact_entry.py')]:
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
    assert {Path(p).name for p in local}>={'probe.c','player.c','stage.c','map.c','method.c','pair.inc','samples.inc','names.inc','switches.inc','gsc_fixture.c','gsc_session.c','harness.inc','cases.inc','g_cod1_actor_registry.inc','g_cod1_actor.h','g_cod1_dropped_item.inc','bg_cod1_drop_queue.h','g_cod1_actor_drop_factory.inc','seams.inc','gsc_vm_r233_actor_drop.inc','gsc_session_r233_actor_drop.inc'}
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
    assert list(descriptors)==read(ev/'iteration-0507/SITES.json')['order']
    missing=[k for k,(d,v) in descriptors.items() if d<0]
    assert missing==b['observed']['unresolved']
    assert descriptors['dropweapon']==[1301,0] and lines[59]=='plans 28'
    assert lines[60:120]==lines[170:230]
    linked={p.split()[1]:int(p.split()[2]) for p in lines[60:120]}
    assert linked['dropweapon']==1301 and len(linked)==59
    assert lines[-1]=='PASS 50' and len(lines)==281,len(lines)
    obs=lines[120:170]+lines[230:-1]
    for i,line in enumerate(obs[::2]):
        k=i%25
        ok=k<7 or k>=23
        assert line.startswith(f"vm={i//25} case={k} rc={int(ok)} state={3 if ok else 5} reason="),line
    summary=[line.split()[1:] for line in obs[1::2]]
    assert len(summary)==50 and summary[:25]==summary[25:]
    assert sum('rc=1 ' in line for line in lines)==18
    cases={row[1]:list(map(int,row[2:])) for row in summary[:25]}
    assert len(cases)==25
    assert cases['none']==cases['none-extra']==[0]*10
    assert cases['nonempty']==cases['none-before']==cases['empty-hand']==cases['upper']==[1,1,1,1,4,3,0,1,1,0]
    assert cases['twice']==[2,2,2,2,8,6,0,2,2,0]
    assert cases['reuse']==[1,1,1,1,4,3,0,1,1,1]
    assert cases['left-unavailable']==cases['right-unavailable']==[1,1,1,1,2,3,1,0,0,0]
    assert cases['model-after-link'][2:9]==[1,1,2,1,1,0,0]
    assert cases['retired'][-1]==1 and cases['foreign']==[0]*10
    assert cases['full']==[33,33,33,33,132,99,0,32,33,0]
    result['objects']={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')}
    assert len(result['objects'])==7
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    assert not any(b'warning C' in line and any(k in line for k in (b'g_cod1_actor_drop_factory.inc(',b'g_cod1_dropped_item.inc(',b'seams.inc(',b'hooks.inc(',b'pair.inc(',b'bg_cod1_drop_queue.h(')) for line in log.splitlines())
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
    pairs=w/('pairs-'+name)
    items=list((pairs/'deps').glob('*.json'))
    assert len(items)==1
    inputs=deps(items)
    assert {Path(p).name for p in inputs}=={'old.inc','queue.inc','bg_cod1_drop_queue.h','pairs.c'}
    output=(w/('pairs-'+name+'.txt')).read_bytes()
    assert output.strip()==b'PASS 163 queue decisions, 50 old mismatches'
    log=(pairs/'compile.log').read_bytes()
    assert b'error' not in log and b'warning' not in log
    r['components']['pairs-'+name]=dict(inputs=inputs,compile=pin(log),binary=pin((pairs/'pairs.exe').read_bytes()),output=pin(output))
for p in ('','pairs-'):
    for k in ('inputs','output'):
        assert r['components'][p+'plain'][k]==r['components'][p+'asan'][k]
r['observed']=dict(original=orig['game'],engine=orig['engine'],api=orig['api'],original_counts=orig['counts'],
    session_backends=2,positive_sessions=18,negative_sessions=32,columns='lookup registration creates links models draws frees queued live reused',cases=cases,
    descriptor_envelope=len(descriptors),unresolved=missing,selected_component_descriptors=linked,
    queue_cases=len(q['cases']),queue_old_mismatches=50,queue_changed_mismatches=0,
    real_actor_allocation=True,vm_scope=True,instrumented_tu=7,other_game_objects=54,
    original_factory=False,real_tag_pose=False,live_activation=False)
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
    dest=w/'game-correct'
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
r['artifacts']['qagamex86.dll']=pin((w/'game-correct/bin/qagamex86.dll').read_bytes())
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
print(r['total_units'],r['warnings'],r['observed']['unresolved'])
