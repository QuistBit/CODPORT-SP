from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0534').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","scan.py","SITES.json","original.py","ORIGINAL.json","movement.py","MOVEMENT.json","gate.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","probe.c","life.c","roster.c","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0536',parent='331b1ea65352c26728c62bd2b79c75a1c362a84a',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==7 and len(compiled)==1939
from collections import Counter
import re
assert len(read(w/'objects.json'))==55
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
motion=read(w/'MOVEMENT.json')
for k,digest in {
    'SITES.json':'8e9428dfbb45ffed34b28e1a834d740f5b95b168adebb2b2ecef9ef856e1cdc6',
    'ORIGINAL.json':'9c9d0fa8260a808de6694e7a4b44f8f7c3424e255d6a022c80483d18b770999d',
    'MOVEMENT.json':'024fb7ffbf5c9f85b3b244fec975e20ef210edee51c847704ce6277e04e25617'}.items():
    assert pin((w/k).read_bytes())['sha256']==digest,k
sites=read(w/'SITES.json')
assert sites['summary']==dict(all_files=809,matched=34,calls=145,by_method=dict(dospawn=105,stalingradspawn=40),
    by_argument=dict(expression=7,absent=123,quoted=15),assignments=133,pathfinder=dict(dospawn=8,stalingradspawn=4))
ref=json.loads(scope['prior'](521,'ORIGINAL.json'))
for k in ('game','engine','api'):assert original[k]==ref[k]
assert motion['game']==original['game'] and len(motion['rows'])==24
for special,linked,hp,typ,blocks in motion['rows']:
    assert typ==(special+1 if special else linked+4*(hp<=0)) and blocks==int(typ<4)
rows=original['rows']
assert len(rows)==457 and original['counts']['decisions']==Counter(row['decision'] for row in rows)=={
    'not-spawner':2,'class':2,'undefined':293,'getter':12,'allocation-entry':148}
assert len(original['tails'])==16 and original['counts']['post_decrements']==8
for row in original['tails']:
    after=row['after_notify']
    assert row['order']==['payload','notify','read-count']+['decrement']*(after>0)+['time','result']
    assert row['last']==row['now'] and row['remaining']==after-(after>0)
used=fixture['used']
assert len(used)==290 and fixture['skips']=={'other-pm':82,'initial':75,'localized':6,'receiver':4}
assert Counter(rows[i]['decision']for i in used)=={'undefined':218,'allocation-entry':66,'getter':6}
for i in used:
    row=rows[i]
    if row['forced']:assert not {'area','range','initial'}&set(row['order'])
    if row['previous']>=row['now']:assert row['order']==['read-time']
    if 'area' in row['order']:assert row['count'] and not row['disable']
assert len(fixture['lines'])-4==325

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
    assert len(items)==6,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','life.c','map.c','roster.c','host.inc','observed.inc','samples.inc','gsc_fixture.c','gsc_session.c','g_client.c','g_spawn.c','g_cod1_spawner_registry.inc'}|{Path(k).name for k in changes if not k.endswith('g_cod1_actor_spawn_factory.inc')}
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    # The recorded plain build relinked two repaired test units. Count only
    # diagnostics from the retained units plus their final replacements.
    parts={}
    if name=='plain' and b'warning C4102' not in log:
        one=(w/'history/01-token/compile.log').read_bytes()
        two=(w/'history/02-float/compile.log').read_bytes()
        parts={'first':pin(one),'roster':pin(two),'vm_and_map':pin(log)}
        live=[row for row in one.splitlines() if b'warning C' in row and
                b'roster.c)' not in row and b'map.c)' not in row]
        assert len(live)==2077 and two.count(b'warning C')==5 and log.count(b'warning C')==4
        log+=b'\n'+b'\n'.join(live)+b'\n'+two
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    if parts:result.update(retained_compile_logs=parts)
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==651 and lines[-1]=='PASS 650'
    observed=Counter()
    totals=Counter()
    guards=[0,0]
    for i,line in enumerate(lines[:-1]):
        head,reason=line.split(' reason=',1)
        fields=dict(token.split('=',1) for token in head.split())
        seen=fields.pop('seen')
        v={k:int(x) for k,x in fields.items()}
        part=i%325
        fault=max(0,part-298)
        frames=2 if 290<=part<299 or fault%2 else 0
        assert (v['vm'],v['id'],v['fault'],v['frames'])==(i//325,part,fault,frames),line
        if part<290:assert v['original']==used[part]
        elif fault:assert v['original']==fixture['i']
        else:assert v['original']in used
        row=rows[v['original']]
        order=row['order']
        decision=['undefined','allocation-entry','getter'].index(row['decision'])
        assert v['admission']==decision and v['prepared']==1 and v['checks']>0
        assert v['injected']==int(bool(fault)) and v['serial']==int(decision==1 and not fault),line
        expected=int(not decision and not fault)
        assert v['status']==expected and v['state']==(3 if expected else 5) and seen==('null,' if expected else ''),line
        if fault:
            assert 'spawn query requires a current map, caller, area and player view' in reason
            area,visits=1,int(5<=fault<=7)
            fog=0 if fault<=15 else 2 if fault==22 or fault>=24 else 1
            probes=3 if 16<=fault<=20 else 5 if fault==22 or fault>=24 else 0
            diag=3 if fault>=24 else 0
        else:
            if decision==1:assert 'spawn aitype requires current factory' in reason
            elif decision==2:assert 'spawn optional value cannot be converted to string' in reason
            else:assert not reason
            area,visits,fog,probes=order.count('area'),len(row['visited']),2*order.count('range'),len(row['probes'])
            diag=1 if 'disable'in order else 2 if 'occupied'in order else 3 if 'visible'in order else 0
        assert [v[k]for k in ('name','area','visits','fog','probes','diag')]==[order.count('factory'),area,visits,fog,probes,diag],line
        guards[i//325]+=v['checks']
        if part<290:
            observed[row['decision']]+=1
            observed.update(area=area,visits=visits,probes=probes,views=fog//2,factory=v['name'],
                disabled=int(diag==1),occupied=int(diag==2),visible=int(diag==3),forced=row['forced'])
        totals.update(ready=expected,failed=1-expected,serial=v['serial'],fault=int(bool(fault)),
            deferred=int(bool(frames)),frames=frames,area=area,visits=visits,fog=fog,probes=probes)
    assert observed['undefined']==436 and observed['allocation-entry']==132 and observed['getter']==12
    assert totals['ready']==446 and totals['failed']==204 and totals['serial']==136 and totals['fault']==52
    print(observed,totals,guards)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=650,original=original['game'],original_counts=original['counts'],
    calls=650,compared=580,compared_results=observed,all_results=totals,controlled=70,entity_guard_calls=guards,
    movement_rows=len(motion['rows']),skipped_per_backend=fixture['skips'],instrumented_tu=6,other_game_objects=55,
    risk='The original uses controlled entity, area and sight inputs and stops before allocation. The independent success-tail entry does not execute construction or VM delivery. The port verifies a real Session call, spawner and host with supplied spatial replies and controlled player lifetime. A grant stops at missing aitype. No synchronous cached map entry in this fixture.',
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
