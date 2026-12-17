"""E0658. Three consumers of the timing receipts, including the GAME word recorder. Other 57 objects proven against E0657."""
from pathlib import Path
import json,sys,hashlib,runpy,subprocess
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0656'
stage=w/'game-fields'
base=w.parent/'iteration-0624'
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

source=read(w/'profile-source.json')
parent=w.parent/'iteration-0655'
for name in ('game.py','GAME.json','source.json','DELTA.json'):
    assert old(655,name).rstrip()==lf((parent/name).read_bytes()).rstrip()
v=runpy.run_path(str(ev/'iteration-0655/game.py'),run_name='verify')
g=v['g']
assert v['record']==read(parent/'GAME.json') and v['record']['experiment']=='E0657'
assert v['record']['artifacts'][exe.name]['sha256']=='b1a33e784ac408b3c2f716018f23bc3f89a9494eb6a173f0b30a7c1c7a0f4120'
assert source['before']==v['source']['after']
assert source['after']['sha256']=='46d6a95be57a1209e1898a9e610e5efcdd3e3b368b9679ed98ae3d45555c70b7'
assert source['revision_headers']==v['source']['revision_headers']
changed=set(source['changes'])
assert len(changed)==5 and source['reverse']==5
prior_base=g['prior_base']
approved,kit,replay,prior,recipe=[g[k]for k in ('approved','kit','replay','prior','recipe')]
assert g['base']==base and g['obj']==obj
for k in ('tools/windows-x86.json','tools/windows-headers.json','src/game/game.def'):
    assert seal(s/k)==seal(g['s']/k)
assert seal(s/'src/game/game.def')==seal(base/'candidate-src/src/game/game.def')
updated=read(parent/'game-inputs.json')
assert aggregate(updated)==v['record']['revision_aware_inputs'] and changed<=set(updated)
for k,h in updated.items():
    expected=source['changes'].get(k,h)
    assert seal(s/k)==expected and (h!=expected)==(k in changed),k
    updated[k]=expected
individual=dict(v['individual'])
assert len(individual)==60
main='src/game/g_main.c'
host=g['host']
test=g['test']
folder='src/game/gsc_host/'
sources=[host,test,main]
assert {k for k in individual if individual[k]&changed}==set(sources)
assert changed<=set.union(*(individual[k]for k in sources))
headers=read(s/'tools/windows-headers.json')
aliases={name:changed&{k.lower()for k in values}for name,values in headers.items()}
assert not any(aliases.values())
assert all(not aliases.get(c.get('headers'))for c in recipe['compile'])
predicted={Path(host).name:sorted([host,folder+'g_cod1_anim_profile31.inc',folder+'g_cod1_phase_profile46.h']),Path(test).name:[folder+'g_cod1_frame_profile35.h'],Path(main).name:sorted([main,folder+'g_cod1_frame_profile35.h'])}
assert {Path(k).name:sorted(individual[k]&changed)for k in sources}==predicted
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
baseline={k:(v['directory']/(k+'.log'),None) for k in ('host','test','main')}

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
for token in (b'[A27]',b'[A28S]',b'[A29]',b'[A30G]',b'[A34]',b'[A38S]',b'[A40]'):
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
names=exports(binary)
assert names==exports((base/'rebuilt/bin'/exe.name).read_bytes())==['dllEntry','vmMain']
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
record=dict(new_consumer={},exports=names,experiment='E0658',base='E0657',defines={},source=source,compiled=sources,affected=affected,uses=consumers,
    artifacts={k:seal(exe.parent/k) for k in approved['artifacts']},tests=tests,abi=approved['abi'],protocol=approved['protocol'],
    base_rebuild=pin(old(624,'REBUILT.json')),base_warnings=prior['warnings'],compiled_warnings=counts,local_inputs=len(updated),
    revision_aware_inputs=aggregate(updated),normalized=aggregate({k:norm(s/k)for k in updated}),
    reused=aggregate(reused),linked_old_objects=len(reused),compile_and_link=pin(raw),
    responses={k:seal(directory/(k+'.rsp'))for k in steps},
    rebuilt={k:seal(directory/k)for k in sorted(rebuilt)})
write(w/'GAME.json',record)
print('GAME OK',len(sources),len(reused),record['artifacts'][exe.name]['sha256'])
