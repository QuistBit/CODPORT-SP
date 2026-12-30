/* A transferred row outlives its Actor. Its entity reference is an
 * allocation identity, never an Actor authorization. No placement, script
 * publication, clock, notification, eviction or live conversion here. */
typedef struct {
 cod1ActorBankOwner_t bank;
 cod1ActorLease_t source;
 unsigned slot;
 uint64_t generation,identity,record,tree;
 int now;
 cod1DObjBuild_t build;
} C1BodyBind;
static int BodyModelFree(const cod1SpatialActorKey_t*key){
 cod1DObjFree_t v={0};
 v.version=COD1_DOBJ_VERSION;v.bytes=sizeof(v);v.key=*key;
 return trap_Cod1DObjFree(&v)==COD1_DOBJ_OK;
}
static int BodyAllocationHeld(const GscEntityRef*ref){
 unsigned i;
 if(cod1MapTrees.retained)for(i=0;i<C1MAP_BODY_COUNT;i++){
  const C1GARecord*r=cod1MapTrees.body+i;
  if(r->used&&ActorRefEqual(ref,&r->lease.entity))return 1;
 }
 return 0;
}
/* Closing a GAME allocation also prevents a later bind while the entity
 * is still inuse. Only the exact row may revoke the pending or ready key.
 * A failed free keeps the key for a retry. */
static int BodyModelRetire(unsigned i){
 C1BodyModel*b=cod1MapTrees.models+i;
 const C1GARecord*r=cod1MapTrees.body+i;
 const GscEntityRef*ref=&r->lease.entity;
 int ok,outer=b->busy;
 if(outer==2)return 0;
 if(b->key.lease&&(!r->used||!r->notify||b->bank!=cod1MapTrees.generation||
    b->tree!=r->notify->ownerIdentity||ref->epoch!=b->key.epoch||
    ref->slot!=b->key.slot||ref->generation!=b->key.generation))return 0;
 cod1MapTrees.closed[i]=1;
 if(outer)b->cancelled=1;
 if(!b->key.lease)return 1;
 b->busy=2;
 ok=BodyModelFree(&b->key);
 b->busy=outer;
 if(ok){
  memset(b,0,sizeof(*b));
  if(outer){b->busy=outer;b->cancelled=1;}
 }
 return ok;
}
static int BodyAllocationRetire(const GscEntityRef*ref){
 unsigned i;
 if(cod1MapTrees.retained)for(i=0;i<C1MAP_BODY_COUNT;i++){
  const C1GARecord*r=cod1MapTrees.body+i;
  if(r->used&&ActorRefEqual(ref,&r->lease.entity))return BodyModelRetire(i);
 }
 return 1;
}
static int BodyMapClose(void){
 unsigned i;
 if(!cod1MapTrees.ready)return 1;
 /* A synchronous owner may still need to undo a partially built object.
  * Fail before retiring the Session or freeing any bank storage. */
 if(cod1MapTrees.moving){cod1MapTrees.cancelled=1;return 0;}
 for(i=0;i<C1MAP_BODY_COUNT;i++)if(cod1MapTrees.models[i].busy){
  cod1MapTrees.models[i].cancelled=1;return 0;
 }
 cod1MapTrees.closing=1;
 for(i=0;i<C1MAP_BODY_COUNT;i++)if(cod1MapTrees.models[i].key.lease&&!BodyModelRetire(i))return 0;
 return 1;
}
static int BodyModelSource(const C1BodyBind*q){
 const C1GARecord*r;
 const GscEntityRef*ref=&q->source.entity;
 const gentity_t*e;
 if(q->slot>=C1MAP_BODY_COUNT||!q->generation||cod1MapTrees.generation!=q->generation||
    cod1MapTrees.closing||cod1MapTrees.closed[q->slot]||cod1MapTrees.moving||cod1MapReview||cod1ActorLookOperation.busy||!cod1MapTrees.retained||
    !G_Cod1ActorPlacedMapDataCurrent(&q->bank,C1GA_COUNT-1)||q->bank.epoch!=ref->epoch||
    !cod1EntityReady||!cod1EntityActive||level.spawning||q->now!=level.time||
    !G_Cod1ActorReserveSettled()||!G_Cod1EntitySameAllocation(ref)||
    cod1ActorByEntity[ref->slot]||cod1SentientByEntity[ref->slot]||AmmoCandidateOwned(ref))return 0;
 r=cod1MapTrees.body+q->slot;e=g_entities+ref->slot;
 return r->used&&r->nodes&&r->names&&r->notify&&q->identity&&q->identity==r->notify->ownerIdentity&&
    q->record==r->revision&&!memcmp(&q->source,&r->lease,sizeof(r->lease))&&
    ActorMapSlotMatches(cod1MapTrees.other+q->slot+1)&&
    cod1MapTrees.other[q->slot+1].revision==q->tree&&cod1MapTrees.other[q->slot+1].live&&
    !e->client&&!e->r.bmodel&&!e->r.linked&&!e->r.contents&&!e->s.solid&&
    (e->r.svFlags&SVF_NOCLIENT)&&!(e->r.svFlags&(SVF_CASTAI|SVF_BOT));
}
static int BodyModelBind(const C1BodyBind*in,int(*current)(void*),void*ctx){
 C1BodyBind q;
 C1BodyModel*b;
 cod1DObjSummary_t result={0};
 cod1DObjBuild_t request;
 int ok,rc;
 if(!in||!current||ActorGenericPrivate(in,sizeof(*in)))return 0;
 memcpy(&q,in,sizeof(q));
 if(q.slot>=C1MAP_BODY_COUNT)return 0;
 b=cod1MapTrees.models+q.slot;
 if(b->busy){b->cancelled=1;return 0;}
 if(b->key.lease||!BodyModelSource(&q)||q.build.animationTree||!q.build.modelCount||
    q.build.key.lease||q.build.key.epoch||q.build.key.slot||q.build.key.generation||
    q.build.version!=COD1_DOBJ_VERSION||q.build.bytes!=sizeof(q.build))return 0;
 b->busy=1;
 if(current(ctx)!=1||b->cancelled||memcmp(&q,in,sizeof(q))||!BodyModelSource(&q)||
    cod1ActorSerial==UINT64_MAX||cod1ActorSerial<q.source.serial){
  memset(b,0,sizeof(*b));return 0;
 }
 /* Consume a fresh serial even on failure. The Actor's stale key must
  * never acquire cancellation authority over this model. */
 b->key=ActorSpatialKey(&q.source);b->key.lease=++cod1ActorSerial;
 b->bank=q.generation;b->tree=q.identity;
 request=q.build;request.key=b->key;
 rc=trap_Cod1DObjBuild(&request,&result);
 ok=rc==COD1_DOBJ_OK&&!b->cancelled&&result.topologySerial&&
    result.bytes==sizeof(result)&&result.version==COD1_DOBJ_VERSION&&
    BodyModelSource(&q)&&current(ctx)==1&&!b->cancelled&&
    !memcmp(&q,in,sizeof(q))&&BodyModelSource(&q);
 if(ok){b->model=result;b->busy=0;return 1;}
 b->busy=2;
 /* A failed cleanup stays reserved for an explicit, exact-key retry. */
 if(rc!=COD1_DOBJ_OK||!b->key.lease||BodyModelFree(&b->key))memset(b,0,sizeof(*b));
 else{b->busy=0;b->cancelled=1;}
 return 0;
}
