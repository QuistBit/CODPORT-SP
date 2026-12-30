from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0467').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","finish.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","parts.json","controls.inc","filesystem.inc","probe.c","probe.cmd","plain.txt","check.py"]:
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
    assert pin((prev/file).read_bytes())==previous['iteration-0466/'+file]
assert text(w/'session_probe.c')==text(prev/'session_probe.c')
assert text(w/'session_fixture.inc').count('map_observe();')==1
assert all(text(w/'enter.inc').strip().split('static void GscTestLeave')[k].strip() in text(s/'src/game/gsc_host/g_cod1_gsc_test.c') for k in (0,1))
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0469',parent='bffcf4d6add7e467bae3a5854fa817c1d26492ba',source=read(w/'source.json'),components={},tools={})
for f in ('iteration-0466/BUILD_INPUTS.json','iteration-0466/REFERENCE.json','iteration-0465/BUILD_INPUTS.json','iteration-0460/ENTRY.json','iteration-0464/BUILD_INPUTS.json','iteration-0461/REFERENCE.json','iteration-0461/original.py','iteration-0402/audit.py','iteration-0463/REFERENCE.json','iteration-0463/BUILD_INPUTS.json','iteration-0461/damage_plan.h','iteration-0462/BUILD_INPUTS.json','iteration-0420/compiler.py','iteration-0460/BUILD_INPUTS.json','iteration-0458/BUILD_INPUTS.json','iteration-0449/BUILD_INPUTS.json','iteration-0461/OUTPUT_ORDER.json'):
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
    assert output.endswith(b'PASS handlers\r\n') and output==(w/'plain.txt').read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==122,len(lines)
    original=read(w/'REFERENCE.json')['cases']
    ids=list(range(2,13))+[14,15,16,17,19]
    for line,k in zip(lines[:16],ids):
        case=original[k-1]
        stage,health,amount,active,pending,commands,life,loc,label,world,record,node=case['trace'][-1]
        q=case['pending']
        assert line.startswith('direct ') and stage=='return' and world==1 and not node
        assert loc==(19 if k==17 else 203) and pending==q[-1]
        assert list(map(int,line.split()[1:]))==[k,health,amount,active,len(q)-1,q[0],q[-1],commands,
            *(case['commands'][0] if commands else [0,0]),life,int(bool(label))],line
    lines=lines[16:]
    for n in range(3):assert lines[35*n+1]==f'mode={n} health=70 calls=1 finish=1 queued=2 order=312 again=17 n=30 live=4'
    lines=[x for x in lines if 'health=70 ' not in x]
    assert [l for l in lines if l.startswith('deferred')]==[
        f'deferred mode={n} case={c} raw=2,26,101 flag=1' for n in range(3) for c in (3,4,8)]
    lines=[l for l in lines if not l.startswith('deferred')]
    for mode in range(3):
        at=mode*31
        for off,tail in enumerate(['health=52 calls=1 finish=1 queued=2 order=312 again=17 n=48 live=4',
                'case=1 health=-999 finish=1 killed=1 queued=2 order=21 n=1200 partial=3',
                'case=2 health=25 finish=1 killed=0 queued=1 order=1 n=1200 partial=2',
                'case=3 health=1 finish=0 killed=0 queued=0 order=0 n=-1 partial=1',
                'case=4 health=1 finish=1 killed=0 queued=1 order=1 n=99 partial=2']):
            assert lines[at+off]==f'mode={mode} '+tail
        for case in (5,6,7,8):
            sample=4 if case==8 else 1
            assert lines[at+case]==lines[at+sample].replace(f'case={sample}',f'case={case}')
        for case in range(10,32):
            health={16:777,17:52,31:52}.get(case,100)
            assert lines[at+case-1]==f'reject mode={mode} case={case} phase={int(case==11)} fault=1 queue=0 health={health} calls={int(case not in (19,20))} finish=0'
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
ref=read(w/'REFERENCE.json')
earlier=read(ev/'iteration-0461/REFERENCE.json')
assert ref['game']==earlier['game']==read(ev/'iteration-0466/REFERENCE.json')['game']
assert len(ref['cases'])==20 and ref['hurt'][1:].count('0x2005c750')==9
assert [x['trace'][-1][-1] for x in ref['cases'] if x['node']]==[22000,0,22000]
for c in ref['cases']:
    t=c['trace']
    assert t[0][0]=='damage' and t[0][2]==77 and t[0][7:10]==[19,44,0]
    if t[1][0]=='death':
        assert t[1][1:3]==[-999,77] and t[1][7:10]==[19,44,0]
        assert c['world_writes']==['0x20018bef']+([] if c['initial']==6 else ['0x2004e9ea'])
        if c['initial']!=6:
            assert t[-3][4:10]==[6,1,1,203,44,1] and t[-2][6:10]==[0,203,44,1]
            assert t[-1][6:10]==[0,203,0,1] and sum(row[0]=='release104' for row in t)==int(c['record'])
    else:
        assert c['world_writes']==['0x2004e900'] and t[2][0]=='dispatch_'+str(c['changed'] or c['initial'])
        assert t[2][7:10]==[203,44,0] and t[-1][7:10]==[203,44,1]
r['reference']={k:v for k,v in ref.items() if k!='cases'}
r['reference']['private_inputs']=pin((w/'inputs.bin').read_bytes())
assert r['reference']['private_inputs']==scope['b']['reference']['private_inputs']
r['observed']=dict(original=20,direct_matches=16,held=['node','exit7','zero_direction'],
    modes=['classic','stack','stack_wait_event_archive'],
    per_mode=dict(sessions=32,successful_commands=10,refusals=22,retired=1,partial=19,flag_held=3,
                  actor_finishes=9,normal_releases=1,replanned_after_notify=2))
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
    dest=w/'game-final'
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
r['artifacts']['qagamex86.dll']=pin((w/'game-final/bin/qagamex86.dll').read_bytes())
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
