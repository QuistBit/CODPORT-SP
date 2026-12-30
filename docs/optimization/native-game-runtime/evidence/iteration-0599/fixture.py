from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0599')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
skip={'g_spawn','g_cod1_entity_host','gsc_fixture','gsc_session'}
for name,prefix in [('objects',''),('base-objects','../iteration-0598/')]:
    obj=w/prefix/'game-fields/obj/game'
    objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
    assert len(objs)==56
    put(name+'.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
    put(name+'.rsp',('\n'.join('"'+prefix+'game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())

d=Path('docs/optimization/native-game-runtime/evidence')
inp=(w.parent/'iteration-0512'/'support.inc').read_bytes()
stamp=(d/'iteration-0512'/'BUILD_INPUTS.json').read_bytes().replace(b'\r\n',b'\n')
assert pin(stamp)==json.loads((d/'iteration-0512'/'MANIFEST.json').read_bytes())['files']['BUILD_INPUTS.json']
assert pin(inp)==json.loads(stamp)['generated']['support.inc']
put('support.inc',inp)
