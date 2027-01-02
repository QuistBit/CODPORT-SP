/* Ordinary motion follows the closed positive-time controller visit.
 * Keep the consumed XAnim interval and the capsule world tied to one owner. */
#include "../bg_cod1_actor_path_step14.h"
#include "../bg_cod1_actor_stop14.h"

extern int G_Cod1GscMapActorGround(const C1MCRequest*,const C1MCPrepared*);
extern int G_Cod1GscMapPathTouch(const C1MCRequest*,const C1MCPrepared*,
 const GscEntityRef*,int(*)(void*),void*);
static int ActorMapMovementState(const cod1ActorRecord_t*);
static int ActorMapPathTouch(void*ctx,const GscEntityRef*brush,int(*world)(void*),void*contact){
 C1MapPoseCall*c=ctx;
 const cod1ActorRecord_t*a;
 if(!ActorMapPublishCurrent(c))return 0;
 a=cod1Actors+c->clock.owner.lease.actorIndex;
 /* 530C0 still handles contacts after SET 6, until the team mask
   * changes. Require the current selected death movement in that case. */
 return a->nativeData.entity.cell01b4==1&&!a->towerTouch.frame&&
   (a->alive?ActorMapControllerStack(a):ActorMapMovementState(a))&&
   a->scriptedController.selectionSerial&&a->mapPath.frame==c->request.generation&&
   G_Cod1GscMapPathTouch(c->clock.q,c->borrowed,brush,world,contact)&&ActorMapPublishCurrent(c);
}
static const c1ar14Root_t*ActorMapMotionRoot(unsigned n){
 C1MapClipRead read;
 return ActorMapClipRead(n,cod1EntityEpoch,&read)?(const c1ar14Root_t*)read.root:NULL;
}

/* A scripted MAIN can select an enemy before its combat-state mirror.
 * State 4 may keep moving while a team-two target is hidden. */
typedef struct C1MapNotice {
 cod1ActorLease_t target;
 unsigned team;
 int action,face;
 uint32_t stamp,offset;
 float enemy[3],visibility;
} C1MapNotice;
/* 55700 checks a team-two opponent with latency 1000 before the
 * movement/velocity gates. The 211 sidestep skips that check. Preserve
 * the ownership of the observation across movement and contact calls. */
typedef struct {
 unsigned stamp,seen;
 uint64_t retired;
 int action,path;
 float fraction;
 uint32_t previous[C1PER14_WORDS];
} C1MapHeadingSight;
static int ActorMapSightFraction(const cod1ActorRecord_t*,const cod1ActorLease_t*,int,int,float*);
static int ActorMapNoticeRead(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,int now,C1MapNotice*out){
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 C1MapNotice v;
 memset(&v,0,sizeof(v));
 v.team=s->defaults.team;v.action=a->scriptedController.timer28;
 if(!a->alive||a->combat.active||
    (a->mapPath.source!=1&&((a->mapPath.source!=2&&a->mapPath.source!=3)||
     (a->mapPath.category!=1&&a->mapPath.category!=7)))||
    a->defaults.allocation.cell0120!=4||a->defaults.allocation.cell0134||
    (v.team!=1&&v.team!=2&&v.team!=3)||!s->enemyKnown||!s->enemy.epoch||
    !SentientLeaseForEntity(&s->enemy,&v.target)||!v.target.serial||
    v.target.sentientIndex==l->sentientIndex||!ActorLeaseValid(&v.target)||
    (v.target.kind!=COD1_ACTOR_LEASE_ACTOR&&v.target.kind!=COD1_ACTOR_LEASE_PLAYER)||
    (v.team==2&&v.target.kind!=COD1_ACTOR_LEASE_ACTOR))return 0;
 if(v.team==3){
  /* The former enemy still occupies the observation slot after a
   * script team change. There need not be a sight sample. Preserve
   * the binding for the movement checks and follow the route. */
  if(!ActorLeaseValid(l)||!a->goal.assignment||!a->goalGraphReceipt||
     v.target.sentientIndex>=COD1_SENTIENT_CAPACITY||
     (v.target.kind==COD1_ACTOR_LEASE_PLAYER&&v.target.entity.slot)||
     !ActorRefEqual(&s->enemy,&v.target.entity)||
     a->observationTargets[v.target.sentientIndex].serial!=v.target.serial||
     !ActorRefEqual(&a->observationTargets[v.target.sentientIndex].owner,&v.target.entity))return 0;
 }else if(!ActorMapSightFraction(a,&v.target,now,1000,&v.visibility)||
          cod1Sentients[v.target.sentientIndex].defaults.team!=3-v.team)return 0;
 v.stamp=a->observations.row[v.target.sentientIndex].word[2];
 v.offset=a->orientWord130;
 memcpy(v.enemy,g_entities[v.target.entity.slot].r.currentOrigin,12);
 if(!C1MMP14_Vec(v.enemy))return 0;
 /* 55700 in mode 4. A sight update can reach a travelling Actor
  * before the next combat SELECT. Team one skips the visibility
  * gate and still checks the approach after advancing the route. */
 v.face=v.team!=3&&(v.team==1||v.action==211||v.visibility>0);
 /* 55700 checks a hidden enemy on a one-second interval before
  * following 552C0. Direct facing still needs a recent sample here
  * because this call has no node lookup for 55560. */
 if(v.face&&((v.team==2&&a->mapPath.source!=1&&!v.visibility)||(uint32_t)now-v.stamp>500u))return 0;
 memcpy(out,&v,sizeof(v));return 1;
}

static int ActorMapHeadingSight(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const cod1ActorLease_t*target,int now,C1MapHeadingSight*out){
 const cod1SentientRecord_t*from=cod1Sentients+l->sentientIndex;
 C1MapHeadingSight v={0};
 if(!a->alive||!a->combat.active||!ActorLeaseValid(l)||!ActorLeaseValid(target)||
    !from->enemyKnown||!ActorRefEqual(&from->enemy,&target->entity)||
    !ActorRefEqual(&a->combat.enemy,&target->entity)||from->defaults.team!=2||
    target->kind!=COD1_ACTOR_LEASE_ACTOR||target->sentientIndex==l->sentientIndex||
    a->defaults.allocation.cell0120!=4||a->defaults.allocation.cell0134||
    a->scriptedController.timer28==211||now<0||
    cod1Sentients[target->sentientIndex].defaults.team!=1)return 0;
 v.stamp=a->observations.row[target->sentientIndex].word[2];
 if(!a->observationTargets[target->sentientIndex].serial){
  /* The new enemy may have inherited the index of a retired Sentient
   * before this observer has sampled it. A moving actor still owns
   * its path. Pin the released row across the second read, but never
   * use its fraction or last known position for the new target. */
  if(!v.stamp||v.stamp>(unsigned)now||!ActorMapCombatMoving(a)||
     !ActorObservationReused(a,target))return 0;
  v.retired=ActorHistoryRead(a,target->sentientIndex);
  memcpy(v.previous,a->observations.row[target->sentientIndex].word,sizeof(v.previous));
  v.action=a->scriptedController.timer28;
  v.path=1;
  *out=v;
  return 1;
 }
 /* A traveller can keep walking to cover after losing sight. Keep
  * the original fraction for the second read, but use the path for
  * facing once the one-second observation window has elapsed. */
 if(v.stamp>(unsigned)now||!ActorMapSightFraction(a,target,(int)v.stamp,0,&v.fraction))return 0;
 if((unsigned)now-v.stamp>1000&&!ActorMapCombatMoving(a))return 0;
 v.seen=a->observations.row[target->sentientIndex].word[0]&255u;
 v.action=a->scriptedController.timer28;
 v.path=v.fraction==0||(unsigned)now-v.stamp>1000;
 *out=v;
 return 1;
}

typedef struct {
 C1MapPoseCall*owner;
 C1ActorReserveFields fields;
 C1MapNotice notice;
 C1MapHeadingSight sight;
 uint64_t world,selection,graph,goal,pathGraph;
 unsigned char path[C1PF_BYTES];
 C1PathHeading history;
 unsigned flags,turn[3];
 float gravity,look[2];
 cod1ActorLease_t target,contact;
 float enemy[3],neighbour[3];
 uint32_t offset130,overrideMode;
 int releasedFacing,releasedGait;
 C1AIRecord immediate;
 int count;
} C1MapMovement;

/* The first horizontal plane (+35c) belongs to the physics result.
 * Pain and death apply root motion without aiming at an enemy. Either
 * can touch the player before the Sentient relationship is detached.
 * Validate the physical owner independently of the combat target.
 * This is independent of the reciprocal client PM touch (+11d0). */
static int ActorMapPlayerPlane(unsigned hit,const C1ContactOwner*owner){
 cod1ActorLease_t target;
 if(hit||!owner||owner->actorSerial||owner->ref.slot!=hit||
    !ActorContactCurrent(hit,owner)||!SentientLeaseForEntity(&owner->ref,&target)||
    target.kind!=COD1_ACTOR_LEASE_PLAYER||!target.serial||!ActorLeaseValid(&target)||
    !ActorRefEqual(&target.entity,&owner->ref))return 0;
 return G_Cod1PlayerLifetimeOwnsSentient(&target.entity,target.serial);
}
static int ActorMapEnemyPlane(const cod1ActorRecord_t*a,unsigned hit,const C1ContactOwner*owner){
 return a->alive&&a->combat.active&&owner&&
    ActorRefEqual(&owner->ref,&a->combat.enemy)&&ActorMapPlayerPlane(hit,owner);
}
/* The horizontal hit, the avoidance chain, and the stationary
 * neighbour have separate owners. A recycled slot cannot be a peer. */
static int ActorMapResumingContact(const cod1ActorLease_t*,const cod1ActorRecord_t*);
static int ActorMapContactPeer(const cod1ActorLease_t*l,const cod1ActorLease_t*peer){
 return peer->serial&&peer->kind==COD1_ACTOR_LEASE_ACTOR&&
    peer->entity.epoch==l->entity.epoch&&peer->entity.slot<ENTITYNUM_WORLD&&
    peer->entity.slot!=l->entity.slot&&peer->actorIndex!=l->actorIndex&&
    peer->sentientIndex!=l->sentientIndex&&ActorLeaseValid(peer);
}
/* 53330 runs on entry to 572C0, including a placed Actor at a
 * position with no waypoints. The two counts retire together. */
static int ActorMapContactState(const cod1ActorRecord_t*a){
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const int count=C1PFShort(p,0x380);
 if(a->combat.active){
  if(ActorMapCombatTravel(a))return 1;
  /* 5AD00 finishes an empty 210 search even if a script assigned
   * a new goal this frame. Its outgoing MAIN owns this last scan.
   * Neither the old route nor its target is used to seek the peer. */
  if(a->scriptedController.timer28==210)
   return a->turretMount.currentStack[0]==2&&!a->turretMount.currentTop&&
     !a->pathGraphReceipt&&!C1PFWord(p,0x380)&&
     (ActorMapCombatRoot(a)||(a->alive&&a->goalGraphReceipt&&a->combat.receipt==a->goalGraphReceipt&&
       ActorMapDisplacedSearch(a)));
  /* 5A42F sets 214 on a newly published route. 53500 and 53330
   * test the contact before 5B227 advances the action to 215.
   * This is not a selected travel MAIN or an open-ended stop. */
  return a->alive&&a->turretMount.currentStack[0]==2&&!a->turretMount.currentTop&&
   a->scriptedController.timer28==214&&level.time>=0&&level.time<=INT_MAX-550&&
   a->scriptedController.timer2c==level.time+50&&a->scriptedController.timer34==level.time+550&&
   !a->rawGoalCell078f&&a->goal.assignment&&a->goalGraphReceipt&&
   a->combat.receipt==a->goalGraphReceipt&&a->pathGraphReceipt==a->goalGraphReceipt&&
   count>0&&count<=C1PFShort(p,0x382)&&C1PFShort(p,0x382)<=32;
 }
 /* The previous cover search can still name this graph after
  * the actor has returned to an ordinary goal. Its candidates do
  * not supply a contact. Require the selected STOP, RUN or WALK
  * on the same node or position route. The enclosing path visit
  * validates the raw goal and graph for that assignment. */
 if(a->combat.receipt&&
    (a->combat.receipt!=a->goalGraphReceipt||
     /* 53500 can consume the path while yielding to the peer just
      * found by 53330. The same contact survives through 4E187.
      * A pathless stop cannot acquire a new peer on this evidence. */
     (!a->pathGraphReceipt&&(!a->mapPath.contact.serial||a->mapPath.singleWait!=1||
       a->mapPath.timeout<=0||a->mapPath.source==2||a->mapPath.category!=7||a->mapPath.kind))||
     a->combat.enemy.epoch||a->combat.coverRoot||a->turretMount.claimedNode40||
     /* A selected stop can push state 8 between the scan and contact
      * dispatch. Only retain its existing peer through that overlay. */
     (a->turretMount.currentTop&&
       (a->turretMount.currentTop!=1||a->turretMount.currentStack[1]!=8||
        !a->mapPath.contact.serial||a->mapPath.category!=7||a->mapPath.kind||
        a->mapPath.source==2||a->mapPath.timeout<=0))||
     a->scriptedController.timer28!=500||
     !a->mapPath.frame||(a->mapPath.source!=1&&a->mapPath.source!=2&&a->mapPath.source!=3)||
     a->scriptedController.currentSource!=a->mapPath.source||
     !a->goal.assignment||a->goal.assignment!=a->mapPath.goal||
     (a->goal.assigned?(a->goal.assigned!=1||a->positionAssignment):
      (a->goal.node.index||a->positionAssignment!=a->goal.assignment))))return 0;
 return a->alive&&a->positionPostinit&&
    a->turretMount.currentStack[0]==4&&a->goalGraphReceipt&&
    (a->pathGraphReceipt?(a->pathGraphReceipt==a->goalGraphReceipt&&count>0&&
     count<=C1PFShort(p,0x382)&&C1PFShort(p,0x382)<=32):!C1PFWord(p,0x380));
}
/* A client competes for space using its linked body. It has a Sentient
 * and a connection lifetime, but no Actor index or path reservation. */
static int ActorMapPlayerObstacle(const cod1ActorLease_t*l){
 return l->kind==COD1_ACTOR_LEASE_PLAYER&&!l->entity.slot&&l->serial&&
  level.clients&&g_entities[0].inuse&&g_entities[0].client==level.clients&&
  g_entities[0].r.linked&&ActorLeaseValid(l)&&
  G_Cod1PlayerLifetimeOwnsSentient(&l->entity,l->serial);
}
/* 4E187 measures distance from the stored entity, which can also
 * be the client touched by PM. 53330 itself only discovers Actors. */
