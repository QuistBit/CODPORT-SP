from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0523').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","word.inc","factory.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","cases.py","CASES.json","fixture.py","owner.c","observer.inc","parts.json","objects.json","assets.json","probe.cmd","plain-clips.json","plain.txt","check.py"]:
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
r=dict(experiment='E0525',parent='b59355c4c0110a2cf6d8cdc2cbdcbd1c0ba71973',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==7 and len(compiled)==1938
assert len(read(w/'objects.json'))==56
assert read(w/'assets.json')==read(ev/'iteration-0513/assets.json')
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='a23a469f53ecde966050543decce6bc3a4689d371beadbd9177729581cc424a9'
ref=read(ev/'iteration-0517/ORIGINAL.json')
assert all(original[k]==ref[k] for k in ('game','engine','api'))
assert original['summary']==dict(methods=176,errors=15,stores=124,effective=50,reads=37,chains=12,consumers=16)
assert len(original['rows'])==176 and len(original['chains'])==12 and len(original['consumers'])==16
assert sum(len(row['stores']) for row in original['rows'])==124
assert all(x['request']==((x['flags']>>2)&1) and x['eligible']==int(bool(x['flags']&4096) and x['occupied']<0) for x in original['consumers'])
r['generated']={f:pin((w/f).read_bytes()) for f in ('map.c','probe.c','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc','samples.inc','vfs.py','objects.rsp','objects.json','parts.json')}
for n,f in [(522,'BUILD_INPUTS.json'),(517,'original.py'),(517,'ORIGINAL.json'),(517,'plain-clips.json'),(513,'parts.json'),(512,'REFERENCE.json'),(508,'REFERENCE.json'),(500,'original.py'),(488,'compare.inc'),(480,'fixture.py'),(480,'map.c'),(480,'probe.c'),(480,'filesystem.inc'),(480,'vfs.py'),(420,'compiler.py'),(401,'run_contact_entry.py'),(315,'run_partial_child.py')]:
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
    assert {Path(p).name for p in local}>={'probe.c','map.c','gsc_fixture.c','gsc_session.c','gsc_vm_r232_actor_animations.inc','gsc_session_map_actor_animations.inc','g_cod1_actor_placed_init.inc','g_cod1_actor_immediate_host.inc','cod1_xanim_commands.h','bridge.inc','gsc_vm_r232_turrets.inc','gsc_session_r232_turrets.inc','g_cod1_turret_host.inc','g_cod1_turret_mount_host.inc','g_cod1_turret.h','bg_cod1_turret_resources.h','bg_cod1_turret_target.h','owner.c','g_cod1_gsc_test.c','samples.inc','observer.inc'}|{Path(k).name for k in changes}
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
    assert len(lines)==242 and lines[-1]=='PASS 120',lines[-2:]
    sizes={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',lines[0])}
    assert sizes['later']==8 and sizes['legacy']==111 and sizes['record']<3824 and sizes['script_view']<sizes['record']
    runs=lines[1:-1:2];observations=lines[2:-1:2]
    assert len(runs)==120 and len(observations)==120
    counters=Counter()
    for i,(sample,line,v) in enumerate(zip(samples['cases']*2,runs,observations)):
        tag,success,count,fault=[sample[k] for k in ('name','ok','count','fault')]
        expected=(1,4) if fault==3 else (success,3 if success else 5)
        assert line.startswith(f'vm={i//60} case={i%60} name={tag} rc={expected[0]} state={expected[1]} reason='),line
        vals={k:int(n)for k,n in re.findall(r'(\w+)=(\d+)',v)}
        assert v.startswith('observed name='+tag+' ')
        assert vals['fault']==fault and vals['injected']==int(fault>0)
        assert vals['calls']==count and vals['same']==(count if not fault else 0)
        assert vals['copies']==count*6 and vals['repeated']==(count if success else 0)
        if fault>1:assert vals['checks']>0
        assert vals['malloc']==0
        counters.update(vals)
    assert counters['calls']==552 and counters['same']==498 and counters['repeated']==478
    assert len(samples['admitted'])==171 and len(set(samples['schedule']))==171
    clips=read(w/(name+'-clips.json'))
    assert clips['previous']==read(ev/'iteration-0517/plain-clips.json')['sequence'] and clips['cases']==120 and clips['bytes']==1476009 and clips['reads']==clips['unique']==264
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},clips=clips,binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==5 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','clips'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
from collections import Counter
cases=samples['cases']
def total(expr,by_calls=False):return sum(c['count'] if by_calls else 1 for c in cases if expr(c))*2
assert total(lambda c:c['factory'])==44 and total(lambda c:c['factory'],True)==188
assert total(lambda c:c['fault'])==54 and total(lambda c:c['fault']==3)==4
r['observed']=dict(session_backends=2,sessions=120,original=original['game'],original_calls=176,original_errors=15,
    original_changes=50,original_stores=124,original_state_queries=37,chains=12,controller_prefixes=16,
    comparable_rows=171,controlled_spawns=44,factory_calls=188,old_profile_host=111,target_retention=8,sizes=sizes,
    calls=counters['calls'],compared=counters['same'],accepted=counters['repeated'],injected=54,
    replay=counters['repeated'],copied_or_fake=counters['copies'],checks=counters['checks'],plan_retired=4,
    malloc_in_entity_command=counters['malloc'],instrumented_tu=5,other_game_objects=56,
    risk='Controlled script entities, placement and occupancy, player context, geometry, marker, item scene and world link. No complete controller, event delivery or live frame claim.',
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
