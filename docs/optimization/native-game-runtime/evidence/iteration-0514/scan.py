from pathlib import Path
import sys,hashlib,zipfile,json,re
assets=Path(sys.argv[1])
w=Path('build/native-game-runtime/iteration-0514')
def sha(b):return hashlib.sha256(b).hexdigest()
idx={}
for pak in sorted(assets.glob("pak*.pk3")):
    with zipfile.ZipFile(pak) as z:
        for x in z.infolist():
            name=x.filename.lower().replace('\\','/')
            if name.endswith('.gsc'):idx[name]=(pak.name,z.read(x))
def clean(t):
    return re.sub(r'//[^\n]*|/\*.*?\*/',lambda m:'\n'*m.group(0).count('\n'),t,flags=re.S)
data=[];rows=[]
for path,(pak,b) in sorted(idx.items()):
    t=clean(b.decode('latin1').replace('\r',''))
    found=[]
    for a in re.finditer(r'\b(enter|leave|isin)criticalsection\s*\(([^)]*)\)',t,re.I):
        line=t.count('\n',0,a.start())+1
        args=a.group(2).strip()
        rec=[line,a.group(1).lower(),args]
        found.append(rec)
        rows.append([path,*rec])
    if found:data.append(dict(path=path,pak=pak,source=sha(b),bytes=len(b),calls=found))
assert len(data)==1 and len(rows)==6
assert [r[2] for r in rows]==2*['isin','enter','leave']
assert all(a==('self.criticalSectionDebugString' if op=='enter' else '') for _,_,op,a in rows)
for d in data:
    t=clean(idx[d['path']][1].decode('latin1').replace('\r',''))
    x=t.splitlines()
    for line,op,arg in d['calls']:
        if op=='isin':
            assert re.search(r'if\s*\(\!\(self\s+isincriticalsection',x[line-1],re.I)
        if op=='enter':
            assert re.search(r'self\.criticalSectionDebugString\s*=',x[line-2],re.I) and re.search(r'inCritSection\s*=\s*1',x[line],re.I)
        if op=='leave':assert 'inCritSection' in x[line-3]
    assert all(t[:m.start()].count('/#')==t[:m.start()].count('#/') for m in re.finditer(r'\b(enter|leave|isin)criticalsection\s*\(',t,re.I))
assert len(idx)==809
out=dict(scripts=len(idx),paths=data,trigger='tested negative membership',leave='same frame-local successful entry flag',developer_only=False)
(w/'SITES.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
print(len(idx),len(data),len(rows))
