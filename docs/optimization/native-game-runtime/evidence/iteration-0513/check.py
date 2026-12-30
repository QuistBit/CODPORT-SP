from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0513').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","scan.py","INDEX.json","REQUESTED.json","prepare.py","bound.inc","map-api.inc","session.inc","game.inc","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","commands.inc","parts.json","objects.json","assets.json","plain.txt","plain-clips.json","coverage.py","coverage-plain.txt","coverage-plain-clips.json","life.py","life_fixture.c","life_session.c","life_source.inc","life_body.inc","life-plain.txt","life-plain-clips.json","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
fixture=runpy.run_path(str(where/'fixture.py'),run_name='verify')
coverage=runpy.run_path(str(where/'coverage.py'),run_name='verify')
life=runpy.run_path(str(where/'life.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0515',parent='b83963455ee28173ca2dedaad1888080269dc3af',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==9 and len(compiled)==1938
assert len(read(w/'objects.json'))==57
assert len(read(w/'REQUESTED.json')['records'])==42
assert read(w/'REQUESTED.json')==read(ev/'iteration-0512/REQUESTED.json')
assert read(w/'assets.json')==read(ev/'iteration-0512/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
idx=read(w/'INDEX.json')
assert (idx['leaves'],idx['entries'],idx['resource_names'],idx['gsc'])==(1937,2077,2957,901)
assert idx['absent']==[48,49] and idx['observed_references']==[] and len(idx['children'])==15
assert idx['catalog']==pin((w.parent/'iteration-0418/human.atr').read_bytes())['sha256']
r['generated']={f:pin((w/f).read_bytes()) for f in ('map.c','probe.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','compare.inc','vfs.py','probe.cmd','requested.inc','requested_support.inc','requested_map.c','requested_probe.c','requested_compare.inc','requested_vfs.py','coverage.cmd','objects.rsp','objects.json','parts.json','life_map.c','life_probe.c','life_support.inc','life_filesystem.inc','life_vfs.py','life.cmd')}
for n,f in [(512,'BUILD_INPUTS.json'),(512,'REQUESTED.json'),(512,'coverage-plain.txt'),(488,'fixture.py'),(488,'compare.inc'),(488,'parts.json'),(480,'fixture.py'),(480,'vfs.py'),(408,'ORIGINAL.json')]:
    p=ev/f'iteration-{n:04d}'/f
    q=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    assert q==read(p.parent/'MANIFEST.json')['files'][f]
    r['tools'][f'{n}/{f}']=q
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
    assert len(items)==10,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','requested_probe.c','requested_map.c','life_probe.c','life_fixture.c','life_session.c','life_map.c','gsc_vm_animation_namespace.inc','gsc_session_animation_namespace.inc','g_cod1_actor_locomotion_resources.inc','requested_compare.inc','compare.inc'}
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()+b'\n'+(folder/'coverage.log').read_bytes()
    log+=b'\n'+(folder/'life-vm.log').read_bytes()+b'\n'+(folder/'life.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==179
    runs=[v for v in lines if v.startswith('vm=')]
    assert len(runs)==24 and sum('rc=1 ' in line for line in runs)==4
    for i,v in enumerate(runs):
        assert v.startswith(f'vm={i//12} case=3 constructed=1 hooks=1 entries=1 init=1 returned=1 ')
        if i%12>=9:assert 'checks=2 accepted=2 invokes=1' in v and f'GetFloat({12-i%12})' in v
    edits=[v for v in lines if v.startswith('set ')]
    assert len(edits)==66 and sum('ok=1 ' in v for v in edits)==52
    def series(k):return [int(l.split(k+'=')[1].split(' ')[0]) for l in lines if l.startswith('retired ')]
    assert series('success')==2*[5,5,0,2,2,4,3,0,2,1,1,1]
    assert series('expired')==2*[5,5,1,3,3,5,4,1,3,1,1,1]
    assert series('projected')==2*[15,15,0,7,7,15,11,0,7,6,6,6]
    assert series('nodes')==9*[10]+3*[6]+9*[58]+3*[54]
    retained=[list(map(int,re.findall(r'\d+',v))) for v in lines if v.startswith('retained ')]
    assert retained==[[3,263,10]]*9+[[1,263,6]]*3+[[43,286,58]]*9+[[41,286,54]]*3
    clips={}
    for key in ('','coverage-','life-'):
        seen=read(w/(key+name+'-clips.json'))
        assert seen['cases']==(2 if key else 24) and len(seen['profiles'])==2
        clips[key or 'controls']=seen['profiles']
    assert clips['controls'][0]=={k:v for k,v in read(ev/'iteration-0488/plain-clips.json').items() if k!='cases'}
    assert clips['coverage-'][0]==clips['coverage-'][1]
    for out,count,size in zip(clips['controls']+clips['coverage-'],[263,286,305,305],[1475285,1549905,1574146,1574146]):
        assert out['reads']==out['unique']==count and out['bytes']==size and len(out['sequence'])==64
    extra=(w/('coverage-'+name+'.txt')).read_bytes()
    assert extra.count(b'catalog 88 clips 305 requested 42 present 42')==2 and extra.count(b'retired 42 / 42')==2
    assert extra.count(b'checks=42 accepted=42 invokes=42 injected=0 rc=1 state=3')==2
    lifeOut=(w/('life-'+name+'.txt')).read_bytes()
    assert len(lifeOut.splitlines())==15
    for case in range(13):
        installed=int(case in (0,1,2,3,5,7))
        retainedLeaves=[1,15,1,0]+[1]*9
        nodes=[6,24,8,4]+[6]*9
        assert f'case {case} retained {retainedLeaves[case]} nodes {nodes[case]} install {installed} retired 3 outstanding 0'.encode() in lifeOut
    for case in [8,9]:
        assert f'vm=missing case={case} opened=122 closed=122 empty=1'.encode() in lifeOut
    assert all(v['reads']==123 and v['unique']==123 for v in clips['life-'])
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips)
    assert len(result['objects'])==10
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),extended=pin(extra),coverage=pin((folder/'coverage.exe').read_bytes()),lifetime=pin(lifeOut),life_binary=pin((folder/'life.exe').read_bytes()))
    assert not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','extended','lifetime','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=24,map_commands=66,accepted=52,projected=190,expired=66,
    real_actor_allocation=True,vm_scope=True,instrumented_tu=4,other_game_objects=57,
    requested_resource_cases=2,requested_leaf_count=42,requested_leaf_ready=42,installed=84,
    startup_resources=[263,286,305],reads=[263,286,305],loaded_bytes=[1475285,1549905,1574146],
    lifetime=13,retained_complete=15,retained_individual=1,missing_files=2,failed_allocations=3,
    cold_expiry=1,owner_addresses_preserved=5,owner_allocations_retired=39,diagnostic_retries_excluded=True,
    risk='Controlled program, early map only. Header precache has separate IO. No native late frame, DObj or game proof.',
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
print(r['total_units'],r['warnings'],r['observed']['map_commands'])
