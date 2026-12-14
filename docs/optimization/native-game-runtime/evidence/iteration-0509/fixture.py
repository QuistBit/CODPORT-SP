from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0509')
ev=Path('docs/optimization/native-game-runtime/evidence')
s=w/'candidate-src'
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
part('g_cod1_actor_registry.inc',64,65)
part('g_cod1_actor_registry.inc',274,278)
part('g_cod1_actor_registry.inc',804,815)
part('g_cod1_actor_locomotion_resources.inc',633,735)
part('g_cod1_actor_locomotion_resources.inc',781,854)
put('motion.inc',b'\n'.join(parts))
name='g_cod1_actor_locomotion_resources.inc'
raw=(h/name).read_bytes()
start=raw.index(b'static unsigned ActorPredictionMask(')
end=raw.index(b'/* Private stack output only.',start)
refs.append([name,start,end,'offset',pin(raw[start:end])])
put('trace.inc',raw[start:end])
put('parts.json',(json.dumps(refs,indent=1)+'\n').encode())
prior=ev/'iteration-0472'
source=(prior/'g_cod1_actor_ground6.h').read_bytes().replace(b'\r\n',b'\n')
assert pin(source)==json.loads((prior/'MANIFEST.json').read_bytes())['files']['g_cod1_actor_ground6.h']
put('g_cod1_actor_ground6.h',source)
prior=ev/'iteration-0473'
area='g_cod1_actor_motion_area.h'
source=(prior/area).read_bytes().replace(b'\r\n',b'\n')
assert pin(source)==json.loads((prior/'MANIFEST.json').read_bytes())['files'][area]
put(area,source)
rows=json.loads((w/'REFERENCE.json').read_bytes())['cases']
lines=[str(len(rows))]
for r in rows:
    a,m,b=r['before'],r['motion'],r['after']
    v=[r['time']==0,17000+r['time'],m['clock'][0],a['mode'],m['mode'],r['mask'],*a['origin'],a['yaw'],
        *a['cells'],*m['cells'],*b['cells'],*r['root'],*r['life'],*r['input'],*r['output'],*r['local'],
        r['old_count'],r['new_count'],m['flags'],b['flags'],b['ground'],'notify' in r['calls'],'link' in r['calls']]
    for key in ('initial','physics','refresh'):
        v.append(len(r[key]))
        for t in r[key]:v+=sum(t['q'],[])+[144,t['mask']]+t['response']
    v.append(r['team_state'][0])
    for key,pc in [('team','0x20011ee3'),('other','0x20011c9a')]:
        assert r[key+'_state'][1:]==r['output'][:3]
        q=[a for a in r['areas'] if a[0]==pc]
        assert len(q)<=1
        v.append(len(q))
        if q:v.extend([*q[0][2],*q[0][3],2048,q[0][1]])
    lines.append(' '.join(str(int(x)) for x in v))
put('vectors.txt',('\n'.join(lines)+'\n').encode())
