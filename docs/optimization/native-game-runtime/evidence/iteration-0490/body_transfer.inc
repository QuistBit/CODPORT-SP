/* Private compiled-map storage only. A caller must separately authenticate
 * conversion, the vacant position and the lifetime of every external reader.
 * This pre-DObj branch cannot retire a model or dispatch an event. */
typedef struct {
 cod1ActorBankOwner_t bank;
 cod1ActorLease_t lease;
 uint64_t generation,identity,runtime,catalog,tree,record;
 unsigned slot;
 int now;
} C1MapBodyMove;
typedef struct {
 C1MapInitialSnapshot source;
 C1ActorXAnim owner;
 c1XAnimTree_t empty;
} C1MapBodySnapshot;

static int ActorMapBodyReady(const C1MapBodyMove*q){
 unsigned i=q->lease.actorIndex;
 const cod1ActorRecord_t*a;
 const C1ActorXAnim*o;
 const C1GARecord*r;
 const c1XAnimTree_t*t,*empty;
 if(q->slot>=C1MAP_BODY_COUNT||i>=COD1_ACTOR_CAPACITY||q->lease.kind!=COD1_ACTOR_LEASE_ACTOR||
    !q->identity||!q->runtime||!q->catalog||!q->generation||q->generation!=cod1MapTrees.generation||
    q->now!=level.time||level.spawning||!cod1EntityReady||!cod1EntityActive||
    !G_Cod1ActorPlacedMapDataCurrent(&q->bank,C1GA_COUNT-1)||
    cod1NativeAnimEnabled||cod1NativeDObjEnabled||cod1ActorLookOperation.busy||
    cod1GenericOperation.cancelled||cod1GenericLookBusy||cod1ActorReserve.owner||
    !G_Cod1ActorReserveSettled()||!ActorLeaseValid(&q->lease)||
    !(t=ActorMapTreeForLease(&q->lease)))return 0;
 a=cod1Actors+i;o=cod1ActorXAnim+i;r=cod1GenericActors+i;empty=cod1MapTrees.other+1+q->slot;
 if(a->alive||!a->nativeDataInitialized||!a->dataInitialized||a->modelBusy||a->modelMethodBusy||
    a->dobj.busy||a->dobj.present||a->spatial.busy||a->turretMount.mounted||cod1FaceFrames[i].selected||
    o->importChecked||o->importedRevision||o->commandBaseValid||o->closureBaseValid||
    !r->used||!r->nodes||!r->notify||!r->names||r->detachedMG||r->tick!=q->now||
    memcmp(&r->lease,&q->lease,sizeof(r->lease))||r->runtime!=q->runtime||r->catalog!=q->catalog||
    r->notify->nameCount||r->notify->serial||r->notify->ownerIdentity!=q->identity||o->identity!=q->identity||
    !q->record||q->record!=r->revision||q->record!=cod1MapTrees.projection[i].record||
    !q->tree||q->tree!=t->revision||q->tree!=cod1MapTrees.projection[i].tree||
    !ActorReserveProjection(r)||!t->live||t->live!=t->high||t->freeHead||!t->rows||
    t->revision>=UINT64_MAX-1||t->serverPoseRevision>=UINT64_MAX-1)return 0;
 return !cod1MapTrees.body[q->slot].used&&!cod1MapTrees.body[q->slot].nodes&&
    ActorMapSlotMatches(empty)&&!empty->live&&!empty->high&&!empty->freeHead&&!empty->capacity&&
    !empty->rows&&empty->slots!=t->slots&&empty->serial<UINT64_MAX-t->high;
}

static int ActorMapBodyTransfer(const C1MapBodyMove*input,int(*current)(void*),void*ctx){
 C1MapBodyMove q;
 C1MapSetReview check={0};
 C1MapBodySnapshot*s;
 C1GARecord*r;
 C1ActorXAnim*o;
 c1XAnimTree_t*dst;
 unsigned i,j;
 int live,ok=0;
 if(cod1MapTrees.moving){cod1MapTrees.cancelled=1;return 0;}
 if(!input||!current||cod1MapReview||ActorGenericPrivate(input,sizeof(*input)))return 0;
 memcpy(&q,input,sizeof(q));
 if(!ActorMapBodyReady(&q))return 0;
 i=q.lease.actorIndex;r=cod1GenericActors+i;o=cod1ActorXAnim+i;
 dst=cod1MapTrees.other+1+q.slot;
 s=malloc(sizeof(*s));if(!s)return 0;
 memcpy(&s->source.actor,cod1Actors+i,sizeof(s->source.actor));
 memcpy(&s->source.entity,g_entities+q.lease.entity.slot,sizeof(s->source.entity));
 memcpy(&s->source.graph,r,sizeof(*r));memcpy(&s->owner,o,sizeof(*o));memcpy(&s->empty,dst,sizeof(*dst));
 check.snapshot=s;check.snapshotBytes=sizeof(*s);check.items=check.local;check.capacity=4;
 if(!C1XAnimStart(&check.tx,&o->tree)||!ActorMapReviewRows(&check,r,0))goto done;
 cod1MapTrees.moving=1;cod1MapTrees.cancelled=0;cod1MapReview=&check;
 live=current(ctx)==1&&!cod1MapTrees.cancelled;
 cod1MapReview=NULL;cod1MapTrees.moving=cod1MapTrees.cancelled=0;
 if(!live||memcmp(input,&q,sizeof(q))||!ActorMapBodyReady(&q)||
    memcmp(&s->source.actor,cod1Actors+i,sizeof(s->source.actor))||
    memcmp(&s->source.entity,g_entities+q.lease.entity.slot,sizeof(s->source.entity))||
    !ActorGenericReadOwnerCurrent(r,&s->source.graph,q.identity)||
    memcmp(o,&s->owner,sizeof(*o))||memcmp(dst,&s->empty,sizeof(*dst))||
    !ActorMapReviewRows(&check,r,1))goto done;

 /* The storage follows the entity. Revisions and handle histories belong
  * to the header address. Never recycle a body handle across map reload. */
 *dst=s->owner.tree;
 dst->revision=s->empty.revision+1;dst->serverPoseRevision=s->empty.serverPoseRevision+1;
 if(s->empty.serial){
  dst->serial=s->empty.serial;
  for(j=1;j<=dst->high;j++)dst->rows[j].generation=++dst->serial;
 }
 o->tree=s->empty;
 o->tree.revision=s->owner.tree.revision;o->tree.serial=s->owner.tree.serial;
 o->tree.serverPoseRevision=s->owner.tree.serverPoseRevision;
 cod1MapTrees.body[q.slot]=*r;
 ++cod1MapTrees.retained;
 r->nodes=NULL;r->names=NULL;r->notify=NULL;
 ActorMapTreeUnbind(i,q.lease.serial,&q.lease.entity);
 ActorGenericRetire(i,&q.lease.entity);
 ok=1;
done:
 C1XAnimDiscard(&check.tx);if(check.items!=check.local)free(check.items);
 free(s);return ok;
}
