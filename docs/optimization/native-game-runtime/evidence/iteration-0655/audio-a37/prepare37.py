"""Verify the A31 ancestor and materialize only the selected cg_ents.c closure."""
import sys,json,hashlib
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
prior=here.parent/'audio-a31'
def read(p):return json.loads(p.read_bytes())
def digest(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def pin(p):return digest(p.read_bytes())
def canonical(d):return digest(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def check(root,w,kit,mode):
    worker=w/'build/worker'
    old=worker/'a31/set01'
    meta=read(prior/'RESULT.json')
    for k,v in meta['drivers'].items():assert pin(prior/k)==v
    sys.path.insert(0,str(prior))
    import verify as v
    assert v.full(root,w,old)==meta
    v.standalone(old/'bin/cgamex86.dll',meta)
    assert pin(here/'single.cmd')==meta['drivers']['single.cmd']
    write=mode=='create'
    if write:
        assert kit.parent==worker/'a37' and not kit.exists()
        kit.mkdir()
        for folder in ('inputs','obj','bin','temp'):(kit/folder).mkdir()
    def provide(path,data):
        if write:
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        assert path.read_bytes()==data
    item='src/cgame/cg_cod1_turret_actor.inc'
    binds=read(here.parent/'audio-a30/RESULT.json')['bindings']['cgame']
    assert len(binds)==100 and item in binds
    for k,t in binds.items():
        data=(old/'inputs'/k).read_bytes()
        assert digest(data)==t['effective']
        if k==item:
            assert data.count(b'A28_MAX=1024')==1
            data=data.replace(b'A28_MAX=1024',b'A28_MAX=32768')
            t['effective']=digest(data)
        provide(kit/'inputs'/k,data)
    for k,num in [('cl',3),('link',3)]:
        path=old/(k+'.rsp')
        assert pin(path)==meta['responses'][k]
        tokens=path.read_text(encoding='utf-16')
        assert tokens.count(str(old))==num and ' ' not in str(kit)
        if k=='cl':assert tokens.count('/MP1 ')==1 and tokens.endswith('cg_ents.c')
        else:assert len([p for p in tokens.split() if p.endswith('.obj')])==33
        provide(kit/path.name,tokens.replace(str(old),str(kit)).encode('utf-16'))
    def dep(folder):
        d=read(folder/'obj/cg_ents.json')['Data']
        found=[];external=[]
        for p in map(Path,[d['Source'],*d['Includes']]):
            if p.is_relative_to(folder/'inputs'):
                k=p.relative_to(folder/'inputs').as_posix().lower()
                found.append(k)
                if folder==kit:assert pin(p)==binds[k]['effective']
            else:
                assert 'windows kits' in str(p) or 'microsoft visual studio' in str(p)
                external.append([str(p),pin(p)])
        assert found[0]=='src/cgame/cg_ents.c' and set(found)==set(binds)
        return found,external
    local,ext=dep(old)
    if mode=='compiled':assert dep(kit)==(local,ext)
    return dict(base=pin(prior/'RESULT.json'),base_dll=meta['dll'],closure=canonical(binds),
        changed={item:binds[item]['effective']},local=len(local),foreign=len(ext),
        foreign_sha=canonical(ext),ordered=canonical(local),reuse=32,
        rsp={k:pin(kit/(k+'.rsp'))for k in ('cl','link')})
if __name__=='__main__':
    print(json.dumps(check(Path(sys.argv[1]).resolve(),Path.cwd().resolve(),Path(sys.argv[2]).resolve(),sys.argv[3]),sort_keys=True))
