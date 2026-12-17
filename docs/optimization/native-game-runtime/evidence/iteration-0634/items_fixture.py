from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0634')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
ev=Path('docs/optimization/native-game-runtime/evidence')
def emitted(n,f):
    p=ev/('iteration-%04d'%n)/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw
older=json.loads(emitted(632,'BUILD_INPUTS.json'))
replay=json.loads(emitted(624,'REBUILT.json'))
current=json.loads((w/'GAME.json').read_bytes())
def peers(k,data):
    select=Path('..')/('iteration-%04d'%k) if k!=634 else Path()
    rows={}
    prefix=Path('../iteration-0624/rebuilt/obj/game')
    changed=data['rebuilt']
    for file in sorted((w/prefix).glob('*.obj')):
        if file.stem in ('g_spawn','g_cod1_entity_host','g_items','g_trigger'):continue
        rel=(select/'game-fields/obj/game' if file.name in changed else prefix)/file.name
        key=pin((w/rel).read_bytes())
        if file.name in changed:assert key==changed[file.name]
        else:assert key==pin(file.read_bytes())
        rows[rel.as_posix()]=key
    assert len(rows)==56 and len([n for n in rows if 'fields/'in n])==3
    name=('stock' if k==632 else 'selected')
    put(name+'.json',(json.dumps(rows,indent=2,sort_keys=True)+'\n').encode())
    put(name+'.rsp',('\n'.join('"'+n+'"' for n in sorted(rows))+'\n').encode())
peers(632,older['game'])
peers(634,current)
t=(w/'candidate-src/src/game/gsc_host/g_cod1_map_items.inc').read_text('utf-8-sig')
f=t[t.index('static int GscMapItemInteraction('):t.index('static int GscMapItemRegistration(')]
assert f in (w.parent/'iteration-0632/candidate-src/src/game/gsc_host/g_cod1_map_items.inc').read_text('utf-8-sig')
put('interaction.inc',f.encode())
entry=emitted(600,'register.inc')
assert entry.decode('utf-8-sig').strip() in t
put('register.inc',entry)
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
        raw=raw.replace(b"'wire-plain'",b"'stock','selected'").replace(b'wire-asan',b'checked').replace(b'.strip())',b'.strip(),flush=True)')
    put(name,raw)
