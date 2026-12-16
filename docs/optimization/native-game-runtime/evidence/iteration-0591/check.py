from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0591').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","base-objects.json","context.c","probe.c","life.c","frame.c","active.c","move.c","probe.cmd","plain.txt","base.txt","check.py"]:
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
r=dict(experiment='E0593',parent='f2911a94dcf705a426049dbbd0b43ecad251fe50',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==6 and len(compiled)==1942
from collections import Counter
import re
ordinary=scope['reference']
ref=read(ev/'iteration-0589/BUILD_INPUTS.json')
prev_entry=read(ev/'iteration-0590/ENTRY.json')
assert aggregate(ordinary)==ref['source']['after']==b['observed']['ordinary_candidate']
assert prev_entry['candidate_set']==b['source']['after'] and b['experiment']=='E0592'
assert prev_entry['effect']['eye_target']==0 and prev_entry['effect']['failed_before_parent_query']
assert prev_entry['effect']['player_tail_tick']==1150
prod={'src/game/g_active.c','src/game/g_cod1_player_lifetime.inc','src/game/g_cod1_player_lifetime.h'}
assert set(changes)==prod|scope['diag_files']
assert {p for p in compiled if compiled[p]!=ordinary[p]}==prod
assert all('E0592' not in text(s/k) for k in changes)
def src(name):return text(s/'src/game'/name)
client=src('g_client.c').split('void ClientSpawn( gentity_t *ent',1)[-1]
assert client.index('G_PlayerSpawnDimensions( ent, client );')<client.index('ClientThink( ent - g_entities );')<client.index('ClientEndFrame( ent );')
assert 'pm->ps->pm_type != PM_NORMAL || !(pm->cmd.wbuttons & WBUTTON_COD1_STANCE)' in src('bg_pmove.c')
assert '#define WBUTTON_COD1_STANCE 64' in src('bg_cod1_stance.h')
assert '#define WBUTTON_COD1_PRONE 128' in src('bg_cod1_stance.h')
assert 'cmd->wbuttons|=WBUTTON_COD1_STANCE;' in text(s/'src/client/cl_cod1_stance.h')
assert 'CL_Cod1StanceMove( &cmd );' in text(s/'src/client/cl_input.c')
active=src('g_active.c').split('void ClientThink_real( gentity_t *ent ) {')[1]
assert active.index('cod1PauseStance=ucmd->wbuttons')<active.index('ucmd->wbuttons = 0;',active.index('cod1PauseStance=ucmd->wbuttons'))<active.index('pm.cmd = *ucmd;')<active.index('G_Cod1PlayerLinkInput(ent)')<active.index('pm.cmd.wbuttons=cod1PauseStance;')<active.index('Pmove( &pm )')
assert 'g_reloading.integer!=RELOAD_SAVEGAME' in src('g_cod1_player_lifetime.inc')
assert 'if(!t.target || !isfinite(t.height) || !isfinite(t.feet))return 0;' in src('g_cod1_player_lifetime.inc')
for prefix,home in [('',w),('base-',w.parent/'iteration-0589')]:
    records=read(w/(prefix+'objects.json'))
    obj=home/'game-fields/obj/game'
    assert len(records)==54
    assert set(records)=={p.name for p in obj.glob('*.obj') if p.stem not in {'g_spawn','g_client','g_main','g_cod1_entity_host','g_active','bg_pmove'}}
    for k,t in records.items():assert pin((obj/k).read_bytes())==t
r['generated']={k:pin((w/k).read_bytes()) for k in ('objects.rsp','base-objects.rsp')}
traces={}
# Published original GAME data, unchanged. Original +C8 is a transition
# target. The port also uses its eye target as a validity marker.
spawn=json.loads(scope['prior'](445,'original.json'))
tail_ref=json.loads(scope['prior'](440,'original.json'))
trail=json.loads(scope['prior'](456,'original.json'))
assert spawn['game']==tail_ref['game']==trail['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert spawn['stock']['heights']==[11,40,60,8]
assert (spawn['stock']['eye'],spawn['stock']['desired'],spawn['stock']['target'])==(60.,60,0)
assert len(spawn['rows'])==3 and sum(len(r) for _,r in spawn['rows'])==25
assert len(tail_ref['cases'])==7 and len(trail['rows'])==11
assert any(c['height']==60 and c['distinct_pre_copy'] for c in tail_ref['cases'])
r['original_references']=dict(game=spawn['game'],height=60,transition_target=0,steps=25,
                             links=7,trail=11,previously_verified=True)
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

for name in ('base','plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==6,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert (ordinary if name=='base' else compiled)[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','life.c','frame.c','active.c','move.c','g_active.c','bg_pmove.c','bg_cod1_link_move.h','bg_cod1_stance.h','context.c','g_spawn.c','g_client.c','g_main.c','g_cod1_entity_host.c','bg_cod1_entity_link_math.h'}|{Path(k).name for k in changes}
    assert {k.split('/')[0] for k in local if '/candidate-src/' in k}=={'iteration-0589' if name=='base' else 'iteration-0591'}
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

    from itertools import product
    current=name!='base'
    keys=[(s,k,f,y) for s,k,f,y in product(range(3),range(3),range(2),range(2)) if s<2 or k==2 or (k==0 and current)]
    assert len(lines)==len(keys)+1
    traces[name]={}
    for l,key in zip(lines,keys):
        m=re.fullmatch(r'test stage=(\d+) kind=(\d+) fixed=(\d+) sync=(\d+) format=(\d+) target=(\d+) height=(\d+) tail=(\d+) pose=(\d+) link=(\d+)',l)
        assert m,l
        data=tuple(map(int,m.groups()))
        assert data[:4]==key
        good=int(key[1]==2 or key[1]==0 and current)
        assert data[4:]==(good,good*60,good*60,good,good,good),l
        traces[name][key]=data[4:]
    passed=sum(v[3] for v in traces[name].values())
    guards=37 if current else 0
    assert passed==(24 if current else 12),passed
    assert re.fullmatch(fr'PASS trials={len(keys)} accepted={passed} denied={len(keys)-passed} guards={guards} links={len(keys)+(8 if current else 4)} ground=[1-9]\d*',lines[-1]),lines[-1]
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output),trials=len(keys),passed=passed,guards=guards)
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
assert traces['plain']==traces['asan']
fixed=[k for k,v in traces['base'].items() if traces['plain'][k]!=v]
assert fixed==[(s,0,f,y) for s,f,y in product(range(2),repeat=3)]
r['observed']=dict(calls=32,accepted=24,refused=8,shared=28,repaired=len(fixed),unchanged=20,
    unchanged_no_marker=8,ordinary=ref['source']['after'],excluded_observers_removed=4,
    changed_against_ordinary=3,reload_bound=4,controlled_ENGINE=True,
    other_game_objects=54,instrumented_tu=6,owner_guards=37)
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
