from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0638')
ev=Path('docs/optimization/native-game-runtime/evidence')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__!='verify' and not (w/name).exists():(w/name).write_bytes(data)
    assert (w/name).read_bytes()==data,name
def emitted(n,f):
    p=ev/('iteration-%04d'%n)
    raw=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p/'MANIFEST.json').read_bytes())['files'][f]
    return raw
def old(n,f):return json.loads(emitted(n,f))
base=w.parent/'iteration-0634'
stock=w.parent/'iteration-0636'
prior=old(634,'BUILD_INPUTS.json')
approved=old(636,'BUILD_INPUTS.json')
assert approved['source']['before']==prior['source']['after']
assert list(approved['source']['changes'])==['src/game/gsc_host/g_cod1_actor_script_fields.inc']
assert old(637,'ENTRY.json')['failed']['script_line']==541
assert (base/'named.c').read_bytes().replace(b'\r\n',b'\n')+b'\n'==emitted(634,'named.c')
assert (base/'DEFS.json').read_bytes()==emitted(520,'DEFS.json')
put('DEFS.json',(base/'DEFS.json').read_bytes())
known=old(520,'BUILD_INPUTS.json')['generated']
for f in ['table.inc','read.inc']:assert pin((base/f).read_bytes())==known[f]
assert (base/'register.inc').read_bytes()==emitted(600,'register.inc')
body=(stock/'candidate-src/src/game/gsc_host/g_cod1_map_items.inc').read_text('utf-8-sig')
assert (base/'interaction.inc').read_text('utf-8-sig') in body
for f in ('selected','checked'):
    row=prior['named']['tagged' if f=='selected'else 'tagsafe']['inherited']
    assert len(row)==3
    for name,p in row.items():
        assert pin((base/f/name).read_bytes())==p
        assert p==prior['item_components'][f]['objects'][name]
oldpeers=old(634,'selected.json')
assert len(oldpeers)==56
peers={}
for path,mark in oldpeers.items():
    if path.startswith('game-fields'):
        mark=approved['game']['rebuilt'][Path(path).name]
        path='../iteration-0636/'+path
    assert pin((w/path).read_bytes())==mark
    peers[path]=mark
assert sum('0636/'in f for f in peers)==3
put('peers.json',(json.dumps(peers,indent=2,sort_keys=True)+'\n').encode())
put('peers.rsp',('\n'.join('"'+n+'"' for n in sorted(peers))+'\n').encode())
print('fixtures',len(peers),list(row))
clone=emitted(634,'named.c')
where=b'e->r.linked=qfalse;unlinks++;break;}'
assert clone.count(where)==1
put('fixture.c',clone.replace(where,b'e->r.linked=qfalse;unlinks++;unlink_reply(e);break;}'))
