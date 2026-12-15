from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0541')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'g_spawn','g_cod1_entity_host','g_items'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==57
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
p=Path('docs/optimization/native-game-runtime/evidence/iteration-0520')
def prior(name):
    raw=(p/name).read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p/'MANIFEST.json').read_bytes())['files'][name]
    return raw
known=json.loads(prior('BUILD_INPUTS.json'))['generated']
put('DEFS.json',prior('DEFS.json'))
for name in ['table.inc','read.inc','receive.py']:
    raw=(w.parent/'iteration-0520'/name).read_bytes()
    assert pin(raw)==known[name]
    if name=='receive.py':
        raw=raw.replace(b'wire-plain',b'plain').replace(b'wire-asan',b'asan').replace(b'.strip())',b'.strip(),flush=True)')
    put(name,raw)
assert pin((w/'authored.inc').read_bytes())['sha256']==json.loads((w/'MAPS.json').read_bytes())['fixtures']
