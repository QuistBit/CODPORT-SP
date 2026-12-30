from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0488')
prev=w.parent/'iteration-0487'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0487/BUILD_INPUTS.json').read_bytes())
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
assert aggregate(before)==b['source']['after'] and len(before)==1936
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    put(root/name,t.encode())
source=Path(__file__).parent
initial=read(source/'initial_set.inc')
session=read(source/'session_set.inc')
marker='GscActorCatalogView MapSessionValidationView('
edit(v+'gsc_session_map_actor_animations.inc',
 ('hostNow,checking,cancelled,taken;','hostNow,checking,cancelled,taken,initialSetTaken;'),
 (marker,session+marker))
edit(h+'g_cod1_actor_generic_host.inc',
 (' c1XAnimTree_t other[C1MAP_OTHER_COUNT];',' c1XAnimTree_t other[C1MAP_OTHER_COUNT];\n struct {uint64_t record,tree;} projection[COD1_ACTOR_CAPACITY];'),
 (' cod1MapTrees.ready=0;',' cod1MapTrees.ready=0;memset(cod1MapTrees.projection,0,sizeof(cod1MapTrees.projection));'),
 (' o->identity=o->importedRevision=0;',' cod1MapTrees.projection[i].record=cod1MapTrees.projection[i].tree=0;\n o->identity=o->importedRevision=0;'))
t=read(base/h/'g_cod1_actor_placed_init.inc')
old=t[t.index('/* Always discard.'):t.index('/* Read-only receiver validation.')]
edit(h+'g_cod1_actor_placed_init.inc',
 (' C1MapDependency local[4],*items;',' C1MapDependency local[4],*items;\n C1GARecord empty;void*snapshot;size_t snapshotBytes;'),
 ('(a&&(ActorOverlap(p,n,a,sizeof(*a))||','(a&&(ActorOverlap(p,n,a,sizeof(*a))||ActorOverlap(p,n,a->snapshot,a->snapshotBytes)||'),
 (old,initial+'\n'))
edit(h+'g_cod1_actor_immediate_host.inc',
 ('  mapCommand=&scope;','  mapCommand=&scope;\n  if(input->method==GSC_ACTOR_ANIMATION_SET)return ActorMapInitialSet(mapCommand);'))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
