"""Tie E0661 to the three retained worker results. No game or build."""
from pathlib import Path
import sys,hashlib,json,subprocess
if not __debug__: raise RuntimeError("assertions required")
w=Path('build/native-game-runtime/iteration-0659')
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
 "55": [
  "90b02bbf932f36d2790c32f3f52c1c14152c1289",
  "d42c1d269ed5d4c42de0b9fc706b50cac94a6599dd6707528d0a920659a63cbe",
  3,
  4
 ],
 "56": [
  "2afe5eaa2ddbdb923242415f255649e684377351",
  "67046602159b4ddb1221a2432a1d7f569c075670258f1c70699655c4dcdb149c",
  9,
  356
 ],
 "57": [
  "d4d285aaf4d286c72410e37ec9e28ad0d7992c7b",
  "79fa30205cb954bcd032e2effe8856da17b2bed1fa563bf989b8a9e6269e7373",
  9,
  426
 ]
}
def seal(worker):
    def git(*args):
        return subprocess.check_output(['git','-C',str(worker),*args])
    rows={}
    assert git('branch','--show-current').strip()==b'optimization/sp-audio-loop'
    assert subprocess.check_output(['git','rev-parse','HEAD']).strip()==b'3783b4f67fa11f67f9269726a6442b6203378b70'
    for n,(sha,digest,ndocs,nlocal) in pins.items():
        cp=worker/f'build/worker/a{n}/CHECKPOINT.json'
        assert pin(cp.read_bytes())['sha256']==digest
        c=json.loads(cp.read_bytes())
        assert c['head_sha']==sha and c['last_operation']['exit_code']==0 and c['last_operation']['status']=='passed'
        git('merge-base','--is-ancestor',sha,pins['57'][0])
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
            assert name not in local
            local[name]=ref
        assert count==nlocal and len(local)==count
        rows[n]=dict(commit=sha,checkpoint=digest,files=proof,verified=len(local),entries=count,artifacts=aggregate(local))
        print(n,sha[:12],len(proof),len(local),'passed')
    assert sum(r['verified'] for r in rows.values())==786
    assert sum(len(r['files']) for r in rows.values())==21
    save(w/'OWNER_REVIEW.json',dict(inputs=rows))
if __name__=='__main__':seal(Path(sys.argv[1]))
