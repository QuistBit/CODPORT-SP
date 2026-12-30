from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0589').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","prepare.py","source.json","build.cmd","full.py","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","host.c","pcm.c","old.c","probe.cmd","plain.txt","check.py"]:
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
r=dict(experiment='E0591',parent='38bdfc15efc544f719f1a12217341ac8c480509d',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==8 and len(compiled)==1942
expected=set(["src/game/bg_cod1_script_sound.h","src/game/gsc_host/g_cod1_loop_sound_host.inc","src/game/gsc_host/g_cod1_loop_delivery_host.inc","src/game/bg_cod1_loop_sound.h","src/cgame/cg_cod1_loop_sound.inc","src/game/bg_cod1_loop_parameters.h","src/client/snd_cod1_voice.inc","src/client/snd_cod1_loop_sound.inc"])
assert set(changes)==expected and set(compiled)==set(scope['before'])
assert text(w/'full.py').rstrip()==text(ev/'iteration-0588/full.py').rstrip().replace('iteration-0588','iteration-0589')
assert pin((w/'ORIGINAL.json').read_bytes())['sha256']=='ee527f530f162f99e0325487d5439b434417c9543f0ff8a781884a0bee7f5c0a'
obs=read(w/'ORIGINAL.json')
assert obs['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert obs['engine']=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
assert obs['script_calls']==48 and obs['channel_values']==[0,3,0,3,0,4,5]
assert obs['combinations']==768 and obs['counts']==dict(close=24,create=480,draw=960,lookup=512,refresh=32,replace=240)
assert obs['table']==pin(fixture['tables']['soundaliases/iw_sound.csv'])['sha256']
earlier=read(ev/'iteration-0588/ENTRY.json')
assert earlier['effect']['loop_prepare_refused'] and earlier['effect']['loop_pc']==3550
assert earlier['effect']['radio_bsp']==74 and earlier['effect']['music_bsp']==67
r['generated']={name:pin((w/name).read_bytes()) for name in ['sound_includes.inc','tables.inc']}
r['resources']=dict(pcm=fixture['origins'],tables=pin(fixture['rawtable']))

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
        if '/candidate-src/' in k:
            prefix,path=k.split('/candidate-src/')
            if prefix=='iteration-0589':assert compiled[path]==v,k
            else:
                assert prefix=='iteration-0588' and scope['before'][path]==v,k
                assert Path(path).name in {'bg_cod1_script_sound.h','bg_cod1_sound_absence56.inc','bg_cod1_sound_rows56.inc','bg_cod1_sound_skip56.inc'}
                if path not in changes:assert v==compiled[path]
    required={'host.c','pcm.c','old.c','sound_includes.inc','tables.inc',
        'gsc_fixture.h','bg_cod1_sound_read56.inc','snd_cod1_stream_wav.h','bg_cod1_loop_receipt.h'}
    required.update(Path(p).name for p in changes)
    assert required<={Path(k).name for k in local}
    assert all(f'iteration-{n}/candidate-src/src/game/bg_cod1_script_sound.h' in local for n in ('0588','0589'))
    assert len(list(folder.glob('*.obj')))==3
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

    assert lines==['alias=0 old_held=1 callback_drift=30','alias=1 old_held=1 callback_drift=30',
        'pair tables=6 wire_invalid=7 receipts=8 resync=1 stop=1 retire=1 reads=223',
        'pcm boundaries=6 refresh=4 pairs=4 drift=2 opens=23 closes=23 rewinds=37 draws=34 raw=1338 bytes=4098048',
        'PASS']
    assert not counts,counts
    result.update(output=pin(output),objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')})
    r['components'][name]=result
for k in ('inputs','output'):assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(calls=768,script_calls=48,original_order=obs['ordered'],old_rejections=2,callback_drift=60,
    received=8,reconnect_request=1,malformed=7,pairs=4,distance_cases=6,refresh=4,scene_drift=2,
    opens=23,closes=23,rewinds=37,pcm_bytes=4098048,device=False,controlled_session=True,
    v3_retained=True,v4_voice_channel=3)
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
for name in r['targets']:
    mismatch=r['targets'][name]['revision_aware_inputs']!=b['targets'][name]['revision_aware_inputs']
    assert mismatch==(name in ('game','wolf','cgame')),name
for name in ('WolfSP.exe','qagamex86.dll','cgamex86.dll'):
    assert r['artifacts'][name]!=b['artifacts'][name]
write(w/'BUILD_INPUTS.json',r)
print(r['total_units'],r['warnings'],r['observed']['calls'])
