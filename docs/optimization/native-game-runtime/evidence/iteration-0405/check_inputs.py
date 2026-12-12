"""Verify E0407 private stage and exact compiled inputs against the recorded runs."""
from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0405').resolve()
s=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
source=json.loads((w/'source.json').read_bytes())
files={p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()}
assert len(files)==source['source_count']==1907
assert aggregate(files)==source['source_hash_set']
assert len(source['changed'])==3 and all(files[k]==v for k,v in source['changed'].items())
assert source['source_hash_set']['sha256']=='b374b60f62cec7f894f71c2a95c83b2a9671c9d55d8a2862a0b9234f4ab17a45'
assets=json.loads((w/'ASSETS.json').read_bytes())
for name,(n,h) in assets.items():
    assert pin((w/'vfs'/name).read_bytes())=={'bytes':n,'sha256':h}
r={'experiment':'E0407','parent':'d58d972d2f1e6c78475a2a269be6905401111013','source':source,
   'assets':assets,'original_control':'../iteration-0404/BANKS.json','compiled':{}}
for k in ['engine','plain','asan']:
    d=w/k
    data=json.loads(next((d/'deps').glob('*.json')).read_bytes())['Data']
    raw={Path(a) for a in [data['Source'],*data['Includes']]}
    def name(p):
        return p.relative_to(w).as_posix() if p.is_relative_to(w) else p.as_posix().split('/program files')[-1]
    inputs={name(p):pin(p.read_bytes()) for p in raw}
    assert len(inputs)==len(raw)
    if k=='engine':
        assert all(inputs['candidate-src/'+a]==v for a,v in source['changed'].items())
    else:
        assert all(a in inputs for a in ['fixture.c','basic.inc','spatial.inc','candidate-src/src/server/sv_cod1_dobj.inc','candidate-src/src/server/sv_cod1_shared_dobj.inc'])
        assert (w/(k+'.txt')).read_bytes()==(w/'plain.txt').read_bytes()
        assert b'PASS pointer=4' in (w/(k+'.txt')).read_bytes()
    log=(d/'compile.log').read_bytes()
    assert b'error' not in log and b'warning' not in log and b'C4013' not in log
    f='sv_world.obj' if k=='engine' else 'test.exe'
    r['compiled'][k]={'file':f,'artifact':pin((d/f).read_bytes()),'dependencies':len(inputs),
                      'all_inputs':aggregate(inputs),'local_count':sum(p.is_relative_to(w) for p in raw),
                      'log':pin(log)}
    (d/'inputs.json').write_bytes(json.dumps(inputs,sort_keys=True,indent=2).encode())
    print(k,len(inputs),r['compiled'][k]['local_count'],r['compiled'][k]['artifact']['sha256'])
assert r['compiled']['plain']['all_inputs']==r['compiled']['asan']['all_inputs']
r['component']={a:pin((w/a).read_bytes()) for a in ['fixture.c','basic.inc','spatial.inc','plain.txt','asan.txt']}
(w/'BUILD_INPUTS.json').write_bytes((json.dumps(r,indent=2)+'\n').encode())
