from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0532')
e=Path('docs/optimization/native-game-runtime/evidence')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
for n in (521,522):
    prev=w.parent/f'iteration-0{n}'
    results=json.loads((e/prev.name/'BUILD_INPUTS.json').read_bytes())['components']['plain']
    local=json.loads((prev/'plain-inputs.json').read_bytes())
    assert pin(json.dumps(local,sort_keys=True,separators=(',',':')).encode())==results['inputs']
    for name in ['map.c','life.c','probe.c','observer.inc','samples.inc']:
        assert pin((prev/name).read_bytes())==local[prev.name+'/'+name]
    assert pin((prev/'plain.txt').read_bytes())==results['output']
    print(n,results['output'])
