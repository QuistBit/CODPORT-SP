from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0500')
ev=Path('docs/optimization/native-game-runtime/evidence')
s=w.parent/'iteration-0499/candidate-src'
h=s/'src/game/gsc_host'
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
def text(p):return p.read_text(encoding='utf-8-sig')
def prior(n,f):
    p=ev/f'iteration-{n:04d}'/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(d)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return d.decode()
def span(name,a,b):return b''.join((h/name).read_bytes().splitlines(keepends=True)[a-1:b])
put('registry.inc',span('g_cod1_actor_registry.inc',1,171))
cmd=prior(472,'probe.cmd').replace('iteration-0472','iteration-0500').replace('iteration-0469','iteration-0499')
put('probe.cmd',cmd.encode())
data=json.loads((w/'REFERENCE.json').read_bytes())
rows=data['samples']+data['denied']
pair=data['pair']
rows.append(dict(pair['first'],time=pair['later_time'],output=pair['later']))
lines=[]
for j,row in enumerate(rows):
    args=[j,row['time'],int(159 in row['services']),int(158 in row['services']),*row['cells'],*row['after'],*row['output']]
    lines.append(' '.join(map(str,args)))
put('vectors.txt',('\n'.join(lines)+'\n').encode())
