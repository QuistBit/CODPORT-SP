"""E0644. Reuse only peers with matching headers, sources and response files."""
from pathlib import Path
import json,sys,hashlib,runpy,subprocess
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0642'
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
parent=w.parent/'iteration-0641'
proof=json.loads(old(641,'BUILD_INPUTS.json'))
assert proof==read(parent/'BUILD_INPUTS.json') and proof['experiment']=='E0643'
assert old(641,'game.py').rstrip()==lf((parent/'game.py').read_bytes()).rstrip()
v=runpy.run_path(str(ev/'iteration-0641/game.py'),run_name='verify')
assert v['record']==proof['game']
assert v['record']['artifacts'][exe.name]['sha256']=='73e201e8764abbf9d4ff157825d853cd9f4a42868cfc674a6ac7b249661bcd5d'
assert source['before']==proof['source']['after']
assert source['after']['sha256']=='659d200fb059aececf1b7aba1493dd85ee0e4ff1a7e1c7f756f82b81c8e81728'
assert source['revision_headers']==proof['source']['revision_headers']
changed=set(source['changes'])
assert changed=={'src/game/cod1_gsc/gsc_vm_actor_goal.inc'}|{'src/game/gsc_host/g_cod1_'+k+'.inc' for k in ('actor_goal','actor_scripted_controller','actor_placed_init','actor_map_ready','turret_host','map_controller_frame')}
prior_base=v['v']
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
# for each of the two E0643 translation units before deriving the new set.
individual=dict(v['individual'])
for file in v['deps'].glob('*.json'):
    if file.name=='g_spawn.c.json':
        key,hits=local(file,v['stage713'])
        names={v['material'][k] for k in hits}
    else:key,names=local(file,v['s'])
    assert key in individual and individual[key]<=names
    individual[key]=names
assert len(individual)==60
sources=[k for k in prior_base['group']['sources'] if individual[k]&changed]
host='src/game/gsc_host/g_cod1_entity_host.c'
assert sources==['src/game/cod1_gsc/gsc_fixture.c',host,'src/game/gsc_host/g_cod1_gsc_test.c']
assert {k for k in individual if individual[k]&changed}==set(sources)
assert changed<=set.union(*(individual[k] for k in sources))
assert not changed&prior_base['bound']
affected={'game/'+Path(k).name+'.json':sorted(individual[k]&changed) for k in sources}
objects=v['objects']
rebuilt={Path(k).stem+'.obj' for k in sources}
def origin(k):
    return v['directory']/k if k in v['rebuilt'] else v['origin'](k)
prior_objects={**v['reused'],**v['record']['rebuilt']}
assert set(prior_objects)==set(objects)
reused={k:seal(origin(k)) for k in objects if k not in rebuilt}
assert len(reused)==57 and v['rebuilt']-rebuilt=={'g_spawn.obj'}
assert all(reused[k]==prior_objects[k] for k in reused)
compile_args=prior_base['compiler'](s)+[str(deps)]+[str(s/k)for k in sources]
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
if not verify and '--continue-after-link' in sys.argv[1:]:
    # The first pass finished LINK before the one-TU log check failed.
    checkpoint=w/'recovery/game'
    saved=read(checkpoint/'result.json')
    assert saved['status']=='failed' and saved['exit_code']==1
    for side in ('inputs','outputs'):
        loc=checkpoint/(side+'.json')
        assert seal(loc)['sha256']==saved[side]['sha256']
        for k,h in read(loc).items():
            if h is None:continue
            live=Path(k).resolve()
            if live==(w/'game.py'):
                live=w/'recovery/versions'/h['sha256']
            assert seal(live)==h,k
    assert b'game: link' in (checkpoint/'stdout-stderr.log').read_bytes()
    assert seal(exe)['sha256']=='3146158fabd7ce743a27e1219b029d900cdd719deecf0e62fdc046e037617e35'
    print('LINK receipt validated',flush=True)
elif not verify:
    deps.mkdir(parents=True,exist_ok=True)
    exe.parent.mkdir(exist_ok=True)
    assert not any(deps.iterdir()) and not any(exe.parent.iterdir()) and list(directory.iterdir())==[deps]
    run=runpy.run_path(str(builder))['run']
    run("cl.exe",compile_args,directory,'compile')
    run("link.exe",flags,directory,'link')
rsp(directory/'compile.rsp',compile_args)
rsp(directory/'link.rsp',flags)
consumers={}
for dep in deps.glob('*.json'):
    key,names=local(dep,s)
    assert key in sources and names==individual[key] and key not in consumers
    consumers[key]=sorted(names&changed)
assert set(consumers)==set(sources)
assert {k:seal(origin(k)) for k in reused}==reused
raw=(directory/'compile.log').read_bytes()+(directory/'link.log').read_bytes()
assert not any(k in raw for k in (b'C4013',b'C4098',b'error C',b'error LNK',b'error D',b'warning LNK'))
counts=prior_base['tags'](raw,False)
before={}
from collections import Counter
for k in sources:
    name=Path(k).name.encode()
    previous_log=((v['directory'] if k==host else prior_base['directory'])/'compile.log').read_bytes()
    # E0643 compiled only the host in this batch. MSVC omits the
    # per-unit suffix when there is a single source, even with /MP2.
    if k==host:
        assert v['compile_args'][-1]==str(v['s']/host)
        assert [x for x in v['compile_args'] if x.endswith('.c')]==[str(v['s']/host)]
        selected=previous_log
    else:selected=b'\n'.join(x for x in previous_log.splitlines() if name in x)
    warnings=prior_base['tags'](selected,False)
    current=b'\n'.join(x for x in raw.splitlines() if name in x)
    assert warnings==prior_base['tags'](current,False),(k,warnings)
    def sites(data):
        import re
        return Counter((Path(a.decode()).name,code) for line in data.splitlines()
             for a,code in re.findall(rb'^(.+?)\([0-9]+\): warning (C\d+):',line))
    assert sites(selected)==sites(current) and sum(sites(current).values())==sum(warnings.values())
    before=dict(Counter(before)+Counter(warnings))
print('GAME',len(updated),'warnings',before,counts,flush=True)
assert before==counts and not any(k in raw for k in (b'C4477',b'C4312',b'C4047'))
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
record=dict(new_consumer={},experiment='E0644',base='E0643',source=source,compiled=sources,affected=affected,uses=consumers,
    artifacts={k:seal(exe.parent/k) for k in approved['artifacts']},tests=tests,abi=approved['abi'],protocol=approved['protocol'],
    base_rebuild=pin(old(624,'REBUILT.json')),base_warnings=prior['warnings'],compiled_warnings=counts,local_inputs=len(updated),
    revision_aware_inputs=aggregate(updated),normalized=aggregate({k:norm(s/k)for k in updated}),
    reused=aggregate(reused),linked_old_objects=len(reused),compile_and_link=pin(raw),
    responses={k:seal(directory/(k+'.rsp'))for k in ('compile','link')},
    rebuilt={k:seal(directory/k)for k in sorted(rebuilt)})
write(w/'GAME.json',record)
print('GAME OK',len(sources),len(reused),record['artifacts'][exe.name]['sha256'])