static int ActorMapSeparationPeer(const cod1ActorLease_t*l,const cod1ActorLease_t*peer){
 if(peer->kind!=COD1_ACTOR_LEASE_PLAYER)return ActorMapContactPeer(l,peer);
 return l->kind==COD1_ACTOR_LEASE_ACTOR&&l->entity.slot&&
    l->entity.epoch==peer->entity.epoch&&l->sentientIndex!=peer->sentientIndex&&
    ActorMapPlayerObstacle(peer);
}
static int ActorMapContactHeld(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return l->kind==COD1_ACTOR_LEASE_ACTOR&&l->actorIndex<COD1_ACTOR_CAPACITY&&
   a==cod1Actors+l->actorIndex&&l->serial==a->serial&&ActorLeaseValid(l)&&
   /* 4E187 follows 4DC40. A contact already stored on the Actor
    * survives an actual ENTER 7 or SET 6, even if the outgoing walk
    * no longer owns a route. Neither reaction can acquire a peer. */
   (!a->alive?(a->turretMount.currentStack[0]==6&&ActorDeathLifetime(a)):
    ActorMapPainCurrent(a)?ActorMapPainStack(a):
    (ActorMapContactState(a)||ActorMapCombatRoot(a)||ActorMapSearchContact(a)||
     ActorMapResumingContact(l,a)))&&
   ActorMapSeparationPeer(l,&a->mapPath.contact);
}
/* +770 and its two participants are checked separately from +11D0.
 * A stored contact can be a third allocation, including the player. */
static int ActorMapRootPeerCurrent(const cod1ActorRecord_t*a){
 cod1ActorLease_t owner;
 return ActorGoalLease(&a->owner,&owner)&&owner.kind==COD1_ACTOR_LEASE_ACTOR&&
  owner.actorIndex<COD1_ACTOR_CAPACITY&&cod1Actors+owner.actorIndex==a&&
  ActorMapContactHeld(&owner,a);
}
/* The physical scan can bind an Actor during the fall. The link
 * remains until the pair clears or the allocation is retired. A
 * combat target would require ActorGoalLease, which excludes that
 * lifetime. ActorClockLease checks the pending SET 6 or active death
 * and the generation before we consult the spatial binding. */
static int ActorMapYieldActor(const GscEntityRef*ref,cod1ActorLease_t*target){
 const cod1ActorRecord_t*a;
 if(!ActorClockLease(ref,target)||target->kind!=COD1_ACTOR_LEASE_ACTOR||
    target->actorIndex>=COD1_ACTOR_CAPACITY)return 0;
 a=cod1Actors+target->actorIndex;
 return a->alive||a->spatial.linked;
}
/* The wait can be direct (1) or inherited (2). +778 always names
 * an Actor allocation, +77C can also name a live SP client. Never
 * reconstruct either reference from the immediate obstacle at +6FE. */
static int ActorMapYieldState(const cod1ActorRecord_t*a){
 const Cod1ObservationTarget empty={0};
 const Cod1ObservationTarget*driver=&a->avoidance778,*peer=&a->avoidance77c;
 cod1ActorLease_t target;
 if(!memcmp(driver,&empty,sizeof(empty))&&!memcmp(peer,&empty,sizeof(empty)))return 0;
 if(!driver->serial||driver->owner.epoch!=a->owner.epoch||
    !peer->serial||peer->owner.slot==a->owner.slot||peer->owner.slot==driver->owner.slot||
    peer->owner.epoch!=a->owner.epoch||
    (peer->owner.slot?
     (!ActorMapYieldActor(&peer->owner,&target)):
     (!SentientLeaseForEntity(&peer->owner,&target)||!ActorMapPlayerObstacle(&target)))||
    target.serial!=peer->serial||!ActorRefEqual(&target.entity,&peer->owner))return -1;
 if(driver->owner.slot==a->owner.slot)
  return driver->serial==a->serial&&ActorRefEqual(&driver->owner,&a->owner)?1:-1;
 if(!ActorMapYieldActor(&driver->owner,&target)||
    target.serial!=driver->serial||!ActorRefEqual(&target.entity,&driver->owner))return -1;
 return 2;
}
/* 548C7 can keep an ordinary route while 53500 returns 1. Its stop MAIN
 * still owns physics and touches. Do not mark the destination reached. */
static int ActorMapTravelStop(const cod1ActorRecord_t*a,int now){
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const int count=C1PFShort(p,0x380),tail=C1PFShort(p,0x38a);
 int pair;
 if(a->combat.active||!a->alive||!a->positionPostinit||!a->pathGraphReceipt||
    a->pathGraphReceipt!=a->goalGraphReceipt||!a->mapPath.frame||!a->mapPath.goal||
    a->mapPath.goal!=a->goal.assignment||
    !ActorMapStopGait(a)||
    a->mapPath.category!=7||a->mapPath.kind||count<=0||count>C1PFShort(p,0x382)||
    C1PFShort(p,0x382)>32||now<0||a->mapPath.timeout<0)return 0;
 pair=ActorMapYieldState(a);
 if(pair<0)return 0;
 /* +11D0 can select a one-tick unpaired wait at 53545. Like a
  * pair, it still owns the outgoing MAIN at the +770 boundary when
  * PUSH(8) or the pending damage reaction PUSH(7) awaits 4DC40.
  * ENTER7 will retire the path. Do not extend the wait past this tick. */
 const int entering=a->mapPath.timeout==now&&
    !a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&
    a->critical.stack[0]==4&&a->critical.top==1&&
    (a->critical.stack[1]==COD1_CRITICAL_STATE||a->critical.stack[1]==7)&&
    a->critical.command_count==1&&a->critical.commands[0].operation==2&&
    a->critical.commands[0].state==a->critical.stack[1]&&
    a->scriptedController.selectionSerial&&a->scriptedController.currentSource==a->mapPath.source&&
    a->scriptedController.lastSelectionFrame==a->mapPath.frame;
 if(a->mapPath.timeout<=now&&!(a->mapPath.timeout>0&&(pair||a->mapPath.singleWait==1)&&
    (entering||ActorMapCriticalStopOwner(a))))return !pair&&(tail==2047||
   (!a->mapPath.singleWait&&(unsigned)tail<2046u&&
    (a->mapPath.contact.serial||(a->defaults.cell0774>now&&a->defaults.cell0774-now<=1000)||
     /* +774 expires for the next scan. The suspended stop MAIN still
      * owns the selected pose until state 8 returns to the base. */
     (a->defaults.cell0774>0&&a->defaults.cell0774<=now&&ActorMapCriticalStopOwner(a)))));
 if(a->mapPath.timeout-now>500||(unsigned)tail>2047u||tail==2046)return 0;
 if(a->mapPath.singleWait)return !pair&&a->mapPath.singleWait==1;
 /* 4C5FE can release the immediate obstacle at +6FE independently of
  * both inherited owners. The base waits until +770. State 8 retains
  * the selected stop through POP even if +770 elapsed during the clip.
  * 53460 will normalize the live pair before the next physical scan. */
 if(pair==2&&tail==2047){
  const int selected=a->scriptedController.lastSelectionFrame==a->mapPath.frame;
  const int base=selected&&a->mapPath.timeout>now&&!a->turretMount.currentTop&&
     !a->critical.top&&!a->critical.command_count;
  const int held=ActorMapCriticalStopOwner(a)&&
     ((a->critical.top==1&&a->critical.stack[1]==COD1_CRITICAL_STATE&&!a->critical.command_count)||
      (selected&&!a->critical.top&&a->critical.command_count==1&&
       a->critical.commands[0].operation==3&&!a->critical.commands[0].state));
  return (base||held)&&!a->mapPath.contact.serial&&a->mapPath.source==1&&
     a->turretMount.currentStack[0]==4&&a->critical.stack[0]==4&&
     a->defaults.allocation.cell025c==7&&a->defaults.allocation.cell0120==2&&
     a->scriptedController.timer28==500&&a->scriptedController.currentSource==1&&
     a->scriptedController.selectionSerial&&a->serial&&a->scriptedController.actorSerial==a->serial;
 }
 return pair==2?(tail>0&&tail<2046):pair==1&&tail==(int)a->avoidance77c.owner.slot;
}
static int ActorMapMovementState(const cod1ActorRecord_t*a){
 return a->alive?ActorMapControllerPath(a):
    ActorMapDeathSource(a)&&a->scriptedController.currentSource==GSC_MAP_DEATH&&
    !a->defaults.allocation.cell0134&&!a->pathPlanning;
}
/* +770 belongs to the next travel decision at 53500. It is not a
 * delay for pain or death. The installed reaction still has to own
 * this selection, and +11D0 remains checked through movement and goal. */
static int ActorMapStepObstacles(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
                                 int now,int stopped,int aiming,int waiting){
 const int traversal=a->alive&&GscMapTraverseSource(a->mapPath.source);
 const int reacting=!a->alive||ActorMapPainCurrent(a)||traversal;
 if(a->mapPath.contact.serial&&
    ((!stopped&&!aiming&&!reacting)||!ActorMapContactHeld(l,a)))return 0;
 if(reacting)return now>=0&&a->mapPath.timeout>=0&&a->mapPath.timeout-now<=500&&
   (traversal||a->mapPath.source==(a->alive?GSC_MAP_PAIN:GSC_MAP_DEATH))&&
   a->scriptedController.currentSource==a->mapPath.source;
 return a->mapPath.timeout<=now||waiting||ActorCustomPositionWait(a,now)||ActorMapStopDelay(a,now);
}
static int ActorMapPositionOnGraph(const cod1ActorLease_t*,const cod1ActorRecord_t*,uint64_t);
/* A critical animation may retain the selected combat root after
 * Sentient retirement cleared both enemy references. 55840 dispatches
 * a direct request to 55560, which uses 553E0 without a current enemy.
 * A missing lease for a nonempty reference is never this transition. */
static int ActorMapReleasedFacing(const cod1ActorRecord_t*a,const cod1SentientRecord_t*t,
                                  int orientation,unsigned mode){
 const GscEntityRef empty={0};
 /* A stationary combat MAIN can still own the fixed script angles at
  * +138 after the enemy retires. Do not apply this to cover or travel. */
 const int fixed=mode==1&&orientation==3&&a->turretMount.currentStack[0]==2&&
   a->scriptedController.timer28==200&&a->scriptedController.currentSource==GSC_MAP_COMBAT&&
   a->scriptedController.selectionSerial&&a->scriptedController.lastSelectionFrame==a->mapPath.frame&&
   a->defaults.allocation.cell025c==4&&!a->pathGraphReceipt&&ActorMapCombatStationary(a);
 /* REACQUIRE can also retain mode 4 at rest when the enemy dies.
  * The selected search still owns the combat root, but with no path
  * or enemy the heading comes from the interest scan until the MAIN
  * installs fixed angles. The immediate record owns that override. */
 const int action=a->scriptedController.timer28;
 /* The search MAIN can also hold category 2 across a critical turn.
  * Only its pathless phases use the same point query as STOP. A
  * retained route or an acquired cover point still needs its owner. */
 const int search=mode<=1&&orientation==4&&a->turretMount.currentStack[0]==2&&
   !a->turretMount.claimedNode40&&!a->combat.coverRoot&&
   a->scriptedController.currentSource==GSC_MAP_REACQUIRE&&a->scriptedController.selectionSerial&&
   a->scriptedController.lastSelectionFrame==a->mapPath.frame&&
   (action==200?(a->defaults.allocation.cell025c==7&&ActorMapSearchStop(a)):
     (((action>=203&&action<=206)||action==208||action==210)&&
      a->defaults.allocation.cell025c==2&&a->mapPath.category==2&&!a->mapPath.kind&&
      a->mapPath.source==GSC_MAP_REACQUIRE&&!a->pathGraphReceipt&&
      !C1PFWord((const unsigned char*)a->defaults.pathWords,0x380)));
 return (fixed||search||mode==3||(!mode&&orientation==3))&&
   (orientation==1||orientation==3||orientation==4)&&
   a->defaults.allocation.cell0120==orientation&&a->defaults.allocation.cell0134==mode&&
   t->enemyKnown&&ActorRefEqual(&t->enemy,&empty)&&ActorRefEqual(&a->combat.enemy,&empty)&&
   a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
   ActorMapCombatRoot(a);
}
/* Death can detach an enemy before a later actor's 593BE visit in
 * the same frame. The critical state retains the selected gait. 55840
 * resolves motion and fixed angles without a target, and 55700 selects
 * the path or interest branch when both enemy references have gone.
 * A missing lease on any nonempty reference remains an error. */
