from pathlib import Path
import hashlib,json,subprocess,sys,zipfile
def digest(b):return hashlib.sha256(b).hexdigest()
kind=sys.argv[1]
assert kind in ('draft','plain','asan')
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
cache={};runs=[];chain=[];models=[];sight=[]
with subprocess.Popen([str(Path(kind)/'test.exe')],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
    for line in proc.stdout:
        if not line.startswith(b'?'):
            if line.startswith(b'sight-trial='):
                assert not chain and (sight or len(models)>=(16 if kind=='draft' and len(runs)<32 else 56))
                models.append(sight);sight=[]
            if line.startswith(b'vm='):
                assert chain
                runs.append(chain);chain=[]
            print(line.decode().strip(),flush=True)
            continue
        key=line[1:].strip().decode('ascii').lower()
        assert key in index,key
        z,f=index[key]
        if key not in cache:cache[key]=z.read(f)
        data=cache[key]
        (chain if key.startswith('xanim/')else sight).append([digest(key.encode()),Path(z.filename).name,len(data),digest(data)])
        proc.stdin.write(len(data).to_bytes(4,'little')+data)
        proc.stdin.flush()
    assert proc.wait()==0
assert not chain and len(runs) in ((31,165) if kind=='draft' else (165,)) and all(c==runs[0] for c in runs)
obs=dict(cases=len(runs),reads=len(runs[0]),unique=sum(k.startswith('xanim/') for k in cache),bytes=sum(c[2] for c in runs[0]),
         sequence=digest(json.dumps(runs[0],separators=(',',':')).encode()))
assert not sight and len(models)==len(runs)-(94 if len(runs)>31 else 0)
obs['sight']=dict(inputs=max(models,key=len),trials=len(models),counts=[len(m)for m in models])
assert all(m==obs['sight']['inputs'][:len(m)] for m in models)
idle=[digest(('xanim/chess_'+s+'guy_thinkidle').encode())for s in ('sit','stand')]
obs['idle']=[r for r in runs[0] if r[0] in idle]
original=[r for r in runs[0] if r[0] not in idle]
obs['prior']=dict(reads=len(original),unique=len(set(r[0]for r in original)),bytes=sum(c[2]for c in original),
                  sequence=digest(json.dumps(original,separators=(',',':')).encode()))
assert len(obs['idle'])==2 and len(original)==266
Path(kind+'-clips.json').write_bytes((json.dumps(obs,indent=2)+'\n').encode())
