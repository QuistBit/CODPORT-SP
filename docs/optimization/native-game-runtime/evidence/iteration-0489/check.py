from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0489').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","prepare.py","prone_set.inc","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","compare.inc","assets.json","parts.json","objects.json","plain.txt","plain-clips.json","check.py"]:
    assert text(w/name)==text(where/name)
runpy.run_path(str(where/'fixture.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0491',parent='43e06dabbd06b9ef0c96d345662fc9828b9b6331',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==2
assert read(w/'objects.json')=={p.name:pin(p.read_bytes()) for p in (prev/'game-fields/obj/game').glob('*.obj') if p.stem not in {'g_cod1_entity_host','gsc_session'}}

assert pin((prev/'game-fields/bin/qagamex86.dll').read_bytes())==b['artifacts']['qagamex86.dll']
r['objects']=aggregate(read(w/'objects.json'))
assert len(read(w/'objects.json'))==58
for name in ('assets.json','parts.json'):
    assert read(w/name)==read(ev/'iteration-0481'/name)
for f in ['iteration-0418/probe.c','iteration-0471/probe.c','iteration-0482/original.py','iteration-0482/plain.txt','iteration-0478/map.c','iteration-0488/BUILD_INPUTS.json','iteration-0449/BUILD_INPUTS.json','iteration-0458/BUILD_INPUTS.json','iteration-0481/BUILD_INPUTS.json','iteration-0481/assets.json','iteration-0481/parts.json']+['iteration-0480/'+name for name in ('probe.c','map.c','fixture.py','filesystem.inc','vfs.py','probe.cmd')]:
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    r['tools'][f]=entry
    assert entry==read(p.parent/'MANIFEST.json')['files'][p.name]
def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local
assert text(ev/'iteration-0480/filesystem.inc')==text(w/'filesystem.inc')
for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==3
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','compare.inc','gsc_session.c','gsc_session_map_actor_animations.inc','g_cod1_actor_reserve.inc','g_cod1_actor_notify_names.inc','g_cod1_actor_active_prone.inc','g_cod1_actor_look_host.inc','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc',
        'g_cod1_entity_host.c','g_cod1_actor_generic_host.inc','g_cod1_actor_clone_storage45.h','g_cod1_actor_locomotion_resources.inc',
        'g_cod1_actor_immediate_host.inc','g_cod1_actor_registry.inc','cod1_actor_generic_metadata14.h','g_cod1_actor_xanim.inc','cod1_xanim_instance.h','cod1_actor_generic_tree14.h','cod1_actor_tree_clock14.h','g_cod1_actor_placed_init.inc'}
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
    traced={Path(k).name:v for k,v in local.items() if '/traced/' in k}
    assert set(traced)=={'g_cod1_entity_host.c','g_cod1_actor_active_prone.inc'}
    assert traced=={k:pin((w/'traced'/k).read_bytes()) for k in traced}
    ref=read(w/'REFERENCE.json')
    assert len(ref['cases'])==9
    trace=iter(lines)
    def take(prefix):
        line=next(trace)
        assert line.startswith(prefix+' '),line
        return [int(z) for z in line.split()[1:]]
    samples=commands=invocations=failures=0
    for wide in (0,1):
        for fault in range(12):
            nodes=fault not in (0,11)
            x=ref['cases'][fault] if fault<9 else None
            attempts=2+int(nodes)+int(fault==8)
            active=fault in (2,3,4,7,8,9,10)
            success=fault<9
            for j in range(1,attempts+1):
                update=j>1+int(nodes)
                if update:
                    step=j-1-int(nodes)
                    if step==1:
                        state=take('state')
                        assert state[:3]==[wide,fault,0]
                        rows=[take('sample') for _ in range(6)]
                        assert all(row[:3]==state[:3] for row in rows)
                        initial={str(row[3]):row[4:] for row in rows}
                        if x:
                            assert x['case']==fault and dict(rows=initial,angle=state[3],start=state[4],duration=state[5])==x['before']
                            samples+=6
                invoke=take('invoke')
                invoked=int(update and active)
                method=9 if update else (2 if j==1 else 3)
                assert invoke==[wide,fault,j,method,int(not update or success),5*invoked,invoked,0],invoke
                invocations+=1
                if not update:continue
                args=[take('cmd') for _ in range(5*invoked)]
                after=take('state')
                assert after[:3]==[wide,fault,step]
                rows=[take('sample') for _ in range(10 if active and success else 6)]
                assert all(row[:3]==after[:3] for row in rows+args)
                actual={str(row[3]):row[4:] for row in rows}
                assert actual['273']==initial['273']
                if x:
                    y=x['updates'][step-1]
                    assert [row[3:] for row in args]==[call[:5] for call in y['calls']]
                    assert all(call[5:]==[0,0] for call in y['calls'])
                    assert actual==y['rows'],(wide,fault,step,[(k,v,y['rows'].get(k)) for k,v in actual.items() if v!=y['rows'].get(k)])
                    assert after[3:]==[y['angle'],y['start'],y['duration']]
                    samples+=len(rows)
                    commands+=len(args)
                else:
                    assert actual==initial and state[3:]==after[3:]
                    failures+=1
            control=next(trace)
            assert control.startswith(f'vm={wide} case=3 constructed=1 hooks=1 entries=1 init=1 returned=1 checks={attempts} accepted={attempts} invokes={attempts} injected=0 rc={int(success)} state={3 if success else 5} reason=')
            assert control.endswith('reason=')==success
            assert take('retired')==[wide,fault,57 if wide else 10,1+(1+int(fault==8))*int(active and success),attempts,int(fault in (9,10))]
    assert next(trace,None) is None
    assert (samples,commands,invocations,failures)==(276,60,70,6)
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),resources=read(w/(name+'-clips.json')))
    assert result['resources']==dict(b['components']['plain']['resources'],cases=24)
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','resources'):
    assert r['components']['plain'][k]==r['components']['asan'][k]


r['observed']=dict(cases_per_mode=24,program_sizes=[10,57],invokes=70,expired=70,accepted_commands=64,
    complete_sequences=18,controlled_stops=6,original_scenarios=9,original_updates=10,
    original_active=6,original_ground_calls=0,original_rows=138,paired_rows=276,fields=8,
    paired_edits=60,port_committed_batches=12,port_inactive=8,port_aborted_batches=4,missing_bindings=2,
    original_dobj=False,live_playback=False,client_measured=False,reserve_resume_measured=False)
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
assert used==set(source['changed']),set(source['changed'])-used
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[85,61]
r['artifacts']['qagamex86.dll']=pin((w/'game-fields/bin/qagamex86.dll').read_bytes())
r['artifacts']['cgamex86.dll']=pin((w.parent/'iteration-0460/pair/bin/cgamex86.dll').read_bytes())
assert r['artifacts']['cgamex86.dll']==scope['b']['artifacts']['cgamex86.dll']
for binary in ('WolfSP.exe','uix86.dll'):
    r['artifacts'][binary]=pin((prior/'pair/bin'/binary).read_bytes())
    assert r['artifacts'][binary]==base['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert r['targets']['game']['local_inputs']==scope['b']['targets']['game']['local_inputs']
assert b'#define COD1_STATE_PROTOCOL 60 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=60
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed'])
