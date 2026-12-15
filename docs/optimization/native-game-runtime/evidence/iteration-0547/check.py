from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0547').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","reused.json","map.c","probe.c","brush.c","roster.c","sample.h","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0549',parent='f734cab06ea66170ad43bade1bc889819bfb67bc',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==2 and len(compiled)==1939
from collections import Counter
import re
assert len(read(w/'objects.json'))==55
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='53b405ebeb3f070d7c402f8adedc6a47b2da5c26cfec6f9fb65e5705b432826f'
ref=json.loads(scope['prior'](535,'ORIGINAL.json'))
for k in ('game','engine','api'):assert original[k]==ref[k]
rows=original['rows']
groups=original['groups']
assert len(rows)==284 and len(groups)==86 and original['maps']==33
assert len(set(i['map']for i in rows))==15 and sum(len(g['matches'])for g in groups)==270
assert sum(len(g['matches'])for g in groups if g['windows'])==100
reused=read(w/'reused.json')
verified=json.loads(scope['prior'](546,'BUILD_INPUTS.json'))['components']
for name,v in reused.items():
    assert v['inputs']==334 and v['objects']==[verified[name]['objects'][k+'.obj']for k in ('gsc_fixture','gsc_session')]
    p=w.parent/'iteration-0546'/name
    assert pin((p/'server.log').read_bytes()+b'\n'+(p/'vm.log').read_bytes()+b'\n'+(p/'compile.log').read_bytes())==verified[name]['compile']
    assert (w/name/'vm.log').read_bytes()==(p/'vm.log').read_bytes()
assert {k for k in changes}=={'src/game/gsc_host/g_cod1_script_thread_authority.inc','src/game/g_cod1_trigger_damage.inc'}
r['reused_vm']=reused
atr=pin((w.parent/'iteration-0418/human.atr').read_bytes())
assert atr['sha256']=='9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c'
r['catalog']=atr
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
    assert {Path(p).name for p in local}>={'probe.c','map.c','brush.c','roster.c','sample.h','gsc_fixture.c','gsc_session.c','g_trigger.c','g_spawn.c','g_cod1_entity_host.c','g_cod1_trigger_damage.inc','g_cod1_script_thread_authority.inc'}|{Path(k).name for k in changes }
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
    it=iter(lines)
    assert next(it)=='census 284 86 270 212 496 8432 28 501 500 1001 5'
    one=max(i for i,g in enumerate(groups)if len(g['matches'])==1)
    totals=Counter()
    for backend in [0,1]:
        requests=[(j,mode,0)for j,g in enumerate(groups)for mode in ([1,0] if g['windows'] else [1])]
        for j,mode,action in requests+[(one,1,x)for x in range(1,5)]:
            group=groups[j]
            n=sum(1 for row in rows if row['map']==group['map'] and row['group']==group['group'] and (mode or row['flags'] in (0,3)))
            assert n==len(group['matches'])
            cancelled=action in (1,2,3)
            checks=n*(([36,7] if cancelled else [70,13])[backend])
            key='%d %d %d %d %d'%(backend,j,mode,action,n)
            assert next(it)=='test '+key
            actual=next(it)
            assert actual=='done '+key+' 1 %d 1 1'%checks,actual
            totals.update(sessions=1,children=n,resumed=n-int(cancelled),retired=int(cancelled),empty=int(n==0),
                normal_groups=int(mode and not action),renamed=int(action==4),window_children=n*int(group['windows']))
            totals['validate_'+str(backend)]+=checks
    assert next(it)=='calls 5811 5810 11621 2' and next(it)=='PASS 192' and next(it,None)==None
    assert totals==dict(sessions=192,children=748,resumed=742,retired=6,empty=30,normal_groups=172,renamed=2,window_children=400,validate_0=26078,validate_1=4844)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(original=original['game'],original_constructors=284,original_groups=86,calls=192,
    cells=496,negative=8432,aborted_births_or_drift=5,other_game_objects=55,instrumented_tu=6,totals=totals,
    risk='The original initializes typed brushes and performs targetname array lookup with controlled fields, imports and synthetic slot ordering. Port uses the actual allocation, collection and Session with synthetic groups, engine cvar/model/link replies and source programs. No original VM timing, contact or event delivery claim.',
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
