from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0532').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","query_math.inc","query_header.inc","query_descriptor.inc","query_vm.inc","query_session.inc","query_game.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","CASES.json","objects.json","map.c","probe.c","observer.inc","life.c","probe.cmd","plain.txt","regress.cmd","regress.py","check.py","LIVE_QUESTION.txt","live.py","receipt.py","ENTRY.json"]:
    if '--build' in sys.argv and name in ('receipt.py','ENTRY.json'):continue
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
r=dict(experiment='E0534',parent='aee9b9e6391d77b68a2b62a59681e7e5b48afae0',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==14 and len(compiled)==1939
assert len(read(w/'objects.json'))==56
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='128f8744715a6bd7f457aca7d73abc25026e13652ce524483fef34eef7015024'
ref=json.loads(scope['prior'](521,'ORIGINAL.json'))
for k in ('game','engine','api'):assert original[k]==ref[k]
assert len(original['rows'])==276 and original['factor']==0x3d68ba2e
assert original['counts']==dict(cases=276,speed=112,wheel=122,path=36,contact=40,missing=14,fallback=26,
    errors=dict(label=12,**{'class':21},missing=3,receiver=6),extra=86,division=36,reciprocal=15)
scan=read(ev/'iteration-0530/SITES.json')
hits=[(p['path'],v['line'])for p in scan['sites'] for v in p['calls']if v['kind']=='getspeedmph']
wheels=[(p['path'],v['line'])for p in scan['sites'] for v in p['calls']if v['kind']=='getwheelsurface']
assert len(hits)==15 and ('maps/_truck.gsc',228) in hits and wheels==[('maps/_treads.gsc',69)]
assert read(w/'CASES.json')==dict(cases=310,matched=274,success=244,calls=310,control=4,sinks=118,raw=pin((w/'ORIGINAL.json').read_bytes()))
assert len(fixture['plan'])==310 and int(b['protocol'])==61
r['generated']={f:pin((w/f).read_bytes())for f in ('objects.rsp','samples.inc','objects.json','CASES.json')}
for n,f in [(531,'BUILD_INPUTS.json'),(530,'SITES.json'),(521,'ORIGINAL.json'),(521,'original.py'),(519,'ORIGINAL.json'),(500,'original.py'),(420,'compiler.py'),(401,'run_contact_entry.py'),(315,'run_partial_child.py')]:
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

for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==5,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','life.c','map.c','observer.inc','samples.inc','gsc_fixture.c','gsc_session.c','g_cod1_entity_host.c','g_cod1_gsc_test.c','gsc_session_vehicle_spawn.inc','gsc_vm_vehicle_spawn.inc'}|{Path(k).name for k in changes}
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
    plan=fixture['plan']
    assert len(lines)==1242 and lines[-1]=='PASS 620'
    counters=Counter()
    for i,(p,line,q)in enumerate(zip(plan*2,lines[:-2:2],lines[1:-2:2])):
        f=p['fault'];ok=p['ok'];reads=p['reads']
        assert line.startswith(f"vm={i//310} id={p['id']} status={ok} ok={ok} state={3 if ok else 5} reason="),line
        if not ok:
            refusal={29:'division by zero',2:'native method callback retired its receiver'}.get(f,
                'vehicle '+('speed'if p['kind']==13 else 'wheel')+' read refused or expired')
            assert refusal in line,line
        v={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',q)}
        callbacks=1 if f==10 else 6*reads if ok or 1<=f<=20 else 0
        assert v==dict(kind=p['kind'],count=reads,accepted=ok*reads,transported=p['sinks'],
            foreign=4*reads,stale=reads-int(not i),repeated=reads-int(f in (21,25,26,27)),
            callbacks=callbacks,injected=int(1<=f<=20 or 22<=f<=24)),q
        counters.update(v)
        counters.update(path=int(bool(p['path'])),contact=int(bool(p['contact'])),
            matched=int(p['id']<300),success=ok)
    assert counters['matched']==548 and counters['success']==488
    assert lines[-2]=='calls=620 accepts=490 transported=236 paths=72 contacts=80 copies=2480 replay=612 expired=619 callbacks=3170 edits=46 width=6 sample=48 row=1080'
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==5 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
previous=runpy.run_path(str(where/'regress.py'),run_name='verify')
r['legacy']={}
for num in (521,522):
    key=f'legacy{num}'
    old=w.parent/f'iteration-0{num}'
    ready=read(ev/old.name/'BUILD_INPUTS.json')
    approved=read(old/'plain-inputs.json')
    folder=w/key
    local=deps((folder/'deps').glob('*.json'))
    external={k for k in local if '/candidate-src/'not in k}
    assert external=={old.name+'/'+f for f in ('map.c','life.c','probe.c','samples.inc','observer.inc')},external
    for k,v in local.items():
        assert (approved[k]if k in external else compiled[k.split('/candidate-src/')[1]])==v,k
    objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')}
    assert set(objects)=={'map.obj','life.obj','probe.obj'}
    assert {'gsc_fixture.h','gsc_session.h','g_cod1_vehicle_methods.inc','bg_cod1_vehicle14.h'}<={Path(k).name for k in local}
    out=pin((w/(key+'.txt')).read_bytes())
    assert out==ready['components']['plain']['output']
    log=(folder/'compile.log').read_bytes()
    assert not any(x in log for x in (b'error C',b'error LNK',b'C4013',b'C4133',b'C4047'))
    r['legacy'][key]=dict(inputs=aggregate(local),objects=objects,
        binary=pin((folder/'test.exe').read_bytes()),output=out,compile=pin(log),warnings=log.count(b'warning C'))
r['observed']=dict(session_backends=2,sessions=620,original=original['game'],original_counts=original['counts'],
    calls=620,compared=548,matched_values=468,matched_refusals=80,accepted=490,
    transports=236,paths=72,contacts=80,foreign=2480,replay=612,expired=619,callbacks=3170,changed=46,
    real_vehicle_factory='C47 only',samples=2,sample_bytes=48,vehicle_row_bytes=1080,
    legacy_commands=150,legacy_conversion=72,instrumented_tu=5,other_game_objects=56,
    risk='The selected spawn is a real C47 factory call with controlled definition, world and DObj. Other vehicle types, material contacts, speed inputs, path graph and health are controlled. No road-vehicle factory or live contact loop. The speed sink observes the VM operand without applying a command.',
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
