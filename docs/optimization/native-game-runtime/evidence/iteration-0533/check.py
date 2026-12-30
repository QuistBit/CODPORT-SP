from pathlib import Path
import sys,json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0533').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","scan.py","SITES.json","cases.py","CASES.json","original.py","ORIGINAL.json","extra.py","READ_ORDER.json","prepare.py","source.json","build.cmd","ABI_GAME.txt","ABI_PAIR.txt","samples.py","objects.json","map.c","probe.cmd","plain.txt","check.py","LIVE_QUESTION.txt","live.py","receipt.py","ENTRY.json"]:
    if '--build' in sys.argv and name in ('receipt.py','ENTRY.json'):continue
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
raw=runpy.run_path(str(where/'cases.py'),run_name='verify')
fixture=runpy.run_path(str(where/'samples.py'),run_name='verify')
scope=runpy.run_path(str(where/'prepare.py'),run_name='verify')
pin=scope['pin']
aggregate=scope['aggregate']
prev=scope['prev'].resolve()
s=scope['root'].resolve()
compiled=scope['after']
changes=scope['changes']
base=read(ev/'iteration-0458/BUILD_INPUTS.json')
prior=w.parent/'iteration-0458'
r=dict(experiment='E0535',parent='f4e44390c647553551ba8feb8e1daf700bad9ad6',source=read(w/'source.json'),components={},tools={})

b=scope['b']
assert aggregate(scope['before'])==b['source']['after']
assert len(changes)==5 and len(compiled)==1939
assert len(read(w/'objects.json'))==57
for k,t in read(w/'objects.json').items():
    assert pin((w/'game-fields/obj/game'/k).read_bytes())==t
original=read(w/'ORIGINAL.json')
extra=read(w/'READ_ORDER.json')
for k,digest in {
    'SITES.json':'b393315e503cf0f7dbe0de8e0d4e6f0cce52bb9ee99fb8eebd52886661d6d51c',
    'CASES.json':'5434d651a0cfc805966817b5499af3ba9847efb8bf4f82b70c991059fc9f58da',
    'ORIGINAL.json':'e10bade0e64e805e8429a975bdd0c22b06bcd7dec4619aae28e03734c34acc04',
    'READ_ORDER.json':'2c4e3d8280b181cd1db28084de95bc5acadca81d16ec13a841f32573525ebfc5'}.items():
    assert pin((w/k).read_bytes())['sha256']==digest,k
assert read(w/'SITES.json')['summary']==dict(indexed=809,sp_files=7,observations=13,quoted=8,grouped=0)
ref=json.loads(scope['prior'](532,'ORIGINAL.json'))
for k in ('game','engine'):assert original[k]==ref[k]
assert len(original['cases'])==158 and original['counts']==dict(calls=158,errors=13,values=777,stores=1429,visits=8382,
    events={'write-index':450,'clear':103,'remove-numeric':60,'copy':79,'remove-string':36,'clear-parent':33})
assert [row['answers']for row in extra]==[[27,21],[4,4,12],[4,4,12],[4,4,12]]
assert len(fixture['cases'])==162
for c,o in zip(fixture['cases'],fixture['real']):
    assert o['source']==pin(raw['observation'](c))['sha256']
    active=None
    for op in o['flow']:
        if op in ('write-index','clear','clear-parent'):active=op
        if op=='copy':assert active=='write-index'
        if op.startswith('remove-'):assert active=='clear'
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
    assert {Path(p).name for p in local}>={'map.c','samples.inc','gsc_fixture.c','gsc_session.c','gsc_native_imports.c','gsc_vm_results.inc','gsc_vm_arrays.inc','gsc_stack_compile.inc','gsc_stack_exec.inc','gsc_vm_array_cow_r238.inc','gsc_vm_array_collect.inc'}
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
    plan=fixture['samples']
    assert len(plan)==178 and len(lines)==357 and lines[-1]=='PASS 356'
    observed=Counter()
    guards={key:[0,0]for key in ('all','shared_original','collect','face_queue','prediction')}
    for i,((tag,script,expected,ok,frames,mode),line)in enumerate(zip(plan*2,lines)):
        rc=int(bool(ok or mode==1))
        state=4 if mode==1 else 3 if ok else 5
        head=f"vm={i//178} id={i%178} tag={tag} status={rc} ok={int(ok)} state={state} checks="
        assert line.startswith(head),line
        count,tail=line[len(head):].split(' seen=',1)
        assert count.isdecimal() and (int(count)>0 or mode==3),line
        assert tail.startswith(expected+" expect="+expected+" reason="),line
        reason=tail.split(' reason=',1)[1]
        if rc:assert not reason
        elif i%178<162:
            problem=fixture['real'][i%178]['diagnostics'][0]
            options={
             'parent-missing':['missing intermediate parent'],
             'leaf-owner':['root changed or is absent','indexed write requires array containers','requires existing array parents'],
             'parent-owner':['root changed or is absent','indexed write requires array containers','requires existing array parents'],
             'leaf-key':['array key requires an integer or string'],
             'parent-key':['array key requires an integer or string'],
             'leaf-range':['array integer key out of range'],
             'parent-range':['array integer key out of range']}
            assert any(q in reason for q in options[problem]),line
        else:assert {'legacy-capacity':'array container limit','invalid-order':'array key requires an integer or string',
            'narrow-shared':'shared container requires copy-on-write','no-delete':'indexed undefined writes are unsupported'}[tag] in reason,line
        for key,include in [('all',True),('shared_original',i%178<162),('collect',tag.startswith('collect')),('face_queue',tag=='face-queue'),('prediction',tag=='prediction')]:
            if include:guards[key][i//178]+=int(count)
        observed.update(values=len(fixture['real'][i%178]['answers'])if i%178<162 else 0,
            ready=int(state==3),retired=int(state==4),refused=int(state==5),advance=frames,
            actual_frames=(frames+int(frames>0))if mode not in (3,4) else 0,entity_checks=int(count))
    assert observed['values']==1576 and observed['ready']==320 and observed['retired']==2 and observed['refused']==34
    print(observed,guards)
    result.update(objects={p.name:pin(p.read_bytes()) for p in folder.glob('*.obj')},binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    assert len(result['objects'])==4 and not {'C4013','C4098','C4047','C4133'}&counts.keys(),counts
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k],k
r['observed']=dict(session_backends=2,sessions=356,original=original['game'],original_counts=original['counts'],
    calls=356,compared=324,matched_values=1576,matched_refusals=26,
    extra_reads=4,controlled=32,checks=observed,entity_guard_calls=guards,real_types=['local','self','level','game'],
    instrumented_tu=4,other_game_objects=57,
    risk='The original interpreter uses synthetic programs and a controlled receiver. The port uses Session source and entity services with a controlled owner. R237 time-bucket GC is exercised. Ordinary scheduling without R237 retains the container limit within a dispatch. Cross-map export, pruning and serialization are separate.',
    live_activation=False)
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
pair=w.parent/'iteration-0520'
approved=read(ev/'iteration-0520/BUILD_INPUTS.json')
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
