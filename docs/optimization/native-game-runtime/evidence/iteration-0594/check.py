from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0594').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","probe.cmd","run.py","run.cmd","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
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
r=dict(experiment='E0596',parent='e95fc07dd18ef677431e32afdd8db542dd8746db',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==9 and len(compiled)==1942
from collections import Counter
import re
ordinary=scope['before']
prev_entry=json.loads(scope['prior'](593,'ENTRY.json'))
assert prev_entry['source_set']==b['source']['after'] and b['experiment']=='E0594'
assert prev_entry['failed']['missing_command_class'] and prev_entry['failed']['physical_ms']==73950
assert prev_entry['failed']['method']==9 and prev_entry['failed']['leaf']==282
assert set(changes)==set(scope['edits'])
assert sum(len(rows) for rows in scope['edits'].values())==15
assert prev_entry['previous_campaign_patch_hashes']==[pin(scope['prior'](n,k).encode()) for n,k in [(331,'prone-command.patch'),(334,'course-retirement.patch')]]
def host(f):return text(s/'src/game/gsc_host'/('g_cod1_'+f+'.inc'))
prone=host('actor_active_prone')
assert 'ActorProneFence,m,ActorProneApply,&v,!frame))goto done;' in prone
assert 'ActorGenericMutate,&q,1);' in host('actor_immediate_host')
assert 'ActorAimFence,m,ActorAimApply,m,0);' in host('actor_aim_at_pos')
assert 'mutate,user,user&&kind!=0' in host('actor_generic_host')
assert 'G_Cod1ActorBootstrapReadCommittedDelete' in host('actor_delete_receipts')
assert 'gscTestTurret.instructorDeleteTransaction=receipt.transaction;' in host('native_thread_frame')
assert 'gscTestTurret.instructorDeleteTransaction ||' in host('training_turret_host')
assert 'if(instructor&&!G_Cod1EntitySameAllocation(instructor))' in host('turret_host')
for key in ['actor_float_query_test.c','actor_setanim_profile.h','run_actor_setanim_transaction_test.py','native_game_eye_face_assets.py','native_game_setanim_assets.py']:
    r['tools'][key]=pin((Path('tools/tests')/key).read_bytes())
receipt=read(w/'resources-plain-base-asan/receipt.json')
resource,=receipt['resource_inputs']
assert resource['temporary_assets_removed'] and not resource['commercial_bytes_in_build_directory'] and resource['status']=='completed'
assert resource['original_resource_count']==len(resource['resources'])==56
clip=receipt['prone_clips']
assert set(clip)=={'prone-280.clip','prone-282.clip','prone-284.clip'}
archived=scope['prior'](331,'GAME_AND_COMPONENTS.json')
assert all(record['sha256'] in archived and record['archive_sha256'] in archived for record in clip.values())
r['resource_inputs']=dict(shared_count=56,shared=aggregate(resource['resources']),prone={key:clip[key]['sha256'] for key in clip},temporary_removed=True)
r['patches']=prev_entry['previous_campaign_patch_hashes']
def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            elif entry==Path('tools/tests/actor_setanim_profile.h').resolve():local['tools/tests/actor_setanim_profile.h']=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local

for name in ('base','plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    previous=name=='base'
    expected={'prone'} if previous else {'prone','course'}
    assert {p.stem.split('.')[0] for p in items}==expected and len(items)==len(expected)
    local=deps(items)
    dep_names={Path(p).name for p in local}
    family='iteration-0592' if previous else 'iteration-0594'
    fixture_dir='control' if previous else 'candidate'
    for k,v in local.items():
        if '/candidate-src/' in k:
            assert k.startswith(family+'/candidate-src/')
            assert (ordinary if previous else compiled)[k.split('/candidate-src/')[1]]==v,k
        else:assert k.startswith('iteration-0594/'+fixture_dir+'/') or k=='tools/tests/actor_setanim_profile.h',k
    assert dep_names>={'prone.c','phase_fixture.inc','prone_apply_actual.inc','phase_command_actual.inc','phase_context_actual.inc',
                      'actor_float_query_actual.inc','setanim_ActorGenericTransactionCore.inc','g_local.h','g_cod1_entity_host.h'}
    if not previous:assert dep_names>={'course.c','course_steps_actual.inc','retirement_receipt_actual.inc','course_entry_actual.inc'}
    log=b'\n'.join((folder/(p+'.log')).read_bytes() for p in sorted(expected))
    assert b'error C' not in log and b'error LNK' not in log
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert set(counts)<=set(['C4102','C4090','C4405']+(['C5073','C4731'] if name=='asan' else [])),counts
    assert log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)

    tail='late_revocation_atomic=1' if not previous else 'rejected_before_recheck=1'
    outcome={'prone':f'PRONE_COMMAND_RESULT previous_script={int(not previous)} cases=24 frame_and_notify_unchanged=1 '+tail}
    if not previous:outcome['course']='COURSE_RETIREMENT_RESULT cases=20 producer=controlled receipt_and_cursor=actual'
    assert {k:text(folder/(k+'.txt')).strip() for k in expected}==outcome
    result.update(objects={k:pin((folder/(k+'.obj')).read_bytes()) for k in expected},
        binaries={k:pin((folder/(k+'.exe')).read_bytes()) for k in expected},
        output=outcome,trials=24 if previous else 44)
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(calls=44,control=24,prone=24,changed_previous_command=2,unchanged_result=22,course=20,
    exact_hunks=14,adapted_hunks=1,production_core_and_apply=True,clock_and_delete_producer_controlled=True,
    course_retirement_reader_and_steps=True,actual_prone_actor=False,unchanged_step=True,
    pathfinder_rerun=False,game_clock_hz=20,client_visual_unmeasured=True,asan_component_only=True)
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
pair=w.parent/'iteration-0589'
approved=read(ev/'iteration-0589/BUILD_INPUTS.json')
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
