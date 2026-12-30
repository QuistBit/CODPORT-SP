from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0575').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","diagnostic.inc","report.inc","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","fixture.py","objects.json","map.c","probe.c","vfs.py","probe.cmd","plain-clips.json","plain.txt","check.py"]:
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
r=dict(experiment='E0577',parent='ab2ea6e5035839a51e48f83c50b748ac7913a9aa',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==2 and len(compiled)==1941
from collections import Counter
from itertools import product
host='src/game/gsc_host/g_cod1_actor_'
assert set(changes)=={host+k+'.inc' for k in ('placed_init','look_host')}
assert set(compiled)==set(scope['before'])
assert text(w/'diagnostic.inc').strip() in text(s/(host+'placed_init.inc'))
assert text(w/'report.inc').strip() in text(s/(host+'look_host.inc'))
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

parent=json.loads(scope['prior'](574,'BUILD_INPUTS.json'))
assert parent['source']['after']==r['source']['before']
native=json.loads(scope['prior'](574,'TAGS.json'))
assert native==parent['observed']['original']
assert pin((w/'tags.bin').read_bytes())==native['vectors'] and native['vectors']['bytes']==2048*41*4
assert pin((w/'tags.bin').read_bytes())==pin((prev/'tags.bin').read_bytes())
assert parent['observed']['clips']==dict(clips,cases=128)
assert generated==parent['generated']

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

    assert lines[-1]=='PASS 132'
    it=iter(lines[:-1]);totals=Counter()
    assert next(it)=='PC53 compared=2048 matrices=32768 angles=6144 fp-restored=2048'
    for vm,wide,k in product((0,1),(0,1),range(32)):
        ok=k<6
        head=f'vm={vm} case={k} constructed=1 hooks=1 entries=1 init=1 returned=1 checks=1 accepted=1 invokes=1 injected=0 rc={int(ok)} state='
        line=next(it);assert line.startswith(head),line
        if ok:assert line==head+'3 reason='
        else:assert 'actor look host refused' in line,line
        checks=2 if ok else int(k<30)
        lookups=0 if k>=27 else 2 if k in (2,4) else 1
        samples=0 if 6<=k<=10 else lookups
        expired=4 if ok else 1 if k>=30 else 2
        attempts=4+(14 if ok else 6 if k<30 else 2)
        expected=f'tag wide={wide} case={k} accepted={checks} calls={checks} lookups={lookups} samples={samples} sent={2*int(ok)} expired={expired} rejected={attempts} reentry={int(k==5)}'
        line=next(it);assert line==expected,(line,expected)
        totals.update(sessions=1,success=int(ok),refusal=int(not ok),lookups=lookups,samples=samples,
                      returned_vectors=2*int(ok),expired=expired,denied=attempts,recursive=int(k==5))
    previous=scope['prior'](574,'plain.txt').splitlines()[:-1]
    diagnostic='E0577 m101 slot=145.3 notActor prior=1/144 tag=0/0/0 born=1'
    assert len(previous)==257 and sum(a!=b for a,b in zip(previous,lines))==8
    assert [t.replace(diagnostic,'') for t in lines[:len(previous)]]==previous
    label='E0577 i4210 slot=144.3 row=0 prior=1/144 tag=1/1/145 tree=0/0 live=2/2 graph=1/2 time=17050/17050 body=1110 model=0/0/0 linked=00 attached=0 busy=0000 born=0'
    for vm,wide in product((0,1),(0,1)):
        assert next(it)=='observed '+label
        head=f'vm={vm} case=0 constructed=1 hooks=1 entries=1 init=1 returned=1 checks=2 accepted=2 invokes=2 injected=0 rc=0 state=5 reason=line 2: actor look host refused or changed request: '
        line=next(it);assert line.startswith(head+label+' [maps/session_probe::main/'),line
        assert next(it)==f'tag wide={wide} case=0 accepted=2 calls=2 lookups=1 samples=1 sent=2 expired=4 rejected=20 reentry=0'
    assert next(it,None)==None
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==4 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k

assert clips['cases']==132 and totals==parent['observed']['totals']
r['observed']=dict(diagnostic_only=True,ordinary_candidate=b['source']['after'],clips=clips,calls=132,
    unchanged_ordinary_counts=totals,extra_after_model_reads=4,step=4210,
    case='existing command baseline at second command',other_game_objects=57,instrumented_tu=4)
print(totals)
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
