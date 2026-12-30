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
check_base()
assert where==w
a=batch(old,selected=plan['selected'])
h=batch(parent,selected=plan['selected'])
b={f.relative_to(paired).as_posix():f.read_bytes() for f in paired.rglob('*') if f.is_file() and f.resolve()==f}
assert len(a)==1920 and aggregate(pins(a))==plan['start']
assert len(b)==1999 and aggregate(pins(b))==plan['normalized']
assert len(h)==1920 and a.keys()==h.keys()
delta=changes(a,b)
recent=changes(a,h)
all_recent=value('diff','--name-only',old,parent,'--','src','tools').splitlines()
assert len(all_recent)==18 and set(recent)<set(all_recent)
owners={}
for kind,detail in plan['patches'].items():
    raw=(portable/(kind+'.patch')).read_bytes()
    assert pin(raw)=={k:detail[k]for k in ('bytes','sha256')}
    rows=re.findall(rb'^--- (?:a/([^\r\n\t]+)|/dev/null)\n\+\+\+ (?:b/([^\r\n\t]+)|/dev/null)',raw,re.M)
    assert len(rows)==detail['files'],kind
    for oldpath,newpath in rows:
        k=(oldpath or newpath).decode()
        assert k not in owners and (not oldpath or not newpath or oldpath==newpath)
        owners[k]=kind
assert set(owners)==set(delta) and len(delta)==394
assert all(lf((root/k).read_bytes())==z for k,z in h.items())
for k in set(b)-set(a):assert not (root/k).exists()
r47=lf(gate.read_bytes())
assert git('show',parent+':'+gate.relative_to(root).as_posix())==r47
git('apply','--check','--whitespace=nowarn',str(gate))
paths=re.findall(r'^\+\+\+ b/([^\r\n\t]+)',r47.decode(),re.M)
assert len(paths)==9 and set(paths)<=set(delta) and not set(paths)&set(recent)
# E0339 is a subset of the agreement; project only the source and test files into a private directory.
entry=p0/'r47'
for k in paths:put(entry/k,h[k])
git('-c','core.autocrlf=false','apply','--no-index','--whitespace=nowarn','--directory='+entry.relative_to(root).as_posix(),str(gate))
subset={k:dict(**seal(entry/k),identical=(entry/k).read_bytes()==b[k])for k in paths}
intersection=sorted(set(delta)&set(recent))
review={}
for k in intersection:
    scratch=p0/'overlap'
    files=[]
    for lab,content in [('current',h[k]),('base',a[k]),('paired',b[k])]:
        path=scratch/lab/k
        put(path,content);files.append(str(path.relative_to(root)))
    out=subprocess.run(['git','merge-file','-p','--diff3','-L','HEAD','-L','common','-L','E0607',*files],stdout=subprocess.PIPE)
    assert 0<=out.returncode<=127
    put(scratch/'review'/k,out.stdout)
    review[k]=dict(conflicts=out.returncode,base=pin(a[k]),head=pin(h[k]),paired=pin(b[k]),preview=pin(out.stdout))
audit=read(ev/'iteration-0597/AUDIT.json')
prior={k:grp for grp,paths in audit['by_consumer'].items() for k in paths}
out=dict(basis=old,source=parent,architecture=plan['normalized'],active=aggregate(pins(h)),recent=all_recent,
    entry=dict(patch=pin(r47),files=subset),overlap=review,unclassified=sorted(set(delta)-set(prior)),
    changes={k:dict(patch=owners[k],previous_consumer=prior.get(k),head=pin(h[k]) if k in h else None,candidate=pin(b[k]) if k in b else None)for k in delta})
write(p0/'COMPATIBILITY.json',out)
print('gate',[(Path(k).name,v['identical'])for k,v in subset.items()])
print('overlap',[(Path(k).name,v['conflicts'])for k,v in review.items()])
print('recent independent',sorted(set(all_recent)-set(intersection)))
print('unclassified',out['unclassified'])
