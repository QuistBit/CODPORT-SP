/* Closed controller visit after a timed scripted MAIN returns through POP.
 * Setgoalnode stores the destination while state 9 still owns the clip.
 * Resolve the live graph only after EXIT9 and only at that same visit. */
#include "../bg_cod1_actor_stop14.h"
#include "../bg_cod1_actor_gait14.h"
#include "../cod1_gsc/gsc_session.h"

typedef struct {
 C1MapPoseCall frame;
 uint64_t firstInit,releasedTurret,traverseSelection,customSelection;
 struct {uint64_t selection,goal,graph;int until,source;unsigned counts;Cod1ObservationTarget peer,driver;} approachPop;
 int traverseSource;
 struct {uint64_t selection;int key,previous;} mount;
 const GscActorControllerPrefixRun*returned;
 GscActorControllerPrefixRun completion;
 cod1ActorRecord_t actor;
 cod1SentientRecord_t sentient;
 C1ActorMapCommand*interrupt;
 C1MapSetReview*review;
 const GscActorMethodRequest*cover;
 GscSession*coverSession;
 uint64_t coverId;
 void*coverContext;
 int coverRefresh;
} C1MapPathOperation;
extern GscSession*MapSessionInterruptOwner(const GscActorAnimationRequest*,int(*)(void*),void*,uint64_t);
static int ActorMapBlendClock(const C1ActorMapCommand*);
static int ActorMapPathOwner(C1MapPathOperation*c){
 C1ActorMapCommand*m=c->interrupt;
 if(c->cover){
  const cod1ActorLease_t*l=&c->frame.clock.owner.lease;
  return !m&&c->cover->method==GSC_ACTOR_CANT_ATTACK_FROM_COVER&&
    c->cover->now_ms==level.time&&ActorRefEqual(&c->cover->entity,&l->entity)&&
    G_Cod1GameSentientCurrent(c->coverSession,c->coverId,c->cover,c->coverContext,1)&&
    ActorLeaseValid(l);
 }
 if(!m)return ActorMapPublishCurrent(&c->frame);
 return c->review&&ActorLeaseValid(&m->lease)&&ActorMapBlendClock(m)&&
   ActorMapReviewOwner(m,c->review,1)&&MapSessionInterruptOwner(m->q,m->current,m->ctx,m->bank.id)!=NULL;
}

static int ActorMapPathPlanning(void*ctx){
 C1MapPathOperation*c=ctx;
 const cod1ActorLease_t*l=c->interrupt?&c->interrupt->lease:&c->frame.clock.owner.lease;
 return ActorMapPathOwner(c)&&!cod1NormalRecords[l->actorIndex]&&
  R242ExactATRBytesEqual(cod1Actors+l->actorIndex,&c->actor,sizeof(c->actor))&&
  !memcmp(cod1Sentients+l->sentientIndex,&c->sentient,sizeof(c->sentient));
}
/* Physical Actor order is independent of the preceding Sentient scan.
 * A close peer must retain its allocation for contact handling. */
static int ActorMapStopScan(const cod1ActorLease_t*l,int now,cod1ActorLease_t*contact){
 const cod1ActorRecord_t*owner;
 C1AS14Pool pool={0};
 int peer,restricted;
 unsigned i,mode;
 if(!ActorLeaseValid(l)||l->kind!=COD1_ACTOR_LEASE_ACTOR||l->actorIndex>=COD1_ACTOR_CAPACITY)return 0;
 owner=cod1Actors+l->actorIndex;
 mode=owner->defaults.allocation.cell0134;restricted=mode!=0;
 if(owner->mapPath.contact.serial){
  if(!contact||!ActorMapContactHeld(l,owner))return 0;
  *contact=owner->mapPath.contact;return 1;
 }
 /* 532A0 sees any nonzero +134. ENTER4 retires the combat path,
  * but SELECT has not replaced the old MAIN or cleared face enemy.
  * Check the live command and the resumed route here. Only the later
  * movement step can use an enemy for heading. */
 if((unsigned)COD1_ACTOR_CAPACITY!=C1AS14_ROWS||
    (mode&&(!ActorMapOverrideCurrent(l,cod1GenericActors+l->actorIndex,
                                     cod1ActorImmediate+l->actorIndex,mode,now,0)||
            (mode==3&&!owner->combat.active&&!ActorMapContactState(owner)))))return 0;
 /* 532A0 tests the actual claim, not the scripted destination.
  * The admitted walk/run/stop sources are distinct from grenade_cower. */
 if(cod1Sentients[l->sentientIndex].rawGoal.node0040){
  C1AC14Node n;
  int action=owner->scriptedController.timer28;
  if(!ActorClaimRead(l,now,&n))return 0;
  if(!ActorMapCoverTravel(owner)&&!(owner->combat.active&&owner->turretMount.currentStack[0]==2&&
     (action==211||action==214||action==215)&&C1AC14ReacquireNode(&n)))return 0;
  if(!restricted){
   restricted=C1AS14AtClaim(g_entities[l->entity.slot].r.currentOrigin,n.position);
   if(restricted<0)return 0;
  }
 }
 pool.owner=l->actorIndex;
 for(i=0;i<C1AS14_ROWS;i++){
  const cod1ActorRecord_t*a=cod1Actors+i;
  C1AS14Member*p=pool.actors+i;
  cod1ActorLease_t actor;
  if(a->activation<0){p->state=C1AS14_FREE;continue;}
  if(a->sentientIndex>=COD1_SENTIENT_CAPACITY||
     !ActorPerceptionMemberLease(cod1Sentients+a->sentientIndex,&actor)||
     actor.kind!=COD1_ACTOR_LEASE_ACTOR||actor.actorIndex!=i||actor.serial!=a->serial||
     !ActorRefEqual(&a->owner,&actor.entity))return 0;
  p->state=C1AS14_LIVE;
  memcpy(p->position,g_entities[actor.entity.slot].r.currentOrigin,sizeof(p->position));
 }
 for(;;){
  const cod1ActorRecord_t*z;
  cod1ActorLease_t other;
  peer=C1AS14Scan(&pool);
  if(peer==C1AS14_ROWS)return 1;
  if((unsigned)peer>=C1AS14_ROWS)return 0;
  z=cod1Actors+peer;
  if(restricted){
   /* 5341B tests the candidate's hit. The held reference is the
    * candidate itself, never the entity touched by that candidate. */
   const unsigned hit=z->defaults.lifeWords[(0x35c-0x26c)/4];
   cod1ActorLease_t target;
   if(!ActorContactCurrent(hit,&z->contacts.hit))return 0;
   if(hit>=ENTITYNUM_WORLD||!cod1SentientByEntity[hit]){
    pool.actors[peer].excluded=1;continue;
   }
   if(!SentientLeaseForEntity(&z->contacts.hit.ref,&target)||!ActorLeaseValid(&target))return 0;
  }
  if(!contact||!ActorMapContactState(owner)){
   G_Printf("[map route] stationary contact pending owner=%u tick=%d peer=%d\n",l->entity.slot,now,peer);
   return 0;
  }
  if(!ActorPerceptionMemberLease(cod1Sentients+z->sentientIndex,&other)||
     !ActorMapContactPeer(l,&other)||other.actorIndex!=(unsigned)peer||other.serial!=z->serial)return 0;
  *contact=other;
  return 1;
 }
}
/* 572C0 calls 53330 even after 51F90 left the route empty. Only
 * the animation choice depends on velocity. The peer owns neither
 * the current assignment nor its eventual goal notification. */
static int ActorMapRestSource(const cod1ActorLease_t*l,int now,cod1ActorLease_t*out,int*source){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 cod1ActorLease_t peer={0};
 C1AG14Action action;
 float velocity[2];
 if(!ActorMapStopScan(l,now,&peer))return 0;
 memcpy(velocity,a->defaults.lifeWords+(0x278-0x26c)/4,sizeof(velocity));
 if(!C1AG14Stationary(peer.serial!=0,velocity,&action))return 0;
 *out=peer;*source=action==C1AG14_WALK?3:1;
 return 1;
}
/* 4E187 follows the state queue. Only the far branch can clear both
 * directions. A positive path projection requests category 1 locally.
 * Neither branch owns the existing +770 deadline. */
static int ActorMapContactDispatch(const cod1ActorLease_t*l,cod1ActorRecord_t*a,int now){
 const cod1ActorLease_t*peer=&a->mapPath.contact;
 cod1ActorLease_t*back;
 const float*x,*y;
 int change,reciprocal=0;
 if(!peer->serial)return 1;
 if(!ActorMapContactHeld(l,a))return 0;
 x=g_entities[l->entity.slot].r.currentOrigin;
 y=g_entities[peer->entity.slot].r.currentOrigin;
 change=ActorMapYieldState(a);
 change=C1AS14Dispatch(x,y,change==2?1:change,a->defaults.allocation.cell025c,
                       (const unsigned char*)a->defaults.pathWords);
 if(change==C1AS14_INVALID)return 0;
 if(change==C1AS14_RETAIN)return 1;
 /* 4E1DC checks entity +108 before following the reciprocal link.
  * A player has no Actor index, including on the release branch. */
 back=change==C1AS14_RELEASE&&peer->kind==COD1_ACTOR_LEASE_ACTOR?
    &cod1Actors[peer->actorIndex].mapPath.contact:NULL;
 if(back&&back->serial==l->serial){
  if(!ActorMapContactPeer(peer,back)||back->actorIndex!=l->actorIndex||
     !ActorRefEqual(&back->entity,&l->entity))return 0;
  reciprocal=1;
 }
 if(g_debugMove.integer)
  G_Printf("[map separation] owner=%u tick=%d peer=%u release=%d reciprocal=%d wait=%d\n",
    l->entity.slot,now,peer->entity.slot,change,reciprocal,a->mapPath.timeout);
 if(reciprocal)memset(back,0,sizeof(*back));
 if(change==C1AS14_RESUME)a->scriptedController.requestedCategory260=1;
 memset(&a->mapPath.contact,0,sizeof(a->mapPath.contact));
 return 1;
}
/* 57460 -> 57400 and 573A0 -> 57340. A clear combat path always
 * selects run unless its deadline is less than 200 ms away. */
static int ActorMapCombatGait(const unsigned char*path,const C1AG14Input*in,C1AG14Result*out,int action){
 /* Only goal travel (214/215) stops upon entering the GSC radius.
  * 5AE40 follows an independent sidestep inside that same radius. */
 const int arrived=action!=211&&action!=100&&in->inRange;
 const uint32_t until=C1PFWord(path,0x3d4);
 const uint32_t delta=until-(uint32_t)in->now;
 /* 572C0 tests horizontal velocity only after the independent
  * physical scan. A walk here is still category 7, with no path step. */
 /* 573A0 and 57460 also see a contact established inside 53500,
  * before the STOP scan would run. Both use the same velocity test. */
 if(!arrived&&((in->stationaryComplete==1&&in->classified==1)||
    (!in->stationaryComplete&&in->nonzero11d0==1&&
     (in->classified==0||in->classified==2)))){
  if(!C1AG14Stationary(in->nonzero11d0,in->velocity,&out->action))return 0;
  out->cell0120=4;out->cell0269=0;out->category=7;
  return 1;
 }
 if(in->nonzero11d0||arrived||in->stationaryComplete||
    (in->classified!=0&&in->classified!=2))return 0;
 out->cell0120=4;out->cell0269=0;out->category=1;
 out->action=until&&(delta<200u||delta>INT32_MAX)?C1AG14_STOP:
   in->classified==0?C1AG14_RUN:C1AG14_WALK;
 return 1;
}
#include "g_cod1_actor_detour.inc"
/* A state-4 stop can precede a fresh route in the same visit.
 * 53500 preserves a live +778/+77C pair while +770 is in the
 * future, even if the new path already owns an empty +6FE. */
static int ActorMapCombatYield(const cod1ActorRecord_t*a,int now,int tail,int pair){
 const int state=a->turretMount.currentStack[0],action=a->scriptedController.timer28;
 return a->alive&&a->combat.active&&a->combat.receipt==a->goalGraphReceipt&&
  a->goalGraphReceipt&&!a->mapPath.singleWait&&now>=0&&a->mapPath.timeout>0&&
  a->mapPath.timeout-now<=500&&(tail==2047||(pair==2?(tail>0&&tail<2046):tail==(int)a->avoidance77c.owner.slot))&&
  (state==1?action==100:state==2&&(action==211||action==214||action==215));
}
/* The Actor encountered by 53A21 is not necessarily the nearest
 * detour candidate. Keep both its own allocation and the distinct
 * entity hit by its movement. Revalidate after the two leg queries. */
typedef struct {
 cod1ActorLease_t member,target;
 C1ContactOwner binding;
} C1MapScanPlane;
static int ActorMapScanPlane(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 unsigned hit,C1MapScanPlane*out){
 C1MapScanPlane read={0};
 if(hit>=ENTITYNUM_WORLD||!ActorContactCurrent(hit,&a->contacts.hit))return 0;
 read.member=*l;read.binding=a->contacts.hit;
 if(cod1SentientByEntity[hit]){
  if(!SentientLeaseForEntity(&read.binding.ref,&read.target)||!ActorLeaseValid(&read.target)||
     !ActorRefEqual(&read.binding.ref,&read.target.entity)||!read.target.serial||
     (read.target.kind==COD1_ACTOR_LEASE_ACTOR?read.binding.actorSerial!=read.target.serial:
      (read.target.kind!=COD1_ACTOR_LEASE_PLAYER||hit||read.binding.actorSerial||
       !G_Cod1PlayerLifetimeOwnsSentient(&read.target.entity,read.target.serial))))return 0;
 }else if(read.binding.actorSerial)return 0;
 *out=read;return read.target.serial?C1AF14_SENTIENT:C1AF14_SOLID;
}
/* 51F96..51FCF tests the previous plane and +770 only when +6F4
 * is empty. A live Sentient defers a fresh query. With a route, the
 * same contact belongs to 53500 and the physical step. Neither case
 * implies that the entity hit is the attack target. */
