from pathlib import Path
import zipfile,sys,re,hashlib,json
w=Path('build/native-game-runtime/iteration-0513')
root=Path(sys.argv[1])
raw=(w.parent/'iteration-0418/human.atr').read_bytes()
files=sorted(root.glob('*.pk3'))
idx={}
scripts=[]
for p in files:
    with zipfile.ZipFile(p) as z:
        for f in z.infolist():
            k=f.filename.lower().replace('\\','/')
            if k.startswith('xanim/') and not f.is_dir():
                idx[k[6:]]=(p.name,f.file_size,f.CRC)
            if k.endswith('.gsc'):scripts.append((p.name,k,z.read(f).lower()))
lines=[l.strip() for l in re.sub(r"/\*.*?\*/","",raw.decode('latin1'),flags=re.S).splitlines()]
lines=[l.split('//')[0].strip() for l in lines if l.split('//')[0].strip()]
ls=[];parents=[0];groups=[]
for i,l in enumerate(lines):
    if l=='{':parents.append(len(ls));continue
    if l=='}':parents.pop();continue
    k=l.split()[0].lower()
    if ': complete' in l:groups.append(len(ls)+1)
    ls.append([len(ls)+1,k,i+1<len(lines) and lines[i+1]=='{',k not in idx,parents[-1]])
def digest(b):return hashlib.sha256(b).hexdigest()
missing=[n for n,k,br,m,p in ls if m and not br]
assert len(ls)==2077 and missing==[48,49] and parents==[0]
used=[[n,pak,path] for n in missing for pak,path,code in scripts if ls[n-1][1].encode() in code]
def demand(skip):
    target=[n for n,k,br,m,p in ls if not br and not (m and skip) and re.fullmatch('[a-z_][a-z_0-9]*',k)][:40]
    assert len(target)==40
    return target
all40=demand(False);valid40=demand(True)
assert not used and set(all40)-set(valid40)==set(missing)
def below(n,ancestor):
    while n>ancestor:n=ls[n-1][4]
    return n==ancestor
assert ls[groups[0]-1][2]
out=dict(entries=len(ls),leaves=sum(not k[2] for k in ls),catalog=digest(raw),archives=[p.name for p in files],
    index=digest(json.dumps(idx,sort_keys=True).encode()),resource_names=len(idx),gsc=len(scripts),
    scripts=digest(json.dumps([[n,k,digest(t)] for n,k,t in scripts],sort_keys=True).encode()),
    absent=missing,observed_references=used,replacement_inputs=sorted(set(valid40)-set(all40)),
    first_complete=groups[0],children=[n for n,k,br,m,p in ls if below(n,groups[0]) and not br])
b=(json.dumps(out,indent=2)+'\n').encode()
p=w/'INDEX.json'
if '--verify' in sys.argv:assert p.read_bytes()==b
else:p.write_bytes(b)
print(out['leaves'],out['resource_names'],out['gsc'],missing,out['replacement_inputs'],out['first_complete'],out['children'])
