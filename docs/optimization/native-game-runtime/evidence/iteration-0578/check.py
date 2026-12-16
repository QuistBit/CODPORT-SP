from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0578').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","parts.inc","prepare.py","source.json","build.cmd","full.py","ABI_GAME.txt","ABI_PAIR.txt","select_body.py","bodies.json","server.c","assets.py","server.cmd","sv-plain-assets.json","sv-plain.txt","fixture.py","objects.json","map.c","probe.c","vfs.py","probe.cmd","plain-clips.json","plain.txt","check.py"]:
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
r=dict(experiment='E0580',parent='29e5095ba8721e00f2e0a5600b835db1dddfe5ea',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==7 and len(compiled)==1942
from collections import Counter
from itertools import product
host='src/game/gsc_host/'
expected={'src/game/g_cod1_actor.h','src/game/cod1_dobj.h','src/server/sv_cod1_dobj.inc'} | {host+'g_cod1_'+k for k in ('actor_bootstrap_host.inc','entity_host.c','script_model_thread.inc','script_model_parts.inc')}
assert set(changes)==expected and set(compiled)-set(scope['before'])=={host+'g_cod1_script_model_parts.inc'}
assert text(w/'parts.inc').strip()==text(s/(host+'g_cod1_script_model_parts.inc')).strip()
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


original=read(w/'ORIGINAL.json')
assert original['game']=='27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577'
assert original['engine']=='4ac885ef7c214904ea00c29dcc8f99064711131210d64ad35629125da3cf4e02'
assert original['counts']==dict(rows=2256,refresh=1940,selected_tree=1128,attach=1120,compose=1034,
    no_primary_refresh=906,detach=880,duplicate=644,resolved=544,missing=256,detachall=128,setmodel=128,full=60,first_blank=8)
assert original['vectors']==dict(size=40,**pin((w/'parts.bin').read_bytes()))
assert original['vectors']['sha256']=='03a3d7b255e72579ad37f7d3dd2435be54bfc8fad8f05681c18ba855f90cb78b'
r['original']=original
bindings=read(w/'bodies.json')
for k,t in bindings.items():assert compiled['src/'+k]==t
assert 'server/sv_cod1_dobj.inc' in bindings
sel=text(where/'select_body.py').split("Path('query.inc').write_bytes")[0]
sel=sel.replace("root=Path('candidate-src/src')","root=srcroot")
view={'srcroot':s/'src'}
exec(sel,view)
assert view['pins']==bindings and (w/'query.inc').read_bytes()==('\n'.join(view['pieces'])+'\n').encode()
assets=read(w/'sv-plain-assets.json')
assert assets==read(w/'sv-asan-assets.json')==dict(reads=78,unique=6,bytes=47643,
    sequence='b3007596fd971cf9c5968bc1292ad07d02b75074ac07e9e258cbe90b703aaf3d')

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

r['server']={}
for name in ('sv-plain','sv-asan'):
    folder=w/name
    local=deps([folder/'deps.json'])
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(k).name for k in local}>={'server.c','query.inc','cod1_dobj.h','sv_cod1_dobj_pool.h','sv_cod1_play_api.inc'}
    log=(folder/'compile.log').read_bytes()
    assert not any(term in log for term in (b'error C',b'error LNK',b'C4013',b'C4098',b'C4047',b'C4133'))
    output=(w/(name+'.txt')).read_bytes()
    assert output.decode().splitlines()==['assembled models=3 bones=98 duplicate=4','PASS refresh=8 denied=38 reads=78 released=78',str(assets)]
    write(w/(name+'-inputs.json'),local)
    r['server'][name]=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log),
        binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
for k in ('inputs','output'):assert r['server']['sv-plain'][k]==r['server']['sv-asan'][k]
for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==4,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','support.inc','bridge.inc','select.inc','admit.inc','filesystem.inc','gsc_fixture.c','gsc_session.c','gsc_session_map_actor_look.inc','gsc_vm_r232_actor_look.inc','g_cod1_entity_host.c','g_cod1_actor_placed_init.inc','g_cod1_actor_look_host.inc','g_cod1_actor_generic_host.inc','cod1_xanim_commands.h','cod1_xanim_instance.h'}|{'g_cod1_script_model_parts.inc','g_cod1_script_model_thread.inc','cod1_dobj.h','g_cod1_actor.h'}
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

    assert lines[:2]==['original=2256 refresh=1940 resolved=544 linked=128 nested=3880',
        'callback refused=11 reentrant=1']
    assert lines[-1]=='PASS 24' and len(lines)==51
    it=iter(lines[2:-1])
    for vmid,wide,k in product(range(2),range(2),range(6)):
        ok=int(k in (0,1,5))
        head=f'vm={vmid} case={k} constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc={ok} state={3 if ok else 5} reason='
        line=next(it);assert line.startswith(head),line
        if ok:assert line==head
        else:
            err={2:"model 'XMODEL/TEST_03' already attached to tag 'tag_a'",3:"maximum attached models exceeded",
                4:"failed to detach model 'xmodel/test_02' from tag ''"}[k]
            assert line.startswith(head+'line 2: native entity method refused: '+err+' [maps/session_probe::main/'),line
        assert next(it)==f'parts wide={wide} case={k} refresh={[6,4,3,8,0,2][k]} count={[0,2,0,7,0,0][k]} links={[1,2,1,1,0,0][k]}'
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==4 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k


assert clips==dict(cases=24,reads=263,unique=263,bytes=1475285,sequence='fffca0ec47a48f1350008efd79c4c5f38872ebc217e95258334282b158e0fe11')
r['observed']=dict(calls=24,scripted_success=12,scripted_errors=12,original_rows=2256,refresh=1940,links=128,
    resolved=544,nested_refusals=3880,registration_and_refresh_controls=12,server_transfers=8,server_rejections=38,
    server_callback_drifts=24,server_bones=98,server_duplicate=4,server_parts=3,server_assets=assets,
    clips=clips,other_game_objects=57,instrumented_tu=4)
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
assert r['targets']['game']['local_inputs']==b['targets']['game']['local_inputs']+1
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
