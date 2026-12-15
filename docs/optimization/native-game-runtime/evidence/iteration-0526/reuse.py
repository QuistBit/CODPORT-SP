from pathlib import Path
import sys,json,hashlib,shutil
w=Path('build/native-game-runtime/iteration-0526').resolve()
prev=w.parent/'iteration-0525'
ev=Path('docs/optimization/native-game-runtime/evidence/iteration-0525')
def read(p):return json.loads(p.read_bytes())
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def reuse(name,stage):
    assert name in ('plain','asan')
    witness=ev/'BUILD_INPUTS.json'
    assert pin(witness.read_bytes().replace(b'\r\n',b'\n'))==read(ev/'MANIFEST.json')['files'][witness.name]
    b=read(witness)['components'][name]
    local={}
    dest=w/name
    src=prev/name
    if stage:(dest/'deps').mkdir(parents=True,exist_ok=True)
    records=[]
    for stem in ('gsc_fixture','gsc_session'):
        dep=Path('deps')/(stem+'.c.json')
        info=read(src/dep)['Data']
        assert Path(info['Source']).resolve()==prev/f'candidate-src/src/game/cod1_gsc/{stem}.c'
        for k in [info['Source']]+info['Includes']:
            f=Path(k).resolve()
            if f.is_relative_to(prev/'candidate-src'):
                path=f.relative_to(prev)
                p=w/path
                local[path.as_posix()]=pin(p.read_bytes())
                assert local[path.as_posix()]==pin(f.read_bytes()),str(p)
            else:assert 'microsoft visual studio' in k.lower() or 'windows kits' in k.lower()
        obj=Path(stem+'.obj')
        assert pin((src/obj).read_bytes())==b['objects'][obj.name]
        records.extend([obj,dep])
    assert len(local)==334
    inputs=read(prev/(name+'-inputs.json'))
    assert pin(json.dumps(inputs,sort_keys=True,separators=(',',':')).encode())==b['inputs']
    assert all(v==inputs['iteration-0525/'+k] for k,v in local.items())
    old=(prev/'probe.cmd').read_text(encoding="utf-8-sig")
    new=(w/'probe.cmd').read_text(encoding="utf-8-sig")
    assert old.split('set "N=')[0].replace('0525','0526')==new.split('set "N=')[0]
    assert old[old.index('cl %F% %A% /c'):old.index(' popd')]==new[new.index('cl %F% %A% /c'):new.index(' popd')]
    assert pin((src/'vm.log').read_bytes()+b'\n'+(src/'compile.log').read_bytes())==b['compile']
    for p in records+[Path('vm.log')]:
        if stage:shutil.copyfile(src/p,dest/p)
        assert pin((src/p).read_bytes())==pin((dest/p).read_bytes())
    print(name,len(local),pin(json.dumps(local,sort_keys=True,separators=(',',':')).encode())['sha256'])
if __name__=='__main__':reuse(sys.argv[1],True)
else:
    for m in ['plain','asan']:reuse(m,False)
