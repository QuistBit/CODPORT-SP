from pathlib import Path
import runpy,json
source=Path(__file__).parent
ns=runpy.run_path(str(source/'assemble.py'),run_name='verify')
src,w,pin,read,lf,write,save,agg=(ns[k]for k in ('root','w','pin','raw','lf','write','save','aggregate'))
def write(p,b):
    if __name__!='verify' and not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def save(p,x):write(p,(json.dumps(x,indent=2,sort_keys=True)+'\n').encode())
t=w.parents[2]
assert t.name=='iteration-0602'
base=t/'paired-lf'
stage=t/'sample-lf'
seen={}
receipt=json.loads((w.parent/'PAIRED_SET.json').read_bytes())
def files(root):return {p.relative_to(root).as_posix():p for p in root.rglob('*') if p.is_file()}
paths=files(base)
assert len(paths)==1992
after=ns['after'];before=ns['before']
assert set(paths)==set(before)|{k for k in paths if not k.startswith('src/')}
for k in before:assert lf(read(k))==paths[k].read_bytes()
for k in sorted(set(paths)|set(after)):
    if k in after:
        x=(src/k).read_bytes()
        assert pin(x)==after[k]
        b=lf(x)
    else:b=paths[k].read_bytes()
    write(stage/k,b)
    seen[k]=pin(b)
assert len(seen)==1999 and set(files(stage))==set(seen)
assert agg({k:pin(p.read_bytes())for k,p in paths.items()})['sha256']=='b8fd973f6569486d8100e5adad859a9fba15815e205aace2343685cdc029ed3e'
pathsn={k:v for k,v in seen.items()if k.startswith('src/')}
record=dict(raw=agg(after),files=len(seen),normalized=agg(seen),src=agg(pathsn),changes={k:seen[k]for k in ns['edits']})
save(w/'SET.json',record)
print(record['normalized'],record['src'],len(record['changes']))
