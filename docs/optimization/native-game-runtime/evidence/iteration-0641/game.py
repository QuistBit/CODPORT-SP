"""E0643. Reuse only peers with matching headers, sources and response files."""
from pathlib import Path
import json,sys,hashlib,runpy,subprocess
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0641'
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
    if verify:assert p.read_bytes()==b,p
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

source=read(w/'source.json')
parent=w.parent/'iteration-0638'
proof=json.loads(old(638,'BUILD_INPUTS.json'))
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0640'
assert old(638,'game.py').rstrip()==lf((parent/'game.py').read_bytes()).rstrip()
v=runpy.run_path(str(ev/'iteration-0638/game.py'),run_name='verify')
assert v['record']==proof['game']
assert v['record']['artifacts'][exe.name]['sha256']=='9bd729ac10e16e96c7d37d87a73a22f46133bbdda743df2d13b6683642300c68'
assert source['before']==proof['source']['after']
assert source['after']['sha256']=='72fe19f83f7ba8075ebb60cab0f7d898b52639781bb6de0883166bc3bea2cd7a'
assert source['revision_headers']==proof['source']['revision_headers']
changed=set(source['changes'])
added='src/game/g_cod1_node_path_goal.h'
registry='src/game/g_cod1_node_registry.inc'
assert changed=={added,registry}|{'src/game/gsc_host/'+k+'.inc' for k in ('g_cod1_actor_scripted_controller','g_cod1_actor_map_select','g_cod1_actor_map_update','foley_state9_tail')}
approved,kit,replay,prior,recipe=[v[k]for k in ('approved','kit','replay','prior','recipe')]
assert v['base']==base and v['obj']==obj
for k in ('tools/windows-x86.json','tools/windows-headers.json','src/game/game.def'):
    assert seal(s/k)==seal(v['s']/k)
assert seal(s/'src/game/game.def')==seal(base/'candidate-src/src/game/game.def')
updated=read(parent/'game-inputs.json')
assert aggregate(updated)==v['record']['revision_aware_inputs'] and changed-{added}<=set(updated) and added not in updated
for k,h in updated.items():
    expected=source['changes'].get(k,h)
    assert seal(s/k)==expected and (h!=expected)==(k in changed),k
    updated[k]=expected
updated[added]=seal(s/added)
assert updated[added]==source["changes"][added]
# Check all prior units, including the 713A header view. Verify include closure
# for each of the five recently rebuilt GAME units, then the affected unit.
individual=dict(v['individual'])
for file in v['deps'].glob('*.json'):
    if file.name=='g_spawn.c.json':
        key,hits=local(file,v['stage713'])
        names={v['material'][k] for k in hits}
    else:key,names=local(file,v['s'])
    assert key in individual and individual[key]<=names
    individual[key]=names
assert len(individual)==60
spawn=v['spawn']
host='src/game/gsc_host/g_cod1_entity_host.c'
sources=[k for k in v['group']['sources'] if individual[k]&changed]+[spawn]
assert sources==[host,spawn] and {k for k in individual if individual[k]&changed}==set(sources)
assert individual[spawn]&changed=={registry} and individual[host]&changed==changed-{added,registry}
assert all(k not in v['bound'] for k in changed)
affected={'game/'+Path(k).name+'.json':sorted(individual[k]&changed) for k in sources}
stage713=w/'header-713A'
material=dict(v['material'])
material[added]=added
assert set(material.values())==individual[spawn]|{added}
for dst,src in material.items():
    assert seal(s/src)==updated[src],src
    put(stage713/dst,(s/src).read_bytes())
assert {p.relative_to(stage713).as_posix().lower()for p in stage713.rglob('*')if p.is_file()}==set(material)
objects=v['objects']
rebuilt={Path(k).stem+'.obj' for k in sources}
def origin(k):
    return (v['directory'] if k in v['rebuilt'] else obj/'game')/k
prior_objects={**v['reused'],**v['record']['rebuilt']}
assert set(prior_objects)==set(objects)
reused={k:seal(origin(k)) for k in objects if k not in rebuilt}
assert len(reused)==58 and len(v['rebuilt']-rebuilt)==3
assert all(reused[k]==prior_objects[k] for k in reused)
compile_args=v['compiler'](s)+[str(deps),str(s/host)]
args713=v['compiler'](stage713,v['special'])+[str(deps),str(stage713/spawn)]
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
if not verify:
    deps.mkdir(parents=True,exist_ok=True)
    exe.parent.mkdir(exist_ok=True)
    assert not any(deps.iterdir()) and not any(exe.parent.iterdir()) and list(directory.iterdir())==[deps]
    run=runpy.run_path(str(builder))['run']
    run("cl.exe",compile_args,directory,'compile')
    run("cl.exe",args713,directory,"compile-713A")
    run("link.exe",flags,directory,'link')
rsp(directory/'compile.rsp',compile_args)
rsp(directory/'compile-713A.rsp',args713)
rsp(directory/'link.rsp',flags)
consumers={}
for dep in deps.glob('*.json'):
    if dep.name.lower()=='g_spawn.c.json':
        key,hits=local(dep,stage713)
        assert key==spawn and hits==set(material)
        names={material[k] for k in hits}
    else:key,names=local(dep,s)
    assert key in sources and names==individual[key]|{added}
    assert key not in consumers
    consumers[key]=sorted(names&changed)
assert set(consumers)==set(sources)
assert {k:seal(origin(k)) for k in reused}==reused
raw=(directory/'compile.log').read_bytes()+(directory/'compile-713A.log').read_bytes()+(directory/'link.log').read_bytes()
assert not any(k in raw for k in (b'C4013',b'C4098',b'error C',b'error LNK',b'error D',b'warning LNK'))
counts=v['tags'](raw,False)
previous_log=(v['directory']/'compile.log').read_bytes()
before=v['tags'](b'\n'.join(x for x in previous_log.splitlines() if b'g_cod1_entity_host.c' in x),False)
from collections import Counter
before=dict(Counter(before)+Counter(v['tags']((v['directory']/'compile-713A.log').read_bytes(),False)))
print('GAME',len(updated),'warnings',before,counts,flush=True)
assert before==counts
assert seal(exe)!=approved['artifacts'][exe.name]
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
record=dict(new_consumer={k:added for k in sources},experiment='E0643',base='E0640',source=source,compiled=sources,affected=affected,uses=consumers,
    artifacts={k:seal(exe.parent/k) for k in approved['artifacts']},tests=tests,abi=approved['abi'],protocol=approved['protocol'],
    base_rebuild=pin(old(624,'REBUILT.json')),base_warnings=prior['warnings'],compiled_warnings=counts,local_inputs=len(updated),
    revision_aware_inputs=aggregate(updated),normalized=aggregate({k:norm(s/k)for k in updated}),
    reused=aggregate(reused),linked_old_objects=len(reused),compile_and_link=pin(raw),
    responses={k:seal(directory/(k+'.rsp'))for k in ('compile','compile-713A','link')},
    rebuilt={k:seal(directory/k)for k in sorted(rebuilt)})
write(w/'GAME.json',record)
print('GAME OK',len(sources),len(reused),record['artifacts'][exe.name]['sha256'])
