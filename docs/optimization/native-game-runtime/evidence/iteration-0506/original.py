from pathlib import Path
import json,hashlib
ev=Path('docs/optimization/native-game-runtime/evidence')
def previous(f):
    p=ev/'iteration-0504'/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(d).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return d.decode()
exec(previous('sort.py').split('def sorted_level(')[0])
r=previous('original.py')
exec(r[r.index('reference=json.'):r.index('for name,level_ref in reference.items():')])
name='pathfinder'
tables(name)
index,k=level['targets'][0][:2];a=node(k)
def f(x):return struct.unpack('<I',struct.pack('<f',x))[0]
cases=[]
for previous_node in (0,node(24),a):
 for radius in (0,-5,2,4,12.25,408.167664):
    tables(name)
    e=fresh(other)
    put(actor+0xa4,3)
    put(sent+0x40,0,node(16),0,previous_node)
    put(a+0x48,f(radius))
    go(method,other)
    assert not failed and actions==['argc','arg','secondary']
    assert vec(sent+0x40,4)==[0,a,0,a]
    value=max(4,radius) if radius else 384
    assert vec(sent+0x18,2)==[f(value),f(value*value)]
    cases.append(dict(start=0 if not previous_node else 4 if previous_node==a else 25,
        slot=k+1,radius=f(radius),values=vec(sent+0x18,2),writes=writes))
w=w.parent/'iteration-0506'
save('ORIGINAL.json',dict(game=sha(game),cases=cases))
print(len(cases),cases[0],cases[-1])
