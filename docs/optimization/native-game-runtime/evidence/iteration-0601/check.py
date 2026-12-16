from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0601').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.json","cohort.inc","resources.inc","original.py","ORIGINAL.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","base-objects.json","probe.c","probe.cmd","plain.txt","base.txt","check.py"]:
    def local(p):
        t=text(p).rstrip()
        return '\n'.join(l.rstrip() for l in t.splitlines()) if name in ('base.txt','plain.txt') else t
    assert local(w/name)==local(where/name),name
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
r=dict(experiment='E0603',parent='fa695eb8719a5b1f0195011987ca757e6a2bedc1',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==4 and len(compiled)==1942
from collections import Counter
import re
ordinary=scope['before']
prev_entry=json.loads(scope['prior'](600,'ENTRY.json'))
assert prev_entry['source_set']==b['source']['after'] and b['experiment']=='E0602'
assert prev_entry['starts'][0][1]==1150 and prev_entry['failed']['script_line']==24
assert set(changes)=={'src/game/cod1_gsc/gsc_session.c'}|{'src/game/gsc_host/'+t for t in ('g_cod1_gsc_test.c','g_cod1_campaign_features47.h','g_cod1_actor_bootstrap_host.inc')}
orig=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='99addeaa7a03c68e51a32933b7239eb6c9574ed04e9427b1fcd9b6d79c696feb'
old=json.loads(scope['prior'](600,'ORIGINAL.json'))
assert all(orig[k]==old[k] for k in ('game','engine'))
assert orig['assets']['animscripts/shared.gsc']['sha256']==prev_entry['failed']['resource']['sha256']
assert len(orig['comparisons'])==9
assert sum(q['eq']==q['ne']=='type_error' for q in orig['comparisons'])==4
assert all(q['eq']+q['ne']==1 for q in orig['comparisons'] if isinstance(q['eq'],int))
def src(name):return text(s/'src/game'/name)
vm=src('cod1_gsc/gsc_vm_postcohort.inc')
assert vm.index('w->phase!=PLACED_COHORT_LATE_DONE')<vm.index('placed_cohort_free(r,w)')<vm.index('runtime_start_configured_main(r,&map,1)')
start=src('cod1_gsc/gsc_session.c').split('static int session_start_with_fields(')[1].split('int gsc_session_start(')[0]
assert start.index('session_bsp_actors_can_import(s)')<start.index('gsc_runtime_import_bsp_fields(s->runtime,bsp)')<start.index('session_actor_prelude(s')<start.index('gsc_start_configured_main_after_cohort(')
assert 'gsc_session_select_r243_thread_start(gscTestSession' in src('gsc_host/g_cod1_gsc_test.c')
assert 'if(gscVehicleFramesSelected)return GscVehicleSessionAdvance' in src('gsc_host/g_cod1_native_thread_frame.inc')
for prefix,home in [('',w),('base-',prev)]:
    records=read(w/(prefix+'objects.json'))
    obj=home/'game-fields/obj/game'
    assert len(records)==59
    assert set(records)=={p.name for p in obj.glob('*.obj') if p.stem!='gsc_session'}
    for k,t in records.items():assert pin((obj/k).read_bytes())==t
r['generated']={p.name:pin(p.read_bytes()) for p in w.glob('*objects*') if p.suffix in ('.inc','.rsp')}
assert len(r['generated'])==6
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
    assert len(items)==1,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert (ordinary if name=='base' else compiled)[k.split('/candidate-src/')[1]]==v,k
    pre='base-' if name=='base' else ''
    assert {Path(p).name for p in local}>={'probe.c','gsc_session.c','gsc_session.h','g_cod1_campaign_features47.h',pre+'objects-prepare.inc',pre+'objects-gate.inc'}
    assert {k.split('/')[0] for k in local if '/candidate-src/' in k}=={'iteration-0600' if name=='base' else 'iteration-0601'}
    log=(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    have=int(name!='base')
    assert output.decode().strip()==f'PASS bsp={have} guards=26 profiles=3 singleLoad=1 mapCohort={have} loaderGuards={9+5*have}'
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==1 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(comparisons=18,mixed_refusals=8,profiles=3,bsp_gate=1,bsp_guards=26,loader_guards=14,
    actual_init_tested_in_components=False,controlled_provider_outcomes=True,other_game_objects=59,instrumented_tu=1)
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
print(r['total_units'],r['warnings'],r['observed']['bsp_guards'])
