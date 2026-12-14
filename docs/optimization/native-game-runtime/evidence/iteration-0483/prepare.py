from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0483')
prev=w.parent/'iteration-0481'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0481/BUILD_INPUTS.json').read_bytes())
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
marker='static int ActorOrdinaryClockOwner(const C1GARecord*);'
edit(h+'g_cod1_actor_generic_host.inc',
 (marker,'''/* Compiled map storage only. The first 32 trees use the ordinary GAME
 * Actor headers. Keep the extra tree separate from the 64 body positions.
 * Indices below address source ordinals, never compact VM node numbers. */
enum { C1MAP_BODY_COUNT=64, C1MAP_OTHER_COUNT=1+C1MAP_BODY_COUNT };
static struct {
 c1XAnimTree_t other[C1MAP_OTHER_COUNT];
 uint64_t generation;
 int ready;
} cod1MapTrees;
static int ActorMapTreeStorage(const void*p,size_t n){
 unsigned i;
 if(!p||!n||!cod1MapTrees.ready)return 0;
 if(ActorOverlap(p,n,&cod1MapTrees,sizeof(cod1MapTrees))||
    ActorOverlap(p,n,cod1ActorXAnim,sizeof(cod1ActorXAnim)))return 1;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++)if(ActorXAnimStoragePrivate(i,p,n))return 1;
 for(i=0;i<C1MAP_OTHER_COUNT;i++){
  const c1XAnimTree_t*t=cod1MapTrees.other+i;
  if(ActorOverlap(p,n,t->slots,t->count*sizeof(*t->slots))||
     (t->rows&&ActorOverlap(p,n,t->rows,(t->capacity+1)*sizeof(*t->rows))))return 1;
 }
 return 0;
}
static void ActorMapTreesReset(void){
 unsigned i;
 cod1MapTrees.ready=0;
 for(i=0;i<C1MAP_OTHER_COUNT;i++)C1XAnimDestroy(cod1MapTrees.other+i);
}
static int ActorMapSlotMatches(const c1XAnimTree_t*t){
 return t->slots&&t->defs==cod1GenericDefinitions&&t->topology==&cod1GenericTopology&&
  t->count==C1GA_COUNT&&cod1GenericTopology.count==C1GA_COUNT&&
  t->revision!=UINT64_MAX&&t->serverPoseRevision!=UINT64_MAX&&t->serial!=UINT64_MAX;
}
/* Caller has just checked the registry. Never ask an external provider
 * while publishing this bank or committing an Actor reservation. */
static int ActorMapSlotBind(const cod1ActorLease_t*l){
 C1ActorXAnim*o=cod1ActorXAnim+l->actorIndex;
 if(o->lease.serial||o->identity||o->tree.live||o->tree.rows||!ActorMapSlotMatches(&o->tree)||
    !G_Cod1EntitySameAllocation(&l->entity)||!ActorLeaseRecordsValid(l))return 0;
 o->lease=*l;return 1;
}
static int ActorMapTreeReserve(const cod1ActorLease_t*l){
 if(!cod1GenericMapOwner.program)return !cod1MapTrees.ready;
 return cod1MapTrees.ready&&cod1GenericMapOwner.epoch==l->entity.epoch&&ActorMapSlotBind(l);
}
static const c1XAnimTree_t*ActorMapTreeForLease(const cod1ActorLease_t*l){
 const C1ActorXAnim*o;
 if(!cod1MapTrees.ready||!cod1GenericMapOwner.program||!l||l->actorIndex>=COD1_ACTOR_CAPACITY||
    l->entity.epoch!=cod1GenericMapOwner.epoch||!G_Cod1EntitySameAllocation(&l->entity)||
    !ActorLeaseRecordsValid(l))return NULL;
 o=cod1ActorXAnim+l->actorIndex;
 return !memcmp(l,&o->lease,sizeof(*l))&&ActorMapSlotMatches(&o->tree)?&o->tree:NULL;
}
static void ActorMapTreeUnbind(unsigned i,uint64_t serial,const GscEntityRef*entity){
 C1ActorXAnim*o=cod1ActorXAnim+i;
 c1XAnimTree_t*t=&o->tree;
 if(!cod1MapTrees.ready||!serial||o->lease.serial!=serial||!ActorRefEqual(entity,&o->lease.entity))return;
 ActorReserveRetire(i);
 if(t->high)memset(t->slots,0,t->count*sizeof(*t->slots));
 free(t->rows);t->rows=NULL;t->capacity=t->live=t->high=t->freeHead=0;
 /* Preserve row serials across reuse. Invalidate even an empty transaction. */
 if(t->revision!=UINT64_MAX)++t->revision;
 if(t->serverPoseRevision!=UINT64_MAX)++t->serverPoseRevision;
 o->identity=o->importedRevision=0;
 o->importChecked=o->closureBaseValid=o->commandBaseValid=0;
 memset(&o->lease,0,sizeof(o->lease));
}
static int ActorMapTreesPrepare(void){
 unsigned i,n=0,m=0;
 if(cod1MapTrees.ready||cod1MapTrees.generation==UINT64_MAX||cod1NativeAnimEnabled||
    cod1GenericEpoch||cod1GenericReceipt||cod1GenericMapOwner.program)return 0;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  C1ActorXAnim*o=cod1ActorXAnim+i;
  if(o->tree.slots||o->identity||o->lease.serial||cod1GenericActors[i].used)return 0;
 }
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  c1XAnimTree_t*t=&cod1ActorXAnim[i].tree;
  if(!C1XAnimInit(t,cod1GenericDefinitions,&cod1GenericTopology))goto fail;
  n++;
  if(!ActorMapSlotMatches(t))goto fail;
 }
 for(i=0;i<C1MAP_OTHER_COUNT;i++){
  c1XAnimTree_t*t=cod1MapTrees.other+i;
  if(!C1XAnimInit(t,cod1GenericDefinitions,&cod1GenericTopology))goto fail;
  m++;
  if(!ActorMapSlotMatches(t))goto fail;
 }
 /* The current spawn path may already have reserved BSP owners. Attach
  * only to exact live allocations. Ordinary later births bind at reserve. */
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  const cod1ActorRecord_t*a=cod1Actors+i;
  cod1ActorLease_t l={0};
  if(a->activation<0)continue;
  l.entity=a->owner;l.serial=a->serial;l.actorIndex=i;
  l.sentientIndex=a->sentientIndex;l.kind=COD1_ACTOR_LEASE_ACTOR;
  if(!ActorMapSlotBind(&l))goto fail;
 }
 ++cod1MapTrees.generation;cod1MapTrees.ready=1;return 1;
fail:
 while(m)C1XAnimDestroy(cod1MapTrees.other+--m);
 while(n)ActorXAnimRetire(--n);
 return 0;
}
'''+marker),
 ('if(ActorOverlap(p,n,&cod1GenericMGMap,','if(ActorMapTreeStorage(p,n)||ActorOverlap(p,n,&cod1GenericMGMap,'),
 ('ActorFaceBonesRetire(index);ActorXAnimRetire(index);','ActorFaceBonesRetire(index);if(!cod1MapTrees.ready)ActorXAnimRetire(index);'),
 (' ActorSharedDObjReset();',' ActorSharedDObjReset();\n ActorMapTreesReset();'),
 ('return b&&b->program&&b->epoch&&b->epoch==cod1EntityEpoch','return cod1MapTrees.ready&&b&&b->program&&b->epoch&&b->epoch==cod1EntityEpoch'),
 ('if(b){cod1GenericMapOwner=*b;cod1GenericMapPeer=peer;}','''if(b){
  if(!ActorMapTreesPrepare()){
   cod1GenericTopology.count=0;C1AGO14_Retire(&cod1GenericSourceOrder);
   memset(cod1GenericDefinitions,0,sizeof(cod1GenericDefinitions));
   memset(cod1GenericNames,0,sizeof(cod1GenericNames));
   goto done;
  }
  cod1GenericMapOwner=*b;cod1GenericMapPeer=peer;
 }'''))
