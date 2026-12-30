"""E0660. Verify the three GAME consumers on each side, sharing unchanged objects."""
from pathlib import Path
import json,sys,hashlib,runpy,subprocess
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).parent
work=root/'build/native-game-runtime/iteration-0658'
if __name__=='__main__':which=sys.argv[1]
assert which in ('baseline','candidate')
control=which=='baseline'
w=work/which
stage=w/'game-fields'
base=work.parent/'iteration-0624'
s=w/'profile-src'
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
    if verify or p.exists():assert p.read_bytes()==b,p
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

source=read(w/'profile-source.json')
parent=work.parent/'iteration-0656'
for name in ('game.py','GAME.json','profile-source.json','PROFILE_DELTA.json'):
    assert old(656,name).rstrip()==lf((parent/name).read_bytes()).rstrip(),name
v=runpy.run_path(str(ev/'iteration-0656/game.py'),run_name='verify')
g=v['g']
assert v['record']==read(parent/'GAME.json') and v['record']['experiment']=='E0658'
assert v['record']['artifacts'][exe.name]['sha256']=='ea4a90729cb6e6750c1a9332e34b566993741295a54e07df8a3ac3e05011c18e'
assert source['before']==v['source']['after']
assert source['after']['sha256']==('7d0147ce7e2e3d82a6985e30930aa7138eae6034c14489edf645600e80ff2d4b' if control else 'db515a333edac81d0e5e38e1c61f0f618022e00691c680c988548a61f74afa7f')
assert source['revision_headers']==v['source']['revision_headers']
plan=read(work/'PLAN.json')
detail=read(work/'CLOSURE.json')
assert source['side']==which and source['changes']==plan['branches'][which]['files']
assert source['after']==plan['branches'][which]['predicted_source']
assert source['game']==plan['branches'][which]['predicted_game_inputs']
assert len(source['changes'])==8 and source['reverse']==8
assert aggregate({p.relative_to(s).as_posix():seal(p) for p in (s/'src').rglob('*') if p.is_file()})==source['after']
new,=source['new']
oldkey,=source['redirected']
assert seal(s/oldkey)==source['prior_untouched']
prior_base=g['prior_base']
approved,kit,replay,prior,recipe=[g[k]for k in ('approved','kit','replay','prior','recipe')]
assert g['base']==base and g['obj']==obj
for k in ('tools/windows-x86.json','tools/windows-headers.json','src/game/game.def'):
    assert seal(s/k)==seal(g['s']/k)
assert seal(s/'src/game/game.def')==seal(base/'candidate-src/src/game/game.def')