enum { C1_ROUTE_INVALID=-1, C1_ROUTE_WAIT=0, C1_ROUTE_QUERY=1 };
static int ActorMapRouteQuery(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,int now){
 const unsigned hit=a->defaults.lifeWords[(0x35c-0x26c)/4];
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const int count=C1PFShort(p,0x380),total=C1PFShort(p,0x382);
 int sentient=0;
 if(now<0||a->mapPath.timeout<0||a->mapPath.timeout-now>500||
    count<0||total<count||total>32||!a->goalGraphReceipt||
    (count?a->pathGraphReceipt!=a->goalGraphReceipt:(total||a->pathGraphReceipt)))return C1_ROUTE_INVALID;
 if(hit<ENTITYNUM_WORLD){
  C1MapScanPlane read;
  const int type=ActorMapScanPlane(l,a,hit,&read);
  if(!type||hit==l->entity.slot)return C1_ROUTE_INVALID;
  sentient=type==C1AF14_SENTIENT;
  if(sentient?(hit?!ActorMapContactPeer(l,&read.target):!ActorMapPlayerObstacle(&read.target)):!hit)
   return C1_ROUTE_INVALID;
 }else if((hit!=2046&&hit!=2047)||!ActorContactCurrent(hit,&a->contacts.hit))return C1_ROUTE_INVALID;
 return !count&&(sentient||now<a->mapPath.timeout)?C1_ROUTE_WAIT:C1_ROUTE_QUERY;
}
static int ActorMapScanCurrent(const C1MapScanPlane*bound,const C1AF14Member*m){
 C1MapScanPlane next;
 const cod1ActorLease_t*l=&bound->member;
 const cod1ActorRecord_t*a;
 if(!ActorLeaseValid(l)||l->actorIndex>=COD1_ACTOR_CAPACITY||m->slot!=(int)l->entity.slot)return 0;
 a=cod1Actors+l->actorIndex;
 if(a->serial!=l->serial||m->hit!=(int)a->defaults.lifeWords[(0x35c-0x26c)/4]||
    memcmp(m->trBase,g_entities[m->slot].s.pos.trBase,12)||
    ActorMapScanPlane(l,a,m->hit,&next)!=m->plane)return 0;
 return ActorRefEqual(&next.binding.ref,&bound->binding.ref)&&next.binding.actorSerial==bound->binding.actorSerial&&
  (m->plane!=C1AF14_SENTIENT||ActorSameSenseOwner(&next.target,&bound->target));
}
/* +778/+77C are independent of the physical tail. Carry the original
 * lease for each row through the scan instead of binding a slot twice. */
static unsigned char ActorMapYieldRow(const cod1ActorLease_t*rows,const Cod1ObservationTarget*t){
 unsigned i;
 for(i=0;i<C1AF14_ROWS;i++)if(rows[i].serial&&rows[i].serial==t->serial&&
     ActorRefEqual(&rows[i].entity,&t->owner))return (unsigned char)(i+1);
 return 255;
}
static void ActorMapYieldInput(const cod1ActorLease_t*rows,const cod1ActorRecord_t*a,C1AF14Member*p){
 const int top=a->turretMount.currentTop;
 const int pair=ActorMapYieldState(a);
 p->state=(unsigned)top<sizeof(a->turretMount.currentStack)/sizeof(a->turretMount.currentStack[0])?
     a->turretMount.currentStack[top]:-1;
 p->action=a->scriptedController.timer28;
 p->category=a->defaults.allocation.cell025c;
 p->until=a->mapPath.timeout;
 p->scheduled=(int)a->nativeData.entity.cell01a4;
 if(pair<0||p->state<0)p->link.driver=255;
 else if(pair){
  p->link.driver=ActorMapYieldRow(rows,&a->avoidance778);
  p->link.blocker=ActorMapYieldRow(rows,&a->avoidance77c);
 }
}
/* Traces and the independent 53330 scan may have changed a third
 * allocation. Validate every participating row before the first write. */
static int ActorMapYieldCurrent(const cod1ActorLease_t*rows,const C1AF14Frame*v,const C1AF14Stage*s){
 unsigned i;
 if(level.time!=v->now)return 0;
 for(i=0;i<C1AF14_ROWS;i++)if(s->used[i]||(s->nearKind&&i==s->nearIndex)){
  cod1ActorLease_t now;
  const C1AF14Member*p=v->members+i;
  C1AF14Member q={0};
  if(!ActorPerceptionMemberLease(cod1Sentients+i,&now)||!ActorSameSenseOwner(rows+i,&now)||
     p->team!=cod1Sentients[i].defaults.team)return 0;
  if(p->player){
   if(!ActorMapPlayerObstacle(&now))return 0;
   if(s->nearKind==C1AF14_OTHER&&s->nearIndex==i&&
      cod1Sentients[v->owner].enemyKnown&&
      ActorRefEqual(&cod1Sentients[v->owner].enemy,&now.entity))return 0;
   continue;
  }
  if(now.kind!=COD1_ACTOR_LEASE_ACTOR||now.actorIndex>=COD1_ACTOR_CAPACITY)return 0;
  /* A detached blocker can lose its physical owner during 53330,
   * after the final detour leg check but before +778 is committed. */
  if(p->team==4){
   const cod1ActorRecord_t*body=cod1Actors+now.actorIndex;
   if(body->alive||!body->spatial.linked||!ActorMapDeathSource(body))return 0;
  }
  ActorMapYieldInput(rows,cod1Actors+now.actorIndex,&q);
  if(q.state!=p->state||q.action!=p->action||q.category!=p->category||q.until!=p->until||
     q.scheduled!=p->scheduled||q.link.driver!=p->link.driver||q.link.blocker!=p->link.blocker)return 0;
 }
 return 1;
}
/* A second Actor can release our pair in 53460, even on the first
 * visit after +770 expires. State 8 retains the selected stop through
 * that visit. Keep the unpaired provenance just as when the pair is
 * cleared one tick earlier. This does not renew +770 or own +6FE. */
static void ActorMapReleaseYield(cod1ActorRecord_t*a,int now){
 if(a->mapPath.timeout>now||
    (a->mapPath.timeout>0&&a->avoidance778.serial&&a->avoidance77c.serial&&
     ActorMapCriticalStopOwner(a)))a->mapPath.singleWait=1;
 memset(&a->avoidance778,0,sizeof(a->avoidance778));
 memset(&a->avoidance77c,0,sizeof(a->avoidance77c));
}
static void ActorMapPublishYield(const cod1ActorLease_t*rows,cod1ActorRecord_t*a,C1AF14Link q,int now){
 Cod1ObservationTarget driver={0},blocker={0};
 if(q.driver){
  driver.owner=rows[q.driver-1].entity;driver.serial=rows[q.driver-1].serial;
  blocker.owner=rows[q.blocker-1].entity;blocker.serial=rows[q.blocker-1].serial;
  a->avoidance778=driver;a->avoidance77c=blocker;
 }else ActorMapReleaseYield(a,now);
}
static int ActorMapTraversalSight(const C1MapPathOperation*,const cod1ActorRecord_t*);
/* 53500 reads +25C before the resumed base selects its next MAIN.
 * The scan can see the final slide/no-gravity pose on POP 11. The
 * first replacement can also have inherited the old animation mode. */
static int ActorMapScanReturn(const C1MapPathOperation*op,const cod1ActorRecord_t*a,uint64_t frame){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const unsigned category=a->defaults.allocation.cell025c;
 if(!op||!frame||frame!=op->frame.request.generation||!a->alive||!a->serial||
    a->serial!=op->frame.clock.owner.lease.serial||!a->mapPath.frame||a->mapPath.frame>=frame||
    (category!=5&&category!=6)||a->pathPlanning||ActorMapTraverseOwned(a)||
    !GscMapTraverseSource(a->mapPath.motionReturn.source))return 0;
 if(!op->traverseSelection)
  return !op->traverseSource&&category==6&&(ActorMapTravelReturnCategory(a)==6||
    ActorMapStopReturnCategory(a)==6||(a->mapPath.category==2&&ActorMapSearchMotionCategory(a)==6));
 return ActorMapTraversalSight(op,a)&&a->mapPath.motionReturn.frame==frame&&
    a->mapPath.motionReturn.selection==op->traverseSelection&&a->mapPath.motionReturn.source==op->traverseSource&&
    a->mapPath.motionReturn.mode==a->nativeMode264&&(!a->nativeMode264||a->nativeMode264==4||a->nativeMode264==6)&&
    m->nativeClass268==1&&!m->requestedCategory260&&m->lastCategory258==category&&
    (category==6||a->mapPath.category==5);
}
static int ActorMapChoosePath(C1MapPathOperation*operation,const cod1ActorLease_t*l,cod1ActorRecord_t*a,int now,uint64_t frame){
 C1AF14Frame v={0};
 C1AF14Stage step={0};
 C1AG14Input in={0};
 C1AG14Result gait={0};
 cod1ActorLease_t rows[C1AF14_ROWS]={0};
 cod1ActorLease_t contact={0};
 C1MapScanPlane planes[C1AF14_ROWS];
 const int prior=ActorMapYieldState(a);
 unsigned char*path=(unsigned char*)a->defaults.pathWords;
 unsigned char candidate[C1PF_BYTES];
 int discard;
 unsigned i;
 if((unsigned)COD1_SENTIENT_CAPACITY!=(unsigned)C1AF14_ROWS||l->sentientIndex>=C1AF14_ROWS||
    C1PFShort(path,0x380)<=0||
    a->pathGraphReceipt!=a->goalGraphReceipt||!a->pathGraphReceipt)return 0;
 v.now=now;v.owner=l->sentientIndex;v.category=a->defaults.allocation.cell025c;
 if(!v.category){
  if(!operation||!operation->firstInit||operation->firstInit!=a->scriptedController.initTask||
     operation->returned||operation->interrupt||operation->cover||a->mapPath.frame||prior||
     !ActorMapNewController(a,l,operation->frame.request.binding.bank.program))return 0;
  v.firstSelection=1;
 }else if(v.category==5||v.category==6){
  if(!ActorMapScanReturn(operation,a,frame))return 0;
  v.traverseReturn=1;
 }
 v.deadline=a->defaults.cell0774;v.timeout=a->mapPath.timeout;
 /* Keep live references untouched through the stationary scan,
  * both bends and gait selection. */
 if(prior<0||(prior&&(a->combat.active?
     !ActorMapCombatYield(a,now,C1PFShort(path,0x38a),prior):!a->mapPath.timeout)))return 0;
 /* 214 clears the delay before selecting a gait. Stage this write
  * until the independent stop scan and any detour traces succeed. */
 if(a->combat.active&&a->scriptedController.timer28==214)v.timeout=0;
 v.empty778=!prior;
 v.nonzero11d0=a->mapPath.contact.serial!=0;
 /* 5AEFE calls 53500 with argument zero. This uses the fixed
  * 30-unit separation before the common speed comparison. */
 v.interval=a->combat.active&&(a->scriptedController.timer28==211||a->scriptedController.timer28==100)?30.f:a->defaults.allocation.interval;
 memcpy(v.origin,g_entities[l->entity.slot].r.currentOrigin,sizeof(v.origin));
 memcpy(v.delta,a->defaults.lifeWords+(0x298-0x26c)/4,sizeof(v.delta));
 v.mask=a->defaults.lifeWords[(0x2d0-0x26c)/4];
 v.inRange=a->rawGoalCell078f;
 memcpy(v.goal,cod1Sentients[l->sentientIndex].rawGoal.position,sizeof(v.goal));
 v.goalRadius=cod1Sentients[l->sentientIndex].defaults.goalradius;
 v.personalSpace=a->defaults.allocation.personalspace;
 memcpy(v.velocity,a->defaults.lifeWords+(0x278-0x26c)/4,sizeof(v.velocity));
 for(i=0;i<C1AF14_ROWS;i++){
  const cod1SentientRecord_t*t=cod1Sentients+i;
  C1AF14Member*p=v.members+i;
  cod1ActorLease_t owner;
  if(t->activation<0){p->kind=C1AF14_FREE;continue;}
  if(!ActorPerceptionMemberLease(t,&owner))return 0;
  if(owner.sentientIndex!=i||(owner.kind==COD1_ACTOR_LEASE_ACTOR&&owner.actorIndex>=COD1_ACTOR_CAPACITY)||
     (i==v.owner&&!ActorSameSenseOwner(l,&owner)))return 0;
  rows[i]=owner;
  p->slot=owner.entity.slot;p->team=t->defaults.team;
  p->kind=owner.kind==COD1_ACTOR_LEASE_ACTOR?C1AF14_ACTOR:C1AF14_OTHER;
  if(owner.kind==COD1_ACTOR_LEASE_PLAYER){
   if(p->slot||!level.clients||!g_entities[0].inuse||g_entities[0].client!=level.clients)return 0;
   p->player=1;
   p->enemy=cod1Sentients[v.owner].enemyKnown&&
     ActorRefEqual(&cod1Sentients[v.owner].enemy,&owner.entity);
  }
  if(p->kind==C1AF14_ACTOR&&i!=v.owner){
   const cod1ActorRecord_t*peer;
   if(owner.actorIndex>=COD1_ACTOR_CAPACITY)return 0;
   peer=cod1Actors+owner.actorIndex;
   if(peer->serial!=owner.serial||peer->sentientIndex!=i)return 0;
   if(p->team==4&&(peer->alive||peer->scriptedController.timer28!=401||
      !ActorMapDeathSource(peer)))return 0;
   p->motionKnown=1;
   p->goalKnown=1;p->inRange=peer->rawGoalCell078f;
   p->hit=(int)peer->defaults.lifeWords[(0x35c-0x26c)/4];
   if((unsigned)p->hit<ENTITYNUM_WORLD)p->plane=ActorMapScanPlane(&owner,peer,p->hit,planes+i);
   /* 53A09 also treats a peer with a current contact as stationary. */
   if(!peer->mapPath.contact.serial)
    memcpy(p->delta,peer->defaults.lifeWords+(0x298-0x26c)/4,sizeof(p->delta));
  }
  memcpy(p->trBase,g_entities[p->slot].s.pos.trBase,sizeof(p->trBase));
 }
 for(i=0;i<C1AF14_ROWS;i++)if(v.members[i].kind==C1AF14_ACTOR)
  ActorMapYieldInput(rows,cod1Actors+rows[i].actorIndex,v.members+i);
 discard=C1AS14Discard(path,&v);
 if(discard){
  if(!C1AF14Begin(&v,&step)||!ActorMapStopScan(l,now,&contact))return 0;
  step.classified=1;
  in.stationaryComplete=1;
 }else{
  int scanned=C1AF14Scan(path,&v,&step);
  if(scanned&&step.classified<0){
   /* The kernel can finish just as the physical owner changes.
    * Never consume its updated stage without the matching path. */
   scanned=ActorMapDetour(operation,l,&v,&step,candidate);
   if(scanned)path=candidate;
  }
  if(scanned&&step.contact){
   unsigned row=(unsigned)step.contact-1;
   if(row>=C1AF14_ROWS||v.nonzero11d0||v.members[row].plane!=C1AF14_SENTIENT||
      !ActorMapContactPeer(l,&planes[row].member))return 0;
   contact=planes[row].member;
  }
  if(scanned&&step.pairedStop){
   cod1ActorLease_t other;
   if(step.classified!=1||v.nonzero11d0||
      (unsigned)step.nearIndex>=C1AF14_ROWS||step.nearIndex==v.owner||
      !ActorPerceptionMemberLease(cod1Sentients+step.nearIndex,&other)||
      other.entity.slot!=(unsigned)step.tail||
      (C1AF14ClientObstacle(&v,&step)?!ActorMapPlayerObstacle(&other):other.kind!=COD1_ACTOR_LEASE_ACTOR)||
      (!contact.serial&&!ActorMapStopScan(l,now,&contact)))return 0;
   if(!ActorSameSenseOwner(&other,rows+step.nearIndex)||!step.links[v.owner].driver)return 0;
   in.stationaryComplete=1;
  }
  if(scanned&&(a->combat.active||a->positionPostinit)&&
     (C1AF14KeepsPath(&v,&step)||(v.nonzero11d0&&step.classified==1&&!step.retire&&!step.pairedStop))){
   if(!contact.serial&&!ActorMapStopScan(l,now,&contact))return 0;
   in.stationaryComplete=1;
  }
  if(!scanned||step.classified<0||(step.classified==1&&!step.retire&&!in.stationaryComplete)){
   G_Printf("[map route] neighbour pending owner=%u tick=%d scan=%d class=%d peer=%d tail=%d category=%d\n",
     l->entity.slot,now,scanned,step.classified,step.nearIndex,step.tail,v.category);
   return 0;
  }
 }
 if(step.retire){
  if(discard||(!in.stationaryComplete&&!contact.serial&&!ActorMapStopScan(l,now,&contact)))return 0;
  in.stationaryComplete=1;
  discard=1;
 }
 memcpy(in.origin,v.origin,sizeof(in.origin));
 in.walkdist=a->defaults.allocation.walkdist;in.inRange=a->rawGoalCell078f;
 if(v.nonzero11d0&&!contact.serial)return 0;
 for(i=0;i<C1AF14_ROWS;i++)if(v.members[i].plane&&!ActorMapScanCurrent(planes+i,v.members+i))return 0;
 in.now=now;in.nonzero11d0=contact.serial!=0;in.classified=step.classified;
 memcpy(in.velocity,a->defaults.lifeWords+(0x278-0x26c)/4,sizeof(in.velocity));
 if(a->combat.active){
  if(!ActorMapCombatGait(path,&in,&gait,a->scriptedController.timer28))return 0;
 }else if(!C1AG14Decide(path,&in,&gait))return 0;
 if(contact.serial&&(!ActorMapSeparationPeer(l,&contact)||gait.category!=7||
    (gait.action!=C1AG14_WALK&&gait.action!=C1AG14_STOP)))return 0;
 if(!ActorMapYieldCurrent(rows,&v,&step)||
    (v.traverseReturn&&!ActorMapScanReturn(operation,a,frame)))return 0;
 if(discard){
  if((!contact.serial&&gait.action!=C1AG14_STOP)||gait.category!=7||
     gait.cell0120!=(a->combat.active||in.inRange?4:2))return 0;
  if(step.retire&&!C1PFRetire(path,path,v.origin))return 0;
  C1PFSetWord(path,0x380,0);
  a->pathGraphReceipt=0;
  a->defaults.cell0774=0;
 }
 if(contact.serial){
  if(g_debugMove.integer&&(!a->mapPath.contact.serial||now%500==0))
   G_Printf("[map separation] owner=%u tick=%d peer=%u held=%d gait=%d count=%d\n",
    l->entity.slot,now,contact.entity.slot,!!a->mapPath.contact.serial,gait.action,C1PFShort(path,0x380));
  a->mapPath.contact=contact;
 }
 for(i=0;i<C1AF14_ROWS;i++){
  const C1AF14Link q=step.links[i],old=v.members[i].link;
  if(q.driver!=old.driver||q.blocker!=old.blocker)
   ActorMapPublishYield(rows,cod1Actors+rows[i].actorIndex,q,now);
 }
 if(g_debugMove.integer&&(step.pairedStop||(prior&&!step.links[v.owner].driver)))
  G_Printf("[map yield] owner=%u tick=%d peer=%u wait=%d count=%d driver=%u tail=%d\n",
   l->entity.slot,now,a->avoidance77c.owner.slot,step.pairedStop?step.timeout-now:0,C1PFShort(path,0x380),
   a->avoidance778.owner.slot,step.tail);
 C1AF14WriteTail(path,&step);
 if(path==candidate)memcpy(a->defaults.pathWords,candidate,sizeof(candidate));
 if(step.store774)a->defaults.cell0774=step.deadline;
 /* 53545 renews +770 from +11D0 on every travel path. The contact
  * can clear at 4E187 before state 8 releases its selected stop or
  * walk. Keep the unpaired delay with that choice, including combat.
  * A surviving +778 pair still owns its own deadline. */
 if(step.store770||v.now>=v.timeout)a->mapPath.singleWait=C1AF14SingleWait(&v,&step);
 if(g_debugMove.integer&&step.opposing)
  G_Printf("[map oncoming] owner=%u tick=%d until=%d count=%d tail=%d retry=%d\n",
   l->entity.slot,now,step.timeout,C1PFShort(path,0x380),step.tail,step.deadline);
 if(step.store770)a->mapPath.timeout=step.timeout;
 else if(a->combat.active&&a->scriptedController.timer28==214)a->mapPath.timeout=0;
 a->mapPath.goal=a->goal.assignment;
 a->mapPath.frame=frame;
 a->mapPath.source=gait.action==C1AG14_RUN?2:gait.action==C1AG14_WALK?3:1;
 a->mapPath.category=gait.category;
 a->mapPath.kind=gait.cell0269;
 a->defaults.allocation.cell0120=gait.cell0120;
 if(g_debugMove.integer&&(a->mapPath.source!=a->scriptedController.currentSource||now%500==0))
  G_Printf("[map route] owner=%u tick=%d node=%u count=%d class=%d far=%d source=%d category=%d mode=%d\n",
     l->entity.slot,now,a->goal.node.index,C1PFShort(path,0x380),step.classified,gait.farBranch,
     a->mapPath.source,gait.category,gait.cell0120);
 return 1;
}
extern uint64_t G_Cod1PositionGoalGraph(uint64_t);
/* 4D84C stores a position and facing even when setgoalnode never ran.
 * Keep node.assigned clear. The revision distinguishes a live position
 * from empty storage and lets a later script node supersede it. */
