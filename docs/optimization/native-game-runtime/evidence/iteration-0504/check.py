from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0504').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","sites.py","SITES.json","sort.py","SORT.json","original.py","REFERENCE.json","radii.py","RADII.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","ranges.json","probe.c","probe.cmd","reader.c","reader.cmd","plain.txt","reader-plain.txt","check.py"]:
    assert text(w/name)==text(where/name)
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
r=dict(experiment='E0506',parent='daa8d65fa038dc25b17a18355dee036c8b91f42e',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==7
site=read(w/'SITES.json')
models=read(w/'SORT.json')
original=read(w/'REFERENCE.json')
rad=read(w/'RADII.json')
assert rad['game']==models['game']==original['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert site['coverage']==dict(modules=7,sites=23,nodes=8680,radii=828,triggers=99)
expected=[]
for name,level in sorted(site['levels'].items()):
    n=level['nodes']
    model=models['levels'][name]
    assert n==model['count']
    assert pin((w/(name+'.bin')).read_bytes())==level['records']
    binary=(w/(name+'.sorted')).read_bytes()
    assert pin(binary[:116*n])==model['sorted'] and pin(binary[116*n:])==model['order']
    assert [t['line'] for t in level['calls']]==site['scripts'][name]['lines']
    assert all(t['eligible']==1 and len(t['authored'])==1 for t in level['calls'])
    assert [t['authored'][0] for t in level['calls']]==[t[0] for t in model['targets']]
    assert original['calls'][name]==[t[:4]+[2] for t in model['targets']]
    assert all(0<=k<model['prefix'] and 0<group<32768 for _,k,group,*_ in model['targets'])
    count=len(level['triggers'])
    assert original['touch'][name]==[count,0,count,sum(len(t['matches'])>1 for t in level['triggers']),sum(bool(t['flag']) for t in level['triggers'])]
    assert rad['levels'][name]==[level['radii'],0,0]
    expected.append(f"{name} {n} {model['prefix']} {116*n} {2*n}")
assert len(original['secondary'])==12 and len(original['controls'])==16
assert pin((w/'radii.bin').read_bytes())==rad['tokens']['data']
assert rad['tokens']['count']==828 and rad['tokens']['unique']==258
assert len(rad['field'])==15
assert original['calls']['pathfinder']==[[979,3,10,1,2],[939,16,9,1,2]]
r['generated']={f:pin((w/f).read_bytes()) for f in ('node.inc','radii.bin','control.bin')}
for n,f in [(503,'BUILD_INPUTS.json'),(500,'original.py'),(475,'REFERENCE.json'),(477,'REFERENCE.json'),(420,'compiler.py'),(402,'BINDINGS.json'),(466,'original.py')]:
    p=ev/f'iteration-{n:04d}'/f
    r['tools'][f'{n}/{f}']=pin(p.read_bytes().replace(b'\r\n',b'\n'))
def deps(items):
    items=list(items)
    local={}
    for p in items:
        d=read(p)['Data']
        for k in [d['Source']]+d['Includes']:
            entry=Path(k).resolve()
            if entry.is_relative_to(w.parent):
                local[entry.relative_to(w.parent).as_posix()]=pin(entry.read_bytes())
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower(),k
    return local

for name in ('plain','asan','reader-plain','reader-asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==1
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>=({'reader.c','node.inc','g_cod1_node_prepare.h','g_cod1_field_float.h','g_cod1_node_host.h'} if name.startswith('reader') else {'probe.c','g_cod1_node_keys_data.h','g_cod1_node_sort_data.h'})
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
    assert lines==(['original=828 controls=15 reads=1686 prepared=843 stale=3 overflow=1'] if name.startswith('reader') else expected)
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert not result['warnings'],counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
    assert r['components']['reader-plain'][k]==r['components']['reader-asan'][k]
r['observed']=dict(**site['coverage'],active_prefix=sum(v['prefix'] for v in models['levels'].values()),player_writes=46,secondary=12,controls=16,unique_tokens=258,prepared=843,reader_calls=1686,
    original=rad['game'],serialized_sort_bytes=8680*116,remap_bytes=8680*2,trigger_contact_controlled=True,method_enabled=False,live_activation=False)
files={k.lower():v for k,v in compiled.items()}
source={'changed':{k.lower():v for k,v in changes.items()},
        'revision_headers':read(ev/'iteration-0449/BUILD_INPUTS.json')['source']['revision_headers']}
r.update(targets={},inputs={},artifacts={})
r['inputs']['build_proposal_game.py']=pin((ev/'iteration-0101/build_proposal_game.py').read_bytes())
targets=json.loads((s/'tools/windows-x86.json').read_bytes())
sets=json.loads((s/'tools/windows-headers.json').read_bytes())
used=set()
for k,digest in source['revision_headers'].items():
    assert pin((s/k).read_bytes())==digest==files['src/game/q_shared.h']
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
assert used==set(source['changed']),set(source['changed'])-used
d=Path('docs/optimization/native-game-runtime/evidence')
r['abi']=[85,61]
r['artifacts']['qagamex86.dll']=pin((w/'game-fields/bin/qagamex86.dll').read_bytes())
r['artifacts']['cgamex86.dll']=pin((w.parent/'iteration-0499/final/bin/cgamex86.dll').read_bytes())
assert r['artifacts']['cgamex86.dll']==scope['b']['artifacts']['cgamex86.dll']
for binary in ('WolfSP.exe','uix86.dll'):
    r['artifacts'][binary]=pin((prior/'pair/bin'/binary).read_bytes())
    assert r['artifacts'][binary]==base['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert r['targets']['game']['local_inputs']==b['targets']['game']['local_inputs']+1
assert b'#define COD1_STATE_PROTOCOL 60 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=60
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_utils.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed'])
