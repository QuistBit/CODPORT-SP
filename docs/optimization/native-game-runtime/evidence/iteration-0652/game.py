"""E0654. Reuse only peers with matching headers, sources and response files."""
from pathlib import Path
import json,sys,hashlib,runpy,subprocess
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0652'
stage=w/'game-fields'
base=w.parent/'iteration-0624'
s=w/'candidate-src'
obj=base/'rebuilt/obj'
inputs=obj/'inputs'
directory=stage/'obj/game'
deps=directory/'dependencies'
exe=stage/'bin/qagamex86.dll'
verify=__name__=='verify'
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def old(n,f):
    p=ev/f'iteration-{n:04d}'/f
    b=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==read(p.parent/'MANIFEST.json')['files'][f],f
    return b
def put(p,b):
    if verify or (resume and p.exists()):assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
def write(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())

def lf(b):return b.replace(b'\r\n',b'\n')
def norm(p):return pin(lf(p.read_bytes()))
def rsp(p,a):
    assert p.read_text('utf-16').strip()==subprocess.list2cmdline(a),p
def local(p,tree):
    d=read(p)['Data']
    names=set()
    for path in [d['Source']]+d['Includes']:
        f=Path(path).resolve()
        if f.is_relative_to(tree):names.add(f.relative_to(tree).as_posix().lower())
        else:assert 'microsoft visual studio' in path.lower() or 'windows kits' in path.lower(),path
    return Path(d['Source']).relative_to(tree).as_posix().lower(),names

resume=__name__=='__main__' and sys.argv[1:]==['--resume-link']
if resume:
    # Preserve the three successful compilations and the link when only
    # warning attribution failed. The old reply cannot authorize any edit.
    recovery=w/'recovery/game'
    outputs=recovery/'outputs.json'
    assert seal(outputs)['sha256']=='87417194ddcdc4efb2d16de670fa6912cc3974787a338f02a907c5c00d3ef078'
    assert sum(h is not None for h in read(outputs).values())==61
    for k,h in read(outputs).items():
        if h is None:assert not (root/k).exists(),k
        else:assert seal(root/k)==h,k
    assert seal(exe)['sha256']=='515a1c5d77fc61cb87f730bff0528e24c6b1b4aa29b0715ea9e79892aebf13f7'
    print('preserved through LINK',sum(h is not None for h in read(outputs).values()))
source=read(w/'source.json')
parent=w.parent/'iteration-0646'
proof=json.loads(old(646,'BUILD_INPUTS.json'))
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0648'
assert old(646,'game.py').rstrip()==lf((parent/'game.py').read_bytes()).rstrip()
v=runpy.run_path(str(ev/'iteration-0646/game.py'),run_name='verify')
assert v['record']==proof['game']
assert v['record']['artifacts'][exe.name]['sha256']=='99e80956eecf4454babada0836bc2f8a1029b64c881b5031cf014f0f8271576c'
assert source['before']==proof['source']['after']
assert source['after']['sha256']=='6ab43da9a6dfb83623c702e60df03f231aac1ab1fb216df53b860e1c34693ee3'
assert source['revision_headers']==proof['source']['revision_headers']
changed=set(source['changes'])
assert changed==set(["src/game/g_cod1_player_lifetime.inc","src/game/gsc_host/g_cod1_map_controller_frame.inc","src/game/gsc_host/g_cod1_actor_observation.inc","src/game/gsc_host/g_cod1_actor_map_sight_pose.inc","src/game/gsc_host/g_cod1_actor_point_sight.inc","src/game/gsc_host/g_cod1_actor_spawn_sight.inc"])
prior_base=v['prior_base']
approved,kit,replay,prior,recipe=[v[k]for k in ('approved','kit','replay','prior','recipe')]
assert v['base']==base and v['obj']==obj
for k in ('tools/windows-x86.json','tools/windows-headers.json','src/game/game.def'):
    assert seal(s/k)==seal(v['s']/k)
