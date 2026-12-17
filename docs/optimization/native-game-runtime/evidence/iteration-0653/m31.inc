#ifndef ActorContactCurrent
static int ActorContactCurrent(unsigned,const C1ContactOwner*);
#endif
#ifndef ActorControllerUnrouted
static int ActorControllerUnrouted(const cod1ActorRecord_t*);
#endif
static int M31Same(const cod1ActorLease_t*a,const cod1ActorLease_t*b){
 return a->serial&&a->serial==b->serial&&a->entity.epoch==b->entity.epoch&&
        a->entity.generation==b->entity.generation&&a->entity.slot==b->entity.slot&&
        a->actorIndex==b->actorIndex&&a->sentientIndex==b->sentientIndex&&a->kind==b->kind;
}
static int M31Coord(float x){return isfinite(x)&&fabsf(x)<=1000000.0f;}
/* Private E0648 projection from M25/M26/M30. No installation or writes to owners.
   Call only at the held first cursor, after f->done. Output storage is private. */
typedef struct {
 uint32_t since[4];
 int32_t friendly[4],wait;
 unsigned char cache;
} M31Suppression;
typedef struct {
 M31Suppression post;
 unsigned expired,changed;
} M31Update;
static M31Update M31Expire(const M31Suppression*pre,uint32_t now){
 M31Update u={0}; unsigned i;
 u.post=*pre;
 for(i=0;i<4;i++){
  uint32_t bits=now-pre->since[i];
  int32_t age;
  memcpy(&age,&bits,sizeof(age));
  if((pre->friendly[i]&&age>=300)||age>=pre->wait){
   u.expired|=1u<<i;
   if(pre->since[i]||u.post.cache)u.changed|=1u<<i;
   u.post.since[i]=0;u.post.cache=0;
  }
 }
 return u;
}
typedef struct {
 M31Suppression pre;
 float xyz[3],yaw,small,radius;
 uint64_t graph;
 uint32_t nearest;
 unsigned char fallback;
} M31Live;
static int M31Empty(const GscEntityRef*r){return !r->epoch&&!r->slot&&!r->generation;}
/* Include after the /0652 G_Cod1MapFirstHeld declaration.
 * Called only with a borrowed prepared row under the current controller cursor.
 * The provider additionally certifies complete lease history, dispatch and rank. */
static int M31ReadLive(const C1MCPrepared*row,int now,uint64_t frame,M31Live*out){
 const cod1ActorLease_t*l=&row->lease;
 const cod1ActorRecord_t*a;
 const cod1SentientRecord_t*s;
 const cod1ActorScriptedController_t*m;
 const C1FaceFrame*f;
 const gentity_t*e;
 unsigned i;
 if(frame!=1||!G_Cod1MapFirstHeld(row,&cod1GenericMapOwner,0)||now!=level.time||
    l->entity.epoch!=cod1EntityEpoch||!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||
    l->actorIndex>=COD1_ACTOR_CAPACITY||l->sentientIndex>=COD1_SENTIENT_CAPACITY||
    !G_Cod1EntitySameAllocation(&l->entity)||!G_Cod1ActorReserveSettled())return 0;
 a=cod1Actors+l->actorIndex;s=cod1Sentients+l->sentientIndex;
 e=g_entities+l->entity.slot;f=cod1FaceFrames+l->actorIndex;m=&a->scriptedController;
 if(!row->identity||row->identity!=f->identity||!f->done||f->open||f->count||
    f->nextNote||f->poisoned||f->tick!=now||f->frame!=frame||f->gameFrame!=level.framenum||
    !M31Same(l,&f->lease)||!ActorScriptedClockSelected(l->actorIndex)||
    !m->initialized||!m->entered||!m->initTask||m->invalid||m->resumed4||
    m->actorSerial!=l->serial||m->selectionSerial||m->currentSource||m->lastSelectionFrame||
    m->force250||a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED||cod1NormalRecords[l->actorIndex]||
    a->critical.command_count||a->critical.top||a->critical.stack[0]!=4||
    a->turretMount.currentTop||a->turretMount.currentStack[0]!=4||
    !e->inuse||e->aiInactive||e->health<=0||!a->alive||!a->dataInitialized||
    !a->nativeDataInitialized||!a->placedInitAttempted||!a->placedTargetApplied||!a->positionPostinit||
    a->defaults.allocation.cell0120!=1||a->defaults.allocation.cell0134||
    a->defaults.allocation.cell025c||a->nativeMode264||a->nativeInteraction1170||
    a->motion.active||a->motion.moving||a->motion.busy||a->goal.assigned||
    a->goal.assignment||a->goalGraphReceipt||!ActorControllerUnrouted(a)||
    a->defaults.pathWords[(0x6f4-0x374)/4]||a->rawGoalCell078f!=1||
    a->turretMount.mounted||!a->turretMount.blocker1164Known||a->turretMount.blocker1164||
    !a->turretMount.claimedNode40Known||a->turretMount.claimedNode40||
    !M31Empty(&a->grenade1164)||!M31Empty(&a->turretMount.requestedGun)||
    !M31Empty(&a->turretMount.occupiedGun)||!M31Empty(&a->favoriteEnemy10f8)||
    !M31Empty(&s->rawGoal.entityGoal)||s->rawGoal.node0040||s->rawGoal.node004c||
    !s->enemyKnown||!M31Empty(&s->enemy)||s->defaults.team!=1||
    a->defaults.lifeWords[60]!=2047u||!ActorContactCurrent(2047u,&a->contacts.hit))return 0;
 memset(out,0,sizeof(*out));
 memcpy(out->xyz,e->r.currentOrigin,12);
 if(memcmp(out->xyz,a->nativeData.entity.origin,12)||memcmp(out->xyz,s->rawGoal.position,12))return 0;
 for(i=0;i<3;i++)if(!M31Coord(out->xyz[i])||a->defaults.lifeWords[3+i])return 0;
 out->yaw=s->defaults.cell0020;out->small=a->nativeData.actor.cell074c;out->radius=s->defaults.goalradius;
 if(!M31Coord(out->yaw)||!(out->small>0)||!(out->radius>0)||
    !M31Coord(out->small)||!M31Coord(out->radius))return 0;
 for(i=0;i<4;i++){
  out->pre.since[i]=a->suppressionPlanes[i].since;
  out->pre.friendly[i]=a->suppressionPlanes[i].friendly;
 }
 out->pre.wait=a->defaults.allocation.suppressionwait;
 out->pre.cache=s->observation58;out->fallback=s->observation59;
 out->nearest=s->observation54;out->graph=s->nearestGraphReceipt;
 return out->pre.cache<=1&&out->fallback<=1;
}
/* Run immediately after a successful ActorFirstSightRead under the same borrow.
 * No acquisition, full perception, dispatch, selection or publication. */
