from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0598')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'gsc_fixture','g_cod1_entity_host','g_spawn'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==57
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())

ev=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((ev/'iteration-0594/BUILD_INPUTS.json').read_bytes())
data=json.loads((w/'source.json').read_bytes())
assert data['before']==b['source']['after']
assert sorted(data['changes'])==['src/game/gsc_host/g_cod1_actor_weapon_fields.inc','src/game/gsc_host/g_cod1_entity_host.c']
# All other production objects and VM inputs are common between the two probes.
for path in sorted((obj/'dependencies').glob('*.json')):
    unit=json.loads(path.read_bytes())['Data']
    hits=[]
    for f in [unit['Source']]+unit['Includes']:
        if any(f.lower().endswith(k.replace('/','\\')) for k in data['changes']):hits.append(f)
    if hits:assert Path(unit['Source']).name=='g_cod1_entity_host.c'
