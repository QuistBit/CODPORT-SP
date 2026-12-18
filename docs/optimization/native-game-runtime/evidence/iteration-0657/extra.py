"""Pin three additional revisions by git blob and their exact generator inputs."""
from pathlib import Path
import subprocess as sp,json,hashlib,sys
if not __debug__:raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
commits={"motion-m54":"8ae64865e25aba5a6cfb9825f4b884049d99d357","x47":"7d8d5e3abde797af6fa4dfbad6ad57580d39c0ac","x48":"efa8493a6ea70fbc20b806c72b14e4b7c2f1ed90"}
files={"motion-m54":"check.py","x47":"owner.inc","x48":"overlay.py pair.py host.inc runtime.inc session.inc receipt.json"}
def pin(b):return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def lf(b):return b.replace(b'\r\n',b'\n')
def raw(b,positions):
    lines=b.split(b'\n')
    assert all(0<=i<len(lines)-1 for i in positions)
    for i in positions:lines[i]+=b'\r'
    return b'\n'.join(lines)
def fetch(folder,worker):
    parent=Path(folder).resolve()
    root=parent.parents[2]
    assert parent==root/'docs/coordination/work'
    assert sp.check_output(['git','branch','--show-current'],cwd=root).decode().strip()=='optimization/sp-'+('xanim-events' if worker=='x' else 'actor-goals')
    ids={group+'/'+name:commits[group]+':docs/coordination/work/'+group+'/'+name
         for group,v in files.items() if group.startswith(worker) for name in v.split()}
    query=''.join(v+'\n' for v in ids.values()).encode()
    records=sp.check_output(['git','cat-file','--batch'],cwd=root,input=query)
    out={}
    for name in ids:
        header,records=records.split(b'\n',1)
        sha,kind,n=header.split()
        assert kind==b'blob'
        git,records=records[:int(n)],records[int(n):]
        assert records.startswith(b'\n') and hashlib.sha1(b'blob '+n+b'\0'+git).hexdigest()==sha.decode()
        records=records[1:]
        data=(parent/name).read_bytes()
        normalized=lf(data)
        assert normalized==lf(git) and b'\r' not in normalized,name
        cr=[i for i,line in enumerate(data.split(b'\n')) if line.endswith(b'\r')]
        assert raw(normalized,cr)==data
        target=here/name
        target.parent.mkdir(exist_ok=True)
        if not target.exists():target.write_bytes(data)
        assert target.read_bytes()==data
        out[name]=dict(blob=sha.decode(),file=pin(data),git_lf=pin(normalized),cr=cr)
    assert not records
    return out
def verify():
    receipt=json.loads((here/'ADDITIONS.json').read_bytes())
    assert receipt['commits']==commits
    meta=receipt['inputs']
    assert len(meta)==8 and set(meta)=={g+'/'+p for g,ns in files.items() for p in ns.split()}
    for n,r in meta.items():
        b=lf((here/n).read_bytes())
        assert pin(b)==r['git_lf'] and pin(raw(b,r['cr']))==r['file'],n
    print('sealed',len(meta),'files',len(commits),'commits')
    return meta
if __name__=='__main__':
    if len(sys.argv)==3:
        meta={**fetch(sys.argv[1],'m'),**fetch(sys.argv[2],'x')}
        b=(json.dumps(dict(commits=commits,inputs=meta),sort_keys=True,indent=2)+'\n').encode()
        dst=here/'ADDITIONS.json'
        if not dst.exists():dst.write_bytes(b)
        assert dst.read_bytes()==b
    else:assert len(sys.argv)==1
    verify()
