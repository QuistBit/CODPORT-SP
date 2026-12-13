"""E0437 isolated GAME proposal. Apply only to the pinned prior candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0435')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0434/candidate-src'
stage=w/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
source=index(base)
assert aggregate(source)['sha256']=='1fbab070158fbffe8cf5c22135062677e996486000c7f92055705677cb40afc0'
if not stage.exists() and __name__!='verify':shutil.copytree(base,stage)
def change(name,pairs):
    p=Path('src')/name
    data=(base/p).read_bytes()
    for before,after in pairs:
        old=before.encode()
        if old not in data:old=old.replace(b'\n',b'\r\n')
        assert data.count(old)==1,(name,before[:50],data.count(old))
        data=data.replace(old,after.encode())
    if __name__=='verify':assert (stage/p).read_bytes()==data
    else:(stage/p).write_bytes(data)
def body(k):return (e/k).read_text(encoding="utf-8-sig").rstrip()
change('game/bg_cod1_entity_link_math.h',[
    ('Original45130/45280/45670 empty-tag row-affine semantics.', 'Parent, local and world transforms for linked entities.'),
    ('#endif',body('transform.inc')+'\n#endif')])
change('game/gsc_host/g_cod1_entity_links.inc',[
    ('float child[12],frame[12],inverse[12],local[12];','float frame[12],local[12];'),
    (''' if(!C1EL_Frame(parentBefore.r.currentOrigin,parentBefore.r.currentAngles,frame))goto done;
 if(q.explicit_offsets){if(!C1EL_Frame(q.origin,q.angles,local))goto done;}
 else if(!C1EL_Frame(g_entities[q.child.slot].r.currentOrigin,g_entities[q.child.slot].r.currentAngles,child)||!C1EL_Inverse(frame,inverse)||!C1EL_Multiply(child,inverse,local))goto done;''',
    ''' if(!C1EL_Parent(parentBefore.r.currentOrigin,parentBefore.r.currentAngles,0,NULL,frame))goto done;
 if(!C1EL_Bind(frame,q.explicit_offsets,
     q.explicit_offsets?q.origin:childBefore.r.currentOrigin,
     q.explicit_offsets?q.angles:childBefore.r.currentAngles,local,NULL))goto done;'''),
    ('!C1EL_Frame(g_entities[parent.slot].r.currentOrigin,g_entities[parent.slot].r.currentAngles,frame)',
     '!C1EL_Parent(g_entities[parent.slot].r.currentOrigin,g_entities[parent.slot].r.currentAngles,0,NULL,frame)')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
