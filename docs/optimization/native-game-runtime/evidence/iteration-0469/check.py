from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0469').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","parts.json","controls.inc","filesystem.inc","probe.c","probe.cmd","plain.txt","check.py"]:
    assert text(w/name)==text(where/name)
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
runpy.run_path(str(where/'fixture.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
previous=read(prev/'plain-inputs.json')
assert aggregate(previous)==scope['b']['components']['plain']['inputs']
for file in ('enter.inc','session_fixture.inc','session_probe.c'):
    assert pin((prev/file).read_bytes())==previous['iteration-0468/'+file]
assert text(w/'session_probe.c')==text(prev/'session_probe.c')
assert text(w/'session_fixture.inc').count('map_observe();')==1
assert all(text(w/'enter.inc').strip().split('static void GscTestLeave')[k].strip() in text(s/'src/game/gsc_host/g_cod1_gsc_test.c') for k in (0,1))
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0471',parent='45af5a43bdba489b14630182f4ab23b82b782a36',source=read(w/'source.json'),components={},tools={})
for f in ('iteration-0468/BUILD_INPUTS.json','iteration-0468/REFERENCE.json','iteration-0463/original.py','iteration-0460/SITES.json','iteration-0467/BUILD_INPUTS.json','iteration-0467/REFERENCE.json','iteration-0466/BUILD_INPUTS.json','iteration-0466/REFERENCE.json','iteration-0465/BUILD_INPUTS.json','iteration-0460/ENTRY.json','iteration-0464/BUILD_INPUTS.json','iteration-0461/REFERENCE.json','iteration-0461/original.py','iteration-0402/audit.py','iteration-0463/REFERENCE.json','iteration-0463/BUILD_INPUTS.json','iteration-0461/damage_plan.h','iteration-0462/BUILD_INPUTS.json','iteration-0420/compiler.py','iteration-0460/BUILD_INPUTS.json','iteration-0458/BUILD_INPUTS.json','iteration-0449/BUILD_INPUTS.json','iteration-0461/OUTPUT_ORDER.json'):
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
for name in ('plain','asan'):
    expected=compiled
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==4
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert expected[k.split('/candidate-src/')[1]]==v,k
    for inc in ('g_cod1_damage_source.inc','g_cod1_combat_capture.inc','g_cod1_combat_events.inc','g_cod1_world_event.inc','gsc_world_event.h','gsc_session_world_event.inc','gsc_vm_world_event.inc','enter.inc','session_fixture.inc'):
        assert any(p.endswith('/'+inc) for p in local),inc
    assert any(p.endswith('/registry.inc') for p in local)
    parts=read(w/'parts.json')
    parts={(s/'src/game/gsc_host'/k).resolve().relative_to(s).as_posix():v for k,v in parts.items()}
    for k,v in parts.items():assert compiled[k]==v,k
    for k,v in changes.items():
        assert parts.get(k)==v or any(p.endswith('/candidate-src/'+k) for p in local),k
    log=(folder/'compile.log').read_bytes()
    final=(folder/'compilehost.log').read_bytes() if (folder/'compilehost.log').is_file() else b''
    assert b'error' not in final and final.count(b'warning C')==final.count(b'warning C4101') and final.count(b'warning C') in (0,14)
    assert b'C4013' not in log and b'error C' not in log and b'error LNK' not in log
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log),host_recompile=pin(final))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    assert output.endswith(b'PASS direction\r\n') and output==(w/'plain.txt').read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==31,len(lines)
    orig={c['label']:c for c in read(w/'REFERENCE.json')['cases']}
    matched=['field','next','active6','point_zero','prior','same_hurt',None,'bound9']
    assert len(orig)==15
    for mode in range(3):
        part=lines[mode*10:(mode+1)*10]
        partial=0
        for k,line in enumerate(part):
            row={p.split('=')[0]:int(p.split('=')[1]) for p in line.split()}
            assert row['vm']==mode and row['case']==k and row['phase']==int(k<8)
            assert row['pending']==int(k==7) and row['absent']==int(k in (0,4,5,7))
            partial+=row['partial']
            if k<8:
                dead=k in (0,2,6)
                assert row['order']==(21 if dead else 1) and row['partial']==2+dead
                if k==6:
                    assert row['amount']==600 and row['health']==-500
                    continue
                case=orig[matched[k]]
                for key in ('health','amount'):assert row[key]==case['state'][key]
                assert case['api']==(['damage','death'] if dead else ['damage']*(1+int(k in (1,4))))
                assert case['state']['pending']==([6] if dead else [9,7] if k==7 else [2,7])
                if case['calls'][-1]['direction_supplied']:
                    assert case['fields']['damageyaw']==[5,53 if k==1 else 56]
                    assert case['fields']['damagedir']==[3,case['state']['entity_direction']]
                elif k!=2:
                    assert row['absent'] and case['fields']['damagelocation']==[1,'head']
                    if not dead:assert case['state']['entity_point']==case['state']['entity_direction']==[0,0,0]
            else:assert row['health']==(777 if k==8 else 52) and row['amount']==77 and not row['partial']
        assert partial==19
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
ref=read(w/'REFERENCE.json')
earlier=read(ev/'iteration-0461/REFERENCE.json')
assert ref['game']==earlier['game']==read(ev/'iteration-0466/REFERENCE.json')['game']
witness=read(ev/'iteration-0463/REFERENCE.json')
for k in ('game','prior_engine','fixed_engine'):assert witness[k]==ref[k]
assert len(ref['cases'])==15
for key,case in orig.items():
    f=case['fields']
    assert f['damagedir']==[3,case['state']['direction']] and f['damageyaw']==[5,case['state']['yaw']]
    assert f['damagetaken']==[5,case['state']['amount']]
    for c in case['calls']:
        if not c['direction_supplied']:assert c['input']==c['cells'] and c['initialized_by']==c['handler_writers']
    assert not [x for x in case['access'] if x[4]==16 and x[2] in ('0x220','0x224','0x228','0x22c')]
