from pathlib import Path
import os,json,sys,hashlib,runpy,subprocess,re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0662'
base=w.parent/'iteration-0657'
pristine=base/'candidate-src'
stage=w/'candidate-src'
work=Path(__file__).parent.resolve()
active='5ce825f4a3a0d8ca2055551ee51560e830866e92'
tools='e2aeb4adb7c33cf432dc95191586918807836693'
parent='f8d9b19797d97bb1bfe781534aa82006f28d86dc'
def read(p):return json.loads(p.read_bytes())
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def old(n,f):
    p=ev/f'iteration-{n:04d}'
    b=lf((p/f).read_bytes())
    assert pin(b)==read(p/'MANIFEST.json')['files'][f],f
    return b
def previous(n,f):return json.loads(old(n,f))
def put(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def write(p,m):put(p,(json.dumps(m,sort_keys=True,indent=2)+'\n').encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():seal(p)for p in (folder/'src').rglob('*') if p.is_file()}
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert rev(parent+':src')==active and rev(parent+':tools')==tools
    assert git('branch','--show-current').strip()==b'optimization/native-game-runtime'
    assert not git('status','--porcelain')
def confirmed():
    meta=previous(657,'source.json')
    assert read(base/'source.json')==meta and meta['after']['sha256']=='d2d0c8b59b33f7e9411f63bffa87b0c249a6ef9cbf80b46ec490dd4b57b74741'
    pair=previous(657,'BUILD_INPUTS.json')
    assert pair==read(base/'PAIR.json')==read(base/'BUILD_INPUTS.json')
    assert pair['candidate']==meta['after']['sha256'] and pair['experiment']=='E0659'
    assert pair['game']==previous(657,'GAME.json')==read(base/'GAME.json')
    assert pair['abi']==[86,61] and pair['protocol']==61
    return meta,pair
check_base()
meta,pair=confirmed()
src=read(w/'source.json')
assert src['before']==meta['after'] and src['after']['sha256']=='b2f2b5dea36589d2f06729c69fb5b150c9b1df96f36a6b391ce7c9022aaca415'
motion=Path(sys.argv[1])
commit='0760d9da5d63d99fccc20a51bbc6058ec665da26'
git('-C',str(motion),'merge-base','--is-ancestor',commit,'HEAD')
worker={}
for file in ('README.md','audit.py','receipt.json'):
    k='motion-m84/'+file
    name='docs/coordination/work/'+k
    raw=git('-C',str(motion),'show',commit+':'+name)
    assert raw==lf((motion/name).read_bytes())
    worker[k]=pin(raw)
    put(w/k,raw)
r=subprocess.run([sys.executable,'-I','-B',w/'motion-m84/audit.py',base,w/'overlay'],capture_output=True,timeout=60)
print('M84',r.returncode,r.stderr[-550:],flush=True)
assert r.returncode==0 and not r.stderr
proof=read(w/'motion-m84/receipt.json')
assert json.loads(r.stdout)==proof and proof['before']==pair['artifacts']
for k,h in proof['objects'].items():assert seal(w.parent/k)==h,k
for name in ('cgamex86.dll','uix86.dll'):
    assert seal(w.parent/'iteration-0647/audio/bin'/name)==pair['artifacts'][name]
assert seal(base/'audio/bin/WolfSP.exe')==pair['artifacts']['WolfSP.exe']
assert seal(base/'game-fields/bin/qagamex86.dll')==pair['artifacts']['qagamex86.dll']
print('M84 disabled calls retained, CGAME observer',pair['artifacts']['cgamex86.dll'],flush=True)
driver=ev/'iteration-0657/game.py'
assert old(657,driver.name)==lf((base/'game.py').read_bytes()).rstrip()+b'\n'
v=runpy.run_path(str(driver),run_name='verify')
assert v['record']==pair['game'] and v['s']==pristine
assert set(v['compiled'] if 'compiled' in v else v['sources'])==set(pair['game']['compiled'])
paths={Path(s).name:Path(s)for s in v['flags']if s.endswith('.obj')}
objects={**v['reused'],**v['record']['rebuilt']}
assert {k:seal(f)for k,f in paths.items()}==objects and len(paths)==60
def relative(f):
    assert f.is_relative_to(root)
    return f.relative_to(root).as_posix()
targets=v['recipe']
assert targets==read(pristine/'tools/windows-x86.json')['game']
aliases=read(pristine/'tools/windows-headers.json')
updated=read(base/'game-inputs.json')
assert len(updated)==1117 and aggregate(updated)==v['record']['revision_aware_inputs']
assert all(seal(pristine/k)==h for k,h in updated.items())
changed=set(src['changes'])
include='src/game/gsc_host/g_cod1_actor_spawn_sight.inc'
host=v['host']
assert include in updated and host in changed and len(changed)==12
assert set(src['include_edits'])=={host}
actual={k:set(m) for k,m in v['individual'].items()}
assert set.union(*actual.values())==set(updated)
assert {k for k,files in actual.items() if include in files}=={host}
selected={k for k,files in actual.items()if files&changed}
assert selected==set(proof['groups']['game']['consumers']) and len(selected)==10
actual[host].remove(include)
updated.pop(include)
updated.update(src['changes'])
assert len(updated)==1116 and aggregate(updated)==proof['expected_game_if_only_inline_removed']
assert set.union(*actual.values())==set(updated)
print('GAME union',len(updated),'units',len(selected),'old objects',len(objects),flush=True)
groups=[]
def srcfile(k):return w/'overlay'/k[9:] if k in changed else pristine/k
for n,g in enumerate(targets['compile']):
    files={};origins={};members={}
    names=[k for k in g['sources']if k in selected]
    if n==2:
        assert not names and g['headers']=='713A'
        continue
    assert len(names)==5 and g.get('headers')==('609A'if n==0 else None)
    if n==1:assert set(names)==set(pair['game']['compiled'])
    red={k.lower():v.lower()for k,v in aliases.get(g.get('headers'),{}).items()}
    reverse={v:k for k,v in red.items()}
    for unit in names:
        used=sorted(actual[unit]&changed)
        compare=proof['groups']['game']['consumers'][unit]
        assert used==compare['used'] and compare['header']==g.get('headers'),unit
        sourcepaths={reverse.get(k,k):k for k in actual[unit]}
        assert all(red.get(k,k)==origin for k,origin in sourcepaths.items())
        assert len(sourcepaths)==len(actual[unit]) and sourcepaths[unit]==unit
        assert {k:v.lower()for k,v in compare['mapped'].items()}=={k:v for k,v in sourcepaths.items()if k!=v}
        for path,origin in sourcepaths.items():assert origins.setdefault(path,origin)==origin
        members[unit]=dict(paths=sorted(sourcepaths),used=used)
    for k,origin in sorted(origins.items()):
        b=srcfile(origin).read_bytes()
        files[k]=pin(b)
        assert files[k]==updated[origin],origin
        put(w/f'compile-{n}'/k,b)
    groups.append(dict(number=n,headers=g.get('headers'),origins=origins,files=files,members=members,names=names))
    print(n,g.get('headers'),len(files),names,flush=True)
rebuild={Path(k).stem+'.obj' for k in selected}
assert len(rebuild)==10 and rebuild<set(objects)
reused={k:objects[k]for k in objects if k not in rebuild}
assert len(reused)==50
assert all(seal(srcfile(k))==v for k,v in updated.items())
assert all(seal(paths[k])==v for k,v in objects.items())
flags=v['flags']
assert set(objects)==set(v['objects'])
plan=dict(m84=worker,commit=commit,source=seal(w/'source.json'),updated=aggregate(updated),original=pair['game']['revision_aware_inputs'],
          targets=targets,order=v['objects'],groups=groups,objects={k:dict(origin=relative(p),pin=objects[k])for k,p in paths.items()},
          prior_flags=pin(subprocess.list2cmdline(flags).encode('utf-8')),rebuild=sorted(rebuild),reuse=aggregate(reused),
          removed=include,host=host,driver=seal(v['builder']),accepted=pair['artifacts'],archived=proof['shared'])
write(w/'MATERIAL.json',plan)
write(w/'game-inputs.json',updated)
write(w/'reused.json',reused)
print('GAME',len(rebuild),'to build,',len(reused),'reusable',plan['reuse'])
