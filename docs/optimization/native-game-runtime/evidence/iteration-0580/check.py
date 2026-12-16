from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0580').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","source.json","build.cmd","full.py","ABI_GAME.txt","ABI_PAIR.txt","key_select.py","key.c","key.cmd","key-base-plain.txt","key-candidate-plain.txt","fixture.py","objects.json","map.c","probe.c","controls.inc","record.inc","vfs.py","probe.cmd","baseline.py","base.cmd","plain-clips.json","plain.txt","check.py"]:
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
r=dict(experiment='E0582',parent='20276ca611c201d1f83ea863571d47add1c761d0',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==6 and len(compiled)==1942
from collections import Counter
from itertools import product
host='src/game/gsc_host/'
expected={'src/server/sv_game.c','src/server/sv_cod1_play_sample.inc','src/client/cl_cod1_keybinding.inc',
          'src/cgame/cg_cod1_keybinding.inc',host+'g_cod1_keybinding_host.inc',host+'g_cod1_script_record_visit.inc'}
assert set(changes)==expected and set(compiled)==set(scope['before'])
for name in expected:
    assert 'E0582' in text(s/name) and 'E0582' not in text(prev/'candidate-src'/name)
runpy.run_path(str(where/'key_select.py'),run_name='verify')
runpy.run_path(str(where/'baseline.py'),run_name='verify')
assert len(read(w/'objects.json'))==57
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
assert set(read(w/'objects.json'))=={p.name for p in (w/'game-fields/obj/game').glob('*.obj') if p.stem not in {'g_cod1_entity_host','gsc_fixture','gsc_session'}}
for n,sha in {'human.atr':'9c3f0585d21ddd196ee695f554c48ee432f4759c5104fba4b72e47d8b1ae774c','other.atr':'6be7cbc652b89cf8e5ee74c7b11ea9c1b9e746c5b149d2e3df462e35f21fb8f8','scripted.txt':'f5142905752de4f837297e30142cfdb2f0439477ecf37fd4aa686564fd5b6558'}.items():
    assert pin((w.parent/'iteration-0418'/n).read_bytes())['sha256']==sha
clips=read(w/'plain-clips.json')
assert clips==read(w/'asan-clips.json')
generated={k:pin((w/k).read_bytes()) for k in ('support.inc','bridge.inc','admit.inc','select.inc','filesystem.inc','base.inc','candidate.inc','probe_base.c','record_base.inc','base.rsp','base_vfs.py')}
r['generated']=generated


assert b['observed']['brush_rows']==48 and b['observed']['server_names']==29400
assert b['brush']['vectors']==pin((w.parent/'iteration-0579/brush.bin').read_bytes())
assert b['parts_vectors']==dict(size=40,**pin((w.parent/'iteration-0578/parts.bin').read_bytes()))
r['parts_vectors']=b['parts_vectors']
r['brush']=b['brush']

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

r['binding']={}
def source_deps(local,base):
    for k,v in local.items():
        if '/candidate-src/' in k:
            folder,key=k.split('/candidate-src/')
            assert folder==('iteration-0579' if base else 'iteration-0580'),k
            assert (scope['before'] if base else compiled)[key]==v,k
for name,mode in product(['base','candidate'],['plain','asan']):
    key='key-'+name+'-'+mode
    folder=w/key
    local=deps([folder/'deps.json'])
    source_deps(local,name=='base')
    assert {Path(k).name for k in local}>={'key.c',name+'.inc','g_cod1_keybinding_host.inc',
        'gsc_keybinding_payload.inc','cl_cod1_keybinding.inc','cg_cod1_keybinding.inc','bg_cod1_keybinding.h','keycodes.h'}
    log=(folder/'compile.log').read_bytes()
    assert not any(term in log for term in (b'error C',b'error LNK',b'warning C')),log[:256]
    output=(w/(key+'.txt')).read_bytes()
    assert output.decode().splitlines()==[
        'active requests=6 confirmation=18 scans=42711',
        'primed visits=1 reads=1 scans=0 cached=-1',
        'PASS accepted=12 refused=44 trace=d3c8d4d8',
        ('reports game=0 sv=0 cl=0 cg=0' if name=='base' else 'reports game=44 sv=5 cl=18 cg=8')]
    write(w/(key+'-inputs.json'),local)
    r['binding'][key]=dict(inputs=aggregate(local),count=len(local),warnings=0,compile=pin(log),
        binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
for kind in ['base','candidate']:
    for k in ('inputs','output'):
        assert r['binding']['key-'+kind+'-plain'][k]==r['binding']['key-'+kind+'-asan'][k]
for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==4,len(items)
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','support.inc','bridge.inc','select.inc','admit.inc','filesystem.inc','gsc_fixture.c','gsc_session.c','gsc_session_map_actor_look.inc','gsc_vm_r232_actor_look.inc','g_cod1_entity_host.c','g_cod1_actor_placed_init.inc','g_cod1_actor_look_host.inc','g_cod1_actor_generic_host.inc','cod1_xanim_commands.h','cod1_xanim_instance.h'}|{'record.inc','g_cod1_script_record_visit.inc','controls.inc','g_cod1_entity_links.inc','g_cod1_script_model_parts.inc','g_cod1_script_model_thread.inc','cod1_dobj.h','g_cod1_actor.h'}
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

    assert lines[:6]==['original=2256 refresh=1940 resolved=544 linked=128 nested=3880',
        'callback refused=11 reentrant=1',
        'brush trials=12 rows=48 poses=44 names=10 links=48 think=48',
        'brush different=166 local=7.62939453125e-06 linear=3.0517578125e-05 angle=2.28881835938e-05',
        'brush denied=33 callback=9',
        'record samples=16 stops=2 success=2 denied=19 terminal=1']
    assert lines[-1]=='PASS 24' and len(lines)==55
    it=iter(lines[6:-1])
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
r['baseline']={}
for mode in ('plain','asan'):
    name='base-'+mode
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==1
    local=deps(items)
    source_deps(local,True)
    assert {Path(k).name for k in local}>={'probe_base.c','record_base.inc','g_cod1_script_record_visit.inc'}
    log=(folder/'compile.log').read_bytes()
    assert not any(term in log for term in (b'error C',b'error LNK',b'C4013',b'C4098',b'C4047',b'C4133'))
    output=(w/(name+'.txt')).read_bytes()
    assert output==(w/(mode+'.txt')).read_bytes() and clips==read(w/(name+'-clips.json'))
    write(w/(name+'-inputs.json'),local)
    r['baseline'][name]=dict(inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log),
        binary=pin((folder/'test.exe').read_bytes()),output=pin(output),objects=read(ev/'iteration-0579/objects.json'),
        unchanged={f:pin((w/mode/f).read_bytes())for f in ('map.obj','gsc_fixture.obj','gsc_session.obj')})
assert r['baseline']['base-plain']['inputs']==r['baseline']['base-asan']['inputs']
r['observed']=dict(diagnostic_only=True,ordinary_candidate=b['source']['after'],
    calls=24,scripted_success=12,scripted_errors=12,original_rows=2256,brush_rows=48,brush_denials=33,
    binding_success=12,binding_denials=44,binding_reads=6,binding_validations=18,
    primed_pre_scan_refusal=True,diagnostic_owner_counts=[44,5,18,8],
    record_samples=16,record_stops=2,record_success=2,record_denials=19,terminal_retired=1,
    matched_ordinary=True,clips=clips,other_game_objects=57,instrumented_tu=4)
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