for n,yaw,slot in ((0,0,1),(4,90,0),(8,45,-1),(12,45,2)):
    a=orig['align'+str(n)]
    assert a['state']['yaw']==yaw
    assert a['calls'][0]['initialized_by']==sum(([('0x20084187' if i==slot else '0x0')]*4 for i in range(3)),[])
assert orig['negative']['state']['yaw']==180 and orig['fraction']['state']['direction'][1]==0x3e800000
assert orig['prior']['calls'][-1]['initialized_by'][::4]==['0x2000e2c7','0x20084187','0x2000e2da']
import zipfile
assets=Path('C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/main')
for key,v in ref['resources'].items():
    with zipfile.ZipFile(assets/v['archive']) as z:assert pin(z.read(key))==v['input']
r['reference']={k:v for k,v in ref.items() if k!='cases'}
r['reference']['private_inputs']=pin((w/'inputs.bin').read_bytes())
assert r['reference']['private_inputs']==scope['b']['reference']['private_inputs']
r['observed']=dict(original=15,original_calls=sum(len(a['calls']) for a in orig.values()),
    field_returns=sum(len(a['fields']) for a in orig.values()),alignment_yaw=[0,90,45,45],
    modes=['classic','stack','stack_wait_event_archive'],
    per_mode=dict(sessions=10,completed=8,paired_outcomes=7,held_direction=4,refusals=2,partial=19))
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
r['artifacts']['cgamex86.dll']=pin((w.parent/'iteration-0460/pair/bin/cgamex86.dll').read_bytes())
assert r['artifacts']['cgamex86.dll']==scope['b']['artifacts']['cgamex86.dll']
for binary in ('WolfSP.exe','uix86.dll'):
    r['artifacts'][binary]=pin((prior/'pair/bin'/binary).read_bytes())
    assert r['artifacts'][binary]==base['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prior/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert r['targets']['game']['local_inputs']==scope['b']['targets']['game']['local_inputs']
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
