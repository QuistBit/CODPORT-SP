from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0579').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","ORIGINAL.json","brush.py","BRUSH.json","prepare.py","source.json","build.cmd","full.py","ABI_GAME.txt","ABI_PAIR.txt","select_body.py","bodies.json","server.c","assets.py","server.cmd","sv-plain-assets.json","sv-plain.txt","fixture.py","objects.json","map.c","probe.c","controls.inc","vfs.py","probe.cmd","plain-clips.json","plain.txt","check.py"]:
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
r=dict(experiment='E0581',parent='29877f96cddd1f8d867fc67d0469963d8367a48a',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==6 and len(compiled)==1942
from collections import Counter
from itertools import product
host='src/game/gsc_host/'
expected={'src/qcommon/cod1_dobj_bone_query.h','src/server/sv_cod1_play_api.inc','src/game/g_cod1_entity_host.h',
          'src/game/g_cod1_mapspawn.h',host+'g_cod1_entity_links.inc','src/game/g_mover.c'}
assert set(changes)==expected and set(compiled)==set(scope['before'])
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
assert original['aliases']==[4,25,3] and original['models']==32 and original['assemblies']==300
assert original['unique_part_sets']==10 and original['unique_pose_sets']==4 and original['samples']==980
assert original['resource_sequence']=='aa76bd5c7bea14442b6b82b46684f5eb29f74b5c608e225fead86a721862863b'
assert original['root_tag']==0 and original['duplicates']==4 and original['channels']==102
assert original['vectors']==pin((w/'poses.bin').read_bytes())==dict(bytes=67980,sha256='aeba0510d37c990e9663a91ec5d1a7847b7cec6be893366832ef2ed31ff3ffa6')
last=read(ev/'iteration-0578/ORIGINAL.json')
assert last['vectors']==dict(size=40,**pin((w.parent/'iteration-0578/parts.bin').read_bytes()))
assert last['vectors']['sha256']=='03a3d7b255e72579ad37f7d3dd2435be54bfc8fad8f05681c18ba855f90cb78b'
brush=read(w/'BRUSH.json')
assert brush['vectors']==pin((w/'brush.bin').read_bytes())==dict(bytes=5904,sha256='af4cff8baa999101b34ebd3608620147d5c948fa543fb3f7fc65117402d52172')
assert brush['rows']==48 and len(brush['trials'])==12
cold=[120,124,125,126,132];warm=[120,132]
for i,t in enumerate(brush['trials']):
    argc,tag=[(1,-1),(2,0),(2,2),(4,0),(4,2),(4,7)][i%6]
    assert (t['argc'],t['tag'])==(argc,tag)
    assert t['flags']==hex(0x408000+(0x3000 if i>=6 else 0)) and t['constructor']==[49,66]
    assert t['delayed']==(argc!=2) and t['detached'] and t['kept']
    assert t['calls']==([93,131]+(cold if argc==2 else []) if argc>1 else [])
    assert t['frames']==[((cold if (not j and argc==4) or j==2 else warm) if argc>1 else [])+[66] for j in range(4)]
r['brush']=brush
r['parts_vectors']=last['vectors']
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
assert assets==read(w/'sv-asan-assets.json')==dict(reads=884,unique=40,bytes=258171,
    sequence='91dd4154c62fd2e499ac149247d94874f88123dbd0893642434d3bdb27437465')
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
    assert {Path(k).name for k in local}>={'server.c','query.inc','cod1_dobj.h','sv_cod1_dobj_pool.h','sv_cod1_play_api.inc','cod1_dobj_bone_query.h'}
    log=(folder/'compile.log').read_bytes()
    assert not any(term in log for term in (b'error C',b'error LNK',b'C4013',b'C4098',b'C4047',b'C4133'))
    output=(w/(name+'.txt')).read_bytes()
    assert output.decode().splitlines()==['assembled models=3 bones=98 duplicate=4',
        'variants=300 rows=29400 names=29400 samples=28200 duplicate=1200 hits=4200 mapped=28200 stale=2100',
        'different=97566 rows=28800 maxAxis=5.96046447754e-08 maxPosition=2.86102294922e-06',
        'PASS refresh=308 denied=38 reads=884 released=884',str(assets)]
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
    assert {Path(p).name for p in local}>={'probe.c','map.c','support.inc','bridge.inc','select.inc','admit.inc','filesystem.inc','gsc_fixture.c','gsc_session.c','gsc_session_map_actor_look.inc','gsc_vm_r232_actor_look.inc','g_cod1_entity_host.c','g_cod1_actor_placed_init.inc','g_cod1_actor_look_host.inc','g_cod1_actor_generic_host.inc','cod1_xanim_commands.h','cod1_xanim_instance.h'}|{'controls.inc','g_cod1_entity_links.inc','g_cod1_script_model_parts.inc','g_cod1_script_model_thread.inc','cod1_dobj.h','g_cod1_actor.h'}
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

    assert lines[:5]==['original=2256 refresh=1940 resolved=544 linked=128 nested=3880',
        'callback refused=11 reentrant=1',
        'brush trials=12 rows=48 poses=44 names=10 links=48 think=48',
        'brush different=166 local=7.62939453125e-06 linear=3.0517578125e-05 angle=2.28881835938e-05',
        'brush denied=33 callback=9']
    assert lines[-1]=='PASS 24' and len(lines)==54
    it=iter(lines[5:-1])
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
    resolved=544,nested_refusals=3880,registration_and_refresh_controls=12,server_transfers=308,server_rejections=38,
    server_callback_drifts=24,server_bones=98,server_duplicate=4,server_parts=3,server_assets=assets,
    server_variants=300,server_names=29400,server_masks=29400,server_matrix_queries=28200,server_duplicate_rows=1200,
    server_cache_hits=4200,server_channels=28200,server_stale=2100,server_different_rows=28800,server_different_values=97566,
    server_max_axis=5.96046447754e-08,server_max_position=2.86102294922e-06,server_tolerance=1e-5,
    brush_cases=12,brush_rows=48,brush_name_queries=10,brush_pose_queries=44,brush_relinks=48,brush_thinks=48,
    brush_different_values=166,brush_max_local=7.62939453125e-06,brush_max_position=3.0517578125e-05,
    brush_max_angle=2.28881835938e-05,brush_tolerance=1e-4,brush_denials=33,brush_link_drifts=9,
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