assert seal(s/'src/game/game.def')==seal(base/'candidate-src/src/game/game.def')
updated=read(parent/'game-inputs.json')
assert aggregate(updated)==v['record']['revision_aware_inputs'] and changed<=set(updated)
for k,h in updated.items():
    expected=source['changes'].get(k,h)
    assert seal(s/k)==expected and (h!=expected)==(k in changed),k
    updated[k]=expected
# All sixty input sets are inherited under the same compiler invocations.
individual=dict(v['individual'])
for file in v['deps'].glob('*.json'):
    if file.name=='g_spawn.c.json':
        key,hits=local(file,v['stage713'])
        assert key==v['spawn'] and hits==set(v['material'])
        names={v['material'][k] for k in hits}
    else:
        assert file.name=='g_cod1_entity_host.c.json'
        key,names=local(file,v['s'])
    assert key in individual and individual[key]==names
assert len(individual)==60
client='src/game/g_client.c'
host='src/game/gsc_host/g_cod1_entity_host.c'
test='src/game/gsc_host/g_cod1_gsc_test.c'
sources=[client,host,test]
assert {k for k in individual if individual[k]&changed}==set(sources)
assert changed<=set.union(*(individual[k] for k in sources))
assert not changed&prior_base['bound']
affected={'game/'+Path(k).name+'.json':sorted(individual[k]&changed) for k in sources}
stage609=w/'header-609A'
group=recipe['compile'][0]
assert client in group['sources'] and group['headers']=='609A'
red={k.lower():v.lower()for k,v in read(s/'tools/windows-headers.json')['609A'].items()}
key,hits=local(obj/'game/dependencies/g_client.c.json',inputs)
material={k:red.get(k,k) for k in hits}
assert key==client and set(material.values())==individual[client]
assert len(hits&set(red))==5 and len(material)==len(individual[client])
for dst,src in material.items():
    assert seal(s/src)==updated[src],src
    put(stage609/dst,(s/src).read_bytes())
assert {p.relative_to(stage609).as_posix().lower()for p in stage609.rglob('*')if p.is_file()}==set(material)
objects=v['objects']
rebuilt={Path(k).stem+'.obj' for k in sources}
paths={Path(t).name:Path(t) for t in v['flags'] if t.endswith('.obj')}
prior_objects={**v['reused'],**v['record']['rebuilt']}
assert set(prior_objects)==set(objects)==set(paths)
assert {k:seal(p)for k,p in paths.items()}==prior_objects
reused={k:prior_objects[k]for k in objects if k not in rebuilt}
assert len(reused)==57
compiler=prior_base['compiler']
rsp(obj/'game/compile-0.rsp',compiler(inputs,group)+[str(obj/'game/dependencies')]+[str(inputs/k)for k in group['sources']])
args609=compiler(stage609,group)+[str(deps),str(stage609/client)]
argsHost=compiler(s)+[str(deps),str(s/host)]
argsTest=compiler(s)+[str(deps),str(s/test)]
def origin(k):return paths[k]
flags=[]
for f in recipe['link']:
    if f=='@objects':
        flags.extend(str(directory/k if k in rebuilt else origin(k))for k in objects)
    elif f.startswith('/DEF:'):flags.append('/DEF:'+str(s/f[5:]))
    else:flags.append(f)
flags.append('/OUT:'+str(exe))
previous=v['flags']
assert len(flags)==len(previous)
assert [n for n,(a,b) in enumerate(zip(flags,previous)) if a!=b]==[n for n,t in enumerate(previous)
 if t.startswith(('/DEF:','/OUT:')) or t in {str(origin(k)) for k in rebuilt}]
builder=v['builder']
assert seal(builder)==kit['inputs']['build_proposal_game.py']
steps={'client':args609,'host':argsHost,'test':argsTest,'link':flags}
if not verify and not resume:
    deps.mkdir(parents=True,exist_ok=True)
    exe.parent.mkdir(exist_ok=True)
    assert not any(deps.iterdir()) and not any(exe.parent.iterdir()) and list(directory.iterdir())==[deps]
    run=runpy.run_path(str(builder))['run']
    for label,arguments in steps.items():
        run('link.exe' if label=='link' else 'cl.exe',arguments,directory,label)
