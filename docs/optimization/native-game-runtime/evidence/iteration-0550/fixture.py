from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0550')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
objs=[obj/'gsc_native_imports.obj']
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
assert pin((w/'grid.inc').read_bytes())['sha256']==json.loads((w/'GRID.json').read_bytes())['synthetic_sizes']
