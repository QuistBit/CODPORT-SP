from pathlib import Path
import sys, hashlib, subprocess, json, os, re
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0669'
base=w.parent/'iteration-0658/baseline'
pristine=base/'profile-src'
last=w.parent/'iteration-0663'
where=Path(__file__).resolve().parent
active='fb04f205d3263931f2af52dbfa9a4bee3f6b9d96'
tools='64114127239f95ea5791c6d63b043c0b4ff78b53'
parent='ac1e34c646884d38b09a506803e1b15213ea0c71'
historical='de7e0f8b1960eb413ae8cfbe9f4e4ffd847c3f49'
proof_src='7ec7fa12f38e13a5bc7dcf05ec7e09f8e0616dda'
stage=w/'compile-game'
gfields=w/'game-fields'
kit=w/'kit'
def git(*args):return subprocess.check_output(['git',*args])
def value(*args):return git(*args).decode().strip()
def rev(item):return value('rev-parse',item)
def hashbytes(data):return hashlib.sha256(data).hexdigest()
def pin(data):return dict(bytes=len(data),sha256=hashbytes(data))
def seal(path):return pin(path.read_bytes())
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def lf(data):return data.replace(b'\r\n',b'\n')
def read(path):return json.loads(path.read_bytes())
def put(path,data):
    if path.exists():assert path.read_bytes()==data,path
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:f.write(data)
def write(path,record):put(path,(json.dumps(record,indent=2,sort_keys=True)+'\n').encode())
def check_base():
    assert rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
    assert value('branch','--show-current')=='optimization/native-game-runtime'
    assert not git('status','--porcelain')
def historic(n,name):
    folder=ev/f'iteration-{n:04d}'
    data=lf((folder/name).read_bytes())
    assert pin(data)==read(folder/'MANIFEST.json')['files'][name],name
    return json.loads(data)

def scan(folder):return {p.relative_to(folder).as_posix():seal(p) for p in folder.rglob('*') if p.is_file()}
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
current=historic(668,'BUILD_INPUTS.json')
assert active==rev(parent+':src')==current['src_tree'] and current['integrated']
assert tools==rev(parent+':tools')==current['tools_tree']==rev(historical+':tools')
assert current['game']['sha256']=='2620b4488769c6158092d1f812364830177238f356e9dba60285ce0efb12b394'
pair=w.parent/'iteration-0605'
paired=pair/'paired-replay'
portable=pair/'portable'
old='41c79ea146271f636cc721438353ee5218b1eb59'
plan=historic(605,'plan.json')
assert plan['basis']==old and hashbytes(lf((portable/'plan.json').read_bytes()))=='f843f070e9320efd91f94db55219e372ad45f4f4717e8fef478a41f6964f514b'
assert plan==read(portable/'plan.json')
p0=w/'p0'
gate=ev/'iteration-0337/campaign-entry.patch'
def batch(ref,paths=None,selected=None):
    rows={}
    for line in git('ls-tree','-rz',ref,'--',*(paths or ['src','tools','main/training_player.cfg','main/ui/menudef.h','packaging/windows','Build-Windows.cmd'])).split(b'\0')[:-1]:
        meta,name=line.split(b'\t',1)
        name=name.decode()
        if selected is None or name.startswith('src/') or name in selected:
            mode,tp,key=meta.split()
            assert mode in (b'100644',b'100755') and tp==b'blob'
            rows[name]=key
    import io
    ds=io.BytesIO(subprocess.check_output(['git','cat-file','--batch'],input=b''.join(k+b'\n'for k in rows.values())))
    blobs={}
    for name,key in rows.items():
        k,kind,n=ds.readline().rstrip().split()
        assert k==key and kind==b'blob'
        z=ds.read(int(n))
        assert ds.read(1)==b'\n' and blob(z)==key.decode()
        blobs[name]=lf(z)
    assert not ds.read()
    return blobs
def pins(data):return {k:pin(v) for k,v in data.items()}
def changes(a,b):
    return sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k))
import shutil
r=pair/'rebuilt'
zone=r/'obj/game'
prj=w/'p0game'
field=prj/'inputs'
review=read(w/'CONSUMERS.json')
compat=read(p0/'COMPATIBILITY.json')
assert review['production']==compat['source']==parent
assert review['kit']==plan['normalized']==compat['architecture']
cases={'a_campaign_entry':'R47A campaign entry: 208 pairs PASS','b_campaign_features':'R47B feature gateway: 161 live reads, 69 profile values PASS','d_campaign_owner':'R47D map owner: 10368 cases PASS','e_campaign_lane':'R47E lane: 2853 cases PASS','i_campaign_default':'R47I automatic campaign: 3584 cases PASS'}
def unit(k):return 'tools/tests/opt_r47'+k+'_test.c'
def driver():
    assert where==w and os.environ['VSCMD_ARG_TGT_ARCH']=='x86'
    for k in ('CL','_CL_','LINK','_LINK_'):assert not os.environ.get(k)
    assert rev('HEAD')==parent and value('branch','--show-current')=='optimization/native-game-runtime'
    tc,md=toolchain()
    assert aggregate(tc)==current['toolchain']
    return tc,md
