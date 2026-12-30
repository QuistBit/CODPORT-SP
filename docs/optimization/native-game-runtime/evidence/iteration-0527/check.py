from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0527').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","prepare.py","distance.inc","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","cases.py","CASES.json","fixture.py","observer.inc","roster.c","parts.json","objects.json","assets.json","probe.cmd","plain-clips.json","plain.txt","check.py"]:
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
r=dict(experiment='E0529',parent='cf1f3582ae1bc4556926d57c0a48db6fcc0e49bc',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==6 and len(compiled)==1938
assert len(read(w/'objects.json'))==55
assert read(w/'assets.json')==read(ev/'iteration-0513/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='6763c9d3f77c08ed1aaad70f520e1e1ebe88a6d45e01a02c7c27541f68f93dd5'
ref=read(ev/'iteration-0526/ORIGINAL.json')
assert all(original[k]==ref[k] for k in ('game','engine'))
assert len(original['vm'])==2 and all(len(k['rows'])==30 for k in original['vm'])
assert all(sum(int(t['locals'][0][0]==0)for t in s['rows'])==18 for s in original['vm'])
assert len(original['numeric']['cases'])==184
assert len(samples['tests'])==227 and len(samples['skips'])==8
assert {i for i in samples['skips']}|{t[2]for t in samples['tests'] if t[2]>=0}==set(range(207))
r['generated']={f:pin((w/f).read_bytes()) for f in ('map.c','probe.c','life.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','vectors.inc','vfs.py','objects.rsp','objects.json','parts.json')}
for n,f in [(526,'BUILD_INPUTS.json'),(526,'original.py'),(526,'ORIGINAL.json'),(526,'plain-clips.json'),(463,'original.py'),(515,'life.c'),(402,'BINDINGS.json'),(517,'original.py'),(517,'ORIGINAL.json'),(517,'plain-clips.json'),(513,'parts.json'),(512,'REFERENCE.json'),(508,'REFERENCE.json'),(500,'original.py'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py'),(420,'compiler.py'),(401,'run_contact_entry.py'),(315,'run_partial_child.py')]:
    p=ev/f'iteration-{n:04d}'/f
    q=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert q==read(p.parent/'MANIFEST.json')['files'][f]
    r['tools'][f'{n}/{f}']=q
r['tools']['E0081']=pin((ev/'iteration-0079/original-getfloat-contract.json').read_bytes().replace(b'\r\n',b'\n'))
r['tools']['E0290']=pin((ev/'iteration-0288/NOTIFY_ARGUMENT_FLOW.json').read_bytes().replace(b'\r\n',b'\n'))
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
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','g_cod1_entity_host.c','g_cod1_actor_registry.inc','g_cod1_player_lifetime.inc','g_cod1_actor_script_fields.inc','samples.inc','vectors.inc','g_spawn.c','roster.c','g_cod1_ai_array_host.inc','g_cod1_actor_observation.inc','life.c','g_client.c','observer.inc'}|{Path(k).name for k in changes if not k.endswith('g_cod1_gsc_test.c')}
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
    assert lines[0]=='numeric=184 frame=32152 actor=13768 entity=3128 sentient=176 reply=8'
    assert len(lines)==1364 and lines[-1]=='PASS 454',lines[-2:]
    assert set(lines[1:-1:3])=={'R243 ACTOR_FLOAT_SESSION_BOUND typedNumberOrUndefined1 nonemptyPathHOLD1 noMAINSourceEntry1'}
    runs=lines[2:-1:3];observations=lines[3:-1:3]
    counters=Counter()
    for i,(sample,line,v) in enumerate(zip(samples['tests']*2,runs,observations)):
        tag,script,ori,fault,method,team,offset,count,player,success,reply_kind,bits,xyz=sample
        assert line.startswith(f'vm={i//227} case={i%227} name={tag} rc={success} state={3 if success else 5} reason='),line
        if not success:assert ('division by zero' if fault==24 else 'actor float query') in line,line
        vals={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
        assert v.startswith('observed name='+tag+' ')
        assert vals['fault']==fault and vals['injected']==int(fault in (1,2,3,4,5,6,7,11))
        called=int(fault not in (22,23,24))
        valid=int(success or 12<=fault<=15)
        assert vals['calls']==called and vals['hold']==called-valid
        assert vals['copies']==4*called and vals['replay']==vals['same']==valid
        assert vals['float']==valid*(reply_kind==1)
        assert vals['malloc']==called and vals['allocated']==32152*called
        if success and method==1503:
            assert vals['checks']==191 and vals['bindings']==25
            assert vals['compared']==(52 if fault==20 else 65)
            assert vals['span']==(149656 if fault==20 else 328640)
            assert vals['ready']==6 and vals['collect']==4
            assert vals['rows']==4*(vals['active']-player),v
        counters.update(vals)
    assert counters['calls']==448 and counters['same']==418 and counters['copies']==1792
    assert counters['injected']==16 and counters['checks']==82458 and counters['span']==139662832
    assert samples['summary']==dict(episodes=454,matched=398,negative=44,player=96,skips=samples['skips'])
    clips=read(w/(name+'-clips.json'))
    assert clips['cases']==454 and clips['reads']==263
    assert {k:v for k,v in clips.items()if k!='cases'}=={k:v for k,v in read(ev/'iteration-0526/plain-clips.json').items()if k!='cases'}
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=454,original=original['game'],original_interpreter=60,original_undefined=36,original_numeric=184,original_rows=207,matched=398,excluded=samples['skips'],
    calls=448,accepted=418,refusals=30,invalid_responses=8,pre_call_denials=6,successful_sessions=410,copies=1792,
    counts=dict(counters),instrumented_tu=6,other_game_objects=55,
    sizes=dict(frame=32152,sentient=176,actor=13768,entity=3128,reply=8),
    risk='Controlled membership and ownership, signed history. Nonempty path and motion unqualified. No live map acceptance or timing claims.',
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
