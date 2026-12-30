from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0548').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","geometry.py","original.py","ORIGINAL.json","precision.py","PRECISION.json","BASELINE.json","full.py","prepare.py","point.inc","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","engine.c","geom.py","geometry.cmd","engine-inputs.json","fixture.py","objects.json","reused.json","map.c","probe.c","brush.c","roster.c","cases.py","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0550',parent='2cde86a0bb9e47ba03ba35bd30b86c94cea39621',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==2 and len(compiled)==1939
from collections import Counter
import re
assert len(read(w/'objects.json'))==55
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='33d582758f22283d60ddd0f6d66c0b9fda40949468f90817e05b874fab3a08a1'
ref=json.loads(scope['prior'](535,'ORIGINAL.json'))
for k in ('game','engine','api'):assert original[k]==ref[k]
stats=original['stats']
assert stats==dict(points=16371,inside=13951,box_only=920,models=100,inclined=14)
assert all(original['calls'][k]==32742 for k in ('int','brush','leaf','entity','contact','transform'))
assert len(original['inputs'])==6
assert pin((w/'contacts.bin').read_bytes())==original['records']
reused=read(w/'reused.json')
verified=json.loads(scope['prior'](546,'BUILD_INPUTS.json'))['components']
for name,v in reused.items():
    assert v['inputs']==334 and v['objects']==[verified[name]['objects'][k+'.obj']for k in ('gsc_fixture','gsc_session')]
    p=w.parent/'iteration-0546'/name
    assert pin((p/'server.log').read_bytes()+b'\n'+(p/'vm.log').read_bytes()+b'\n'+(p/'compile.log').read_bytes())==verified[name]['compile']
    assert (w/name/'vm.log').read_bytes()==(p/'vm.log').read_bytes()
assert {k for k in changes}=={'src/game/gsc_host/g_cod1_spatial_natives.inc','src/qcommon/cm_trace.c'}
r['reused_vm']=reused
atr=pin((w.parent/'iteration-0418/human.atr').read_bytes())
assert atr['sha256']=='9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c'
r['catalog']=atr
baseline=read(w/'BASELINE.json')
assert pin((w/'BASELINE.json').read_bytes())['sha256']=='37e5b63b1e047dad0eb391fa17911332063f46230cc700a3adb362035ef35779'
for k,v in baseline['changes'].items():assert changes[k]==v
assert baseline['files']['contacts.bin']==original['records']
assert baseline['files']['probe.c']==pin((w/'probe.c').read_bytes())
assert baseline['result'].split()[4]=='268'
precision=read(w/'PRECISION.json')
assert pin((w/'PRECISION.json').read_bytes())['sha256']=='c29a4e5f4e4d4b426970c222e674861438393082f1181af62731371f2bcec9dd'
assert precision['cases']==original['records']
assert precision['counts']==dict(models=100,points=16371,inclined=14,inclined_points=2344,only_narrow=116,only_wide=18,cw24_vs_narrow=0,cw24_vs_default=134)
assert set(precision['precision'].values())=={'0x23f'}
r['precision']=precision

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

engine_records=read(w/'engine-inputs.json')
engine=fixture['engine']
assert len(engine_records['objects'])==17 and engine_records['objects']==engine['objects']
assert engine_records['units']==engine['parts'] and pin((w/'real.inc').read_bytes())==engine_records['glue']
cm_inputs=deps([w/'geometry/engine.json'])
for k,v in cm_inputs.items():
    if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
assert {Path(k).name for k in cm_inputs}>={'engine.c','real.inc','server.h'}
cm_abi=pin((w/'geometry/geometry.dll').read_bytes())
cm_log=(w/'geometry/compile.log').read_bytes()
assert b'warning C' not in cm_log and b'error' not in cm_log
assert 'Swap_Init();' in text(w/'engine.c')
r['cm']=dict(engine=engine_records,driver=aggregate(cm_inputs),driver_count=len(cm_inputs),binary=cm_abi,
    library=pin((w/'geometry/geometry.lib').read_bytes()),compile=pin(cm_log))
for mode in ['plain','asan']:assert pin((w/mode/'geometry.dll').read_bytes())==cm_abi

for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==6,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','brush.c','roster.c','gsc_fixture.c','gsc_session.c','g_trigger.c','g_spawn.c','g_cod1_entity_host.c','g_cod1_trigger_damage.inc','g_cod1_script_thread_authority.inc','g_cod1_spatial_natives.inc'}|{Path(k).name for k in changes if k.startswith('src/game/') }
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    parts={}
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
    assert lines==['map 3 177','guards 76','map 6 144','map 8 151','map 10 124','map 12 183','map 22 129',
        'geometry 100 16371 13951 0 15 32819 76 16757 32874 3 65591','PASS 30'],lines
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(original=original['game'],engine=original['engine'],cases=original['records'],source_maps=6,
    models=100,points=16371,contacts=32742,disagreements=0,unexpected_box_hits=920,calls=30,guards=76,
    real_geometry_objects=17,other_game_objects=55,instrumented_tu=6,box_callbacks=32874,player_capsules=3,lease_checks=65591,
    risk='Controlled original imports with real brush data. Component driver loads real BSP into CM, supplies model/link and script inputs, and runs two VM backends. Does not establish event delivery, general moving shapes or live session results.',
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
for name in targets:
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
    r['artifacts'][binary]=pin((w/'game-fields/bin'/binary).read_bytes())
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert r['targets']['game']['local_inputs']==b['targets']['game']['local_inputs']
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=61
assert r['targets']['game']['tu']==60 and r['targets']['cgame']['tu']==33 and r['targets']['wolf']['tu']==62
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_utils.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])