updated=read(parent/'game-inputs.json')
assert aggregate(updated)==v['record']['revision_aware_inputs']
assert oldkey in updated and new not in updated
prior_inputs=dict(updated)
del updated[oldkey]
updated.update(source['changes'])
assert len(updated)==1117 and aggregate(updated)==source['game']
assert all(seal(s/k)==h for k,h in updated.items())
changed={k for k,h in updated.items() if prior_inputs.get(k)!=h}
assert changed==set(source['changes'])
individual={k:set(vv) for k,vv in v['individual'].items()}
assert len(individual)==60
host,test,main=g['host'],g['test'],'src/game/g_main.c'
full=[host,test,main]
assert {k for k in individual if individual[k]&set(plan['before'])}==set(full)
assert [k for k in individual if oldkey in individual[k]]==[host]
individual[host].remove(oldkey)
individual[host].add(new)
assert set.union(*individual.values())==set(updated)
assert {k:sorted(individual[k]) for k in full}==plan['expected_game']
assert {k for k in individual if individual[k]&changed}==set(full)
assert all(not changed&set(x) for x in read(s/'tools/windows-headers.json').values())
assert {k for k in individual if individual[k]&set(plan['pair_delta'])}=={host}
sources=full if control else [host]
effective=changed if control else set(plan['pair_delta'])
affected={'game/'+Path(k).name+'.json':sorted(individual[k]&effective) for k in sources}
group=recipe['compile'][1]
assert not group.get('headers') and set(full)<=set(group['sources'])
objects=g['objects']
rebuilt={Path(k).stem+'.obj' for k in sources}
paths={Path(t).name:Path(t) for t in v['flags'] if t.endswith('.obj')}
prior_objects={**v['reused'],**v['record']['rebuilt']}
assert set(prior_objects)==set(objects)==set(paths)
assert {k:seal(p)for k,p in paths.items()}==prior_objects
compiler=prior_base['compiler']
b=work/'baseline'
bd=b/'game-fields/obj/game'
bt=b/'profile-src'
if not control:
    first=read(b/'GAME.json')
    assert first['side']=='baseline' and first['exports']==['dllEntry','vmMain']
    assert first['abi']==[86,61] and set(first['rebuilt'])=={Path(k).stem+'.obj'for k in full}
    assert read(b/'profile-source.json')==first['source']
    assert seal(b/'game-fields/bin'/exe.name)==first['artifacts'][exe.name]
    before=read(b/'game-inputs.json')
    assert aggregate(before)==first['revision_aware_inputs'] and set(before)==set(updated)
    assert {k for k in updated if before[k]!=updated[k]}==effective
    for label,k in [('test',test),('main',main)]:
        key=Path(k).stem+'.obj'
        assert all(updated[f]==before[f]==seal(bt/f) for f in individual[k])
        args=compiler(bt)+[str(bd/'dependencies'),str(bt/k)]
        assert [x.replace(str(bt),str(s)) for x in compiler(bt)]==compiler(s)
        rsp(bd/(label+'.rsp'),args)
        assert seal(bd/(label+'.rsp'))==first['responses'][label]
        paths[key]=bd/key
        prior_objects[key]=first['rebuilt'][key]
    assert {k:seal(p) for k,p in paths.items()}==prior_objects
reused={k:prior_objects[k]for k in objects if k not in rebuilt}
assert len(reused)==(57 if control else 59)
argsHost=compiler(s)+[str(deps),str(s/host)]
argsTest=compiler(s)+[str(deps),str(s/test)]

argsMain=compiler(s)+[str(deps),str(s/main)]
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
assert [n for n,(a,x) in enumerate(zip(flags,previous)) if a!=x]==[n for n,t in enumerate(previous)
 if t.startswith(('/DEF:','/OUT:')) or (t.endswith('.obj') and Path(t).name in {Path(k).stem+'.obj' for k in full})]
builder=g['builder']
assert seal(builder)==kit['inputs']['build_proposal_game.py']
steps={'host':argsHost,'test':argsTest,'main':argsMain,'link':flags} if control else {'host':argsHost,'link':flags}
def execute(label,arguments):
    tool='link.exe' if label=='link' else 'cl.exe'
    out=exe if label=='link' else directory/(Path(arguments[-1]).stem+'.obj')
    pp=directory/(label+'.rsp')
    log=directory/(label+'.log')
    leaf=directory/(label+'.receipt.json')
    expected=[pp,log,out]
    if label!='link':expected.append(deps/(Path(arguments[-1]).name+'.json'))
    import shutil
    stamp=dict(tool=seal(Path(shutil.which(tool))),side=which,source=source['after'],arguments=aggregate(arguments),
               prior=aggregate(prior_objects),imports=aggregate(updated))
    if leaf.exists():
        r=read(leaf)
        assert r['inputs']==stamp and r['exit_code']==0 and r['outputs']=={f.name:seal(f)for f in expected}
        rsp(pp,arguments)
        print('reused',which,label,flush=True)
        return
    assert not any(f.exists() for f in expected)
    pp.write_bytes(b'\xff\xfe'+subprocess.list2cmdline(arguments).encode('utf-16-le'))
    print(which,label,tool,flush=True)
    with log.open('xb') as f:
        r=subprocess.run([tool,'@'+str(pp)],cwd=directory,stdout=f,stderr=subprocess.STDOUT)
    write(leaf,dict(inputs=stamp,exit_code=r.returncode,outputs={f.name:seal(f)for f in expected if f.is_file()}))
    if r.returncode:raise SystemExit(tool+' failed '+str(r.returncode))
if not verify:
    deps.mkdir(parents=True,exist_ok=True)
    exe.parent.mkdir(exist_ok=True)
    for label,arguments in steps.items():execute(label,arguments)