static int ActorMapReleasedGait(const cod1ActorRecord_t*a,const cod1SentientRecord_t*t,
                                unsigned mode){
 const GscEntityRef empty={0};
 return a->alive&&a->combat.active&&t->enemyKnown&&
   ActorRefEqual(&t->enemy,&empty)&&ActorRefEqual(&a->combat.enemy,&empty)&&
   a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
   a->defaults.allocation.cell0120==4&&a->defaults.allocation.cell0134==mode&&mode<=2&&
   (ActorMapCombatMoving(a)||
     /* A death can clear the target after arrival or while a critical
      * cover STOP still owns the yield and its unconsumed path, either
      * side of the deadline checked by ActorMapRetainedStop.
      * In the latter case the stationary scan must not advance the path. */
     (ActorMapCriticalStopOwner(a)&&a->defaults.allocation.cell025c==7&&
      a->combat.receipt==a->goalGraphReceipt&&ActorMapCombatTravel(a)&&
      (ActorMapStopped(a)||(!mode&&a->mapPath.source==1&&ActorMapCoverTravel(a)&&
        a->mapPath.timeout>0&&ActorMapRetainedStop(a)))))&&
   ActorMapSelectedPath(a);
}
static int ActorMapMovementCheck(const C1MapMovement*c,uint64_t interestGraph){
 const cod1ActorLease_t*l=&c->owner->clock.owner.lease;
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const C1GARecord*r=cod1GenericActors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 C1ActorReserveFields f={0};
 if(!ActorMapPublishCurrent(c->owner)||!ActorLeaseValid(l)||memcmp(l,&r->lease,sizeof(*l))||
    !g_entities[l->entity.slot].r.linked||a->motion.active||a->pathPlanning||
    m->selectionSerial!=c->selection||!c->goal||a->goal.assignment!=c->goal||
    (interestGraph&&interestGraph!=c->graph)||
    (!a->goal.assigned&&(interestGraph?
      (cod1ActorGoalBusy||!ActorMapPositionOnGraph(l,a,interestGraph)):!ActorMapRouteGoal(l,a)))||
    (a->mapPath.goal!=c->goal&&!ActorMapHeldTravelGoal(a))||m->lastSelectionFrame!=a->mapPath.frame||
    m->currentSource!=a->mapPath.source||a->pathGraphReceipt!=c->pathGraph||a->goalGraphReceipt!=c->graph||
    !ActorMapMovementState(a)||
    a->nativeData.entity.nativeEntityFlags!=c->flags||g_gravity.value!=c->gravity||
    a->nativeData.orientation.lookPitch!=c->look[0]||a->nativeData.orientation.lookYaw!=c->look[1]||
    memcmp(c->turn,a->nativeData.actor.zeroCells+3,sizeof(c->turn))||
    memcmp(c->path,a->defaults.pathWords,sizeof(c->path))||
    c->count!=a->motion.route.turnCount||c->history.next!=(unsigned)a->motion.route.turnNext||
    memcmp(c->history.direction,a->motion.route.turnDirections,sizeof(c->history.direction)))return 0;
 if(c->contact.serial!=a->mapPath.contact.serial)return 0;
 if(c->contact.serial&&(!ActorMapContactHeld(l,a)||
    !ActorSameSenseOwner(&c->contact,&a->mapPath.contact)||
    memcmp(c->neighbour,g_entities[c->contact.entity.slot].r.currentOrigin,12)))return 0;
 if(c->notice.target.serial){
  C1MapNotice live;
  if(c->target.serial||!ActorMapNoticeRead(l,a,level.time,&live)||
     memcmp(&live,&c->notice,sizeof(live)))return 0;
 }
 if(c->overrideMode!=a->defaults.allocation.cell0134||
     (c->overrideMode&&(c->immediate.runtime!=r->runtime||c->immediate.catalog!=r->catalog||
      memcmp(&c->immediate,cod1ActorImmediate+i,sizeof(c->immediate))||
      c->immediate.cell0138!=a->orientAngles138[0]||c->immediate.cell013c!=a->orientAngles138[1]||
      c->immediate.cell0140!=a->orientAngles138[2])))return 0;
 /* A state-11 visit still owns the suspended combat base. Its root
  * follows the edge yaw, so there is no combat-facing target to
  * reserve. ActorMapMovementState above checks the live edge, both
  * stacks, goal, selection source and traversal category on each read. */
 if(a->mapPath.source==GSC_MAP_CUSTOM){
  const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
  cod1ActorLease_t target;
  if(c->overrideMode==3){
   if(!t->enemyKnown||!t->enemy.epoch||!SentientLeaseForEntity(&t->enemy,&target)||
      !ActorLeaseValid(&target)||memcmp(&target,&c->target,sizeof(target))||
      memcmp(c->enemy,g_entities[target.entity.slot].r.currentOrigin,12))return 0;
  }else if(c->target.serial)return 0;
 }else if(GscMapTraverseSource(a->mapPath.source)){
  if(c->target.serial||!ActorMapTraverseActive(a))return 0;
 }else if(c->target.serial){
  cod1ActorLease_t current;
  const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
  if(!a->combat.active||!ActorRefEqual(&a->combat.enemy,&t->enemy)||
     !SentientLeaseForEntity(&t->enemy,&current)||memcmp(&current,&c->target,sizeof(current))||
     memcmp(c->enemy,g_entities[current.entity.slot].r.currentOrigin,12)||c->offset130!=a->orientWord130)return 0;
  if(c->sight.stamp){
   C1MapHeadingSight live;
   if(!ActorMapHeadingSight(l,a,&current,level.time,&live)||memcmp(&live,&c->sight,sizeof(live)))return 0;
  }
 }else if(c->releasedGait){
  if(c->releasedFacing||!ActorMapReleasedGait(a,cod1Sentients+l->sentientIndex,c->overrideMode))return 0;
 }else if(c->releasedFacing){
  if(!ActorMapReleasedFacing(a,cod1Sentients+l->sentientIndex,c->releasedFacing,c->overrideMode))return 0;
 }else if(a->combat.active&&a->alive&&a->mapPath.source!=GSC_MAP_PAIN)return 0;
 ActorReserveTransfer(&f,r,0);
 return !memcmp(&f,&c->fields,sizeof(f));
}

static int ActorMapMovementCurrent(void*ctx){
 return ActorMapMovementCheck(ctx,0);
}
extern int G_Cod1GscMapRecovery(const C1MCRequest*,const C1MCPrepared*,uint64_t,
 const float*,C1PredictionNodes*);
static int ActorMapRecoveryNodes(void*ctx,const float*center,C1PredictionNodes*out){
 C1MapMovement*c=ctx;
 C1MapPoseCall*frame=c->owner;
 if(!c->world||!c->graph||memcmp(center,c->fields.origin,12)||!ActorMapMovementCurrent(c)||
    !G_Cod1GscMapRecovery(frame->clock.q,frame->borrowed,c->graph,center,out)||
    out->stamp.receipt!=c->graph||!ActorMapMovementCurrent(c))return 0;
 if(g_debugMove.integer>1)
  G_Printf("[map recovery] owner=%u tick=%d nodes=%u at=%.3f %.3f %.3f\n",
   frame->clock.owner.lease.entity.slot,frame->request.now,out->count,center[0],center[1],center[2]);
 return 1;
}
static int ActorMapMovementTrace(void*ctx,const float*start,const float*end,const float*lo,
 const float*hi,int pass,unsigned mask,C1APTrace*out){
 C1MapMovement*c=ctx;
 return ActorCapsuleMoveTrace(&c->world,c->owner->clock.owner.lease.entity.slot,ActorPredictionMask(c->fields.image+0x10),
     ActorMapMovementCurrent,c,start,end,lo,hi,pass,mask,out,NULL);
}

/* 55560 uses the target origin while visible, for 300 ms from the
 * path stamp, or for 500 ms after the visibility sample. Beyond both
 * windows the native node resolver is required. */
static int ActorMapDirectFacing(int now,const unsigned char*path,const uint32_t*row){
 const int stamp=(int32_t)C1PFWord(path,0x3bc);
 return (row[0]&255u)||(double)now<=(double)stamp+300.0||
    (int32_t)((uint32_t)now-row[2])<=500;
}
/* 619D0 sums the retained suffix in travel order. The first segment
 * can be shorter than its original length after partial traversal. */
static int ActorMapPathBeyond(const unsigned char*p,float threshold){
 int i=C1PFShort(p,0x388)-1;
 double remaining=(double)C1PFFloat(p,0x3b4)+C1PFFloat(p,0x3ac);
 if(C1PFShort(p,0x386)||remaining>threshold)return 1;
 if(i>=0&&i==C1PFShort(p,0x380)-2){
  remaining+=C1PFFloat(p,0x3c4);
  if(remaining>threshold)return 1;
  --i;
 }
 for(;i>=0;i--){
  remaining+=C1PFFloat(p,i*28+20);
  if(remaining>threshold)return 1;
 }
 return 0;
}

static int ActorMapLongApproach(const unsigned char*p){
 return ActorMapPathBeyond(p,128.0f);
}

/* 51EB0, stationary script destination without a node claim. The
 * retained suffix restricts arrival only for a path to this very goal. */
static int ActorMapGoalRange(const unsigned char*p,const float position[3],
 const float goal[3],float radius){
 const int count=C1PFShort(p,0x380);
 if(!C1MMP14_Vec(position)||!C1MMP14_Vec(goal)||!(radius>=0&&radius<=1000000)||
    count<0||(count&&(!C1PFData(p,position)||C1PFShort(p,0x388)<0||
    C1PFShort(p,0x388)>=count)))return -1;
 if(!C1TargetRange(position,goal,radius))return 0;
 if(count&&C1PFFloat(p,0x38c)==goal[0]&&C1PFFloat(p,0x390)==goal[1]&&
    C1PFFloat(p,0x394)==goal[2]&&ActorMapPathBeyond(p,radius*2.f))return 0;
 return 1;
}

/* A goal change can clear the requested yaw after STOP selected
 * orientation 5. The sentinel leaves the current facing untouched,
 * just as it leaves the arrival notification unconstrained. */
static int ActorMapStopFacing(float requested,float base[3],float*heading){
 if(requested==-1.0f)return isfinite(base[0])&&isfinite(base[1])&&
    isfinite(base[2])&&isfinite(*heading);
 if(!ActorQuantizeAngle(requested,heading))return 0;
 base[0]=0;base[1]=base[2]=*heading;
 return 1;
}
/* 73C80, angle tolerance is inclusive on both sides of the wrap. */
static int ActorMapGoalYaw(float requested,float yaw,float tolerance){
 float delta;
 if(requested==-1.0f)return 1;
 if(!isfinite(requested)||!isfinite(yaw)||!isfinite(tolerance)||
    fabsf(requested)>1000000||fabsf(yaw)>1000000||tolerance<0)return -1;
 delta=requested-yaw;
 while(delta>180.f)delta-=360.f;
 while(delta< -180.f)delta+=360.f;
 return delta>=-tolerance&&delta<=tolerance;
}
/* 63490. The caller has already checked the complete path and origin.
 * A fresh or short route allows facing the enemy. Otherwise bound the
 * turn by projected progress, duration and the vertical profile. */
static int ActorMapApproachFacing(const unsigned char*p,const float*origin,const float*enemyDir,int now){
 const int elapsed=(int32_t)((uint32_t)now-C1PFWord(p,0x3bc));
 const int last=C1PFShort(p,0x380)-1,low=C1PFShort(p,0x388);
 const float dx=C1PFFloat(p,0x398),dy=C1PFFloat(p,0x39c);
 const float length=C1PFFloat(p,0x3ac);
 double blend,height,d,z;
 float fraction,reach,limit,prev;
 int i;
 if(elapsed<300||!ActorMapLongApproach(p))return 1;
 blend=(((double)dy*enemyDir[1]+(double)dx*enemyDir[0])+1.)*.5;
 fraction=(float)blend;reach=(float)(72.-blend*48.);
 if(length<reach||500.+(double)fraction*4500.<=elapsed)return 0;
 height=12.-(double)fraction*6.;limit=(float)(height*height);
 z=(double)C1PFFloat(p,0x3d0)-origin[2];
 if(low==last){
  z=((z/length)*reach+origin[2])-origin[2];
  return z*z<=limit;
 }
 if(z*z>limit)return 0;
 for(i=last;i>=low;i--){
  const unsigned offset=i*28;
  d=(((double)C1PFFloat(p,offset+4)-origin[1])*dy+
     ((double)C1PFFloat(p,offset)-origin[0])*dx)-reach;
  if(d>0){
   if(i==last)return 1;
   z=(((double)C1PFFloat(p,offset+8)-C1PFFloat(p,offset+36))*prev/
       ((double)prev-d)+C1PFFloat(p,offset+36))-origin[2];
   return z*z<=limit;
  }
  if(i!=last){
   z=(double)C1PFFloat(p,offset+8)-origin[2];
   if(z*z>limit)return 0;
  }
  prev=(float)d;
 }
 return 1;
}
/* Both an ordinary walk/run and a combat gait test the same normalized
 * three-dimensional direction against the updated path. */
static int ActorMapMovingFacing(const unsigned char*path,const float*origin,const float*enemy,int now){
 float toward[3],length,inverse;
 unsigned j;
 for(j=0;j<3;j++)toward[j]=(float)((double)enemy[j]-origin[j]);
 length=(float)((double)toward[0]*toward[0]+(double)toward[1]*toward[1]+(double)toward[2]*toward[2]);
 length=(float)sqrt(length);
 if(!isfinite(length))return -1;
 inverse=length?(float)(1./length):0.f;
 for(j=0;j<3;j++)toward[j]=(float)((double)toward[j]*inverse);
 return ActorMapApproachFacing(path,origin,toward,now);
}
static int ActorInterestPoint(C1MapMovement*,float[3],const float**);
/* 55560 after the direct window. Keep this particular enemy reserved
 * throughout the node query. A graph with no visible approach point
 * preserves the selected angles, just as in the released-enemy path. */
static int ActorMapHiddenPoint(C1MapMovement*c,const cod1ActorRecord_t*a,int now,
 float origin[3],const float**point){
 const uint32_t*row;
 uint32_t sample[3];
 float seen;
 if(!c->target.serial||c->target.sentientIndex>=COD1_SENTIENT_CAPACITY||now<0)return 0;
 row=a->observations.row[c->target.sentientIndex].word;
 memcpy(sample,row,sizeof(sample));
 if((sample[0]&255u)||sample[2]>(unsigned)now)return 0;
 if(!sample[2]){
  /* A newly selected opponent may have no sight sample yet. Never
   * infer visibility from that row. Resolve an approach point on the
   * graph for this live pair while pinning any retained slot history. */
  const unsigned j=c->target.sentientIndex;
  const uint64_t binding=a->observationTargets[j].serial;
  const uint64_t retired=binding?0:ActorHistoryRead(a,j);
  uint32_t before[C1PER14_WORDS];
  if(sample[0]||sample[1]||!ActorLeaseValid(&c->target)||!ActorVisibilityBinding(a,&c->target))return 0;
  memcpy(before,row,sizeof(before));
  return ActorInterestPoint(c,origin,point)&&!memcmp(before,row,sizeof(before))&&
      a->observationTargets[j].serial==binding&&ActorLeaseValid(&c->target)&&
      ActorVisibilityBinding(a,&c->target)&&(binding||ActorHistoryRead(a,j)==retired);
 }
 if(!a->observationTargets[c->target.sentientIndex].serial){
  /* A sidestep can still hold the previous heading when a new enemy
   * takes a retired Sentient slot. The retained row cannot supply
   * visibility. Resolve a fresh graph point for the live pair and
   * verify that the same release still owns the untouched history. */
  const unsigned j=c->target.sentientIndex;
  const uint64_t released=ActorHistoryRead(a,j);
  return released&&ActorObservationReused(a,&c->target)&&
      ActorInterestPoint(c,origin,point)&&!memcmp(sample,row,sizeof(sample))&&
      ActorHistoryRead(a,j)==released;
 }
 if(!ActorMapSightFraction(a,&c->target,(int)sample[2],0,&seen))return 0;
 return ActorInterestPoint(c,origin,point)&&!memcmp(sample,row,sizeof(sample))&&
    ActorMapSightFraction(a,&c->target,(int)sample[2],0,&seen);
}
/* 55700, team one with a current enemy and a live path. The path
 * delta and heading ring are already advanced by 550D0 when 55840
 * selects the destination for this tick. */
static int ActorMapTravelAngles(C1MapMovement*c,const C1PathStep*plan,const cod1ActorRecord_t*a,
 int now,const float*origin,const unsigned char*life,C1PredictionMotion*t,const char **guard){
 const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
 const uint32_t*row=a->observations.row[c->target.sentientIndex].word;
 const int mode=c->overrideMode;
 int face=mode==3;
 float offset=0;
 t->base[0]=o->pitch;t->base[1]=o->yaw;t->base[2]=o->yawCopy;
 memcpy(t->alternate,a->orientAngles138,12);
 if(c->sight.path){
  if(t->category==1)C1PathStepFacing(plan,o->pitch,o->yaw,o->yawCopy,t->base);
  else if(t->category!=7||!C1PathHeldHeading(&plan->history,plan->path,t->category,t->base)){*guard="retained-path";return 0;}
  t->desired=t->base[2];
  return 1;
 }
 if(!mode){
  float velocity[2],visible;
  memcpy(&offset,&c->offset130,4);
  memcpy(velocity,life+0xc,8);
  if(!isfinite(velocity[0])||!isfinite(velocity[1])){*guard="velocity";return 0;}
  if((!velocity[0]&&!velocity[1])||C1PFShort(plan->path,0x380)<=0)face=1;
  else{
   /* 55789 skips the one-second sight test on a sidestep. */
   if(a->scriptedController.timer28!=211){
    if(now<0||!row[2]||row[2]>(unsigned)now){*guard="observation-time";return 0;}
    /* The one-second window controls facing, not the lifetime of a
     * moving Actor. Validate the original sample and its owner before
     * discarding expired visibility and continuing along the path. */
    if(!ActorMapSightFraction(a,&c->target,(int)row[2],0,&visible)){*guard="observation-weight";return 0;}
    if((unsigned)now-row[2]>1000)visible=0;
   }
   if(a->scriptedController.timer28==211||visible>0){
    face=ActorMapMovingFacing(plan->path,origin,c->enemy,now);
    if(face<0){*guard="enemy-distance";return 0;}
   }
  }
 }
 if(face){
  float node[3];
  const float*point=c->enemy;
  if(!ActorMapDirectFacing(now,plan->path,row)&&
     !ActorMapHiddenPoint(c,a,now,node,&point)){*guard="travel-node";return 0;}
  if(point&&!ActorVisibleAngles(origin,point,offset,mode?t->alternate:t->base)){*guard="travel-angle";return 0;}
 }else if(!mode){
  C1PathStepFacing(plan,o->pitch,o->yaw,o->yawCopy,t->base);
 }else if(mode!=1){*guard="travel-mode";return 0;}
 t->desired=mode?t->alternate[2]:t->base[2];
 return 1;
}
/* 553E0. Scan physical Sentient order with the opposite team mask.
 * The client term is one quarter of squared distance. Only dx is
 * rounded before squaring and only a winning score is stored. */
