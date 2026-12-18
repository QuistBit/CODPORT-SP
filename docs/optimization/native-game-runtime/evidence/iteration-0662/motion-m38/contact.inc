/* Private E0654 diagnostic. No writes to registry, actors, entities or timers.
 * Returns possible implications, never an assignment or dispatch grant. */
typedef struct {
 cod1ActorLease_t lease;
 float origin[3];
 int team;
} M38Member;
typedef struct {
 M38Member row[36];
 uint64_t completion,serialLimit;
 unsigned actors,players,occupied,possibleReverse;
 uint32_t mask;
 float minActorXY2,playerXY2;
 uint32_t ground,hit,request[3],velocity[3],count,flags,path,mode,alternate;
 int far,empty53330,shortMotionInputs;
} M38Result;
static int M38Pose(const GscEntityRef*ref,float out[3]){
 uint32_t bits[3];int i;
 if(!ActorObservationCurrentPose(ref,bits))return 0;
 memcpy(out,bits,12);
 for(i=0;i<3;i++)if(!isfinite(out[i])||fabsf(out[i])>131072.f)return 0;
 return 1;
}
static int M38Collect(const M37Stamp*q,const gentity_t*e,int ai,M38Result*z){
 cod1ActorPoolSnapshot_t p;
 const cod1ActorLease_t*l=&q->lease;
 const cod1ActorRecord_t*a;
 const uint32_t*b;
 unsigned i,j;
 float self[3];
 memset(z,0,sizeof(*z));
 if(!q->ownerOpen||q->seen!=14||q->frame!=level.framenum||q->tick!=level.time||
    q->tick<=0||!cod1EntityReady||level.spawning||level.restarted||ai!=1||
    l->entity.epoch!=cod1EntityEpoch||!l->serial||l->kind!=COD1_ACTOR_LEASE_ACTOR||
    l->actorIndex>=32||l->sentientIndex>=36||l->entity.slot>=MAX_GENTITIES||
    e!=g_entities+l->entity.slot||!ActorLeaseValid(l)||!e->inuse||e->client||
    e->s.number!=(int)l->entity.slot||e->health<=0||e->aiInactive||e->nextthink||e->think||
    e->tagParent||cod1EntityLinks[l->entity.slot].parent.epoch||
    (q->prior.frame==q->frame&&q->prior.generation==l->entity.generation&&!q->prior.vacant)||
    entityVisits[l->entity.slot].frame!=q->frame||entityVisits[l->entity.slot].vacant||
    entityVisits[l->entity.slot].generation!=l->entity.generation)return 1;
 a=cod1Actors+l->actorIndex;
 if(!a->dataInitialized||!a->nativeDataInitialized||!a->alive||!a->placedInitAttempted||
    !a->positionPostinit||!a->scriptedController.entered||!a->scriptedController.initialized||
    a->scriptedController.invalid||a->scriptedController.actorSerial!=l->serial||
    !a->scriptedController.initTask||a->scriptedController.selectionSerial||
    a->critical.command_count||a->critical.top||a->critical.stack[0]!=4||
    a->turretMount.currentTop||a->turretMount.currentStack[0]!=4||
    a->nativeData.entity.cell01a8!=2||a->nativeData.entity.cell01a4!=(uint32_t)q->tick)return 2;
 if(q->actorCounter!=-1||q->sentientCounter!=-1||
    !G_Cod1ActorReadPool(&p,NULL,0)||p.actorRetirementCounter!=-1||
    p.sentientRetirementCounter!=-1||p.playerReserved!=1||p.actorReserved>32||
    p.sentientReserved!=p.actorReserved+1)return 3;
 z->serialLimit=cod1ActorSerial;
 if(!M38Pose(&l->entity,self))return 4;
 z->far=z->empty53330=1;z->minActorXY2=-1.f;
 for(i=0;i<36;i++){
  const cod1SentientRecord_t*s=cod1Sentients+i;
  M38Member*r=z->row+i;
  cod1ActorLease_t*k=&r->lease;
  const gentity_t*g;
  volatile float dx,dy,dz,d2;
  double xy;
  if(s->activation!=p.sentientActivation[i])return 5;
  if(s->activation<0)continue;
  if(!ActorPerceptionMemberLease(s,k)||k->sentientIndex!=i||k->entity.epoch!=cod1EntityEpoch||
     !k->serial||k->serial>z->serialLimit||!k->entity.generation||k->entity.slot>=MAX_GENTITIES||
     !M38Pose(&k->entity,r->origin))return 6;
  for(j=0;j<i;j++)if(z->row[j].lease.serial&&(z->row[j].lease.serial==k->serial||
     z->row[j].lease.entity.slot==k->entity.slot))return 7;
  r->team=s->defaults.team;g=g_entities+k->entity.slot;
  if(!g->inuse||g->s.number!=(int)k->entity.slot)return 8;
  z->occupied++;
  dx=(float)((double)r->origin[0]-self[0]);dy=(float)((double)r->origin[1]-self[1]);
  dz=(float)((double)r->origin[2]-self[2]);xy=(double)dy*dy+(double)dx*dx;d2=(float)xy;
  if(k->kind==COD1_ACTOR_LEASE_PLAYER){
   if(k->entity.slot||cod1ActorByEntity[0]||!level.clients||g->client!=level.clients||
      !g->client||g->client->pers.connected!=CON_CONNECTED||
      !(z->completion=G_Cod1MapSightLife(&k->entity,k->serial)))return 9;
   z->players++;z->playerXY2=d2;
  }else{
   unsigned index=k->actorIndex;
   const cod1ActorRecord_t*peer;
   if(k->kind!=COD1_ACTOR_LEASE_ACTOR||index>=32||!k->entity.slot||g->client||
      (z->mask&(1u<<index)))return 10;
   peer=cod1Actors+index;
   if(!peer->nativeDataInitialized||!peer->dataInitialized||
      memcmp(peer->nativeData.entity.origin,r->origin,12))return 11;
   z->actors++;z->mask|=1u<<index;
   if(i==l->sentientIndex){
    if(k->serial!=l->serial||index!=l->actorIndex||k->entity.slot!=l->entity.slot||
       k->entity.generation!=l->entity.generation||memcmp(self,r->origin,12))return 12;
    continue;
   }
   if(z->minActorXY2<0.f||d2<z->minActorXY2)z->minActorXY2=d2;
   if(d2>=1406.25f)z->possibleReverse|=1u<<index;
   if((double)dz*dz<6400.0&&xy<900.0)z->empty53330=0;
  }
  if(d2<1406.25f)z->far=0;
 }
 if(z->actors!=p.actorReserved||z->players!=1||z->occupied!=p.sentientReserved||
    !(z->mask&(1u<<l->actorIndex))||z->row[l->sentientIndex].lease.serial!=l->serial)return 13;
 for(i=0;i<32;i++)if(cod1Actors[i].activation!=p.actorActivation[i]||
     ((p.actorActivation[i]>=0)!=!!(z->mask&(1u<<i))))return 14;
 b=a->defaults.lifeWords;z->ground=b[6]&65535u;z->hit=b[60];z->count=b[27];
 z->flags=a->nativeData.entity.nativeEntityFlags;
 z->path=a->defaults.pathWords[(0x6f4-0x374)/4]&65535u;
 z->mode=a->defaults.allocation.cell0120;z->alternate=a->defaults.allocation.cell0134;
 memcpy(z->velocity,b+3,12);memcpy(z->request,b+11,12);
 if(!ActorContactCurrent(z->hit,&a->contacts.hit)||!ActorContactCurrent(z->ground,&a->contacts.ground))return 15;
 z->shortMotionInputs=z->ground==2046&&z->hit==2047&&!z->count&&!z->path&&
    !z->alternate&&!b[16]&&!b[17]&&!b[65]&&!(z->flags&12);
 for(i=0;i<3;i++)if(z->velocity[i]||z->request[i])z->shortMotionInputs=0;
 return 0;
}
static void M38Observe(const M37Stamp*q,const gentity_t*e,int ai){
 M38Result x,y;
 int rc=M38Collect(q,e,ai,&x);
 if(!rc&&(M38Collect(q,e,ai,&y)||memcmp(&x,&y,sizeof(x))))rc=16;
 if(rc){G_Printf("[M38] t=%d slot=%u refuse=%d grant=0\n",q->tick,q->lease.entity.slot,rc);return;}
 G_Printf("[M38] t=%d frame=%d slot=%u serial=%llu mask=%x roster=%u life=%llu playerXY2=%.9g minActorXY2=%.9g far=%d noNear=%d possibleReverse=%x ground=%u hit=%u count=%u flags=%x path=%u mode=%u alt=%u shortInputs=%d grant=0\n",
   q->tick,q->frame,q->lease.entity.slot,(unsigned long long)q->lease.serial,x.mask,x.occupied,
   (unsigned long long)x.completion,x.playerXY2,x.minActorXY2,x.far,x.empty53330,
   x.possibleReverse,x.ground,x.hit,x.count,x.flags,x.path,x.mode,x.alternate,x.shortMotionInputs);
}
