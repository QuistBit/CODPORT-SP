from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0565').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","grids.py","GRID.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","map.c","session.c","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0567',parent='19a396ba33abb31c6f6bdcabd00012e832b412f7',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==18 and len(compiled)==1939
assert set(changes)=={scope['v']+k for k in scope['patches']} and len(changes)==18
assert aggregate(scope['reference'])==scope['refset'] and scope['refset']==b['source']['before']
native=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='7d682e455cd812518762890896fb5e49efbe683aa59f3832cff6900cac88970d'
assert native['engine']==json.loads(scope['prior'](561,'ORIGINAL.json'))['engine']
assert native['sizes']==[1,3,78,127,128,255,256,257,511,512,1024,2048]
assert native['nested']==sum(native['sizes'])==5200 and native['max_simultaneous']==4098
trace=[list(reversed(range(7800,7800+n)))for n in native['sizes']]
assert pin(json.dumps(trace,separators=(',',':')).encode())['sha256']==native['trace']=='25a820ea24ec1932a5a825e7e33639138f04b1434a31940811ac9a328c5a85c8'
assert set(read(w/'objects.json'))=={'gsc_native_imports.obj'}
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
grid=read(w/'GRID.json')
assert pin((w/'GRID.json').read_bytes())['sha256']=='198222b054cb09e4a5b14b5b24d38213f98f8349e10d3c3f0da682de0cac59b3'
ref=json.loads(scope['prior'](548,'ORIGINAL.json'))
assert grid['cases']==ref['records'] and grid['source_inputs']==ref['inputs']
assert pin((w.parent/'iteration-0548/contacts.bin').read_bytes())==grid['cases']
assert len(grid['estimates'])==6 and sum(t['models']for t in grid['estimates'].values())==100
assert grid['estimates']['12']==dict(ambiguous=1,models=49,contacts=3357,containers=157,vectors=216,entries=324,shapes={'2x2':44,'4x2':5})


import re
widths=list(map(int,re.findall(r'\{(\d+),',(w/'grid.inc').read_text())))
assert len(widths)==49
loc=sum((widths*2)[:78])
assert loc==172 and 78+loc==250 and 3*loc+10==526
assert 78+loc+1+5==256 and 78+loc+1+6==257
prev_entry=json.loads(scope['prior'](563,'ENTRY.json'))
assert prev_entry['effect']['root_fog']['accepted_by_game'] and prev_entry['effect']['hint_group_cow_capacity']
assert prev_entry['effect']['root_pc']==3467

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
    assert {Path(p).name for p in local}>={'probe.c','session.c','map.c','gsc_vm_game_owner.inc','gsc_fixture.c','gsc_session.c','grid.inc','gsc_vm_array_cow_r238.inc','gsc_vm_array_collect.inc','gsc_stack_wait_archive.inc','gsc_stack_exec.inc','gsc_vm_console.inc','gsc_session_root_map.inc'}|{Path(k).name for k in changes}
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
    assert lines[:3]==["limit guards 10 full 2 runtime 3141832 stage 1814544","copy rows 12 nested 5200 max 4098 entries 4096 denied 3 DAG 1","portable snapshots 2 denied 3 restored 255 remapped 257 rejected stale 1"]
    assert len(lines)==32 and lines[-1]=='PASS 28'
    spec=[[0,49,6,1,1],[1,49,6,0,1],[2,49,6,1,1],[0,78,5,1,0],[1,78,5,0,0],[2,78,5,1,0],[0,78,6,0,0],[1,78,6,0,0],[2,78,6,0,1],[2,95,6,1,1],[2,141,6,0,1],[2,300,6,1,1],[2,300,6,0,1],[6,49,6,1,1]]
    resumed=0
    for mode,calls in enumerate([[33245,33308,33253,52497,52589,52505,44610,44618,52738,64139,94708,200724,201030,8],[715,766,717,1108,1188,1110,876,878,1196,1355,2126,4180,4480,2]]):
        for case,count in enumerate(calls):
            route,tasks,hints,timer,copy=spec[case]
            ok=case not in (6,7,13)
            error=''
            if case in (6,7):error='line 1: R238 array COW container capacity [maps/bounds::main/84]'
            if case==13:error='line 0: configured main bootstrap map retired'
            seen=5+2*tasks if ok else 0
            if ok:resumed+=tasks
            expected=f'vm {mode} case {case} route {route} tasks {tasks} hints {hints} timer {timer} copy {copy} status {int(ok)} state {4 if ok else 5} checks {count} files 1 seen {seen} err [{error}]'
            assert lines[3+14*mode+case]==expected,(expected,lines[3+14*mode+case])
    assert resumed==2590
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==3 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(native=native,previous_ordinary=scope['refset'],excluded_diagnostic=b['source']['after'],grid=grid,calls=28,children_resumed=resumed,
    runtime_bytes=3141832,stage_bytes=1814544,post_bootstrap_capacity=4352,ordinary_capacity=256,portable_capacity=256,entry_limit=4096,
    negative_sessions=6,isolated_limit_denials=12,isolated_clone_denials=3,portable_rejections=3,stale_collection_denied=1,
    portable_references_restored=255,other_game_objects=1,instrumented_tu=3,
    risk='The internal storage bound is a port choice. No native hard cap or host result length inferred. Additional runtime, staging and traversal storage also needs cost measurements. Real map entry verified separately.',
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