static double ActorInterestCost(const float from[3],const float to[3],int client){
 const float x=(float)((double)to[0]-from[0]);
 const double y=(double)to[1]-from[1],z=(double)to[2]-from[2];
 const double cost=(z*z+y*y)+(double)x*x;
 return client?cost*.25:cost;
}
static int ActorInterestTarget(const cod1ActorLease_t*l,cod1ActorLease_t*target){
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const unsigned other=s->defaults.team==1?2:s->defaults.team==2?1:0;
 c1per14ScanCell_t cells[C1PER14_SLOTS];
 const float*from=g_entities[l->entity.slot].r.currentOrigin;
 float best=FLT_MAX;
 int n;
 memset(target,0,sizeof(*target));
 if(s->defaults.team>4||!s->enemyKnown||s->enemy.epoch)return 0;
 if(!other)return 1;
 if(!ActorPerceptionPoolRead(cells)||!C1MMP14_Vec(from))return 0;
 for(n=C1PER14_Scan(cells,0,1u<<other);n>=0;n=C1PER14_Scan(cells,n+1,1u<<other)){
  cod1ActorLease_t candidate;
  const gentity_t*e;
  double cost;
  if(!ActorPerceptionMemberLease(cod1Sentients+n,&candidate))return 0;
  e=g_entities+candidate.entity.slot;
  if(!C1MMP14_Vec(e->r.currentOrigin))return 0;
  cost=ActorInterestCost(from,e->r.currentOrigin,e->client!=NULL);
  if(cost<best){best=(float)cost;*target=candidate;}
 }
 return n==-1;
}
typedef struct {
 C1MapMovement*motion;
 cod1ActorLease_t target;
 C1SentientPosition point[2];
 unsigned team;
} C1MapInterestRead;
C1EnemyNodeResult G_Cod1NodeInterest(uint64_t,int,int,const C1SentientPosition[2],
 C1NRTrace,void*,int*,float[3]);
static int ActorInterestCurrent(C1MapInterestRead*q,uint64_t graph){
 const cod1ActorLease_t*l=&q->motion->owner->clock.owner.lease;
 C1SentientPosition p[2]={{0}};
 return ActorMapMovementCheck(q->motion,graph)&&ActorLeaseValid(&q->target)&&
   cod1Sentients[q->target.sentientIndex].defaults.team==q->team&&
   ActorEnemyEndpoint(l,p)&&ActorEnemyEndpoint(&q->target,p+1)&&
   ActorSameEndpoint(q->point,p)&&ActorSameEndpoint(q->point+1,p+1);
}
static int ActorInterestTrace(void*ctx,const float*a,const float*mins,const float*maxs,
 const float*b,unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 /* G_Cod1NodeInterest owns this graph throughout its synchronous trace.
  * Reopening the graph would reject its own busy flag. Check the same
  * position and both endpoints here, then revalidate publication on return. */
 C1MapInterestRead*q=ctx;
 const uint64_t graph=q->motion->graph;
 return graph&&ActorInterestCurrent(q,graph)&&ActorRouteSight(NULL,a,mins,maxs,b,pass,pass2,mask,blocked)&&
   ActorInterestCurrent(q,graph);
}
static int ActorInterestPoint(C1MapMovement*c,float origin[3],const float**point){
 const cod1ActorLease_t*l=&c->owner->clock.owner.lease;
 const int now=c->owner->request.now;
 C1MapInterestRead q={0};
 C1EnemyNodeResult result;
 cod1ActorLease_t after;
 int selected=-1;
 *point=NULL;
 q.motion=c;
 if(c->target.serial){
  q.target=c->target;
  if(!ActorLeaseValid(&q.target)||q.target.sentientIndex==l->sentientIndex)return 0;
 }else if(!ActorInterestTarget(l,&q.target))return 0;
 if(!q.target.serial)return 1;
 q.team=cod1Sentients[q.target.sentientIndex].defaults.team;
 if((q.team!=1&&q.team!=2)||cod1Sentients[l->sentientIndex].defaults.team!=3-q.team)return 0;
 if(!ActorEnemyEndpoint(l,q.point)||!ActorEnemyEndpoint(&q.target,q.point+1)||
    !ActorInterestCurrent(&q,0))return 0;
 result=G_Cod1NodeInterest(c->graph,q.team,now,q.point,ActorInterestTrace,&q,&selected,origin);
 if(!result.receipt||result.receipt!=c->graph||!ActorInterestCurrent(&q,0)||
    cod1Sentients[l->sentientIndex].defaults.team!=3-q.team)return 0;
 if(c->target.serial)after=c->target;
 else if(!ActorInterestTarget(l,&after))return 0;
 if(!ActorSameSenseOwner(&after,&q.target))return 0;
 /* Cache stores occur in Sentient order. Empty lookup preserves the
  * previous slot. Its fallback/valid bytes still belong to this graph. */
 for(unsigned j=0;j<2;j++)if(result.refresh[j]){
  cod1SentientRecord_t*s=cod1Sentients+(j?q.target.sentientIndex:l->sentientIndex);
  s->nearestGraphReceipt=result.receipt;
  if(result.replace[j])s->observation54=result.slot[j];
  s->observation59=result.fallback[j];s->observation58=1;
 }
 if(selected>=0)*point=origin;
 if(g_debugMove.integer>1)G_Printf("[map interest] owner=%u tick=%d target=%u nodes=%d/%d selected=%d\n",
    l->entity.slot,now,q.target.entity.slot,(int)result.slot[0]-1,(int)result.slot[1]-1,selected);
 return 1;
}
#include "../bg_cod1_actor_path_wall.h"
extern int G_Cod1GscMapReplan(const C1MCRequest*,const C1MCPrepared*,
 const cod1ActorRouteGraphInput_t*,const cod1ActorRouteGraphServices_t*,cod1ActorRouteGraphPlan_t*);
typedef struct {
 C1MapMovement*move;
 C1SentientPosition nearest;
 Cod1ActorSuppressionPlane planes[4];
 unsigned team;
 int planned;
 cod1ActorRouteGraphPlan_t plan;
} C1MapReplan;
static int ActorMapReplanCheck(const C1MapReplan*c,uint64_t graph){
 const cod1ActorLease_t*l=&c->move->owner->clock.owner.lease;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 C1SentientPosition p={0};
 GscEntityRef parent;
 return ActorMapMovementCheck(c->move,graph)&&ActorRouteParent(&l->entity,&parent)&&!parent.epoch&&
   cod1Sentients[l->sentientIndex].defaults.team==c->team&&
   !memcmp(c->planes,a->suppressionPlanes,sizeof(c->planes))&&
   ActorEnemyEndpoint(l,&p)&&ActorSameEndpoint(&c->nearest,&p);
}
static int ActorMapReplanCurrent(void*ctx){
 return ActorMapReplanCheck(ctx,0);
}
/* G_Cod1NodeGraphPlanActorPath pins the graph before calling current.
 * A position goal cannot open a second graph read here. Match the path
 * to the input receipt inside this callback. The caller checks the
 * publication before entering the planner and once more after it returns. */
static int ActorMapReplanPinned(void*ctx){
 const C1MapReplan*c=ctx;
 const uint64_t graph=c->move->graph;
 return graph&&graph==c->move->pathGraph&&ActorMapReplanCheck(c,graph);
}
/* 5039A retires the old route and replans to the physical endpoint
 * with no allowance. Keep the requested goal vector at +38C even if
 * the new physical endpoint was rounded. Nothing here relinks an Actor. */
static int ActorMapWallPlan(C1MapReplan*c,C1MapMovement*move,unsigned char*p){
 C1MapPoseCall*frame=move->owner;
 const cod1ActorLease_t*l=&frame->clock.owner.lease;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 cod1ActorRouteGraphInput_t input={0};
 cod1ActorRouteGraphServices_t services={ActorRouteSight,ActorRouteTrace,ActorMapReplanPinned,c};
 cod1ActorRouteGraphPlan_t*plan=&c->plan;
 const int old=C1PFShort(p,0x380);
 c->move=move;c->team=cod1Sentients[l->sentientIndex].defaults.team;
 memcpy(c->planes,a->suppressionPlanes,sizeof(c->planes));
 if(!ActorEnemyEndpoint(l,&c->nearest)||!ActorMapReplanCurrent(c)||old<=0||
    c->nearest.slot>2048||!move->graph||move->graph!=move->pathGraph)return 0;
 input.graphReceipt=move->graph;
 input.request.team=c->team;input.request.now=frame->request.now;
 input.request.allowTraverse=(C1PFWord(p,0x3b8)>>4)&1;
 memcpy(input.request.origin,move->fields.origin,12);memcpy(input.request.goal,p,12);
 if(!C1PFRetire(input.path.words,p,input.request.origin))return 0;
 C1PFSetWord(input.path.words,0x380,0);
 input.path.nearestNode=-1;
 if(c->nearest.graph==move->graph){
  input.path.nearestNode=(int)c->nearest.slot-1;
  input.path.nearestValid=c->nearest.valid;input.path.nearestFallback=c->nearest.fallback;
 }
 for(unsigned i=0;i<4;i++)if(c->planes[i].since){
  unsigned n=input.request.planeCount++;
  memcpy(input.request.normals[n],c->planes[i].normal,8);input.request.limits[n]=c->planes[i].limit;
 }
 if(!G_Cod1GscMapReplan(frame->clock.q,frame->borrowed,&input,&services,plan)||
    !ActorMapReplanCurrent(c)||plan->graphReceipt!=move->graph)return 0;
 /* A solid may have disconnected the two endpoints. A completed miss
  * must return the retired descriptor intact, with no route or retry.
  * The next state visit can query the original order again. */
 if(plan->result.action==C1PN_ACTOR_ROUTE_EMPTY){
  if(plan->result.search.found||plan->path.actor0774||
     memcmp(plan->path.words,input.path.words,C1PF_BYTES))return 0;
 }else if(plan->result.action!=C1PN_ACTOR_ROUTE_BUILT||C1PFShort(plan->path.words,0x380)<=0)return 0;
 memcpy(plan->path.words+0x38c,p+0x38c,12);
 memcpy(p,plan->path.words,C1PF_BYTES);
 c->planned=1;
 return 1;
}
/* 5128B calls 4FEB0 instead of the stationary solver. A completed
 * move returning zero has a separate path fallback at 512E5. An absent
 * collision result or stale provider is still an error. */
/* Only this stack-local pair is passed to the single travel solve.
 * Between the queries C1APMove uses private arithmetic and C1APQueryHull
 * validates private copies. Recovery, prediction, wall retries and later
 * movement calls have no access to the first read. */
typedef struct {C1MapMovement*move;uint64_t adjacent;} C1MapTravelQueries;
static int ActorMapTravelTrace(void*ctx,const float*start,const float*end,const float*lo,
 const float*hi,int pass,unsigned mask,C1APTrace*out){
 C1MapTravelQueries*run=ctx;
 C1MapMovement*c=run->move;
 unsigned index=c->owner->clock.owner.lease.actorIndex;
 /* No player-lifetime observation or external write-watch check may
  * be part of the transfer. Preserve the ordinary first-trace path. */
 if(index>=COD1_ACTOR_CAPACITY||c->contact.serial||cod1Actors[index].avoidance77c.serial||
    cod1TurretWatches[0].base||cod1TurretWatches[1].base){
  run->adjacent=0;
  return ActorMapMovementTrace(c,start,end,lo,hi,pass,mask,out);
 }
 return ActorCapsuleMoveTrace(&c->world,c->owner->clock.owner.lease.entity.slot,ActorPredictionMask(c->fields.image+0x10),
     ActorMapMovementCurrent,c,start,end,lo,hi,pass,mask,out,&run->adjacent);
}
static int ActorMapTravelSolve(C1MapMovement*c,C1PredictionStep*s,const unsigned char*life){
 C1MapTravelQueries run={c,0};
 unsigned char input[C1AP_BYTES],local[C1AP_LOCAL_BYTES]={0};
 memcpy(input,life,sizeof(input));memcpy(input,c->fields.origin,12);
 memcpy(input+0x2c,s->motion.world,12);
 C1APSetU(input,0x40,s->motion.physics);C1APSetF(input,0x44,c->gravity);
 s->flags=c->flags&~12u;
 if(!C1APMove(&s->move,input,local,0,ActorMapTravelTrace,&run)||!ActorMapMovementCurrent(c))return 0;
 C1APSetU(s->move.physics,0x40,0);
 s->ground=C1APS(s->move.physics,0x18);s->changed=s->ground!=C1APS(life,0x18);
 return 1;
}
/* A step can touch three different surfaces. Keep the allocation
 * read at each solve through the last path callback. Neither a goal
 * lease nor a selected stationary neighbour owns a physical hit. */