def toolchain():
    cl=Path(shutil.which('cl.exe'))
    binaries=[cl,Path(shutil.which('link.exe')),cl.parent/'c1.dll',cl.parent/'c2.dll',cl.parent/'mspdbcore.dll']
    libpaths=[Path(p)for p in os.environ['LIB'].split(';') if p]
    libs=['winmm.lib','libcmt.lib','libvcruntime.lib','libucrt.lib','kernel32.lib','oldnames.lib']
    for lib in libs:binaries.append(next(p/lib for p in libpaths if (p/lib).is_file()))
    tc=dict(vctools=os.environ['VCToolsVersion'],sdk=os.environ['WindowsSDKVersion'].strip('\\'),files={f.name:seal(f)for f in binaries})
    md={}
    for name in ('msvcrt.lib','vcruntime.lib','ucrt.lib'):
        md[name]=seal(next(p/name for p in libpaths if (p/name).is_file()))
    return tc,md
def run(d,name,cmd):
    d.mkdir(exist_ok=True,parents=True)
    env=dict(os.environ,TEMP=str(d),TMP=str(d))
    res=subprocess.run(cmd,cwd=d,capture_output=True,env=env)
    out=res.stdout+res.stderr
    put(d/(name+'.log'),out)
    write(d/(name+'.json'),dict(returncode=res.returncode,stdout=pin(res.stdout),stderr=pin(res.stderr),command=cmd,log=pin(out)))
    if res.returncode:
        print(cmd[0],name,'failure',res.returncode,out[-850:],flush=True)
        sys.exit(res.returncode)
    return out
def local_deps(f,home):
    t=read(f)['Data']
    src=Path(t['Source'])
    assert src.is_relative_to(home)
    keys=set()
    for path in [src,*map(Path,t['Includes'])]:
        if not path.is_relative_to(home):
            assert 'microsoft visual studio' in str(path).lower()or 'windows kits' in str(path).lower(),path
        else:keys.add(path.relative_to(home).as_posix().lower())
    return src.relative_to(home).as_posix().lower(),sorted(keys)
check_base()
assert where==w
seen=scan(paired)
assert aggregate(seen)==review['kit']
allfiles={k.lower():k for k in seen}
assert scan(w/'preserved')==review['preserve']
required={'src/game/game.def'}
for name in cases:
    k=unit(name)
    if k in seen:required.add(k)
    else:
        assert name=='a_campaign_entry'
        text=git('show',parent+':'+k)
        assert lf(Path(k).read_bytes())==text
        put(field/k,text)
for f in (paired/'src/game/gsc_host').glob('g_cod1_campaign*47.h'):required.add(f.relative_to(paired).as_posix())
units={}
for key,values in review['recompile'].items():
    target,k=key.split('/',1)
    orig=review['units'][key]
    assert target=='game' and orig['view']==None
    dep=zone/'dependencies'/(Path(k).name+'.json')
    assert seal(dep)==orig['dependencies']
    src,keys=local_deps(dep,r/'obj/inputs')
    assert src==k and {allfiles[name]for name in keys}&set(review['preserve'])==set(values)
    required.update(allfiles[name]for name in keys)
    actual={allfiles[z]:seen[allfiles[z]]for z in keys}
    assert len(actual)==orig['compiler_count'] and aggregate(actual)==orig['inputs']
    units[k]=dict(previous=orig,keys=sorted(actual),updated=values)
for k in sorted(required):
    if k in review['preserve']:
        data=(w/'preserved'/k).read_bytes()
        assert pin(data)==review['preserve'][k]
    else:
        data=(paired/k).read_bytes()
        assert pin(data)==seen[k]
    put(field/k,data)
shared_headers={k for k in required if k.startswith(('src/client/','src/cgame/','src/renderer/'))}
assert shared_headers=={'src/cgame/cod1_turret_actor_pose14.h',*('src/renderer/cod1_'+k+'.h' for k in ('actor_start_sample14','actor_xanim14','turret_actor_state','viewmodel14','xmodel14'))}
assert shared_headers.isdisjoint(compat['changes'])
for name,data in batch(parent,sorted(shared_headers)).items():
    assert data==(field/name).read_bytes()==lf((root/name).read_bytes())
assert sum(k.startswith('src/')for k in required)>=400
a=scan(field)
assert set(a)==required|{unit('a_campaign_entry')}
for k,v in units.items():v['inputs']=aggregate({z:a[z]for z in v['keys']})
obj={}
for k,v in review['units'].items():
    if not k.startswith('game/')or k in review['recompile']:continue
    dest=Path(k).stem+'.obj'
    assert seal(zone/dest)==v['object']
    obj[dest]=v['object']
assert len(obj)==review['targets']['game']['tu']-2
for k in ('compile-1.rsp','link.rsp'):assert (zone/k).read_bytes().startswith(b'\xff\xfe')
write(w/'P0_INPUTS.json',dict(parent=parent,units=units,files=a,aggregate=aggregate(a),objects=obj,
    response={k:seal(zone/k) for k in ('compile-1.rsp','link.rsp')},cases=cases,artifacts=review['binaries']))
print('E0671',len(a),'private inputs',len(units),'modified GAME units',len(obj),'old GAME objects')
