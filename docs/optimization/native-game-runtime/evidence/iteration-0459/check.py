from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0459').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ['QUESTION.txt','select.inc','prepare.py','joint.py','paired.cmd','build.cmd','ABI_GAME.txt','ABI_PAIR.txt','paired-plain.txt','check.py','live.py']:
    assert text(w/name)==text(where/name)
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
runpy.run_path(str(where/'joint.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=scope['b']
r=dict(experiment='E0461',parent='32e2175b50778c1f34a2db1434eba13cc724b2cc',source=read(w/'source.json'),components={},tools={})
for f in ('iteration-0458/BUILD_INPUTS.json','iteration-0449/BUILD_INPUTS.json','iteration-0427/joint/ENTRY.json',
          'iteration-0427/joint/live.py','iteration-0401/run_contact_entry.py','iteration-0315/run_partial_child.py'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    r['tools'][f]=entry
    if f.startswith(('iteration-0458','iteration-0449')):
        m=read(p.parent/'MANIFEST.json')
        assert entry==m.get('files',m)[p.name]
r['tools']['supervisor']=pin(Path('tools/automation/native_campaign_runtime.py').read_bytes())
j=w/'joint'
r['resources']={p.relative_to(j).as_posix():pin(p.read_bytes()) for p in [j/'first.atr',j/'second.atr',*(j/'vfs').rglob('*')] if p.is_file()}
assert r['resources']==base['resources']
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
for name in ('paired-plain','paired-asan'):
    folder=j/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==9
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    for inc in ('g_cod1_select_thread_entities.inc','g_cod1_entity_links.inc','gsc_session_entity_links.inc',
                'gsc_vm_entity_links.inc','g_cod1_script_record_visit.inc','g_cod1_player_lifetime.inc'):
        assert any(p.endswith('/'+inc) for p in local),inc
    log=(folder/'compile.log').read_bytes()
    assert b'C4013' not in log and b'error C' not in log and b'error LNK' not in log
    result=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(j/(name+'.txt')).read_bytes()
    assert output==(w/'paired-plain.txt').read_bytes() and output.endswith(b'PASS records\r\n')
    for line in (b'link t=17000 slot=145 operation=1 argc=1',b'link t=17000 slot=145 operation=2 argc=1',
            b'link t=17000 slot=0 operation=1 argc=4',b'link t=17000 slot=0 operation=2 argc=4 tag=TAG_player',
            b'link t=21950 slot=0 operation=3 argc=0',b'link t=21950 slot=145 operation=3 argc=0',
            b'notify tick=99 slot=144 payload=detach player woken=1',b'notify tick=134 slot=144 payload=end woken=1',
            b'notify tick=134 slot=144 payload=end woken=0',b'load=1 start=1 stop=1 prepare=134 step=136 samples=135',
            b'pose=135 terminal=1 retire=1 publish=136',b'requests=6 origin=99',b'signals=3 wakes=2 partial_currents=2 slices=2'):
        assert output.count(line)==2,line
    players=(folder/'players.bin').read_bytes()
    assert len(players)==1568*202 and players[:1568*101]==players[1568*101:]
    records=(folder/'records.bin').read_bytes()
    prior=(prev/'joint'/name/'records.bin').read_bytes()
    assert pin(prior)==base['components'][name]['records']
    assert records==prior[:136*128]+prior[143*128:(143+136)*128]
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),players=pin(players),records=pin(records))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output','records','players'):
    assert r['components']['paired-plain'][k]==r['components']['paired-asan'][k]
r['observed']=dict(backends=2,per_backend=dict(requests=6,linked_player_frames=99,linked_origin_frames=99,
    start=17000,unlink=21950,detach_wakes=1,end_wakes=[1,0],unchanged_record_turns=136,player_snapshots=101))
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
for binary in ('WolfSP.exe','uix86.dll','cgamex86.dll'):
    r['artifacts'][binary]=base['artifacts'][binary]
for k in ('abi.exe','pair.exe'):
    r['inputs'][k]=pin((prev/k).read_bytes())
    assert r['inputs'][k]==base['inputs'][k]
assert r['inputs']['build_proposal_game.py']==base['inputs']['build_proposal_game.py']
assert r['targets']['game']['local_inputs']==base['targets']['game']['local_inputs']+1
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