typedef struct {
 C1PWPlane plane;
 C1ContactOwner owner;
 cod1ActorLease_t target;
 cod1PathContact_t physical;
 float origin[3],mins[3],maxs[3];
} C1MapWallHit;
typedef struct {
 C1MapWallHit hit[3];
 C1PWDecision choice;
 int count;
} C1MapWallHits;
static int ActorMapWallRead(const C1MapMovement*c,unsigned slot,C1MapWallHit*out){
 const cod1ActorLease_t*l=&c->owner->clock.owner.lease;
 C1MapWallHit h={0};
 h.plane.hit=slot;
 if(slot!=2047&&slot!=2046){
  const gentity_t*e;
  if(slot>=ENTITYNUM_WORLD||slot==l->entity.slot||!ActorContactBind(slot,&h.owner)||
     h.owner.ref.epoch!=l->entity.epoch)return 0;
  e=g_entities+slot;
  if(!e->r.linked)return 0;
  memcpy(h.origin,e->r.currentOrigin,12);memcpy(h.mins,e->r.mins,12);memcpy(h.maxs,e->r.maxs,12);
  if(cod1SentientByEntity[slot]){
   if(!SentientLeaseForEntity(&h.owner.ref,&h.target)||!ActorRefEqual(&h.target.entity,&h.owner.ref)||
      (slot?(!ActorMapContactPeer(l,&h.target)||h.target.serial!=h.owner.actorSerial):
       (!ActorMapPlayerObstacle(&h.target)||h.owner.actorSerial)))return 0;
   h.plane.sentient=1;
  }else{
   if(!slot||h.owner.actorSerial)return 0;
   h.physical=G_Cod1PathPhysicalContact(&h.owner.ref);
   if(!h.physical.valid||(h.physical.receipt&&
      (h.physical.receipt!=c->graph||!h.physical.revision)))return 0;
   h.plane.flags=h.physical.flags;h.plane.disconnected=h.physical.time;
  }
 }
 *out=h;return 1;
}
static int ActorMapWallCurrent(const C1MapMovement*c,const C1MapWallHits*w){
 for(int i=0;i<w->count;i++){
  const C1MapWallHit*old=w->hit+i;
  C1MapWallHit value;
  if(old->plane.hit>=2046)continue;
  if(!ActorMapWallRead(c,old->plane.hit,&value)||
     !ActorRefEqual(&old->owner.ref,&value.owner.ref)||old->owner.actorSerial!=value.owner.actorSerial||
     old->plane.sentient!=value.plane.sentient||
     (old->plane.sentient&&!ActorSameSenseOwner(&value.target,&old->target))||
     value.physical.receipt!=old->physical.receipt||value.physical.revision!=old->physical.revision||
     value.plane.flags!=old->plane.flags||value.plane.disconnected!=old->plane.disconnected||
     memcmp(old->origin,value.origin,12)||memcmp(old->mins,value.mins,12)||memcmp(old->maxs,value.maxs,12))return 0;
 }
 return 1;
}
static int ActorMapWallRemember(const C1MapMovement*c,C1MapWallHits*w,unsigned slot){
 if(w->count>=3||!ActorMapWallRead(c,slot,w->hit+w->count))return 0;
 w->count++;
 return 1;
}
/* 4FEB0 retries in the same pinned collision world as the first solve.
 * The stamp belongs to the path, the deadline to the Actor. */
static int ActorMapWallTurn(C1MapMovement*c,C1PredictionStep*s,
 unsigned char*p,const unsigned char*life,C1MapWallHits*w){
 C1PWTurn turn={0};
 unsigned char*body=s->move.physics;
 const unsigned first=C1APU(body,0xf0);
 const unsigned i=c->owner->clock.owner.lease.actorIndex;
 const float*position=c->fields.origin;
 float delta[3],solved[3];
 const int stamp=(int32_t)C1PFWord(p,0x3bc),retry=cod1Actors[i].defaults.cell0774;
 int pass,blocked;
 if(first==2047)return 1;
 if(!c->world||!ActorMapMovementCurrent(c)||!ActorMapWallRemember(c,w,first))return 0;
 if(!s->move.result)return 1;
 memcpy(delta,body+0x2c,12);
 if(C1PWActive(p)){
  for(pass=0;pass<2&&!body[0x104];pass++){
   unsigned char start[C1AP_BYTES];
   float hit[2],normal[2];
   C1APMovement result;
   if(!C1PWRetry(&w->hit[pass].plane,stamp,c->owner->request.now,retry))break;
   memcpy(hit,body+0xf4,8);memcpy(normal,body+0xfc,8);
   if(!C1PWAdjust(p,c->flags,hit,normal,delta,&turn)||!C1MMP14_Vec(delta))return 0;
   memcpy(start,body,sizeof(start));
   memcpy(start,position,12);memcpy(start+0xc,life+0xc,12);
   memcpy(start+0x18,life+0x18,2);memcpy(start+0x1c,life+0x1c,12);
   memcpy(start+0x2c,delta,12);memcpy(start+0xfc,normal,8);
   C1APSetU(start,0x40,s->motion.physics);
   if(!C1APMove(&result,start,s->move.local,s->move.counter,ActorMapMovementTrace,c)||
      !ActorMapMovementCurrent(c)||!ActorMapWallCurrent(c,w)||
      !ActorMapWallRemember(c,w,C1APU(result.physics,0xf0)))return 0;
   s->move=result;
   if(!result.result){
    C1APSetU(body,0x40,0);
    s->ground=C1APS(body,0x18);s->changed=s->ground!=C1APS(life,0x18);
    return 1;
   }
   memcpy(delta,body+0x2c,12);
  }
 }
 s->flags=(c->flags&~12u)|turn.side;
 memcpy(solved,body,12);
 blocked=C1APU(body,0xf0)!=2047&&C1PWRebuild(p,c->flags,turn.side,position,solved,delta);
 w->choice=C1PWResolve(p,&w->hit[0].plane,&w->hit[w->count-1].plane,blocked);
 if(g_debugMove.integer>1)
  G_Printf("[wall turn] owner=%u tick=%d side=%u contact=%u request=%d budget=%.5f current=%d\n",
    c->owner->clock.owner.lease.entity.slot,c->owner->request.now,turn.side,C1APU(body,0xf0),
    w->choice.rebuild,C1PFFloat(p,0x3b0),cod1Actors[i].mapPath.source);
 C1APSetU(body,0xf0,w->choice.hit);C1APSetU(body,0x40,0);
 s->ground=C1APS(body,0x18);s->changed=s->ground!=C1APS(life,0x18);
 return 1;
}
/* 51290 uses the original displacement when a rebuild returned the
 * same point count. This follows the full graph and collision queries
 * and leaves the new route active. It never writes the script goal. */
static int ActorMapWallFinish(C1MapReplan*c,C1MapMovement*move,C1PredictionStep*s,
 unsigned char*p,const C1MapWallHits*w){
 const int request=w->choice.rebuild;
 const int count=C1PFShort(p,0x380);
 const float*from=move->fields.origin;
 unsigned char*body=s->move.physics;
 const cod1ActorLease_t*l=&move->owner->clock.owner.lease;
 int same=0;
 if(request){
  if(!ActorMapWallPlan(c,move,p))return 0;
  same=count==C1PFShort(p,0x380);
  if(!w->count||!ActorMapWallCurrent(move,w))return 0;
  if(same){
   const C1MapWallHit*last=w->hit+w->count-1;
   C1APSetU(body,0xf0,C1PWPublishedHit(w->choice,last->plane.hit,same));
   s->contacts.hit=last->owner;
  }
 }
 /* With no new route, keep the solid's solved displacement. Applying
  * the old slope or a nearest-node fallback would cross the plane. */
 if(!request||C1PFShort(p,0x380)>0)
  C1PWFinish(p,body,from,s->move.result&&!same,
    c->planned?c->plan.path.nearestFallback:cod1Sentients[l->sentientIndex].observation59);
 if(g_debugMove.integer>1&&!s->move.result)
  G_Printf("[wall zero] owner=%u tick=%d count=%d at=%.3f %.3f %.3f\n",
    l->entity.slot,move->owner->request.now,count,C1APF(body,0),C1APF(body,4),C1APF(body,8));
 if(g_debugMove.integer>1&&request)
  G_Printf("[wall route] owner=%u tick=%d count=%d/%d nearest=%d fallback=%d same=%d at=%.3f %.3f %.3f\n",
   l->entity.slot,move->owner->request.now,count,C1PFShort(p,0x380),
   c->plan.path.nearestNode,c->plan.path.nearestFallback,same,C1APF(body,0),C1APF(body,4),C1APF(body,8));
 return 1;
}
/* 572C0 leaves the GSC orientation at +134 intact. Its angle belongs to
 * the same Actor and animation runtime as a moving override. */
static int ActorMapOverrideCurrent(const cod1ActorLease_t*l,const C1GARecord*r,
                                   const C1AIRecord*p,unsigned mode,int now,int pain){
 /* +134 selects either the stored angles, the motion history or
  * the current enemy. A pain MAIN has no direct-facing request. */
 return (mode==1||mode==2||(!pain&&mode==3))&&p->knownAngle&&p->known144&&!p->cell0144&&
    !memcmp(l,&p->lease,sizeof(*l))&&!memcmp(l,&r->lease,sizeof(*l))&&
    p->runtime==r->runtime&&p->catalog==r->catalog&&p->tick>=0&&p->tick<=now;
}

/* 55840 mode 1 retains both triples. Neither 552C0 nor 553E0
 * runs. Translation can still follow the path while the Actor turns
 * toward the script angle at +140. */
static int ActorMapFixedHeading(unsigned mode,float pitch,float yaw,float copy,
                               const float alternate[3],float base[3],float*desired){
 if(mode!=1||!isfinite(pitch)||!isfinite(yaw)||!isfinite(copy)||
    !isfinite(alternate[0])||!isfinite(alternate[1])||!isfinite(alternate[2]))return 0;
 base[0]=pitch;base[1]=yaw;base[2]=copy;*desired=alternate[2];
 return 1;
}

/* 55700 with no enemy. A goal can change after path selection and
 * clear +78F. Only the remaining route and XY velocity select 553E0. */
static int ActorMapInterestMode(int remaining,float vx,float vy){
 if(!isfinite(vx)||!isfinite(vy))return -1;
 return remaining<=0||(!vx&&!vy);
}

/* 530D3 branches directly to 531B2 for category 8. LerpPosition has
 * already set the entity transform. Neither the physics origin nor the
 * velocity is a new root-motion input. Retain the common area queries. */
static int ActorMapLinkAndContact(C1MapPoseCall*owner,const void*position,int *stage){
 const cod1ActorLease_t*l=&owner->clock.owner.lease;
 const gentity_t*e=g_entities+l->entity.slot;
 unsigned team;
 if(!MotionLink(l)||!ActorMapPublishCurrent(owner)||!ActorLeaseValid(l)||!e->r.linked||
    memcmp(e->r.currentOrigin,position,12)||memcmp(e->s.pos.trBase,position,12)||
    memcmp(e->r.currentAngles,e->s.apos.trBase,12))return 0;
 *stage=8;
 return ActorPerceptionTailTeam(l,&team)&&
    G_Cod1MapActorContacts(l,team,ActorMapPublishCurrent,owner,ActorMapPathTouch)&&
    ActorMapPublishCurrent(owner)&&ActorLeaseValid(l)&&!memcmp(e->r.currentOrigin,position,12);
}
static int ActorMapManualPosition(cod1ActorRecord_t*a,gentity_t*e){
 if(!ActorMapDeathPlayback(a)||a->mapPath.category!=8||a->defaults.allocation.cell025c!=8||
    memcmp(e->r.currentOrigin,a->nativeData.entity.origin,12)||
    memcmp(e->r.currentAngles,a->nativeData.entity.angles,12))return 0;
 for(unsigned i=0;i<3;i++)if(!isfinite(e->r.currentOrigin[i])||!isfinite(e->r.currentAngles[i]))return 0;
 a->defaults.pathWords[(0x748-0x374)/4]=0;
 G_SetOrigin(e,a->nativeData.entity.origin);e->s.pos.trType=TR_INTERPOLATE;
 G_SetAngle(e,a->nativeData.entity.angles);e->s.apos.trType=TR_INTERPOLATE;
 return 1;
}
static int ActorMapPrepareTravel(C1MapMovement*,C1PathStep*,const float*,const float*,unsigned);
static int ActorMapSeparationDraw(void*ctx){
 return ActorMapMovementCurrent(ctx)?rand():-1;
}
/* Keep the same stage in the in-game error and the diagnostic row.
 * A script error supplied by the caller has precedence. */
static int ActorMapMotionFailure(const cod1ActorLease_t*l,int stage,char*error,size_t cap){
 static const char*const phases[]={
  "selection or obstacles","movement owner","animation root","movement delta",
  "heading or navigation","physics or contact","ground or collision","link or ground update",
  "touch","manual position or wall plan","wall turn","traverse edge","traverse commit"
 };
 if(error&&cap&&!error[0]){
  const char*name=(unsigned)stage<sizeof(phases)/sizeof(phases[0])?phases[stage]:"unknown phase";
  snprintf(error,cap,"actor %u/%u movement %d: %s",l->entity.slot,l->entity.generation,stage,name);
 }
 return 0;
}
/* Ground is also the previous-step scalar consumed by GAME 664B0.
 * A completed release retains that scalar for the next probe only. It
 * confers no current contact or right to project a slot into the wire. */
static int ActorMapFreedSupport(const C1ActorReserveFields*before,const gentity_t*e,int now){
 const C1ContactOwner*b=&before->contacts.ground;
 const unsigned slot=C1APS(before->image+0x10,0x18);
 const gentity_t*t;
 if(slot<MAX_CLIENTS||slot>=ENTITYNUM_WORLD||slot>=(unsigned)level.num_entities||
    e->s.groundEntityNum!=(int)slot||!cod1EntityActive||!cod1EntityEpoch||
    b->ref.epoch!=cod1EntityEpoch||b->ref.slot!=slot||!b->ref.generation||
    b->ref.generation!=cod1EntityGeneration[slot]||b->actorSerial||cod1EntityRetired[slot]||
    cod1ActorByEntity[slot]||cod1SentientByEntity[slot])return 0;
 t=g_entities+slot;
 return !t->inuse&&!t->r.linked&&!t->client&&!t->s.number&&t->classname&&
    t->freetime==now&&now==level.time&&now>0&&!strcmp(t->classname,"freed");
}
static int ActorMapSupportInput(const C1ActorReserveFields*before,const gentity_t*e,int now,
 int category,int*released){
 const unsigned slot=C1APS(before->image+0x10,0x18);
 if(ActorContactCurrent(slot,&before->contacts.ground)){*released=0;return 1;}
 /* Categories 5/6 retain support in direct/slide motion. Category 8
  * does not call the solver. None may project a released slot. */
 if((category!=1&&category!=2&&category!=3&&category!=4&&category!=7)||
    !ActorMapFreedSupport(before,e,now))return 0;
 *released=1;
 return 1;
}
static int ActorMapReplacementSupport(const C1ActorReserveFields*before,
 const C1PredictionStep*s,uint64_t world){
 return world&&(s->motion.physics==1||s->motion.physics==2)&&s->changed&&
  s->ground!=C1APS(before->image+0x10,0x18);
}
/* 52BE2, 61500. Resolve the physical path node before touching
 * the state queue. Physics, contact and navigation callbacks can still
 * reject the move. Publish +244, +248, +120 and the queue together. */
