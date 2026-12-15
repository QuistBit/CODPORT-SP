from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0524').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","session.inc","game.inc","frame.inc","scope.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","cases.py","fixture.py","owner.c","observer.inc","parts.json","objects.json","assets.json","probe.cmd","plain-clips.json","plain.txt","legacy.py","legacy.cmd","E0078_RAW.txt","legacy-game.txt","legacy-vm.txt","check.py","LIVE_QUESTION.txt","live.py","receipt.py","ENTRY.json"]:
    if '--build' in sys.argv and name in ('receipt.py','ENTRY.json'):continue
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
legacy=runpy.run_path(str(where/'legacy.py'),run_name='verify')
samples=runpy.run_path(str(where/'cases.py'),run_name='verify')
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
r=dict(experiment='E0526',parent='79d4d4de94aab75160b27109238fe556854d699d',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==8 and len(compiled)==1938
assert len(read(w/'objects.json'))==56
assert read(w/'assets.json')==read(ev/'iteration-0513/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='908b0ce29bbe08bef70b44931c7a7dad18870ad47376e4841f748862d3729b44'
ref=read(ev/'iteration-0517/ORIGINAL.json')
assert all(original[k]==ref[k] for k in ('game','engine','api'))
assert original['summary']==dict(episodes=42,commands=114,effects=90,prints=24,active_tags=126,a8=90,ac=21,ticks=189,denied=['method','receiver'])
assert len(original['episodes'])==42
for x in original['episodes']:
    event=x['operation'].count('effect')
    assert event==sum(y[0]==168 for y in x['ring'])
    assert event+x['operation'].count('print')==x['times'] and len(x['ticks'])<=5
assert max(x['times'] for x in original['episodes'])==5
r['generated']={f:pin((w/f).read_bytes()) for f in ('map.c','probe.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','vfs.py','objects.rsp','objects.json','parts.json')}
for n,f in [(523,'BUILD_INPUTS.json'),(517,'original.py'),(517,'ORIGINAL.json'),(517,'plain-clips.json'),(513,'parts.json'),(512,'REFERENCE.json'),(508,'REFERENCE.json'),(500,'original.py'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py'),(420,'compiler.py'),(401,'run_contact_entry.py'),(315,'run_partial_child.py')]:
    p=ev/f'iteration-{n:04d}'/f
    q=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert q==read(p.parent/'MANIFEST.json')['files'][f]
    r['tools'][f'{n}/{f}']=q
r['tools']['E0081']=pin((ev/'iteration-0079/original-getfloat-contract.json').read_bytes().replace(b'\r\n',b'\n'))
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

items=list((w/'legacy/deps').glob('*.json'))
assert len(items)==4,len(items)
local=deps(items)
for k,v in local.items():
    if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
assert {Path(p).name for p in local}>={'gsc_vm_native_turret_events.inc','gsc_session_r232_turrets.inc','g_cod1_native_turret_events.inc','gsc_vm_endon.inc','gsc_session.c','gsc_fixture.c','gsc_native_imports.c'}
for n in legacy['tests']:r['tools']['tools/tests/'+n]=pin((Path('tools/tests')/n).read_bytes())
q=read(ev/'iteration-0463/BUILD_INPUTS.json')
assert q['source']['changes']['src/game/cod1_gsc/gsc_vm_endon.inc']==compiled['src/game/cod1_gsc/gsc_vm_endon.inc']
assert text(w/'E0078_RAW.txt').startswith('native shot line 66 mode 1 bridge 0: t.outputs==')
assert text(w/'legacy-game.txt').strip()=='PASS actual GAME shot ticket/phase/nesting/retirement'
legacy_result=text(w/'legacy-vm.txt').splitlines()
assert len(legacy_result)==57 and legacy_result[-1]=='PASS native shot VM/Session bounded services'
for i,line in enumerate(legacy_result[:-1]):
    mode=i%14
    assert line.startswith('NS_CASE backend='+('control' if i<28 else 'stack')+' bridge='+str(i//14%2)+' mode='+str(mode)+' ok='+str(int(mode in (0,1,7)))+' ')
    if mode in (0,1):assert line.endswith('damage=1 death=1 outputs=896')
for k in ('game','vm','base'):
    raw=(w/'legacy'/(k+'.log')).read_bytes()
    assert b'error C' not in raw and b'error LNK' not in raw and b'C4013' not in raw
r['legacy']=dict(inputs=aggregate(local),count=len(local),cases=56,active_E0465=4,
    stale_expectation='E0078 expected self-cancellation of an executing task. Its unchanged VM assertion failed, before E0465 adjustment.',
    binaries={p.name:pin(p.read_bytes()) for p in (w/'legacy').glob('*.exe')})
for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==5,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','gsc_vm_r232_turrets.inc','gsc_session_r232_turrets.inc','g_cod1_turret_host.inc','g_cod1_turret_mount_host.inc','g_cod1_turret.h','bg_cod1_turret_resources.h','bg_cod1_turret_target.h','owner.c','g_cod1_gsc_test.c','samples.inc','observer.inc','gsc_vm_native_turret_events.inc','g_cod1_native_turret_events.inc','g_cod1_combat_capture.inc','g_cod1_combat_events.inc','g_cod1_turret_shot_host.inc','g_cod1_turret_animation_host.inc'}|{Path(k).name for k in changes}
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
    assert len(lines)==113 and lines[-1]=='PASS 56',lines[-2:]
    runs=lines[:-1:2];observations=lines[1:-1:2]
    counters=Counter()
    for i,(sample,line,v) in enumerate(zip(samples['tests']*2,runs,observations)):
        tag,script,hit,markers,calls,issue,direct=sample
        assert line.startswith(f'vm={i//28} case={i%28} name={tag} rc={int(not issue)} state={5 if issue else 3} reason='),line
        vals={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
        assert 'observed name='+tag+' ' in v
        assert vals['markers']==markers and vals['injected']==int(issue>3)
        assert vals['traces']==vals['typed']==(int(issue>3) if issue else calls)
        assert vals['operations']==(0 if direct else 1 if issue else calls)
        assert vals['staged']==2*vals['traces'] and vals['active']==vals['exposed']==vals['serial']==calls
        assert vals['hidden']==(2 if issue==4 else 0) and vals['discard']==vals['staged']-calls-vals['hidden']
        assert vals['pain']==int(hit==1 and not issue) and vals['death']==int(hit==2 and not issue)
        assert vals['healthDiff']==(30 if hit and not issue else 0)
        assert vals['remaining']==(0 if issue else 150)
        assert vals['ticket']==119592 and vals['row']==112 and vals['capacity']==1024 and vals['count']==164
        assert vals['malloc']==0 and vals['checks']>0
        counters.update(vals)
    assert counters['traces']==58 and counters['staged']==116 and counters['serial']==32
    assert counters['prepost']==566 and counters['replay']==64
    clips=read(w/(name+'-clips.json'))
    assert clips['previous']==read(ev/'iteration-0517/plain-clips.json')['sequence'] and clips['cases']==56
    assert clips['reads']==313 and clips['unique']==312 and clips['bytes']==1631920
    assert clips['sequence']=='e64fe11811ba29e4c19e5337afe0039e117aef8db2bfe449e83f3264cfe205cd'
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==5 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=56,original=original['game'],original_counts=original['summary'],
    calls=64,positive_sessions=24,refusals=32,injected_after_staging=counters['injected'],traces=counters['traces'],
    staged=counters['staged'],published=counters['exposed'],dropped=counters['discard'],foreign_epoch_hidden=counters['hidden'],
    pain=counters['pain'],death=counters['death'],same_tick_sequences=2,commands_per_sequence=5,
    current_own_endon=6,queued_cancel=2,queued_control=2,replay=counters['replay'],extra_negative=counters['prepost'],
    checks=counters['checks'],malloc_in_entity_host=counters['malloc'],ticket_size=119592,scene_row=112,capacity=1024,level_entities=164,
    instrumented_tu=5,other_game_objects=56,legacy_vm=56,legacy_expectation='E0465 active continuation',
    risk='Placement, mount state, physical clock and world trace controlled. Real animation resources and GAME damage. No owner ring, controller, visual result or cost equivalence claimed.',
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
