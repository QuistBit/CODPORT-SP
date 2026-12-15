from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0518')
old=w.parent/'iteration-0458'
ev=Path('docs/optimization/native-game-runtime/evidence')
prior=json.loads((ev/'iteration-0458/BUILD_INPUTS.json').read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def aggregate(mapping):return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
products={}
for name in ['renderer','botlib','splines','ui']:
    src=json.loads((old/(name+'-inputs.json')).read_bytes())
    assert aggregate(src)==prior['targets'][name]['revision_aware_inputs']
    for k,t in src.items():
        assert pin((w/'candidate-src'/k).read_bytes())==t,k
    if name!='ui':
        products[name]=(old/'pair/obj'/name/(name+'.lib')).resolve()
assert all(k.is_file() for k in products.values())
reuse={k:pin(v.read_bytes()) for k,v in products.items()}
script=ev/'iteration-0101/build_proposal_game.py'
assert pin(script.read_bytes())==prior['inputs']['build_proposal_game.py']
if __name__!='verify':
    (w/'LINK_INPUTS.json').write_bytes((json.dumps(reuse,indent=2)+'\n').encode())
    source=script.read_text(encoding="utf-8-sig")
    mark='if name not in ("game",): continue'
    assert source.count(mark)==1 and source.count('    products = {}')==1
    source=source.replace(mark,'if name != "wolf": continue').replace('    products = {}','    products = dict(linked)')
    linked=dict(products)
    exec(compile(source,str(script),'exec'))
else:assert reuse==json.loads((w/'LINK_INPUTS.json').read_bytes())
