/* Include in g_cod1_entity_host.c immediately before g_cod1_actor_placed_init.inc.
 * No clocks, no visit writes, no callbacks from the borrowed INIT scope. */
typedef struct {
 cod1ActorLease_t lease;
 EntityVisit prior;
 int frame,tick,actorCounter,sentientCounter,ownerOpen;
 unsigned seen;
} M37Stamp;
static M37Stamp m37Stamps[COD1_ACTOR_CAPACITY];
static void M37Placed(const cod1ActorLease_t*l,int now){
 M37Stamp q={0},*old;
 if(!l||l->kind!=COD1_ACTOR_LEASE_ACTOR||!l->serial||!l->entity.epoch||
    l->entity.epoch!=cod1EntityEpoch||l->entity.slot>=MAX_GENTITIES||
    l->actorIndex>=COD1_ACTOR_CAPACITY||now!=level.time||
    l->entity.generation!=cod1EntityGeneration[l->entity.slot])return;
 old=m37Stamps+l->actorIndex;
 if(old->lease.entity.epoch==l->entity.epoch&&old->lease.serial==l->serial)return;
 q.lease=*l;q.frame=level.framenum;q.tick=now;q.prior=entityVisits[l->entity.slot];
 q.actorCounter=cod1ActorCounter;q.sentientCounter=cod1SentientCounter;
 *old=q;
}
/* Use only inside the frame owner, plus a once-per-frame end summary. */
void M37Visit(const gentity_t*e,int point,int ai){
 unsigned i;
 if(point<1||point>5||(point==5?e!=NULL:e==NULL))return;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  M37Stamp*q=m37Stamps+i;
  const cod1ActorLease_t*l=&q->lease;
  unsigned slot=l->entity.slot,bit=1u<<point;
  const cod1ActorRecord_t*a;
  EntityVisit mark;
  int same,valid;
  int32_t due=0;
  if(!l->serial||l->entity.epoch!=cod1EntityEpoch||q->frame!=level.framenum||q->tick!=level.time||
     slot>=MAX_GENTITIES||(e&&e!=g_entities+slot)||(q->seen&bit))continue;
  if(point==1)q->ownerOpen=1;
  if(point>1&&point<5&&!q->ownerOpen)continue;
  if(point==4)q->ownerOpen=0;
  q->seen|=bit;
  mark=entityVisits[slot];
  same=cod1EntityGeneration[slot]==l->entity.generation;
  valid=same&&cod1EntityReady&&!level.spawning&&!level.restarted&&ActorLeaseValid(l);
  a=valid?cod1Actors+i:NULL;
  if(a&&!a->nativeDataInitialized){a=NULL;valid=0;}
  if(a)memcpy(&due,&a->nativeData.entity.cell01a4,4);
  G_Printf("[M37] t=%d frame=%d slot=%u epoch=%llu gen=%u serial=%llu at=%d seen=%x prior=%d,%u,%d mark=%d,%u,%d same=%d valid=%d counts=%d,%d,%d,%d due=%d handler=%u ai=%d next=%d task=%d queue=%u open=%d\n",
    q->tick,q->frame,slot,(unsigned long long)l->entity.epoch,l->entity.generation,
    (unsigned long long)l->serial,point,q->seen,q->prior.frame,q->prior.generation,q->prior.vacant,
    mark.frame,mark.generation,mark.vacant,same,valid,q->actorCounter,q->sentientCounter,
    cod1ActorCounter,cod1SentientCounter,due,a?(unsigned)a->nativeData.entity.cell01a8:0u,
    ai,a?g_entities[slot].nextthink:0,a?(int)a->scriptedController.initTask:0,
    a?(unsigned)a->critical.command_count:0u,q->ownerOpen);
 }
}
