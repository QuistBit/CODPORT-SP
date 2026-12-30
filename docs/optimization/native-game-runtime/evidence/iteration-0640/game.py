"""E0642. Reuse only peers with matching headers, sources and response files."""
from pathlib import Path
import json,sys,hashlib,runpy,subprocess
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0640'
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
parent=w.parent/'iteration-0639'
proof=json.loads(old(639,'BUILD_INPUTS.json'))
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0641'
assert old(639,'game.py').rstrip()==lf((parent/'game.py').read_bytes()).rstrip()
v=runpy.run_path(str(ev/'iteration-0639/game.py'),run_name='verify')
assert v['record']==proof['game']
assert v['record']['artifacts'][exe.name]['sha256']=='ed8de7cbc238779bcfd4f408c0e72e885082440a4d7647392109b563772d4b15'
assert source['before']==proof['observed_source']['after']
assert source['after']['sha256']=='2076859be442c86570d58de9a480864de18adf0a00ab87c4bf1ea2b55c69d934'
assert source['revision_headers']==proof['source']['revision_headers']
changed=set(source['changes'])
assert changed=={'src/game/gsc_host/g_cod1_actor_'+k+'.inc' for k in ('animation_motion','goal','map_select')}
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
sources=[k for k in v['group']['sources'] if individual[k]&changed]
host='src/game/gsc_host/g_cod1_entity_host.c'
assert sources==[host] and {k for k in individual if individual[k]&changed}=={host}
assert changed<=individual[host] and all(not(k in v['headers']) for k in changed)
affected={'game/'+Path(host).name+'.json':sorted(changed)}
objects=v['objects']
rebuilt={Path(host).stem+'.obj'}
def origin(k):
    return (v['directory'] if k in v['rebuilt'] else obj/'game')/k
prior_objects={**v['reused'],**v['record']['rebuilt']}
assert set(prior_objects)==set(objects)
reused={k:seal(origin(k)) for k in objects if k not in rebuilt}
assert len(reused)==59 and len(v['rebuilt']-rebuilt)==4
assert all(reused[k]==prior_objects[k] for k in reused)
compile_args=v['compiler'](s)+[str(deps),str(s/host)]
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
 if t.startswith(('/DEF:','/OUT:')) or t==str(origin(next(iter(rebuilt))))]
builder=v['builder']
assert seal(builder)==kit['inputs']['build_proposal_game.py']
if not verify:
    deps.mkdir(parents=True,exist_ok=True)
    exe.parent.mkdir(exist_ok=True)
    assert not any(deps.iterdir()) and not any(exe.parent.iterdir()) and list(directory.iterdir())==[deps]
    run=runpy.run_path(str(builder))['run']
    run("cl.exe",compile_args,directory,'compile')
    run("link.exe",flags,directory,'link')
rsp(directory/'compile.rsp',compile_args)
rsp(directory/'link.rsp',flags)
dependency,=deps.glob('*.json')
key,names=local(dependency,s)
assert key==host and names==individual[key]
consumers={key:sorted(names&changed)}
assert {k:seal(origin(k)) for k in reused}==reused
raw=(directory/'compile.log').read_bytes()+(directory/'link.log').read_bytes()
assert not any(k in raw for k in (b'C4013',b'C4098',b'error C',b'error LNK',b'error D',b'warning LNK'))
counts=v['tags'](raw,False)
previous_log=(v['directory']/'compile.log').read_bytes()
before=v['tags'](b'\n'.join(x for x in previous_log.splitlines() if b'g_cod1_entity_host.c' in x),False)
print('GAME',len(updated),'warnings',before,counts,flush=True)
assert before==counts and sum(counts.values())==2077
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
record=dict(new_consumer={'src/game/gsc_host/g_cod1_entity_host.c':'src/game/bg_cod1_surface14.h'},experiment='E0642',base='E0641',source=source,compiled=sources,affected=affected,uses=consumers,
    artifacts={k:seal(exe.parent/k) for k in approved['artifacts']},tests=tests,abi=approved['abi'],protocol=approved['protocol'],
    base_rebuild=pin(old(624,'REBUILT.json')),base_warnings=prior['warnings'],compiled_warnings=counts,local_inputs=len(updated),
    revision_aware_inputs=aggregate(updated),normalized=aggregate({k:norm(s/k)for k in updated}),
    reused=aggregate(reused),linked_old_objects=len(reused),compile_and_link=pin(raw),
    responses={k:seal(directory/(k+'.rsp'))for k in ('compile','link')},
    rebuilt={k:seal(directory/k)for k in sorted(rebuilt)})
write(w/'GAME.json',record)
print('GAME OK',len(sources),len(reused),record['artifacts'][exe.name]['sha256'])
