/* Private storage consumer only. The reader must independently establish
 * that this exact old owner is no longer read from GAME. A frame return,
 * a publication request or a snapshot number is not such a guarantee. */
typedef struct {
 cod1ActorBankOwner_t bank;
 cod1ActorLease_t displaced,survivor;
 unsigned slot;
 uint64_t generation,oldIdentity,oldGraph,oldTree,identity,graph,tree,model,topology;
 int now;
} C1BodyRelease;
static int BodyReleaseValid(const C1BodyRelease*q){
 unsigned i=q->survivor.actorIndex,j=q->slot;
 const C1BodyModel*m;
 const C1GARecord*d,*r;
 const C1ActorXAnim*owner;
 const c1XAnimTree_t*old,*live;
 const GscEntityRef*ref=&q->survivor.entity;
 if(i>=COD1_ACTOR_CAPACITY||j>=C1MAP_BODY_COUNT||!q->generation||!q->identity||
    !q->oldIdentity||q->oldIdentity==q->identity||!q->model||!q->topology||
    cod1MapTrees.closing||!cod1MapTrees.ready||!cod1MapTrees.retained||
    cod1MapTrees.generation!=q->generation||cod1MapTrees.closed[j]||cod1MapTrees.detached[j]||
    cod1MapReview||cod1DisplacedReview||cod1GenericOperation.busy||cod1ActorLookOperation.busy||
    cod1NativeAnimEnabled||cod1NativeDObjEnabled||!cod1EntityActive||!cod1EntityReady||
    level.time!=q->now||level.spawning||level.restarted||cod1ActorReserve.owner||
    !G_Cod1ActorReserveSettled()||!G_Cod1ActorPlacedMapDataCurrent(&q->bank,C1GA_COUNT-1)||
    q->bank.epoch!=ref->epoch||!G_Cod1EntitySameAllocation(ref)||!BodyMemberAt(j,ref)||
    cod1ActorByEntity[ref->slot]||cod1SentientByEntity[ref->slot]||
    cod1Actors[i].activation>=0||cod1GenericActors[i].used)return 0;
 m=cod1MapTrees.models+j;r=cod1MapTrees.body+j;d=cod1MapTrees.deferred+i;
 owner=cod1ActorXAnim+i;old=&owner->tree;live=cod1MapTrees.other+1+j;
 return !owner->lease.serial&&!owner->identity&&!m->busy&&!m->cancelled&&
  m->key.lease==q->model&&m->model.topologySerial==q->topology&&
  m->key.slot==ref->slot&&m->key.epoch==ref->epoch&&m->key.generation==ref->generation&&
  m->bank==q->generation&&m->tree==q->identity&&
  d->used&&d->nodes&&d->notify&&d->names&&!d->notify->nameCount&&!d->notify->serial&&
  r->used&&r->nodes&&r->notify&&r->names&&d->nodes!=r->nodes&&d->notify!=r->notify&&d->names!=r->names&&
  d->revision==q->oldGraph&&r->revision==q->graph&&
  d->notify->ownerIdentity==q->oldIdentity&&r->notify->ownerIdentity==q->identity&&
  !memcmp(&d->lease,&q->displaced,sizeof(d->lease))&&!memcmp(&r->lease,&q->survivor,sizeof(r->lease))&&
  old->revision==q->oldTree&&live->revision==q->tree&&ActorMapSlotMatches(old)&&ActorMapSlotMatches(live)&&
  old->live&&live->live&&old->rows&&live->rows&&old->rows!=live->rows&&old->slots!=live->slots&&
  old->revision<UINT64_MAX-1&&old->serverPoseRevision<UINT64_MAX-1;
}
static int BodyReleaseDeferred(const C1BodyRelease*input,
 int(*switched)(const C1BodyRelease*,void*),void*ctx){
 C1BodyRelease key;
 C1GARecord*d;
 int ok;
 if(cod1MapTrees.moving){cod1MapTrees.cancelled=1;return 0;}
 if(!input||!switched||ActorGenericPrivate(input,sizeof(*input)))return 0;
 memcpy(&key,input,sizeof(key));
 if(!BodyReleaseValid(&key))return 0;
 cod1MapTrees.moving=1;cod1MapTrees.cancelled=0;
 ok=switched(input,ctx)==1&&!cod1MapTrees.cancelled;
 cod1MapTrees.moving=cod1MapTrees.cancelled=0;
 if(!ok||memcmp(input,&key,sizeof(key))||!BodyReleaseValid(&key))return 0;
 d=cod1MapTrees.deferred+key.survivor.actorIndex;
 ActorMapDropRows(&cod1ActorXAnim[key.survivor.actorIndex].tree);
 ActorGenericFreeOwned(d);
 memset(d,0,sizeof(*d));
 return 1;
}
