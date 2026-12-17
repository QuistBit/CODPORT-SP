from pathlib import Path
import hashlib,json
e=Path(__file__).parent
d=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0636')
data=json.loads((e/'probe_delta.json').read_bytes())
assert data["source"]=='iteration-0632/probe.c'
p=d/data['source']
before=p.read_bytes().replace(b'\r\n',b'\n')
assert json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]==dict(bytes=len(before),sha256=hashlib.sha256(before).hexdigest())
lines=before.decode('utf-8-sig').rstrip().splitlines()
limit=len(lines)
assert limit==data['before']
for left,right,body in data['edits']:
    assert 0<=left<=right<=limit
    lines[left:right]=body
    limit=left
assert len(lines)==data['after']
after=('\n'.join(lines)+'\n').encode()
p=w/'probe.c'
if __name__=='__main__' and not p.exists():
    with p.open('xb') as f:f.write(after)
assert p.read_bytes()==after
print('controller probe',len(data['edits']),len(after),hashlib.sha256(after).hexdigest())
