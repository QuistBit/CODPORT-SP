from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0544').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","scan.py","MAPS.json","original.py","ORIGINAL.json","collect.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","probe.c","life.c","roster.c","sample.h","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0546',parent='03516e1ac59d9868b1316040c7cda7b9780b6d49',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==5 and len(compiled)==1939
from collections import Counter
import re
assert len(read(w/'objects.json'))==55
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='0a666969abfffcc12c30b25c9bbee1f4ea1916db112156a5a2735b343aefcf33'
ref=json.loads(scope['prior'](535,'ORIGINAL.json'))
for k in ('game','engine','api'):assert original[k]==ref[k]
rows=original['maps']
runpy.run_path(str(where/'fixture.py'),run_name='verify')
maps=read(w/'MAPS.json')
assert pin((w/'MAPS.json').read_bytes())['sha256']=='d2c3cfe6b03b58a6e7e2d57744667324769de5a482ac4ca63ffc44f4b8b13287'
assert maps['maxima']==dict(entities=149,placed=27,spawners=144,resources=17,hooks=161)
assert maps['over_entity_limit']==23 and maps['over_hook_limit']==19
assert set(maps['maps'])==set(rows) and len(rows)==33
prior_roots=json.loads(scope['prior'](537,'ROOTS.json'))
assert sum(t['entities']for t in maps['maps'].values())==prior_roots['summary']['native_rows']==2117
assert sum(t['spawners']for t in maps['maps'].values())==prior_roots['summary']['spawners']==1918
assert sum(t['count']for t in rows.values())==2181
for path,item in rows.items():
    record=maps['maps'][path]
    assert record['order_hash']==item['sha256']
    assert item['count']==item['release']==record['hooks']==record['spawners']+record['resources']
for slots,item in original['extremes'].items():
    assert item['release']==item['count']==int(slots)+min(32,int(slots))
pf=maps['maps'][maps['pathfinder']]
assert [pf[k]for k in ('entities','spawners','placed','resources','hooks')]==[93,92,1,7,99]
expected=''.join('%s%02d,'%('p' if name=='precache' else 's',index) for name,who,index in maps['calls'])
assert pin(json.dumps(maps['calls'],separators=(',',':')).encode())['sha256']==pf['order_hash']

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
    assert {Path(p).name for p in local}>={'probe.c','life.c','map.c','mapping.inc','roster.c','sample.h','gsc_fixture.c','gsc_session.c','g_client.c','g_spawn.c','g_cod1_entity_host.c','g_cod1_spawner_registry.inc'}|{Path(k).name for k in changes }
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
    assert lines[-1]=='PASS registered=38'
    it=iter(lines[:-1]);totals=Counter()
    for backend in [0,1]:
        for n,nr,replay,fault in [(93,7,1,0),(32,1,0,0),(33,1,0,0),(64,1,0,0),(65,1,0,0),(149,17,0,0),(894,32,0,0)]+[(93,7+int(f==5),1,f) for f in range(1,13)]:
            assert next(it)=='test %d %d %d %d %d'%(backend,n,nr,replay,fault)
            if fault in (0,10):
                answer=expected if replay else ''.join(('s%02d,'%(i%nr) if i!=15 else '')+('p%02d,'%i if i<nr else '')for i in range(n))
                assert answer.count(',')==n-1+nr
                assert next(it)=='ok %d %d %d %d %sa,done,'%(backend,n,nr,n-1+nr,answer)
                totals.update(finished=1,hooks=n-1+nr)
            else:
                emitted=0 if fault<=5 else 99 if fault in (9,12) else 65
                assert next(it)=='guard %d %d %d'%(backend,fault,emitted)
                totals.update(refusals=1,partial=emitted)
    assert next(it,None)==None and totals['finished']==16 and totals['refusals']==22
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(original=original['game'],original_maps=len(rows),original_hooks=2181,calls=38,adversarial=24,totals=totals,instrumented_tu=6,other_game_objects=55,
    risk='The original executes the resource pass with supplied slot classes, script handles and release sink. GAME uses a real reversed spawner registry, a placed actor and short scripts on both VM paths. Slot assignment, emitted markers and callback faults are controlled. No actual map launch in these components or proof of arbitrary concurrent actors.',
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
