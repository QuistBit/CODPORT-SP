from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0477')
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
for start,end in ((1,24),(50,50),(54,59),(63,63),(77,78),(310,323),(878,882)):
    part('g_cod1_actor_generic_host.inc',start,end)
part('g_cod1_actor_xanim.inc',1,24)
part('g_cod1_actor_xanim.inc',94,166)
for start,end in ((1,20),(94,117),(570,576)):
    part('g_cod1_actor_reserve.inc',start,end)
part('g_cod1_actor_generic_host.inc',154,160)
put('registry.inc',b'\n'.join(parts))
put('parts.json',(json.dumps(refs,indent=1)+'\n').encode())
