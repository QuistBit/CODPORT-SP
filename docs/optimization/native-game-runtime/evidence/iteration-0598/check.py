from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0598').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.json","target.inc","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","probe.cmd","run.py","base.txt","plain.txt","check.py"]:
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
r=dict(experiment='E0600',parent='2bbd44bc3c8102bc7b07b616a5ed23a46317d857',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==2 and len(compiled)==1942
from collections import Counter
from itertools import product

expected={'src/game/gsc_host/g_cod1_entity_host.c','src/game/gsc_host/g_cod1_actor_weapon_fields.inc'}
assert set(changes)==expected and set(compiled)==set(scope['before'])
assert len(read(w/'objects.json'))==57
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
assert set(read(w/'objects.json'))=={p.name for p in (w/'game-fields/obj/game').glob('*.obj') if p.stem not in {'g_cod1_entity_host','gsc_fixture','g_spawn'}}
assert text(where/'target.inc').strip() in text(s/'src/game/gsc_host/g_cod1_entity_host.c')
prior_check=scope['check']
reference=json.loads(scope['prior'](597,'ORIGINAL.json'))
assert reference['string_writes']==28 and len(reference['conversions'])==8 and reference['lookups']==328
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


import re
for name in ('base','plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert {q.name for q in items}=={'probe.c.json','map.c.json','gsc_fixture.c.json'}
    local=deps(items)
    version='iteration-0594/' if name=='base' else 'iteration-0598/'
    hashes=scope['before'] if name=='base' else compiled
    for k,v in local.items():
        if '/candidate-src/' in k:
            assert k.startswith(version+'candidate-src/'),k
            assert hashes[k.split('/candidate-src/')[1]]==v,k
        else:assert k in ('iteration-0598/probe.c','iteration-0598/map.c'),k
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_vm_arrays.inc','gsc_vm_state.inc',
        'gsc_vm_entity_fields.inc','gsc_vm_entity_controls.inc','gsc_fixture.c','g_spawn.c',
        'g_cod1_entity_host.c','g_cod1_actor_bootstrap_host.inc','g_cod1_actor_weapon_fields.inc',
        'g_cod1_entity_native_static.inc','gsc_string_cast.inc'}
    log=b'\n'.join((folder/(p+'.log')).read_bytes() for p in ('vm','map','compile'))
    assert b'error C' not in log and b'error LNK' not in log
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert set(counts)<=set(['C4005','C4090','C4101','C4102','C4405','C5287']+(['C5073','C4731'] if name=='asan' else [])),counts
    assert log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert lines[-1]=='segment 432 9b6c87e62f389e3dd9557322c90d01f9c092e42c47155e33bf2ba832f68a534c'
    if name=='base':
        assert len(lines)==4 and lines[-2]=='PASS previous=1 worlds=2 readonly=2 waits=0 writes=0 queries=0 refusals=0'
        for step in (0,1):
            assert lines[step].startswith(f'vm stack={step} host=1 case=0 ok=0 active=1 reason=line 2519: entity target/targetname metadata is read-only')
    else:
        assert len(lines)==16 and lines[-4]=='matched strings=28 conversions=8 queries=328 unsupported=4'
        assert lines[-3]=='guards epochs=2 stale=1 reused=1 alias=3 shared=1 source=1 bound=127'
        assert lines[-2]=='PASS previous=0 worlds=14 readonly=2 waits=2 writes=40 queries=368 refusals=18'
        for step in (0,1):
            block=lines[step*6:step*6+6]
            assert block[0]==f'vm stack={step} host=1 case=0 ok=1 active=1 reason='
            assert 'host=0 case=0 ok=0' in block[1] and 'read-only' in block[1]
            assert 'host=1 case=1 ok=0' in block[2] and ('native entity fields are not mutable private arrays' if step else 'captured array root changed during expression') in block[2]
            assert 'host=1 case=2 ok=1 active=0' in block[3]
            assert 'host=1 case=3 ok=0' in block[4] and 'cannot cast object to string' in block[4]
            assert 'host=1 case=4 ok=1 active=0' in block[5]
    result.update(output=pin(output),x86=pin((folder/'test.exe').read_bytes()))
    r['components'][name]=result
assert r['components']['plain']['by_code']==r['components']['base']['by_code']
assert r['components']['plain']['output']==r['components']['asan']['output']
assert r['components']['plain']['inputs']==r['components']['asan']['inputs']
r['observed']=dict(baseline_failures=2,baseline_line=2519,script_first_wait=2,script_matching_wake=2,
    replay_string=28,typed=8,matched_queries=328,controlled_refusals=4,wrong_event_suppressed=2,
    direct_writes=40,direct_and_vm_queries=368,refused=18,slot_reuse=True,map_change=True,
    stale_refused=True,vm_arrays_preserved=True,script_unchanged=True,complete_function_in_component=False,
    production_session_in_component=False,game_clock_hz=20,asan_component_only=True)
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
assert r['warnings']==b['warnings']==2084
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['direct_writes'])
