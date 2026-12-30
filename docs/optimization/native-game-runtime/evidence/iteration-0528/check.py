from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0528').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","occupants.inc","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","cases.py","CASES.json","fixture.py","observer.inc","roster.c","parts.json","objects.json","assets.json","probe.cmd","plain-clips.json","plain.txt","cost.py","measure.inc","clock.c","cost.cmd","reuse_cost.py","run_cost.py","COST.json","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
samples=runpy.run_path(str(where/'cases.py'),run_name='verify')
bench=runpy.run_path(str(where/'cost.py'),run_name='verify')
reused=runpy.run_path(str(where/'reuse_cost.py'),run_name='verify')
report=runpy.run_path(str(where/'run_cost.py'),run_name='verify')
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
r=dict(experiment='E0530',parent='945d640c1dbef839f2b9f5213b3daab580bc5b3c',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==6 and len(compiled)==1938
assert len(read(w/'objects.json'))==55
assert read(w/'assets.json')==read(ev/'iteration-0513/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(prev/'ORIGINAL.json')
assert pin((prev/'ORIGINAL.json').read_bytes())['sha256']=='6763c9d3f77c08ed1aaad70f520e1e1ebe88a6d45e01a02c7c27541f68f93dd5'
ref=read(ev/'iteration-0526/ORIGINAL.json')
assert all(original[k]==ref[k] for k in ('game','engine'))
assert len(original['vm'])==2 and all(len(k['rows'])==30 for k in original['vm'])
assert all(sum(int(t['locals'][0][0]==0)for t in s['rows'])==18 for s in original['vm'])
assert len(original['numeric']['cases'])==184
assert len(samples['tests'])==240 and len(samples['skips'])==8
assert {i for i in samples['skips']}|{t[2]for t in samples['tests'] if t[2]>=0}==set(range(207))
r['generated']={f:pin((w/f).read_bytes()) for f in ('map.c','probe.c','life.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','vectors.inc','vfs.py','objects.rsp','objects.json','parts.json')}
for n,f in [(527,'BUILD_INPUTS.json'),(527,'observer.inc'),(527,'ORIGINAL.json'),(527,'CASES.json'),(527,'plain.txt'),(527,'plain-clips.json'),(526,'BUILD_INPUTS.json'),(526,'original.py'),(526,'ORIGINAL.json'),(526,'plain-clips.json'),(463,'original.py'),(515,'life.c'),(402,'BINDINGS.json'),(517,'original.py'),(517,'ORIGINAL.json'),(517,'plain-clips.json'),(513,'parts.json'),(512,'REFERENCE.json'),(508,'REFERENCE.json'),(500,'original.py'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py'),(420,'compiler.py'),(401,'run_contact_entry.py'),(315,'run_partial_child.py')]:
    p=ev/f'iteration-{n:04d}'/f
    q=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert q==read(p.parent/'MANIFEST.json')['files'][f]
    r['tools'][f'{n}/{f}']=q
r['tools']['E0081']=pin((ev/'iteration-0079/original-getfloat-contract.json').read_bytes().replace(b'\r\n',b'\n'))
r['tools']['E0290']=pin((ev/'iteration-0288/NOTIFY_ARGUMENT_FLOW.json').read_bytes().replace(b'\r\n',b'\n'))
assert reused['q']['source']['after']['sha256']=='3797eedb9c554ac5ed80b4632801753d8886fe3fe0f28b497f3a8eaf77b432b5'
r['pilot']={'inputs':pin((w/'draft32/BUILD_INPUTS.json').read_bytes()),'reused':['gsc_fixture.obj','roster.obj','life.obj'],'scope':'Earlier clock width superseded. Only unchanged objects retained. Cost re-linked with final gsc_session.obj and matching GAME objects.'}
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
    assert 'C4244' not in counts and 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert lines[0]=='numeric=184 frame=32048 actor=13768 entity=3128 sentient=176 reply=8'
    assert len(lines)==1442 and lines[-1]=='PASS 480',lines[-2:]
    assert set(lines[1:-1:3])=={'R243 ACTOR_FLOAT_SESSION_BOUND typedNumberOrUndefined1 nonemptyPathHOLD1 noMAINSourceEntry1'}
    runs=lines[2:-1:3];observations=lines[3:-1:3]
    priorLines=(ev/'iteration-0527/plain.txt').read_text().splitlines()
    control=read(ev/'iteration-0527/CASES.json')['cases']
    assert read(w/'CASES.json')['cases'][:227]==control
    counters=Counter()
    for i,(sample,line,v) in enumerate(zip(samples['tests']*2,runs,observations)):
        tag,script,ori,fault,method,team,offset,count,player,success,reply_kind,bits,xyz=sample
        assert line.startswith(f'vm={i//240} case={i%240} name={tag} rc={success} state={3 if success else 5} reason='),line
        if not success:assert ('division by zero' if fault==24 else 'actor float query') in line,line
        vals={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
        assert v.startswith('observed name='+tag+' ')
        assert vals['fault']==fault and vals['injected']==int(fault in (1,2,3,4,5,6,7,11) or 35<=fault<=46 and fault!=38)
        called=int(fault not in (22,23,24))
        valid=int(success or 12<=fault<=15)
        assert vals['calls']==called and vals['hold']==called-valid
        assert vals['copies']==4*called and vals['replay']==vals['same']==valid
        assert vals['float']==valid*(reply_kind==1)
        assert vals['malloc']==(method!=1503) and vals['allocated']==32048*(method!=1503)
        if success and method==1503:
            assert vals['checks']==8 and vals['bindings']==1
            assert vals['compared']==(4 if fault==20 else 5)
            assert vals['span']==(11512 if fault==20 else 25280)
            assert vals['ready']==1 and vals['collect']==0
            assert vals['rows']==0,v
        if (i%240)<227:
            before=(i//240*227+i%240)*3
            expected=priorLines[2+before].split(' reason=')[0]
            prevCounts={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',priorLines[3+before])}
            assert line.split(' reason=')[0]==expected
            for key in ('active','wrote','calls','same','float','hold','copies','replay','retired','fault','injected'):
                assert vals[key]==prevCounts[key],(key,i)
        counters.update(vals)
    assert counters['calls']==474 and counters['same']==422 and counters['copies']==1896
    assert counters['injected']==38 and counters['checks']==4134 and counters['span']==11562352
    assert samples['summary']==dict(episodes=480,matched=398,negative=66,player=96,skips=samples['skips'])
    clips=read(w/(name+'-clips.json'))
    assert clips['cases']==480 and clips['reads']==263
    assert {k:v for k,v in clips.items()if k!='cases'}=={k:v for k,v in read(ev/'iteration-0526/plain-clips.json').items()if k!='cases'}
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=480,original=original['game'],original_interpreter=60,original_undefined=36,original_numeric=184,original_rows=207,matched=398,excluded=samples['skips'],
    calls=474,accepted=422,refusals=52,invalid_responses=8,pre_call_denials=6,successful_sessions=414,copies=1896,
    counts=dict(counters),instrumented_tu=6,other_game_objects=55,
    sizes=dict(frame=32048,sentient=176,actor=13768,entity=3128,reply=8),
    risk='Controlled membership and ownership, signed history. Nonempty path and motion unqualified. No live map acceptance. Cost relates only to the release script loop.',
    live_activation=False)
parent=read(ev/'iteration-0527/BUILD_INPUTS.json')
assert aggregate(scope['before'])==parent['source']['after']
assert len(report['data']['summary'])==8
r['cost']={'report':pin((w/'COST.json').read_bytes().replace(b'\r\n',b'\n')),'generated':aggregate(bench['generated']),'controls':454}
for idx,number in enumerate((527,528)):
    control=parent if number==527 else r
    inputs=scope['before'] if number==527 else compiled
    root=w.parent/('iteration-0'+str(number))
    folder=w/('series'+str(number))/'plain'
    items=list((folder/'deps').glob('*.json'))
    reused={}
    if len(items)==2:
        for unit in ('clock','roster'):
            old=w/('cost'+str(number))
            assert (old/(unit+'.c')).read_bytes()==(folder.parent/(unit+'.c')).read_bytes()
            items.append(old/'plain/deps'/(unit+'.c.json'))
            reused[unit+'.obj']=pin((old/'plain'/(unit+'.obj')).read_bytes())
    assert len(items)==4
    local=deps(items)
    for k,data in local.items():
        if '/candidate-src/' in k:assert inputs[k.split('/candidate-src/')[1]]==data,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','clock.c','roster.c','g_spawn.c','g_cod1_entity_host.c','g_cod1_ai_array_host.inc','g_cod1_actor_float.inc','observer.inc','samples.inc','g_cod1_entity_host.h'}
    for fn in ('gsc_session.obj','gsc_fixture.obj','life.obj'):
        assert pin((root/'plain'/fn).read_bytes())==control['components']['plain']['objects'][fn]
    objects=read(root/'objects.json')
    assert len(objects)==55 and pin((root/'objects.json').read_bytes())==control['generated']['objects.json']
    for fn,datum in objects.items():
        assert pin((root/'game-fields/obj/game'/fn).read_bytes())==datum
    log=(folder/'compile.log').read_bytes()
    assert b'C4013' not in log and b'C4098' not in log and b'error C' not in log
    assert all(x['binary']==pin((folder/'test.exe').read_bytes()) for x in report['records']if x['version']==number)
    r['cost'][str(number)]={'inputs':aggregate(local),'count':len(local),'warnings':log.count(b'warning C'),'log':pin(log),
        'binary':pin((folder/'test.exe').read_bytes()),'reused':reused,'objects':{p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')}}
    print('cost',number,len(local),log.count(b'warning C'))
r['observed']['measurement']='COST.json isolated player-free Actor group script, 128 warmup + 16000 measured calls per sample, order E0529 E0530 E0530 E0529'
r['observed']['receiver_actor']={'map_checks':8,'bindings':1,'ready':1,'arrays':0,'calls_to_malloc':0,'r242_comparisons':5,'compared_bytes':25280}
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
