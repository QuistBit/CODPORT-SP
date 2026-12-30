from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0551')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
objs=[obj/'gsc_native_imports.obj']
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
evidence=Path('docs/optimization/native-game-runtime/evidence')
grid=w.parent/'iteration-0550'/'grid.inc'
assert pin(grid.read_bytes())['sha256']==json.loads((evidence/'iteration-0550/GRID.json').read_bytes())['synthetic_sizes']
put('grid.inc',grid.read_bytes())
record=json.loads((evidence/'iteration-0549/BUILD_INPUTS.json').read_bytes())
prior=w.parent/'iteration-0549/plain'
for k in ('probe.obj','gsc_session.obj'):
    assert pin((prior/k).read_bytes())==record['components']['plain']['objects'][k]
