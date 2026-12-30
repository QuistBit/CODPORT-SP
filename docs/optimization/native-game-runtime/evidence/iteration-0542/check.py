from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0542').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","scan.py","MAPS.json","door.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","probe.c","world.c","mover.c","frame.c","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0544',parent='1ce377f86414802fec6a46f1b52954a0a4fc7392',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==5 and len(compiled)==1939
from collections import Counter
import re
assert len(read(w/'objects.json'))==56
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='cb9611e2f575a831c0a126c97f5b614851e07639c85a8d05792fbbea46d3f0bc'
ref=json.loads(scope['prior'](535,'ORIGINAL.json'))
for k in ('game','engine','api'):assert original[k]==ref[k]
rows=original['rows']
runpy.run_path(str(where/'fixture.py'),run_name='verify')
maps=read(w/'MAPS.json')
assert pin((w/'MAPS.json').read_bytes())['sha256']=='01aeaeeb82bc17eb06c6941dc1710e150b8bed2ab807994ef3cf1527ca7209e1'
assert len(rows)==len(maps['samples'])==13 and maps['maps']==33
assert [(r['index'],r['inline'],r['flags']) for r in maps['doors']]==[(1062,151,3),(472,28,0),(473,29,0)]
for row,sample in zip(rows,maps['samples']):
    m,f,o,lo,hi=sample
    assert (row['model'],row['flags'],row['origin'])==(m,f,o)
    assert row['stage'][0]['mins']==lo and row['stage'][0]['maxs']==hi
    assert row['path']==[0x725d0]+([0x726c0] if f else []) and row['portals']==([1] if f else [])
    assert row['sounds']==11 and row['spawns']==1
    assert row['ops']==[49,66,66,66]+([66,64] if f else [])
    assert [r['handler'] for r in row['stage']]==[7,24,18 if f else 24]
    c=row['child']
    assert c['mask']==0x1c0000 and c['touch']==8 and c['parent']
    assert row['links'][2][0:2]==[1,0x40000000]
    assert all(r['flags']==0x1000+128*bool(f) and r['mask']==0xffffffff for r in row['stage'])
    assert [r['next'] for r in row['stage']]==[5100,5200,0]
import struct
def f32(n):return struct.unpack('<f',struct.pack('<f',float(n)))[0]
def flatten(a):
    for x in a:
        if isinstance(x,list):yield from flatten(x)
        else:yield x
def compare(vals,expected):
    a=list(flatten(expected))
    assert len(vals)==len(a),(len(vals),len(a))
    for k,(t,x) in enumerate(zip(vals,a)):
        if type(x)==float:assert f32(t)==x,(k,t,x)
        else:assert int(t)==int(x),(k,t,x)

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
    assert {Path(p).name for p in local}>={'probe.c','world.c','mover.c','g_mover.c','frame.c','g_main.c','g_spawn.c','g_cod1_entity_host.c','samples.inc'}|{Path(k).name for k in changes }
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
    assert lines[-1]=='PASS registered=13 clock=26 guard=45',lines[-1]
    assert lines[-46:-1]==['guard '+str(i) for i in range(1,46)]
    it=iter(lines[:-46]);totals=Counter()
    for i,row in enumerate(rows):
        assert next(it)=='case '+str(i)
        ops=[];links=[];snaps=[]
        for line in it:
            a=line.split()
            if a[0]=='op':ops.append(int(a[1]))
            elif a[0]=='link':
                compare(a[1:],row['links'][len(links)])
                links.append(a)
            elif a[0]=='snap':
                assert int(a[1])==len(snaps)
                item=(row['stage']+[row['child']])[len(snaps)]
                compare(a[2:],item.values())
                snaps.append(item)
            else:
                assert a==['done',str(len(links)),str(len(row['portals'])),str(len(ops))],a
                break
        assert ops==row['ops'] and len(links)==len(row['links']) and len(snaps)==4
        totals.update(dict(links=len(links),snapshots=len(snaps),opens=len(row['portals']),helpers=1,delayed=2))
    assert next(it,None)==None and totals==dict(links=58,snapshots=52,opens=6,helpers=13,delayed=26)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==4 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(original=original['game'],original_calls=len(rows),calls=13,adversarial=45,large_clock_cases=26,totals=totals,static=maps['doors'],instrumented_tu=4,other_game_objects=56,
    risk='The original calls use controlled model, leaf, allocation, audio, path and portal responses. GAME uses real dispatch, allocator, frame callbacks, mask and restore with controlled brush/link and portal services. The target is pre-player door placement only. No path notification, sound registration, use, late movement or live map claim.',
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
