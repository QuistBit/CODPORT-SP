from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0478').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","g_cod1_body_catalog.h","map.c","probe.c","probe.cmd","fixture.py","parts.json","assets.json","plain.txt","check.py"]:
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
r=dict(experiment='E0480',parent='2cc4ab6af5b6489c58b701f03da8842ea7824f61',source=dict(after=aggregate(compiled),changes={},reuse='iteration-0469/candidate-src'),components={},tools={})
r['assets']=read(w/'assets.json')
for f in ('iteration-0418/probe.c','iteration-0471/probe.c','iteration-0477/g_cod1_body_animation.h','iteration-0469/BUILD_INPUTS.json'):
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
    assert {Path(p).name for p in local}>={'probe.c','map.c','support.inc','select.inc','admit.inc','gsc_fixture.c','gsc_session.c','gsc_native_imports.c','g_cod1_body_catalog.h','cod1_xanim_instance.h','g_cod1_actor_clone_storage45.h','registry.inc','g_cod1_body_animation.h'}
    log=(folder/'compile.log').read_bytes()
    assert b'error C' not in log and b'error LNK' not in log
    counts={k:log.count(('warning '+k).encode()) for k in ('C4102','C4244','C4101','C4090')}
    assert counts=={'C4102':577,'C4244':2,'C4101':4,'C4090':1} and log.count(b'warning C')==sum(counts.values())
    result=dict(by_code=counts,inputs=aggregate(local),count=len(local),warnings=log.count(b'warning C'),compile=pin(log))
    write(w/(name+'-inputs.json'),local)
    output=(w/(name+'.txt')).read_bytes()
    assert output.decode().splitlines()==[
        'program=1 source=1 instance=1 space=1 definition=1 declared=2077 game=2078 nodes=4 rows=1 retired=2 playback=0 move=0',
        'program=2 source=4 instance=2 space=2 definition=3 declared=2077 game=2078 nodes=50 rows=0 retired=4 playback=0 move=0']
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output))
    r['components'][name]=result
    print(name,result['count'],result['warnings'])
for k in ('inputs','output'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(sessions=2,authored_each=2077,game_topology_each=2078,
    dynamic_nodes=[4,50],vm_rows_available=[True,False],peer_invalidations=2,
    controlled_dense_records=2,legacy_builds=0,native_acquisitions=0,transfers=0,retired_records=2)
r['reused']={k:b[k] for k in ('artifacts','targets','abi','protocol')}
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])
