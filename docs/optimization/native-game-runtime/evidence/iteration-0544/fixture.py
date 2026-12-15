from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0544')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'gsc_fixture','gsc_session','g_cod1_entity_host','g_client','g_spawn'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==55
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
info=json.loads((w/'MAPS.json').read_bytes())
rows=info['input']
assert len(rows)==93 and [i for i,x in enumerate(rows) if not x[2]]==[4]
put('mapping.inc',(','.join(str(r[1]) for r in rows)+'\n').encode())
