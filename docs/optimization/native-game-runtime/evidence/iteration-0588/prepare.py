from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0588')
prev=w.parent/'iteration-0587'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0587/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0589' and b['source']['after']['sha256']=='c0ba25a69f3df21e63665f3f3dfa375cef45949ae463630e563809ddb0d7ebdb'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1942
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
# Drop the E0589 failure-only observers and verify the ordinary E0588 set.
ordinary=w.parent/'iteration-0586'/'candidate-src'
refset=json.loads(prior(586,'BUILD_INPUTS.json'))['source']['after']
reference=scan(ordinary)
assert aggregate(reference)==refset==b['source']['before']==b['observed']['ordinary_candidate']
diag_files={'src/game/g_cod1_path_sight.inc','src/game/g_cod1_node_graph_stage.inc',h+'g_cod1_actor_postcohort.inc'}
assert {k for k,t in before.items() if reference.get(k)!=t}==diag_files
base=ordinary
for target in diag_files:
    assert 'E0589' not in read(base/target)
    if __name__!='verify':put(root/target,(base/target).read_bytes())
edit('src/server/sv_cod1_path_sight.inc',
 ("            if(!CM_Cod1PathBrushSight(q.start,q.end,mins,maxs,ent->r.currentOrigin,\n                ent->s.modelindex,COD1_SPATIAL_FLOOR_MASK,&result))return COD1_SPATIAL_UNAVAILABLE;",
  "            /* 44EDB0 -> 41EF80, capsule on this inline model only. The\n             * inner result is a brush or surface index plus one. The\n             * single-target service folds every nonzero index to -1. */\n            if(!CM_Cod1PathNativeSight(q.start,q.end,mins,maxs,ent->r.currentOrigin,\n                ent->s.modelindex,COD1_SPATIAL_FLOOR_MASK,&result))return COD1_SPATIAL_UNAVAILABLE;\n            if(result)result=-1;"))
revision_headers=json.loads(prior(581,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
