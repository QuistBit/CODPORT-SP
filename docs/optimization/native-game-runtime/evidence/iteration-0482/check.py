from pathlib import Path
import json,runpy,hashlib
w=Path('build/native-game-runtime/iteration-0482').resolve()
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","original.py","REFERENCE.json","fixture.py","compare.inc","assets.json","parts.json","objects.json","plain.txt","plain-clips.json","check.py"]:
    assert text(w/name)==text(where/name)
runpy.run_path(str(where/'fixture.py'),run_name='verify')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
prev=w.parent/'iteration-0481'
s=prev/'candidate-src'
compiled={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
b=read(ev/'iteration-0481/BUILD_INPUTS.json')
assert aggregate(compiled)==b['source']['after'] and len(compiled)==1936
assert pin((prev/'game-fields/bin/qagamex86.dll').read_bytes())==b['artifacts']['qagamex86.dll']
r=dict(experiment='E0484',parent='5cfde2cee1a53bc5b433c39135cef2dea1891a18',source=dict(after=aggregate(compiled),changes={},reuse='iteration-0481/candidate-src'),components={},tools={})
r['reused']=dict(abi=b['abi'],protocol=b['protocol'],artifacts=b['artifacts'],targets=b['targets'])
r['objects']=aggregate(read(w/'objects.json'))
assert len(read(w/'objects.json'))==59
for name in ('assets.json','parts.json'):
    assert read(w/name)==read(ev/'iteration-0481'/name)
for f in ['iteration-0418/probe.c','iteration-0471/probe.c','iteration-0477/REFERENCE.json','iteration-0481/BUILD_INPUTS.json','iteration-0481/assets.json','iteration-0481/parts.json']+['iteration-0480/'+name for name in ('probe.c','map.c','fixture.py','filesystem.inc','vfs.py','probe.cmd')]:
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
assert text(ev/'iteration-0480/filesystem.inc')==text(w/'filesystem.inc')
for name in ('plain','asan'):
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==2
    local=deps(items)
    for k,v in local.items():
        if '/candidate-src/' in k:assert compiled[k.split('/candidate-src/')[1]]==v,k
    assert {Path(p).name for p in local}>={'probe.c','map.c','compare.inc','support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc',
        'g_cod1_entity_host.c','g_cod1_actor_generic_host.inc','g_cod1_actor_clone_storage45.h','g_cod1_actor_locomotion_resources.inc',
        'cod1_actor_generic_tree14.h','cod1_actor_tree_clock14.h','g_cod1_actor_placed_init.inc'}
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
    assert lines[0]=='storage 2078 266008 66496 58208 141304'
    assert lines[-1].endswith('rc=1 state=3 reason=')
    assert lines.count('detached fresh=1 clone=1 copy=124704 bank=1 loco=0 empty=1 weighted=0 cloned=0')==1
    # The first experiment supplied the topology and numerical reference to original.py.
    # The extra active-resource check must leave every input byte unchanged.
    before=b''.join(line for line in output.splitlines(keepends=True) if not line.startswith(b'detached '))
    assert pin(before)==dict(bytes=2885,sha256='7b96f1f1e70cb6ed5eea14dec7a6fe8789e6c20feb2fb5931c0c12eab746a81b')
    assert sum(line.startswith("sample ") for line in lines)==40
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),reference_input=pin(before),resources=read(w/(name+'-clips.json')))
    assert result['resources']==dict(b['components']['plain']['resources'],cases=1)
    r['components'][name]=result
    print(name,result['count'],result['warnings'],result['by_code'])
for k in ('inputs','output','resources'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
ref=read(w/'REFERENCE.json')
assert pin((w/'REFERENCE.json').read_bytes())==dict(bytes=8863,sha256='6c63dc16fdf17b3d3dbcff79bdfb49062f4f1621cb327354bb382cbc129503af')
prior=read(ev/'iteration-0477/REFERENCE.json')
r['reference']={k:ref[k] for k in ('game','fixed_engine','unicorn')}
for k in ('game','fixed_engine'):assert ref[k]==prior[k]
branches=ref['comparison']
assert [x['count'] for x in ref['controlled_widths']]==[4,50,2078]
for run in ref['controlled_widths']+[branches]:
    assert run['actor_headers']==32 and run['body_headers']==64 and run['extra_headers']==1
    assert run['live_rows']==run['retained_allocations']==0 and run['total_requested']==97*(10+8*run['count'])
assert [x[0] for x in branches['allocations']]==(['first']*6+['correction_A']*2+['correction_B']*2)*2
assert branches['services'].count(109)==10
for actor in branches['actors']:
    steps=actor['steps']
    assert [s['checked'] for s in steps if 'checked' in s]==[6,6,8,10,10]
    assert [s['server'][0] for s in steps[-4:]]==[.25,.25,.25,0]
    assert all(s['client'][0]==.75 for s in steps[-4:])
r['observed']=dict(controlled_widths=[4,50,2078,10],actor_headers=32,body_headers=64,extra_headers=1,initial_live_rows=0,
    service_109_calls=10,dobj_binds=2,actor_indices=[0,31],controlled_server_row_comparisons=80,fields_per_comparison=8,
    new_rows_per_sequence=[6,0,2,2,0],scoped_restarts_per_sequence=1,
    detached_record_block_bytes=266008,clone_payload_bytes_without_names=124704,
    empty_assets=True,weighted_assets=False,clone_assets=False,port_publications=0)
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])
