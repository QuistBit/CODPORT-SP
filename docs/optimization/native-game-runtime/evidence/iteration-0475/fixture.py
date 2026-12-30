from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0475')
ev=Path('docs/optimization/native-game-runtime/evidence')
s=w.parent/'iteration-0469/candidate-src'
h=s/'src/game/gsc_host'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
parts=[]
refs=[]
def part(file,start,end):
    p=h/file
    chunk=b''.join(p.read_bytes().splitlines(keepends=True)[start-1:end])
    refs.append([file,start,end,pin(chunk)])
    parts.append(chunk)
for start,end in ((1,250),(288,291),(331,362)):
    part('g_cod1_actor_registry.inc',start,end)
put('registry.inc',b'\n'.join(parts))
put('parts.json',(json.dumps(refs,indent=1)+'\n').encode())
rows=json.loads((w/'REFERENCE.json').read_bytes())['cases']
lines=[str(len(rows))]
for r in rows:
    m=r['marks']
    v=[r['mode'],r['flag'],*r['input'],*r['saved'],int('sample' in r),*r.get('sample',r['saved']),
       r['slot'],*m[0][5:7],*m[7][5:8],r['lookup']]
    for j in range(3):
        for k in ('before','team','actor'):
            p=r[k][j]
            v.extend([*p[:2],p[3],*p[5:10],p[10]+1,p[14]])
    lines.append(' '.join(map(str,v)))
put('vectors.txt',('\n'.join(lines)+'\n').encode())
