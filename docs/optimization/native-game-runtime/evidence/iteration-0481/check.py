from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0481').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","map.c","probe.c","probe.cmd","vfs.py","filesystem.inc","fixture.py","parts.json","objects.json","assets.json","plain.txt","plain-clips.json","old-parts.json","prior.txt","prior-clips.json","check.py"]:
    actual=text(w/name)
    assert actual==text(where/name)
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
runpy.run_path(str(where/'fixture.py'),run_name='verify')
import sys
sys.argv.append("prior")
runpy.run_path(str(where/'fixture.py'),run_name='verify')
sys.argv.pop()
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0483',parent='ec5be49517bd4203374c140caa1dd03e9ef8a0b6',source=read(w/'source.json'),components={},tools={})
r['assets']=read(w/'assets.json')
assert r['assets']==read(ev/'iteration-0478/assets.json')
assert '048ea0f722472deaebadaed13046c3bc6a85c9f035c346aacc7f279bafa6eea2'==scope['b']['source']['after']['sha256']
r['objects']=aggregate(read(w/'objects.json'))
assert len(read(w/'objects.json'))==56 and read(w/'objects.json')==read(ev/'iteration-0479/objects.json')
for f in ('iteration-0418/probe.c','iteration-0471/probe.c','iteration-0469/BUILD_INPUTS.json','iteration-0479/objects.json','iteration-0480/BUILD_INPUTS.json','iteration-0480/filesystem.inc','iteration-0449/BUILD_INPUTS.json','iteration-0458/BUILD_INPUTS.json'):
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
for name in ('prior','plain','asan'):
    old=name=='prior'
    expected=scope['before'] if old else compiled
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==5
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert expected[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','support.inc','select.inc','admit.inc','gsc_fixture.c','gsc_session.c','gsc_native_imports.c','g_cod1_entity_host.c','g_cod1_actor_generic_host.inc','g_cod1_actor_placed_init.inc','old-bridge.inc' if old else 'bridge.inc','filesystem.inc','gsc_vm_r232_actor_animations.inc','g_cod1_actor_immediate_host.inc','gsc_session_map_actor_animations.inc','gsc_vm_placed_init.inc'}
    prefix='iteration-0481/'+('old' if old else 'traced')+'/'
    assert {k for k in local if k.startswith(prefix)}=={prefix+f for f in ('g_cod1_entity_host.c','g_cod1_turret_host.inc','g_cod1_actor_generic_host.inc')}
    assert all(any(k.endswith('/'+path) and v==expected[path] for k,v in local.items()) for path in changes)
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
    cases=[3,11,12,13,14] if old else list(range(21))
    assert len(lines)==(10 if old else 44)
    rows=[line for line in lines if line.startswith('vm=')]
    assert len(rows)==len(cases)*2
    for vm in range(2):
        section=rows[vm*len(cases):(vm+1)*len(cases)]
        for case,row in zip(cases,section):
            accepted=int(1<=case<=3 or case>=10)
            called=int(accepted and case!=10)
            core=int(old or 1<=case<=3)
            expected_line=f'vm={vm} case={case} constructed=1 hooks=1 entries=1 init={int(case!=1)} returned={int(case==0 or case>=3)} checks={int(case!=0)} accepted={accepted} invokes={called} injected={int(case>=4)} core={core} blocked={core} rc={int(case==0)} state={5 if case else 3} reason='
            assert row.startswith(expected_line),row
            if case==10:assert 'retired' in row
            if case>=2 and case!=10:
                assert 'actor animation host refused or changed command: slot=144 generation=3 method=2 ordinal=273 ' in row
                assert ('[animscripts/init::main/' if case==2 else '[maps/session_probe::main/') in row
    if not old:assert sum('[aitype/probe::main/' in x and 'method=2 ordinal=273' in x for x in lines)==2
    result['resources']=read(w/(name+'-clips.json'))
    assert result['resources']==dict(cases=len(rows),reads=263,unique=263,bytes=1475285,sequence='fffca0ec47a48f1350008efd79c4c5f38872ebc217e95258334282b158e0fe11')
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output','resources'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(sessions=42,vm_backends=2,loaded_clips_each=263,
    hooks=42,constructed_entry_attempts=42,placed_init_attempts=40,placed_init_returns=38,diagnostic_main_attempts=38,
    diagnostic_waiting_controls=2,setanim_ordinal=273,game_validation_returns=28,validation_refusals=12,
    late_vm_refusals=2,forwarded=26,invoke_rejections_before_builder=20,prior_sessions=10,prior_core_checks=10,
    prior_changed_to_core=8,changed_to_core=0,core_checks=6,legacy_builder_refusals=6,mutation_successes=0,trees_created=0)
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
