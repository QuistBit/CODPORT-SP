from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0518').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","catalog.c","catalog.py","probe.cmd","BASE.json","original.py","ORIGINAL.json","clock.py","CLOCK.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","engine.cmd","engine.py","LINK_INPUTS.json","PLAIN.json","clock.c","clock.cmd","match.py","session.c","vm.cmd","VM.txt","check.py","LIVE_QUESTION.txt","live.py","receipt.py","ENTRY.json"]:
    if '--build' in sys.argv and name in ('receipt.py','ENTRY.json'):continue
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
link=runpy.run_path(str(where/'engine.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0520',parent='bc31b663f57317381e3bcde22522b084bb2b8487',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==2 and len(compiled)==1938
assert b['source']['after']['sha256']=='cfe21cc6742be2365670858a4ab70f82b6b83af5618c08436054fc53ee71ebad'
assert scope['pin']((prev/'candidate-src/src/qcommon/cod1_actor_generic_metadata14.h').read_bytes())==scope['before']['src/qcommon/cod1_actor_generic_metadata14.h']
original=read(w/'ORIGINAL.json')
assert original['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577' and original['engine']==read(ev/'iteration-0517/ORIGINAL.json')['engine']
assert len(original['empty'])==4 and {v[2] for v in original['empty']}=={2} and original['end_id']==1 and original['zero_after_end']
assert len(original['rows'])==34 and sum(len(v)-1 for k,v in original['rows'])==93
r['libraries']=link['reuse']
for n,f in [(517,'BUILD_INPUTS.json'),(517,'ENTRY.json'),(513,'INDEX.json'),(500,'original.py'),(499,'BUILD_INPUTS.json'),(458,'BUILD_INPUTS.json'),(412,'clock.py'),(412,'original.py'),(411,'original.py'),(407,'original.py'),(404,'exchange.py'),(402,'audit.py'),(394,'session_probe.c'),(341,'verify_retail_grenade_engine_paths.py'),(420,'compiler.py'),(401,'run_contact_entry.py'),(315,'run_partial_child.py')]:
    p=ev/f'iteration-{n:04d}'/f
    q=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    manifest=read(p.parent/'MANIFEST.json')
    assert q==(manifest if n==341 else manifest['files'])[f],(n,f)
    r['tools'][f'{n}/{f}']=q
r['tools']['E0081']=pin((ev/'iteration-0079/original-getfloat-contract.json').read_bytes().replace(b'\r\n',b'\n'))
samples=read(w/'BASE.json')
fixed=read(w/'PLAIN.json')
asan=read(w/'ASAN.json')
assert asan==dict(fixed,mode='asan')
assert fixed['matches']==34 and samples['rows']==fixed['baseline_masked']
assert samples['inputs']==fixed['inputs']==original['inputs']
assert samples['packet']==fixed['packet']
assert samples['totals']==dict(fixed['totals'],metadata=34,generic_metadata=17)
assert fixed['totals']==dict(clips=2957,declared=1935,generic=1935,authored=2716,empty_events=4,
                             empty=4,generic_empty=2,root=7,static=30,generic_static=15)
refusals={k for ids,k,n,f,v,m in samples['observed'] if 'metadata' in f}
assert refusals==set(dict(original['rows']))
assert len([1 for ids,k,n,f,v,m in fixed['observed'] if ids==[242] and n==11890 and m[-2:]==[[67,6],[67,0]]])==1
clock=read(w/'CLOCK.json')
assert clock['inputs']==original['inputs'] and (clock['steps'],clock['ticks'],clock['calls'])==(216,190,37)
assert {item['clip'] for item in clock['cases']}==refusals
allsteps=[row[:7]+row[7] for item in clock['cases'] for row in item['trace']]
assert len(allsteps)==216 and sum(len(row)-7 for row in allsteps)==37 and sum(row[2] for row in allsteps)==26
for item in clock['cases']:
    if item['nodes']==[242]:
        assert [row[7] for row in item['trace'] if row[0]==45]==[[87,88],[]]
        assert [row[7] for row in item['trace'] if row[0]==47]==[[64],[64]]
assert sum(not item['sent'] for item in clock['cases'])==30
r['observed']=dict(calls=clock['calls'],steps=clock['steps'],ticks=clock['ticks'],events=aggregate(allsteps),before=samples['totals'],after=fixed['totals'],
                   metadata=aggregate(original['rows']),input_sha256=fixed['inputs'],catalog_result=fixed['rows'],vm_sessions=8,vm_refusals=56)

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

old=deps([w/'base/deps.json'])
for k,v in old.items():
    if '/candidate-src/' in k:assert scope['before'][k.split('/candidate-src/')[1]]==v,k
assert 'iteration-0517/candidate-src/src/qcommon/cod1_actor_generic_metadata14.h' in old
r['components']['base']=dict(exe=pin((w/'base/test.exe').read_bytes()),compile=pin((w/'base/compile.log').read_bytes()),inputs=aggregate(old))
for name in ('plain','asan'):
    folder=w/name
    items=[folder/'deps.json',folder/'clock-deps.json',*(folder/'vm/deps').glob('*.json')]
    assert len(items)==5,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'clock.c','session.c','catalog.c','gsc_fixture.c','gsc_session.c','gsc_vm_actor_methods.inc','cod1_actor_generic_metadata14.h','cod1_xanim_clock.h','gsc_session_actor_methods.inc'}
    log=b'\n'.join((folder/file).read_bytes() for file in ('compile.log','clock-build.log','vm/deps.log','vm/compile.log'))
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert lines[-1]=='matched original 34 preserved 2923'
    assert text(folder/'clock.txt').strip()==f"matched 34 216 37 {aggregate(allsteps)['sha256']}"
    expected=[f'backend={i} case={j} mask={v} calls=1' for i in [0,1] for j,v in enumerate([50,66,50,98])]
    assert text(folder/'vm.txt').splitlines()==text(w/'VM.txt').splitlines()==expected+['PASS prediction payload sessions=8 negatives=56']
    result['evidence']={k:pin((folder/k).read_bytes()) for k in ('clock.exe','test.exe','vm/vm.exe','clock.txt','vm.txt')}
    r['components'][name]=result
    print(name,len(local),sum(counts.values()),counts)
assert r['components']['plain']['inputs']==r['components']['asan']['inputs']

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
for name in ['game','wolf']:
    dest=w/('game-fields' if name=='game' else 'engine')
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
    assert 'src/qcommon/cod1_actor_generic_metadata14.h' in seen
    if name=='wolf':
        assert 'src/server/sv_cod1_play_api.inc' in seen and r['targets']['wolf']['tu']==62
assert set(source['changed'])==used
c=w.parent/'iteration-0499/final/obj/cgame'
config=targets['cgame']
units={}
depset={}
for idx,group in enumerate(config['compile']):
    hdr=sets[group['headers']]
    for src in group['sources']:
        details=read(c/'dependencies'/(Path(src).name+'.json'))['Data']
        seen={}
        for f in [details['Source']]+details['Includes']:
            path=Path(f).resolve()
            if not path.is_relative_to(c.parent/'inputs'):
                assert 'microsoft visual studio' in f.lower() or 'windows kits' in f.lower()
                continue
            key=path.relative_to(c.parent/'inputs').as_posix()
            name=hdr.get(key,key)
            seen[key]=pin((s/name).read_bytes())
            depset[name]=seen[key]
        assert src in seen and src not in units
        units[src]=[group['headers'],len(seen),aggregate(seen)]
client=read(ev/'iteration-0499/BUILD_INPUTS.json')
assert aggregate(units)==client['module']['groups'] and aggregate(depset)==client['module']['inputs']
r['client']=dict(units=len(units),dependencies=len(depset),inputs=aggregate(depset))
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[85,61]
r['artifacts']['qagamex86.dll']=pin((w/'game-fields/bin/qagamex86.dll').read_bytes())
r['artifacts']['cgamex86.dll']=pin((w.parent/'iteration-0499/final/bin/cgamex86.dll').read_bytes())
assert r['artifacts']['cgamex86.dll']==scope['b']['artifacts']['cgamex86.dll']
r['artifacts']['WolfSP.exe']=pin((w/'engine/bin/WolfSP.exe').read_bytes())
for binary in ('uix86.dll',):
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
