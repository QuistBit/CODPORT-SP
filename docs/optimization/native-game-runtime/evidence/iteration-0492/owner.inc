/* Storage component for a detached, unlinked, empty hull. No replacement
 * of an existing body, placement, notification, frame or rendering grant.
 * The external owner must bind this exact array to map and entity cleanup. */
typedef struct {
 cod1SpatialActorKey_t key;
 cod1DObjSummary_t model;
 uint64_t bank,tree;
 int busy,cancelled;
} C1BodyModel;
typedef struct {
 cod1ActorBankOwner_t bank;
 cod1ActorLease_t source;
 unsigned slot;
 uint64_t generation,identity,record,tree;
 int now;
 cod1DObjBuild_t build;
} C1BodyBind;
static C1BodyModel bodyModels[C1MAP_BODY_COUNT];
static int BodyModelFree(const cod1SpatialActorKey_t*key){
 cod1DObjFree_t v={0};
 v.version=COD1_DOBJ_VERSION;v.bytes=sizeof(v);v.key=*key;
 return trap_Cod1DObjFree(&v)==COD1_DOBJ_OK;
}
static int BodyModelDrop(unsigned slot,uint64_t bank,uint64_t identity,const GscEntityRef*ref){
 C1BodyModel*b;
 if(slot>=C1MAP_BODY_COUNT||!ref||!identity||!bank)return 0;
 b=bodyModels+slot;
 if(!b->key.lease||b->bank!=bank||b->tree!=identity||ref->epoch!=b->key.epoch||
    ref->slot!=b->key.slot||ref->generation!=b->key.generation||b->busy==2)return 0;
 if(b->busy){b->cancelled=1;return BodyModelFree(&b->key);}
 b->busy=2;
 if(!BodyModelFree(&b->key)){b->busy=0;return 0;}
 memset(b,0,sizeof(*b));return 1;
}
static int BodyModelSource(const C1BodyBind*q){
 const C1GARecord*r;
 const GscEntityRef*ref=&q->source.entity;
 const gentity_t*e;
 if(q->slot>=C1MAP_BODY_COUNT||!q->generation||cod1MapTrees.generation!=q->generation||
    cod1MapTrees.moving||cod1MapReview||cod1ActorLookOperation.busy||!cod1MapTrees.retained||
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
 b=bodyModels+q.slot;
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
 if(rc!=COD1_DOBJ_OK||BodyModelFree(&b->key))memset(b,0,sizeof(*b));
 else{b->busy=0;b->cancelled=1;}
 return 0;
}
