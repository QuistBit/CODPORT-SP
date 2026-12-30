from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0463').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","order.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","probe.c","inspect.c","session_probe.c","probe.cmd","old.txt","plain.txt","check.py"]:
    assert text(w/name)==text(where/name)
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
runpy.run_path(str(where/'fixture.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0465',parent='eb4c8ab10a121e8f8001da165100c1f6f0adcd92',source=read(w/'source.json'),components={},tools={})
for f in ('iteration-0462/BUILD_INPUTS.json','iteration-0420/compiler.py','iteration-0460/BUILD_INPUTS.json','iteration-0458/BUILD_INPUTS.json','iteration-0449/BUILD_INPUTS.json','iteration-0461/OUTPUT_ORDER.json'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    r['tools'][f]=entry
    m=read(p.parent/'MANIFEST.json')
    assert entry==m.get('files',m)[p.name]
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
for name in ('old','plain','asan'):
    expected=scope['before'] if name=='old' else compiled
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==4
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert expected[k.split('/candidate-src/')[1]]==v,k
    for inc in ('g_cod1_damage_source.inc','g_cod1_combat_capture.inc','g_cod1_combat_events.inc','g_cod1_world_event.inc','gsc_world_event.h','gsc_session_world_event.inc','gsc_vm_world_event.inc','enter.inc','session_fixture.inc'):
        assert any(p.endswith('/'+inc) for p in local),inc
    if name!='old':
        for k in changes:assert any(p.endswith('/candidate-src/'+k) for p in local),k
    log=(folder/'compile.log').read_bytes()
    final=(folder/'compilehost.log').read_bytes() if (folder/'compilehost.log').is_file() else b''
    assert b'error' not in final and b'warning C' not in final
    assert b'C4013' not in log and b'error C' not in log and b'error LNK' not in log
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log),host_recompile=pin(final))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    assert output.endswith(b'PASS compare\r\n')
    if name=='old':
        assert output.count(b'live=-1 order=21 again=-1')==9
        assert output.count(b'first=21 final=213')==3
        assert output.count(b'order=654321 partial=6')==3
    else:
        assert output.count(b'first=12 final=123')==3
        assert output==(w/'plain.txt').read_bytes()
        for v in (b'live=4 order=312 again=17',b'live=4 order=321 again=17',b'live=4 order=21 again=-1',b'order=246135 partial=6'):
            assert output.count(v)==3
    assert output.count(b'pending=0 archives=0')==9 and output.count(b'awakened=6')==3
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
ref=read(w/'REFERENCE.json')
assert ref['compiler']==r['tools']['iteration-0420/compiler.py']['sha256']
earlier=read(ev/'iteration-0461/OUTPUT_ORDER.json')
for k in ('fixed_engine','prior_engine','game','matching_E0290_spans'):assert ref[k]==earlier[k]
assert len(ref['cases'])==8 and sum(c['native'] for c in ref['cases'])==6
for c in ref['cases']:
    assert c['termination_has_archive'][:2]==[['fire',False],['cancel',True]]
    assert c['restored'][-2:]==(['second','delayed'] if c['late'] else ['first','second'])
    assert ('fire' in c['restored'])==bool(not c['stop'])
    assert c['cleanup']==([['halt',1],['halt',0]] if c['stop'] else [['drain',4],['drain',0]])
    assert c['flow'].index('store fire 4')<c['flow'].index('restore second')
assert ref['mixed']['outputs']==[1,2,3] and ref['group']['outputs']==[2,4,6,1,3,5]
r['reference']={k:v for k,v in ref.items() if k!='cases'}
r['observed']=dict(original=10,with_GAME=7,modes=['classic','stack','stack_wait_event_archive'],per_mode=dict(sessions=5,script=3,mixed=1,group_world=6,partial=6))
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
    dest=w/'game'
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
r['artifacts']['qagamex86.dll']=pin((w/'game/bin/qagamex86.dll').read_bytes())
r['artifacts']['cgamex86.dll']=pin((w.parent/'iteration-0460/pair/bin/cgamex86.dll').read_bytes())
assert r['artifacts']['cgamex86.dll']==scope['b']['artifacts']['cgamex86.dll']
for binary in ('WolfSP.exe','uix86.dll'):
    r['artifacts'][binary]=pin((prior/'pair/bin'/binary).read_bytes())
    assert r['artifacts'][binary]==base['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert r['targets']['game']['local_inputs']==scope['b']['targets']['game']['local_inputs']+1
assert b'#define COD1_STATE_PROTOCOL 60 ' in (s/'src/game/q_shared.h').read_bytes()
r['protocol']=60
assert r['targets']['game']['tu']==60
assert all('/DCOD1_GSC_TEST_WIP=1' in str(group) for group in targets['game']['compile'] if any(a.endswith(('g_active.c','g_main.c','g_client.c','g_cod1_entity_host.c')) for a in group['sources']))
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    r['inputs'][k]=pin((s/k).read_bytes())
assert b'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in (w/'ABI_PAIR.txt').read_bytes()
assert b'PASS configured GAME ABI=85' in (w/'ABI_GAME.txt').read_bytes()
r['total_units']=sum(t['tu'] for t in r['targets'].values())
r['warnings']=sum(t['warnings'] for t in r['targets'].values())
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed'])
