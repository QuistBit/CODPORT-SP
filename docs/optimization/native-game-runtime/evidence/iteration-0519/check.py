from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0519').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","scan.py","SITES.json","bank.py","BANK.json","original.py","ORIGINAL.json","layout.inc","stock.inc","stock_gate.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","cases.py","CASES.json","fixture.py","observer.inc","life.c","monitor.inc","config.inc","parts.json","objects.json","assets.json","probe.cmd","plain-clips.json","plain.txt","check.py"]:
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
r=dict(experiment='E0521',parent='055586186919c56d37a2d0446f0d72cc0caedb94',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==6 and len(compiled)==1938
assert len(read(w/'objects.json'))==56
assert read(w/'assets.json')==read(ev/'iteration-0514/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
sites=read(w/'SITES.json')
assert sites['scripts']==809 and len(sites['stats'])==10 and sum(sites['stats'].values())==157
assert sites['sp_names']['givemaxammo']==sites['sp_names']['setviewmodel']==4 and sites['spawner_return']==1397
bank=read(w/'BANK.json')
assert len(bank['definitions'])==48 and [len(bank['mapped']),bank['families'],len(bank['group']),bank['single'],bank['linked']]==[29,24,4,5,10]
original=read(w/'ORIGINAL.json')
assert original['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577' and original['bank']==bank['metadata']
assert original['summary']==dict(calls=270,changes=159,adds=164,groups=40,retired=8,moved=4,models=49)
assert [len(original[k]) for k in ('stock','views','controls')]==[270,49,4]
assert [t['errors'] for t in original['controls']]==[['0x46a960'],['0x42e660'],[],[]]
assert set(original['methods'])==set(sites['stats'])
assert [original[k] for k in ('engine','api')]==[read(ev/'iteration-0512/REFERENCE.json')[k] for k in ('engine','api')]
r['generated']={f:pin((w/f).read_bytes()) for f in ('map.c','probe.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','reference.inc','vfs.py','objects.rsp','objects.json','parts.json')}
for n,f in [(518,'BUILD_INPUTS.json'),(518,'ENTRY.json'),(515,'parts.json'),(514,'assets.json'),(512,'REFERENCE.json'),(508,'REFERENCE.json'),(500,'original.py'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py'),(420,'compiler.py')]:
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
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','gsc_fixture.h','gsc_session.h','g_cod1_player_normal_health.inc','g_cod1_player_natives.inc','gsc_receiver_bind.inc','gsc_player_descriptor.inc','gsc_vm_player_natives.inc','gsc_session_modules.inc','g_cod1_player_lifetime.inc','g_cod1_player_lifetime.h','g_client.c','life.c','g_cod1_shellshock_host.inc','monitor.inc','cod1_normal_health14.h','samples.inc','observer.inc','reference.inc','g_cod1_ammo_inventory.inc','bg_cod1_ammo_registry.h','bg_cod1_ammo_pickup.h'}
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
    assert len(lines)==163 and lines[-1]=='PASS 54',lines[-2:]
    runs=lines[:-1:3];checks=lines[1:-1:3];totals=lines[2:-1:3]
    assert len(runs)==len(checks)==len(totals)==54
    def parse(v):return {k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
    total=Counter()
    for i,(sample,line,v,stats) in enumerate(zip(samples['sets']*2,runs,checks,totals)):
        tag,script,ids,fault,success=sample
        assert line.startswith(f'vm={i//27} case={i%27} name={tag} rc={success} state={3 if success else 5} reason='),line
        vals=parse(v);t=parse(stats)
        assert v.startswith('observed name='+tag+' ')
        assert vals['calls']==len(ids) and vals['same']==(0 if fault else len(ids))
        assert vals['good']==len(ids)*success and vals['good']+vals['refused']==len(ids)
        assert vals['copies']==len(ids)*2 and vals['repeated']==len(ids) and vals['retired']==len(ids)-int(i==0)
        assert vals['fault']==fault and vals['injected']==int(fault!=0)
        total.update(vals)
        assert (total['calls'],total['good'],total['same'])==(t['calls'],t['accepted'],t['resolved'])
    assert t==dict(calls=574,accepted=550,resolved=546,cold=46,row=40,index=2576,stage=576,prefix=72,state=1568,projection=572,bad=4,expired=4)
    assert total['copies']==1148 and total['repeated']==574 and total['retired']==573
    clips=read(w/(name+'-clips.json'))
    assert clips==dict(cases=54,reads=311,unique=311,bytes=1475285+sum(row[1] for row in bank['definitions']),
      sequence='1cde24eb42eb7f20dab93834ccd7ff78cebde1fbafddd191c58a4fa22a61ece0'),clips
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==5 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=54,authored=sites['sp_names'],
    original=original['game'],original_summary=original['summary'],original_controls=4,not_executed=['missing parameter in VM','setViewmodel in port'],
    calls=total['calls'],compared=total['same'],accepted=total['good'],injected=total['injected'],
    copied_refusals=total['copies'],repeat_refusals=total['repeated'],retired=total['retired'],summary=t,
    real_actor_allocation=True,vm_scope=True,instrumented_tu=5,other_game_objects=56,
    risk='Loaded definitions. Controlled VM source, initial state, original registry construction, map and receiver. No full gameplay or wire qualification.',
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
r['artifacts']['WolfSP.exe']=pin((w.parent/'iteration-0518/engine/bin/WolfSP.exe').read_bytes())
assert r['artifacts']['WolfSP.exe']==b['artifacts']['WolfSP.exe']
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
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])
