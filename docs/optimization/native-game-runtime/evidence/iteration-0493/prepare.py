from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0493')
prev=w.parent/'iteration-0490'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0490/BUILD_INPUTS.json').read_bytes())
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
marker='enum { C1MAP_BODY_COUNT=64, C1MAP_OTHER_COUNT=1+C1MAP_BODY_COUNT };'
edit(h+'g_cod1_actor_generic_host.inc',
 (marker,marker+'''
typedef struct {
 cod1SpatialActorKey_t key;
 cod1DObjSummary_t model;
 uint64_t bank,tree;
 int busy,cancelled;
} C1BodyModel;'''),
 (' C1GARecord body[C1MAP_BODY_COUNT];',''' C1GARecord body[C1MAP_BODY_COUNT];
 C1BodyModel models[C1MAP_BODY_COUNT];
 unsigned char closed[C1MAP_BODY_COUNT];
 int closing;'''),
 (' cod1MapTrees.ready=0;memset',''' memset(cod1MapTrees.models,0,sizeof(cod1MapTrees.models));
 memset(cod1MapTrees.closed,0,sizeof(cod1MapTrees.closed));
 cod1MapTrees.closing=0;
 cod1MapTrees.ready=0;memset'''))
edit(h+'g_cod1_actor_registry.inc',
 ('if ( !ActorOwnerAllowed( &ref, player ) )','if ( !ActorOwnerAllowed( &ref, player ) || BodyAllocationHeld(&ref) )'))
def boundary(name):
    t='void G_Cod1EntityMap'+name+'( void ) {'
    return t,t+'''
    if(!BodyMapClose()){G_Error("body model still owned at map boundary");return;}'''
marker='#include "g_cod1_entity_delete_runtime_actor.inc"'
k='static void ActorGenericReset(void);'
edit(h+'g_cod1_entity_host.c',
 (k,k+'''
static int BodyAllocationHeld(const GscEntityRef*);
static int BodyAllocationRetire(const GscEntityRef*);
static int BodyMapClose(void);'''),
 boundary('Begin'),boundary('End'),
 ('    ActorRetireEntity( &previous );','''    if(!BodyAllocationRetire(&previous)){G_Error("body model release refused before birth");return;}
    if(cod1EntityEpoch!=previous.epoch||cod1EntityGeneration[slot]!=previous.generation)return;
    ActorRetireEntity( &previous );'''),
 ('    ActorMotionStopOwner(&entity);','''    if(!BodyAllocationRetire(&entity)||!G_Cod1EntitySameAllocation(&entity)||
       g_entities[entity.slot].neverFree)return 0;
    ActorMotionStopOwner(&entity);'''),
 (' return !cod1MapTrees.body[q->slot].used', ' return !cod1MapTrees.closing&&!cod1MapTrees.body[q->slot].used'),
 (marker,read(source/'owner.inc')+'\n'+marker))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==3,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