typedef struct {
 cod1NegotiationPair_t edge;
 cod1ActorCriticalState_t before,after;
 uint64_t serial,goal,frame;
 int lower;
 float yaw;
} C1MapTraverseArrival;
static int ActorMapPlanTraverse(const cod1ActorRecord_t*a,const unsigned char*path,
 int lower,C1MapTraverseArrival*out){
 C1MapTraverseArrival v={0};
 const int top=a->turretMount.currentTop,base=a->turretMount.currentStack[0];
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 if(!a->alive||!a->serial||!a->mapPath.frame||!a->mapPath.goal||
    a->mapPath.goal!=a->goal.assignment||a->mapPath.category!=1||a->mapPath.kind||
    a->mapPath.source<1||a->mapPath.source>3||a->pathPlanning||
    (top!=0&&(top!=1||a->turretMount.currentStack[1]!=8))||
    a->turretMount.mounted||ActorMapTraverseOwned(a)||!ActorMapOrdinaryStack(a)||
    (a->combat.active?(base!=1&&base!=2):base!=4)||
    !a->goalGraphReceipt||a->pathGraphReceipt!=a->goalGraphReceipt||
    lower<=0||lower>=32||lower>=C1PFShort(path,0x380)||lower!=C1PFShort(path,0x386)||
    lower!=C1PFShort(p,0x386)||!(path[0x3b8]&0x40)||
    memcmp(path+28*(lower-1),p+28*(lower-1),56))return 0;
 v.serial=a->serial;v.goal=a->goal.assignment;v.frame=a->mapPath.frame;v.lower=lower;
 v.before=ActorStateQueueKernel(a);v.after=v.before;
 if(!v.before.native_cell02a4||Cod1ActorPlanPush(&v.after,11)!=1||
    v.after.top!=1||v.after.stack[0]!=base||v.after.stack[1]!=11||
    v.after.command_count!=1||v.after.commands[0].operation!=(top?1:2)||v.after.commands[0].state!=11||
    !G_Cod1NodeGraphNegotiationPath(a->pathGraphReceipt,C1PFWord(path,28*lower+24),
      C1PFWord(path,28*(lower-1)+24),&v.edge)||v.edge.sessionId!=cod1GenericMapOwner.id||
    !GscMapTraverseKey(v.edge.script.entry)||!ActorQuantizeAngle(v.edge.yaw,&v.yaw))return 0;
 *out=v;
 return 1;
}
static int ActorMapTraverseUnchanged(const cod1ActorRecord_t*a,const unsigned char*p,
 const C1MapTraverseArrival*v){
 cod1ActorCriticalState_t live=ActorStateQueueKernel(a);
 const int lower=v->lower;
 return lower>0&&lower<32&&lower==C1PFShort(p,0x386)&&lower<C1PFShort(p,0x380)&&
  a->alive&&a->serial==v->serial&&!ActorMapTraverseOwned(a)&&
  a->mapPath.frame==v->frame&&a->mapPath.goal==v->goal&&a->goal.assignment==v->goal&&
  a->pathGraphReceipt==v->edge.receipt&&a->goalGraphReceipt==v->edge.receipt&&
  v->edge.sessionId==cod1GenericMapOwner.id&&C1PFWord(p,28*lower+24)==v->edge.beginPhysical&&
  C1PFWord(p,28*(lower-1)+24)==v->edge.endPhysical&&
  !memcmp(&live,&v->before,sizeof(live))&&G_Cod1NodeGraphNegotiationCurrent(&v->edge);
}
static void ActorMapCommitTraverse(cod1ActorRecord_t*a,const C1MapTraverseArrival*v){
 ActorStateQueueCommit(a,&v->after);
 a->mapTraverse.serial=v->serial;a->mapTraverse.goal=v->goal;a->mapTraverse.frame=v->frame;
 a->mapTraverse.edge=v->edge;
 a->mapTraverse.replacedCritical=v->after.commands[0].operation==1;
 a->defaults.allocation.cell0120=1;
}
/* A node script can request gravity during a climb. Its edge mode
 * remains the traversal default. ActorSelectCategory applies animMode
 * before MAIN runs, so move using the committed category for this frame.
 * A later mode write is a request for the next selection. */
static int ActorMapTraverseMotionCategory(const cod1ActorRecord_t*a){
 const unsigned selected=a->defaults.allocation.cell025c;
 const unsigned mode=a->nativeMode264;
 if(!ActorMapTraverseSource(a)||!a->scriptedController.selectionSerial||
    a->scriptedController.currentSource!=a->mapPath.source||
    a->scriptedController.lastSelectionFrame!=a->mapPath.frame||
    a->scriptedController.nativeClass268!=1||a->scriptedController.requestedCategory260||
    a->scriptedController.lastCategory258!=selected||(mode&&mode!=4&&mode!=6))return 0;
 /* Slide is only selected by an edge. Gravity and no-gravity may
  * have been set by the animation command on the same live edge. */
 return selected==4||selected==6||(selected==5&&a->mapPath.category==5)?(int)selected:0;
}
/* On POP 11 or leaving cover the next Think can change gait. Selection
 * applies the last animation mode before the MAIN replacement clears
 * it. Critical state 8 keeps the same selection and physics until
 * the base Think is allowed to select a category again. */
static int ActorMapReturnMotionCategory(const cod1ActorRecord_t*a){
 const unsigned selected=a->defaults.allocation.cell025c;
 const uint64_t previous=a->mapPath.motionReturn.selection;
 const int source=a->mapPath.motionReturn.source;
 if(!GscMapTraverseSource(source)&&
    (!a->combat.active||source<GSC_MAP_COVER_FIRST||source>GSC_MAP_COVER_LAST))return 0;
 if(a->mapPath.kind||ActorMapTraverseOwned(a)||!previous||previous==UINT64_MAX||
    !a->mapPath.motionReturn.frame||a->mapPath.motionReturn.frame>a->mapPath.frame||
    (a->mapPath.motionReturn.frame!=a->mapPath.frame&&
     (a->turretMount.currentTop!=1||a->turretMount.currentStack[1]!=COD1_CRITICAL_STATE))||
    a->scriptedController.selectionSerial!=previous+1||
    a->scriptedController.lastSelectionFrame!=a->mapPath.frame||
    a->scriptedController.currentSource!=a->mapPath.source||
    a->scriptedController.nativeClass268||a->scriptedController.requestedCategory260||
    a->scriptedController.lastCategory258!=selected||a->nativeMode264||
    a->mapPath.motionReturn.mode!=selected)return 0;
 return selected==4||selected==6?(int)selected:0;
}
static int ActorMapStopReturnCategory(const cod1ActorRecord_t*a){
 if(!a->combat.active||a->mapPath.category!=7||a->mapPath.source<1||a->mapPath.source>3||
    a->turretMount.currentStack[0]!=1||a->scriptedController.timer28!=100||
    !a->mapPath.goal||a->mapPath.goal!=a->goal.assignment)return 0;
 return ActorMapReturnMotionCategory(a);
}
static int ActorMapSearchMotionCategory(const cod1ActorRecord_t*a){
 const unsigned selected=a->defaults.allocation.cell025c;
 if(selected==a->mapPath.category)return (int)selected;
 if(!a->combat.active||a->mapPath.source!=GSC_MAP_REACQUIRE||a->mapPath.category!=2)return 0;
 return ActorMapReturnMotionCategory(a);
}
/* Both combat travel and ordinary state 4 can resume after negotiation.
 * Keep the cursor unchanged until the first category-1 interval. */
