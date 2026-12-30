from pathlib import Path
import hashlib,json,subprocess,sys,zipfile
def digest(b):return hashlib.sha256(b).hexdigest()
kind=sys.argv[1]
assert kind in ('draft','plain','asan','stock')
root=Path(sys.argv[2])
index={}
files=sorted(root.glob('pak*.pk3'))
assert files
for p in files:
    z=zipfile.ZipFile(p)
    for f in z.infolist():
        k=f.filename.lower().replace('\\','/')
        if k.startswith(('xanim/','xmodel/','xmodelparts/')) and not f.is_dir():
            index[k]=(z,f)
cache={};runs=[];chain=[];models=[];sight=[];resources=[]
with subprocess.Popen([str(Path(kind)/'test.exe')],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
    for line in proc.stdout:
        if not line.startswith(b'?'):
            if line.startswith(b'sight-trial='):
                assert not chain and len(sight) in (1,2)
                models.append(sight);sight=[]
            if line.startswith(b'vm='):
                assert chain
                runs.append(chain);chain=[]
            print(line.decode().strip(),flush=True)
            continue
        bank=line.startswith(b'??')
        key=line[2 if bank else 1:].strip().decode('ascii').lower()
        assert key in index,key
        z,f=index[key]
        if key not in cache:cache[key]=z.read(f)
        data=cache[key]
        (resources if bank else chain if key.startswith('xanim/')else sight).append([digest(key.encode()),Path(z.filename).name,len(data),digest(data)])
        proc.stdin.write(len(data).to_bytes(4,'little')+data)
        proc.stdin.flush()
    code=proc.wait()
    print('driver exit',code,flush=True)
    assert code==0
assert not chain and len(runs)==len(models)==128
obs=dict(resources=resources,cases=len(runs),reads=len(runs[0]),unique=sum(k.startswith('xanim/') for k in cache),bytes=sum(c[2] for c in runs[0]),
         sequence=digest(json.dumps(runs[0],separators=(',',':')).encode()))
assert not sight and not resources
assert all(m==models[0][:len(m)] for m in models) and len(models[0])==2
obs['models']=models[0]
obs['model_reads']=[len(m)for m in models]
leaf=digest(b'xanim/pisser_casualturn')
obs['step']=[r for r in runs[0] if r[0]==leaf]
other=[r for r in runs[0] if r[0]!=leaf]
obs['unchanged']=dict(reads=len(other),unique=len(set(r[0]for r in other)),bytes=sum(c[2]for c in other),
                 sequence=digest(json.dumps(other,separators=(',',':')).encode()))
observed=[digest(json.dumps(c,separators=(',',':')).encode()) for c in runs]
obs['sequence_per_run']=observed
Path(kind+'-clips.json').write_bytes((json.dumps(obs,indent=2)+'\n').encode())
assert len(obs['step'])==1 and len(other)==268
assert obs['sequence']=='9db18a2de65e9f0bab4e392609977a36a6e19dbe77b16236a738272582354a1d'
assert obs['unchanged']['sequence']=='c3e101b2d5d19dd79b199e3d23283f10fec6a0e91f3d6d65449b80a34ece4f3b'
for pos,c in enumerate(runs):
    assert c==runs[0],(pos,len(c),observed[pos])
print('step coverage',len(obs['step']),len(other))