static int ActorMapPositionFields(const cod1ActorRecord_t*a,const cod1SentientRecord_t*s){
 const GscNodeRef*node=&a->goal.node;
 const GscEntityRef*entity=&s->rawGoal.entityGoal;
 return a->positionPostinit&&a->targetAttempted&&(a->placedTargetApplied!=a->dynamicTargetApplied)&&
  !a->stationaryGoal&&!a->goal.assigned&&
  (a->positionAssignment?(a->positionAssignment==a->goal.assignment&&
   (a->goal.changed==0||a->goal.changed==1)):!a->goal.changed)&&
  (!a->initialGoalAssignment||a->initialGoalAssignment==a->positionAssignment)&&
  !node->epoch&&!node->index&&!node->generation&&
  (entity->epoch?ActorFollowTarget(s)!=NULL:
    (!entity->slot&&!entity->generation&&!s->rawGoal.node004c&&!s->followPending))&&
  C1MMP14_Vec(s->rawGoal.position)&&isfinite(s->defaults.cell0020)&&
  isfinite(s->defaults.goalradius)&&s->defaults.goalradius>=0;
}
static int ActorMapDeathPosition(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,uint64_t*graph){
 const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
 if(!ActorLeaseValid(l)||a->goal.assignment||a->goalGraphReceipt||cod1ActorGoalBusy||
    t->rawGoal.node0040||t->claimGraph||!ActorMapPositionFields(a,t))return 0;
 /* INIT can bind an actor to the player before its first MAIN. Keep
  * the observed position until the death action detaches relations. */
 *graph=G_Cod1PositionGoalGraph(l->entity.epoch);
 return *graph!=0&&(!t->rawGoal.entityGoal.epoch||t->chainGraph==*graph);
}
static int ActorMapPositionOnGraph(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,uint64_t graph){
 const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
 return graph&&graph==a->goalGraphReceipt&&a->goal.assignment&&
  (a->positionAssignment||a->goal.assignment==1)&&
   (!t->rawGoal.entityGoal.epoch||t->chainGraph==graph)&&
   ActorMapPositionFields(a,t)&&ActorMapRawGoalCurrent(l,a->goal.position);
}
static int ActorMapPositionBound(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return ActorMapPositionOnGraph(l,a,G_Cod1PositionGoalGraph(l->entity.epoch));
}
/* A script POP owns the released leaf whether the next destination
 * was assigned by a node command or retained from post-init. */
static int ActorMapReleasedFrame(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,uint64_t frame){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!ActorLeaseValid(l)||!ActorMapFaceBound(l->actorIndex)||!a->alive||
    !m->entered||!m->resumed4||m->invalid||m->force250||m->currentSource!=4||
    !m->selectionSerial||m->actorSerial!=l->serial||
    !m->lastSelectionFrame||m->lastSelectionFrame>=frame||!ActorControllerUnrouted(a)||
    (!ActorMapOrdinaryStack(a)&&!(a->combat.active&&a->turretMount.currentStack[0]==1&&
      a->critical.stack[0]==1&&!a->turretMount.currentTop&&!a->critical.top&&
      !a->critical.command_count&&a->mapPath.push.selection&&!a->mapPath.push.heldNode&&
      !a->turretMount.claimedNode40))||a->motion.busy||a->motion.model||
    cod1NormalRecords[l->actorIndex]||cod1MapTrees.projection[l->actorIndex].queued.selection||
    a->mapPath.releasedFrame!=frame||a->mapPath.releasedSelection!=m->selectionSerial||
    !a->mapPath.releasedLeaf||!a->mapPath.releasedSerial||!a->mapPath.releasedSlot||
    a->mapPath.releasedTree!=cod1FaceFrames[l->actorIndex].identity||
    a->mapPath.frame||a->mapPath.goal||a->mapPath.source||a->pathGraphReceipt||
    a->pathPlanning||cod1ActorGoalBusy)return 0;
 return 1;
}
static int ActorMapReleasedOwner(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const GscActorControllerPrefixRun*run,uint64_t frame){
 return run&&run->selection_serial==a->scriptedController.selectionSerial&&ActorMapReleasedFrame(l,a,frame);
}
static int ActorMapResumedOwner(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const GscActorControllerPrefixRun*run,uint64_t frame){
 return !a->combat.active&&ActorMapReleasedOwner(l,a,run,frame);
}
/* This is the same frame and task as the just-consumed POP, with
 * both the outgoing PUSH and the released leaf on this actor tree. */
static int ActorMapScriptedResumeOwner(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const GscActorControllerPrefixRun*run,uint64_t frame){
 return a->combat.active&&!a->turretMount.currentTop&&!a->critical.top&&!a->critical.command_count&&
    ActorMapReleasedOwner(l,a,run,frame)&&ActorMapScriptedBase(l,a)&&
    ActorMapScriptedPush(a,a->mapPath.releasedTree,a->mapPath.releasedSerial)&&
    run->frontier==GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD&&!run->record_present&&
    run->main_receipt&&run->task_serial&&run->actor_serial==l->serial&&ActorRefEqual(&run->entity,&l->entity);
}
/* Position is read twice on POP. The first read can still see the
 * unlinked passenger's suspended search. The second follows open
 * combat choosing 200 or 202. Neither read can acquire a new peer. */
static int ActorMapResumingContact(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const C1FaceFrame*f=cod1FaceFrames+l->actorIndex;
 const int action=a->scriptedController.timer28;
 return a->mapPath.contact.serial&&a->combat.active&&
    (a->combat.attempt==level.time?(action==200||action==202):
     (a->combat.attempt<level.time&&!a->combat.coverRoot&&a->goal.assigned==1&&
      !a->positionAssignment&&!a->mapPath.replacement&&ActorMapSpawnGoalCurrent(a)&&
      ActorMapSearchPeerState(a)&&ActorMapContactPeer(l,&a->mapPath.contact)))&&
    a->turretMount.currentStack[0]==2&&!a->turretMount.currentTop&&
    !a->critical.top&&!a->critical.command_count&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&
    f->tick==level.time&&ActorMapReleasedFrame(l,a,f->frame)&&ActorMapScriptedBase(l,a)&&
    ActorMapScriptedPush(a,a->mapPath.releasedTree,a->mapPath.releasedSerial);
}
static int ActorMapBindPosition(const cod1ActorLease_t*l,cod1ActorRecord_t*a,
 const GscActorControllerPrefixRun*run,uint64_t frame){
 const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
 uint64_t receipt;
 if(!ActorMapResumedOwner(l,a,run,frame)||a->goal.assignment||a->goalGraphReceipt||
    !ActorMapPositionFields(a,t)||
    !(receipt=G_Cod1PositionGoalGraph(l->entity.epoch))||
    (t->rawGoal.entityGoal.epoch&&t->chainGraph!=receipt))return 0;
 memcpy(a->goal.position,t->rawGoal.position,12);
 a->goal.assignment=1;a->goalGraphReceipt=receipt;
 return 1;
}
/* An actor with no scripted record has no POP receipt. Resolve its own
 * post-init goal against this graph. Never synthesize a setgoalnode. */
