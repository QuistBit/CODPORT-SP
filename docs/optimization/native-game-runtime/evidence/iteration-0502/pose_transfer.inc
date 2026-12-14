/* Synchronous private GAME source. No VM, model, resource, trace or other
 * provider may run inside the scan. Use the existing allocation and tree. */
static C1PoseRow*PoseReserve(C1PoseTable*t,unsigned ordinal,const GscEntityRef*ref){
 unsigned prior;
 C1PoseRow*r;
 if(ordinal>=C1POSE_COUNT||!ref->generation||ref->epoch!=t->epoch||ref->slot>=MAX_GENTITIES)return NULL;
 prior=t->index[ref->slot];
 if(prior<C1POSE_COUNT&&t->rows[prior].stamp==t->stamp&&t->rows[prior].entity.slot==ref->slot)return NULL;
 r=t->rows+ordinal;
 if(r->stamp==t->stamp)return NULL;
 t->index[ref->slot]=(unsigned char)ordinal;
 r->stamp=t->stamp;r->entity=*ref;
 ++t->count;return r;
}
static int PoseCollect(C1PoseTable*t,uint64_t serial,int now){
 const cod1ActorBankOwner_t*b=&cod1GenericMapOwner;
 unsigned i;
 if(!serial||now<0||now!=level.time||!cod1EntityActive||!cod1EntityReady||level.spawning||level.restarted||
    !cod1MapTrees.generation||cod1MapTrees.moving||cod1MapTrees.closing||cod1MapTrees.poseBusy||
    cod1MapReview||cod1DisplacedReview||cod1ActorLookOperation.busy||!G_Cod1ActorReserveSettled()||
    !G_Cod1ActorPlacedMapDataCurrent(b,C1GA_COUNT-1))return 0;
 t->stamp=serial;t->epoch=b->epoch;t->generation=cod1MapTrees.generation;t->now=now;t->count=0;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  const cod1ActorRecord_t*a=cod1Actors+i;
  const cod1ActorLease_t*l=&cod1ActorXAnim[i].lease;
  C1PoseRow*r;
  if(a->activation<0){if(l->serial)return 0;continue;}
  if(!a->nativeDataInitialized||a->modelBusy||a->modelMethodBusy||a->spatial.busy||a->dobj.busy||
     l->actorIndex!=i||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorMapTreeForLease(l)||
     BodyAllocationHeld(&a->owner))return 0;
  r=PoseReserve(t,i,&a->owner);
  if(!r)return 0;
  /* Same six words as ActorProneRead, without copying unrelated nodes. */
  memcpy(r->cells,a->nativeData.actor.zeroCells+3,sizeof(r->cells));
 }
 for(i=0;i<C1MAP_BODY_COUNT;i++){
  const C1GARecord*g=cod1MapTrees.body+i;
  const C1BodyModel*m=cod1MapTrees.models+i;
  C1BodyPoseKey k;
  C1PoseRow*r;
  if(!g->used||cod1MapTrees.detached[i]){
   if(cod1MapTrees.pose[i].phase||m->key.lease||m->busy)return 0;
   continue;
  }
  if(!g->notify)return 0;
  k.bank=*b;k.entity=g->lease.entity;k.slot=i;k.generation=t->generation;
  k.identity=g->notify->ownerIdentity;k.record=g->revision;k.tree=cod1MapTrees.other[i+1].revision;
  k.model=m->key.lease;k.topology=m->model.topologySerial;k.now=now;
  if(!BodyPoseOwner(&k,C1BODY_POSE_READY))return 0;
  r=PoseReserve(t,COD1_ACTOR_CAPACITY+i,&k.entity);
  if(!r)return 0;
  memcpy(r->cells,cod1MapTrees.pose[i].cells,sizeof(r->cells));
 }
 return 1;
}
/* Issue a new serial even for aborted work. Stale index bytes then need no
 * clearing. Do not copy or replace the published side on an invalid source. */
int G_Cod1PublishPoseFields(int now){
 C1PoseOwner*o=&cod1MapTrees.publication;
 const C1PoseTable*cur=o->side+o->front;
 unsigned next=o->front^1;
 if(o->issued==UINT64_MAX||now!=level.time||(cur->stamp&&now<=cur->now))return 0;
 if(!PoseCollect(o->side+next,++o->issued,now))return 0;
 o->front=next;return 1;
}
/* Copy out by the exact published handle. A later source mutation alone
 * cannot modify this result. A new successful publication retires the handle. */
typedef struct {
 GscEntityRef entity;
 uint64_t generation,stamp;
 int now;
} C1PoseRead;
static int PoseReadFields(const C1PoseRead*q,uint32_t cells[6]){
 const C1PoseOwner*o=&cod1MapTrees.publication;
 const C1PoseTable*t=o->side+o->front;
 const C1PoseRow*r;
 unsigned i;
 if(!q||!cells||!ActorGoalBuffers(q,sizeof(*q),cells,24,NULL,0)||
    ActorGenericPrivate(q,sizeof(*q))||ActorGenericPrivate(cells,24)||
    !q->stamp||t->stamp!=q->stamp||t->now!=q->now||t->generation!=q->generation||
    !cod1MapTrees.ready||cod1MapTrees.closing||!cod1EntityActive||level.restarted||
    cod1MapTrees.generation!=t->generation||cod1EntityEpoch!=t->epoch||
    q->entity.epoch!=t->epoch||q->entity.slot>=MAX_GENTITIES)return 0;
 i=t->index[q->entity.slot];
 if(i>=C1POSE_COUNT)return 0;
 r=t->rows+i;
 if(r->stamp!=t->stamp||!ActorRefEqual(&q->entity,&r->entity))return 0;
 memcpy(cells,r->cells,24);
 return 1;
}