enum {
 M31_PLANES=1,M31_CACHE=2,M31_EYE=4,M31_ROW=8,M31_BIND=16,M31_F0=32,
 M31_BEST=64,M31_OWNER=128,M31_CONTACT=256,M31_DISPATCH=512,M31_YAW=1024
};
typedef struct {
 M31Suppression pre;
 M31Update update;
 unsigned target58,old30,new30,passed,range,turret,fx,view,issued,peer;
 unsigned observer,target,si,ti;
} M31Event;
static int M31Inspect(const C1MCPrepared*r,const C1FirstSightResult*y,M31Event*z){
 C1VisibilityPlan p={0};
 cod1ActorLease_t target={0};
 const cod1ActorLease_t*l;
 const cod1ActorRecord_t*a;
 const cod1SentientRecord_t*s,*t;
 const c1per14Row_t*prior;
 c1per14Row_t expected;
 c1per14Observation_t sample={0};
 M31Live live={0};
 unsigned i,j;
 if(!r||!y||!z||!G_Cod1MapFirstHeld(r,&cod1GenericMapOwner,0))return 1;
 l=&r->lease;
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||
    l->actorIndex>=COD1_ACTOR_CAPACITY||l->sentientIndex>=COD1_SENTIENT_CAPACITY||
    !y->eye.valid||!y->eye.direction||y->eye.tick!=level.time||!M31Same(&y->eye.lease,l))return 2;
 if(!ActorVisibilityCollect(l,&p)||p.count!=1||p.now!=level.time||
    ActorVisibilityNext(&p,&target)<0||!ActorLeaseValid(&target)||
    target.kind!=COD1_ACTOR_LEASE_PLAYER||target.entity.slot||
    target.sentientIndex>=COD1_SENTIENT_CAPACITY||target.sentientIndex==l->sentientIndex)return 3;
 j=target.sentientIndex;
 a=cod1Actors+l->actorIndex;s=cod1Sentients+l->sentientIndex;t=cod1Sentients+j;
 if(!ActorVisibilityBinding(a,&target)||!isfinite(a->defaults.allocation.visibilitythreshold)||
    (unsigned)y->issued>1||(!y->issued&&y->hit)||p.queries!=a->nativeVisibilityQueriesF0||
    y->queries!=p.queries+(uint32_t)y->issued||s->observation58>1||t->observation58>1)return 4;
 prior=a->observations.row+j;expected=*prior;
 sample.time=(uint32_t)level.time;sample.sentient54=t->observation54;sample.sentient58=t->observation58;
 memcpy(sample.observerOrigin,g_entities[l->entity.slot].r.currentOrigin,12);
 memcpy(sample.targetOrigin,g_entities[target.entity.slot].r.currentOrigin,12);
 ActorSightStore(&expected,&sample,a->defaults.allocation.visibilitythreshold,y->issued?&y->hit:NULL,NULL,NULL);
 if(memcmp(&expected,&y->row,sizeof(expected)))return 5;
 if(y->best.target.serial?!M31Same(&target,&y->best.target):
    (!M31Empty(&y->best.target.entity)||y->best.target.kind||y->best.target.actorIndex||
     y->best.target.sentientIndex||y->best.score!=INT32_MIN+1||y->best.delayed!=1))return 6;
 memset(z,0,sizeof(*z));
 z->observer=l->entity.slot;z->target=target.entity.slot;z->si=l->sentientIndex;z->ti=j;
 for(i=0;i<4;i++){
  z->pre.since[i]=a->suppressionPlanes[i].since;
  z->pre.friendly[i]=a->suppressionPlanes[i].friendly;
 }
 z->pre.wait=a->defaults.allocation.suppressionwait;z->pre.cache=s->observation58;
 z->update=M31Expire(&z->pre,(uint32_t)level.time);
 z->target58=t->observation58;z->old30=prior->word[12];z->new30=expected.word[12];
 z->passed=expected.word[0]&255u;z->issued=y->issued;z->range=a->rawGoalCell078f;
 z->turret=!!a->turretMount.mounted|(!M31Empty(&a->turretMount.requestedGun)<<1)|
   (!M31Empty(&a->turretMount.occupiedGun)<<2)|(!a->turretMount.blocker1164Known<<3)|
   (!!a->turretMount.blocker1164<<4)|(!a->turretMount.claimedNode40Known<<5)|
   (!!a->turretMount.claimedNode40<<6)|(!M31Empty(&a->grenade1164)<<7);
 if(memcmp(z->pre.since,z->update.post.since,sizeof(z->pre.since)))z->fx|=M31_PLANES;
 if(z->pre.cache!=z->update.post.cache)z->fx|=M31_CACHE;
 if(memcmp(cod1ActorEyes+l->actorIndex,&y->eye,sizeof(y->eye)))z->fx|=M31_EYE;
 if(memcmp(prior,&expected,sizeof(expected)))z->fx|=M31_ROW;
 if(!a->observationTargets[j].serial)z->fx|=M31_BIND;
 if(y->issued)z->fx|=M31_F0;
 if(y->best.target.serial)z->fx|=M31_BEST;
 if(!M31ReadLive(r,level.time,1,&live))z->fx|=M31_OWNER;
 else if(live.yaw==-1.0f)z->fx|=M31_YAW;
 /* No known book for +11D0. Distinguish a possible dispatch unlink from
    an additional 53330 store. Strict separation on one axis suffices. */
 z->fx|=M31_DISPATCH;
 if(!(z->fx&(M31_BEST|M31_OWNER|M31_YAW|M31_PLANES|M31_CACHE))){
  for(i=0;i<COD1_ACTOR_CAPACITY;i++){
   const cod1ActorRecord_t*b=cod1Actors+i;
   cod1ActorLease_t other;
   const float*v;
   if(i==l->actorIndex||b->activation<0)continue;
   if(b->sentientIndex>=COD1_SENTIENT_CAPACITY||
      !ActorPerceptionMemberLease(cod1Sentients+b->sentientIndex,&other)||
      other.kind!=COD1_ACTOR_LEASE_ACTOR||other.actorIndex!=i||other.sentientIndex!=b->sentientIndex||other.serial!=b->serial||
      !G_Cod1EntitySameAllocation(&other.entity)){z->fx|=M31_CONTACT;break;}
   v=g_entities[other.entity.slot].r.currentOrigin;
   if(!M31Coord(v[0])||!M31Coord(v[1])||
      (fabs((double)v[0]-live.xyz[0])<=64&&fabs((double)v[1]-live.xyz[1])<=64)){
    z->fx|=M31_CONTACT;break;
   }
   z->peer++;
  }
  /* M29: zero horizontal velocity gives STOP for either post-dispatch link.
     Conditional value only. Never return an X29 decision or an owner token. */
  if(!(z->fx&M31_CONTACT))z->view=1;
 }
 return G_Cod1MapFirstHeld(r,&cod1GenericMapOwner,0)?0:7;
}
static void M31After(const C1MCPrepared*r,const C1FirstSightResult*y){
 M31Event z={0};
 int why=M31Inspect(r,y,&z);
 if(why){G_Printf("[M31 reject] reason=%d\n",why);return;}
 G_Printf("[M31 suppression] t=%d slot=%u si=%u wait=%d since=%u,%u,%u,%u friendly=%d,%d,%d,%d from58=%u post58=%u expired=%x changed=%x\n",
  level.time,z.observer,z.si,z.pre.wait,z.pre.since[0],z.pre.since[1],z.pre.since[2],z.pre.since[3],
  z.pre.friendly[0],z.pre.friendly[1],z.pre.friendly[2],z.pre.friendly[3],
  (unsigned)z.pre.cache,(unsigned)z.update.post.cache,z.update.expired,z.update.changed);
 G_Printf("[M31 shadow] slot=%u target=%u ti=%u to58=%u old30=%u new30=%u passed=%u issued=%u flag78f=%u turret=%x peers=%u fx=%x conditionalStop=%u grant=0\n",
  z.observer,z.target,z.ti,z.target58,z.old30,z.new30,z.passed,z.issued,z.range,z.turret,z.peer,z.fx,z.view);
}
