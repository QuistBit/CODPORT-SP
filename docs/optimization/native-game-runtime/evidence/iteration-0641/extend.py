from pathlib import Path
import hashlib,json
e=Path(__file__).parent
d=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0641')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def get(n,k):
    folder=d/f'iteration-{n:04d}'
    data=(folder/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(data)==json.loads((folder/'MANIFEST.json').read_bytes())['files'][k],k
    return data.decode('utf-8-sig')
def put(k,s):
    data=(s.rstrip()+'\n').encode()
    if __name__!='verify' and (not (w/k).exists() or (w/k).read_bytes()!=data):
        (w/k).write_bytes(data)
    assert (w/k).read_bytes()==data
    print(k,pin(data))
def apply(s,edits):
    for a,b in edits:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    return s
base=json.loads(get(636,'probe_delta.json'))
assert base['source']=='iteration-0632/probe.c'
lines=get(632,'probe.c').rstrip().splitlines()
limit=len(lines)
assert limit==base['before']
for left,right,body in base['edits']:
    assert 0<=left<=right<=limit
    lines[left:right]=body
    limit=left
assert len(lines)==base['after']
probe='\n'.join(lines)+'\n'
edits=json.loads((e/'stand.json').read_bytes())
put('probe.c',apply(probe,edits['probe']))
put('map.c',apply(get(636,'map.c'),edits['map']))
put('row.c',get(628,'row.c').rstrip()+'\n'+edits['row'])