static int ActorMapFirstGoal(const cod1ActorLease_t*l,cod1ActorRecord_t*a){
 const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
 uint64_t graph;
 if(!ActorMapFirstVisit(l,a)||cod1ActorGoalBusy||t->rawGoal.node0040||t->claimGraph)return 0;
 if(a->goal.assigned||a->goal.assignment)return ActorMapRouteGoal(l,a);
 if(a->goalGraphReceipt||!ActorMapPositionFields(a,t)||
    !(graph=G_Cod1PositionGoalGraph(l->entity.epoch))||
    (t->rawGoal.entityGoal.epoch&&t->chainGraph!=graph))return 0;
 memcpy(a->goal.position,t->rawGoal.position,12);
 a->goal.assignment=1;a->goalGraphReceipt=graph;
 return 1;
}
/* Only the goal writer may recheck its old target with the edit
 * active. Ordinary readers still require an idle goal host. */
static int ActorMapStoredGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const cod1ActorGoalSnapshot_t*g=&a->goal;
 cod1NodeGoalSource_t node;
 if(!g->assigned)return ActorMapPositionBound(l,a);
 if(a->positionAssignment||!g->assignment||!a->goalGraphReceipt||
    !ActorMapRawGoalCurrent(l,g->position))return 0;
 if(a->initialGoalAssignment==g->assignment){
  if(a->spawnCompletion.operation){
   if(!a->dynamicTargetApplied||a->placedTargetApplied||a->spawnCompletion.serial!=l->serial)return 0;
  }else if(!a->placedTargetApplied||a->dynamicTargetApplied||!a->positionPostinit||!a->targetAttempted||
           !l->serial||a->serial!=l->serial||!ActorRefEqual(&a->owner,&l->entity)||!FreshBootstrapTarget(l))return 0;
 }else if(a->initialGoalAssignment)return 0;
 node=G_Cod1NodeActorGoalSource(&g->node);
 return node.status==1&&node.receipt==a->goalGraphReceipt&&!memcmp(node.position,g->position,12)&&
    node.yaw==cod1Sentients[l->sentientIndex].defaults.cell0020;
}

static int ActorMapRouteGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return !cod1ActorGoalBusy&&ActorMapStoredGoal(l,a);
}

/* Only the synchronous enemy-node trace can supply a graph here.
 * PathPlanning checks the full Actor and Sentient snapshots on each
 * side of the trace. The enclosing query checks the live publication
 * before entry and after release, including authored node identity. */
static int ActorMapSightGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,uint64_t graph){
 if(!graph)return ActorMapRouteGoal(l,a);
 if(cod1ActorGoalBusy||graph!=a->goalGraphReceipt)return 0;
 return a->goal.assigned?a->goal.assignment&&ActorMapRawGoalCurrent(l,a->goal.position):
  ActorMapPositionOnGraph(l,a,graph);
}
static int ActorMapPathObserve(C1MapPathOperation*,char*,size_t);
static int ActorMapPreviousTurret(const C1MapPathOperation*,const cod1ActorRecord_t*);
#include "g_cod1_actor_map_combat.inc"
#include "g_cod1_actor_map_pain.inc"
#include "g_cod1_actor_map_turret.inc"
/* State 11. Selection and completion are separate operations. In
 * particular, a marker or a timer cannot substitute for the return of
 * the map's own traversal MAIN. */
extern GscLocomotionMainResult gsc_session_owned_traverse_main(GscSession*,uint64_t,
 GscEntityExecutionCertificate,GscNodeScriptRef,uint64_t);
static int ActorMapTraversalSight(const C1MapPathOperation*op,const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!GscMapTraverseSource(m->currentSource)||!m->selectionSerial||
    m->lastSelectionFrame!=a->mapPath.frame||a->mapPath.source!=m->currentSource||
    a->mapPath.kind!=1||a->mapPath.category<4||a->mapPath.category>6)return 0;
 if(ActorMapTraverseActive(a))
  return ActorMapTraverseStack(a)&&m->currentSource==GscMapTraverseKey(a->mapTraverse.edge.script.entry);
 return op->traverseSelection==m->selectionSerial&&op->traverseSource==m->currentSource&&
  a->serial==op->frame.clock.owner.lease.serial&&!ActorMapTraverseOwned(a);
}
static int ActorMapTraverseTransition(void*ctx,int phase,int state,int related,int*out){
 C1MapOverlay*p=ctx;
 C1MapEngagement*c=&p->combat;
 cod1ActorRecord_t*a=c->actor;
 if(state!=11)return ActorMapOverlayTransition(ctx,phase,state,related,out);
 if(!out||!ActorMapPathOwner(c->operation)||!ActorLeaseValid(c->owner))return 0;
 *out=0;
 if(phase==COD1_ACTOR_STATE_EXIT)return a->mapTraverse.ending&&related==a->turretMount.currentStack[0];
 if(phase!=COD1_ACTOR_STATE_ENTER||a->mapTraverse.ending)return 0;
 a->defaults.allocation.cell024c=2;
 return 1;
}
static int ActorMapTraverseConsume(C1MapOverlay*p,int pop){
 C1MapEngagement*c=&p->combat;
 cod1ActorRecord_t*a=c->actor;
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t cb={p,ActorMapTraverseTransition};
 int base=a->turretMount.currentStack[0];
 if(!ActorMapTraverseStack(a)||!ActorMapPathOwner(c->operation)||!ActorLeaseValid(c->owner))return 0;
 ActorControllerActualRead(a,&actual);
 if(pop){
  if(!a->mapTraverse.ending||!ActorMapTraverseActive(a)||
     queue.command_count||!Cod1ActorCriticalAppend(&queue,3,0))return 0;
  --queue.top;
 }else if(a->mapTraverse.ending||queue.command_count!=1||ActorMapTraverseActive(a))return 0;
 if(!Cod1ActorStateConsume(&actual,&queue,c->now,&cb)||queue.command_count||
    (pop?actual.top!=0:(actual.top!=1||actual.stack[1]!=11))||queue.top!=actual.top||
    (actual.stack[0]!=1&&actual.stack[0]!=2&&actual.stack[0]!=4)||
    !ActorMapPathOwner(c->operation)||!ActorLeaseValid(c->owner))return 0;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 ++a->scriptedController.revision;
 if(!pop)return ActorMapTraverseActive(a)&&ActorMapTraverseStack(a);
 a->mapPath.motionReturn.selection=a->mapTraverse.ending;
 a->mapPath.motionReturn.frame=c->operation->frame.request.generation;
 a->mapPath.motionReturn.mode=a->nativeMode264;
 a->mapPath.motionReturn.source=a->scriptedController.currentSource;
 memset(&a->mapTraverse,0,sizeof(a->mapTraverse));
 if((base==1||base==2)&&actual.stack[0]==2&&!ActorMapOpenCombat(c))return 0;
 return ActorMapControllerStack(a);
}
static int ActorMapTraverseReplan(C1MapOverlay*p){
 C1MapEngagement*c=&p->combat;
 C1MapPathOperation*op=c->operation;
 cod1ActorRecord_t*a=c->actor;
 cod1ActorRouteRequest_t request={0};
 C1PNActorRouteResult result={0};
 const unsigned char*path=(const unsigned char*)a->defaults.pathWords;
 const float*origin=g_entities[c->owner->entity.slot].r.currentOrigin;
 /* 6521D requests +700, even when a later script already cleared
  * the count. The following base Think owns the current script goal. */
 request.actor=c->owner->entity;request.time=c->now;request.allowTraverse=1;
 memcpy(request.goal,path+0x38c,12);
 if(!C1MMP14_Vec(request.goal)||!ActorMapClearPath(a,origin))return 0;
 op->traverseSelection=a->mapTraverse.ending=a->scriptedController.selectionSerial;
 op->traverseSource=a->scriptedController.currentSource;
 op->actor=*a;op->sentient=*c->member;op->actor.pathPlanning=1;
 return G_Cod1ActorRoutePublish(c->session,c->id,&request,ActorMapPathPlanning,op,&result)&&
  ActorMapPathOwner(op)&&ActorLeaseValid(c->owner)&&ActorMapRouteGoal(c->owner,a)&&
  ActorMapTraverseConsume(p,1)&&ActorMapTraversalSight(op,a);
}
static int ActorMapTraverseStep(GscSession*s,uint64_t id,C1MapPathOperation*op,
 int*selected,char*error,size_t cap){
 C1MapPoseCall*f=&op->frame;
 const cod1ActorLease_t*l=&f->clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 const int now=f->request.now;
 C1MapOverlay p={{l,a,cod1Sentients+l->sentientIndex,now,op,s,id},error,cap};
 const int entering=!ActorMapTraverseActive(a);
 cod1NegotiationPair_t edge=a->mapTraverse.edge;
 const int key=GscMapTraverseKey(edge.script.entry);
 *selected=0;
 if(now<0||now>INT_MAX-2000||m->revision>=UINT64_MAX-4||a->mapTraverse.ending||
    !key||edge.sessionId!=id||!ActorMapTraverseStack(a)||!ActorMapPathOwner(op)||
    !ActorLeaseValid(l)||!G_Cod1NodeGraphNegotiationCurrent(&edge)||
    m->lastSelectionFrame!=a->mapPath.frame||m->currentSource!=a->mapPath.source||
    !m->selectionSerial||m->lastSelectionFrame>=f->request.generation)return 0;
 if(entering){
  if(!ActorMapTraverseConsume(&p,0))return 0;
 }else{
  GscEntityExecutionCertificate cert={0};
  GscLocomotionMainResult result;
  const uint64_t selection=m->selectionSerial;
  if(m->currentSource!=key||!ActorMapTraversalSight(op,a))return 0;
  cert.owner=l->entity;cert.serial=l->serial;cert.current=ActorInheritedCertificate;
  result=gsc_session_owned_traverse_main(s,id,cert,edge.script,selection);
  if(!ActorMapPathOwner(op)||!ActorLeaseValid(l)||m->selectionSerial!=selection||
     !ActorMapTraversalSight(op,a)||memcmp(&edge,&a->mapTraverse.edge,sizeof(edge))||
     !G_Cod1NodeGraphNegotiationCurrent(&edge))return 0;
  if(result.ok==GSC_MAP_OVERLAY_ENDED){
   if(!ActorMapTraverseReplan(&p))return 0;
   if(g_debugMove.integer)
    G_Printf("[map traverse] returned owner=%u tick=%d base=%d key=%d count=%d\n",
     l->entity.slot,now,a->turretMount.currentStack[0],key,
     C1PFShort((const unsigned char*)a->defaults.pathWords,0x380));
   return 1;
  }
  if(result.ok!=GSC_MAP_MAIN_RUNNING){
   if(error&&cap&&*result.error)Q_strncpyz(error,result.error,cap);
   return 0;
  }
 }
 if(!ActorMapContactDispatch(l,a,now)||!ActorMapPathObserve(op,error,cap)||
    !ActorMapTraverseStack(a)||memcmp(&edge,&a->mapTraverse.edge,sizeof(edge))||
    !G_Cod1NodeGraphNegotiationCurrent(&edge))return 0;
 a->mapPath.frame=f->request.generation;a->mapPath.goal=a->goal.assignment;
 a->mapPath.source=key;a->mapPath.kind=1;
 a->mapPath.category=ActorMapTraverseCategory(a->defaults.allocation.cell024c);
 if(!ActorMapTraverseSource(a))return 0;
 if(g_debugMove.integer&&(entering||a->mapPath.category!=a->defaults.allocation.cell025c))
  G_Printf("[map traverse] %s owner=%u tick=%d base=%d key=%d mode=%u category=%d\n",
   entering?"entered":"step",l->entity.slot,now,a->turretMount.currentStack[0],key,
   a->defaults.allocation.cell024c,a->mapPath.category);
 *selected=1;
 return 1;
}

/* A moving leader can move into range without changing the order.
 * The successful empty search, including the exact retired path, is
 * the only receipt for handing that same selection to STOP. */
static int ActorMapRetiredFollowOwner(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 uint64_t frame,const C1MapPathOperation*search){
 const cod1ActorRecord_t*prior=&search->actor;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const unsigned char*p=(const unsigned char*)prior->defaults.pathWords;
 const float*origin=g_entities[l->entity.slot].r.currentOrigin;
 unsigned char retired[C1PF_BYTES];
 if(search->frame.request.generation!=frame||search->frame.request.now!=level.time||
    a->serial!=l->serial||prior->serial!=l->serial||a->mapPath.frame!=frame-1||
    a->goal.assigned||a->positionAssignment!=a->goal.assignment||a->mapPath.goal!=a->goal.assignment||
    a->turretMount.mounted||a->turretMount.claimedNode40||a->scriptedAux.link!=FRESH_LINK_UNATTACHED||
    !s->followDirect||!s->followPending||!s->followSerial||s->followTime!=level.time||
    s->rawGoal.node0040||s->claimGraph||s->chainGraph!=a->goalGraphReceipt||
    !search->sentient.followDirect||!search->sentient.followPending||
    search->sentient.followSerial!=s->followSerial||search->sentient.followTime!=s->followTime||
    search->sentient.chainGraph!=s->chainGraph||memcmp(&s->rawGoal,&search->sentient.rawGoal,sizeof(s->rawGoal))||
    !ActorFollowTarget(s)||a->rawGoalCell078f||a->defaults.cell0774||
    a->mapPath.kind||a->mapPath.source<2||a->mapPath.category!=1||a->scriptedController.timer28!=500||
    a->defaults.allocation.cell025c!=1||a->defaults.allocation.cell0120!=2||
    a->defaults.lifeWords[(0x35c-0x26c)/4]!=2047||a->mapPath.contact.serial||
    a->mapPath.singleWait||a->mapPath.timeout<0||a->mapPath.timeout>level.time||ActorMapYieldState(a)||
    !prior->pathPlanning||prior->goalGraphReceipt!=a->goalGraphReceipt||
    prior->pathGraphReceipt!=a->goalGraphReceipt||memcmp(&prior->goal,&a->goal,sizeof(a->goal))||
    memcmp(&prior->scriptedController,&a->scriptedController,sizeof(a->scriptedController))||
    memcmp(&prior->mapPath,&a->mapPath,sizeof(a->mapPath))||
    C1PFShort(p,0x380)<=0||!C1PFData(p,origin)||!C1PFRetire(retired,p,origin))return 0;
 C1PFSetWord(retired,0x380,0);
 return !memcmp(retired,a->defaults.pathWords,sizeof(retired));
}
/* After the physical range, contact and facing checks, a returning
 * script or new node can choose STOP without a route. The previous
 * selection has to be the one that owned the actual actor frame.
 * Arrival is still evaluated by the post-movement goal check. */
