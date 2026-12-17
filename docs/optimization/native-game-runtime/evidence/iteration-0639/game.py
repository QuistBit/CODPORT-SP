"""E0641. Reuse only peers with matching headers, sources and response files."""
from pathlib import Path
import json,sys,hashlib,runpy,subprocess
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0639'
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
kit=json.loads(old(605,'BUILD_INPUTS.json'))
approved=json.loads(old(624,'BUILD_INPUTS.json'))
replay=json.loads(old(624,'REBUILT.json'))
assert approved['experiment']==replay['experiment']=='E0626' and approved['abi']==[86,61] and approved['protocol']==61
complete={}
cursor=approved['source']['after']
for n in range(625,639):
    parent=json.loads(old(n,'BUILD_INPUTS.json'))
    assert parent['source']['before']==cursor
    complete.update(parent['source']['changes'])
    cursor=parent['source']['after']
assert source['before']==cursor
complete.update(source['changes'])
assert source['after']['sha256']=='ebec2415365a3e224aa6ea88522b897905115fde768bdde523783df03b4564d6'
assert read(base/'REBUILT.json')==replay
changed=set(complete)
assert changed and all(k.startswith(('src/game/gsc_host/','src/game/cod1_gsc/')) or k in ('src/game/state9_result.h','src/game/g_cod1_contact_world.inc','src/game/g_cod1_contact_world.h','src/game/g_cod1_contact_damage.inc') for k in changed)
for k,h in approved['artifacts'].items():
    assert replay['artifacts'][k]==h
    assert seal(base/'rebuilt/bin'/k)==replay['artifacts'][k]
for k in ('tools/windows-x86.json','tools/windows-headers.json'):
    assert seal(s/k)==kit['inputs'][k]==seal(base/'candidate-src'/k)
assert seal(s/'src/game/game.def')==seal(base/'candidate-src/src/game/game.def')
assert norm(s/'src/game/game.def')==seal(base/'paired-replay/src/game/game.def')
tools=read(s/'tools/windows-x86.json')
recipe=tools['game']
group=recipe['compile'][1]
assert not group.get('headers')
old_catalog=read(base/'game-inputs.json')
prior=replay['targets']['game']
assert aggregate(old_catalog)==prior['revision_aware_inputs']==approved['game']['revision_aware_inputs']
baseline=base/'candidate-src'
updated={k:seal(s/k)for k in old_catalog}
for k,h in old_catalog.items():
    assert seal(baseline/k)==h,k
    assert updated[k]==complete.get(k,h),k
assert aggregate({k:norm(baseline/k) for k in old_catalog})==prior['normalized']
headers=read(s/'tools/windows-headers.json')
bound={k.lower()for view in headers.values()for k in view}
affected={};individual={};files={};groups={}
for n,t in replay['targets'].items():
    expected={f.lower():v.get('headers') for v in tools[n]['compile'] for f in v['sources']}
    for p in (obj/n/'dependencies').glob('*.json'):
        key,hits=local(p,inputs)
        header=expected.pop(key)
        view={k.lower():v.lower()for k,v in headers.get(header,{}).items()}
        names={view.get(k,k) for k in hits}
        if names&changed:affected[n+'/'+p.name]=sorted(names&changed)
        if n=='game':
            individual[key]=names
            for k in hits:
                a=view.get(k,k)
                assert a in old_catalog
                if k not in bound and a not in files:assert seal(inputs/k)==norm(baseline/a),k
                files[a]=old_catalog[a]
    assert not expected,n
assert files==old_catalog
special=recipe['compile'][2]
assert special['headers']=='713A' and special['sources']==['src/game/g_spawn.c']
spawn=special['sources'][0]
view713={k.lower():v.lower()for k,v in headers['713A'].items()}
assert set(view713)=={'src/game/bg_cod1_ammo_registry.h'}
stage713=w/'header-713A'
remap={v:k for k,v in view713.items()}
assert all(v in individual[spawn] and k not in individual[spawn] and seal(s/v)!=seal(s/k)for k,v in view713.items())
assert individual[spawn]&changed=={'src/game/g_cod1_contact_world.inc','src/game/g_cod1_contact_world.h'}
# Single-translation-unit view. Reproduce the pinned include closure, not
# a byte from the final mutable shared inputs directory of the stock build.
closure=individual[spawn]|{k for k in changed if k.startswith('src/game/g_cod1_contact_')}
material={remap.get(k,k):k for k in closure}
assert len(material)==len(closure)
for dst,src in material.items():
    expected=complete.get(src,old_catalog.get(src))
    assert seal(s/src)==expected,src
    put(stage713/dst,(s/src).read_bytes())
assert {p.relative_to(stage713).as_posix().lower()for p in stage713.rglob('*')if p.is_file()}==set(material)

