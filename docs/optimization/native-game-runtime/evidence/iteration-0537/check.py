from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0537').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","scan.py","ROOTS.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","probe.c","profile.c","life.c","roster.c","sample.h","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0539',parent='48ce1c52e36c56395a18c34aca80294b8ad5a36f',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==2 and len(compiled)==1939
from collections import Counter
import re
assert len(read(w/'objects.json'))==54
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
assert pin((w/'ROOTS.json').read_bytes())['sha256']=='91cc4f1dba7277deb746477668806321babc4222020a99916ef4f6749e65a195'
roots=read(w/'ROOTS.json')
assert roots['summary']==dict(maps=33,native_rows=2117,spawners=1918,zero_placed=4,roots=90)
ref=json.loads(scope['prior'](534,'SITES.json'))
module=next(x for x in ref['modules'] if x['module']=='maps/pathfinder.gsc')
sites=roots['modules']['maps/pathfinder.gsc']
assert module['input']==sites['source'] and sites['sites']==[x['line']for x in module['sites']if x['method']=='dospawn']
assert sites['unconditional_return']==189 and sites['sites'][0]==197
assert len(roots['maps']['maps/pathfinder.bsp']['roots'])==7
assert all(len(data['entry'])==1 for name,data in roots['modules'].items()if name.startswith('aitype/'))
assert not roots['modules']['animscripts/init.gsc']['direct_animation_calls']
assert 'pathfinder' not in text(s/'src/game/gsc_host/g_cod1_gsc_test.c').split('static int GscProgramMapActorProfile')[1].split('static int GscProgramMapActors')[0].lower()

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
    assert len(items)==7,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','life.c','map.c','profile.c','g_cod1_gsc_test.c','roster.c','sample.h','gsc_fixture.c','gsc_session.c','g_client.c','g_spawn.c','g_cod1_entity_host.c','g_cod1_spawner_registry.inc'}|{Path(k).name for k in changes }
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    parts={}
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    if parts:result.update(retained_compile_logs=parts)
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==170 and lines[0]=='profiles=88' and lines[-1]=='PASS 168'
    totals=Counter()
    outcomes=Counter()
    seen=set()
    expected={(vm,split,m,typ,0)for vm in range(2) for split in range(2) for m in range(2) for typ in range(1,18)}
    expected|={(vm,split,0,8,k)for vm in range(2) for split in range(2) for k in range(1,9)}
    for i,line in enumerate(lines[1:-1]):
        head,why=line.split(' reason=',1)
        fields=dict(token.split('=',1) for token in head.split())
        out=fields.pop('seen')
        goal=list(map(float,fields.pop('goal').split(',')))
        observed=list(map(int,fields.pop('observed').split(',')))
        v={k:int(x) for k,x in fields.items()}
        vm,split,method,node,control=[v[k]for k in ('vm','split','wrapper','node','control')]
        assert v['id']==i and vm==i//84 and v['kind']==18 and v['late']==node%2
        key=vm,split,method,node,control
        assert key in expected and key not in seen
        seen.add(key)
        ok=not control
        assert v['state']==5 and not v['rc'] and why
        assert v['created']==v['ready']==1 and v['applied']==ok
        assert v['look']==v['finish']==(2 if control in (0,2,7) else 1)
        assert v['accepted']==v['finish']-(control in (4,5,6))
        assert not(v['op'] or v['stamp'] or v['warn'] or v['fault'])
        assert v['scan']==(ok and not method) and not any(observed)
        assert v['cert']==v['grow']==v['prepared']==v['trace']==v['links']==v['free']==v['ai']==v['init']==ok
        assert v['query']==v['end']==v['keep']==ok
        assert v['host']==(0 if ok else -1) and v['delta']==-int(ok)
        assert v['count']==3 and v['entity']==-1
        if ok:
            assert goal==[131,94,36] and v['yaw']==-1 and v['delta']==-1
            assert out=='a,a,i,' and 'actual INIT animation owner' in why
            label='separate-dynamic-init'
        else:
            assert out=='a,' and goal==[0,0,0]
            assert ('placed graph target owner' if control<=6 else 'live goal inputs' if control==7 else 'invalid status') in why
            label='placed-reply-refusal'
        outcomes[label]+=1
        totals.update({k:v[k]for k in ('look','finish','accepted','applied','query','end','free','split','late')})
    assert seen==expected and outcomes=={'separate-dynamic-init':136,'placed-reply-refusal':32}
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==7 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=168,source_inventory=roots['summary'],profiles=88,
    calls=168,outcomes=outcomes,totals=totals,instrumented_tu=7,other_game_objects=54,
    risk='The component supplies small scripts, spatial and graph responses and the placed roster around a real split constructor. The configuration matrix tests the pure profile and checks rejection without declaration authority. Returned test INIT lacks a live animation owner. Counts do not assert gameplay or publication.')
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