static int ActorMapRestOwner(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const GscActorControllerPrefixRun*run,uint64_t frame,const C1MapPathOperation*emptySearch){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!a->alive||a->combat.active||a->motion.busy||a->motion.active||a->motion.model||
    a->turretMount.currentStack[0]!=4||a->critical.stack[0]!=4||a->turretMount.currentTop||a->critical.top||
    a->critical.command_count||a->pathPlanning||a->pathGraphReceipt||
    C1PFWord((const unsigned char*)a->defaults.pathWords,0x380)||
    !a->goal.assignment||!a->goalGraphReceipt||!m->entered||m->invalid||m->force250||
    !m->selectionSerial||m->actorSerial!=l->serial||!m->lastSelectionFrame||
    m->lastSelectionFrame>=frame)return 0;
 if(run)return ActorMapResumedOwner(l,a,run,frame)&&ActorMapRouteGoal(l,a);
 if(m->resumed4||m->currentSource<1||m->currentSource>3||m->currentSource!=a->mapPath.source||
    m->lastSelectionFrame!=a->mapPath.frame||m->nativeClass268!=a->mapPath.kind)return 0;
 if(ActorMapStopped(a))return 1;
 if(ActorMapWallRetired(a))return ActorMapRouteGoal(l,a);
 if(emptySearch&&ActorMapRetiredFollowOwner(l,a,frame,emptySearch))return ActorMapRouteGoal(l,a);
 /* Reassigning the same node increments assignment without changing
  * XYZ. A different node can clear both path counts during motion. */
 return (a->goal.assigned||a->positionAssignment==a->goal.assignment)&&
  a->mapPath.goal&&a->mapPath.goal<a->goal.assignment&&
   (ActorMapStopShape(a)||ActorMapGoalReplaced(a))&&ActorMapRouteGoal(l,a);
}
/* A sentient can acquire an enemy before its scripted clip finishes.
 * The selected enemy does not replace the script destination. */
static int ActorMapRoutePosition(const cod1ActorLease_t*l,C1PostinitPosition*v){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 cod1ActorLease_t target;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 int follow=s->rawGoal.entityGoal.epoch!=0;
 if((follow&&!ActorFollowTarget(s))||!ActorGoalReadPosition(l,v,&target,follow))return 0;
 /* ActorGoalReadPosition admitted either the exact leased target or
  * the canonical empty reference. A detach can precede this visit. */
 return !a->combat.active||ActorRefEqual(&a->combat.enemy,&target.entity);
}
/* 592B0. The comparison is strict at every boundary. A state can still
 * receive its animation completion at exactly ten seconds. */
static int ActorMapCriticalLimit(int now,int entered){
 int age;
 if(entered<0||now<entered)return -1;
 age=now-entered;
 return age>10000?10000:age>7500?7500:age>5000?5000:age>2500?2500:0;
}
static int ActorMapConsumeState(cod1ActorRecord_t*a,int now,int expire){
 const int base=!a->combat.active?4:a->turretMount.currentStack[0]==1&&ActorCoverBinding(a)?1:2;
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t callbacks={a,ActorLocomotionState};
 ActorControllerActualRead(a,&actual);
 /* The think function queues operation 3 directly, independently of
  * the script-method disable flag. Reuse its pop/reduction primitive. */
 if(expire&&(queue.command_count||queue.top!=1||actual.top!=1||
    actual.stack[1]!=COD1_CRITICAL_STATE||Cod1ActorCriticalEnd(&queue,0)!=COD1_CRITICAL_LEFT))return 0;
 if(!Cod1ActorStateConsume(&actual,&queue,now,&callbacks)||actual.stack[0]!=base||
    (actual.top!=0&&(expire||actual.top!=1||actual.stack[1]!=COD1_CRITICAL_STATE)))return 0;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 return 1;
}
static int ActorMapDeathStep(C1MapPoseCall*);
static int ActorMapCompleteDeath(C1MapPoseCall*);
typedef struct {const C1MCRequest*q;const C1MCPrepared*row;} C1FollowFrame;
static int ActorMapFollowCurrent(void*ctx){
 const C1FollowFrame*c=ctx;
 return G_Cod1GscMapPoseCurrent(c->q,c->row);
}
/* Preserve a specific VM or GAME error. If a checked owner refused
 * without text, keep the same phase in the console and error dialog. */
static int ActorMapRouteFailure(const cod1ActorLease_t*l,int stage,char*error,size_t cap){
 static const char *const phases[]={
  "frame or route owner","goal, contact or delay","path publication","gait or stationary scan",
  "animation MAIN","selection confirmation","first goal","bind position","running goal owner",
  "follow update","observation","combat","state queue","death entry","death completion",
  "pain","turret","contact dispatch","critical overlay","rest at goal","frame allocation","combat exit","traversal",
  "scripted combat resume","custom resume"
 };
 if(error&&cap&&!error[0]){
  const char*phase=(unsigned)stage<sizeof(phases)/sizeof(phases[0])?phases[stage]:"unknown phase";
  snprintf(error,cap,"actor %u/%u route %d: %s",l->entity.slot,l->entity.generation,stage,phase);
 }
 return 0;
}
#include "g_cod1_actor_custom_visit.inc"
int G_Cod1MapActorRoute(GscSession*s,uint64_t id,const C1MCRequest*q,const C1MCPrepared*row,
 const GscActorControllerPrefixRun*run,char*error,size_t cap){
 C1MapPathOperation*c;
 const cod1ActorLease_t*l;
 cod1ActorRecord_t*a;
 const cod1SentientRecord_t*t;
 const cod1ActorScriptedController_t*m;
 unsigned i;
 int routeQuery;
 C1PostinitPosition v={0};
 cod1ActorRouteRequest_t request={0};
 GscEntityExecutionCertificate cert={0};
 GscLocomotionMainResult main;
 int ok=0,stage=0,oldSource,forced,leftCombat=0,returnedPain=0;
 const C1MapPathOperation*emptySearch=NULL;
 const char*restGate=NULL,*pathGate=NULL;
 uint64_t selection,first=0,fromCustom=0;
 if(!s||!q||!id||id!=q->binding.bank.id||!row||
    (run&&(run->record_present||run->frontier!=GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD||
      !run->task_serial||!run->main_receipt))||
    !G_Cod1GscMapPoseCurrent(q,row))return 0;
 l=&row->lease;i=l->actorIndex;
 if(!ActorLeaseValid(l)||i>=COD1_ACTOR_CAPACITY||l->kind!=COD1_ACTOR_LEASE_ACTOR||
    (run&&(!ActorRefEqual(&l->entity,&run->entity)||run->actor_serial!=l->serial)))return 0;
 a=cod1Actors+i;t=cod1Sentients+l->sentientIndex;m=&a->scriptedController;
 if(!run&&ActorCustomRequested(a)){
  const int visit=ActorCustomVisit(s,id,q,row,error,cap);
  if(visit!=C1_CUSTOM_RESUME_BASE)return visit;
  if(!G_Cod1GscMapPoseCurrent(q,row)||!ActorLeaseValid(l)||!ActorMapFaceBound(i)||
     !ActorCustomReturned(a,q->generation)||!ActorMapRouteGoal(l,a))return ActorMapRouteFailure(l,24,error,cap);
  fromCustom=m->selectionSerial;
 }
 if(!run&&a->alive&&!m->selectionSerial){
  if(!ActorMapFirstGoal(l,a))return ActorMapRouteFailure(l,6,error,cap);
  first=m->initTask;
 }else if(a->alive&&!a->goal.assigned&&!a->goal.assignment&&
    !ActorMapBindPosition(l,a,run,q->generation))return ActorMapRouteFailure(l,7,error,cap);
 selection=m->selectionSerial;oldSource=m->currentSource;
 if(!run&&!first&&!fromCustom&&a->alive){
  C1MapGoalOwner owner={0};
  if(a->mapPath.goal>a->goal.assignment||m->lastSelectionFrame>=q->generation||
     ActorMapRunningGoalOwner(l,&owner,0)!=2)return ActorMapRouteFailure(l,8,error,cap);
 }
 if(a->alive&&t->rawGoal.entityGoal.epoch){
  C1FollowFrame follow={q,row};
  if(!ActorMapRouteGoal(l,a)||!ActorRefreshFollowGoal(a,cod1Sentients+l->sentientIndex,
     error,cap,ActorMapFollowCurrent,&follow))return ActorMapRouteFailure(l,9,error,cap);
 }
 c=calloc(1,sizeof(*c));if(!c)return ActorMapRouteFailure(l,20,error,cap);
 c->firstInit=first;c->customSelection=fromCustom;
 c->frame.clock.q=q;c->frame.clock.owner=*row;c->frame.borrowed=row;c->frame.request=*q;
 c->frame.record=cod1GenericActors[i].revision;c->frame.tree=cod1ActorXAnim[i].tree.revision;
 if(!a->alive){
  stage=13;
  if(run||!ActorMapDeathReady(row,q->generation)||!ActorMapPublishCurrent(&c->frame))goto done;
  if(a->turretMount.currentStack[0]==3){
   C1MapEngagement mount={l,a,t,q->now,c,s,id};
   if(!ActorMapTurretDeathExit(&mount,error,cap))goto done;
  }
  if(!ActorMapDeathStep(&c->frame))goto done;
  goto selected;
 }
 if(!ActorMapPublishCurrent(&c->frame)||!ActorMapRouteGoal(l,a)||
    (run&&(!m->resumed4||m->currentSource!=4||m->selectionSerial!=run->selection_serial||!ActorControllerUnrouted(a)))||
    m->force250||(first?(first!=m->initTask||!ActorMapFirstVisit(l,a)):!m->selectionSerial)||
    /* EXIT9 has popped the script. The resumed cover base may have
     * released its claim at SUSPEND and cannot pass an ordinary cover
     * check until re-entry chooses and binds a new node. */
    (run&&a->combat.active?(fromCustom||!ActorMapScriptedResumeOwner(l,a,run,q->generation)):
                            !ActorMapControllerStack(a))||a->motion.busy||a->motion.model||
    a->stationaryGoal||a->pathPlanning||cod1NormalRecords[i]||cod1MapTrees.projection[i].queued.selection||
    !ActorMapRoutePosition(l,&v))goto done;
 /* Consume the real transition before choosing the state to visit.
  * A GSC goal change can coincide with the exit from the stop blend. */
 if((run||fromCustom)&&a->combat.active){
  C1MapOverlay resume={{l,a,t,q->now,c,s,id},error,cap};
  stage=23;
  if(run){c->returned=run;c->completion=*run;}
  c->actor=*a;c->sentient=*t;
  if(!ActorMapResumeScriptedCombat(&resume)||!ActorMapRoutePosition(l,&v))goto done;
  leftCombat=!a->combat.active;
 }
 stage=12;
 if(!run&&ActorMapTraverseOwned(a)){
  int traverse;
  stage=22;
  if(!ActorMapTraverseStep(s,id,c,&traverse,error,cap))goto done;
  if(traverse)goto selected;
  if(!ActorMapRoutePosition(l,&v))goto done;
  stage=12;
 }
 if(!run&&(ActorMapPainCurrent(a)||(a->critical.top==1&&a->critical.stack[1]==7)||
    ((a->turretMount.currentTop==2||a->critical.top==2)&&ActorMapPainCritical(a)))){
  int pain;
  stage=15;
  if(!ActorMapPainStep(s,id,c,&pain,error,cap))goto done;
  if(pain)goto selected;
  returnedPain=ActorMapPainRest(a,q->generation);
  stage=12;
 }
 if(!run&&a->critical.command_count){
  if(ActorMapCoverQueued(a)){
   if(!ActorMapConsumeCover(l,q->now))goto done;
  }else if(ActorMapCoverExitQueued(a)){
   C1MapEngagement leave={l,a,cod1Sentients+l->sentientIndex,q->now,c,s,id};
   if(!ActorMapChangeCover(&leave,2))goto done;
  }else{
   /* Only the actual queued POP may carry a completed approach through
    * RESUME. The same operation rechecks the pair after observation. */
   ActorMapApproachPop(c,a,q->now,0);
   if(!ActorMapConsumeState(a,q->now,0))goto done;
  }
 }
 if(!run&&a->turretMount.currentTop){
  int limit=ActorMapCriticalLimit(q->now,m->criticalEnteredMs);
  if(limit<0)goto done;
  if(limit>0)G_Printf("[map critical] owner=%u tick=%d entered=%d limit=%d abort=%d label=%s\n",
   l->entity.slot,q->now,m->criticalEnteredMs,limit,limit==10000,a->criticalHasLabel?a->criticalLabel:"");
  if(limit==10000&&!ActorMapConsumeState(a,q->now,1))goto done;
 }
 if(!a->turretMount.currentTop&&(a->turretMount.requestedGun.epoch||a->turretMount.currentStack[0]==3)){
  C1MapEngagement mount={l,a,t,q->now,c,s,id};
  int visit;
  stage=16;
  if(!ActorMapTurretVisit(&mount,run,&visit,error,cap))goto done;
  if(visit)goto selected;
 }
 stage=17;
 if((!run||c->returned)&&!ActorMapContactDispatch(l,a,q->now))goto done;
 stage=10;
 /* A resumed combat entry requires the underlying Think's own
  * observation, as on return from pain or traversal. */
 if((!run||c->returned)&&!ActorMapPathObserve(c,error,cap))goto done;
 if(!run&&a->turretMount.currentTop){
  /* 593BE retains the active source. On leaving cover a stop or a
   * travel MAIN can still own the previous mode. Use the same movement
   * and selection checks as ActorMapMotionStep before rolling the frame. */
  stage=18;
  if(!ActorMapOrdinaryStack(a)||m->currentSource!=a->mapPath.source||
     !(a->combat.active?ActorMapRetainedCombatShape(a):ActorMapCriticalRoute(a))||
      (a->defaults.allocation.cell025c!=a->mapPath.category&&!ActorMapSearchMotionCategory(a)&&
       !ActorMapStopReturnCategory(a)&&!ActorCustomArrivalMotion(a)&&
       !(ActorMapCombatMoving(a)&&ActorMapTravelReturnCategory(a)))||
      m->nativeClass268!=a->mapPath.kind)goto done;
  if(a->combat.active){
   C1MapEngagement held={l,a,t,q->now,c,s,id};
   if(!ActorMapRetainedHeadingSight(&held))goto done;
  }
  ActorMapStageCritical(a,q->generation);
  goto selected;
 }
 /* 72F60 can clear an opponent between frames. Give ranking its
  * normal opportunity to replace it first. Only the base state may
  * leave combat. A queued pain/critical overlay keeps its own turn. */
 if(t->enemyKnown&&!t->enemy.epoch&&a->combat.active){
  C1MapEngagement leave={l,a,t,q->now,c,s,id};
  const int base=a->turretMount.currentStack[0];
  stage=21;
  if((run&&c->returned!=run)||first||c->releasedTurret||!ActorMapPathPlanning(c)||
     (a->mapPath.timeout>q->now&&!ActorMapCombatWait(a,q->now))||
     !ActorMapEndCombat(&leave)||!ActorMapPathObserve(c,error,cap)||
     !ActorMapRoutePosition(l,&v))goto done;
  leftCombat=1;
  if(g_debugMove.integer>1)
   G_Printf("[combat exit] owner=%u tick=%d base=%d goal=%llu next=%u\n",
     l->entity.slot,q->now,base,(unsigned long long)a->goal.assignment,t->enemy.slot);
 }
 if(!run&&g_debugMove.integer>1&&(q->now%500==0||t->enemy.epoch))
  G_Printf("[map observe] owner=%u tick=%d enemy=%d slot=%u threat=%d\n",l->entity.slot,q->now,!!t->enemy.epoch,t->enemy.slot,a->nativeThreatCount7c8);
goalDecision:
 stage=1;
 routeQuery=ActorMapRouteQuery(l,a,q->now);
 if(routeQuery==C1_ROUTE_INVALID)goto done;
 if(!t->enemyKnown)goto done;
 if(t->enemy.epoch||a->combat.active){
  C1MapEngagement goal={l,a,t,q->now,c,s,id};
  int enter=1;
  stage=11;
  if(run&&!c->returned){
   /* The returning scripted visit has already done its observation.
    * Bind that state before the normal state-4 combat decision. */
   c->returned=run;c->completion=*run;
   memcpy(&c->actor,a,sizeof(*a));memcpy(&c->sentient,t,sizeof(*t));
  }
  if(!a->combat.active&&!ActorMapGoalCombat(&goal,&enter))goto done;
  if(enter){
   const int decision=ActorMapCombatStep(s,id,c,error,cap);
   if(decision==1)goto selected;
   /* ENTER4 can preserve the selected opponent. Revisit 65320 with
    * its own perception pass before selecting a movement source. */
   if(decision!=C1_COMBAT_RESUME_GOAL||a->combat.active||
      a->turretMount.currentStack[0]!=4||!ActorMapOrdinaryStack(a)||
      !ActorMapPathObserve(c,error,cap)||!ActorMapRoutePosition(l,&v))goto done;
   leftCombat=1;
   goto goalDecision;
  }
  if(g_debugMove.integer>1&&q->now%500==0)
   G_Printf("[map goal sight] owner=%u tick=%d enemy=%u state=4 goal=%llu\n",
    l->entity.slot,q->now,t->enemy.slot,(unsigned long long)a->goal.assignment);
 }
 if((a->mapPath.contact.serial&&!ActorMapContactHeld(l,a))||
    (a->mapPath.timeout>q->now&&!leftCombat&&!ActorMapOrdinaryWait(a,q->now)&&
     !(returnedPain&&routeQuery==C1_ROUTE_WAIT&&ActorMapPainWait(a,q->now,q->generation)))||
    !isfinite(v.radius)||v.radius<0||
    !isfinite(a->nativeData.actor.cell074c)||a->nativeData.actor.cell074c<0)goto done;
 /* A completed search can publish no points (an isolated node, a
  * blocked connection or a cleared path). A zero-length route uses the
  * ordinary stationary scan without dropping or completing the order.
  * The next visit can plan again against the current world. */
 if(C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)||
    (routeQuery!=C1_ROUTE_WAIT&&!C1TargetRange(v.position,v.goal,a->nativeData.actor.cell074c))){
  stage=2;
  memcpy(&c->actor,a,sizeof(*a));memcpy(&c->sentient,t,sizeof(*t));
  request.actor=l->entity;request.time=q->now;request.moveAllowanceSquared=25.0f;request.allowTraverse=1;
  memcpy(request.goal,t->rawGoal.position,sizeof(request.goal));
  c->actor.pathPlanning=1;
  pathGate="publish";
  if(!ActorRoutePublishValue(s,id,request,ActorMapPathPlanning,c))goto done;
  /* The follow case needs the pre-search path. Combat and CUSTOM
   * returns instead compare the committed, idle owner after STOP. */
  if((leftCombat||fromCustom)&&!C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)){
   pathGate="empty return";
   if(!ActorRouteEmptyResult(&c->actor,&c->sentient,a,t))goto done;
  }
  pathGate="frame";
  if(!ActorMapPublishCurrent(&c->frame))goto done;
  pathGate="goal";
  if(!ActorMapRouteGoal(l,a))goto done;
  if(C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)>0){
   stage=3;
   if(!ActorMapChoosePath(c,l,a,q->now,q->generation))goto done;
   goto selected;
  }
  pathGate="empty route";
  if(a->pathGraphReceipt||C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)||
     C1PFShort((const unsigned char*)a->defaults.pathWords,0x382)||
     !ActorMapRoutePosition(l,&v))goto done;
  emptySearch=c;
 }
 {
  /* A pathless position can also be the result of leaving state 9
   * or setting a different goal inside the actual radius. */
  cod1ActorLease_t peer;
  int source;
  stage=19;restGate="goal references";
  if(v.node40||((v.node8||v.node4c)&&!ActorFollowTarget(t)))goto done;
  restGate="stationary scan";
  if(!ActorMapRestSource(l,q->now,&peer,&source))goto done;
  restGate=leftCombat?"combat return":first?"first visit":c->releasedTurret?"turret release":
    c->traverseSelection?"traversal return":"prior selection";
  if(leftCombat){
   if(a->combat.active||a->turretMount.currentStack[0]!=4||!ActorMapOrdinaryStack(a)||
      !ActorMapPathPlanning(c)||!ActorMapRouteGoal(l,a))goto done;
  }else if(first||c->releasedTurret){
   if(run||!(first?ActorMapFirstVisit(l,a):
      (ActorMapPreviousTurret(c,a)&&a->turretMount.currentStack[0]==4&&!a->combat.active))||
      !ActorMapRouteGoal(l,a))goto done;
  }else if(fromCustom){
   restGate="custom return";
   if(run||fromCustom!=m->selectionSerial||!ActorCustomReturned(a,q->generation)||
      !ActorMapPathPlanning(c)||!ActorMapRouteGoal(l,a))goto done;
  }else if(c->traverseSelection){
   if(run||!ActorMapTraversalSight(c,a)||a->combat.active||a->turretMount.currentStack[0]!=4||
      !ActorMapControllerStack(a)||!ActorMapRouteGoal(l,a))goto done;
  }else if(returnedPain){
   restGate="pain return";
   if(run||!ActorMapPainRest(a,q->generation)||!ActorMapControllerStack(a)||
      !ActorMapRouteGoal(l,a)||a->pathPlanning||a->motion.busy||a->motion.active||a->motion.model||
      C1PFWord((const unsigned char*)a->defaults.pathWords,0x380))goto done;
  }else if(!ActorMapRestOwner(l,a,run,q->generation,emptySearch))goto done;
  restGate="separation peer";
  if(peer.serial&&!ActorMapSeparationPeer(l,&peer))goto done;
  a->mapPath.contact=peer;
  a->mapPath.goal=a->goal.assignment;a->mapPath.source=source;
  a->mapPath.category=7;a->mapPath.kind=0;
  /* 655D3/65517. Once the route has gone, an explicit goal yaw
   * selects face-angle. Otherwise a reached goal selects interest. */
  a->defaults.allocation.cell0120=!a->rawGoalCell078f?2:t->defaults.cell0020==-1.0f?4:5;
  a->mapPath.frame=q->generation;
 }
