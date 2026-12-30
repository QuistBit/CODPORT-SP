from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0549')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'gsc_fixture','gsc_session'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==58
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
assert pin((w/'numeric.bin').read_bytes())==json.loads((w/'ORIGINAL.json').read_bytes())['records']
