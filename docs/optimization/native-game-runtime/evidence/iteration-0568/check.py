from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0568').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","probe.c","vfs.py","probe.cmd","plain-clips.json","plain.txt","check.py"]:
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
r=dict(experiment='E0570',parent='ab618f0222812530676db7474105c9f651ee2e78',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==7 and len(compiled)==1939
vm='src/game/cod1_gsc/'
host='src/game/gsc_host/g_cod1_actor_'
assert set(changes)=={vm+'gsc_'+k+'.inc' for k in ('session_map_actor_animations','session_map_actor_look','vm_r232_actor_animations','vm_r232_actor_look')}|{host+k+'.inc' for k in ('generic_host','placed_init','look_host')}
assert all('LookReport567' not in text(s/name) for name in changes)
assert scope['refset']==b['observed']['ordinary_candidate']==b['source']['before']
assert set(k for k,t in compiled.items() if scope['reference'].get(k)!=t)==set(changes)
assert len(read(w/'objects.json'))==57
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
assert set(read(w/'objects.json'))=={p.name for p in (w/'game-fields/obj/game').glob('*.obj') if p.stem not in {'g_cod1_entity_host','gsc_fixture','gsc_session'}}
for n,sha in {'human.atr':'9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c','other.atr':'6be7cbc652b89cf8e5ee74c7b11ea9c1b9e746c5b149d2e3df462e35f21fb8f8','scripted.txt':'f5142905752de4f837297e30142cfdb2f0439477ecf37fd4aa686564fd5b6558'}.items():
    assert pin((w.parent/'iteration-0418'/n).read_bytes())['sha256']==sha
clips=read(w/'plain-clips.json')
assert clips==read(w/'asan-clips.json')
generated={k:pin((w/k).read_bytes()) for k in ('support.inc','bridge.inc','admit.inc','select.inc','filesystem.inc')}
r['generated']=generated
assert clips==dict(b['observed']['clips'],cases=80)
assert pin((ev/'iteration-0567/ORIGINAL.json').read_bytes())['sha256']=='90b6478ca5d4c00e86a98f6ee60535ed0d848ab7a3131eb6b04383ce0172ad69'
native=read(ev/'iteration-0567/ORIGINAL.json')
old=json.loads(scope['prior'](566,'POSE.json'))
assert native['engine']==old['engine'] and native['game']==old['game']
assert native['source']==[4,2040,2059] and len(native['order'])==45
assert native['services']==[97,97,109]*12 and native['arguments']==36
assert native['allocations']==[['nodes0',4],['nodes0',0],['nodes2',5],['nodes4',6]]*2
states=[]
for actor,index,entity in zip(native['actors'],(0,31),(144,17),strict=True):
    assert (actor['actor'],actor['entity'])==(index,entity) and len(actor['steps'])==6
    rows=[]
    for step,mark in enumerate(actor['steps']):
        assert mark['tick']==17050+step*50
        assert mark['nodes']==[4+(step//2+i)%3 for i in range(3)]
        assert len(mark['observed'])==2+step//2
        for ordinal,(n,cl,sv) in mark['observed'].items():
            assert n and cl==[0]*8
            rows.append((step,int(ordinal),*sv))
    states.append(sorted(rows))
assert len(states[0])==18 and states[0]==states[1]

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
    assert len(items)==4,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','support.inc','bridge.inc','select.inc','admit.inc','filesystem.inc','gsc_fixture.c','gsc_session.c','gsc_session_map_actor_look.inc','gsc_vm_r232_actor_look.inc','g_cod1_entity_host.c','g_cod1_actor_placed_init.inc','g_cod1_actor_look_host.inc','g_cod1_actor_generic_host.inc','cod1_xanim_commands.h','cod1_xanim_instance.h'}|{Path(k).name for k in changes}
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

    assert lines[-1]=='PASS 80'
    it=iter(lines[:-1])
    totals=Counter()
    for vm in (0,1):
        for wide in (0,1):
            for case in range(20):
                if case==5:
                    values=[next(it).split() for _ in range(18)]
                    assert all(p[0]=='sample' for p in values)
                    assert sorted(tuple(map(int,p[1:]))for p in values)==states[vm]
                    totals['server_rows']+=len(values)
                installed=[0,1,1,1,1,6,2,2,1,0,0,0,0,1,1,0,1,0,0,0][case]
                accept=case<=8 or case==16
                injected=case>=12 and case!=16
                model=case in (4,5,9,10,11,12,14,16,19)
                calls=installed+int(not accept)
                look=installed-int(case in (6,7))
                reviews=calls-int(case in (9,10,11))
                rejected=look*4+3*int(not accept)+3*int(case==16)
                prefix=f'vm={vm} case={case} constructed=1 hooks=1 entries=1 init=1 returned=1 checks={calls} accepted={calls} invokes={calls} injected={int(injected)} rc={int(accept)} state={3 if accept else 5} reason='
                got=next(it);assert got.startswith(prefix),(got,prefix)
                reason=got[len(prefix):]
                if accept:assert not reason
                else:
                    pc=54 if case in (13,14) else 53
                    assert reason==f'line 2: actor look host refused or changed request:  [maps/session_probe::main/{pc}]',reason
                liveRows=[0,2,2,2,2,4,6,6,6,0,0,0,0,2,2,0,2,0,0,0][case]
                expect=f'end wide={wide} case={case} model={int(model)} installed={installed} look={look} reviews={reviews} expired={calls*2} rejected={rejected} live={liveRows}'
                got=next(it);assert got==expect,(got,expect)
                totals.update(sessions=1,success=int(accept),failed=int(not accept),model=int(model),commands=calls,
                    installed=installed,look=look,reviews=reviews,expired=calls*2,rejected=rejected,drift=int(injected),retired=int(case==18))
    assert next(it,None)==None
    assert totals==Counter(rejected=388,expired=224,commands=112,reviews=100,sessions=80,installed=72,
        server_rows=72,look=64,success=40,failed=40,model=36,drift=28,retired=4)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==4 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(ordinary_candidate=scope['refset'],excluded_diagnostic=b['source']['after'],clips=clips,calls=80,
    original_arguments=native['arguments'],original_commands=len(native['services']),ordinals=native['source'],
    other_game_objects=57,instrumented_tu=4,per_build=totals,synthetic_model_records=True,selected='initial map look nodes only',
    risk='The tests use controlled copied model records, no ENGINE model calls. No frame advance, published pose or controller is claimed.')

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