selected:
 stage=4;
 if(fromCustom&&(fromCustom!=m->selectionSerial||oldSource!=GSC_MAP_CUSTOM||
    !ActorCustomResumeOwner(a)||!ActorMapPublishCurrent(&c->frame)||!ActorLeaseValid(l)||
    !GscMapOrdinarySource(a->mapPath.source)||a->mapPath.source==GSC_MAP_DEATH||
    a->mapPath.source==GSC_MAP_PAIN))goto done;
 forced=m->force250!=0;
 cert.owner=l->entity;cert.serial=l->serial;cert.current=ActorInheritedCertificate;
 if(GscMapTraverseSource(a->mapPath.source)){
  cod1NegotiationPair_t edge=a->mapTraverse.edge;
  if(!ActorMapTraverseSource(a)||edge.sessionId!=id||!G_Cod1NodeGraphNegotiationCurrent(&edge))goto done;
  main=gsc_session_owned_traverse_main(s,id,cert,edge.script,0);
  if(!ActorLeaseValid(l)||memcmp(&edge,&a->mapTraverse.edge,sizeof(edge))||
     !G_Cod1NodeGraphNegotiationCurrent(&edge))goto done;
 }else main=gsc_session_owned_locomotion_main(s,id,cert,a->mapPath.source);
 if(!main.ok){
  G_Printf("[map route] MAIN refused owner=%u tick=%d error=%s\n",l->entity.slot,q->now,main.error);
  if(error&&cap&&*main.error)Q_strncpyz(error,main.error,cap);
  goto done;
 }
 if(main.ok==GSC_MAP_MAIN_BODY){
  stage=14;
  if(run||a->alive||oldSource!=GSC_MAP_DEATH||!ActorMapDeathSource(a)||
     m->currentSource!=oldSource||selection!=m->selectionSerial||
     m->lastSelectionFrame!=q->generation||!ActorMapPublishCurrent(&c->frame)||
     !ActorMapCompleteDeath(&c->frame))goto done;
  ok=2;goto done;
 }
 stage=5;
 if(!G_Cod1GscMapPoseCurrent(q,row)||!ActorLeaseValid(l)||m->resumed4||
    m->currentSource!=a->mapPath.source||m->selectionSerial!=selection+(forced||oldSource!=m->currentSource)||m->force250||
    m->lastSelectionFrame!=q->generation||!ActorMapRouteGoal(l,a))goto done;
 if(fromCustom&&(!ActorCustomResumeOwner(a)||m->selectionSerial!=fromCustom+1))goto done;
 if(c->releasedTurret){
  if(GscMapTurretSource(m->currentSource)||!GscMapOrdinarySource(m->currentSource)||a->turretMount.mounted)goto done;
  memset(&a->mapTurret,0,sizeof(a->mapTurret));
 }
 ok=1;
done:
 if(!ok)ActorMapRouteFailure(l,stage,error,cap);
 if(!ok)G_Printf("[map route] rejected owner=%u tick=%d stage=%d enemyKnown=%d enemy=%d/%u hit=%u contact=%llu path=%d\n",
  l->entity.slot,q->now,stage,t->enemyKnown,!!t->enemy.epoch,t->enemy.slot,a->defaults.lifeWords[(0x35c-0x26c)/4],
  a->mapPath.contact.serial,C1PFShort((const unsigned char*)a->defaults.pathWords,0x380));
 if(!ok&&stage==2)
  G_Printf("[map path] owner=%u tick=%d gate=%s goal=(%.2f %.2f %.2f)\n",
    request.actor.slot,request.time,pathGate,request.goal[0],request.goal[1],request.goal[2]);
 if(!ok&&stage==19)
  G_Printf("[map rest] owner=%u tick=%d gate=%s exit=%d base=%d source=%d mode=%u claim=%u wait=%d\n",
    l->entity.slot,q->now,restGate,leftCombat,a->turretMount.currentStack[0],m->currentSource,
    a->defaults.allocation.cell0134,t->rawGoal.node0040,a->mapPath.timeout);
 if(!ok&&(stage==10||stage==18))
  G_Printf("[map observation] owner=%u tick=%d action=%d current=%d/%d/%d planned=%d/%d/%d "
   "source=%d/%d category=%d/%d requested=%d class=%d/%d frame=%llu/%llu/%llu goal=%llu/%llu "
   "wait=%d single=%d pair=%llu/%llu retry=%d tail=%d\n",
   l->entity.slot,q->now,m->timer28,a->turretMount.currentStack[0],a->turretMount.currentTop,
   a->turretMount.currentStack[1],a->critical.stack[0],a->critical.top,a->critical.stack[1],
   m->currentSource,a->mapPath.source,a->defaults.allocation.cell025c,a->mapPath.category,
   m->requestedCategory260,m->nativeClass268,a->mapPath.kind,m->lastSelectionFrame,a->mapPath.frame,
   q->generation,a->mapPath.goal,a->goal.assignment,a->mapPath.timeout,a->mapPath.singleWait,
   a->avoidance778.serial,a->avoidance77c.serial,a->defaults.cell0774,
   C1PFShort((const unsigned char*)a->defaults.pathWords,0x38a));
 free(c);return ok;
}
/* Observe the unique PM contact before touch callbacks can retire either
 * allocation. The reference is meaningful only to the same map/actor. */
void G_Cod1MapActorPlayerContact(gentity_t*player,gentity_t*other){
 GscEntityRef ref,hit;
 cod1ActorLease_t self,target;
 if(!cod1GenericMapOwner.program||!player||!other||player!=g_entities||
    !player->client||other->s.number<0||other->s.number>=ENTITYNUM_WORLD||
    !cod1ActorByEntity[other->s.number]||!G_Cod1EntityCapture(player,&ref)||
    !G_Cod1EntityCapture(other,&hit)||!SentientLeaseForEntity(&ref,&self)||
    !SentientLeaseForEntity(&hit,&target)||target.kind!=COD1_ACTOR_LEASE_ACTOR||
    self.kind!=COD1_ACTOR_LEASE_PLAYER||self.entity.epoch!=cod1GenericMapOwner.epoch)return;
 if(!cod1Actors[target.actorIndex].mapPath.contact.serial)
  cod1Actors[target.actorIndex].mapPath.contact=self;
}
/* Ordinary animation commands on the live map tree. Use the same command
 * decoder and sparse transaction as the retained locomotion clock. A map
 * tree has never been imported and must not enter ActorXAnimAcquire. */
