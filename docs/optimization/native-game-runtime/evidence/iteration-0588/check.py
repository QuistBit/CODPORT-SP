from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0588').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.json","build.cmd","full.py","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","target.c","probe.cmd","plain.txt","original.py","ORIGINAL.json","check.py"]:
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
r=dict(experiment='E0590',parent='2cbc0ab1e60d50243c18f53b6e67e6f95742cc6d',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==4 and len(compiled)==1942
ordinary={'src/server/sv_cod1_path_sight.inc'}
expected=ordinary|scope['diag_files']
assert set(compiled)==set(scope['reference'])==set(scope['before']) and set(changes)==expected
assert {k for k,t in scope['reference'].items() if compiled.get(k)!=t}==ordinary
assert not any('E0589' in text(s/name) for name in expected)
assert b['observed']['excluded_observers']==3 and b['observed']['ordinary_candidate']==scope['refset']
sample=read(w/'ORIGINAL.json')
assert text(w/'full.py').rstrip()==text(ev/'iteration-0581/full.py').rstrip().replace('iteration-0581','iteration-0588')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='6f9a4fb350d29b03b29e884c3cb2074d396ee58bfc548914738e459f043ae1cd'
assert sample['engine']=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
assert sample['entry']==0x44a759 and sample['case']==0x36
assert sample['counts']==dict(targets=793,transform=433,leaf=433,raw=433,brush=288,patch=145)
assert sample['saved']==dict(query=fixture['previous']['input_sha256'],raw=0,result=0,old_status=-2)
assert pin((w/'failed.bin').read_bytes())['sha256']==sample['saved']['query']
assert fixture['previous']['model']==65
r['generated']={name:pin((w/name).read_bytes()) for name in ['server_sections.inc','target_sections.inc']}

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
        if '/candidate-src/' in k:
            prefix,path=k.split('/candidate-src/')
            if prefix=='iteration-0588':assert compiled[path]==v,k
            else:
                assert prefix=='iteration-0586' and path in ordinary|{'src/qcommon/cod1_path_sight.h'} and scope['reference'][path]==v,k
                if path not in ordinary:assert v==compiled[path]
    required={'target.c','server.h','v59_internal.h','server_sections.inc','target_sections.inc',
        'cm_cod1_path_sight.inc','cm_cod1_path_world_sight.inc','sv_cod1_path_sight.inc',
        'v59_curve_build.c','v59_load.c','v59_math.c','v59_narrow.c','v59_polylib.c','v59_query.c'}
    assert required<={Path(k).name for k in local}
    assert all(f'iteration-{n}/candidate-src/src/server/sv_cod1_path_sight.inc' in local for n in ('0586','0588'))
    assert len(list(folder.glob('*.obj')))==7
    log=(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()

    assert lines==['model=26 queries=264 hits=144 old_unavailable=0',
        'model=62 queries=264 hits=144 old_unavailable=0',
        'model=65 queries=265 hits=90 old_unavailable=145',
        'PASS calls=793 hits=378 old_unavailable=145 controls=44 first=0']
    import struct
    records=(folder/'cases.bin').read_bytes()
    assert pin(records)['sha256']==sample['cases'] and len(records)==793*40
    assert pin((folder/'planes.bin').read_bytes())['sha256']==sample['geometry']
    assert records[528*40+4:528*40+28]==(w/'failed.bin').read_bytes()
    assert pin(b''.join(records[i+28:i+36] for i in range(0,len(records),40)))['sha256']==sample['reference']
    for i,rec in enumerate(struct.iter_unpack('<I6f3i',records)):
        model=rec[0]
        raw,answer,old=rec[-3:]
        assert model==(26 if i<264 else 62 if i<528 else 65)
        assert answer==-int(raw!=0) and old in (1,-2)
        assert old==1 or model==65
    result.update(output=pin(output),cases=pin(records))
    r['components'][name]=result
for k in ('inputs','output','cases'):assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(ordinary_candidate=scope['refset'],ordinary_changes=sorted(ordinary),calls=793,
    saved=sample['saved'],original_counts=sample['counts'],matches=sample['stats'],
    original_geometry='V59 shapes supplied by the port',old_unavailable=145,hits=378,denials_per_mode=44)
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
for name in targets:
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
    r['artifacts'][binary]=pin((w/'game-fields/bin'/binary).read_bytes())
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert r['targets']['game']['local_inputs']==b['targets']['game']['local_inputs']
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=61
assert r['targets']['game']['tu']==60 and r['targets']['cgame']['tu']==33 and r['targets']['wolf']['tu']==62
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_utils.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
assert r['total_units']==299
paired=read(ev/'iteration-0581/BUILD_INPUTS.json')
ordinary_game=read(ev/'iteration-0586/BUILD_INPUTS.json')
assert r['targets']['game']['revision_aware_inputs']==ordinary_game['targets']['game']['revision_aware_inputs']
assert r['targets']['wolf']['revision_aware_inputs']!=paired['targets']['wolf']['revision_aware_inputs']
assert r['artifacts']['WolfSP.exe']!=paired['artifacts']['WolfSP.exe']
for name in set(r['targets'])-{'game','wolf'}:
    assert r['targets'][name]['revision_aware_inputs']==paired['targets'][name]['revision_aware_inputs'],name
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])
