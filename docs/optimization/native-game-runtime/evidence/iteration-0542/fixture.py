from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0542')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'g_spawn','g_cod1_entity_host','g_mover','g_main'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==56
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
samples=json.loads((w/'MAPS.json').read_bytes())['samples']
assert len(samples)==13
def vec(v):return '{'+','.join(str(x) for x in v)+'}'
data=['{%d,%d,%s,%s,%s},'%(m,f,vec(o),vec(lo),vec(hi)) for m,f,o,lo,hi in samples]
put('samples.inc',('\n'.join(data)+'\n').encode())
