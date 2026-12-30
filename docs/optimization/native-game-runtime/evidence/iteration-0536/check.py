from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0536').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","target.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","probe.c","life.c","roster.c","sample.h","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0538',parent='5629228744660d42c375e71a24e5061a66ff8782',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==11 and len(compiled)==1939
from collections import Counter
import re
assert len(read(w/'objects.json'))==55
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='94ac7514135aff737e09eb34cb6f0d9c9653ea3bafd9fb035f32f91a78a99b73'
ref=json.loads(scope['prior'](535,'ORIGINAL.json'))
for k in ('game','engine','api'):assert original[k]==ref[k]
rows=original['rows']
assert len(rows)==318 and original['counts']==dict(inputs=318,boundary={'result':116,'init':136,'search':66},
    warn={'missing':8,'bad-vector':8},node=76,entity=214,early=46)
assert Counter(a['order'][-1] for a in rows)==original['counts']['boundary']
for a in rows:
    order=a['order']
    assert order.index('end-aitype')<order.index('goal')
    if 'follow'in a:
        i,j,invert=a['follow'];need=j!=[0,2,1,0,0][i] and not invert
        assert (order[-1]=='search')==(need and i!=4)
        assert a['copied']==[0x41424344,1,2,3,4]
    if 'node'in a:
        assert order.count('ranking')==order.count('perception')==1+(2<=a['number']<=12)
    if a['edit']in ('absent-player','legacy-player'):
        assert a['entity']==-1 and 'node'not in a and 'format'not in a
assert len([a for a in rows if 'follow'in a])==200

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
    assert {Path(p).name for p in local}>={'probe.c','life.c','map.c','roster.c','sample.h','gsc_fixture.c','gsc_session.c','g_client.c','g_spawn.c','g_cod1_entity_host.c','g_cod1_spawner_registry.inc'}|{Path(k).name for k in changes }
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
    assert len(lines)==665 and lines[-1]=='PASS 664'
    totals=Counter()
    outcomes=Counter()
    seen=set()
    expected={(vm,wrapper,k,node,late) for vm in range(2) for wrapper in range(2) for k in range(47)
              for node in (range(1,18) if k in (18,19,20) else [8]) for late in range(1+(k<23))}
    for i,line in enumerate(lines[:-1]):
        head,why=line.split(' reason=',1)
        fields=dict(token.split('=',1) for token in head.split())
        out=fields.pop('seen')
        goal=list(map(float,fields.pop('goal').split(',')))
        observed=list(map(int,fields.pop('observed').split(',')))
        v={k:int(x) for k,x in fields.items()}
        vm,kind,method,node,late=[v[k]for k in ('vm','kind','wrapper','node','late')]
        assert v['id']==i and vm==i//332
        key=vm,method,kind,node,late
        assert key in expected and key not in seen
        seen.add(key)
        assert v['cert']==v['grow']==v['prepared']==v['trace']==v['links']==v['free']==v['ai']==1
        assert v['scan']==(not method) and not(v['op'] or v['stamp'] or v['host'])
        assert v['delta']==-1 and v['count']==3
        assert v['rc']==(kind==42) and v['state']==(4 if kind==42 else 5) and bool(why)==(kind!=42)
        assert v['init']==(kind<23) and out==('a,a,i,' if kind<23 else 'a,a,')
        q=2 if kind in (7,8,21) else int(kind in (17,18,19,20,22,27,46) or 29<=kind<=44)
        assert v['query']==v['end']==q and v['keep']==q-(kind in (29,31,33,41,42))
        assert v['warn']==(kind in (5,6,7,8,21,43))
        assert v['fault']==(kind in (27,41,42,43,46) or 29<=kind<=39)
        if kind<23:
            target=[103,62,7]
            if kind in (17,18,20,22):target=[131,94,36]
            assert goal=={1:[2,3,4],2:[-.5,7,.3],3:[10,0,1.5],9:[0,10,-3],12:[63,81,73]}.get(kind,target)
            assert v['entity']=={10:132,11:133,12:0,14:143,15:0}.get(kind,-1)
            assert v['yaw']==(-1 if kind in (1,2,3,4,9,17,18,19,20,22) else 47)
            assert observed==([0x41424344,1,2,3,4] if kind in (14,15) else [0]*5)
            if kind==22:
                assert 'returned INIT' in why
                label='suspended-init'
            else:
                assert 'actual INIT animation owner' in why
                label='returned-init-before-animation'
        else:
            label='retired-caller' if kind==42 else 'before-init'
            if kind in (23,24):assert 'follow-node selection' in why
            if kind in (28,29,31,32,33,41,46):assert 'published graph and issued owner' in why
            if kind==40:assert '6BA60'in why
            if kind==44:assert 'hostile perception' in why
        outcomes[label]+=1
        totals.update({k:v[k]for k in ('grow','cert','ai','init','query','end','keep','warn','trace','links','free','fault','late')})
    assert seen==expected and outcomes=={'returned-init-before-animation':560,'suspended-init':8,'before-init':92,'retired-caller':4}
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==6 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=664,original=original['game'],original_counts=original['counts'],
    calls=664,outcomes=outcomes,totals=totals,instrumented_tu=6,other_game_objects=55,
    risk='The original uses controlled boundary responses, no task bodies and no execution beyond follow-search entry. The port executes a real R203 prepared placement, projected allocation, aitype and global INIT with tiny test sources and supplied graph and spatial replies. No real INIT animation owner, gameplay deployment or complete actor has been tested.',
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