static int ActorMapTravelReturnCategory(const cod1ActorRecord_t*a){
 if(a->mapPath.category!=1||a->mapPath.source<1||a->mapPath.source>3)return 0;
 if(a->combat.active){
  if(a->turretMount.currentStack[0]!=1&&a->turretMount.currentStack[0]!=2)return 0;
 }else if(a->turretMount.currentStack[0]!=4||a->critical.stack[0]!=4||
          a->mapPath.source<2||a->scriptedController.timer28!=500||
          !a->mapPath.goal||a->mapPath.goal!=a->goal.assignment)return 0;
 return ActorMapReturnMotionCategory(a);
}
#include "g_cod1_actor_custom_motion.inc"
static int ActorMapMotionStep(C1MapPoseCall*owner,char*error,size_t cap){
 const C1MCRequest*q=owner->clock.q;
 const cod1ActorLease_t*l=&owner->clock.owner.lease;
 const unsigned i=l->actorIndex;
 cod1ActorRecord_t*a=cod1Actors+i;
 C1GARecord*r=cod1GenericActors+i;
 gentity_t*e=g_entities+l->entity.slot;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const c1XAnimTree_t*tree=ActorMapTreeForLease(l);
 C1MapMovement c={0};
 const int linked=a->scriptedAux.link==FRESH_LINK_ATTACHED;
 const int custom=a->alive&&m->currentSource==GSC_MAP_CUSTOM;
 if(custom&&linked)return ActorCustomMotion(owner,error,cap);
 C1LinkedBasePose linkPose;
 C1MapReplan wall={0};
 C1MapWallHits planes={0};
 C1PathStep plan={0};
 C1MapTraverseArrival arrival={0};
 C1PredictionStep s={0};
 C1PredictionMotion*t=&s.motion;
 c1agr14Projection_t active={0};
 const unsigned char*life=c.fields.image+0x10;
 const float*position=c.fields.origin;
 unsigned hit=2047;
 int ok,stage=0,interest=0,ground,released=0;
 const char*headingRefused=NULL;
 const int dying=!a->alive,pain=a->alive&&a->mapPath.source==GSC_MAP_PAIN;
 const int traversal=a->alive&&GscMapTraverseSource(a->mapPath.source);
 const int combat=!dying&&!pain&&!traversal&&!custom&&a->combat.active;
 const int held=combat&&ActorMapRetainedStop(a);
 const int waiting=!dying&&!pain&&!traversal&&!combat&&ActorMapOrdinaryWait(a,q->now);
 /* Cover and ordinary travel use the same zero-root category while
  * the outgoing MAIN finishes over the cleared path. */
 const int changedTravel=!dying&&!pain&&!traversal&&ActorMapHeldTravelGoal(a);
 const int stopped=!dying&&!traversal&&(ActorMapStopped(a)||held||waiting||changedTravel);
 const int orientation=a->defaults.allocation.cell0120;
 const int moving=combat&&ActorMapCombatMoving(a);
 const int searching=combat&&ActorMapCombatSearching(a);
 const int cover=combat&&ActorMapCoverFiring(a);
 const int atCover=combat&&orientation==1&&m->timer28==101&&ActorMapCoverCritical(a);
 /* Search can select WALK with category 7. It still owns the
  * combat heading and separates through the combat root interval. */
 const int aiming=combat&&!moving&&(!stopped||searching);
 const int returning=(moving||(!combat&&!dying&&!pain&&!traversal&&!custom&&!stopped))&&
                     a->defaults.allocation.cell025c!=1;
 const int arrivalReturn=!combat&&(returning||stopped)&&ActorCustomArrivalMotion(a);
 const int stopReturn=held&&!aiming&&a->defaults.allocation.cell025c!=7;
 const int rootMotion=aiming||dying||pain||traversal||custom||returning||stopReturn||arrivalReturn;
 const int category=traversal?ActorMapTraverseMotionCategory(a):
    arrivalReturn?3:returning?ActorMapTravelReturnCategory(a):
     stopReturn?ActorMapStopReturnCategory(a):
    aiming&&searching?ActorMapSearchMotionCategory(a):
    rootMotion?a->mapPath.category:(stopped?7:1);
 const int searchHeading=searching&&(a->mapPath.category==7||m->timer28==211);
 if(!tree||memcmp(l,&r->lease,sizeof(*l))||!a->mapPath.frame||!ActorMapMovementState(a)||
    !a->mapPath.goal||!m->selectionSerial||
    (dying?m->currentSource!=GSC_MAP_DEATH:pain?m->currentSource!=GSC_MAP_PAIN:
     (traversal||custom)?m->currentSource!=a->mapPath.source:aiming?m->currentSource!=(cover||searching?a->mapPath.source:GSC_MAP_COMBAT):
     (stopped?m->currentSource!=a->mapPath.source:(m->currentSource<(moving?1:2)||m->currentSource>3)))||
    !category||a->defaults.allocation.cell025c!=category||
    (!cover&&!dying&&!traversal&&!custom&&a->nativeMode264)||m->nativeClass268!=(cover||traversal||custom)||
    (custom?!ActorCustomGroundFacing(a):dying||pain||traversal?orientation!=1:combat?(searchHeading?(orientation!=3&&orientation!=4):
      orientation!=((cover||atCover)?1:aiming&&!searching?3:4)):
     (a->defaults.allocation.cell0134?a->defaults.allocation.cell0134>2:
      (orientation!=2&&orientation!=4&&(!stopped||orientation!=5))))||
    !ActorMapStepObstacles(l,a,q->now,stopped,aiming,waiting))goto fail;
 stage=1;
 if(a->mapPath.contact.serial){
  c.contact=a->mapPath.contact;
  memcpy(c.neighbour,g_entities[c.contact.entity.slot].r.currentOrigin,12);
 }
 c.owner=owner;c.gravity=g_gravity.value;c.selection=m->selectionSerial;
 c.graph=a->goalGraphReceipt;c.pathGraph=a->pathGraphReceipt;c.goal=a->goal.assignment;c.flags=a->nativeData.entity.nativeEntityFlags;
 c.look[0]=a->nativeData.orientation.lookPitch;c.look[1]=a->nativeData.orientation.lookYaw;
 memcpy(c.turn,a->nativeData.actor.zeroCells+3,sizeof(c.turn));
 memcpy(c.path,a->defaults.pathWords,sizeof(c.path));c.count=a->motion.route.turnCount;
 c.history.next=a->motion.route.turnNext;
 memcpy(c.history.direction,a->motion.route.turnDirections,sizeof(c.history.direction));
 if(!dying){
  c.overrideMode=a->defaults.allocation.cell0134;
  if(c.overrideMode){
   const C1AIRecord*p=cod1ActorImmediate+i;
   if(!ActorMapOverrideCurrent(l,r,p,c.overrideMode,q->now,pain))goto fail;
   c.immediate=*p;
  }
 }
 if(custom&&c.overrideMode==3){
  const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
  if(!t->enemyKnown||!t->enemy.epoch||!SentientLeaseForEntity(&t->enemy,&c.target)||
     !ActorLeaseValid(&c.target)||!c.target.serial||c.target.sentientIndex==l->sentientIndex)goto fail;
  memcpy(c.enemy,g_entities[c.target.entity.slot].r.currentOrigin,12);
 }
 if(combat){
  const cod1SentientRecord_t*from=cod1Sentients+l->sentientIndex;
  if(!from->enemy.epoch&&aiming&&ActorMapReleasedFacing(a,from,orientation,c.overrideMode)){
   c.releasedFacing=orientation;
  }else if(!from->enemy.epoch&&!aiming&&ActorMapReleasedGait(a,from,c.overrideMode)){
   c.releasedGait=1;
  }else{
   if(!from->enemyKnown||!ActorRefEqual(&a->combat.enemy,&from->enemy)||
      !SentientLeaseForEntity(&from->enemy,&c.target)||!c.target.serial){headingRefused="target";goto fail;}
   if(!c.overrideMode&&orientation==4&&from->defaults.team==2&&a->scriptedController.timer28!=211&&
      !ActorMapHeadingSight(l,a,&c.target,q->now,&c.sight)){headingRefused="sight";goto fail;}
   c.offset130=a->orientWord130;
   memcpy(c.enemy,g_entities[c.target.entity.slot].r.currentOrigin,12);
  }
 }
 ActorReserveTransfer(&c.fields,r,0);
 if(c.count<0||c.count>10||c.history.next>=10||C1APU(life,0x3c)!=l->entity.slot||
    C1APU(life,0x48)!=50||!ActorPredictionMask(life)||memcmp(e->r.currentOrigin,position,12)||
    !ActorContactCurrent(C1APU(life,0xf0),&c.fields.contacts.hit)||
    !ActorMapSupportInput(&c.fields,e,q->now,category,&released)||!ActorMapMovementCurrent(&c))goto fail;
 if(linked){
  if(released||!ActorLinkedBaseRead(&c,&linkPose))goto fail;
  position=linkPose.world+9;
 }
 if(dying&&category==8){
  stage=9;
  if(!ActorMapManualPosition(a,e)||!ActorMapLinkAndContact(owner,position,&stage))goto fail;
  return 1;
 }
 /* 55700 dispatches mode 4 to the path heading when there is no
  * current enemy and the Actor is still travelling. A standing Actor
  * instead requires 553E0, including its separate interest query. */
 if((!combat||c.releasedGait)&&!c.overrideMode&&orientation==4){
  float v[2];
  const cod1SentientRecord_t*from=cod1Sentients+l->sentientIndex;
  memcpy(v,life+0xc,sizeof(v));
  if(!from->enemyKnown)goto fail;
  interest=ActorMapInterestMode(C1PFShort(c.path,0x380),v[0],v[1]);
  if(interest<0)goto fail;
  if(from->enemy.epoch){
   /* An unseen opponent keeps 552C0's path heading (or the current
    * heading at rest) and excludes the no-enemy interest scan. */
   if(!ActorMapNoticeRead(l,a,q->now,&c.notice))goto fail;
   interest=0;
  }
 }
 stage=2;
 /* A traversal requests the goal-weight root interval even on the
  * first frame, while the old travel clip is still blending out.
  * A retained 7 after a goal change has neither a separation peer
  * nor a root request. It still turns and runs the normal solver. */
 if(!changedTravel&&(!MotionCollectRoots(r->nodes,tree,ActorMapMotionRoot,0,-1,0,traversal||custom,&active)||
    !C1ARI14_Interval(active.roots,active.leaves,active.nodes,active.count,traversal||custom,&t->root)))goto fail;
 if(!ActorMapMovementCurrent(&c))goto fail;
 stage=3;
 if(rootMotion){
  const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
  C1PredictionFacing f={0};
  float root[3],interestOrigin[3];
  memcpy(root,t->root.translation,12);
  f.base[0]=o->pitch;f.base[1]=o->yaw;f.base[2]=o->yawCopy;
  memcpy(f.alternate,a->orientAngles138,12);memcpy(f.look,c.look,8);
  f.body=linked?linkPose.yaw:e->r.currentAngles[YAW];f.disabled=c.turn[0];f.start=c.turn[1];
  f.duration=c.turn[2];f.now=q->now;f.from=position;f.enemy=c.enemy;
  if(arrivalReturn&&stopped&&!c.overrideMode&&orientation==5&&
     !ActorMapStopFacing(cod1Sentients[l->sentientIndex].defaults.cell0020,f.base,&plan.heading))goto fail;
  f.useAlternate=c.overrideMode!=0;
  if(c.releasedFacing&&c.overrideMode!=1){
   /* Resolve the point before the x87 calculation. The angle producer
    * runs after applying the root rotation, even with no point selected. */
   if(!ActorInterestPoint(&c,interestOrigin,&f.enemy)||!ActorMapMovementCurrent(&c))goto fail;
  }else if(c.overrideMode==2){
   if(!C1PathHeldHeading(&c.history,c.path,category,f.alternate))goto fail;
   f.enemy=NULL;
  }else if(c.sight.path){
   /* The target is still reserved. A hidden opponent selects 552C0
    * for the active base angles, not the script override block. */
   if(!C1PathHeldHeading(&c.history,c.path,category,f.base))goto fail;
   f.enemy=NULL;
  }else if(arrivalReturn&&!c.overrideMode){
   /* A retained mode 3 has no travel delta. Keep the existing angles
    * when neither the attention scan nor a visible target supplies one. */
   f.enemy=NULL;
   if(c.notice.target.serial){
    float v[2];
    int face=c.notice.face;
    memcpy(v,life+0xc,sizeof(v));
    if(face&&(v[0]||v[1])&&C1PFShort(c.path,0x380)>0)
     face=ActorMapMovingFacing(c.path,position,c.notice.enemy,q->now);
    if(face<0)goto fail;
    if(face){f.enemy=c.notice.enemy;c.offset130=c.notice.offset;}
   }else if(interest&&(!ActorInterestPoint(&c,interestOrigin,&f.enemy)||!ActorMapMovementCurrent(&c)))goto fail;
  }else if(dying||pain||traversal||c.overrideMode==1||((cover||atCover||custom)&&!c.overrideMode))f.enemy=NULL;
  else if(c.target.serial&&!ActorMapDirectFacing(q->now,c.path,a->observations.row[c.target.sentientIndex].word)&&
          (!ActorMapHiddenPoint(&c,a,q->now,interestOrigin,&f.enemy)||!ActorMapMovementCurrent(&c))){
   headingRefused="combat-node";goto fail;
  }
  if(!c.overrideMode)memcpy(&f.offset130,&c.offset130,4);
  if(!ActorPredictionCompute(&f,category,&t->root,t)||
     t->physics!=(category==3||category==7?1:category==5?3:category==6?4:2))goto fail;
  memcpy(plan.path,c.path,sizeof(plan.path));
  /* 530C0 retains the contact for categories 2..6, but only
   * category 7 invokes 50AF0. ActorPredictionCompute already picked
   * the heading and physics and dropped the unused category-7 root. */
  if(c.contact.serial&&!C1AS14CombatDelta(category,position,c.neighbour,root,
      C1APU(life,0x48),t->world,ActorMapSeparationDraw,&c))goto fail;
  plan.history=c.history;plan.heading=t->desired;
  plan.step=(float)sqrt((double)t->world[0]*t->world[0]+(double)t->world[1]*t->world[1]);
 }else if(stopped){
  /* Keep the route and heading ring intact. A stationary contact
   * supplies horizontal separation to the normal physics solver. */
  const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
  memcpy(plan.path,c.path,sizeof(plan.path));
  plan.history=c.history;
  if(c.contact.serial){
   if(!C1AS14Separate(position,c.neighbour,t->root.translation,C1APU(life,0x48),plan.delta,ActorMapSeparationDraw,&c))goto fail;
   plan.step=(float)sqrt((double)plan.delta[0]*plan.delta[0]+(double)plan.delta[1]*plan.delta[1]);
  }
  t->base[0]=o->pitch;t->base[1]=o->yaw;t->base[2]=plan.heading=o->yawCopy;
  if(!combat&&!c.overrideMode&&orientation==5){
   float goal=cod1Sentients[l->sentientIndex].defaults.cell0020;
   if(!ActorMapStopFacing(goal,t->base,&plan.heading))goto fail;
  }
  t->category=7;
 }else{
  const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
  if(!ActorMapPrepareTravel(&c,&plan,position,t->root.translation,C1APU(life,0xf0)))goto fail;
  C1PathStepFacing(&plan,o->pitch,o->yaw,o->yawCopy,t->base);t->category=1;
 }
 stage=4;
 if(!rootMotion){
  t->physics=1;t->desired=t->base[2];
  memcpy(t->alternate,a->orientAngles138,12);memcpy(t->world,plan.delta,12);
  if(plan.traverse){
   stage=11;
   if(!ActorMapPlanTraverse(a,plan.path,plan.traverse,&arrival))goto fail;
   t->base[0]=0;t->base[1]=t->base[2]=arrival.yaw;
   t->desired=c.overrideMode?t->alternate[2]:arrival.yaw;
  }else if(c.overrideMode==2){
   const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
   if(!C1PathMotionFacing(&plan,t->category,o->pitch,o->yaw,o->yawCopy,t->alternate,t->base,&t->desired)){headingRefused="path-motion";goto fail;}
  }else if((!combat||c.releasedGait)&&c.overrideMode){
   const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
   if(!ActorMapFixedHeading(c.overrideMode,o->pitch,o->yaw,o->yawCopy,t->alternate,t->base,&t->desired)){headingRefused="fixed";goto fail;}
  }else if(!c.releasedGait&&(moving||held||(combat&&changedTravel))&&!ActorMapTravelAngles(&c,&plan,a,q->now,position,life,t,&headingRefused))goto fail;
  if(!plan.traverse&&c.notice.target.serial){
   float offset,v[2];
   int face=c.notice.face;
   memcpy(&offset,&c.notice.offset,4);memcpy(v,life+0xc,sizeof(v));
   if(face&&(v[0]||v[1])&&C1PFShort(plan.path,0x380)>0)
    face=ActorMapMovingFacing(plan.path,position,c.notice.enemy,q->now);
   if(face<0||(face&&!ActorVisibleAngles(position,c.notice.enemy,offset,t->base))){headingRefused="notice-angle";goto fail;}
   t->desired=t->base[2];
   if(g_debugMove.integer>1)
    G_Printf("[map notice] owner=%u tick=%d target=%u team=%u action=%d path=%d sight=%.6f face=%d yaw=%.3f\n",
      l->entity.slot,q->now,c.notice.target.entity.slot,c.notice.team,c.notice.action,
       C1PFShort(c.path,0x380),c.notice.visibility,face,t->desired);
  }else if(!plan.traverse&&interest){
   const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
   t->base[0]=o->pitch;t->base[1]=o->yaw;t->base[2]=o->yawCopy;
   float origin[3];
   const float*point;
   if(!ActorInterestPoint(&c,origin,&point)){headingRefused="interest";goto fail;}
   if(!ActorMapMovementCurrent(&c)){headingRefused="movement";goto fail;}
   if(point&&!ActorVisibleAngles(position,point,0,t->base)){headingRefused="interest-angle";goto fail;}
   t->desired=t->base[2];
  }
  /* Body and look use the selected facing independently of the stride. */
  if(!isfinite(t->root.q2[0])||!isfinite(t->root.q2[1])){headingRefused="root";goto fail;}
  if(!C1ABT14_Apply(linked?linkPose.yaw:e->r.currentAngles[YAW],t->desired,c.turn[0],c.turn[1],c.turn[2],q->now,&t->body)){
   headingRefused="body";goto fail;
  }
  if(!C1AO14_Apply(c.look,c.overrideMode?t->alternate:t->base,1,&t->look)){headingRefused="look";goto fail;}
 }
 stage=5;
 if(linked){
  if(!ActorLinkedBasePublish(&c,&linkPose,t,&plan,!rootMotion&&!stopped,&stage))goto fail;
  return 1;
 }
 if(rootMotion||stopped)ok=ActorPredictionSolve(&s,life,position,c.flags,c.gravity,0,ActorMapMovementTrace,&c,ActorMapRecoveryNodes,&c);
 else{
  ok=ActorMapTravelSolve(&c,&s,life);
  if(ok){stage=10;ok=ActorMapWallTurn(&c,&s,plan.path,life,&planes);}
 }
 if(ok){
  hit=C1APU(s.move.physics,0xf0);
  ok=ActorMovementContacts(&s,&c.fields,c.world);
  if(ok&&(rootMotion||stopped)&&hit<2046)ok=ActorMapWallRemember(&c,&planes,hit);
 }
 if(released&&!ActorMapReplacementSupport(&c.fields,&s,c.world))ok=0;
 if(c.world)G_Cod1NavigationWorldEnd(c.world);
 if(!ok||!ActorContactCurrent(hit,&s.contacts.hit)||
    !ActorMapMovementCurrent(&c))goto fail;
 stage=6;
 if(!ActorMovementGround(&s,l->entity.slot,&ground)||!ActorMapWallCurrent(&c,&planes))goto fail;
 if(!hit&&(rootMotion||stopped)){
  /* The selected enemy was checked by ActorMapMovementCurrent. A
   * friendly player can also be the first horizontal plane of a stop
   * or a search against a different Actor. Keep both identities. */
  if(aiming&&c.target.kind==COD1_ACTOR_LEASE_PLAYER){
   if(!ActorRefEqual(&s.contacts.hit.ref,&c.target.entity)||
      !ActorMapEnemyPlane(a,hit,&s.contacts.hit))goto fail;
  }else if((aiming&&c.target.kind!=COD1_ACTOR_LEASE_ACTOR)||
     !ActorMapPlayerPlane(hit,&s.contacts.hit))goto fail;
  if(g_debugMove.integer>1)
   G_Printf("[map %s contact] owner=%u tick=%d target=%u ground=%u source=%d\n",
    dying?"death":pain?"pain":aiming&&c.target.kind==COD1_ACTOR_LEASE_PLAYER?"enemy":"player",
    l->entity.slot,q->now,hit,s.ground,m->currentSource);
 }
 stage=9;
 if(!rootMotion&&!stopped&&(!ActorMapWallFinish(&wall,&c,&s,plan.path,&planes)||
    !ActorMapMovementCurrent(&c)))goto fail;
 hit=C1APU(s.move.physics,0xf0);
 if(!ActorMapWallCurrent(&c,&planes)||!ActorContactCurrent(hit,&s.contacts.hit)||
    !ActorContactCurrent(s.ground,&s.contacts.ground))goto fail;
 if(g_debugMove.integer>1&&planes.count&&
    (planes.hit[0].plane.hit<2046||planes.hit[planes.count-1].plane.hit<2046))
  G_Printf("[map plane] owner=%u tick=%d first=%u last=%u solved=%u steps=%d tail=%d cursor=%d\n",
   l->entity.slot,q->now,planes.hit[0].plane.hit,planes.hit[planes.count-1].plane.hit,hit,
   planes.count,C1PFShort(plan.path,0x38a),C1PFShort(plan.path,0x384));
 if(plan.traverse){
  stage=12;
  if(!ActorMapTraverseUnchanged(a,plan.path,&arrival)||!ActorMapMovementCurrent(&c))goto fail;
 }
 if(arrivalReturn&&!ActorCustomArrivalMotion(a))goto fail;
 if(wall.planned&&!ActorMapReplanCurrent(&wall))goto fail;
 if(released&&!ActorMapFreedSupport(&c.fields,e,q->now))goto fail;
 if(wall.planned){
  cod1SentientRecord_t*ownerSentient=cod1Sentients+l->sentientIndex;
  if(wall.plan.result.startQueries){
   ownerSentient->nearestGraphReceipt=wall.plan.graphReceipt;
   ownerSentient->observation54=(unsigned)(wall.plan.path.nearestNode+1);
   ownerSentient->observation58=(unsigned char)wall.plan.path.nearestValid;
   ownerSentient->observation59=(unsigned char)wall.plan.path.nearestFallback;
  }
  a->defaults.cell0774=wall.plan.path.actor0774;
  a->pathGraphReceipt=C1PFShort(plan.path,0x380)>0?wall.plan.graphReceipt:0;
 }
 stage=7;
 ActorMovementWrite(r,&s,ground,m->nativeClass268);
 memcpy(a->defaults.pathWords,plan.path,sizeof(plan.path));
 if(plan.traverse){
  ActorMapCommitTraverse(a,&arrival);
  if(g_debugMove.integer)
   G_Printf("[map traverse] queued owner=%u tick=%d base=%d edge=%u/%u key=%d yaw=%.3f\n",
    l->entity.slot,q->now,a->turretMount.currentStack[0],arrival.edge.beginPhysical,
    arrival.edge.endPhysical,GscMapTraverseKey(arrival.edge.script.entry),arrival.yaw);
 }
 memcpy(a->motion.route.turnDirections,plan.history.direction,sizeof(plan.history.direction));
 a->motion.route.turnNext=plan.history.next;
 if(!rootMotion&&!stopped&&c.count<10)a->motion.route.turnCount=c.count+1;
 G_SetOrigin(e,a->nativeData.entity.origin);e->s.pos.trType=TR_INTERPOLATE;
 G_SetAngle(e,a->nativeData.entity.angles);e->s.apos.trType=TR_INTERPOLATE;
 if(s.changed&&(!G_Cod1GscMapActorGround(q,owner->borrowed)||!ActorMapPublishCurrent(owner)||
    !ActorLeaseValid(l)||memcmp(a->defaults.lifeWords,s.move.physics,C1AP_BYTES)||
    e->s.groundEntityNum!=ground||!ActorContactCurrent(s.ground,&s.contacts.ground)||
    !ActorContactCurrent(s.ground,&a->contacts.ground)||!ActorContactCurrent(hit,&a->contacts.hit)||
    !ActorMapWallCurrent(&c,&planes)))goto fail;
 if(s.changed&&g_debugMove.integer>1&&ground<ENTITYNUM_WORLD)
  G_Printf("[map support] owner=%u tick=%d ground=%d/%u class=%s actor=%llu\n",
    l->entity.slot,q->now,ground,s.contacts.ground.ref.generation,
    g_entities[ground].classname?g_entities[ground].classname:"-",s.contacts.ground.actorSerial);
 if(!ActorMapLinkAndContact(owner,s.move.physics,&stage))goto fail;
 if(g_debugMove.integer>1&&c.overrideMode==2&&c.immediate.tick==q->now)
  G_Printf("[map face motion] owner=%u tick=%d category=%d count=%d base=%.3f script=%.3f body=%.3f\n",
    l->entity.slot,q->now,t->category,C1PFShort(plan.path,0x380),t->base[2],t->alternate[2],e->r.currentAngles[1]);
 if(g_debugMove.integer>1&&(q->now%250==0||s.changed))
  G_Printf("[map step] owner=%u tick=%d count=%d length=%.2f stride=%.3f goal=%.2f yaw=%.2f at=%.3f %.3f %.3f\n",
    l->entity.slot,q->now,C1PFShort(plan.path,0x380),C1PFFloat(plan.path,0x3ac),plan.step,plan.heading,
    e->r.currentAngles[1],e->r.currentOrigin[0],e->r.currentOrigin[1],e->r.currentOrigin[2]);
 return 1;
fail:
 if(headingRefused){
  const unsigned j=c.target.sentientIndex;
  const uint32_t*row=c.target.serial&&j<COD1_SENTIENT_CAPACITY?a->observations.row[j].word:NULL;
  const cod1SentientRecord_t*from=cod1Sentients+l->sentientIndex;
  G_Printf("[map heading] owner=%u tick=%d guard=%s team=%u action=%d target=%u seen=%u fraction=%08x stamp=%u path=%d route=%d "
           "known=%d sentient=%u/%u/%u combat=%u/%u/%u top=%d current=%u moving=%d\n",
    l->entity.slot,q->now,headingRefused,cod1Sentients[l->sentientIndex].defaults.team,m->timer28,
    c.target.serial?(unsigned)c.target.entity.slot:2047u,row?row[0]&255u:0u,row?row[1]:0u,row?row[2]:0u,
    (int32_t)C1PFWord(c.path,0x3bc),C1PFShort(c.path,0x380),
    from->enemyKnown,from->enemy.slot,(unsigned)from->enemy.epoch,(unsigned)from->enemy.generation,
    a->combat.enemy.slot,(unsigned)a->combat.enemy.epoch,(unsigned)a->combat.enemy.generation,
    (int)a->turretMount.currentTop,(unsigned)a->turretMount.currentStack[1],moving);
  if(stage==4)G_Printf("[map facing] owner=%u tick=%d guard=%s category=%d combat=%d held=%d changed=%d "
     "interest=%d pathSight=%d history=%u yaw=%.3f goal=%.3f look=%.3f/%.3f base=%.3f/%.3f/%.3f turn=%u/%u/%u\n",
     l->entity.slot,q->now,headingRefused,t->category,combat,held,changedTravel,
     interest,c.sight.path,(unsigned)c.history.next,e->r.currentAngles[YAW],t->desired,c.look[0],c.look[1],
     t->base[0],t->base[1],t->base[2],c.turn[0],c.turn[1],c.turn[2]);
  if(stage==4&&row){
   float paths[3],velocity[2],visible;
   memcpy(paths,row+8,sizeof(paths));memcpy(velocity,life+0xc,sizeof(velocity));
   memcpy(&visible,row+1,sizeof(visible));
   G_Printf("[map facing sample] owner=%u tick=%d plan=%d/%d velocity=%.5f/%.5f "
     "origin=%.4f/%.4f/%.4f enemy=%.4f/%.4f/%.4f visible=%.5f age=%d saved=%08x/%08x/%08x/%08x "
     "point=%.4f/%.4f/%.4f info=%08x/%08x actor=%u/%llu target=%u/%llu graph=%llu\n",
     l->entity.slot,q->now,(int32_t)C1PFWord(plan.path,0x3bc),C1PFShort(plan.path,0x380),
     velocity[0],velocity[1],position[0],position[1],position[2],c.enemy[0],c.enemy[1],c.enemy[2],
     visible,(int32_t)((uint32_t)q->now-row[2]),row[3],row[4],row[5],row[6],
     paths[0],paths[1],paths[2],row[11],row[12],(unsigned)l->sentientIndex,(unsigned long long)l->serial,
     j,(unsigned long long)c.target.serial,(unsigned long long)c.graph);
  }
 }
 G_Printf("[map step] refused owner=%u tick=%d stage=%d lease=%d source=%d class=%d category=%d mode=%d orient=%d/%d peer=%u until=%d slot=%u ms=%u mask=%x life=%d same=%d ground=%d/%d hit=%u root=%.6f %.6f stride=%.4f length=%.3f\n",
  l->entity.slot,q->now,stage,!memcmp(l,&r->lease,sizeof(*l)),m->currentSource,m->nativeClass268,
  a->defaults.allocation.cell025c,a->nativeMode264,a->defaults.allocation.cell0120,a->defaults.allocation.cell0134,
  a->mapPath.contact.serial?(unsigned)a->mapPath.contact.entity.slot:2047u,a->mapPath.timeout,
  C1APU(life,0x3c),C1APU(life,0x48),ActorPredictionMask(life),
  !memcmp(e->r.currentOrigin,position,12),stage?ActorMapMovementCurrent(&c):0,
  C1APS(life,0x18),s.ground,hit,t->root.q2[0],t->root.q2[1],plan.step,C1PFFloat(c.path,0x3ac));
 if(!stage&&g_debugMove.integer){
  const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
  G_Printf("[map step] selection owner=%u tick=%d base=%d action=%d path=%d/%d/%d "
           "heading=%d combat=%d moving=%d held=%d search=%d aim=%d stop=%d "
           "driver=%u blocker=%u single=%d tail=%d cursor=%d count=%d total=%d lower=%d\n",
           l->entity.slot,q->now,(int)a->turretMount.currentStack[0],(int)m->timer28,
           a->mapPath.source,a->mapPath.category,a->mapPath.kind,searchHeading,combat,moving,
           held,searching,aiming,stopped,a->avoidance778.serial?(unsigned)a->avoidance778.owner.slot:2047u,
           a->avoidance77c.serial?(unsigned)a->avoidance77c.owner.slot:2047u,a->mapPath.singleWait,
           C1PFShort(p,0x38a),C1PFShort(p,0x384),C1PFShort(p,0x380),C1PFShort(p,0x382),C1PFShort(p,0x386));
 }
 return ActorMapMotionFailure(l,stage,error,cap);
}

