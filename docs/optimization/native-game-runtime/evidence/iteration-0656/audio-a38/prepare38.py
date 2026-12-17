from stage38 import *
prior37=here.parent/'audio-a37'
def check38(root,w,kit,mode):
    worker=w/'build/worker'
    old=worker/'a37/set01'
    meta=read(prior37/'RESULT.json')
    sys.path.insert(0,str(prior37))
    import verify37 as v
    assert v.full(root,w,old)==meta
    v.standalone(old/'bin/cgamex86.dll',meta)
    assert pin(here/'single.cmd')==pin(prior37/'single.cmd')
    stage=worker/'a38/overlay01'
    expected=overlay(worker,stage)
    assert expected==read(here/'SOURCE.json')
    write=mode=='create'
    if write:
        assert kit.parent==worker/'a38' and not kit.exists()
        kit.mkdir()
        for folder in ('inputs','obj','bin','temp'):(kit/folder).mkdir()
    def provide(path,data):
        if write:
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        assert path.read_bytes()==data
    hashes={}
    for k,t in meta['inputs'].items():
        data=(old/'inputs'/k).read_bytes()
        assert digest(data)==t
        if k==client:data=(stage/k).read_bytes()
        provide(kit/'inputs'/k,data)
        hashes[k]=digest(data)
    assert len(hashes)==100 and hashes[client]==expected[client]
    for k in ('cl','link'):
        path=old/(k+'.rsp')
        assert pin(path)==meta['source']['rsp'][k]
        tokens=path.read_text(encoding='utf-16')
        assert tokens.count(str(old))==3 and ' ' not in str(kit)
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
                if folder==kit:assert pin(p)==hashes[k]
            else:
                assert 'windows kits' in str(p) or 'microsoft visual studio' in str(p)
                external.append([str(p),pin(p)])
        assert found[0]=='src/cgame/cg_ents.c' and set(found)==set(hashes)
        return found,external
    local,ext=dep(old)
    assert canonical(local)==meta['source']['ordered'] and canonical(ext)==meta['source']['foreign_sha']
    if mode=='compiled':assert dep(kit)==(local,ext)
    return dict(base=pin(prior37/'RESULT.json'),base_dll=meta['dll'],closure=canonical(hashes),
        changed={client:hashes[client]},local=len(local),foreign=len(ext),
        foreign_sha=canonical(ext),ordered=canonical(local),reuse=32,
        rsp={k:pin(kit/(k+'.rsp'))for k in ('cl','link')})
if __name__=='__main__':
    print(json.dumps(check38(Path(sys.argv[1]).resolve(),Path.cwd().resolve(),Path(sys.argv[2]).resolve(),sys.argv[3]),sort_keys=True))