sources=[k for k in group['sources']if individual[k.lower()]&changed]
ordinary=sources
sources=ordinary+[spawn]
assert set(affected)=={'game/'+Path(k).name+'.json'for k in sources}
assert [Path(k).name for k in sources]==["gsc_fixture.c","gsc_session.c","g_cod1_entity_host.c","g_cod1_gsc_test.c","g_spawn.c"]
objects={Path(k).stem+'.obj':k for k in recipe['objects']}
assert len(objects)==len(recipe['objects'])==60
rebuilt={Path(k).stem+'.obj' for k in sources}
reused={k:seal(obj/'game'/k) for k in objects if k not in rebuilt}
assert len(reused)+len(rebuilt)==60
# The previous publication pins the same 55 unmodified objects, including after a reboot.
prior_reuse=json.loads(old(638,'GAME.json'))['reused']
assert aggregate(reused)==prior_reuse and len(reused)==55
def compiler(top,group=group):
    return [('/I'+str(top/k[2:]) if k.startswith('/I') else k)for k in group['flags']]+['/MP2','/sourceDependencies']
rsp(obj/'game/compile-1.rsp',compiler(inputs)+[str(obj/'game/dependencies')]+[str(inputs/k)for k in group['sources']])
compile_args=compiler(s)+[str(deps)]+[str(s/k)for k in ordinary]
rsp(obj/'game/compile-2.rsp',compiler(inputs,special)+[str(obj/'game/dependencies'),str(inputs/spawn)])
args713=compiler(stage713,special)+[str(deps),str(stage713/spawn)]
def linker(top,update):
    args=[]
    for f in recipe['link']:
        if f=='@objects':
            args.extend(str((directory if update and k in rebuilt else obj/'game')/k) for k in objects)
        elif f.startswith('/DEF:'):args.append('/DEF:'+str(top/f[5:]))
        else:args.append(f)
    return args+['/OUT:'+str(exe if update else base/'rebuilt/bin'/exe.name)]
rsp(obj/'game/link.rsp',linker(base/'paired-replay',False))
flags=linker(s,True)
builder=ev/'iteration-0101/build_proposal_game.py'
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
seen=set()
consumers={}
for p in deps.glob('*.json'):
    if p.name.lower()=='g_spawn.c.json':
        key,hits=local(p,stage713)
        assert key==spawn and hits==set(material),(hits-set(material),set(material)-hits)
        names={material[k]for k in hits}
        for k in hits:assert seal(stage713/k)==seal(s/material[k])
    else:key,names=local(p,s)
    assert key in sources and key not in seen
    # The field host is a new consumer of an existing GAME header.
    extra={'src/game/bg_cod1_surface14.h'} if key=='src/game/gsc_host/g_cod1_entity_host.c' else set()
    for header in extra:
        assert header not in individual[key] and header in names and header not in changed
        assert seal(s/header)==old_catalog[header]=={'bytes':546,'sha256':'252a4e0e972081220465ce8fb59dacdd42161addcef6e640907973e48373f82e'}
    assert individual[key]<=names and names-individual[key]-extra<=changed,(key,individual[key]-names,names-individual[key]-extra-changed)
    seen.add(key)
    consumers[key]=sorted(names&changed)
    for k in names:
        h=seal(s/k)
        assert h==complete.get(k,old_catalog.get(k)),k
        updated[k]=h
assert set(sources)==seen and set.union(*(set(v)for v in consumers.values()))==changed
assert set(updated)==set(old_catalog)|changed
assert {k:seal(obj/'game'/k) for k in reused}==reused
raw=(directory/'compile.log').read_bytes()+(directory/'compile-713A.log').read_bytes()+(directory/'link.log').read_bytes()
assert not any(k in raw for k in (b'C4013',b'C4098',b'error C',b'error LNK',b'error D',b'warning LNK'))
def tags(data,filtered):
    import re,collections
    rows=[]
    for line in data.splitlines():
        m=re.search(rb'warning (C\d+):',line)
        if not m:continue
        if filtered and not any(k.encode() in line for k in [Path(x).name for x in sources]):continue
        rows.append(m.group(1).decode())
    return dict(collections.Counter(rows))
counts=tags(raw,False)
before=tags((obj/'game/compile-1.log').read_bytes(),True)
from collections import Counter
before=dict(Counter(before)+Counter(tags((obj/'game/compile-2.log').read_bytes(),False)))
print('GAME',len(updated),'warnings',before,counts)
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
record=dict(new_consumer={'src/game/gsc_host/g_cod1_entity_host.c':'src/game/bg_cod1_surface14.h'},experiment='E0641',base='E0626',source=source,compiled=sources,affected=affected,uses=consumers,
    artifacts={k:seal(exe.parent/k) for k in approved['artifacts']},tests=tests,abi=approved['abi'],protocol=approved['protocol'],
    base_rebuild=pin(old(624,'REBUILT.json')),base_warnings=prior['warnings'],compiled_warnings=counts,local_inputs=len(updated),
    revision_aware_inputs=aggregate(updated),normalized=aggregate({k:norm(s/k)for k in updated}),
    reused=aggregate(reused),linked_old_objects=len(reused),compile_and_link=pin(raw),
    responses={k:seal(directory/(k+'.rsp'))for k in ('compile','compile-713A','link')},
    rebuilt={k:seal(directory/k)for k in sorted(rebuilt)})
write(w/'GAME.json',record)
print('GAME OK',len(sources),len(reused),record['artifacts'][exe.name]['sha256'])
