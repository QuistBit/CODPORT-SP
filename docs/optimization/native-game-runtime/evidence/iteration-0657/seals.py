"""Pin nine worker revisions by git blob and their exact generator inputs."""
from pathlib import Path
import subprocess as sp,json,hashlib,sys
if not __debug__:raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
commits={"motion-m44":"44ef840d2b90516744396a41d5d101ea58c5bf32","motion-m47":"d823cf1797cf6df837dc7e74b2352d3f7a1660fb","motion-m48":"fef2ad382e520027bc8561da367be8a234ffbeea","motion-m49":"8b2c9af0e3c606212174de1da89405c03a5ee500","x41":"8047e12ab9be4eef1728354c09539f1ac53af6ae","x42":"f2c6de3dc2345303db87bdaad58c1aab74e0bd78","x45":"ab57b469d3a2b32c1e99ea2d52c7471ca36e48fa","x46":"f65c27c0824974ad2c1c5bcf000cf9a3bc912569","x43":"88ec269f132821c9d0ad0f06b8928e3c9593f751"}
files={"motion-m44":"first.inc","motion-m47":"identity.h host.inc queue.inc","motion-m48":"value.h sample.inc report.inc","motion-m49":"stage.py","x41":"actor.inc entity.inc host.inc origin.h probe.py stamp.inc","x42":"check.py reasons.json receipt.json route.py stage.py trace.inc","x43":"phase.h","x45":"first.h","x46":"project.py"}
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
    receipt=json.loads((here/'TRANSFER.json').read_bytes())
    assert receipt['commits']==commits
    meta=receipt['inputs']
    assert len(meta)==23 and set(meta)=={g+'/'+p for g,ns in files.items() for p in ns.split()}
    for n,r in meta.items():
        b=lf((here/n).read_bytes())
        assert pin(b)==r['git_lf'] and pin(raw(b,r['cr']))==r['file'],n
    print('sealed',len(meta),'files',len(commits),'commits')
    return meta
if __name__=='__main__':
    if len(sys.argv)==3:
        meta={**fetch(sys.argv[1],'m'),**fetch(sys.argv[2],'x')}
        b=(json.dumps(dict(commits=commits,inputs=meta),sort_keys=True,indent=2)+'\n').encode()
        dst=here/'TRANSFER.json'
        if not dst.exists():dst.write_bytes(b)
        assert dst.read_bytes()==b
    else:assert len(sys.argv)==1
    verify()
