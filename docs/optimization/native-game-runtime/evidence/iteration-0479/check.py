from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0479').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","map.c","probe.c","probe.cmd","vfs.py","filesystem.inc","fixture.py","parts.json","objects.json","assets.json","plain.txt","plain-clips.json","check.py"]:
    actual=text(w/name)
    assert actual==text(where/name)
runpy.run_path(str(where/'fixture.py'),run_name='verify')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
prev=w.parent/'iteration-0469'
s=prev/'candidate-src'
compiled={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
b=read(ev/'iteration-0469/BUILD_INPUTS.json')
assert aggregate(compiled)==b['source']['after'] and len(compiled)==1936
assert pin((prev/'game-fields/bin/qagamex86.dll').read_bytes())==b['artifacts']['qagamex86.dll']
r=dict(experiment='E0481',parent='a84a69645fb34b3e36e7524b773652202056f7b7',source=dict(after=aggregate(compiled),changes={},reuse='iteration-0469/candidate-src'),components={},tools={})
r['assets']=read(w/'assets.json')
assert r['assets']==read(ev/'iteration-0478/assets.json')
assert '85bee67334bc552b77bcc197deee224958974163281b530be2eb2f0ceca8ccc0'==b['source']['after']['sha256']
r['objects']=aggregate(read(w/'objects.json'))
assert len(read(w/'objects.json'))==56
for f in ('iteration-0418/probe.c','iteration-0471/probe.c','iteration-0469/BUILD_INPUTS.json'):
    p=ev/f
    entry=pin(p.read_bytes().replace(b'\r\n',b'\n'))
    r['tools'][f]=entry
    assert entry==read(p.parent/'MANIFEST.json')['files'][p.name]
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
    assert len(items)==5
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert expected[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','support.inc','select.inc','admit.inc','gsc_fixture.c','gsc_session.c','gsc_native_imports.c','g_cod1_entity_host.c','g_cod1_actor_generic_host.inc','g_cod1_actor_placed_init.inc','bridge.inc','filesystem.inc','gsc_session_map_actor_animations.inc','gsc_vm_placed_init.inc'}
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
    assert len(lines)==10
    for vm in range(2):
        section=lines[vm*5:vm*5+5]
        for case,j in enumerate((0,2,3,4)):
            expected_line=f'vm={vm} case={case} constructed=1 hooks=1 entries=1 init={int(case!=1)} returned={int(case in (0,3))} checks={int(case!=0)} rc={int(case==0)} state={5 if case else 3} reason='
            assert section[j].startswith(expected_line),section[j]
        for j,module in [(1,'aitype/probe'),(3,'animscripts/init'),(4,'maps/session_probe')]:
            assert 'actor animation host refused or changed command: slot=144 generation=3 method=2 ordinal=273 ' in section[j]
            assert '['+module+'::main/' in section[j]
    result['resources']=read(w/(name+'-clips.json'))
    assert result['resources']==dict(cases=8,reads=263,unique=263,bytes=1475285,sequence='fffca0ec47a48f1350008efd79c4c5f38872ebc217e95258334282b158e0fe11')
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output','resources'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(sessions=8,vm_backends=2,loaded_clips_each=263,
    hooks=8,constructed_entry_attempts=8,placed_init_attempts=6,placed_init_returns=4,diagnostic_main_attempts=4,
    diagnostic_waiting_controls=2,setanim_ordinal=273,live_validation_refusals=6,invocations=0,trees_created=0)
r['reused']={k:b[k] for k in ('artifacts','targets','abi','protocol')}
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])
