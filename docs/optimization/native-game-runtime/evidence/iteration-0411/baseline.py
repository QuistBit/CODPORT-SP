from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0411').resolve()
s=w/'candidate-src'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def aggregate(d):return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=aggregate({p.relative_to(s).as_posix():pin(p.read_bytes()) for p in (s/'src').rglob('*') if p.is_file()})
assert source['sha256']=='435cfb9c5da9e977d9b26a5385fd50827bcc798e4be3c70e2ed4c35190dfd8c8'
out=w/'baseline'
out.mkdir()
deps={}
for path in (w/'paired-plain/deps').glob('*.json'):
    data=json.loads(path.read_bytes())['Data']
    for name in [data['Source'],*data['Includes']]:
        p=Path(name)
        if p.is_relative_to(w):deps[p.relative_to(w).as_posix()]=pin(p.read_bytes())
for name in ['host.c','engine.c','session_fixture.inc','extracted.inc','life.inc','dispatch.inc','probe.cmd','paired-plain.txt','paired-plain/test.exe']:
    (out/Path(name).name).write_bytes((w/name).read_bytes())
data=(out/'paired-plain.txt').read_bytes()
assert data.count(b'resets=2')==7 and data.count(b'retained=0')==2
obj={'experiment':'E0413','baseline':'E0412','source':source,'inputs':len(deps),'digest':aggregate(deps),'exe':pin((out/'test.exe').read_bytes()),'result':pin(data)}
(w/'BASELINE.json').write_bytes((json.dumps(obj,indent=2)+'\n').encode())
print(obj)
