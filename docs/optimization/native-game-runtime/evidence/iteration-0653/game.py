"""E0655. Reuse only peers with matching headers, sources and response files."""
from pathlib import Path
import json,sys,hashlib,runpy,subprocess
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0653'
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
parent=w.parent/'iteration-0652'
for name in ('game.py','finish.py','edits.json','POSE_GAME.json','pose-source.json','applied.json'):
    assert old(652,name).rstrip()==lf((parent/name).read_bytes()).rstrip()
v=runpy.run_path(str(ev/'iteration-0652/finish.py'),run_name='verify')
g=v['g']
assert v['record']==read(parent/'POSE_GAME.json') and v['record']['experiment']=='E0654'
assert v['record']['artifacts'][exe.name]['sha256']=='6c3a2ae784e20bf40a4f6e772e5fda69ff6c0c4c47ad95dc7a6dcd7bd350036b'
assert source['before']==v['source']['after']
assert source['after']['sha256']=='5f5e9d36c0cb30bb283c9de9f8e2622a20460da490eaeea0c6328c8082c7c024'
assert source['revision_headers']==v['source']['revision_headers']
changed=set(source['changes'])
assert len(changed)==7 and source['reverse']==7
prior_base=g['prior_base']
approved,kit,replay,prior,recipe=[g[k]for k in ('approved','kit','replay','prior','recipe')]
assert g['base']==base and g['obj']==obj
for k in ('tools/windows-x86.json','tools/windows-headers.json','src/game/game.def'):
    assert seal(s/k)==seal(g['s']/k)
assert seal(s/'src/game/game.def')==seal(base/'candidate-src/src/game/game.def')
updated=read(parent/'pose-inputs.json')
assert aggregate(updated)==v['record']['revision_aware_inputs'] and changed<=set(updated)
for k,h in updated.items():
    expected=source['changes'].get(k,h)
    assert seal(s/k)==expected and (h!=expected)==(k in changed),k
    updated[k]=expected
individual=dict(g['individual'])
assert len(individual)==60
main='src/game/g_main.c'
host=g['host']
test=g['test']
sources=[host,test,main]
assert {k for k in individual if individual[k]&changed}==set(sources)
assert changed<=set.union(*(individual[k]for k in sources))
assert not changed&prior_base['bound']
affected={'game/'+Path(k).name+'.json':sorted(individual[k]&changed) for k in sources}
group=recipe['compile'][1]
assert not group.get('headers') and set(sources)<=set(group['sources'])
objects=g['objects']
rebuilt={Path(k).stem+'.obj' for k in sources}
paths={Path(t).name:Path(t) for t in v['flags'] if t.endswith('.obj')}
prior_objects={**v['reused'],**v['record']['rebuilt']}
assert set(prior_objects)==set(objects)==set(paths)
assert {k:seal(p)for k,p in paths.items()}==prior_objects
reused={k:prior_objects[k]for k in objects if k not in rebuilt}
assert len(reused)==57
compiler=prior_base['compiler']
argsHost=compiler(s)+[str(deps),str(s/host)]
argsTest=argsHost[:-4]+['/DCODPORT_A06=1','/sourceDependencies',str(deps),str(s/test)]
argsMain=compiler(s)+[str(deps),str(s/main)]
assert argsTest[:-4]+['/MP2']+argsTest[-3:]==compiler(s)+[str(deps),str(s/test)]
assert all(x in group['sources']for x in sources) and group==prior_base['group']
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
builder=g['builder']
assert seal(builder)==kit['inputs']['build_proposal_game.py']
steps={'host':argsHost,'test':argsTest,'main':argsMain,'link':flags}
if not verify:
    deps.mkdir(parents=True,exist_ok=True)
    exe.parent.mkdir(exist_ok=True)
    assert not any(deps.iterdir()) and not any(exe.parent.iterdir()) and list(directory.iterdir())==[deps]
    run=runpy.run_path(str(builder))['run']
    for label,arguments in steps.items():
        run('link.exe' if label=='link' else 'cl.exe',arguments,directory,label)
for label,arguments in steps.items():rsp(directory/(label+'.rsp'),arguments)
consumers={}
for dep in deps.glob('*.json'):
    key,names=local(dep,s)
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
baseline={'main':(obj/'game/compile-1.log',main),'host':(v['directory']/'host.log',None),'test':(g['directory']/'test.log',None)}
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
binary=exe.read_bytes()
for token in (b'g_ai\0',b'[E0655 entity]',b'[E0655 rank]',b'[E0655 motion]',b'[M31 shadow]',b'[M33 visit]',b'[A06'):
    assert token in binary,token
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
record=dict(new_consumer={},experiment='E0655',base='E0654',defines={test:['CODPORT_A06=1']},source=source,compiled=sources,affected=affected,uses=consumers,
    artifacts={k:seal(exe.parent/k) for k in approved['artifacts']},tests=tests,abi=approved['abi'],protocol=approved['protocol'],
    base_rebuild=pin(old(624,'REBUILT.json')),base_warnings=prior['warnings'],compiled_warnings=counts,local_inputs=len(updated),
    revision_aware_inputs=aggregate(updated),normalized=aggregate({k:norm(s/k)for k in updated}),
    reused=aggregate(reused),linked_old_objects=len(reused),compile_and_link=pin(raw),
    responses={k:seal(directory/(k+'.rsp'))for k in steps},
    rebuilt={k:seal(directory/k)for k in sorted(rebuilt)})
write(w/'GAME.json',record)
print('GAME OK',len(sources),len(reused),record['artifacts'][exe.name]['sha256'])
