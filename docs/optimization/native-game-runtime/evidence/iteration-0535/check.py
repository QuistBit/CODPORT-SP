from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0535').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","scan.py","TARGETS.json","original.py","ORIGINAL.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","probe.c","life.c","roster.c","sample.h","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0537',parent='b16f2cc4b55b3509c00f211a927487cdd0155d21',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==11 and len(compiled)==1939
from collections import Counter
import re
assert len(read(w/'objects.json'))==55
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
for k,digest in {
    'TARGETS.json':'e7e8923b8daaba312bd39f1d8caab5152e491bea4c6379dbc0055e2f389119e1',
    'ORIGINAL.json':'75fe45688791c6fd6621b9805fe9b29650aaa655d5e9afce400301a62b72c77f'}.items():
    assert pin((w/k).read_bytes())['sha256']==digest,k
targets=read(w/'TARGETS.json')
summary=targets['summary']
assert [summary[k] for k in ('maps','spawners','placed','spawner_classes')]==[33,1918,199,80]
assert summary['target']=={'named-node':1197,'named-entity':177,'absent':544}
pf,=[m for m in targets['maps']if m['map']=='maps/pathfinder.bsp']
assert [pf['placed'],pf['spawners'],pf['target']]==[1,92,{'named-node':53,'absent':39}]
assert Counter(len(d['matches'])for m in targets['maps']for d in m['with_target'])=={1:1349,2:17,3:7,5:1}
ref=json.loads(scope['prior'](534,'ORIGINAL.json'))
for k in ('game','engine','api'):assert original[k]==ref[k]
rows=original['rows']
assert len(rows)==92 and Counter(row['mode']for row in rows)=={'':74,'disabled':4,'cvar':4,'actor':4,'sentient':4,'evict':1,'retry':1}
assert Counter(tag for row in rows for tag in row['order'])==original['counts']['calls']
for row in rows:
    seq=row['order'];mode=row['mode']
    assert seq[:6]==['area','entity','grow','static','dynamic','construct'] if not row['wrapper'] else seq[:5]==['entity','grow','static','dynamic','construct']
    if mode not in ('disabled','cvar'):assert seq.index('trace')<seq.index('actor')
    if mode in ('','retry'):
        assert seq.index('link')<seq.index('aitype')<seq.index('init')<seq.index('controller')<seq.index('notify')<seq.index('result')
        assert row['live']==1 and row['born']==[145,100,100,4,5000,5000] and row['clock']==[500,5050,7000,5000,2]
    else:
        assert seq[-5:]==['release','unlink','model-release','unbind','refused']
        assert row['count']==3 and not row['stamp'] and not row['live'] and all(row['retired'])
        if mode=='sentient':assert row['actor']==-10
    if row['kind']=='node'and 'init' in seq:
        assert seq.count('perception')==seq.count('ranking')==1+(2<=row['number']<=12)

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
    assert {Path(p).name for p in local}>={'probe.c','life.c','map.c','roster.c','sample.h','gsc_fixture.c','gsc_session.c','g_client.c','g_spawn.c','g_cod1_entity_host.c','g_cod1_spawner_registry.inc'}|{Path(k).name for k in changes if not k.endswith('g_main.c')}
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    parts={}
    # If only the test observer TU was rebuilt, count the other original
    # diagnostics once. A clean six-TU reproduction already includes them.
    if name=='plain'and b'roster.c)' not in log:
        one=(w/'history/05-finish/compile.log').read_bytes()
        assert b'error C' not in one and b'error LNK' not in one
        live=[row for row in one.splitlines() if b'warning C' in row and b'probe.c)' not in row]
        assert len(live)==5 and all(b'roster.c)'in row for row in live)
        parts={'first':pin(one),'vm_and_probe':pin(log)}
        log+=b'\n'+b'\n'.join(live)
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
    assert len(lines)==237 and lines[-1]=='PASS 236'
    totals=Counter()
    outcomes=Counter()
    seen=set()
    for i,line in enumerate(lines[:-1]):
        head,why=line.split(' reason=',1)
        fields=dict(token.split('=',1) for token in head.split())
        out=fields.pop('seen')
        v={k:int(x) for k,x in fields.items()}
        vm,kind,method,arg,skip,solid,evict=[v[k]for k in ('vm','kind','wrapper','arg','bit8','solid','flag2')]
        assert v['id']==i and vm==i//118 and kind in range(24)
        assert not {method,arg,skip,solid,evict}-{0,1}
        key=vm,kind,method,arg,skip,solid
        assert key not in seen and (kind<5 or not(arg or skip or solid))
        seen.add(key)
        null=kind in (1,2,3)
        assert evict==(kind==4 or kind==3 and arg)
        assert v['cert']==v['grow']==v['prepared']==1 and not v['op']
        assert v['scan']==(not method) and v['views']==(0 if method else 11)
        assert v['trace']==(kind not in (1,15)) and v['links']==(kind in (0,13))
        assert not v['cleanup'] and v['finish']==(kind==16) and v['free']==(0 if kind==5 else 2 if kind==16 else 1)
        assert v['hit']==(kind>4 and kind!=15)
        assert v['host']==v['rc']==null and v['state']==(3 if null else 5) and bool(why)!=null
        assert v['count']==3+(kind==10) and v['prev']==0 and v['stamp']==5000*(kind==18)
        assert v['delta']==-(kind in (0,3,13))
        if null or kind in (0,4):
            assert not v['model'] and v['flags']==8*skip+2*evict
            assert v['fz']==(12 if kind==1 else 13 if solid else 7)
        if null:
            assert out=='a,null,' and v['raw']==1
            result_kind='undefined'
        elif not kind:
            assert out=='a,a,' and not v['raw'] and v['actor']==1 and v['z']==v['fz']
            assert 'spawn INIT requires current Session global-root cache and owner' in why
            result_kind='returned-aitype-before-init'
        else:
            assert out=='a,'
            if kind==4:assert 'actor pool exhausted' in why
            result_kind='forced-eviction-unavailable' if kind==4 else 'guard'
        totals.update({k:v[k]for k in ('grow','cert','trace','links','free','finish','hit')})
        outcomes[result_kind]+=1
    assert len(seen)==236 and outcomes=={'returned-aitype-before-init':32,'undefined':96,'forced-eviction-unavailable':32,'guard':76}
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=236,original=original['game'],original_counts=original['counts'],
    calls=236,outcomes=outcomes,totals=totals,static_coverage=summary['target'],instrumented_tu=6,other_game_objects=55,
    risk='The original uses controlled boundary responses, no task bodies and no real eviction or hostile cohort. The port executes a real R203 prepared placement, projected allocation and aitype with tiny test sources and supplied spatial replies. The global-root cache and full live map are outside this fixture.',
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
