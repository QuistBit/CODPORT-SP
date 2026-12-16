from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0604')
prev=w.parent/'iteration-0603'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0603/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0605' and b['source']['after']['sha256']=='8d6a3519eddb20f65896597930ec7655765eb975a600c486ac7b6fe1f616dd6b'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1942
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
import runpy
archive=w.parent/'iteration-0602'
a=archive/'owner-study/integration/sample-loop'
ns=runpy.run_path(str(a/'assemble.py'),run_name='verify')
assert ns['before']==before
for k,t in ns['edits'].items():
    if k not in before:assert not (base/k).exists()
    put(root/k,t)
after=scan(root)
assert after==ns['after'] and len(after)==1949
assert aggregate(after)['sha256']=='40972f945320609cf8705ba0a53fd32fbce13299ec6c9b7d2d26e1b0499a2741'
changes={k:v for k,v in after.items()if before.get(k)!=v}
assert len(changes)==17
changes=dict(sorted(changes.items()))
revision_headers=b['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
receipt=json.loads((a/'BUILD.json').read_bytes())
assert receipt['source']['changes']==changes
assert receipt['source']['after']==aggregate(after)
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
def provide(k,p):
    dest=w/k
    if __name__!='verify':dest.parent.mkdir(exist_ok=True,parents=True)
    data=p.read_bytes()
    if __name__!='verify' and not dest.exists():
        with dest.open('xb') as f:f.write(data)
    assert dest.read_bytes()==data,dest
paired=archive/'sample-sound'
provide('ABI_GAME.txt',archive/'sample-sound-game.txt')
provide('ABI_PAIR.txt',archive/'sample-sound-abi.txt')
for name in receipt['artifacts']:
    provide('game-fields/bin/'+name,paired/'bin'/name)
    assert pin((w/'game-fields/bin'/name).read_bytes())==receipt['artifacts'][name]
for n in receipt['targets']:
    provide(n+'-inputs.json',a/(n+'-inputs.json'))
    deps=list((paired/'obj'/n/'dependencies').glob('*.json'))
    assert len(deps)==receipt['targets'][n]['tu']
    for dep in deps:provide('game-fields/obj/'+n+'/dependencies/'+dep.name,dep)
objects=list((paired/'obj/game').glob('*.obj'))
assert len(objects)==60
for p in objects:provide('game-fields/obj/game/'+p.name,p)
