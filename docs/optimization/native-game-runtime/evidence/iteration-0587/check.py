from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0587').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","context.c","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0589',parent='0f98715076c974cc3500d54c85f2e945ed9a4088',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==3 and len(compiled)==1942
from collections import Counter
from itertools import product
expected={'src/game/g_cod1_path_sight.inc','src/game/g_cod1_node_graph_stage.inc','src/game/gsc_host/g_cod1_actor_postcohort.inc'}
assert set(changes)==expected and set(compiled)==set(scope['before'])
assert len(read(w/'objects.json'))==58
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
assert set(read(w/'objects.json'))=={p.name for p in (w/'game-fields/obj/game').glob('*.obj') if p.stem not in {'g_cod1_entity_host','g_spawn'}}
obs=read(w/'ORIGINAL.json')
assert obs['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert obs['engine']=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
assert obs['entry']==[0x2001ed5f,0x2001ed97] and obs['states']==35 and obs['trace_calls']==300
assert pin((prev.parent/'iteration-0585/expected.bin').read_bytes())==obs['snapshot']==dict(bytes=582190,sha256='4590e51e0e1e8343c50526d491efcd71059800229df17eb34f51068d220a358f')
assert [e['initial_hits'] for e in obs['series']]==[0,1,45,15,17]
assert all(e['order']==['placement','first_sight','root','returned'] for e in obs['series'])
def src(path,folder=s):
    return text(folder/'src/game'/path)
host=src('gsc_host/g_cod1_actor_bootstrap_host.inc')
gate=src('gsc_host/g_cod1_actor_postcohort.inc')
old=src('gsc_host/g_cod1_actor_postcohort.inc',scope['base'])
api=src('cod1_gsc/gsc_session_actor_bootstrap.inc')
session=src('cod1_gsc/gsc_session.c')
game=src('gsc_host/g_cod1_gsc_test.c')
assert 'G_Cod1GscFeature47(C1CP47_F_BSP_CONSTRUCT)==1?G_Cod1ActorBspBootstrapHost():G_Cod1ActorBootstrapHost()' in game
assert 'gsc_session_admit_actor_bootstrap(gscTestSession,gscTestId,actors,' in game
bsp_path,normal_path=host.split('const GscSessionActorBootstrapHost *G_Cod1ActorBootstrapHost(void){')
assert 'host.construct=Cod1ActorPrefixAdoptBsp;' in bsp_path and 'host.map_certificate.current=Cod1ActorBspCohortCurrent;' in bsp_path
assert 'host.construct=Cod1ActorPrefixConstruct;' in normal_path and 'host.map_certificate.current=Cod1ActorPrefixCurrent;' in normal_path
assert 'copy=*input;' in api and 's->actor_bootstrap=copy;' in api
assert 'group->current!=Cod1ActorPrefixCurrent' not in old and 'group->current!=Cod1ActorPrefixCurrent' not in gate
assert 'selected->construct!=Cod1ActorPrefixAdoptBsp' in gate and 'selected->map_certificate.current!=Cod1ActorBspCohortCurrent' in gate
assert session.count('G_Cod1ComposedOwnerStep(s,c.id,c.receipt,&c,&s->actor_bootstrap,')==3
assert session.index('const char *refusal=session_composed_initial_owners(&pin);')<session.index('ok=gsc_start_composed_map_after_bootstrap(')
previous=read(ev/'iteration-0586/ENTRY.json')
assert previous['effect']['composed_owners_refused'] and previous['effect']['stage']=='native scan'
assert previous['effect']['dynamic_bsp_row_model_surfaces_brushes']==[[271,26,0,1],[2044,62,0,1],[2059,65,1,0]]
assert previous['candidate_set']==b['source']['after']
assert all('E0589' not in text(scope['base']/k) for k in expected)
assert all('E0589' in text(s/k) for k in expected)
assert src('g_cod1_path_sight.inc').count('status=trap_Cod1PathSight(&q,&result);')==1
assert src('g_cod1_node_graph_stage.inc').count('C1NS_InitialDisconnect(')==1
r['generated']={k:pin((w/k).read_bytes()) for k in ('objects.rsp','probe.c','ORIGINAL.json')}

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
    assert len(items)==2,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','context.c','g_spawn.c','g_cod1_actor_bootstrap_host.inc','gsc_postcohort_private.h','g_cod1_entity_host.c','g_cod1_path_sight.inc','g_cod1_dynamic_path_core.h','g_cod1_dynamic_path_graph.h','g_cod1_path_entity_registry.inc','g_cod1_node_disconnectpaths.inc','g_cod1_node_startup.h'}|{Path(k).name for k in changes if '/cod1_gsc/' not in k}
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

    assert lines.pop(0)=='BSP identity admitted=3 mixed=189 drift=76 missing_live=6'
    assert lines.pop(-2)=='observers groups=6 graphs=33 sights=1 edges=25 scans=25'
    assert lines[-1]=='PASS states=35 calls=300 rejected=39 stale=10' and len(lines)==6
    trace=(folder/'calls.bin').read_bytes()
    assert len(trace)==1200
    for i,series in enumerate(obs['series']):
        assert hashlib.sha256(trace[240*i:240*i+240]).hexdigest()==series['trace']
        m=re.fullmatch(fr"mode={i} hits={series['initial_hits']} calls=60 reads=(\d+) states={(i+1)*7}",lines[i])
        assert m and int(m[1])>90,lines[i]
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output),calls=pin(trace))
    assert len(result['objects'])==2 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','calls'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(calls=300,comparison_states=35,bytes=582190,original_series=5,
    initial_hits=[0,1,45,15,17],invalid_paths=39,replaced_rejected=10,
    accepted_pairs=3,mixed_pairs=189,identity_drifts=76,no_live=6,
    artificial_graph=True,controlled_session=True,controlled_target_sight=True,
    ordinary_candidate=b["source"]["after"],excluded_observers=3,
    failure_markers=dict(groups=6,graphs=33,sights=1,edges=25,scans=25),
    other_game_objects=58,instrumented_tu=2)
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
pair=w.parent/'iteration-0581'
approved=read(ev/'iteration-0581/BUILD_INPUTS.json')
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