extern int MapSessionPathCommand(const GscActorAnimationRequest*,int(*)(void*),void*,
 uint64_t,uint64_t,uint64_t,int,int,uint64_t);
extern int MapSessionPathAim(const GscActorLookRequest*,int(*)(void*),void*,
 uint64_t,uint64_t,uint64_t,int,int,uint64_t);
/* A note can wake unrelated GSC waiters before all prepared actors
 * have closed their frame. Only the clock driver's current STEP bucket
 * can vouch for a still open face clock, including on the second read. */
static int ActorMapBlendClock(const C1ActorMapCommand*m){
 const unsigned i=m->lease.actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const C1FaceFrame*f=cod1FaceFrames+i;
 return m->now==level.time&&ActorMapFaceBound(i)&&!f->count&&!f->nextNote&&
  ((f->done&&!f->open)||ActorMapSuppressedDeath(a,f)||(!f->done&&f->open&&f->frame>a->mapPath.frame&&
   G_Cod1GscMapPathPartial(&m->lease,f->identity,f->frame)))&&
  f->frame>=a->mapPath.frame&&
  (m->triggerPose?ActorMapTriggerPoseCurrent(m,cod1GenericActors+i):
                  (f->tick==level.time&&f->gameFrame==level.framenum));
}
/* A wait in an ordinary MAIN child can expire inside a trigger wave.
 * Validate the task in the open VM frame. Its last selection and the
 * closed animation tree still describe the preceding Actor step. */
static uint64_t ActorMapPathDispatch(const C1ActorMapCommand*m){
 const C1FaceFrame*f=cod1FaceFrames+m->lease.actorIndex;
 const C1ActorPoseRead*p=m->triggerPose;
 if(!ActorMapBlendClock(m))return 0;
 if(!p)return f->frame;
 if(!f->frame||p->frame!=f->frame||f->frame==UINT64_MAX||p->phase.generation!=f->frame+1)return 0;
 if(!ActorMapTriggerAim(m)&&(m->lookNodes||!m->q||(m->q->method!=GSC_ACTOR_INTERRUPT_POINT&&
    (m->q->method!=GSC_ACTOR_ANIMATION_SET||m->q->notify[0])&&
    !ActorMapTriggerPathEdit(m,cod1GenericActors+m->lease.actorIndex))))return 0;
 return p->phase.generation;
}
extern uint64_t MapSessionSideTask(const GscActorAnimationRequest*,int(*)(void*),void*,uint64_t,int);
static int ActorMapPathCommandCurrent(C1ActorMapCommand*m,int take){
 const unsigned i=m->lease.actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*c=&a->scriptedController;
 const uint64_t dispatch=ActorMapPathDispatch(m);
 const C1FaceFrame*f=cod1FaceFrames+i;
 const int root=m->q&&!m->lookNodes&&a->alive&&
    m->q->method==GSC_ACTOR_ANIMATION_KNOB_ALL&&!m->q->animation[1].ordinal&&
    dispatch&&dispatch>=a->mapPath.frame&&dispatch-a->mapPath.frame<=1;
 /* The spawn task can set its base pose during the first search or
  * ordinary stop STEP. The dispatch above checks the open bucket.
  * Keep the selected source and goal on that same partial frame. */
 const uint64_t step=root&&!m->triggerPose&&!f->done&&f->open==1&&!f->suppressed&&
    dispatch==a->mapPath.frame+1&&c->selectionSerial==1&&
    !a->turretMount.currentTop&&!a->critical.top&&!a->critical.command_count&&
    ((c->currentSource==GSC_MAP_REACQUIRE&&ActorMapCombatRoot(a))||
     (c->currentSource==1&&c->timer28==500&&!a->combat.active&&!a->combat.receipt&&
      a->turretMount.currentStack[0]==4&&a->critical.stack[0]==4&&
      !a->pathPlanning&&ActorMapStopped(a)))&&
    ActorMapTriggerPathEdit(m,cod1GenericActors+i)?dispatch:0;
 const int rootKnob=step||(root&&f->done&&!f->open&&
    ActorGenericBinding(m->q->animation+1,m->view.instance));
 /* After setting the root, a prone-only spawn also binds the slope
  * nodes and starts its ground blend. These are separate instructions
  * of the side task, on the just-closed first selection. Keep the
  * same source and goal across the ground query. */
 const uint64_t prone=m->q&&!m->lookNodes&&a->alive&&m->triggerPose&&
    (m->q->method==GSC_ACTOR_ANIMATION_PRONE_NODES||
     m->q->method==GSC_ACTOR_ANIMATION_ENTER_PRONE)&&
    dispatch&&dispatch==a->mapPath.frame+1&&c->selectionSerial==1&&
    f->done&&!f->open&&ActorMapTriggerPathEdit(m,cod1GenericActors+i)?dispatch:0;
 const uint64_t sideStep=prone?prone:step;
 const char*reason;
 if(!dispatch)reason="clock";
 else if(!(a->mapPath.frame==c->lastSelectionFrame&&c->selectionSerial&&c->entered&&!c->invalid&&
  GscMapControllerSource(c->currentSource)&&c->currentSource==a->mapPath.source&&
  !c->resumed4&&c->actorSerial==m->lease.serial&&!cod1NormalRecords[i]))reason="selection";
 else if(!(ActorLocomotionControllerCurrent(a,m->lease.serial)||
    (a->alive&&((m->q&&!m->lookNodes&&(m->q->method!=GSC_ACTOR_INTERRUPT_POINT||
       ActorMapClosingInterrupt(a)))||
      /* AimAtPos follows the node writes of the same selected MAIN.
       * Its last trigger wake can precede a scripted PUSH or REPLACE.
       * The movement owner below still checks the exact queued state,
       * stationary combat or search action, route, tree and next frame. */
      (m->lookNodes&&(ActorCustomCoverPush(a)||c->currentSource==GSC_MAP_COMBAT||ActorMapClosingAim(a))&&
       ActorMapTriggerAim(m)))&&
     m->bank.epoch==m->lease.entity.epoch&&
     ActorMapMovementBeforePush(&m->lease,a,dispatch,cod1FaceFrames[i].identity,m->bank.program))||
    (!a->alive&&m->q&&!m->lookNodes&&ActorMapPendingGunner(&m->lease,m->q))||
    (!a->alive&&((m->q&&ActorMapPendingCommand(a,m->q))||ActorMapPendingAim(a,m->q,m->lookNodes))&&
     !a->motion.busy&&!a->turretMount.mounted&&
     a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.link==FRESH_LINK_UNATTACHED)))reason="controller";
 else if(!a->mapPath.goal||a->goal.assignment<a->mapPath.goal||
         !ActorMapRouteGoal(&m->lease,a))reason="goal";
 else if(cod1LocoResources.epoch!=cod1EntityEpoch||cod1LocoResources.busy)reason="resources";
 /* A base pose has its own instruction receipt. Keep the same side
  * task and clock domain across current(). */
 else if(m->rootTask){
  if(take&&(rootKnob||prone)&&m->rootStep==sideStep&&
     (!sideStep||(m->rootSource==c->currentSource&&m->rootGoal==a->mapPath.goal))&&
     MapSessionSideTask(m->q,m->current,m->ctx,c->actorSerial,0)==m->rootTask&&
     MapSessionSideTask(m->q,m->current,m->ctx,c->actorSerial,1)==m->rootTask)return 1;
  reason="side task";
 }
 else if(!take&&(rootKnob||prone)&&
    (m->rootTask=MapSessionSideTask(m->q,m->current,m->ctx,c->actorSerial,0))){
  m->rootStep=sideStep;m->rootSource=c->currentSource;m->rootGoal=a->mapPath.goal;
  return 1;
 }
 else if(m->lookNodes?
    MapSessionPathAim(m->lookNodes,m->current,m->ctx,c->actorSerial,c->selectionSerial,dispatch,c->currentSource,take,a->mapPath.frame):
    MapSessionPathCommand(m->q,m->current,m->ctx,c->actorSerial,c->selectionSerial,dispatch,c->currentSource,take,a->mapPath.frame))return 1;
 else reason="session";
 /* Keep failed animation and aim receipts attributable without repeating
  * a goal lookup, session borrow or other host callback. */
 G_Printf("[map dispatch] actor=%u time=%d reason=%s take=%d frame=%llu source=%d/%d selected=%llu "
          "live=%d stack=%d/%d/%d next=%d/%d/%d commands=%d first=%d/%d second=%d/%d "
          "combat=%d action=%d orient=%d category=%d path=%d goal=%llu/%llu\n",
    m->lease.entity.slot,m->now,reason,take,(unsigned long long)dispatch,
    c->currentSource,a->mapPath.source,(unsigned long long)c->selectionSerial,
    a->alive,a->turretMount.currentTop,a->turretMount.currentStack[0],a->turretMount.currentStack[1],
    a->critical.top,a->critical.stack[0],a->critical.stack[1],a->critical.command_count,
    a->critical.commands[0].operation,a->critical.commands[0].state,
    a->critical.command_count>=2?a->critical.commands[1].operation:0,
    a->critical.command_count>=2?a->critical.commands[1].state:0,
    a->combat.active,c->timer28,a->defaults.allocation.cell0120,a->mapPath.category,
    C1PFShort((const unsigned char*)a->defaults.pathWords,0x380),
    (unsigned long long)a->mapPath.goal,(unsigned long long)a->goal.assignment);
 return 0;
}
/* 5B600 and its 586D0(0) call. A pending push is tested on the
 * prospective stack. Contact and +770 suppress a new search only if
 * there is no route. Existing candidates precede the retry clock. */
enum { C1CI_SKIP, C1CI_CLEAR, C1CI_ATTEMPT };
static int ActorInterruptAction(int enemy,int top,int count,int hit,int now,int timeout,
 unsigned remaining,int attempt){
 if(!enemy||top)return C1CI_SKIP;
 if(count<=0&&(hit||now<timeout))return C1CI_CLEAR;
 return remaining||(int32_t)((uint32_t)now-(uint32_t)attempt)>=0?C1CI_ATTEMPT:C1CI_SKIP;
}
/* 52940 restores all previously reserved records (+382) and the
 * final 88 bytes. Do not copy unused records or Actor counters. */
static int ActorInterruptRestore(unsigned char*path,const unsigned char*saved){
 const int rows=C1PFShort(saved,0x382);
 if(rows<0||rows>32||C1PFShort(saved,0x380)<0||C1PFShort(saved,0x380)>rows)return 0;
 if(C1PFShort(path,0x380)>0)return 1;
 memcpy(path,saved,28*rows);
 memcpy(path+0x380,saved+0x380,C1PF_BYTES-0x380);
 return 1;
}
/* Only a failed cover attempt may restore the incoming path. A
 * successful claim needs the physical transfer and queued state 1. */
static int ActorMapCombatInterrupt(C1ActorMapCommand*m){
 const cod1ActorLease_t*l=&m->lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
 C1MapSetReview review={0};
 C1MapPathOperation*operation=NULL;
 C1MapEngagement engagement={l,a,t,m->now,NULL,NULL,m->bank.id};
 cod1ActorLease_t target;
 unsigned char*p=(unsigned char*)a->defaults.pathWords,saved[C1PF_BYTES];
 uint64_t graph=a->pathGraphReceipt;
 unsigned hit=a->defaults.lifeWords[(0x35c-0x26c)/4];
 int ok=0,stage=1,count=C1PFShort(p,0x380),action=-1;
 C1ActorPoseRead prior;
 if(m->triggerPose||cod1MapReview||cod1GenericOperation.busy)return 0;
 if(cod1GenericActors[l->actorIndex].tick!=m->now){
  if(!ActorMapTriggerInterrupt(m)||!ActorPoseReadBeginMode(&l->entity,m->now,&prior,!a->alive))goto done;
  m->triggerPose=&prior;
 }
 if(!m->q||!m->current||m->q->method!=GSC_ACTOR_INTERRUPT_POINT||
    !t->enemyKnown||!ActorMapInterruptRow(a)||a->pathPlanning||
    !ActorMapReviewOwner(m,&review,0)||!ActorMapPathCommandCurrent(m,0))goto done;
 stage=2;
 if(m->current(m->ctx)!=1||!ActorMapReviewOwner(m,&review,1)||
    !ActorMapPathCommandCurrent(m,1)||
    !(engagement.session=MapSessionInterruptOwner(m->q,m->current,m->ctx,m->bank.id)))goto done;
 switch(ActorMapInterruptRow(a)){
 case 1:case COD1_CRITICAL_STATE:
  G_DPrintf("^3WARNING: Actor_Generic_InterruptPoint was called... is this intended?\n");
  action=C1CI_SKIP;ok=1;goto done;
 case 2:break;
 default:goto done;
 }
 action=ActorInterruptAction(t->enemy.epoch!=0,a->critical.top,count,
   hit<ENTITYNUM_WORLD&&cod1SentientByEntity[hit],m->now,a->mapPath.timeout,
   a->nativeThreatCount7c8,a->combat.attempt);
 stage=3;
 if(action==C1CI_SKIP){ok=1;goto done;}
 if(!ActorContactCurrent(hit,&a->contacts.hit)||!ActorRefEqual(&a->combat.enemy,&t->enemy)||
    !SentientLeaseForEntity(&t->enemy,&target)||target.sentientIndex==l->sentientIndex||
    (count>0?graph!=a->goalGraphReceipt:graph!=0))goto done;
 if(action==C1CI_CLEAR){a->nativeThreatCount7c8=0;ok=1;goto done;}
 stage=4;
 memcpy(saved,p,sizeof(saved));
 if(count<0||C1PFShort(saved,0x382)>32||count>C1PFShort(saved,0x382))goto done;
 operation=calloc(1,sizeof(*operation));
 if(!operation)goto done;
 operation->interrupt=m;operation->review=&review;
 engagement.operation=operation;
 stage=5;
 if(!ActorMapPathOwner(operation)||!ActorMapCoverAttempt(&engagement,&target,1))goto done;
 stage=6;
 if(!ActorMapPathOwner(operation)||!ActorLeaseValid(&target)||
    !ActorRefEqual(&t->enemy,&target.entity)||!ActorMapRouteGoal(l,a))goto done;
 if(engagement.choice.kind){
  stage=7;
  if(!ActorMapTakeCover(&engagement,1))goto done;
 }else if(C1PFShort(p,0x380)<=0){
  if(!ActorInterruptRestore(p,saved))goto done;
  a->pathGraphReceipt=graph;
 }
 ok=1;
done:
 if(!ok||g_debugMove.integer>1)
  G_Printf("[combat interrupt] owner=%u tick=%d stage=%d action=%d path=%d/%d remaining=%u ok=%d\n",
   l->entity.slot,m->now,stage,action,count,C1PFShort(p,0x380),a->nativeThreatCount7c8,ok);
 m->triggerPose=NULL;
 free(operation);return ok;
}
/* Gaze and dialog threads can run independently from movement MAIN.
 * The reviewed receiver, VM and map clock still own this exact command.
 * Keep SetAnim poses separate from a timed, named facial restart. */
