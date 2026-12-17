"""Reproduce the two-leafless-node case using the existing source paths."""
from pathlib import Path
import runpy,subprocess,json
here=Path(__file__).parent
g=runpy.run_path(str(here/'game.py'),run_name='verify')
w=g['w']
s=w/'pose-src'
first=g['s']
stage=w/'game-pose'
directory=stage/'obj/game'
deps=directory/'dependencies'
exe=stage/'bin/qagamex86.dll'
verify=__name__=='verify'
def read(p):return json.loads(p.read_bytes())
def put(p,b):
    if not verify and not p.is_file():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def write(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
pin,seal,aggregate,rsp,lf,local,sites,norm=[g[k]for k in ('pin','seal','aggregate','rsp','lf','local','sites','norm')]
kit=g['approved']
pre=g['record']
assert seal(g['exe'])['sha256']=='515a1c5d77fc61cb87f730bff0528e24c6b1b4aa29b0715ea9e79892aebf13f7'
host=g['host']
key='src/game/gsc_host/g_cod1_actor_map_sight_pose.inc'
prev=g['parent']/'candidate-src'
expected=read(g['parent']/'game-inputs.json')[key]
assert seal(prev/key)==expected and seal(first/key)!=expected
patch=read(here/'edits.json')
assert patch['edits'].pop(key)==[['cod1Sight&&cod1Sight->update!=NULL','cod1Sight&&(cod1Sight->update||cod1Sight->first)']]
assert len(patch['edits'])==5 and sum(map(len,patch['edits'].values()))==21
write(w/'applied.json',patch)
assert {f for f,files in g['individual'].items()if key in files}=={host}
assert key not in g['prior_base']['bound']
updated=dict(g['updated'])
updated[key]=expected
def sourcepath(k):return (prev if k==key else first)/k
for k,h in updated.items():assert seal(sourcepath(k))==h,k
signatures={f.relative_to(first).as_posix():seal(f)for f in (first/'src').rglob('*')if f.is_file()}
assert aggregate(signatures)==g['source']['after']
signatures[key]=expected
changes={k:h for k,h in g['source']['changes'].items()if k!=key}
assert set(changes)==set(patch['edits'])
source=dict(before=g['source']['before'],after=aggregate(signatures),changes=changes,revision_headers=g['source']['revision_headers'])
write(w/'pose-source.json',source)
names=g['individual'][host]
for k in names:
    put(s/k,sourcepath(k).read_bytes())
assert {p.relative_to(s).as_posix().lower() for p in s.rglob('*') if p.is_file()}==names
assert {k:seal(s/k)for k in names}=={k:updated[k]for k in names}
object_name=Path(host).stem+'.obj'
prior={Path(t).name:Path(t) for t in g['flags'] if t.endswith('.obj')}
assert {k:seal(p)for k,p in prior.items()}=={**g['reused'],**pre['rebuilt']}
reused={k:seal(p)for k,p in prior.items()if k!=object_name}
assert len(reused)==59 and set(pre['rebuilt'])-set(reused)=={object_name}
compiler=g['compiler']
args=compiler(s)+[str(deps),str(s/host)]
flags=[str(directory/object_name) if t==str(prior[object_name]) else
       '/OUT:'+str(exe) if t=='/OUT:'+str(g['exe']) else t for t in g['flags']]
assert sum(x!=y for x,y in zip(flags,g['flags']))==2 and len(flags)==len(g['flags'])
print('POSE inputs',len(names),'source',source['after']['sha256'],flush=True)
if not verify:
    deps.mkdir(parents=True,exist_ok=True)
    exe.parent.mkdir(exist_ok=True)
    assert list(directory.iterdir())==[deps] and not any(deps.iterdir()) and not any(exe.parent.iterdir())
    run=runpy.run_path(str(g['builder']))['run']
    run('cl.exe',args,directory,'host')
    run('link.exe',flags,directory,'link')
rsp(directory/'host.rsp',args)
rsp(directory/'link.rsp',flags)
assert local(deps/(Path(host).name+'.json'),s)==(host,names)
assert {k:seal(p)for k,p in prior.items() if k!=object_name}==reused
raw=(directory/'host.log').read_bytes()+(directory/'link.log').read_bytes()
assert not any(k in raw for k in (b'C4013',b'C4098',b'C4477',b'C4047',b'error C',b'error LNK',b'error D',b'warning LNK'))
counts=g['prior_base']['tags'](raw,False)
assert sites(raw)==sites(g['logs']['host']) and sum(sites(raw).values())==sum(counts.values())
assert counts==g['prior_base']['tags'](g['logs']['host'],False)
assert seal(exe)!=seal(g['exe'])
for k,h in kit['artifacts'].items():
    if k!=exe.name:
        assert seal(g['exe'].parent/k)==h
        put(exe.parent/k,(g['exe'].parent/k).read_bytes())
tests={}
for k,names2,label in [('abi.exe',[exe.name],'GAME'),('pair.exe',[exe.name,'cgamex86.dll'],'PAIR')]:
    p=g['base']/k
    assert seal(p)==g['replay']['tests'][label]['driver']
    dst=w/('POSE_ABI_'+label+'.txt')
    if not verify:
        r=subprocess.run([p]+[exe.parent/name for name in names2],capture_output=True,timeout=60,check=True)
        assert not r.stderr
        put(dst,r.stdout)
    assert seal(dst)==pre['tests'][label]
    tests[label]=seal(dst)
write(w/'pose-inputs.json',updated)
write(w/'pose-reused.json',reused)
record=dict(experiment='E0654',base='E0648',source=source,compiled=[host],
    consumers={k:sorted(names&set(changes)) for k,names in g['individual'].items() if names&set(changes)},
    artifacts={k:seal(exe.parent/k)for k in kit['artifacts']},tests=tests,abi=kit['abi'],protocol=kit['protocol'],
    compiled_warnings=counts,local_inputs=len(updated),host_inputs=len(names),
    revision_aware_inputs=aggregate(updated),normalized=aggregate({k:norm(sourcepath(k))for k in updated}),
    reused=aggregate(reused),linked_old_objects=len(reused),compile_and_link=pin(raw),
    responses={k:seal(directory/(k+'.rsp'))for k in ('host','link')},
    rebuilt={object_name:seal(directory/object_name)})
write(w/'POSE_GAME.json',record)
print('GAME POSE OK',len(names),len(reused),record['artifacts'][exe.name]['sha256'])
