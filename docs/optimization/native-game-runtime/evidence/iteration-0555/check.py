from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0555').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","probe.c","life.c","roster.c","sample.h","probe.cmd","plain.txt","check.py"]:
    if name=='plain.txt' and w!=where.resolve():
        assert [l.rstrip(' ')for l in text(w/name).splitlines()]==text(where/name).splitlines()
    else:assert text(w/name).rstrip()==text(where/name).rstrip(),name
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
r=dict(experiment='E0557',parent='1d4f60e73c59fec862f7997d34cbd2f0be8425e4',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==8 and len(compiled)==1939
from collections import Counter
assert {Path(k).name for k in changes}=={'g_cod1_entity_host.h','g_spawn.c','gsc_fixture.h','gsc_session.h','gsc_session.c','gsc_vm_bsp_construction.inc','g_cod1_gsc_test.c','g_cod1_placed_actor_intake.inc'}
assert len(read(w/'objects.json'))==55
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='0a11973f6d53e384eaacbcb9827683b233177b5be310aae32ef42c10b04b6b5d'
assert pin((w/'private.bin').read_bytes())==dict(sha256=original['private_rows_sha256'],bytes=1521*200)
assert pin((w/'keys.bin').read_bytes())['sha256']==original['locked_declarations_sha256']
assert original['maps']==33 and original['members']==7538 and original['rows']==1521
assert original['authored_by_tag']=={'1':2491,'4':1003,'5':4044}
assert original['cases']==dict(native=114,unknown=192,authored=873,crt=30,namespace=618,type1=490,type4=204,type5=521)
ref=json.loads(scope['prior'](545,'ORIGINAL.json'))
for k in ('sample.h','roster.c','life.c'):
    assert scope['prior'](545,k).strip()==text(w/k).strip()
rows=ref['rows']
assert len(rows)==144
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
    assert {Path(p).name for p in local}>={'probe.c','life.c','map.c','g_cod1_player_health_fields.inc','g_cod1_actor_script_fields.inc','roster.c','sample.h','gsc_fixture.c','gsc_session.c','g_client.c','g_spawn.c','g_cod1_entity_host.c','g_cod1_spawner_registry.inc'}|{Path(k).name for k in changes if not k.endswith('/g_cod1_gsc_test.c')}
    assert 'g_cod1_gsc_test.obj' in read(w/'objects.json')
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

    assert lines[-1]=='PASS registered=42'
    it=iter(lines[:-1]);totals=Counter()
    for backend in [0,1]:
        for f in range(11):
            assert next(it)=='test %d 2 1 0 %d'%(backend,f)
            good=f in (0,9)
            answer='s00,p00,a,'+('model,' if f==0 else '')+('gate,' if f in (0,4,5,6,7,10) else '')+('yes,done,' if good else '')
            assert next(it)=='%s %d %d %s'%('ok' if good else 'refused',backend,f,answer)
            snapshot=(33,1,33) if f in (0,10) else (19,1,-4) if f==9 else (33,0,-9999)
            assert next(it)=='snapshot %d %d %d %d'%((f,)+snapshot)
            totals['completed' if good else 'refused']+=1
            if f:continue
            assert next(it)=='model %d slots 256 script 2 drift 18 unsupported 17 alias 5 readonly 1 recycled 1'%backend
            for record in rows:
                v=[backend,record['slot'],record['field'],*record['before'],record['desired'],
                   int('error' not in record['events']),int('warn' in record['events']),*record['after']]
                actual=next(it)
                assert actual=='field '+' '.join(str(x) for x in v),(actual,v)
                totals['transactions']+=1
            assert next(it)=='guards %d 17'%backend
            totals['guards']+=17
    for backend in [0,1]:
        for f in range(1,11):
            assert next(it)=='test %d 2 1 0 0'%backend
            if (backend,f)==(0,1):assert next(it)=='pairs 1521 ignored=306 string=490 float=204 int=521'
            tail='1 1 s00,p00,a,types,changed,done, ' if f==1 else '0 0  ordinary BSP script field ownership or value refused'
            assert next(it)=='fields %d %d %s'%(backend,f,tail)
    assert next(it,None)==None and totals==dict(completed=4,refused=18,transactions=288,guards=34)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(original=ref['game'],engine=ref['engine'],cases=original['cases'],authored=original['members'],maps=33,
    calls=42,with_fields=20,completed_fields=2,refused_before_prelude=18,prior_controls=totals,models=512,
    instrumented_tu=6,other_game_objects=55,
    risk='The original dispatcher runs with controlled packed keys and C locale TLS, stopping before a native write or at script setter arguments. Both Session backends execute synthetic scripts with the real mounted declarations. Full traversal of live entities is separate.',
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
pair=w.parent/'iteration-0548'
approved=read(ev/'iteration-0548/BUILD_INPUTS.json')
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
