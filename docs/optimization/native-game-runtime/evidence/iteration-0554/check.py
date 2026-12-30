from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0554').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","edge.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","session.c","map.c","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0556',parent='2b54cd83cbe7c938537c84b24dd551e68a58ff75',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==5 and len(compiled)==1939
from itertools import product
assert set(changes)=={'src/game/cod1_gsc/'+k for k in ('gsc_fixture.c','gsc_stack_exec.inc','gsc_vm_results.inc','gsc_vm_r237_frame_buckets.inc','gsc_vm_flow.inc')}
assert set(read(w/'objects.json'))=={'gsc_native_imports.obj'}
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
orig=read(w/'ORIGINAL.json')
assert orig['engine']==json.loads(scope['prior'](553,'ORIGINAL.json'))['engine']
assert orig['outcomes']=={'continued':72,'warning':12,'error':6,'kill':6}
rows=[]
for op,delta,pause,developer,jump in product((0x3a,0x3b),(0,1,0x7fffffff,0x80000000,0x80000001,0xffffffff),(0,1),(0,1),(-7,17)):
    outcome='continued' if op==0x3a or delta<0x80000000 else 'warning' if pause else 'error' if developer else 'kill'
    rows.append([op,delta,pause,developer,jump,outcome])
assert len(rows)==orig['cases']==96 and orig['trace']==pin(json.dumps(rows,separators=(',',':')).encode())['sha256']
assert '#define MAX_STEPS 100000' in text(s/'src/game/cod1_gsc/gsc_fixture.c')
assert 'if(!r->placed_cohort&&r->bootstrap_returned&&r->r243_thread_start_enabled)' in text(s/'src/game/cod1_gsc/gsc_vm_r237_frame_buckets.inc')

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
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','session.c','gsc_vm_configured_precache.inc','gsc_session_r243_thread_start.inc','gsc_vm_precache_string.inc','gsc_vm_r243_thread_start.inc','gsc_stack_exec.inc','gsc_session_root_map.inc'}|{Path(k).name for k in changes}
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
    "composed 524288 loops 100000 ordinary 100000",
    "vm 0 case 0 composed 0 status 1 state 4 callbacks 18 [a,] err [] -1/99998",
    "vm 0 case 1 composed 1 status 1 state 4 callbacks 26 [a,] err [] 0/524286",
    "vm 0 case 2 composed 0 status 0 state 5 callbacks 300000 [] err [line 1: instruction budget exceeded [maps/bounds::main/3]]",
    "vm 0 case 3 composed 1 status 1 state 4 callbacks 384080 [ok,] err [] 8000/396268",
    "vm 0 case 4 composed 1 status 1 state 4 callbacks 813 [a,k,k,k,c,b,d,] err [] 0/524286 5/524209 11/524132 17/524055 18/524042 18/524038 -1/99998",
    "vm 0 case 5 composed 1 status 1 state 4 callbacks 130 [x,] err [] 2/524250",
    "vm 0 case 6 composed 1 status 1 state 4 callbacks 474 [x,] err [] 6/524136",
    "vm 0 case 7 composed 1 status 0 state 5 callbacks 300025 [t,] err [line 1: instruction budget exceeded [maps/bounds::main/5]] 0/524286",
    "vm 0 case 8 composed 1 status 1 state 4 callbacks 384102 [ok,r,] err [] 8000/396267 8000/396264",
    "vm 0 case 9 composed 1 status 0 state 5 callbacks 200014 [] err [line 1: map initial loop budget exceeded [maps/bounds::main/1]]",
    "vm 0 case 10 composed 1 status 0 state 5 callbacks 600018 [] err [line 1: map initial loop budget exceeded [maps/bounds::main/1]]",
    "vm 0 case 11 composed 1 status 0 state 5 callbacks 1572876 [] err [line 1: instruction budget exceeded [maps/bounds::work/5]]",
    "vm 0 case 12 composed 1 status 0 state 5 callbacks 1572916 [ok,ok,ok,ok,] err [line 1: instruction budget exceeded [maps/bounds::worker/6]] 8000/396257 16001/268225 24002/140193 32003/12161",
    "vm 0 case 13 composed 0 status 0 state 5 callbacks 300002 [] err [line 0: instruction budget exceeded [maps/bounds::main/1]]",
    "vm 1 case 0 composed 0 status 1 state 4 callbacks 4 [a,] err [] -1/99997",
    "vm 1 case 1 composed 1 status 1 state 4 callbacks 6 [a,] err [] 0/524285",
    "vm 1 case 2 composed 0 status 0 state 5 callbacks 2 [] err [line 1: instruction budget exceeded [maps/bounds::main/3]]",
    "vm 1 case 3 composed 1 status 1 state 4 callbacks 6 [ok,] err [] 8000/396269",
    "vm 1 case 4 composed 1 status 1 state 4 callbacks 27 [a,k,k,k,c,b,d,] err [] 0/524285 5/524207 11/524127 17/524047 18/524032 18/524026 -1/99997",
    "vm 1 case 5 composed 1 status 1 state 4 callbacks 6 [x,] err [] 2/524250",
    "vm 1 case 6 composed 1 status 1 state 4 callbacks 6 [x,] err [] 6/524142",
    "vm 1 case 7 composed 1 status 0 state 5 callbacks 7 [t,] err [line 1: instruction budget exceeded [maps/bounds::main/5]] 0/524285",
    "vm 1 case 8 composed 1 status 1 state 4 callbacks 10 [ok,r,] err [] 8000/396267 8000/396263",
    "vm 1 case 9 composed 1 status 0 state 5 callbacks 4 [] err [line 1: map initial loop budget exceeded [maps/bounds::main/1]]",
    "vm 1 case 10 composed 1 status 0 state 5 callbacks 4 [] err [line 1: map initial loop budget exceeded [maps/bounds::main/1]]",
    "vm 1 case 11 composed 1 status 0 state 5 callbacks 6 [] err [line 1: instruction budget exceeded [maps/bounds::work/5]]",
    "vm 1 case 12 composed 1 status 0 state 5 callbacks 22 [ok,ok,ok,ok,] err [line 1: instruction budget exceeded [maps/bounds::worker/5]] 8000/396259 16001/268226 24002/140193 32003/12160",
    "vm 1 case 13 composed 0 status 0 state 5 callbacks 2 [] err [line 1: instruction budget exceeded [maps/bounds::main/1]]",
    "PASS 28"
],lines
    assert len(lines)==30 and sum(' status 1 'in x for x in lines)==14
    assert sum('map initial loop budget exceeded'in x for x in lines)==4
    assert sum('instruction budget exceeded'in x for x in lines)==10
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==3 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(original=orig,ordinary_candidate=b['source']['after'],calls=28,virtual_machines=2,
    ordinary_limit=100000,composed_limit=524288,backedge_limit=100000,finite_edges=8000,
    finite_to_print=[128020,128019],nested_edges=[0,5,11,17,18,18,-1],ordinary_after_wait=True,
    accepted=14,rejected=14,other_game_objects=1,instrumented_tu=3,
    risk='The original opcode executes with a controlled clock origin. Outcomes name branch destinations only. The port limits are deterministic guards. The component uses real resource hook and composed entry dispatch with controlled script and map owners instead of a full actor cohort.',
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
