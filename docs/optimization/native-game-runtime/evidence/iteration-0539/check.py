from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0539').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","scan.py","MAPS.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","world.c","item.c","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0541',parent='31e469ab687105167124a22900064b1185758e3f',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==4 and len(compiled)==1939
from collections import Counter
import re
assert len(read(w/'objects.json'))==57
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='fb1d1172159ce51563f5770eb6a58a67a3602a62f1f2affe7035569a361dd0b3'
ref=json.loads(scope['prior'](535,'ORIGINAL.json'))
for k in ('game','engine','api'):assert original[k]==ref[k]
rows=original['rows']
runpy.run_path(str(where/'fixture.py'),run_name='verify')
assert len(rows)==270
import math
expected={};by_name={}
for a in rows:
    k,t,i,f,flag,delay=[a[x] for x in ('kind','tag','pose','pattern','flags','delayed')]
    assert a['models']==2 and a['dobj']==1 and not a['name_access']
    assert a['fields']==['random','wait','noise']
    z=a['birth'];y=a['final']
    assert z['pos']==[224,-64,2304] and z['angles']==original['poses'][i]
    for v in (z,y):
        assert v['mode']==k and v['name']==original['names'][str(t)]
        assert v['box']==[-1,-1,0,1,1,2] and v['flags']==0x8000 and v['contents']==0x407c0108
        assert v['server']==512 and v['state']==16 and v['handler']==6*delay
    assert z['next']==5200*delay and not y['next'] and z['linked']==1-delay
    assert a['links']==y['linked']==int(f!=3) and a['release_entry']==(f==3) and a['diagnostics']==int(f==3)
    assert len(a['traces'])==(0 if not delay or flag else 2 if f in (2,3) else 1)
    for n,q in enumerate(a['traces']):
        assert q==dict(start=[224,-64,2304-15*n],end=[224,-64,-1792],mins=[-1,-1,0],maxs=[1,1,2],mask=0x411)
    if not delay:assert z==y and y['ground']==(0 if flag else 2047)
    else:
        key=k,t,i,flag,f
        assert key not in expected
        expected[key]=a
    tkey=k,i,flag,f,delay
    state={kk:vv for kk,vv in y.items() if kk!='name'}
    assert by_name.setdefault(tkey,state)==state
assert len(expected)==216 and len(by_name)==90
maps=read(w/'MAPS.json')
assert pin((w/'MAPS.json').read_bytes())['sha256']=='a84f3c5cb742cf1ddcdc5cf3edc742d9af0076a13800dfdf05de9c8493b7ba2e'
assert len(maps['maps'])==33 and maps['counts']==dict(health=288,named=31,suspended=50,named_suspended=7,exploder=8,targeted=25)
assert maps['gsc_files']==809 and not maps['literal']
pf=[x for m in maps['maps'] if m['map']=='maps/pathfinder.bsp' for x in m['items']]
assert len(pf)==19 and [x['index']for x in pf if x['named']]==[2,23,2018]
assert all(x['auto1636'] and x['refs']==[2047] and not x['flags'] and x['shared']==3 for x in pf if x['named'])
live=json.loads(scope['prior'](538,'ENTRY.json'))
group=next(x for x in live['cohort'] if x['first']==1)
assert live['graph_failure']['slot']==137 and group['n']==1 and group['class']=='item_health'
assert group['birth']==2 and group['kind']==8 and not (group['present'] or group['contents'] or group['linked'])
assert sum(x['n'] for x in live['cohort'] if x['class']=='item_health' and x['birth']==2 and not x['present'] and not x['linked'])==3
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
    assert len(items)==3,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','world.c','item.c','g_items.c','g_spawn.c','g_cod1_entity_host.c','bg_cod1_drop_surface.h'}|{Path(k).name for k in changes }
    log=(folder/'compile.log').read_bytes()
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
    import struct
    assert lines[-1]=='PASS delayed=216 adversarial=26',lines[-1]
    assert lines[216:-1]==['negative '+str(x) for x in range(1,27)]
    seen=set();totals=Counter()
    for line in lines[:216]:
        l=line.split();assert len(l)==17 and l[0]=='case'
        key=tuple(map(int,l[1:6]))
        assert key not in seen;seen.add(key)
        a=expected[key];final=a['final']
        tr,link,free,notice,ground=map(int,l[6:11])
        assert (tr,link,free,notice)==(len(a['traces']),a['links'],int(a['release_entry']),a['diagnostics'])
        totals.update(dict(links=link,freed=free,traces=tr,retries=int(tr==2),diagnostics=notice))
        if not free:
            assert ground==final['ground']
            values=list(map(float,l[11:]))
            assert values[:3]==final['pos']
            assert struct.pack('<3f',*values[3:])==struct.pack('<3f',*final['angles']),(key,final,values)
            totals['compared_poses']+=1
        else:assert not any(map(float,l[11:]))
    assert seen==set(expected)
    assert totals==dict(links=189,freed=27,traces=243,retries=54,diagnostics=27,compared_poses=189)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==3 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(original=original['game'],original_calls=len(rows),native_name_access=sum(x['name_access']for x in rows),
    calls=216,adversarial=26,totals=totals,static=maps['counts'],instrumented_tu=3,other_game_objects=57,
    risk='The original stops at release entry. Both sides use controlled service replies. The port checks the delayed health map lifecycle only, with one active entity and real graph-world receipts. No full map, script, DObj, pickup or target activation equivalence is inferred.',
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
