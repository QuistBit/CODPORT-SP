from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0577').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prefix.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","probe.c","vfs.py","probe.cmd","plain-clips.json","plain.txt","check.py"]:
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
r=dict(experiment='E0579',parent='39af3ce34fab210072d587bbb8a519d15f509090',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==6 and len(compiled)==1941
from collections import Counter
from itertools import product
host='src/game/gsc_host/g_cod1_actor_'
vm='src/game/cod1_gsc/'
expected={host+'scripted_prefix.inc',host+'placed_init.inc','src/game/gsc_host/g_cod1_gsc_test.c',vm+'gsc_vm_r243_scripted_prefix.inc',vm+'gsc_session_map_scripted_pair.inc',vm+'gsc_fixture.c'}
assert set(changes)==expected and set(compiled)==set(scope['before'])
assert text(w/'prefix.inc').strip() in text(s/(host+'placed_init.inc'))
assert len(read(w/'objects.json'))==57
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
assert set(read(w/'objects.json'))=={p.name for p in (w/'game-fields/obj/game').glob('*.obj') if p.stem not in {'g_cod1_entity_host','gsc_fixture','gsc_session'}}
for n,sha in {'human.atr':'9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c','other.atr':'6be7cbc652b89cf8e5ee74c7b11ea9c1b9e746c5b149d2e3df462e35f21fb8f8','scripted.txt':'f5142905752de4f837297e30142cfdb2f0439477ecf37fd4aa686564fd5b6558'}.items():
    assert pin((w.parent/'iteration-0418'/n).read_bytes())['sha256']==sha
clips=read(w/'plain-clips.json')
assert clips==read(w/'asan-clips.json')
generated={k:pin((w/k).read_bytes()) for k in ('support.inc','bridge.inc','admit.inc','select.inc','filesystem.inc')}
r['generated']=generated

retail=json.loads(scope['prior'](403,'ORIGINAL.json'))
assert retail['game']['sha256']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert retail['methods']['animscripted']=='0x20037050'
rows={c['case']:c for c in retail['cases'] if c['method']=='animscripted'}
for argc,depth in product(range(4,7),range(2)):
    entry=rows[f'prefix {argc} depth {depth}']
    assert not entry['error'] and entry['queued']==[[1 if depth else 2,9]]
    assert entry['pending_depth']==1 and entry['record_remaining']
    assert [event[0] for event in entry['events'][-9:]]==[
        '109','pushAnimation' if argc==6 else 'undefined','pushString' if argc>=5 else 'undefined',
        'pushAnimation','pushVector','pushVector','pushString','init','release']
zero=rows['queue admission zero']
assert zero['queued']==[] and zero['pending_depth']==1 and zero['events'][-2:]==[['init',1],['release']]
assert rows['dead']['error']=='script' and rows['bad mode']['error']=='script'
assert b['observed']['generation_changes']==136
assert json.loads(scope['prior'](576,'ENTRY.json'))['effect']['scripted_prefix_denied']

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
    assert {Path(p).name for p in local}>={'probe.c','map.c','support.inc','bridge.inc','select.inc','admit.inc','filesystem.inc','gsc_fixture.c','gsc_session.c','gsc_session_map_actor_look.inc','gsc_vm_r232_actor_look.inc','g_cod1_entity_host.c','g_cod1_actor_placed_init.inc','g_cod1_actor_look_host.inc','g_cod1_actor_generic_host.inc','cod1_xanim_commands.h','cod1_xanim_instance.h'}|{Path(k).name for k in changes if not k.endswith('g_cod1_gsc_test.c')}
    log=(folder/'vm.log').read_bytes()+b'\n'+(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    import re
    from collections import Counter
    counts=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
    assert 'C4013' not in counts and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    lines=output.decode().splitlines()

    assert lines[-1]=='PASS 96' and len(lines)==481
    it=iter(lines[:-1]);expired=grants=after=denied=0
    for vmid,wide,k in product(range(2),range(2),range(24)):
        model=k%2
        variant=6+model
        low=[0,4162,65535][(variant+wide)%3]
        block=[0,1,256,2147483648][(variant+2*wide)%4]
        assert next(it)==f'clock wide={wide} variant={variant} model={model} now=17050 low={low} block={block} ok=1 checks=8 reads=2 drift=0'
        assert next(it)==f'timers 17050 {low} {block} 500 17100 19050 0 {low} 0'
        ok=int(k<7)
        head=f'vm={vmid} case={k} constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc={ok} state={3 if ok else 5} reason='
        line=next(it);assert line.startswith(head),line
        if ok:assert line==head
        else:
            err=('scripted native prefix context retired' if k==21 else 'animscripted selected normal-only optional mode' if k==23 else 'native scripted prefix refused:')
            assert line.startswith(head+'line 2: '+err) and 'maps/session_probe::main/' in line
        grant=int(k<8 or 12<=k<=21)
        end=int(k<8);bad=6*(grant+end);retired=int(k==21)
        admit=(-1 if not end else int(k!=4))
        grants+=grant;after+=end;denied+=bad;expired=max(0,grants-1)
        line=next(it)
        assert line==f'prefix trial={k} grants={grant} after={end} during={grant} denied={bad} expired={expired} admission={admit} retired={retired}',line
        assert next(it)==f'end wide={wide} case=2 model={model} installed=2 look=1 reviews=1 expired=2 rejected=4 live={0 if retired else 2}'
    assert (grants,after,denied,expired)==(72,32,624,71)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==4 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k

assert clips==dict(cases=96,reads=265,unique=265,bytes=1478596,sequence='450b8ae60e888223656c2e26d95bc437fd4d2e9d8109cbc2017d68b5f9fbfc87')
r['observed']=dict(calls=96,first_commits=32,queue_pushes=24,queue_replacements=4,queue_denials=4,
    original_init_fields_verified=28,repeat_refusals_after_commit=4,
    precommit_refusals=64,views=72,confirmed_views=32,retired=4,
    substituted_requests_denied=624,prior_tokens_denied=71,forced_callback_changes=40,
    historical_native_cases=9,queue_control='iteration-0403/ORIGINAL.json',
    model_rows=48,controlled_factory_completion=True,clips=clips,other_game_objects=57,instrumented_tu=4)
print(clips)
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
pair=w.parent/'iteration-0548'
approved=read(ev/'iteration-0548/BUILD_INPUTS.json')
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
