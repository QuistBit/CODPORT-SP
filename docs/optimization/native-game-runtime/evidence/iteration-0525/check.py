from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0525').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","scan.py","SITES.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","cases.py","CASES.json","fixture.py","owner.c","observer.inc","parts.json","objects.json","assets.json","probe.cmd","plain-clips.json","plain.txt","layout.py","LAYOUT.json","check.py","LIVE_QUESTION.txt","live.py","receipt.py","ENTRY.json"]:
    if '--build' in sys.argv and name in ('receipt.py','ENTRY.json'):continue
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
samples=runpy.run_path(str(where/'cases.py'),run_name='verify')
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
r=dict(experiment='E0527',parent='bf75e48afbf97dea6ca097221697c97f808fa89a',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==6 and len(compiled)==1938
assert len(read(w/'objects.json'))==56
assert read(w/'assets.json')==read(ev/'iteration-0513/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='4475fd3b70326b9c2f43bd8cc6702f3def19ed69c4c73f476cf8893b03490b0a'
ref=read(ev/'iteration-0517/ORIGINAL.json')
assert all(original[k]==ref[k] for k in ('game','engine','api'))
assert original['summary']==dict(methods=101,writes=80,changed=53,errors=21,digits=2,consumers=120,visits=699,gates=36,current=24)
assert pin((w/'SITES.json').read_bytes())['sha256']=='b786cd8d709ab51a60c84b187af604fe5fcbe0bff54fd1201a6d2c3824906c07'
assert original['initial']==[4099,0,4294967295,3]
assert all(x['mask']==[1<<(0,2,1,0)[x['team']]] if not x['keep'] else not x['positions'] for x in original['observations'])
assert len({x['text'] for x in original['rows'] if not x['error']})==80
assert {i for ids in samples['chains'] for i in ids}==set(range(80))
assert read(w/'CASES.json')['summary']==samples['summary']
r['generated']={f:pin((w/f).read_bytes()) for f in ('map.c','probe.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','vfs.py','objects.rsp','objects.json','parts.json')}
for n,f in [(524,'BUILD_INPUTS.json'),(524,'plain-clips.json'),(517,'original.py'),(517,'ORIGINAL.json'),(517,'plain-clips.json'),(513,'parts.json'),(512,'REFERENCE.json'),(508,'REFERENCE.json'),(500,'original.py'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py'),(420,'compiler.py'),(401,'run_contact_entry.py'),(315,'run_partial_child.py')]:
    p=ev/f'iteration-{n:04d}'/f
    q=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert q==read(p.parent/'MANIFEST.json')['files'][f]
    r['tools'][f'{n}/{f}']=q
r['tools']['E0081']=pin((ev/'iteration-0079/original-getfloat-contract.json').read_bytes().replace(b'\r\n',b'\n'))
q=read(w/'LAYOUT.json')
assert q['final_source']==r['source']['after']['sha256'] and q['previous_size']==3824 and q['reusable_vm_inputs']==334
if (w/'layout/prepare.py').is_file():runpy.run_path(str(where/'layout.py'),run_name='verify')
r['layout']=q
def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            elif entry==Path('tools/tests/xanim_commands_test.c').resolve():local['tools/tests/xanim_commands_test.c']=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local

for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==5,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','gsc_vm_r232_turrets.inc','gsc_session_r232_turrets.inc','g_cod1_turret_host.inc','g_cod1_turret_mount_host.inc','g_cod1_turret.h','bg_cod1_turret_resources.h','bg_cod1_turret_target.h','owner.c','g_cod1_gsc_test.c','samples.inc','observer.inc','g_cod1_turret_factory.inc','g_cod1_turret_factory.h','bg_cod1_turret_constructor14.h','g_cod1_turret_shot_host.inc','g_cod1_turret_animation_host.inc'}|{Path(k).name for k in changes}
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
    assert len(lines)==393 and lines[-1]=='PASS 196',lines[-2:]
    runs=lines[:-1:2];observations=lines[1:-1:2]
    counters=Counter()
    for i,(sample,line,v) in enumerate(zip(samples['tests']*2,runs,observations)):
        tag,script,offset,count,fault,direct,success,placed,factory=sample
        expected=(1,4) if fault==3 else (success,3 if success else 5)
        assert line.startswith(f'vm={i//98} case={i%98} name={tag} rc={expected[0]} state={expected[1]} reason='),line
        if tag.startswith(('label_','integer_','float_')):assert "unknown team, should be 'axis' or 'allies'" in line
        if tag.startswith(('missing_','undefined_')):assert 'setTurretTeam requires a string argument' in line
        if tag.startswith('receiver_'):assert 'unknown team' not in line
        vals={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
        assert v.startswith('observed name='+tag+' ')
        assert vals['fault']==fault and vals['injected']==int(fault>0)
        seen=0 if direct else count
        assert vals['calls']==seen and vals['same']==(seen if not fault else 0)
        assert vals['copies']==seen*6 and vals['repeated']==(seen if success else 0)
        if fault>1:assert vals['checks']>0
        assert vals['malloc']==0
        assert vals['request']==72 and vals['view']==64 and vals['placed']==3816
        if fault==22:
            if samples['ops'][offset][0]==145:placed=2
            else:factory=2
        assert vals['left']==placed and vals['right']==factory
        counters.update(vals)
    assert counters['calls']==478 and counters['same']==420 and counters['repeated']==368
    assert samples['summary']==dict(episodes=196,ops=482,invalid=52,faults=58,changed=264,chains=38,priming=12)
    clips=read(w/(name+'-clips.json'))
    assert clips['previous']==read(ev/'iteration-0524/plain-clips.json')['sequence'] and clips['cases']==196
    assert clips['reads']==314 and clips['unique']==313 and clips['bytes']==1632644
    assert clips['sequence']=='95121bbbde344d8ee669c7d46a4bc719db61b3fd5c88994051287dcf908ec2e1'
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==5 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=196,original=original['game'],original_counts=original['summary'],
    calls=482,accepted=372,stores_with_new_value=264,unchanged_value=108,getter_refusals_before_host=8,
    invalid_in_host=52,injected=58,controlled_constructors_per_type=196,casing_forms=80,priming_per_owner=12,
    unwrapped=4,compared_and_observed=counters['same'],replay=counters['repeated'],copied_or_fake=counters['copies'],
    checks=counters['checks'],plan_retired=4,malloc_in_entity_command=counters['malloc'],instrumented_tu=5,other_game_objects=56,
    sizes=dict(request=72,view=64,placed=3816),
    risk='Placement keys, CW registration, model config, owner times, map certificate and world links controlled. No live linked model, automatic selection or reactive AI claim.',
    live_activation=False)
files={k.lower():v for k,v in compiled.items()}
source={'changed':{k.lower():v for k,v in changes.items()},
        'revision_headers':r['source']['revision_headers']}
r.update(targets={},inputs={},artifacts={})
r['inputs']['build_proposal_game.py']=pin((ev/'iteration-0101/build_proposal_game.py').read_bytes())
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
used=set()
for k,digest in source['revision_headers'].items():
    assert pin((s/k).read_bytes())==digest==files['src/game/q_shared.h']
pair=w.parent/'iteration-0520'
approved=read(ev/'iteration-0520/BUILD_INPUTS.json')
r['reused_targets']={}
for name in set(targets)-{'game'}:
    recorded=read(pair/(name+'-inputs.json'))
    assert aggregate(recorded)==approved['targets'][name]['revision_aware_inputs']
    for k,seal in recorded.items():
        assert pin((s/k).read_bytes())==seal,(name,k)
    r['reused_targets'][name]=approved['targets'][name]['revision_aware_inputs']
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
assert set(source['changed'])==used,set(source['changed'])-used
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[85,61]
for binary in ('qagamex86.dll','cgamex86.dll','WolfSP.exe','uix86.dll'):
    src=w if binary=='qagamex86.dll' else pair
    r['artifacts'][binary]=pin((src/'game-fields/bin'/binary).read_bytes())
    if src==pair:assert r['artifacts'][binary]==approved['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=61
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_utils.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])
