from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0581').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","prepare.py","source.json","build.cmd","full.py","ABI_GAME.txt","ABI_PAIR.txt","key_select.py","key.c","key.cmd","key-plain.txt","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
fixture=runpy.run_path(str(where/'key_select.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0583',parent='cb35075430e4c34648fc238514521796c4d88e82',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==10 and len(compiled)==1942
ordinary={'src/game/g_cod1_player_lifetime.h','src/game/bg_cod1_keybinding.h','src/game/g_save.c',
    'src/game/gsc_host/g_cod1_keybinding_host.inc','src/server/sv_game.c','src/client/cl_cod1_keybinding.inc','src/client/client.h'}
expected=ordinary|scope['diag_files']
assert set(compiled)==set(scope['reference'])==set(scope['before']) and set(changes)==expected
assert {k for k,t in scope['reference'].items() if compiled.get(k)!=t}==ordinary
assert not any('E0582' in text(s/name) for name in expected)
assert b['observed']['diagnostic_only'] and b['observed']['ordinary_candidate']==scope['refset']
sample=read(w/'ORIGINAL.json')
assert sample['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert sample['engine']=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
assert sample['cgame']=='6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b'
assert [sample[n] for n in ('commands','calls','refreshes','scans')]==[42,7,4,42711]
rows=sample['rows']
assert [z['indices'] for z in rows]==[[],[102],[102],[13,200],[9,13],[],[],[],[]]
assert all(z['returned']==len(z['indices']) and z['entries']==int(z['module']) for z in rows)
assert [z['scans'] for z in rows]==[0,10752,0,10697,10510,0,10752,0,0]
assert [z['time'] for z in rows]==[0,0,0,50,100,100,150,200,150]
assert [z['refresh'] for z in rows]==[0,1,0,1,1,0,1,0,0]
assert [z['cache_before'] for z in rows]==[None,None,0,0,50,100,100,150,150]
assert text(w/'key-plain.txt').splitlines()[:3]==text(ev/'iteration-0580/key-base-plain.txt').splitlines()[:3]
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

def source_deps(local,base):
    for k,v in local.items():
        if '/candidate-src/' in k:
            folder,key=k.split('/candidate-src/')
            assert folder==('iteration-0579' if base else 'iteration-0581'),k
            assert (scope['before'] if base else compiled)[key]==v,k
for mode in ('plain','asan'):
    key='key-'+mode
    folder=w/key
    local=deps([folder/'deps.json'])
    source_deps(local,False)
    assert {Path(k).name for k in local}>={'key.c','server.inc','startup.inc','g_cod1_player_lifetime.h','g_cod1_keybinding_host.inc',
        'gsc_keybinding_payload.inc','cl_cod1_keybinding.inc','cg_cod1_keybinding.inc','bg_cod1_keybinding.h','keycodes.h'}
    log=(folder/'compile.log').read_bytes()
    assert not any(term in log for term in (b'error C',b'error LNK',b'warning C')),log[:256]
    output=(w/(key+'.txt')).read_bytes()
    assert output.decode().splitlines()==[
        'active requests=6 confirmation=18 scans=42711',
        'primed visits=1 reads=1 scans=0 cached=-1',
        'PASS accepted=12 refused=44 trace=d3c8d4d8',
        'startup requests=6 confirmation=18 scans=42711 pause=1100 wire2=24',
        'PASS fresh accepted=16 denied=116 nested=58 states=2']
    write(w/(key+'-inputs.json'),local)
    r['components'][mode]=dict(inputs=aggregate(local),count=len(local),warnings=0,compile=pin(log),
        binary=pin((folder/'test.exe').read_bytes()),output=pin(output))

for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(ordinary_candidate=scope['refset'],ordinary_changes=sorted(ordinary),
    calls=sample['calls'],original_cases=len(rows),original_refresh=4,original_scans=42711,
    ordinary_success=12,ordinary_denied=44,ordinary_trace='d3c8d4d8',primed_unscoped_refused=True,
    fresh_success=16,fresh_denied=116,states=2,nested_pairs=58,matched_scans=42711,
    pause=1100,queries=6,validations=18,wire2=24,matched_baseline=True)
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
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])
