from pathlib import Path
import zipfile,sys,json,subprocess,hashlib,struct
w=Path('build/native-game-runtime/iteration-0427/joint')
mode=sys.argv[1]
assert mode in ['plain','asan']
paks=sorted(Path(sys.argv[2]).glob("pak*.pk3"))
assert paks
index={}
for p in paks:
    with zipfile.ZipFile(p) as z:
        for i in z.infolist():
            if i.filename.lower().startswith('xanim/'):
                index.setdefault(i.filename.lower(),[]).append((p,i.filename))
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
sources={}
events=[]
lines=[]
cache={}
with subprocess.Popen([str((w/f'bank-{mode}/bank.exe').resolve())],cwd=w,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
    try:
        for raw in proc.stdout:
            s=raw.decode('ascii').rstrip()
            if s.startswith('@'):
                name=s[1:].lower()
                if name not in cache:
                    versions=[]
                    for p,item in index[name]:
                        with zipfile.ZipFile(p) as z:b=z.read(item)
                        versions.append(pin(b))
                    assert all(x==versions[0] for x in versions),name
                    cache[name]=b;sources[name]=pin(b)
                data=cache[name]
                events.append(name)
                proc.stdin.write(struct.pack('<I',len(data))+data);proc.stdin.flush()
            else:print(s);lines.append(s)
    finally:proc.stdin.close()
    assert proc.wait(timeout=30)==0
report={'resources':sources,'read_order':events,'summary':lines}
(w/('bank-'+mode+'.json')).write_bytes((json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
print(len(sources),len(events),sum(x['bytes'] for x in sources.values()))