/* A custom transition can carry the Actor beyond its small arrival
 * radius. Keep the actual range for notifications and remember the
 * first crossing only on the already selected 4/10/8 at its INIT node. */
static void ActorCustomGoalRange(cod1ActorRecord_t*a,uint64_t frame,int inRange){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!frame||m->currentSource!=GSC_MAP_CUSTOM||m->lastSelectionFrame!=frame||
    a->mapPath.frame!=frame||!a->mapPath.directInit||!a->mapPath.push.selection)return;
 if(inRange){
  a->mapPath.push.leftFrame=0;
 }else if(a->rawGoalCell078f==1&&a->turretMount.currentStack[0]==4&&
          a->turretMount.currentTop==2&&a->turretMount.currentStack[2]==COD1_CRITICAL_STATE&&
          m->criticalEnteredMs>=m->base_entered_ms&&m->timer28==500&&
          a->mapPath.category==4&&ActorCustomCurrent(a)){
  a->mapPath.push.leftFrame=frame;
 }
}

/* 4E2D0 on a completed movement frame. 078F tracks range even while
 * the actor is still turning. The notification is level-triggered, so
 * a waiter can join after arrival. There is no objective write here. */
extern int G_Cod1GscMapActorGoal(const C1MCRequest*,const C1MCPrepared*);
static int ActorMapDeliverGoal(C1MapPoseCall*p){
 const C1MCRequest*q=p->clock.q;
 const cod1ActorLease_t*l=&p->clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const gentity_t*e=g_entities+l->entity.slot;
 const unsigned char*path=(const unsigned char*)a->defaults.pathWords;
 const uint64_t assignment=a->goal.assignment;
 int before=a->rawGoalCell078f,inRange,notify;
 inRange=ActorMapGoalRange(path,e->r.currentOrigin,s->rawGoal.position,s->defaults.goalradius);
 if(inRange<0)return 0;
 notify=inRange;
 if(inRange&&!s->rawGoal.node0040&&!a->defaults.allocation.cell0134&&a->defaults.allocation.cell0120==5)
  notify=ActorMapGoalYaw(s->defaults.cell0020,e->r.currentAngles[YAW],s->defaults.goalangletolerance);
 if(notify<0)return 0;
 ActorCustomGoalRange(a,q->generation,inRange);
 a->rawGoalCell078f=(unsigned char)inRange;
 if(g_debugMove.integer>1&&before!=inRange)
  G_Printf("[map arrival] owner=%u tick=%d count=%d range=%d radius=%.3f yaw=%.2f want=%.2f notify=%d\n",
    l->entity.slot,q->now,C1PFShort(path,0x380),inRange,s->defaults.goalradius,
    e->r.currentAngles[YAW],s->defaults.cell0020,notify);
 return !notify||(G_Cod1GscMapActorGoal(q,p->borrowed)&&ActorMapPublishCurrent(p)&&
   ActorLeaseValid(l)&&a->goal.assignment==assignment&&a->rawGoalCell078f==inRange);
}
static int ActorMapGoalFrame(C1MapPoseCall*p){
 const C1MCRequest*q=p->clock.q;
 const cod1ActorLease_t*l=&p->clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const gentity_t*e=g_entities+l->entity.slot;
 const uint64_t assignment=a->goal.assignment;
 if(!ActorMapPublishCurrent(p)||!ActorLeaseValid(l)||a->mapPath.frame!=q->generation||
    !assignment||(a->mapPath.goal!=assignment&&!ActorMapHeldTravelGoal(a))||
    /* The existing contact follows the selected root through the
     * post-move range check. It cannot grant a new goal or movement. */
    (a->mapPath.contact.serial&&
     ((!a->alive||ActorMapPainCurrent(a)||ActorMapTraverseActive(a))?!ActorMapStepObstacles(l,a,q->now,0,0,0):
      (!ActorMapContactHeld(l,a)||
       (!ActorMapStopped(a)&&!(a->combat.active?(ActorMapRetainedStop(a)||ActorMapCombatRoot(a)):
                                                 ActorMapTravelStop(a,q->now))))))||
    !ActorMapRouteGoal(l,a)||(s->rawGoal.node0040&&!ActorCoverBinding(a))||
    ((s->rawGoal.node004c||s->followPending)&&!ActorFollowTarget(s))||
    memcmp(e->r.currentOrigin,a->nativeData.entity.origin,12))return 0;
 return ActorMapDeliverGoal(p);
}

/* A spawned Actor can be given a vector while already playing SCRIPTED
 * over its idle base. It can already be at the goal without ever having
 * selected a path. Admit only the live, unattached post-INIT position. */
static int ActorMapScriptedPositionOwner(const cod1ActorLease_t*l,int now,C1MapGoalOwner*out){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const C1NormalRecord*n=cod1NormalRecords[i];
 if(!a->alive||!a->spawnCompletion.operation||a->initialGoalAssignment||
    !a->positionAssignment||a->goal.assigned||a->mapPath.frame||a->mapPath.push.selection||
    a->combat.active||a->combat.receipt||a->turretMount.currentTop!=1||
    a->turretMount.currentStack[0]!=4||a->turretMount.currentStack[1]!=9||
    a->scriptedController.currentSource!=4||a->scriptedAux.link!=FRESH_LINK_UNATTACHED||
    a->critical.command_count||cod1MapTrees.projection[i].queued.selection||
    !n||n->parent.epoch||!n->value.clip||!n->value.firstUpdate||n->endOrdinal)return 0;
 if(n->updated!=now||a->positionAssignment!=a->goal.assignment||
    a->mapPath.push.heldNode||cod1Sentients[l->sentientIndex].rawGoal.node004c||
    !ActorMapRestartPosition(l,a)||ActorMapGoalCapture(l,out)!=1||
    out->record!=n||out->tree!=cod1FaceFrames[i].identity||
    !ActorMapLiveRecord(cod1GenericActors+i,&cod1ActorXAnim[i].tree,n))return -1;
 return 1;
}
static int ActorMapScriptedPositionFrame(C1MapPoseCall*p){
 const cod1ActorLease_t*l=&p->clock.owner.lease;
 const int now=p->clock.q->now;
 C1MapGoalOwner before,after;
 const int owned=ActorMapScriptedPositionOwner(l,now,&before);
 if(!owned)return 1;
 if(owned<0||!ActorMapPublishCurrent(p)||!ActorLeaseValid(l)||
    memcmp(g_entities[l->entity.slot].r.currentOrigin,cod1Actors[l->actorIndex].nativeData.entity.origin,12)||
    !ActorMapDeliverGoal(p))return 0;
 return ActorMapScriptedPositionOwner(l,now,&after)==1&&!memcmp(&before,&after,sizeof(before));
}
