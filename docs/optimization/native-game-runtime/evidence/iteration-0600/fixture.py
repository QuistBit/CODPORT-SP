from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0600')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
skip={'g_spawn','g_cod1_entity_host','g_items'}
for name,prefix in [('objects',''),('base-objects','../iteration-0599/')]:
    obj=w/prefix/'game-fields/obj/game'
    objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
    assert len(objs)==57
    put(name+'.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
    put(name+'.rsp',('\n'.join('"'+prefix+'game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())

t=(w/'candidate-src/src/game/gsc_host/g_cod1_map_items.inc').read_text('utf-8-sig')
f=t[t.index('static int GscMapItemInteraction('):t.index('static int GscMapItemRegistration(')]
assert f in (w.parent/'iteration-0599/candidate-src/src/game/gsc_host/g_cod1_map_items.inc').read_text('utf-8-sig')
put('interaction.inc',f.encode())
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
        raw=raw.replace(b"'wire-plain'",b"'base','plain'").replace(b'wire-asan',b'asan').replace(b'.strip())',b'.strip(),flush=True)')
    put(name,raw)