for label,arguments in steps.items():rsp(directory/(label+'.rsp'),arguments)
consumers={}
for dep in deps.glob('*.json'):
    if dep.name.lower()=='g_client.c.json':
        key,hits=local(dep,stage609)
        assert key==client and hits==set(material)
        names={material[k]for k in hits}
    else:key,names=local(dep,s)
    assert key in sources and names==individual[key]
    assert key not in consumers
    consumers[key]=sorted(names&changed)
assert set(consumers)==set(sources)
assert {k:seal(p)for k,p in paths.items()}==prior_objects
logs={k:(directory/(k+'.log')).read_bytes() for k in steps}
raw=b''.join(logs.values())
assert not any(k in raw for k in (b'C4013',b'C4098',b'error C',b'error LNK',b'error D',b'warning LNK'))
counts=prior_base['tags'](raw,False)
from collections import Counter
import re
def sites(data):
    return Counter((Path(a.decode()).name,code) for line in data.splitlines()
         for a,code in re.findall(rb'^(.+?)\([0-9]+\): warning (C\d+):',line))
baseline={'client':(obj/'game/compile-0.log',client),'host':(v['directory']/'compile.log',None),'test':(prior_base['directory']/'compile.log',test)}
expected=Counter()
for label,(path,name) in baseline.items():
    oldlog=path.read_bytes()
    if name:oldlog=b'\n'.join(x for x in oldlog.splitlines() if Path(name).name.encode() in x)
    expected.update(prior_base['tags'](oldlog,False))
    assert sites(oldlog)==sites(logs[label]),(label,sites(logs[label])-sites(oldlog),sites(oldlog)-sites(logs[label]))
print('GAME',len(updated),'warnings',dict(expected),counts,flush=True)
assert dict(expected)==counts and sum(sites(raw).values())==sum(counts.values())
assert not any(k in raw for k in (b'C4477',b'C4312',b'C4047'))
assert seal(exe)!=v['record']['artifacts'][exe.name]
for k,h in approved['artifacts'].items():
    if k!=exe.name:put(exe.parent/k,(base/'rebuilt/bin'/k).read_bytes())
for n in replay['targets']:
    if n=='game':continue
    checked=read(base/(n+'-inputs.json'))
    assert aggregate(checked)==replay['targets'][n]['revision_aware_inputs']
    for k,h in checked.items():assert seal(s/k)==h,k
    put(w/(n+'-inputs.json'),(base/(n+'-inputs.json')).read_bytes())
tests={}
for k,names,label in [('abi.exe',[exe.name],'GAME'),('pair.exe',[exe.name,'cgamex86.dll'],'PAIR')]:
    p=base/k
    assert seal(p)==replay['tests'][label]['driver']
    dst=w/('ABI_'+label+'.txt')
    if not verify:
        r=subprocess.run([p]+[exe.parent/name for name in names],capture_output=True,timeout=60,check=True)
        assert not r.stderr
        put(dst,r.stdout)
    assert lf(dst.read_bytes()).strip()==lf((base/dst.name).read_bytes()).strip()
    tests[label]=seal(dst)
write(w/'game-inputs.json',updated)
write(w/'reused.json',reused)
record=dict(new_consumer={},experiment='E0654',base='E0648',redirects=sorted(set(red)&set(material)),source=source,compiled=sources,affected=affected,uses=consumers,
    artifacts={k:seal(exe.parent/k) for k in approved['artifacts']},tests=tests,abi=approved['abi'],protocol=approved['protocol'],
    base_rebuild=pin(old(624,'REBUILT.json')),base_warnings=prior['warnings'],compiled_warnings=counts,local_inputs=len(updated),
    revision_aware_inputs=aggregate(updated),normalized=aggregate({k:norm(s/k)for k in updated}),
    reused=aggregate(reused),linked_old_objects=len(reused),compile_and_link=pin(raw),
    responses={k:seal(directory/(k+'.rsp'))for k in steps},
    rebuilt={k:seal(directory/k)for k in sorted(rebuilt)})
write(w/'GAME.json',record)
print('GAME OK',len(sources),len(reused),record['artifacts'][exe.name]['sha256'])
