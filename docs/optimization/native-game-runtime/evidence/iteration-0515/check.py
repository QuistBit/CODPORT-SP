from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0515').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","scan.py","SITES.json","original.py","ORIGINAL.json","registration.py","REGISTRATION.json","vm.inc","args.inc","session.inc","dispatch.inc","gate.inc","health.inc","life.inc","round.inc","shock.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","cases.py","fixture.py","monitor.inc","config.inc","observer.inc","life.c","parts.json","objects.json","assets.json","probe.cmd","plain-clips.json","plain.txt","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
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
r=dict(experiment='E0517',parent='19bcc59f19f747a5568874c86380068634a37ce4',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==15 and len(compiled)==1938
assert len(read(w/'objects.json'))==56
assert read(w/'assets.json')==read(ev/'iteration-0514/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
sites=read(w/'SITES.json')
assert sites['scripts']==809 and sites['stats']==dict(allowedstances=107,setnormalhealth=21,precacheshellshock=10,shellshock=6,getnormalhealth=5)
original=read(w/'ORIGINAL.json')
assert original['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577' and original['count']==218 and original['failed']==48
assert [original[k] for k in ('engine','api')]==[read(ev/'iteration-0512/REFERENCE.json')[k] for k in ('engine','api')]
r['generated']={f:pin((w/f).read_bytes()) for f in ('map.c','probe.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','vfs.py','objects.rsp','objects.json','parts.json')}
for n,f in [(514,'BUILD_INPUTS.json'),(514,'parts.json'),(512,'REFERENCE.json'),(508,'REFERENCE.json'),(500,'original.py'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py'),(420,'compiler.py')]:
    p=ev/f'iteration-{n:04d}'/f
    q=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert q==read(p.parent/'MANIFEST.json')['files'][f]
    r['tools'][f'{n}/{f}']=q
r['tools']['E0081']=pin((ev/'iteration-0079/original-getfloat-contract.json').read_bytes().replace(b'\r\n',b'\n'))
reg=read(w/'REGISTRATION.json')
assert reg['game']==original['game']
assert [[sum(len(v[k]) for v in reg[n]) for k in ['reads','writes']] for n in ('ordinary','last')]==[[5,2],[135,15]]
assert [row['errors'] for row in reg['controls']]==[['full'],[],['method']]
assert len(samples['good'])==170 and len(samples['errors'])==46 and len(samples['excluded'])==2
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
    assert len(items)==5,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','gsc_fixture.h','gsc_session.h','g_cod1_player_normal_health.inc','g_cod1_player_natives.inc','gsc_receiver_bind.inc','gsc_player_descriptor.inc','gsc_vm_player_natives.inc','gsc_session_modules.inc','g_cod1_player_lifetime.inc','g_cod1_player_lifetime.h','g_client.c','life.c','g_cod1_shellshock_host.inc','monitor.inc','cod1_normal_health14.h','samples.inc','observer.inc'}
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
    assert len(lines)==521 and lines[-1]=='PASS 130',lines[-2:]
    runs=lines[:-1:4];checks=lines[1:-1:4];tables=lines[2:-1:4];registrations=lines[3:-1:4]
    assert len(runs)==len(checks)==len(tables)==len(registrations)==130
    def parse(v):return {k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
    total=Counter();regressions={}
    for i,(sample,line,v,tab,regrow) in enumerate(zip(samples['sets']*2,runs,checks,tables,registrations)):
        tag,script,ids,fault,success=sample
        assert line.startswith(f'vm={i//65} case={i%65} name={tag} rc={success} state={3 if success else 5} reason='),line
        vals=parse(v);t=parse(tab);note=parse(regrow)
        assert v.startswith('observed name='+tag+' ')
        assert vals['fault']==fault and vals['injected']==int(fault>0 and fault!=11)
        assert vals['calls']+vals['pre']==len(ids) and vals['same']==(vals['calls'] if not fault else 0)
        assert vals['copies']==vals['calls']*2 and vals['repeated']==vals['same']
        assert vals['good']==len(ids)*success and vals['refused']==1-success-vals['pre']
        assert t['snapshots']==0 and t['checks']>0 and t['names']==note['calls']
        if t['names']:
            assert t['names'] in (3,16)
            assert note['traps']==note['slots']+note['markers']+note['writes']
            assert note['writes']==t['names']-1
            prev=regressions.setdefault(t['names'],note)
            assert prev==note
        else:assert not any(note.values())
        total.update(vals);total.update(t)
    print(total,regressions)
    assert total['good']==340 and total['calls']+total['pre']==454
    assert total['same']+total['pre']==432 and total['repeated']==total['same']
    assert regressions=={3:dict(calls=3,slots=152,markers=310,writes=2,traps=464,timing=11091,cfg=5544),16:dict(calls=16,slots=945,markers=1922,writes=15,traps=2882,timing=68824,cfg=34404)}
    clips=read(w/(name+'-clips.json'))
    assert clips==dict(read(ev/'iteration-0488/plain-clips.json'),cases=130),clips
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==5 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=130,authored=sites['stats'],
    original=original['game'],original_calls=218,original_errors=48,not_executed=['missing effect duration','extra stop parameter'],
    calls=total['calls'],compared=total['same'],accepted=total['good'],early_vm_errors=total['pre'],
    copied_refusals=total['copies'],repeat_refusals=total['repeated'],faults=22,
    config_registration=regressions,projection_writes=total['writes'],read_slots_at_player=total['reads'],
    real_actor_allocation=True,vm_scope=True,instrumented_tu=5,other_game_objects=56,
    risk='Controlled script, spawned client fields, configstrings and map. CGAME observes a packet. No visual or save qualification.',
    live_activation=False)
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
assert set(source['changed'])==used
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[85,61]
r['artifacts']['qagamex86.dll']=pin((w/'game-fields/bin/qagamex86.dll').read_bytes())
r['artifacts']['cgamex86.dll']=pin((w.parent/'iteration-0499/final/bin/cgamex86.dll').read_bytes())
assert r['artifacts']['cgamex86.dll']==scope['b']['artifacts']['cgamex86.dll']
for binary in ('WolfSP.exe','uix86.dll'):
    r['artifacts'][binary]=pin((prior/'pair/bin'/binary).read_bytes())
    assert r['artifacts'][binary]==base['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert r['targets']['game']['local_inputs']==b['targets']['game']['local_inputs']
assert b'#define COD1_STATE_PROTOCOL 60 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=60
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