static int ActorMapFacialGroup(unsigned n,int named){
 unsigned parent;
 if(!n||n>=C1GA_COUNT)return 0;
 parent=cod1GenericDefinitions[n].parent;
 if(!parent||parent>=C1GA_COUNT)return 0;
 /* In generic_human the four direct gaze leaves share a group with
  * eyes_straight. Its children are timed expressions and speech clips. */
 if(named&&!strcmp(cod1GenericNames[parent].name,"eyes_straight")){
  if(!cod1GenericDefinitions[parent].children)return 0;
  parent=cod1GenericDefinitions[parent].parent;
 }
 return parent&&parent<C1GA_COUNT&&!strcmp(cod1GenericNames[parent].name,"facial");
}
static int ActorMapFacialLeaf(unsigned n,const C1MapClipRead*item){
 /* A named restart can be a single static expression. Its zero
  * frequency is preserved. Only the animation clock delivers notes. */
 if(item->frames==1)return !item->notes&&!item->frequencyBits;
 return item->frames>=2&&item->frequencyBits&&
    (!(item->flags&1)||!strcmp(cod1GenericNames[cod1GenericDefinitions[n].parent].name,"eyes_straight"));
}
static int ActorMapFacialPose(const GscActorAnimationRequest*q){
 unsigned n;
 const char*end;
 if(!q||!ActorMapFacialGroup(n=q->animation[0].ordinal,q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART))return 0;
 if(q->method==GSC_ACTOR_ANIMATION_SET)return !q->notify[0];
 if(q->method!=GSC_ACTOR_ANIMATION_FLAGGED_RESTART||cod1GenericDefinitions[n].children)return 0;
 end=memchr(q->notify,0,sizeof(q->notify));
 return end&&end!=q->notify&&(size_t)(end-q->notify)<sizeof(((C1ActorXAnimCommand*)0)->name);
}
/* An independent gaze waiter can wake on killanimscript after SET 6.
 * It fades the direct facial leaves to zero before stopLookAt. Use
 * the selected death owner's last closed frame, just like CLEAR.
 * A new expression, a parent blend or a restart cannot borrow it. */
static int ActorMapPriorBlendMode(const cod1ActorRecord_t*a,const GscActorAnimationRequest*q,int facial){
 if(a->alive)return 0;
 /* EXIT 10 has released the physical tag lease. Borrow the closed
  * nonphysical pose used by sight. The command itself is verified
  * separately by ActorMapDeathAimEnd before and after the callback. */
 if(a->turretMount.currentStack[0]!=6)
  return !facial&&a->mapPath.source==GSC_MAP_CUSTOM&&q->method==GSC_ACTOR_ANIMATION_SET?
      C1_POSE_DEATH_SIGHT:1;
 if(!facial)return q->method==GSC_ACTOR_ANIMATION_CLEAR?C1_POSE_DEATH_BLEND:1;
 if(q->method==GSC_ACTOR_ANIMATION_SET&&ActorMapFacialPose(q)&&
    !cod1GenericDefinitions[q->animation[0].ordinal].children&&!q->animation[1].ordinal&&
    !(q->scalar_bits[0]&0x7fffffffu)&&q->scalar_bits[1]<0x7f800000u&&
    q->scalar_bits[2]==0x3f800000u)return C1_POSE_DEATH_BLEND;
 return 1;
}
static int ActorMapFacialResources(C1ActorMapCommand*m,C1MapClipRead*saved,int finish){
 const unsigned i=m->lease.actorIndex,n=m->q->animation[0].ordinal;
 const int named=m->q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART;
 const C1GARecord*r=cod1GenericActors+i;
 const c1XAnimRow_t*row;
 const char*name;
 C1MapClipRead item={0};
 if(!ActorMapFacialPose(m->q)||
    !ActorGenericBinding(m->q->animation,m->view.instance)||
    r->notify->pending[n]||r->notify->pendingTick[n])return 0;
 if(!cod1GenericDefinitions[n].children){
  if(!ActorMapClipRead(n,m->lease.entity.epoch,&item))return 0;
  if((!named&&item.frames!=1)||!ActorMapFacialLeaf(n,&item))return 0;
 }
 row=C1XAnimGet(&cod1ActorXAnim[i].tree,n);
 name=ActorGenericName(r,n);
 if(row&&(row->flag.clientType||row->flag.descendant))return 0;
 /* ActorMapReviewRows pins the prior cursor, name, revision, generation
  * and complete clip on each side of the session callback. */
 if(row&&row->flag.token){
  if(!named||row->flag.token!=n+1||!row->registrationGeneration||
     row->registrationGeneration!=r->notify->generation[n]||strcmp(name,m->q->notify))return 0;
 }else if(*name||(row&&(row->registrationGeneration||row->flag.cursor!=-1)))return 0;
 if(finish)return !memcmp(saved,&item,sizeof(item));
 memcpy(saved,&item,sizeof(item));return 1;
}
static int ActorMapFacialCurrent(C1ActorMapCommand*m,C1MapClipRead*saved,int finish){
 if(cod1ControllerAnimation.busy){
  const C1FaceFrame*f=cod1FaceFrames+m->lease.actorIndex;
  return m->q&&(m->q->method==GSC_ACTOR_ANIMATION_SET||
     (m->q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART&&
      !memcmp(m->q->notify,GSC_MAP_FACE_NOTIFY,sizeof(GSC_MAP_FACE_NOTIFY))))&&!m->triggerPose&&
     f->tick==m->now&&f->gameFrame==level.framenum&&
     ActorMapLookWake(&m->lease,f->identity,f->frame,
       m->q->method==GSC_ACTOR_ANIMATION_SET?GSC_MAP_WAKE_EYE_POSE:GSC_MAP_WAKE_FACE,0)&&
      ActorMapFacialResources(m,saved,finish)&&
      (!cod1GenericDefinitions[m->q->animation[0].ordinal].children||
       !strcmp(cod1GenericNames[m->q->animation[0].ordinal].name,"eyes_straight"));
 }
 return ActorMapBlendClock(m)&&ActorMapFacialResources(m,saved,finish);
}
struct C1MapLookBlend;
static int ActorMapLookBlendReview(C1ActorMapCommand*,C1MapSetReview*,struct C1MapLookBlend*,
 C1MapClipRead*,int,const C1ActorXAnimCommand*);
extern int G_Cod1GscMapPredictionEdit(const GscActorAnimationRequest*,const cod1ActorReadPhase_t*);
/* A prediction can stage only the same death MAIN's own commands. This
 * checks the journal and the physical frame. The caller must additionally
 * consume the current VM animation instruction via ActorMapPathCommandCurrent. */
static int ActorMapPredictionEdit(const C1ActorMapCommand*m){
 const C1ActorReserve*s=&cod1ActorReserve;
 const C1GARecord*r=s->record;
 const GscActorAnimationRequest*q=m?m->q:NULL;
 const cod1ActorRecord_t*a;
 if(!q||!r||m->lookNodes||m->triggerPose||!s->phase.selection||
    s->frame!=s->phase.generation||s->phase.session!=m->bank.id||s->phase.epoch!=m->bank.epoch||
    s->phase.now!=m->now||s->runtime!=q->runtime_identity||s->catalog!=q->catalog_identity||
    s->identity!=s->phase.treeIdentity||s->phase.actorSerial!=m->lease.serial||
    memcmp(&s->lease,&m->lease,sizeof(s->lease))||!ActorReserveOwnerCurrent(r,s->frame))return 0;
 switch(q->method){
  case GSC_ACTOR_ANIMATION_SET:case GSC_ACTOR_ANIMATION_KNOB_ALL:
  case GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART:case GSC_ACTOR_ANIMATION_FLAGGED_ALL:
  case GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART:case GSC_ACTOR_ANIMATION_ANIM_MODE:
  case GSC_ACTOR_ANIMATION_ORIENT_MODE:break;
  default:return 0;
 }
 a=cod1Actors+m->lease.actorIndex;
 return a->scriptedController.currentSource==GSC_MAP_DEATH&&
    a->scriptedController.selectionSerial==s->phase.selection&&a->mapPath.frame==s->phase.selectedFrame&&
    s->topology==(a->dobj.present?a->dobj.summary.topologySerial:0)&&
    (!s->fields.present||cod1ActorImmediate[m->lease.actorIndex].runtime)&&
    G_Cod1GscMapPredictionEdit(q,&s->phase);
}
static int ActorMapPathReview(C1ActorMapCommand*m,C1MapSetReview*a,int finish,int reserved){
 if(!reserved)return ActorMapReviewOwner(m,a,finish);
 return ActorMapPredictionEdit(m)&&ActorMapReviewCore(m,a,finish);
}
static int ActorMapPathApply(C1ActorMapCommand*m,C1ActorXAnimCommand*edit,int reserved){
 if(!reserved)return G_Cod1ActorReserveSettled()&&C1XAnimApply(&edit->tx);
 return edit->direct&&!edit->specialized&&edit->stage==edit->source&&
    edit->stage==cod1ActorReserve.record&&edit->owner==cod1ActorReserve.owner&&
    ActorMapPredictionEdit(m)&&ActorReserveExchange(edit->stage,cod1ActorReserve.frame,&edit->tx,0);
}
static int ActorMapBlendCommand(C1ActorMapCommand*m,int facial,struct C1MapLookBlend*look){
 C1MapClipRead clip={0};
 C1MapMountRestart fit={0};
 unsigned i=m->lease.actorIndex;
 C1MapSetReview a={0};
 C1ActorXAnimCommand edit={0};
 C1GARecord*r=cod1GenericActors+i;
 int live,ok=0,stage=0,reserved=!G_Cod1ActorReserveSettled();
 C1ActorPoseRead prior;
 const GscActorAnimationRequest*q=m->q;
 if(!q||!m->current||q->precision_bits!=53||q->rounding||cod1MapReview||cod1GenericOperation.busy||
    m->triggerPose)return 0;
 if(r->tick!=m->now&&
    (look||(q->method==GSC_ACTOR_ANIMATION_SET&&!q->notify[0]&&
      (facial?ActorMapFacialPose(q):cod1Actors[i].mapPath.frame!=0))||
     (facial?ActorMapTriggerFaceEdit(m,r):ActorMapTriggerPathEdit(m,r)))){
  const int mode=ActorMapPriorBlendMode(cod1Actors+i,q,facial);
  if(!ActorPoseReadBeginMode(&m->lease.entity,m->now,&prior,mode)){
   stage=-2;goto done;
  }
  m->triggerPose=&prior;
 }
 if(look){
  if(reserved||!ActorMapLookBlendReview(m,&a,look,&clip,facial,NULL)){stage=-3;goto done;}
 }else if((facial&&reserved)||!ActorMapPathReview(m,&a,0,reserved))goto done;
 stage=-1;if(!look&&!(facial?ActorMapFacialCurrent(m,&clip,0):ActorMapPathCommandCurrent(m,0))){
  const C1FaceFrame*f=cod1FaceFrames+i;
  G_Printf("[map path owner] actor=%u time=%d frame=%llu selected=%llu clock=%d/%d/%d/%d bound=%d\n",
   m->lease.entity.slot,m->now,f->frame,cod1Actors[i].mapPath.frame,f->done,f->open,f->nextNote,f->count,ActorMapFaceBound(i));goto done;
 }
 edit.owner=cod1ActorXAnim+i;edit.source=edit.stage=r;edit.direct=1;
 edit.identity=edit.owner->identity;edit.revision=r->revision;
 a.items=a.local;a.capacity=sizeof(a.local)/sizeof(a.local[0]);
 stage=1;
 if(!C1XAnimStart(&a.tx,&edit.owner->tree)||!ActorMapReviewRows(&a,r,0))goto done;
 stage=2;
 if(!C1XAnimStart(&edit.tx,&edit.owner->tree)||
    (!look&&!facial&&!ActorMapRestartChildren(m,&edit.tx,&fit))||
    !ActorLocomotionStage(r,q,&edit))goto done;
 stage=3;
 cod1MapReview=&a;cod1GenericOperation.commandGuard=&edit;cod1GenericOperation.busy=1;
 live=m->current(m->ctx)==1;
 cod1GenericOperation.busy=0;cod1GenericOperation.commandGuard=NULL;cod1MapReview=NULL;
 if(!live||!(look?ActorMapLookBlendReview(m,&a,look,&clip,facial,&edit):ActorMapPathReview(m,&a,1,reserved))||
    !ActorMapReviewRows(&a,r,1)||
    !edit.locomotionProvider||edit.resources!=cod1LocoResources.revision||
    edit.revision!=r->revision||edit.identity!=edit.owner->identity||
    !ActorMapRestartCurrent(m,&fit)||
    (!look&&!(facial?ActorMapFacialCurrent(m,&clip,1):ActorMapPathCommandCurrent(m,1)))||
    !ActorMapPathApply(m,&edit,reserved))goto done;
 ActorXAnimPublishRows(&edit);ActorMapFaceProject(i);ok=1;
done:
 m->triggerPose=NULL;
 if(!ok||g_debugMove.integer>1)
  G_Printf("[map path command] owner=%u tick=%d method=%d node=%u stage=%d applied=%d\n",
    m->lease.entity.slot,m->now,q?q->method:0,q?q->animation[0].ordinal:0,stage,ok);
 C1XAnimDiscard(&edit.tx);C1XAnimDiscard(&a.tx);if(a.items!=a.local)free(a.items);
 return ok;
}
