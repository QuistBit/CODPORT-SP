from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0512').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","scan.py","SITES.json","requested.py","REQUESTED.json","original.py","REFERENCE.json","bank.py","bank.cmd","bank-plain.txt","prepare.py","knob.inc","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","commands.inc","parts.json","objects.json","assets.json","plain.txt","plain-clips.json","map_original.py","MAP.json","coverage.py","coverage-plain.txt","coverage-plain-clips.json","check.py"]:
    assert text(w/name)==text(where/name)
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
coverage=runpy.run_path(str(where/'coverage.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0514',parent='fd99aabab092e31f4684bf9d874f61c2c871d2b7',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==6 and len(compiled)==1938
orig=read(w/'REFERENCE.json')
assert orig['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert len(orig['orders'])==2
for i,o in enumerate(orig['orders']):
    assert o['reverse']==i and o['rows']==1752
    assert len(o['commands'])==220 and len(o['observations'])==48 and len(o['errors'])==6
    assert o['operations']['active']==[75,99][i] and o['operations']['refresh']==60
    assert o['operations']['restart']==48 and sum(r[3] for r in o['active_checks'])==9
    assert o['expected']==pin((w/f'snapshots-{i}.json').read_bytes())
mp=read(w/'MAP.json')
assert mp['game']==orig['game'] and mp['fixed_engine']==orig['engine']
assert len(mp['rows'])==80 and all(x['match']==[False,True] for x in mp['rows'])
assert mp['comparison']['services']==[109,100,100,100,100]*2
assert len(read(w/'objects.json'))==57
assert len(read(w/'REQUESTED.json')['records'])==42
r['generated']={f:pin((w/f).read_bytes()) for f in ('map.c','probe.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','compare.inc','vfs.py','probe.cmd','requested.inc','requested_map.c','requested_probe.c','requested_compare.inc','requested_vfs.py','coverage.cmd','objects.rsp','objects.json','parts.json')}
for n,f in [(511,'BUILD_INPUTS.json'),(488,'fixture.py'),(488,'compare.inc'),(488,'original.py'),(488,'parts.json'),(482,'original.py'),(482,'plain.txt'),(480,'fixture.py'),(79,'original-getfloat-contract.json'),(500,'original.py'),(475,'REFERENCE.json'),(477,'REFERENCE.json'),(420,'compiler.py')]:
    p=ev/f'iteration-{n:04d}'/f
    r['tools'][f'{n}/{f}']=pin(p.read_bytes().replace(b'\r\n',b'\n'))
tool=Path('tools/tests/verify_retail_xanim_commands.py')
r['tools'][tool.as_posix()]=pin(tool.read_bytes().replace(b'\r\n',b'\n'))
assert r['tools'][tool.as_posix()]['sha256']==orig['fixture']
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
    assert len(items)==6
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','requested_probe.c','requested_map.c','requested_compare.inc','compare.inc'}
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()+b'\n'+(folder/'coverage.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==155
    runs=[v for v in lines if v.startswith('vm=')]
    assert len(runs)==24 and sum('rc=1 ' in line for line in runs)==4
    for i,v in enumerate(runs):
        assert v.startswith(f'vm={i//12} case=3 constructed=1 hooks=1 entries=1 init=1 returned=1 ')
        if i%12>=9:assert 'checks=2 accepted=2 invokes=1' in v and f'GetFloat({12-i%12})' in v
    edits=[v for v in lines if v.startswith('set ')]
    assert len(edits)==66 and sum('ok=1 ' in v for v in edits)==52
    def series(k):return [int(l.split(k+'=')[1].split(' ')[0]) for l in lines if l.startswith('retired ')]
    assert series('success')==2*[5,5,0,2,2,4,3,0,2,1,1,1]
    assert series('expired')==2*[5,5,1,3,3,5,4,1,3,1,1,1]
    assert series('projected')==2*[15,15,0,7,7,15,11,0,7,6,6,6]
    assert series('nodes')==9*[10]+3*[6]+9*[57]+3*[53]
    for key in ('','coverage-'):
        clips=read(w/(key+name+'-clips.json'))
        assert clips.pop('cases')==(2 if key else 24)
        assert clips=={k:v for k,v in read(ev/'iteration-0488/plain-clips.json').items() if k!='cases'}
    extra=(w/('coverage-'+name+'.txt')).read_bytes()
    assert extra.count(b'requested 42 present 0')==2 and extra.count(b'retired 0 / 0')==2
    assert extra.count(b'rc=0 state=5')==2 and extra.count(b'ordinal=421 ')==2
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips)
    assert len(result['objects'])==6
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),extended=pin(extra),coverage=pin((folder/'coverage.exe').read_bytes()))
    assert not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
    bank=w/('bank-'+name)
    items=list((bank/'deps').glob('*.json'))
    assert len(items)==1
    inputs=deps(items)
    assert {'cod1_xanim_commands.h','xanim_commands_test.c'}<={Path(p).name for p in inputs}
    for k,v in inputs.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    output=(w/('bank-'+name+'.txt')).read_bytes()
    assert output.strip().endswith(b'PASS 440 3504 96 768')
    log=(bank/'compile.log').read_bytes()
    assert b'error' not in log and b'warning' not in log
    r['components']['bank-'+name]=dict(inputs=inputs,compile=pin(log),binary=pin((bank/'bank.exe').read_bytes()),output=pin(output))
for p in ('','bank-'):
    for k in ('inputs','output'):
        assert r['components'][p+'plain'][k]==r['components'][p+'asan'][k]
assert r['components']['plain']['extended']==r['components']['asan']['extended']
r['observed']=dict(original=orig['game'],engine=orig['engine'],api=orig['api'],original_calls=96,original_errors=12,
    original_active_descents=[75,99],original_fixture_rows=3504,original_call_rows=768,
    session_backends=2,sessions=24,map_commands=66,accepted=52,projected=190,expired=66,tree_rows_comparison=80,
    real_actor_allocation=True,vm_scope=True,instrumented_tu=4,other_game_objects=57,
    requested_resource_cases=2,requested_leaf_count=42,requested_leaf_ready=0,
    risk='Only first zero bucket. Missing prepared map clip ownership. No ordinary non-Actor or retained receiver activation.',
    live_activation=False)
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
print(r['total_units'],r['warnings'],r['observed']['map_commands'])
