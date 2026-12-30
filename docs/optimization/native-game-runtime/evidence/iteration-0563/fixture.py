from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0563')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'gsc_fixture','gsc_session','g_cod1_entity_host','g_client','g_spawn','g_trigger'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==54
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())

host='src/game/gsc_host/g_cod1_map_items.inc'
candidate=(w/'candidate-src'/host).read_text(encoding='utf-8')
base=(w.parent/'iteration-0562/candidate-src'/host).read_text(encoding='utf-8')
def region(s):
    return s[s.index('static int GscMapItemFieldClassify'):s.index('static int GscMapItemSelect')]
assert region(candidate).startswith(region(base))
put('field_group.inc',region(candidate).encode())
