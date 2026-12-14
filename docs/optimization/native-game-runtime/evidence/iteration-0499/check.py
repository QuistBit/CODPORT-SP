from pathlib import Path
import runpy,hashlib,json
where=Path(__file__).parent
scope=runpy.run_path(str(where/'fixture.py'),run_name='verify')
w=scope['w'].resolve()
prev=scope['prev']
ev=scope['ev']
read=scope['read']
pin=scope['pin']
get=scope['get']
setup=runpy.run_path(str(where/'prepare.py'),run_name='verify')
aggregate=setup['aggregate']
compiled=scope['compiled']
base=json.loads(get('BUILD_INPUTS.json'))
assert setup['after']==compiled
def write(p,m):p.write_bytes((json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
for name in ["QUESTION.txt","prepare.py","profile.inc","build.cmd","client_build.py","fixture.py","evaluate.inc","pose.json","plain.txt","plain-clips.json","ABI_PAIR.txt","check.py"]:
    assert scope['text'](w/name)==scope['text'](where/name)
for name in ['fixture.py','pose.json','BUILD_INPUTS.json']:
    assert get(name)==scope['text'](prev/name)
original=ev/'iteration-0438'
pins={}
for name in ['README.md','ORIGINAL.json','map.inc']:
    pins[name]=pin((original/name).read_bytes().replace(b'\r\n',b'\n'))
    assert pins[name]==read(original/'MANIFEST.json')['files'][name]
r=dict(experiment='E0501',parent='7ffcb1a1018b1302c2a9bb3eee440e3f850e3591',source=scope['source'],original_E0440=pins,
       components={},reuse='E0498 GAME',abi=base['abi'],protocol=base['protocol'])
game=w.parent/'iteration-0496/game-fields/bin/qagamex86.dll'
assert pin(game.read_bytes())==base['artifacts'][game.name]
assert scope['text'](w/'ABI_PAIR.txt').strip()=='GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0'
r['artifacts']={game.name:pin(game.read_bytes()),'cgamex86.dll':pin((w/'final/bin/cgamex86.dll').read_bytes())}
r['consumer']=read(w/'pose.json')
r['generated']={name:pin((w/name).read_bytes()) for name in ['probe.cmd','vfs.py','client.c','pose.inc','consumer.inc','evaluate.inc','build.cmd','client_build.py']}
r['base_manifest']=pin((scope['d']/'MANIFEST.json').read_bytes().replace(b'\r\n',b'\n'))
import re
from collections import Counter
s=scope['s']
c=w/'final/obj/cgame'
config=read(s/'tools/windows-x86.json')['cgame']
headers=read(s/'tools/windows-headers.json')
units={}
depset={}
for idx,group in enumerate(config['compile']):
    hdr=headers[group['headers']]
    for src in group['sources']:
        deps=read(c/'dependencies'/(Path(src).name+'.json'))['Data']
        seen={}
        for f in [deps['Source']]+deps['Includes']:
            path=Path(f).resolve()
            if not path.is_relative_to(w):
                assert 'microsoft visual studio' in f.lower() or 'windows kits' in f.lower()
                continue
            key=path.relative_to(w/'final/obj/inputs').as_posix()
            name=hdr.get(key,key)
            seen[key]=pin((s/name).read_bytes())
            if key not in hdr:
                if key.startswith("src/"):assert seen[key]==compiled[key]
                else:assert key=='main/ui/menudef.h' and pin(path.read_bytes())==seen[key],key
            depset[name]=seen[key]
        assert src in seen and src not in units
        units[src]=[group['headers'],len(seen),aggregate(seen)]
        if src.endswith('/cg_ents.c'):
            assert all(seen[k]==v for k,v in r['source']['changes'].items())
            assert all(k in seen for k in hdr)
assert len(units)==len(list(c.glob('*.obj')))==33
logs={p.name:pin(p.read_bytes()) for p in c.glob('*.log')}
log=b'\n'.join(p.read_bytes() for p in c.glob('*.log'))
assert not re.search(rb'error (C|LNK)|warning C4013',log)
warn=dict(Counter(re.findall(r'warning (C\d+)',log.decode('ascii','ignore'))))
r['module']=dict(units=len(units),groups=aggregate(units),dependencies=len(depset),inputs=aggregate(depset),
    logs=logs,warnings=warn,overrides={k:depset[v] for k,v in scope['hdr'].items()})
print(r['module']['dependencies'],warn)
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
    folder=w/name
    items=list((folder/'deps').glob('*.json'))
    assert len(items)==1
    local=deps(items)
    for k,v in local.items():
        if '/matching/' in k:assert depset[scope['hdr'].get(k.split('/matching/')[1],k.split('/matching/')[1])]==v,k
    assert {Path(p).name for p in local}>={'client.c','consumer.inc','evaluate.inc','pose.inc','cg_cod1_face_resource40.inc',
        'cg_cod1_recyclable_resource40.inc','cg_cod1_source_pose.inc','cod1_actor_source_pose14.h','cod1_actor_generic_tree14.h',
        'source_pose_wire.h','cod1_actor_dobj_pose14.h','cod1_actor_prone_pose_apply14.h','cg_local.h','cg_cod1_shared_pose_rows.h'}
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
    values=[(73,52,50,1,0,3),(98,56,50,1,49,4),(98,56,50,1,49,5),(98,56,50,1,49,4),
            (73,52,50,1,0,3),(98,56,50,1,49,4),(98,60,48,2,0,4),(98,57,51,1,49,5),
            (98,64,52,2,49,5),(98,8,2,1,0,3),(98,9,1,2,0,4)]
    assert lines==[f'case {j} bones={a} reads={b} clips={cc} handles={d} fixed={f} poses={g}' for j,(a,b,cc,d,f,g) in enumerate(values)]
    data=read(w/(name+'-clips.json'))
    assert data['cases']==11 and data['reads']==[v[1] for v in values]
    assert data==read(w/'current-headers.json') and output==(w/'current-headers.txt').read_bytes()
    assert data['chain'][0]==data['chain'][4] and data['chain'][1]==data['chain'][3]
    assert len(data['resources'])==data['unique']
    prior=read(prev/'plain-clips.json')
    get('plain-clips.json')
    known={h:[n,sha] for group in prior['extra'] for h,pak,n,sha in group}
    assert all(known[h]==raw for h,raw in data['resources'].items() if h in known)
    assert len(known.keys() & data['resources'].keys())>=56
    result.update(binary=pin((folder/'test.exe').read_bytes()),output=pin(output),resources=aggregate(data))
    r['components'][name]=result
    print(name,len(local),counts,data['unique'],len(known.keys() & data['resources'].keys()))
for k in ('inputs','output','resources'):
    assert r['components']['plain'][k]==r['components']['asan'][k]
r['observed']=dict(cases_per_mode=11,reads=sum(v[1] for v in values),poses=sum(v[-1] for v in values),
    cold_source_fixed_reads=0,cold_source_selected_reads=1,fixed_leaves=49,face_leaves=47,
    controlled_model_handles=True,packet_controlled=True,live_release_permission=False,client_rendered=False)
write(w/'BUILD_INPUTS.json',r)
print(r['observed'])