first='static void ActorRetireActor( uint32_t index ) {'
edit(h+'g_cod1_actor_registry.inc',
 (first,'''static int ActorMapTreeReserve(const cod1ActorLease_t*);
static int ActorMapTreeStorage(const void*,size_t);
static void ActorMapTreeUnbind(unsigned,uint64_t,const GscEntityRef*);
'''+first),
 ('    ActorGenericRetire(index,&a->owner);','    ActorMapTreeUnbind(index,a->serial,&a->owner);\n    ActorGenericRetire(index,&a->owner);'),
 ('    if ( !ActorArguments( entity, sizeof( *entity ), out, sizeof( *out ), error, size ) ) return 0;','''    if ( !ActorArguments( entity, sizeof( *entity ), out, sizeof( *out ), error, size ) ||
         ActorMapTreeStorage(entity,sizeof(*entity)) || ActorMapTreeStorage(out,sizeof(*out)) ||
         ActorMapTreeStorage(error,size) ) return 0;'''),
 ('        ActorControllerFresh((uint32_t)ai,lease.serial);','''        if(!ActorMapTreeReserve(&lease)){
            ActorRetireActor((uint32_t)ai);
            EntityError(error,size,"compiled Actor tree reservation refused");return 0;
        }
        ActorControllerFresh((uint32_t)ai,lease.serial);'''),
 ('    lease = *input;\n    if ( !ActorLeaseValid( &lease ) ) { EntityError( error, size, "actor retirement','    if(ActorMapTreeStorage(error,size))return 0;\n    lease = *input;\n    if ( !ActorLeaseValid( &lease ) ) { EntityError( error, size, "actor retirement'))
edit(h+'g_cod1_actor_xanim.inc',
 ('if (!cod1NativeAnimEnabled || !record || !record->used || !record->notify ||','if (cod1GenericMapOwner.program || !cod1NativeAnimEnabled || !record || !record->used || !record->notify ||'))
edit(h+'g_cod1_actor_placed_init.inc',
 (' GscActorCatalogView a,b;',''' GscActorCatalogView a,b;
 const c1XAnimTree_t*tree;
 uint64_t generation=cod1MapTrees.generation,revision,pose;
 const uint16_t*slots;'''),
 (' a=G_Cod1MapReceiverView(&bank,input,runtime,now,current,ctx,0,lease.serial);',''' tree=ActorMapTreeForLease(&lease);if(!tree)return 0;
 revision=tree->revision;pose=tree->serverPoseRevision;slots=tree->slots;
 a=G_Cod1MapReceiverView(&bank,input,runtime,now,current,ctx,0,lease.serial);'''),
 ('!ActorGoalLease(&owner,&after)||memcmp(&lease,&after,sizeof(lease)))return 0;','''!ActorGoalLease(&owner,&after)||memcmp(&lease,&after,sizeof(lease))||
    generation!=cod1MapTrees.generation||ActorMapTreeForLease(&after)!=tree||
    tree->revision!=revision||tree->serverPoseRevision!=pose||tree->slots!=slots)return 0;'''))
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1936 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==b['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes),indent=2)+'\n').encode())
print(aggregate(after))
