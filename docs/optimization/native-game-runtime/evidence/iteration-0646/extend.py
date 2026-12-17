from pathlib import Path
import hashlib,json
e=Path(__file__).parent
d=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0646')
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
prior=json.loads(get(641,'stand.json'))
probe=apply(probe,prior['probe'])
script=apply(get(636,'map.c'),prior['map'])
row=get(628,'row.c').rstrip()+'\n'+prior['row']
pre=json.loads(get(644,'stand.json'))
edits=json.loads((e/'stand.json').read_bytes())
for name,data in [('probe',probe),('map',script),('row',row)]:
    path=name+'.c'
    assert pin((data.rstrip()+'\n').encode())==pre['origin'][name]
    data=apply(data,pre[name])
    assert pin((data.rstrip()+'\n').encode())==edits['origin'][name]
    put(path,apply(data,edits[name]))
