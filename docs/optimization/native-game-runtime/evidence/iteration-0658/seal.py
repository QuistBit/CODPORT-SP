"""Tie E0660 to the five retained worker results. No game or build."""
from pathlib import Path
import sys,hashlib,json,subprocess
if not __debug__: raise RuntimeError("assertions required")
w=Path('build/native-game-runtime/iteration-0658')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def write(p,b):
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
    assert p.read_bytes()==b,p
def save(p,m):write(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())
pins={
 "42": [
  "0125e494f0a2d04ef759f1537063461be3742061",
  "ffc347ac6a3921bec5beb55ec414bde43abd256e3d3be0d3c0e5ee4a8ef3af8b",
  10,
  37
 ],
 "43": [
  "a0149b78b7e9701b723249333bf7ac00263ce223",
  "4f780ff271274ea9ea84889a7bedd0ca231ec0f0f2019e50f46423a2229de310",
  10,
  35
 ],
 "45": [
  "0e23806e6ab40877d3f9498e045379e4b15c8e3c",
  "3500fe755fd5b82ef9a0fd8ff9f2206c8138ecc76f7dc4852b0b1a9650fbda62",
  5,
  19
 ],
 "46": [
  "48dea8f09a2129894a1c671b727d12cacbe7af08",
  "9adc884f3137273ce31a8b15cbfa320fbf439895a46db24371ad43597b5a2f54",
  10,
  63
 ],
 "47": [
  "e30e83efa2542fb8b1e4f9f2cc9519050be472af",
  "021ffc951a98417fd7beb8677bd2805e431ad18fe5750a434145880ed332c318",
  8,
  57
 ]
}
def seal(worker):
    def git(*args):
        return subprocess.check_output(['git','-C',str(worker),*args])
    rows={}
    assert git('branch','--show-current').strip()==b'optimization/sp-audio-loop'
    assert subprocess.check_output(['git','rev-parse','HEAD']).strip()==b'c84f39ca943a668ba16130e8de1b0002080ad905'
    for n,(sha,digest,ndocs,nlocal) in pins.items():
        cp=worker/f'build/worker/a{n}/CHECKPOINT.json'
        assert pin(cp.read_bytes())['sha256']==digest
        c=json.loads(cp.read_bytes())
        assert c['head_sha']==sha and c['last_operation']['exit_code']==0 and c['last_operation']['status']=='passed'
        git('merge-base','--is-ancestor',sha,pins['47'][0])
        base='docs/coordination/work/audio-a'+n
        proof={}
        for name in git('ls-tree','-r','--name-only',sha,'--',base).decode().splitlines():
            assert Path(name).parent==Path(base)
            data=git('show',sha+':'+name)
            local=(worker/name).read_bytes().replace(b'\r\n',b'\n')
            assert local==data and b'\r' not in local,name
            proof[Path(name).name]=pin(data)
            write(w/('audio-a'+n)/Path(name).name,data)
        assert len(proof)==ndocs
        local={}
        count=0
        for a in c['artifacts']:
            name=a['path']
            if not name.startswith(f'build/worker/a{n}/'):continue
            p=worker/name
            assert p.resolve().is_relative_to(cp.resolve().parent)
            ref=pin(p.read_bytes())
            assert all(ref[k]==a[k] for k in ref),name
            count+=1
            if name in local:assert name=='build/worker/a45/set02/proposal.h' and ref==local[name]
            local[name]=ref
        assert count==nlocal and len(local)==count-(n=='45')
        rows[n]=dict(commit=sha,checkpoint=digest,files=proof,verified=len(local),entries=count,artifacts=aggregate(local))
        print(n,sha[:12],len(proof),len(local),'passed')
    assert sum(r['verified'] for r in rows.values())==210
    assert sum(len(r['files']) for r in rows.values())==43
    expected={'a45/set02/proposal.h':'01997e5df39b0fb0667d1ae7f4bea8da7ea17edc37765e0389e69d32bf593af0',
              'a46/profile46-v2.pyz':'a4cefb995b44a785e8808632b042530643287335ac47aa84173b256a61a0b4bc',
              'a47/pair01/PLAN.json':'709fa74c2636ba9873404364bfe07a2f431cf1f2f1c7e70709e45574f523486a'}
    for path,digest in expected.items():assert pin((worker/'build/worker'/path).read_bytes())['sha256']==digest
    save(w/'REVIEW.json',dict(inputs=rows,expected=expected))
if __name__=='__main__':seal(Path(sys.argv[1]))