for label,arguments in steps.items():
    rsp(directory/(label+'.rsp'),arguments)
    checkpoint=read(directory/(label+'.receipt.json'))
    assert checkpoint['exit_code']==0 and checkpoint['inputs']['source']==source['after']
    assert checkpoint['inputs']['arguments']==aggregate(arguments)
    for filename,h in checkpoint['outputs'].items():
        p=exe if filename==exe.name else (deps if filename.endswith('.json') else directory)/filename
        assert seal(p)==h
consumers={}
after=runpy.run_path(str(here/'audio-a47/after.py'))
proof={}
for rootdir,fresh,expected in [(s,True,sources)]+([]if control else [(bt,False,[test,main])]):
    from_dir=deps if fresh else bd/'dependencies'
    depfiles=[from_dir/(Path(k).name+'.json') for k in expected]
    if fresh:assert sorted(depfiles)==sorted(deps.glob('*.json'))
    check={'expected_game':{k:plan['expected_game'][k] for k in expected}}
    after['check_dependencies'](rootdir,check,[read(p)['Data']for p in depfiles])
    for dep in depfiles:
        key,names=local(dep,rootdir)
        assert key in expected and names==individual[key]
        assert key not in consumers
        consumers[key]=sorted(names&effective)
        proof[key]=dict(owner=which if fresh else 'baseline',file=seal(dep),inputs=len(names))
assert set(consumers)==set(full)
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
baseline={k:(v['directory']/(k+'.log'),None) for k in steps if k!='link'}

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
for token in (b'[A27]',b'[A28S]',b'[A29]',b'[A30G]',b'[A34]',b'[A38S]',b'[A40]',b'[A42]',b'[A43]',b'[A46]'):
    assert token in binary,token
import struct
def exports(b):
    def u(p):return struct.unpack_from('<I',b,p)[0]
    def h(p):return struct.unpack_from('<H',b,p)[0]
    pe=u(0x3c)
    assert b[pe:pe+4]==b'PE\0\0' and h(pe+4)==0x14c and h(pe+24)==0x10b
    start=pe+24+h(pe+20)
    def off(v):
        q,=[p for p in range(start,start+h(pe+6)*40,40)if u(p+12)<=v<u(p+12)+u(p+16)]
        return v-u(q+12)+u(q+20)
    d=off(u(pe+24+96))
    n=u(d+24)
    assert n==u(d+20)==2
    table=off(u(d+32))
    return sorted(b[off(u(table+i*4)):].split(b'\0',1)[0].decode()for i in range(n))
symbols=exports(binary)
assert symbols==exports((base/'rebuilt/bin'/exe.name).read_bytes())==['dllEntry','vmMain']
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
    if not verify and not dst.exists():
        r=subprocess.run([p]+[exe.parent/name for name in names],capture_output=True,timeout=60,check=True)
        assert not r.stderr
        put(dst,r.stdout)
    assert lf(dst.read_bytes()).strip()==lf((base/dst.name).read_bytes()).strip()
    tests[label]=seal(dst)
write(w/'game-inputs.json',updated)
write(w/'reused.json',reused)
record=dict(new_consumer={},exports=symbols,experiment='E0660',side=which,closure=proof,base='E0658' if control else 'E0660 baseline',defines={},source=source,compiled=sources,affected=affected,uses=consumers,
    artifacts={k:seal(exe.parent/k) for k in approved['artifacts']},tests=tests,abi=approved['abi'],protocol=approved['protocol'],
    base_rebuild=pin(old(624,'REBUILT.json')),base_warnings=prior['warnings'],compiled_warnings=counts,local_inputs=len(updated),
    revision_aware_inputs=aggregate(updated),normalized=aggregate({k:norm(s/k)for k in updated}),
    reused=aggregate(reused),linked_old_objects=len(reused),compile_and_link=pin(raw),
    responses={k:seal(directory/(k+'.rsp'))for k in steps},
    rebuilt={k:seal(directory/k)for k in sorted(rebuilt)})
write(w/'GAME.json',record)
print('GAME OK',len(sources),len(reused),record['artifacts'][exe.name]['sha256'])
