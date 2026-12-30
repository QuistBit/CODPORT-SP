from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0476')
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
for start,end in ((37,37),(39,41),(161,168),(377,386)):
    part('g_cod1_entity_host.c',start,end)
part('../g_spawn.c',53,55)
for start,end in ((1,250),(288,291),(396,400),(500,523),(525,534)):
    part('g_cod1_actor_registry.inc',start,end)
part('g_cod1_actor_spatial.inc',6,12)
part('g_cod1_actor_dobj.inc',6,55)
part('g_cod1_actor_xanim.inc',1,24)
part('g_cod1_actor_generic_host.inc',1,24)
part('g_cod1_actor_generic_host.inc',50,50)
part('g_cod1_actor_generic_host.inc',54,54)
part('g_cod1_actor_generic_host.inc',154,160)
put('registry.inc',b'\n'.join(parts))
parts=[]
def server(file,*ranges):
    for start,end in ranges:part('../../server/'+file,start,end)
server('sv_game.c',(68,74))
server('sv_cod1_spatial.inc',(5,14),(23,23),(42,46),(74,82))
server('sv_cod1_dobj_pool.h',(9,12),(25,34),(37,45),(73,78))
server('sv_cod1_dobj.inc',(5,5),(9,99))
server('sv_cod1_script_playback.inc',(4,34))
server('sv_cod1_dobj.inc',(109,155),(157,204),(229,231),(233,235),(623,662))
put('server.inc',b'\n'.join(parts))
put('parts.json',(json.dumps(refs,indent=1)+'\n').encode())
rows=json.loads((w/'REFERENCE.json').read_bytes())['cases']
lines=[str(len(rows))]
for r in rows:
    v=[r['cap'],*r['player'],r['slot'],len(r['dist']),r['tree'],*r['row']]
    for j,pos in enumerate(r['origins']):
        v.extend([int(j in r['empty']),*pos,r['dist'][j] if j<len(r['dist']) else 0])
    lines.append(' '.join(map(str,v)))
put('vectors.txt',('\n'.join(lines)+'\n').encode())
