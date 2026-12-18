"""Tie E0661 to the two retained worker results. No game or build."""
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
 "48": [
  "40a4b974e048bdca68461d92c40d3f099cb390f3",
  "74e8196b40aae708cf5c075b02dfc5b7441c2caf85a28de19486df78d0bc8d8f",
  7,
  74
 ],
 "53": [
  "931611911c54f8038dc5006fc464091c258d9153",
  "ff7c10ed487fdd2f997ee72750de5629914331b8fa4a327fb53012f6029b1d11",
  9,
  58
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
        git('merge-base','--is-ancestor',sha,pins['53'][0])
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
    assert sum(r['verified'] for r in rows.values())==132
    assert sum(len(r['files']) for r in rows.values())==16
    expected={
  "a48/set02/src/qcommon/cod1_actor_aim_weight14.h": "d35b8c33f5affb1cb26a5d3f400464e57ca9361a7ba1e4f322bc8743a6b212d2",
  "a53/set02/src/qcommon/cod1_actor_aim_weight14.h": "f5e3807aac3e4fa23ee6d638650154141d544fbc5c782a9c8607adcaabba2395",
  "a53/set02/src/game/gsc_host/g_cod1_actor_aim_at_pos.inc": "3001698d0966d020ecbc2d4bd67ff3128fb2a77e0617d6db4bf3601a796d0e1d",
  "a53/set02/src/game/gsc_host/g_cod1_actor_private_weight.inc": "345d42f3ee49cff51c51bfeb9dd2206558faaafed5cf2066055fd83ba490470a"
}
    for path,digest in expected.items():assert pin((worker/'build/worker'/path).read_bytes())['sha256']==digest
    save(w/'REVIEW.json',dict(inputs=rows,expected=expected))
if __name__=='__main__':seal(Path(sys.argv[1]))
