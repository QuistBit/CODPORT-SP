from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0552').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0554',parent='35d39aeb151e9128ec2ad684a6891fa2b5d38ec8',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==1 and len(compiled)==1939
assert set(changes)=={'src/game/gsc_host/g_cod1_gsc_test.c'}
assert set(read(w/'objects.json'))=={'gsc_native_imports.obj'}
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
from itertools import product
ref=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='f2c0be2a928c561898f41320ca152c3db9b8218a2575a3a0a5ae4f4612327868'
outer=json.loads(scope['prior'](546,'ORIGINAL.json'))
assert ref['game']==outer['game'] and ref['engine']==outer['engine']
assert ref['outer']==24 and [e[1] for row in outer['rows'] for e in row['events'] if e[0] in ('call','release')]==[1]*24
assert ref['cases']==[[a,b,c,['arg0']+['publish']*c if a else ['error']] for a,b,c in product([0,1],[0,1,2],[False,True])]
assert 'mapActors&&!gsc_session_select_configured_precache_interval' in text(s/next(iter(changes)))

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
    assert len(items)==3,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_configured_precache.inc','gsc_session_r243_thread_start.inc','gsc_vm_precache_string.inc','gsc_vm_r243_thread_start.inc','gsc_stack_exec.inc','gsc_session_root_map.inc'}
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
    assert lines==[
    "guards 16 phase 3 depth 0",
    "vm 0 case 0 old 1 status 1 state 4 checks 17 files 1 gates 1 sends 1 names [X,] output [] err []",
    "vm 0 case 1 old 0 status 1 state 4 checks 21 files 1 gates 1 sends 1 names [X,] output [] err []",
    "vm 0 case 2 old 1 status 0 state 5 checks 28 files 1 gates 0 sends 0 names [] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::next/6]]",
    "vm 0 case 3 old 0 status 1 state 4 checks 79 files 1 gates 2 sends 2 names [C,R,] output [wake,] err []",
    "vm 0 case 4 old 1 status 0 state 5 checks 50 files 1 gates 2 sends 2 names [A,B,] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::sync/6] [maps/start_test::branch/5]]",
    "vm 0 case 5 old 0 status 1 state 4 checks 127 files 1 gates 4 sends 4 names [A,B,C,D,] output [wake,] err []",
    "vm 0 case 6 old 0 status 1 state 3 checks 33 files 1 gates 1 sends 1 names [R,] output [] err []",
    "vm 0 case 7 old 0 status 0 state 5 checks 30 files 1 gates 1 sends 1 names [X,] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::main/3]]",
    "vm 0 case 8 old 0 status 0 state 5 checks 29 files 1 gates 0 sends 0 names [] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::branch/3]]",
    "vm 0 case 9 old 0 status 0 state 5 checks 36 files 1 gates 0 sends 0 names [] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::branch/4]]",
    "vm 0 case 10 old 0 status 1 state 4 checks 31 files 1 gates 2 sends 1 names [Y,] output [] err []",
    "vm 0 case 11 old 0 status 1 state 3 checks 43 files 2 gates 1 sends 1 names [MODULE,] output [] err []",
    "vm 0 case 12 old 0 status 0 state 5 checks 11 files 1 gates 1 sends 0 names [] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::main/1]]",
    "vm 0 case 13 old 0 status 0 state 5 checks 12 files 1 gates 1 sends 1 names [X,] output [] err [line 1: precacheString public pool host refused: unspecified host failure [maps/start_test::main/1]]",
    "vm 0 case 14 old 0 status 0 state 5 checks 12 files 1 gates 1 sends 0 names [] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script]",
    "vm 0 case 15 old 0 status 0 state 5 checks 13 files 1 gates 1 sends 1 names [X,] output [] err [line 1: precacheString publication changed intent or startup lease]",
    "vm 0 case 16 old 0 status 0 state 5 checks 12 files 1 gates 1 sends 1 names [X,] output [] err [line 1: precacheString public pool host refused: precacheString callback changed intent [maps/start_test::main/1]]",
    "vm 1 case 0 old 1 status 1 state 4 checks 3 files 1 gates 1 sends 1 names [X,] output [] err []",
    "vm 1 case 1 old 0 status 1 state 4 checks 7 files 1 gates 1 sends 1 names [X,] output [] err []",
    "vm 1 case 2 old 1 status 0 state 5 checks 6 files 1 gates 0 sends 0 names [] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::next/6]]",
    "vm 1 case 3 old 0 status 1 state 4 checks 23 files 1 gates 2 sends 2 names [C,R,] output [wake,] err []",
    "vm 1 case 4 old 1 status 0 state 5 checks 8 files 1 gates 2 sends 2 names [A,B,] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::sync/6] [maps/start_test::branch/5]]",
    "vm 1 case 5 old 0 status 1 state 4 checks 45 files 1 gates 4 sends 4 names [A,B,C,D,] output [wake,] err []",
    "vm 1 case 6 old 0 status 1 state 3 checks 9 files 1 gates 1 sends 1 names [R,] output [] err []",
    "vm 1 case 7 old 0 status 0 state 5 checks 8 files 1 gates 1 sends 1 names [X,] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::main/3]]",
    "vm 1 case 8 old 0 status 0 state 5 checks 5 files 1 gates 0 sends 0 names [] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::branch/3]]",
    "vm 1 case 9 old 0 status 0 state 5 checks 6 files 1 gates 0 sends 0 names [] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::branch/4]]",
    "vm 1 case 10 old 0 status 1 state 4 checks 9 files 1 gates 2 sends 1 names [Y,] output [] err []",
    "vm 1 case 11 old 0 status 1 state 3 checks 9 files 2 gates 1 sends 1 names [MODULE,] output [] err []",
    "vm 1 case 12 old 0 status 0 state 5 checks 3 files 1 gates 1 sends 0 names [] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script [maps/start_test::main/1]]",
    "vm 1 case 13 old 0 status 0 state 5 checks 4 files 1 gates 1 sends 1 names [X,] output [] err [line 1: precacheString public pool host refused: unspecified host failure [maps/start_test::main/1]]",
    "vm 1 case 14 old 0 status 0 state 5 checks 4 files 1 gates 1 sends 0 names [] output [] err [line 1: precacheString must be called before any wait statements in the gametype or level script]",
    "vm 1 case 15 old 0 status 0 state 5 checks 5 files 1 gates 1 sends 1 names [X,] output [] err [line 1: precacheString publication changed intent or startup lease]",
    "vm 1 case 16 old 0 status 0 state 5 checks 4 files 1 gates 1 sends 1 names [X,] output [] err [line 1: precacheString public pool host refused: precacheString callback changed intent [maps/start_test::main/1]]",
    "PASS 34"
],lines
    assert len(lines)==36
    assert sum(' status 1 'in x for x in lines)==14
    assert sum(' status 0 'in x for x in lines)==20
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==3 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(original=ref,ordinary_candidate=b['source']['after'],calls=34,guards=16,virtual_machines=2,
    legacy_reproductions=4,recovered=4,post_wait_denials=6,host_or_certificate_denials=10,
    accepted=14,rejected=20,other_game_objects=1,instrumented_tu=3,
    risk='The original function uses the outer flag. Controlled callees replace string retrieval, errors and pool publication. The port retains the narrower selected invocation. VM hosts here are synthetic. GAME loading, real server receipts and map progress need separate observation.',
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
pair=w.parent/'iteration-0548'
approved=read(ev/'iteration-0548/BUILD_INPUTS.json')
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
