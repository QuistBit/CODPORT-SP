from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0466').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","table.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","parts.json","filesystem.inc","probe.c","probe.cmd","plain.txt","check.py"]:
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
    assert pin((prev/file).read_bytes())==previous['iteration-0465/'+file]
assert text(w/'session_probe.c')==text(prev/'session_probe.c')
assert text(w/'session_fixture.inc').count('map_observe();')==1
assert all(text(w/'enter.inc').strip().split('static void GscTestLeave')[k].strip() in text(s/'src/game/gsc_host/g_cod1_gsc_test.c') for k in (0,1))
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0468',parent='37a140009a946fba7ffa783beed4409c1df62735',source=read(w/'source.json'),components={},tools={})
for f in ('iteration-0465/BUILD_INPUTS.json','iteration-0460/ENTRY.json','iteration-0464/BUILD_INPUTS.json','iteration-0461/REFERENCE.json','iteration-0461/original.py','iteration-0402/audit.py','iteration-0463/REFERENCE.json','iteration-0463/BUILD_INPUTS.json','iteration-0461/damage_plan.h','iteration-0462/BUILD_INPUTS.json','iteration-0420/compiler.py','iteration-0460/BUILD_INPUTS.json','iteration-0458/BUILD_INPUTS.json','iteration-0449/BUILD_INPUTS.json','iteration-0461/OUTPUT_ORDER.json'):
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
    assert b'error' not in final and final.count(b'warning C')==final.count(b'warning C4101') and final.count(b'warning C') in (0,9)
    assert b'C4013' not in log and b'error C' not in log and b'error LNK' not in log
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log),host_recompile=pin(final))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    assert output.endswith(b'PASS map table command\r\n') and output==(w/'plain.txt').read_bytes()
    lines=output.decode().splitlines()
    assert len(lines)==132,len(lines)
    data=(folder/'words.bin').read_bytes()
    assert len(data)==25*76 and data==(w/'plain/words.bin').read_bytes()
    result['vectors']=pin(data)
    for index,c in enumerate(read(w/'REFERENCE.json')['cases']):
        vector=data[index*76:(index+1)*76]
        if c['digest']:assert pin(vector)['sha256']==c['digest'],index
        else:assert c['errors'] and not any(vector)
        sizes=[x for x in c['ops'] if isinstance(x,int)]
        assert lines[index]==f"table={index} reads={len(sizes)} bytes={sum(sizes)} closed={int(c['length']!=None)} loaded={int(not c['errors'])}"
    assert lines[25]=='PASS table retire=4 reentry=4 short=2 other=2'
    lines=lines[26:]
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
assert ref['game']==earlier['game'] and ref['resource']==earlier['table']['sha256']
assert len(ref['cases'])==25 and sum(bool(c['errors']) for c in ref['cases'])==6
assert [r['slot2'] for r in ref['cases'][:1]]==[0x40800000]
import re,zipfile
keys=re.findall('"([a-z_]+)"',text(w/'table.inc').split('cod1DamageNames[C1_DAMAGE_LOCATION_COUNT]=')[1].split('};')[0])
assert len(keys)==19 and pin('\n'.join(keys).encode())['sha256']==ref['names']
r['reference']={k:v for k,v in ref.items() if k!='cases'}
r['reference']['private_inputs']=pin((w/'inputs.bin').read_bytes())
r['observed']=dict(table_cases=25,accepted=19,refused=6,retirement=4,reentry=4,short_reads=2,other_routes=2,
    modes=['classic','stack','stack_wait_event_archive'],
    per_mode=dict(sessions=32,successful_commands=10,refusals=22,retired=1,partial=19,flag_held=3))
engine=read(prior/'wolf-inputs.json')
assert aggregate(engine)==base['targets']['wolf']['revision_aware_inputs']
for file in ('src/qcommon/files.c','src/server/sv_game.c'):
    assert compiled[file]==engine[file]
    r['tools'][file]=engine[file]
logpath=Path('build/native-campaign-runtime/e0462-map-hints/profile/main/console.log')
log=logpath.read_bytes()
assert pin(log)==read(ev/'iteration-0460/ENTRY.json')['private_artifact_hashes']['console']
paths=log.decode('latin1').replace('\r','').split('Current search path:\n')[-1].split('\n\n')[0].splitlines()
assert Path(paths[0]).resolve()==logpath.parent.resolve()
qpath='info/ai_lochit_dmgtable'
hits=[]
for i,path in enumerate(paths):
    if '.pk3 (' in path:
        with zipfile.ZipFile(path.rsplit(' (',1)[0]) as z:
            for n in z.namelist():
                if n.lower()==qpath:hits.append((i,pin(z.read(n))))
    else:assert Path(path).is_dir() and not (Path(path)/qpath).exists()
assert len(hits)==1 and hits[0][1]['sha256']==ref['resource'] and paths[hits[0][0]].endswith('pak5.pk3 (4858 files)')
r['search']=dict(console=pin(log),nodes=len(paths),hit_index=hits[0][0],matching_files=len(hits))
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
