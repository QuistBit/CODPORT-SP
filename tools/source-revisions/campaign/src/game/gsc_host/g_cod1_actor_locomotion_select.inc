#include "../cod1_gsc/gsc_map_ordinary_source.h"
static int ActorMapNewController(const cod1ActorRecord_t*,const cod1ActorLease_t*,uint64_t);
/* A locomotion request must originate in the graph decision made for
 * this actual closed frame. A stale input or an unassigned goal is invalid. */
static int ActorMapRouteGoal(const cod1ActorLease_t*,const cod1ActorRecord_t*);
static int ActorMapTravelStop(const cod1ActorRecord_t*,int);
static int ActorMapYieldState(const cod1ActorRecord_t*);
static int ActorMapRootPeerCurrent(const cod1ActorRecord_t*);
static int ActorMapOrdinaryStack(const cod1ActorRecord_t*);
static int ActorMapSelectedPath(const cod1ActorRecord_t*);
static int ActorMapPainStack(const cod1ActorRecord_t*);
/* A mounted MAIN belongs to one linked weapon module, actor allocation
 * and gun allocation. StopUseTurret releases the physical link before
 * the next Think replaces state 3. Its outgoing script still owns that
 * one selection and can finish a blend in the intervening interval. */
static int ActorMapTurretStack(const cod1ActorRecord_t*a){
 const cod1ActorTurretMount_t*t=&a->turretMount;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!a->alive||!t->initialized||!t->serial||t->serial!=a->serial||
    !cod1GenericMapOwner.program||cod1GenericMapOwner.program!=a->mapTurret.program||
    !GscMapTurretSource(a->mapTurret.source)||
    !a->mapTurret.gun.epoch||a->mapTurret.gun.epoch!=a->owner.epoch||
    a->mapTurret.gun.epoch!=cod1GenericMapOwner.epoch||!a->mapTurret.gun.generation||
    t->currentStack[0]!=3||a->critical.stack[0]!=3||
    t->pendingOwnerNotify||t->pendingStateNotify||t->pendingStand||
    a->pathPlanning||a->pathGraphReceipt||C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)||
    a->mapPath.kind)return 0;
 if(t->currentTop)return t->currentTop==1&&t->currentStack[1]==7&&
    !t->mounted&&!t->occupiedGun.epoch&&ActorMapPainStack(a);
 if(a->mapPath.source!=a->mapTurret.source||a->mapPath.category!=7)return 0;
 if(a->critical.top||a->critical.command_count){
  if(a->critical.top!=1||a->critical.stack[1]!=7||a->critical.command_count!=1||
     a->critical.commands[0].operation!=2||a->critical.commands[0].state!=7)return 0;
 }
 if(!t->mounted)return !t->occupiedGun.epoch&&m->selectionSerial&&m->currentSource==a->mapTurret.source;
 return ActorRefEqual(&t->occupiedGun,&a->mapTurret.gun)&&ActorRefEqual(&t->requestedGun,&t->occupiedGun);
}
/* The scripted goal can be a node, a moving leader or a position.
 * Preserve it across EXIT 3. A gun left earlier during a PAIN still
 * identifies the base which owns that goal. */
static int ActorMapGunnerDeath(const cod1ActorRecord_t*a){
 const cod1ActorTurretMount_t*t=&a->turretMount;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!ActorDeathLifetime(a)||a->combat.active||!a->goalGraphReceipt||!a->goal.assignment||
    (a->combat.receipt&&a->combat.receipt!=a->goalGraphReceipt)||
    a->pathGraphReceipt||a->pathPlanning||C1PFWord((const unsigned char*)a->defaults.pathWords,0x380)||
    !t->initialized||t->serial!=a->serial||!t->claimedNode40Known||t->claimedNode40||
    t->pendingOwnerNotify||t->pendingStateNotify||t->pendingStand||
    !GscMapTurretSource(a->mapTurret.source)||!a->mapTurret.program||
    a->mapTurret.program!=cod1GenericMapOwner.program||a->mapTurret.gun.epoch!=a->owner.epoch||
    a->mapTurret.gun.epoch!=cod1GenericMapOwner.epoch||!a->mapTurret.gun.generation)return 0;
 if(t->currentStack[0]==6)return !t->mounted&&!t->occupiedGun.epoch&&!t->requestedGun.epoch;
 if(t->currentStack[0]!=3||!m->selectionSerial||m->currentSource!=a->mapPath.source||
    !a->mapPath.frame||m->lastSelectionFrame!=a->mapPath.frame||a->mapPath.kind)return 0;
 if(m->currentSource==GSC_MAP_PAIN)return !t->mounted&&!t->occupiedGun.epoch;
 return m->currentSource==a->mapTurret.source&&a->mapPath.category==7&&
   (t->mounted?(ActorRefEqual(&t->occupiedGun,&a->mapTurret.gun)&&
     ActorRefEqual(&t->requestedGun,&t->occupiedGun)):!t->occupiedGun.epoch);
}
/* 52BE2 records a PUSH or replaces a pending interrupt. The first
 * Think consumes it on the next visit. Keep that one phase separate
 * from the running MAIN, whose source is a map node script. */
static int ActorMapTraverseOwned(const cod1ActorRecord_t*a){
 return a->mapTraverse.serial||
  (a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==11)||
  (a->critical.top==1&&a->critical.stack[1]==11);
}
static int ActorMapTraverseActive(const cod1ActorRecord_t*a){
 return a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==11;
}
/* 65100 installs no gravity. 65120 translates the mode at the start
 * of the visit, before the GSC thread can set the next mode. */
static int ActorMapTraverseCategory(unsigned mode){
 return mode==1?4:mode==2?6:mode==3?5:0;
}
static int ActorMapTraverseStack(const cod1ActorRecord_t*a){
 const cod1NegotiationPair_t*edge=&a->mapTraverse.edge;
 const cod1ActorStateCommand_t*command=a->critical.commands;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const int count=C1PFShort(p,0x380),lower=C1PFShort(p,0x386);
 const int base=a->turretMount.currentStack[0],top=a->turretMount.currentTop;
 const int key=GscMapTraverseKey(edge->script.entry);
 if(!a->alive||!a->serial||a->serial!=a->mapTraverse.serial||
    !a->mapTraverse.goal||a->mapTraverse.goal>a->goal.assignment||
    !a->mapTraverse.frame||a->mapTraverse.frame>a->mapPath.frame||
    !edge->sessionId||edge->sessionId!=cod1GenericMapOwner.id||
    !edge->receipt||edge->receipt!=a->goalGraphReceipt||!edge->script.cache||!key||
    edge->beginPhysical>=2048||edge->endPhysical>=2048||edge->beginPhysical==edge->endPhysical||
    a->pathPlanning||a->turretMount.mounted||a->defaults.allocation.cell0120!=1||
    a->critical.stack[0]!=base||a->critical.top!=1||a->critical.stack[1]!=11||
    (a->combat.active?((base!=1&&base!=2)||a->combat.receipt!=edge->receipt):base!=4))return 0;
 /* Only the just-completed thread can replan before POP. The new
  * path can legitimately contain a different edge or no edge. */
 if(a->mapTraverse.ending){
  return ActorMapTraverseActive(a)&&!a->critical.command_count&&
   a->mapTraverse.ending==a->scriptedController.selectionSerial&&
   a->scriptedController.currentSource==key&&a->mapPath.source==key&&
   a->scriptedController.lastSelectionFrame==a->mapPath.frame&&
   a->mapPath.kind==1&&a->mapPath.category>=4&&a->mapPath.category<=6;
 }
 if(count){
  if(count<2||count>32||lower<=0||lower>=count||a->pathGraphReceipt!=edge->receipt||
     C1PFWord(p,28*lower+24)!=edge->beginPhysical||
     C1PFWord(p,28*(lower-1)+24)!=edge->endPhysical)return 0;
 }else if(a->pathGraphReceipt||C1PFWord(p,0x380)||a->mapTraverse.goal==a->goal.assignment)return 0;
 if(ActorMapTraverseActive(a))
  return !a->critical.command_count&&(!a->turretMount.claimedNode40||
         (a->mapTraverse.replacedCritical&&ActorCoverBinding(a)))&&
         ActorMapTraverseCategory(a->defaults.allocation.cell024c)!=0;
 return a->mapPath.frame==a->mapTraverse.frame&&a->mapPath.goal==a->mapTraverse.goal&&
  a->mapPath.category==1&&!a->mapPath.kind&&a->mapPath.source>=1&&a->mapPath.source<=3&&
  (base!=1||ActorCoverBinding(a))&&a->critical.command_count==1&&command->state==11&&
  (top==0?command->operation==2:top==1&&a->turretMount.currentStack[1]==8&&command->operation==1);
}
static int ActorMapTraverseSource(const cod1ActorRecord_t*a){
 return !a->mapTraverse.ending&&ActorMapTraverseActive(a)&&ActorMapTraverseStack(a)&&
  a->mapPath.source==GscMapTraverseKey(a->mapTraverse.edge.script.entry)&&
  a->mapPath.frame>a->mapTraverse.frame&&a->mapPath.goal==a->goal.assignment&&
  a->mapPath.category>=4&&a->mapPath.category<=6&&a->mapPath.kind==1;
}
#include "g_cod1_actor_custom_select.inc"
static int ActorMapControllerStack(const cod1ActorRecord_t*a){
 if(a->scriptedController.currentSource==GSC_MAP_CUSTOM){
  if(!ActorCustomResumeOwner(a))return ActorCustomCurrent(a);
  /* The suspended cover node was released on PUSH. RESUME1 must
   * inspect the live opponent before claiming a new one. */
  if(a->turretMount.currentStack[0]==3||
     (a->turretMount.currentStack[0]==1&&!a->turretMount.claimedNode40))
   return ActorCustomReturned(a,a->scriptedController.lastSelectionFrame);
 }
 if(ActorMapTraverseOwned(a))return ActorMapTraverseStack(a);
 return a->turretMount.currentStack[0]==3?ActorMapTurretStack(a):ActorMapOrdinaryStack(a);
}
static int ActorMapHeldTravelGoal(const cod1ActorRecord_t*);
static int ActorMapControllerPath(const cod1ActorRecord_t*a){
 if(a->scriptedController.currentSource==GSC_MAP_CUSTOM&&!ActorCustomResumeOwner(a))return ActorCustomCurrent(a);
 if(ActorMapTraverseOwned(a))return ActorMapTraverseActive(a)?ActorMapTraverseSource(a):
  ActorMapTraverseStack(a)&&a->mapPath.goal==a->goal.assignment;
 return a->turretMount.currentStack[0]==3?
    ActorMapTurretStack(a)&&a->mapPath.goal==a->goal.assignment:ActorMapSelectedPath(a)||ActorMapHeldTravelGoal(a);
}
/* 593BE keeps the selected gait while state 8 is on the physical
 * stack. Expiry of +770 changes the NEXT 53500 decision. It does not
 * retire the old path or MAIN, even with a POP already queued. Between
 * the state visit and selection, the path has rolled one frame ahead. */
static int ActorMapCriticalStopOwner(const cod1ActorRecord_t*a){
 const uint64_t selected=a->scriptedController.lastSelectionFrame;
 return a->alive&&a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
   a->scriptedController.selectionSerial&&selected&&a->mapPath.frame>=selected&&
   a->mapPath.frame-selected<=1&&a->scriptedController.currentSource==a->mapPath.source&&
   a->mapPath.category==7&&!a->mapPath.kind&&(a->mapPath.source==1||a->mapPath.source==3);
}
/* 4E187 can release the contact that selected WALK on either side
 * of a critical transition. 593BE retains the existing animation
 * for that visit whether +6F4 still contains points or is empty. */
static int ActorMapStopGait(const cod1ActorRecord_t*a){
 return a->mapPath.source==1||(a->mapPath.source==3&&
    (a->mapPath.contact.serial||(a->scriptedController.currentSource==3&&
     a->scriptedController.selectionSerial&&a->scriptedController.lastSelectionFrame==a->mapPath.frame)||
     ActorMapCriticalStopOwner(a)));
}
static int ActorMapStopShape(const cod1ActorRecord_t*a){
 return !a->pathGraphReceipt&&a->goalGraphReceipt&&a->mapPath.frame&&
   a->mapPath.category==7&&!a->mapPath.kind&&
    ActorMapStopGait(a)&&
   a->mapPath.goal&&a->mapPath.goal<=a->goal.assignment&&
   !C1PFWord((const unsigned char*)a->defaults.pathWords,0x380);
}
/* An animation transition may push state 8 while walking or running.
 * During the overlay 593BE keeps the selected source and the actual
 * route. Do not treat a moving actor as having reached its goal. */
static int ActorMapChangedTravelGoal(const cod1ActorRecord_t*);
static int ActorMapCriticalRoute(const cod1ActorRecord_t*a){
 if(!a->pathGraphReceipt&&ActorMapChangedTravelGoal(a))return 1;
 if(ActorMapStopShape(a))return 1;
 /* The stop MAIN can push state 8 while yielding. The route and its
  * current wait still own the next frame, including EXIT from 8. */
 if(a->mapPath.source==1||a->mapPath.category==7)return !a->pathPlanning&&
    (a->defaults.allocation.cell0120==2||a->defaults.allocation.cell0120==4)&&
    ActorMapTravelStop(a,level.time);
 return a->alive&&!a->combat.active&&!a->pathPlanning&&a->mapPath.frame&&
   (a->mapPath.source==2||a->mapPath.source==3)&&
   a->mapPath.category==1&&!a->mapPath.kind&&
   (a->defaults.allocation.cell0120==2||a->defaults.allocation.cell0120==4)&&
   a->mapPath.goal&&a->mapPath.goal==a->goal.assignment&&
   a->pathGraphReceipt&&a->pathGraphReceipt==a->goalGraphReceipt&&
   C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)>0;
}
static int ActorMapStopped(const cod1ActorRecord_t*a){
 return ActorMapStopShape(a)&&a->mapPath.goal==a->goal.assignment;
}
/* A successful interrupt can publish a path during MAIN. The current
 * animation remains in state 2 until the queued replacement is consumed. */
static int ActorMapCoverClaimQueued(const cod1ActorRecord_t*a){
 return a->combat.active&&a->combat.receipt==a->goalGraphReceipt&&ActorCoverBinding(a)&&
    !a->turretMount.currentTop&&a->turretMount.currentStack[0]==2&&
    !a->critical.top&&a->critical.stack[0]==1&&a->critical.command_count==1&&
    a->critical.commands[0].operation==1&&a->critical.commands[0].state==1;
}
/* An interrupt can claim cover and queue SET 1 before the outgoing
 * combat MAIN enters a critical animation. ActorMapNodeRoute retires
 * both counts and the path receipt when the actor is already on the
 * node. ENTER 1 must verify that claim and choose arrival in this case.
 * The outgoing combat MAIN keeps its selected root until POP. Both
 * open combat actions can yield to a critical stance transition or
 * take damage before the next visit. PUSH 7 suspends and releases the
 * claim, whereas PUSH 8 retains it. Only their queued proofs coincide. */
static int ActorMapCoverOverlay(const cod1ActorRecord_t*a,int overlay){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const int heading=a->defaults.allocation.cell0120;
 int count,total;
 if((overlay!=7&&overlay!=COD1_CRITICAL_STATE)||a->critical.stack[0]!=1||
    a->mapPath.source!=GSC_MAP_COMBAT)return 0;
 count=C1PFShort(p,0x380);total=C1PFShort(p,0x382);
 if(!a->alive||!a->combat.active||a->turretMount.mounted||a->motion.active||
    !a->serial||m->actorSerial!=a->serial||
    !m->entered||m->invalid||m->force250||m->painHeldNode||!m->selectionSerial||
    !m->lastSelectionFrame||m->currentSource!=GSC_MAP_COMBAT||m->nativeClass268||
    a->mapPath.category!=4||a->mapPath.kind||
    a->defaults.allocation.cell025c!=4||
    !a->mapPath.goal||a->mapPath.goal!=a->goal.assignment||a->pathPlanning||
    !a->goalGraphReceipt||a->combat.receipt!=a->goalGraphReceipt||
    (count?(count<0||count>total||total>32||a->pathGraphReceipt!=a->goalGraphReceipt):
           (total||a->pathGraphReceipt||a->defaults.cell0774))||
    !GscMapCoverSource(a->combat.coverRoot)||!ActorCoverBinding(a))return 0;
 if(!a->turretMount.currentTop)
  return a->turretMount.currentStack[0]==2&&(m->timer28==200||m->timer28==202)&&heading==3&&
    m->lastSelectionFrame==a->mapPath.frame&&
    a->critical.top==1&&a->critical.stack[1]==overlay&&
    a->critical.command_count==2&&a->critical.commands[0].operation==1&&
    a->critical.commands[0].state==1&&a->critical.commands[1].operation==2&&
    a->critical.commands[1].state==overlay;
 /* The regular stack validator still checks pending POP or REPLACE 8.
  * Between the critical visit and SELECT, the path is one frame ahead. */
 return overlay==COD1_CRITICAL_STATE&&a->turretMount.currentTop==1&&
    a->turretMount.currentStack[0]==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
    ((count&&m->timer28==100&&heading==3)||(m->timer28==101&&heading==1))&&
    a->mapPath.frame>=m->lastSelectionFrame&&a->mapPath.frame-m->lastSelectionFrame<=1;
}
static int ActorMapCoverCritical(const cod1ActorRecord_t*a){
 return ActorMapCoverOverlay(a,COD1_CRITICAL_STATE);
}
static int ActorMapCoverQueued(const cod1ActorRecord_t*a){
 return ActorMapCoverClaimQueued(a)||(!a->turretMount.currentTop&&ActorMapCoverCritical(a));
}
static int ActorMapCoverExitQueued(const cod1ActorRecord_t*a){
 return a->combat.active&&a->combat.receipt==a->goalGraphReceipt&&ActorCoverBinding(a)&&
    !a->turretMount.currentTop&&a->turretMount.currentStack[0]==1&&
    !a->critical.top&&a->critical.stack[0]==2&&a->critical.command_count==1&&
    a->critical.commands[0].operation==1&&a->critical.commands[0].state==2;
}
static int ActorMapCoverTravel(const cod1ActorRecord_t*a){
 return a->combat.active&&a->turretMount.currentStack[0]==1&&
   a->scriptedController.timer28==100&&ActorCoverBinding(a);
}
static int ActorMapCombatTravel(const cod1ActorRecord_t*a){
 return a->combat.active&&(a->turretMount.currentStack[0]==2?
   (a->scriptedController.timer28==215||a->scriptedController.timer28==211):
   ActorMapCoverTravel(a));
}
/* 572C0 changes the animation category without retiring a retained
 * path. A contact may select walk in category 7. A reciprocal
 * release can precede this actor's next visit, so a walk that already
 * owns the selected frame stays valid until its next decision. */
static int ActorMapRetainedStop(const cod1ActorRecord_t*a){
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const int count=C1PFShort(p,0x380),tail=C1PFShort(p,0x38a);
 const int now=level.time;
 if(!a->combat.active||now<0||(unsigned)tail>2047u||tail==2046)return 0;
 if(a->mapPath.timeout<0||a->mapPath.timeout-now>500)return 0;
 /* A failed 214/215 bend can select STOP with the one-second
  * +774 retry alone. It does not own a half-second pair. */
 const int pair=ActorMapYieldState(a);
 const int held=a->mapPath.timeout>0&&(a->mapPath.timeout>=now||
    ((pair>0||a->mapPath.singleWait==1)&&ActorMapCriticalStopOwner(a)));
 if(pair<0||(pair&&(a->mapPath.singleWait||!held||
    (tail!=2047&&(pair==2?!tail:tail!=(int)a->avoidance77c.owner.slot)))))return 0;
 return a->combat.receipt==a->goalGraphReceipt&&
    a->pathGraphReceipt&&a->pathGraphReceipt==a->goalGraphReceipt&&
    a->mapPath.frame&&a->mapPath.goal&&a->mapPath.goal==a->goal.assignment&&
    a->mapPath.category==7&&!a->mapPath.kind&&
    ActorMapStopGait(a)&&
    count>0&&count<=C1PFShort(p,0x382)&&C1PFShort(p,0x382)<=32&&
    (tail==2047||held||
   (!pair&&!a->mapPath.singleWait&&
    (a->mapPath.contact.serial||(a->defaults.cell0774>now&&a->defaults.cell0774-now<=1000)||
     /* Like the travel stop, the critical MAIN still owns this pose
      * when the wall retry expires. Do not schedule another delay. */
     (a->defaults.cell0774>0&&a->defaults.cell0774<=now&&ActorMapCriticalStopOwner(a)))));
}
/* 5B227 selects the ordinary stop source while action 215 and
 * orientation mode 4 still belong to combat. */
static int ActorMapCombatStopped(const cod1ActorRecord_t*a){
 return ActorMapCombatTravel(a)&&
   a->defaults.allocation.cell0120==4&&(ActorMapStopShape(a)||ActorMapRetainedStop(a));
}
/* Running setgoalnode retires the path on a changed position. The
 * selected MAIN still owns the old goal until the next path decision.
 * This is not a selected route for the replacement goal. */
static int ActorMapGoalReplaced(const cod1ActorRecord_t*a){
 return a->alive&&!a->pathPlanning&&a->goal.changed&&
  (a->goal.assigned||a->positionAssignment==a->goal.assignment)&&
   a->goalGraphReceipt&&a->mapPath.frame&&a->mapPath.goal&&
   a->mapPath.goal<a->goal.assignment&&!a->pathGraphReceipt&&
   !C1PFWord((const unsigned char*)a->defaults.pathWords,0x380);
}
/* A new target can retire the route without changing the owner of the
 * running MAIN. The staged frame may precede the category write. */
static int ActorMapChangedTravelOwner(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(a->turretMount.mounted||
    !a->serial||m->actorSerial!=a->serial||!m->entered||m->invalid||m->force250||!m->selectionSerial||
    !m->lastSelectionFrame||a->mapPath.frame<m->lastSelectionFrame||
    a->mapPath.frame-m->lastSelectionFrame>1||m->currentSource!=a->mapPath.source||
    (a->mapPath.source!=2&&a->mapPath.source!=3)||a->mapPath.kind||
    m->nativeClass268||a->nativeMode264||
    (a->defaults.allocation.cell0120!=2&&a->defaults.allocation.cell0120!=4)||
    a->mapPath.contact.serial||a->mapPath.singleWait||
    a->goal.changed!=1||!ActorMapGoalReplaced(a)||
    (a->goal.assignment-a->mapPath.goal!=1&&
     (!a->goal.assigned||a->goal.assignment!=a->mapPath.replacement)))return 0;
 if(a->mapPath.timeout){
  const int tail=C1PFShort((const unsigned char*)a->defaults.pathWords,0x38a);
  /* Clearing the path counts leaves +6FE intact. An expired wait can
   * outlive the peer even during open combat travel. It carries no
   * contact, reciprocal yield, retry or route into the new assignment. */
  const int position=!a->combat.active&&!a->goal.assigned;
  const int base=a->turretMount.currentStack[0];
  const int retiredPeer=tail>0&&tail<2046&&a->mapPath.replacement==a->goal.assignment;
  /* The last detour may already have cleared +6FE when a node
   * changes during an overlay transition. Keep the old selection
   * through the actual POP or the new PUSH on the running base. */
  const int cleared=tail==2047&&a->mapPath.replacement==a->goal.assignment&&
     a->mapPath.goal+1==a->goal.assignment;
  const int pop=!a->critical.top&&a->critical.command_count==1&&
     a->critical.commands[0].operation==3&&!a->critical.commands[0].state;
  const int leaving=cleared&&a->mapPath.category==1&&a->turretMount.currentTop==1&&pop;
  /* Only ENTER this visit can turn the outgoing RUN into a held
   * STOP. Its clock must postdate the expired wait. Later visits
   * require the actual 8 and the retired category until POP. */
  const int entering=cleared&&m->currentSource==2&&a->defaults.allocation.cell0120==4&&
     (!a->turretMount.currentTop?
       (a->mapPath.category==1&&a->critical.top==1&&a->critical.stack[1]==COD1_CRITICAL_STATE&&
        a->critical.command_count==1&&a->critical.commands[0].operation==2&&
        a->critical.commands[0].state==COD1_CRITICAL_STATE):
       (a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
        m->criticalEnteredMs>a->mapPath.timeout&&m->criticalEnteredMs<=level.time&&
        (a->mapPath.category==7||m->criticalEnteredMs==level.time)&&
        (pop||(a->critical.top==1&&a->critical.stack[1]==COD1_CRITICAL_STATE&&!a->critical.command_count))));
  /* At an ordinary node arrival a detour may retain +6FE after
   * +770 expired. A recorded node write invalidates the path, not
   * the active state-8 gait. Never consult or reacquire that slot. */
  const int travel=!a->combat.active&&base==4&&m->timer28==500&&
     a->goal.assigned==1&&!a->positionAssignment&&!a->turretMount.claimedNode40&&
     !a->combat.receipt&&!a->combat.coverRoot&&!a->defaults.cell0774&&
     (leaving||entering||(retiredPeer&&a->turretMount.currentTop==1&&a->defaults.allocation.cell0120==2))&&
     (a->mapPath.category!=1||(m->lastCategory258==1&&!m->requestedCategory260));
  const int node=a->combat.active&&a->goal.assigned==1&&!a->positionAssignment&&
     /* A RUN may already have queued PUSH 8 on the same visit that
      * released the peer. Keep only a cleared, expired delay for this
      * one node change. Motion still requires the physical overlay. */
     (a->turretMount.currentTop==1||(!a->turretMount.currentTop&&base==2&&
       m->timer28==211&&entering))&&!a->defaults.cell0774&&
     ((base==1&&m->timer28==100&&tail==2047)||
      /* Both open travel actions can retire a detour on a node write.
       * The old peer is only a trace of that route. It carries no wait. */
      (base==2&&!a->turretMount.claimedNode40&&!a->combat.coverRoot&&
       ((m->timer28==211&&tail==2047)||
        ((m->timer28==211||m->timer28==215)&&retiredPeer))));
  if((!position&&!node&&!travel)||a->mapPath.timeout<0||a->mapPath.timeout>=level.time||
     ActorMapYieldState(a)||(unsigned)tail>2047u||tail==2046||
     /* A new point may arrive between a completed detour and the
      * physical POP. The outgoing gait is observable only through
      * ActorMapPendingPositionPop. Never reacquire the old peer. */
     (tail!=2047&&a->mapPath.category==1&&a->critical.command_count&&
      (!position||!tail||a->defaults.cell0774||a->defaults.allocation.cell0120!=2||
       a->critical.top||a->critical.command_count!=1||a->critical.commands[0].operation!=3||
       a->critical.commands[0].state)))return 0;
 }
 if(a->mapPath.category==1){
  if(a->defaults.allocation.cell025c!=1||a->mapPath.frame!=m->lastSelectionFrame)return 0;
 }else if(a->mapPath.category!=7||a->turretMount.currentTop!=1||
    (a->defaults.allocation.cell025c!=7&&
     (a->defaults.allocation.cell025c!=1||a->mapPath.frame==m->lastSelectionFrame)))return 0;
 return 1;
}
/* 739A0 has retired both path counts, while 593BE still owns the
 * selected travel animation above state 4. Keep its outgoing assignment
 * through the physical POP. This never grants a route to the new node. */
static int ActorMapChangedTravelShape(const cod1ActorRecord_t*a){
 return !a->combat.active&&a->turretMount.currentStack[0]==4&&
   a->critical.stack[0]==4&&!a->turretMount.claimedNode40&&ActorMapChangedTravelOwner(a);
}
static int ActorMapChangedTravelSelection(const cod1ActorRecord_t*a){
 return a->goal.assigned==1&&!a->positionAssignment&&ActorMapChangedTravelShape(a);
}
/* 739A0 and 73810 clear +6F4 on a changed node or position. The outgoing travel MAIN
 * survives until 4DC40 consumes POP. Cover still owns the claim at
 * +40, while open travel must have neither a claim nor a cover root. */
static int ActorMapChangedCombatTravelOwner(const cod1ActorRecord_t*a){
 const int base=a->turretMount.currentStack[0];
 if(!a->combat.active||a->turretMount.currentTop!=1||(base!=1&&base!=2)||
    a->turretMount.currentStack[1]!=COD1_CRITICAL_STATE||
    a->critical.stack[0]!=base||
    (a->goal.assigned?(a->goal.assigned!=1||a->positionAssignment):
     (base!=2||!a->positionAssignment||a->positionAssignment!=a->goal.assignment))||
    a->combat.receipt!=a->goalGraphReceipt||a->defaults.allocation.cell0120!=4||
    !ActorMapCombatTravel(a)||!ActorMapChangedTravelOwner(a)||ActorMapYieldState(a))return 0;
 if(base==1?!GscMapCoverSource(a->combat.coverRoot):
            (a->turretMount.claimedNode40||a->combat.coverRoot))return 0;
 return 1;
}
static int ActorMapChangedCombatTravelGoal(const cod1ActorRecord_t*a){
 if(!ActorMapChangedCombatTravelOwner(a))return 0;
 if(a->critical.top==1)
  return a->critical.stack[1]==COD1_CRITICAL_STATE&&!a->critical.command_count;
 return !a->critical.top&&a->critical.command_count==1&&
    a->critical.commands[0].operation==3&&!a->critical.commands[0].state;
}
static int ActorMapChangedTravelGoal(const cod1ActorRecord_t*a){
 if(a->combat.active)return ActorMapChangedCombatTravelGoal(a);
 if(!ActorMapChangedTravelSelection(a)){
  const cod1ActorScriptedController_t*m=&a->scriptedController;
  /* A RUN may already have queued Enter when a position
   * replaces the goal. Admit dispatch with a clear path and no yield.
   * Only the physical 8 can retain the gait. A queued Leave on the
   * original gait still belongs to ActorMapPendingPositionPop. */
  if(a->goal.assigned||!a->positionAssignment||a->positionAssignment!=a->goal.assignment||
     a->combat.receipt||a->combat.coverRoot||m->timer28!=500||!ActorMapChangedTravelShape(a)||
     (a->mapPath.category==1&&(m->lastCategory258!=1||m->requestedCategory260)))return 0;
  if(!a->turretMount.currentTop){
   if(m->selectionSerial==UINT64_MAX||m->selectionSerial!=(a->positionRunSelection?a->positionRunSelection:1)||
      m->currentSource!=2||a->defaults.allocation.cell0120!=2||
      a->mapPath.timeout||a->defaults.cell0774||ActorMapYieldState(a)||
      C1PFShort((const unsigned char*)a->defaults.pathWords,0x38a)!=2047)return 0;
  }else if(a->mapPath.category==1&&a->critical.command_count)return 0;
 }
 if(!a->turretMount.currentTop)
  return a->critical.top==1&&a->critical.stack[1]==COD1_CRITICAL_STATE&&
     a->critical.command_count==1&&a->critical.commands[0].operation==2&&
     a->critical.commands[0].state==COD1_CRITICAL_STATE;
 if(a->turretMount.currentTop!=1||a->turretMount.currentStack[1]!=COD1_CRITICAL_STATE)return 0;
 if(a->critical.top==1)
  return a->critical.stack[1]==COD1_CRITICAL_STATE&&!a->critical.command_count;
 return !a->critical.top&&a->critical.command_count==1&&
    a->critical.commands[0].operation==3&&!a->critical.commands[0].state;
}
/* The pending PUSH is a dispatch owner only. Motion requires the
 * actual critical stack after 4DC40 has accepted the command. */
static int ActorMapHeldTravelGoal(const cod1ActorRecord_t*a){
 return a->mapPath.category==7&&a->turretMount.currentTop==1&&ActorMapChangedTravelGoal(a);
}
/* 593BE retains the existing animation MAIN. Before 570D0 it
 * requests 7 for the cleared path, then 571FD publishes that choice.
 * The ordinary goal decision still belongs to the resumed base. */
static void ActorMapStageCritical(cod1ActorRecord_t*a,uint64_t frame){
 if(ActorMapChangedTravelGoal(a))a->mapPath.category=7;
 else a->mapPath.goal=a->goal.assignment;
 a->mapPath.frame=frame;
}
static int ActorMapCombatStationary(const cod1ActorRecord_t*a){
 return a->combat.active&&a->mapPath.frame&&a->mapPath.goal&&a->mapPath.goal<=a->goal.assignment&&
   a->mapPath.source==GSC_MAP_COMBAT&&a->mapPath.category==4&&!a->mapPath.kind&&
   a->defaults.allocation.cell0120==3&&
   ((!a->pathGraphReceipt&&!C1PFWord((const unsigned char*)a->defaults.pathWords,0x380))||
    ((ActorMapCoverQueued(a)||ActorMapCoverOverlay(a,7))&&a->pathGraphReceipt==a->goalGraphReceipt&&
     C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)>0));
}
static int ActorMapCombatGaitSelection(const cod1ActorRecord_t*a){
 return ActorMapCombatTravel(a)&&a->mapPath.frame&&a->mapPath.goal&&
   a->mapPath.source>=1&&a->mapPath.source<=3&&a->mapPath.category==1&&
   !a->mapPath.kind&&a->defaults.allocation.cell0120==4;
}
static int ActorMapCombatMoving(const cod1ActorRecord_t*a){
 return ActorMapCombatGaitSelection(a)&&a->mapPath.goal==a->goal.assignment&&
   a->pathGraphReceipt&&a->pathGraphReceipt==a->goalGraphReceipt&&
   C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)>0;
}
static int ActorMapSearchStop(const cod1ActorRecord_t*a){
 const int action=a->scriptedController.timer28;
 return a->mapPath.source==GSC_MAP_REACQUIRE&&a->mapPath.category==7&&!a->mapPath.kind&&
    (action==200||action==202)&&
    (a->defaults.allocation.cell0120==3||a->defaults.allocation.cell0120==4)&&
    !a->pathGraphReceipt&&!C1PFWord((const unsigned char*)a->defaults.pathWords,0x380);
}
/* A setgoalnode during state 8 can clear the sidestep path between
 * the traversal return and the next Think. Keep its search MAIN only
 * while the physical overlay owns it. 593BE rolls the frame and binds
 * the new order, but no waypoint or claim survives the node write. */
static int ActorMapRetainedSidestep(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 if(!a->alive||!a->serial||m->actorSerial!=a->serial||!m->selectionSerial||
    m->currentSource!=GSC_MAP_REACQUIRE||m->nativeClass268||m->lastCategory258!=2||
    m->requestedCategory260||a->defaults.allocation.cell025c!=2||
    !m->lastSelectionFrame||(a->mapPath.frame!=m->lastSelectionFrame&&
      (a->mapPath.goal!=a->goal.assignment||a->mapPath.frame-1!=m->lastSelectionFrame))||
    a->goal.assigned!=1||a->goal.changed!=1||a->positionAssignment||
    a->mapPath.replacement!=a->goal.assignment||!a->goalGraphReceipt||
    a->combat.receipt!=a->goalGraphReceipt||a->pathPlanning||a->pathGraphReceipt||
    C1PFWord(p,0x380)||C1PFShort(p,0x38a)!=2047||a->combat.coverRoot||
    a->turretMount.claimedNode40||a->mapPath.contact.serial||a->mapPath.singleWait||
    a->defaults.cell0774||ActorMapYieldState(a)||a->mapPath.timeout<0||
    (a->mapPath.timeout&&a->mapPath.timeout>=level.time))return 0;
 return a->turretMount.currentStack[0]==2&&a->critical.stack[0]==2&&
   a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
   (a->critical.top==1?(a->critical.stack[1]==COD1_CRITICAL_STATE&&!a->critical.command_count):
    !a->critical.top&&a->critical.command_count==1&&
    a->critical.commands[0].operation==3&&!a->critical.commands[0].state);
}
/* A successful sidestep retains the search animation for the tick
 * that created the route. The next visit can move or resume firing. */
static int ActorMapCombatSearching(const cod1ActorRecord_t*a){
 const int action=a->scriptedController.timer28;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 if(!a->combat.active||!a->mapPath.frame||!a->mapPath.goal||a->mapPath.kind)return 0;
 /* 73810 and 739A0 may both run between two Think visits. Clearing
  * +6F4 retires the route, not a pending or active transition over
  * the ongoing search. Only the next decision may select this goal
  * (ActorMapSelectedPath still requires the exact assignment). */
 if(a->mapPath.goal!=a->goal.assignment&&
    (a->mapPath.source!=GSC_MAP_REACQUIRE||a->mapPath.category!=2||
     a->turretMount.currentStack[0]!=2||a->turretMount.claimedNode40||
     a->combat.receipt!=a->goalGraphReceipt||!ActorMapGoalReplaced(a)))return 0;
 /* 572C0 retains the requested search MAIN at rest. With a contact
  * and nonzero speed it selects WALK without advancing a path. */
 if(a->mapPath.source==3)return action==202&&ActorMapStopShape(a)&&
   (a->defaults.allocation.cell0120==3||a->defaults.allocation.cell0120==4);
 if(a->mapPath.source!=GSC_MAP_REACQUIRE)return 0;
 if(a->mapPath.category==7)return ActorMapSearchStop(a);
 if(a->mapPath.category!=2)return 0;
 if(action==211){
  if(a->defaults.allocation.cell0120==4){
   /* 5A520 retains mode 4 on the frame that acquired a point.
    * 5AE40, including its empty-route branch, runs next time. */
   return a->turretMount.currentStack[0]==2&&!a->combat.coverRoot&&ActorCoverBinding(a)&&
     a->combat.receipt==a->goalGraphReceipt&&
     (C1PFShort(p,0x380)>0?a->pathGraphReceipt==a->goalGraphReceipt:
                            !a->pathGraphReceipt&&!C1PFWord(p,0x380));
  }
  return a->defaults.allocation.cell0120==3&&
    (a->pathGraphReceipt?(a->pathGraphReceipt==a->goalGraphReceipt&&C1PFShort(p,0x380)>0):
                          ActorMapRetainedSidestep(a));
 }
 if(action==207||action==209)return a->defaults.allocation.cell0120==4&&a->pathGraphReceipt&&
   a->pathGraphReceipt==a->goalGraphReceipt&&C1PFShort(p,0x380)>0;
 if(a->defaults.allocation.cell0120!=4)return 0;
 /* 5A670/5A520 may only test sight or reach. In that case the
  * preceding order still owns the path at the next MAIN. Search
  * uses root motion and does not advance its waypoint cursor. */
 if(action>=203&&action<=206&&C1PFShort(p,0x380)>0)
  return a->turretMount.currentStack[0]==2&&!a->turretMount.claimedNode40&&
    a->pathGraphReceipt&&a->pathGraphReceipt==a->goalGraphReceipt&&
    a->combat.receipt==a->goalGraphReceipt&&C1PFData(p,a->nativeData.entity.origin);
 return ((action>=203&&action<=206)||action==208||action==210)&&
   !a->pathGraphReceipt&&!C1PFWord(p,0x380);
}
static int ActorMapCoverOwner(const cod1ActorRecord_t*a){
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const int source=GscMapCoverSource(a->combat.coverRoot);
 return source&&a->combat.active&&a->turretMount.currentStack[0]==1&&
   a->scriptedController.timer28==101&&ActorCoverBinding(a)&&
   a->mapPath.frame&&a->mapPath.goal&&
   a->mapPath.source==source&&a->mapPath.kind==1&&
   a->mapPath.category>=2&&a->mapPath.category<=7&&a->defaults.allocation.cell0120==1&&
   (C1PFShort(p,0x380)>0?a->pathGraphReceipt==a->goalGraphReceipt:
    (!C1PFShort(p,0x380)&&!a->pathGraphReceipt));
}
static int ActorMapCoverFiring(const cod1ActorRecord_t*a){
 return a->mapPath.goal==a->goal.assignment&&ActorMapCoverOwner(a);
}
static int ActorMapCombatShape(const cod1ActorRecord_t*a){
 return ActorMapCombatStationary(a)||ActorMapCombatMoving(a)||ActorMapCombatStopped(a)||
   ActorMapCombatSearching(a)||ActorMapCoverFiring(a)||ActorMapCoverCritical(a);
}
/* 593BE retains the active source while state 8 owns the clock. The
 * node writer can retire the route after PUSH, before ENTER. Keep the
 * existing claim through the stack checks and SELECT. Neither movement
 * nor firing may use that selection until SELECT binds the new order. */
static int ActorMapRetainedCombatShape(const cod1ActorRecord_t*a){
 if(ActorMapCombatShape(a)||ActorMapChangedCombatTravelGoal(a))return 1;
 /* A stop during reacquisition can queue PUSH 8 just before script
  * supplies another goal. Retain the outgoing search through the state
  * transition only. SELECT must still bind the new goal before motion. */
 if(a->combat.active&&a->turretMount.currentStack[0]==2&&!a->turretMount.claimedNode40&&
    !a->combat.coverRoot&&a->combat.receipt==a->goalGraphReceipt&&
    a->scriptedController.currentSource==GSC_MAP_REACQUIRE&&
    a->scriptedController.lastSelectionFrame==a->mapPath.frame&&
    a->goal.changed==1&&ActorMapGoalReplaced(a)&&ActorMapSearchStop(a)&&
    (a->goal.assigned==1?!a->positionAssignment:
      !a->goal.assigned&&a->positionAssignment==a->goal.assignment))return 1;
 if(a->goal.assigned){
  /* The node writer records the serial of the replacement. Bind the
   * previous cover selection before 593BE advances its frame. */
  const cod1ActorScriptedController_t*m=&a->scriptedController;
  /* A separation wait on the approach can expire long before a
   * stationary cover MAIN issues its next node. With no remaining
   * peer, only that immediately following order may carry the old
   * deadline across PUSH and ENTER. It does not own a live wait. */
  if(a->mapPath.timeout&&(a->mapPath.timeout<0||a->mapPath.timeout>=level.time||
     a->mapPath.goal+1!=a->goal.assignment||
     C1PFShort((const unsigned char*)a->defaults.pathWords,0x38a)!=2047))return 0;
  if(a->goal.assigned!=1||a->positionAssignment||!ActorMapGoalReplaced(a)||
     a->mapPath.replacement!=a->goal.assignment||a->mapPath.contact.serial||
     a->mapPath.singleWait||a->defaults.cell0774||
     !a->serial||m->actorSerial!=a->serial||!m->selectionSerial||
     m->lastSelectionFrame!=a->mapPath.frame||m->nativeClass268!=a->mapPath.kind||
     m->lastCategory258!=a->mapPath.category||m->requestedCategory260||
     a->defaults.allocation.cell025c!=a->mapPath.category||ActorMapYieldState(a))return 0;
 }else if(a->positionAssignment!=a->goal.assignment)return 0;
 return a->alive&&a->mapPath.goal<a->goal.assignment&&a->goal.changed==1&&
   a->combat.receipt==a->goalGraphReceipt&&!a->pathGraphReceipt&&
   a->critical.top==1&&a->critical.stack[0]==1&&a->critical.stack[1]==COD1_CRITICAL_STATE&&
   ((a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
     !a->critical.command_count)||
    (a->goal.assigned==1&&!a->turretMount.currentTop&&a->critical.command_count==1&&
     a->critical.commands[0].operation==2&&a->critical.commands[0].state==COD1_CRITICAL_STATE))&&
   a->scriptedController.currentSource==a->mapPath.source&&
   ActorMapCoverOwner(a);
}
/* Damage can replace the active overlay while the previous MAIN still
 * owns its selection. Keep the two stacks distinct until 4DC40 consumes
 * the command. A selected pain animation never carries a travel path. */
static int ActorMapPainCurrent(const cod1ActorRecord_t*a){
 return a->alive&&a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==7;
}
static int ActorMapPainSource(const cod1ActorRecord_t*a){
 return ActorMapPainCurrent(a)&&a->mapPath.source==GSC_MAP_PAIN&&
   a->mapPath.category==4&&!a->mapPath.kind&&a->defaults.allocation.cell0120==1&&
   a->mapPath.frame&&a->mapPath.goal&&a->mapPath.goal<=a->goal.assignment&&
   a->goalGraphReceipt&&!a->pathPlanning&&!a->pathGraphReceipt&&
   !C1PFWord((const unsigned char*)a->defaults.pathWords,0x380);
}
static int ActorMapPainStack(const cod1ActorRecord_t*a){
 const int top=a->turretMount.currentTop,planned=a->critical.top;
 const cod1ActorStateCommand_t*command=a->critical.commands;
 if((unsigned)top>1u||(unsigned)planned>1u||!a->alive)return 0;
 if(ActorMapPainCurrent(a)){
  /* ENTER7 has retired the old path. Until SELECT, sight still
   * belongs to the preceding frame and MAIN. */
  if(!ActorMapPainSource(a)&&!(a->scriptedController.force250&&
     a->mapPath.frame&&a->mapPath.goal&&a->mapPath.goal<=a->goal.assignment&&
     a->mapPath.source==a->scriptedController.currentSource&&!a->pathPlanning&&
     !a->pathGraphReceipt&&!C1PFWord((const unsigned char*)a->defaults.pathWords,0x380)))return 0;
  if(!planned)return a->critical.command_count==1&&command->operation==3&&!command->state;
  return a->critical.stack[1]==7&&(!a->critical.command_count||
    (a->critical.command_count==1&&command->operation==1&&command->state==7));
 }
 /* A bullet may queue PUSH 7 just before the script redirects a RUN
  * to another node. The outgoing cover claim then belongs to SUSPEND1
  * until this command is consumed. The old path stays retired. */
 const int redirect=!top&&a->mapPath.category==1&&a->mapPath.source==2&&
    a->goal.assigned==1&&!a->positionAssignment&&a->mapPath.replacement==a->goal.assignment&&
    a->combat.receipt==a->goalGraphReceipt&&GscMapCoverSource(a->combat.coverRoot)&&
    !a->mapPath.timeout&&!a->defaults.cell0774&&!ActorMapYieldState(a)&&
    ActorMapCoverTravel(a)&&ActorMapChangedTravelOwner(a);
 return planned&&a->critical.stack[1]==7&&a->critical.command_count==1&&
   (!top||a->turretMount.currentStack[1]==COD1_CRITICAL_STATE)&&
   command->operation==(top?1:2)&&command->state==7&&
    (a->combat.active?(ActorMapCombatShape(a)||redirect):ActorMapCriticalRoute(a));
}
/* PlayTransitionAnimation may enter state 8 during MAIN, after SELECT
 * consumed this frame's queue. At the next closed visit SELECT consumes
 * the actual queue. A path retained across a combat transition must
 * still match the active goal, graph and travel action. */
/* setgoalpos retires +6F4 immediately. An unclaimed state-2 travel
 * MAIN can still own the outgoing critical overlay until 4DC40 consumes
 * its already queued POP. This is a clock owner only. Neither SELECT nor
 * movement can use the retired route for the replacement assignment. */
static int ActorMapTravelPop(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return a->turretMount.currentStack[0]==2&&a->turretMount.currentTop==1&&
   a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
   a->critical.stack[0]==2&&!a->critical.top&&a->critical.command_count==1&&
   a->critical.commands[0].operation==3&&!a->critical.commands[0].state&&
   !a->turretMount.claimedNode40&&!a->combat.coverRoot&&
   m->timer28==215&&m->selectionSerial&&m->currentSource==a->mapPath.source&&
   m->lastSelectionFrame==a->mapPath.frame&&ActorMapCombatGaitSelection(a)&&
   !a->goal.assigned&&a->goal.changed==1&&a->combat.receipt==a->goalGraphReceipt&&
   ActorMapGoalReplaced(a);
}
/* A new node can retire the open combat path before a transition in
 * the outgoing travel MAIN queues PUSH 8. Only the dispatch stack may
 * observe this order. The physical overlay still belongs to 4DC40. */
static int ActorMapPendingCombatPush(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return !a->turretMount.currentTop&&a->turretMount.currentStack[0]==2&&
    a->critical.stack[0]==2&&a->critical.top==1&&a->critical.stack[1]==COD1_CRITICAL_STATE&&
    a->critical.command_count==1&&a->critical.commands[0].operation==2&&
    a->critical.commands[0].state==COD1_CRITICAL_STATE&&
    !a->turretMount.claimedNode40&&!a->combat.coverRoot&&
    a->sentientIndex<COD1_SENTIENT_CAPACITY&&!cod1Sentients[a->sentientIndex].rawGoal.node0040&&
    a->combat.receipt==a->goalGraphReceipt&&ActorMapCombatTravel(a)&&
    a->goal.assigned==1&&!a->positionAssignment&&a->mapPath.replacement==a->goal.assignment&&
    a->defaults.allocation.cell0120==4&&a->mapPath.category==1&&
    m->lastCategory258==1&&!m->requestedCategory260&&
    !a->defaults.cell0774&&!ActorMapYieldState(a)&&
    C1PFShort((const unsigned char*)a->defaults.pathWords,0x38a)==2047&&ActorMapChangedTravelOwner(a);
}
/* A completed travel selection can receive Leave and Enter before
 * the next Think. The reducer replaces POP + PUSH with REPLACE(8).
 * Only the stack check can accept this pending command. 4DC40 must
 * still run EXIT and ENTER before 593BE can retain the old MAIN. */
static int ActorMapPendingTravelReplace(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return a->critical.command_count==1&&a->critical.commands[0].operation==1&&
   a->critical.commands[0].state==COD1_CRITICAL_STATE&&
   a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
   a->critical.top==1&&a->critical.stack[1]==COD1_CRITICAL_STATE&&
   m->lastSelectionFrame==a->mapPath.frame&&m->lastCategory258==a->mapPath.category&&
   !m->requestedCategory260&&a->defaults.allocation.cell025c==a->mapPath.category&&
   (a->combat.active?ActorMapChangedCombatTravelOwner(a):
    ActorMapChangedTravelSelection(a)||
    /* Another stance can replace the outgoing RUN's active 8 while the
     * new point still waits for the physical POP. Dispatch only. */
    (!a->goal.assigned&&a->positionAssignment==a->goal.assignment&&a->mapPath.category==7&&
     !a->combat.receipt&&!a->combat.coverRoot&&m->timer28==500&&
     m->criticalEnteredMs>0&&m->criticalEnteredMs<=level.time&&
     m->selectionSerial!=UINT64_MAX&&m->selectionSerial==(a->positionRunSelection?a->positionRunSelection:1)&&
     m->currentSource==2&&a->defaults.allocation.cell0120==2&&
     !a->mapPath.timeout&&!a->defaults.cell0774&&!ActorMapYieldState(a)&&
     C1PFShort((const unsigned char*)a->defaults.pathWords,0x38a)==2047&&ActorMapChangedTravelShape(a)));
}
/* An ordinary travel MAIN may query its stance after a position or
 * leader assignment retired the node route and queued Leave. 4DC40
 * still owns the POP. Never retain or select the retired route. */
static int ActorMapPendingPositionPop(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return !a->goal.assigned&&a->positionAssignment&&a->positionAssignment==a->goal.assignment&&
   !a->combat.receipt&&!a->combat.coverRoot&&
   a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE&&
   !a->critical.top&&a->critical.command_count==1&&a->critical.commands[0].operation==3&&
   !a->critical.commands[0].state&&m->timer28==500&&
   m->lastSelectionFrame==a->mapPath.frame&&m->lastCategory258==a->mapPath.category&&
   !m->requestedCategory260&&a->defaults.allocation.cell025c==a->mapPath.category&&
   ActorMapChangedTravelShape(a);
}
/* A stance notetrack can start a critical section after a hit queued
 * PUSH(7) or REPLACE(7). PUSH(8) suspends pain and preserves the old MAIN.
 * The consumer keeps the original stacks until commit, but ENTER7 has
 * already recorded the held cover node by the time SUSPEND7 runs. */
static int ActorMapPainCriticalShape(const cod1ActorRecord_t*a,int entered){
 const int current=a->turretMount.currentTop,planned=a->critical.top;
 const cod1ActorStateCommand_t*command=a->critical.commands;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!a->alive||!a->combat.active||!a->combat.receipt||a->combat.receipt!=a->goalGraphReceipt||
    a->turretMount.currentStack[0]!=a->critical.stack[0]||
    !m->selectionSerial||a->pathPlanning||a->pathGraphReceipt||
    a->mapPath.goal!=a->goal.assignment||a->critical.stack[1]!=7)return 0;
 if(a->critical.stack[0]==1){
  if(m->currentSource!=1||a->mapPath.source!=1||!ActorMapStopped(a)||!ActorMapCombatStopped(a)||
     (entered||current==2?m->painHeldNode!=cod1Sentients[a->sentientIndex].rawGoal.node0040:
                          m->painHeldNode!=0))return 0;
 }else if(a->critical.stack[0]!=2||a->turretMount.claimedNode40||m->painHeldNode||
          m->timer28!=200||m->currentSource!=GSC_MAP_COMBAT||!ActorMapCombatStationary(a))return 0;
 /* Only an unclaimed, stationary combat base can take both PUSHes
  * directly. Cover must already be suspended beneath the old 8. */
 if(current==0||current==1)return
    (current?a->turretMount.currentStack[1]==8:a->critical.stack[0]==2)&&
    planned==2&&a->critical.stack[2]==8&&a->critical.command_count==2&&
    command[0].operation==(current?1:2)&&command[0].state==7&&
    command[1].operation==2&&command[1].state==8;
 if(current!=2||a->turretMount.currentStack[1]!=7||a->turretMount.currentStack[2]!=8)return 0;
 if(planned==2)return a->critical.stack[2]==8&&!a->critical.command_count;
 /* A second hit prunes both overlays and pushes 7 again. The native
  * queue reduces POP, POP, PUSH 7 to POP, REPLACE 7. */
 return planned==1&&command->operation==3&&!command->state&&
    (a->critical.command_count==1||(a->critical.command_count==2&&
      command[1].operation==1&&command[1].state==7));
}
static int ActorMapPainCritical(const cod1ActorRecord_t*a){
 return !a->scriptedController.force250&&ActorMapPainCriticalShape(a,0);
}
static int ActorMapOrdinaryStack(const cod1ActorRecord_t*a){
 const int current=a->turretMount.currentTop,planned=a->critical.top;
 const cod1ActorStateCommand_t*command=a->critical.commands;
 const int base=a->combat.active?(a->turretMount.currentStack[0]==1?1:2):4;
 if(ActorMapCoverQueued(a)||ActorMapCoverExitQueued(a)||ActorMapCoverOverlay(a,7))return 1;
 if(current==2||planned==2)return ActorMapPainCritical(a);
 /* PUSH suspends the base and drops its claim. REPLACE does neither.
  * Only the recorded old node on the same live graph may survive. */
 if(ActorMapPainCurrent(a)){
  if(a->scriptedController.painHeldNode){
   if(base==4||!ActorCoverBinding(a)||
      cod1Sentients[a->sentientIndex].rawGoal.node0040!=a->scriptedController.painHeldNode)return 0;
  }else if(a->turretMount.claimedNode40)return 0;
 }else if(a->scriptedController.painHeldNode||(base==1&&!ActorCoverBinding(a)))return 0;
 if(a->turretMount.currentStack[0]!=base||a->critical.stack[0]!=base||
    (a->combat.active&&(!a->combat.receipt||a->combat.receipt!=a->goalGraphReceipt)))return 0;
 if((current==1&&a->turretMount.currentStack[1]==7)||(planned==1&&a->critical.stack[1]==7))
  return ActorMapPainStack(a);
 if(!current&&!planned&&!a->critical.command_count)return 1;
 if(!(ActorMapPendingTravelReplace(a)||(a->combat.active?
       (ActorMapRetainedCombatShape(a)||ActorMapTravelPop(a)||ActorMapPendingCombatPush(a)):
       (ActorMapCriticalRoute(a)||ActorMapPendingPositionPop(a))))||
    (unsigned)current>1u||(unsigned)planned>1u||
    (current&&a->turretMount.currentStack[1]!=COD1_CRITICAL_STATE)||
    (planned&&a->critical.stack[1]!=COD1_CRITICAL_STATE))return 0;
 /* Leave followed by Enter before the next visit reduces POP+PUSH
  * to REPLACE(8). The consumer must still run EXIT and ENTER so the
  * second transition receives its own critical start time. */
 if(current==planned)return !a->critical.command_count||
   (current&&a->critical.command_count==1&&command->operation==1&&
    command->state==COD1_CRITICAL_STATE);
 return a->critical.command_count==1&&
   (planned?(command->operation==2&&command->state==COD1_CRITICAL_STATE):
            (command->operation==3&&!command->state));
}
static int ActorMapSelectedPath(const cod1ActorRecord_t*a){
 if(ActorMapPainCurrent(a))return ActorMapPainSource(a)&&ActorMapOrdinaryStack(a)&&a->mapPath.goal==a->goal.assignment;
 if(a->combat.active)return ActorMapOrdinaryStack(a)&&!a->pathPlanning&&
   a->mapPath.goal==a->goal.assignment&&ActorMapCombatShape(a);
 return !a->pathPlanning&&(ActorMapStopped(a)||
   (a->pathGraphReceipt&&a->pathGraphReceipt==a->goalGraphReceipt&&
    C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)>0));
}
/* +11D0 belongs to the allocation, not to the previous walk MAIN.
 * 4E187 can retain it across cover EXIT and a new combat selection.
 * This only permits carrying an existing link, never scanning for one. */
static int ActorMapCombatRoot(const cod1ActorRecord_t*a){
 return a->alive&&a->combat.active&&a->goalGraphReceipt&&a->combat.receipt==a->goalGraphReceipt&&
  ActorMapSelectedPath(a)&&(ActorMapCombatSearching(a)||ActorMapCombatStationary(a)||
    ActorMapCoverFiring(a)||ActorMapCoverCritical(a));
}
/* A new scripted goal retires the path immediately, while the separation
 * peer on +11D0 is released by the next physical visit. Only the outgoing
 * search can read it. The final 210 scan still needs an empty route. */
static int ActorMapDisplacedSearch(const cod1ActorRecord_t*a){
 const int action=a->scriptedController.timer28;
 if(!a->combat.active||!ActorMapGoalReplaced(a)||
    a->turretMount.currentStack[0]!=2||a->turretMount.claimedNode40||
    a->mapPath.source!=GSC_MAP_REACQUIRE||a->scriptedController.currentSource!=a->mapPath.source||
    a->mapPath.kind||!ActorMapOrdinaryStack(a))return 0;
 if(a->mapPath.category==7)return ActorMapSearchStop(a);
 return a->mapPath.category==2&&a->defaults.allocation.cell0120==4&&
    action>=203&&action<=210;
}
static int ActorMapSearchContact(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!a->mapPath.contact.serial)return 0;
 if(ActorMapDisplacedSearch(a))return 1;
 /* A node order can clear both path counts while stationary combat
  * still owns a separation peer above base 2. Carry only the old
  * contact to the physical visit that binds the new assignment. */
 return m->currentSource==GSC_MAP_COMBAT&&m->timer28==200&&
     m->lastSelectionFrame==a->mapPath.frame&&
     a->goal.changed==1&&a->goal.assigned==1&&!a->positionAssignment&&
     a->mapPath.replacement==a->goal.assignment&&ActorMapGoalReplaced(a)&&
     a->turretMount.currentStack[0]==2&&a->turretMount.currentTop==1&&
     a->critical.top==1&&!a->critical.command_count&&!a->turretMount.claimedNode40&&
     !a->combat.coverRoot&&ActorMapCombatStationary(a)&&ActorMapOrdinaryStack(a);
}
/* Enemy proximity at 53F4A starts the half-second +770 delay.
 * 52A30 retires +6F4 and +774 but leaves +770 on the Actor. On
 * success 5A670 can select the search MAIN and install a new route
 * within that interval. Only the next 5AEFE travel decision consumes
 * the delay via 53500. The intervening MAIN still runs root motion. */
/* On POP 7 the previous selection still belongs to the pain MAIN.
 * Cover can acquire a fresh path. If no cover was found, open combat
 * can only observe the old deadline on this decision and without a
 * route. Neither case publishes a travel pose. */
static int ActorMapPainResumeDelay(const cod1ActorRecord_t*a,int now){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!a->alive||!a->serial||m->actorSerial!=a->serial||!m->selectionSerial||
    !m->entered||m->invalid||m->force250||m->painHeldNode||
    m->currentSource!=GSC_MAP_PAIN||!m->lastSelectionFrame||m->lastSelectionFrame!=a->mapPath.frame||
    a->mapPath.source!=GSC_MAP_PAIN||a->mapPath.category!=4||a->mapPath.kind||
    a->defaults.allocation.cell0120!=1||!a->mapPath.goal||a->mapPath.goal!=a->goal.assignment||
    a->turretMount.currentTop||a->critical.top||a->critical.command_count||a->pathPlanning)return 0;
 if(a->critical.stack[0]==2)
  return a->turretMount.currentStack[0]==2&&a->combat.active&&a->combat.attempt==now&&
     m->painEnteredMs>=0&&m->painEnteredMs<now&&(m->timer28==200||m->timer28==202)&&
     !a->turretMount.claimedNode40&&!a->combat.coverRoot&&!a->pathGraphReceipt&&
     !C1PFWord((const unsigned char*)a->defaults.pathWords,0x380);
 return a->critical.stack[0]==1&&ActorMapCoverTravel(a)&&
    a->pathGraphReceipt==a->goalGraphReceipt&&C1PFShort((const unsigned char*)a->defaults.pathWords,0x380)>0;
}
static int ActorMapRootDelay(const cod1ActorRecord_t*a,int now){
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const int count=C1PFShort(p,0x380),tail=C1PFShort(p,0x38a);
 int pair;
 /* A changed destination has already cleared the route and +774.
  * The same combat or search MAIN keeps its bounded +770 wait until
  * the next decision. Never promote this to a selected route. */
 if(!ActorMapCombatRoot(a)&&!(a->alive&&a->goalGraphReceipt&&a->combat.receipt==a->goalGraphReceipt&&
      (ActorMapPainResumeDelay(a,now)||ActorMapDisplacedSearch(a)||(a->scriptedController.currentSource==GSC_MAP_COMBAT&&
      ActorMapCombatStationary(a)&&ActorMapGoalReplaced(a)&&ActorMapOrdinaryStack(a)))))return 0;
 if(a->mapPath.contact.serial&&!ActorMapRootPeerCurrent(a))return 0;
 pair=ActorMapYieldState(a);
 if(pair<0||(pair?a->mapPath.singleWait!=0:a->mapPath.singleWait!=1))return 0;
 if(!count)return !a->pathGraphReceipt&&!C1PFWord(p,0x380);
 if(a->pathGraphReceipt!=a->goalGraphReceipt||!C1PFData(p,a->nativeData.entity.origin))return 0;
 /* 53460 can drop +778/+77C in another Actor's scan. Neither that
  * pass nor 5FA70 resets +6FE. While +770 is active, 53500 returns
  * before using the path cursor or looking up that slot. Only an
  * actual pair above requires a matching live owner. */
 if(tail==2047)return 1;
 if((unsigned)tail>=2046u)return 0;
 if(!pair)return 1;
 return pair==2?tail>0:pair==1&&tail==(int)a->avoidance77c.owner.slot;
}
static int ActorMapStopDelay(const cod1ActorRecord_t*a,int now){
 return now>=0&&a->mapPath.timeout>now&&a->mapPath.timeout-now<=500&&
    (a->mapPath.goal==a->goal.assignment||ActorMapGoalReplaced(a))&&
    (ActorMapCombatStopped(a)||ActorMapRootDelay(a,now));
}
/* 51F90 returns without a search if +770 is still in the future
 * and the previous route has been retired. A stationary decision is
 * not an arrival. Goal range and yaw are evaluated after movement. */
static int ActorMapOrdinaryWait(const cod1ActorRecord_t*a,int now){
 int pair;
 if(a->pathGraphReceipt)return ActorMapTravelStop(a,now);
 if(now<0||now>=a->mapPath.timeout||a->mapPath.timeout-now>500||
    !a->alive||!a->positionPostinit||a->pathPlanning||a->combat.active||
    a->turretMount.currentStack[0]!=4||a->critical.stack[0]!=4||
    !(ActorMapStopped(a)||ActorMapGoalReplaced(a)))return 0;
 pair=ActorMapYieldState(a);
 return pair>=0&&(pair?a->mapPath.singleWait==0:a->mapPath.singleWait==1);
}
/* At 4 -> 2, the previous stop still owns the +770 delay. The new
 * combat action has not been selected yet. State entry does not retire
 * the deadline or manufacture a path. */
static int ActorMapCombatWait(const cod1ActorRecord_t*a,int now){
 return a->combat.active?ActorMapStopDelay(a,now):
    a->turretMount.currentStack[0]==4&&a->critical.stack[0]==4&&
    now>=0&&a->mapPath.timeout>now&&ActorMapOrdinaryWait(a,now);
}
/* The last volley can reach interruptPoint after SCRIPTED has queued
 * PUSH 9, before ENTER. Only the stationary combat MAIN still owns
 * this callback. ActorMapMovementBeforePush verifies the live request,
 * goal, tree and frame on both reads, without admitting ordinary motion. */
static int ActorMapClosingInterrupt(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*c=&a->scriptedController;
 return a->alive&&!a->turretMount.currentTop&&a->turretMount.currentStack[0]==2&&
    a->critical.top==1&&a->critical.stack[0]==2&&a->critical.stack[1]==9&&
    a->critical.command_count==1&&a->critical.commands[0].operation==2&&
    a->critical.commands[0].state==9&&c->currentSource==GSC_MAP_COMBAT&&c->timer28==200&&
    a->mapPath.goal==a->goal.assignment&&!a->pathGraphReceipt&&ActorMapCombatStationary(a);
}
/* 66CB0 dispatches through the current stack, even with a POP pending.
 * Only the state-2 callback consults the queued top at +BC. */
static int ActorMapInterruptRow(const cod1ActorRecord_t*a){
 /* 66CDF selects the ACTUAL top, including the last wait wake
  * before the state dispatcher consumes a pending SET 6. */
 if(!a->combat.active)return 0;
 if(!a->alive){
  int state=a->turretMount.currentStack[0];
  return ActorDeathLifetime(a)&&(state==1||state==2)?state:0;
 }
 if(!ActorMapOrdinaryStack(a)&&!ActorMapClosingInterrupt(a))return 0;
 return a->turretMount.currentStack[a->turretMount.currentTop];
}
/* 4E9E0 unwinds overlays immediately. Base 4 can therefore receive
 * SET 6 before an ordinary combat route ever existed. The death MAIN
 * retains the existing Sentient position, never a fabricated combat row. */
static int ActorMapUnroutedDeath(const cod1ActorRecord_t*a){
 return !a->mapPath.deathSelection&&!a->mapPath.deathGoal&&!a->mapPath.deathFrom&&
    !a->combat.active&&!a->combat.receipt&&!a->combat.enemy.epoch&&
   !a->pathGraphReceipt&&!a->goal.assigned&&!a->goal.changed&&!a->pathPlanning&&
   !a->turretMount.mounted&&!a->turretMount.claimedNode40&&
   !C1PFShort((const unsigned char*)a->defaults.pathWords,0x380);
}
/* SET 6 can interrupt both ordinary motion and an active script over
 * base 4. The node or bound position already belongs to this Actor.
 * Retain the graph and route through EXIT. 595B0 detaches them later. */
static int ActorMapGoalDeath(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const int count=C1PFShort(p,0x380),total=C1PFShort(p,0x382);
 const int base=a->turretMount.currentStack[0],source=m->currentSource;
 /* A scripted PUSH 9 may have interrupted combat. After the fatal hit
  * pops it, the same goal still belongs to the underlying combat graph.
  * Match that graph again while SET 6 replaces the released selection. */
 const int interrupted=a->combat.active&&source==4&&
    (base==1||base==2||(base==6&&a->mapPath.deathFrom==4));
 if(!ActorDeathLifetime(a)||
    (interrupted?a->combat.receipt!=a->goalGraphReceipt:
     (a->combat.active||a->combat.receipt||a->combat.enemy.epoch))||
    a->turretMount.mounted||a->turretMount.claimedNode40||a->turretMount.occupiedGun.epoch||
    a->turretMount.requestedGun.epoch||a->pathPlanning||!a->goal.assignment||!a->goalGraphReceipt||
    !m->selectionSerial||!m->lastSelectionFrame||!m->entered||m->invalid||
    !m->actorSerial||m->actorSerial!=a->serial||count<0||count>total||total>32||
    (count?a->pathGraphReceipt!=a->goalGraphReceipt:(a->pathGraphReceipt||total)))return 0;
 if(base==6){
  const uint64_t prior=a->mapPath.deathSelection;
  return prior&&prior!=UINT64_MAX&&
    ((a->mapPath.deathFrom>=1&&a->mapPath.deathFrom<=4)||
     (a->mapPath.deathFrom==GSC_MAP_CUSTOM&&!count&&!a->mapPath.kind&&
      a->defaults.allocation.cell0120==1&&a->mapPath.source==GSC_MAP_DEATH&&ActorCustomDeathPath(a))||
     (a->mapPath.deathFrom==GSC_MAP_PAIN&&!count&&!a->mapPath.kind&&
      a->defaults.allocation.cell0120==1&&a->mapPath.source==GSC_MAP_DEATH))&&
    a->mapPath.deathGoal==a->goal.assignment&&a->mapPath.goal==a->goal.assignment&&
    (source==GSC_MAP_DEATH?m->selectionSerial==prior+1:
     source==a->mapPath.deathFrom&&m->selectionSerial==prior);
 }
 if((base!=4&&!interrupted)||a->mapPath.deathSelection||a->mapPath.deathGoal||a->mapPath.deathFrom||
    m->selectionSerial==UINT64_MAX)return 0;
 if(source==4)return !count&&!a->mapPath.frame&&!a->mapPath.goal&&!a->mapPath.source;
 if(source==GSC_MAP_CUSTOM)return !count&&ActorCustomDeathPath(a);
 /* Lethal damage pops state 7 before SET 6 replaces the selected MAIN.
  * ENTER7 has already retired the path. Keep the last pain selection
  * bound to the same base-4 goal until the death transition consumes it. */
 if(source==GSC_MAP_PAIN)return !count&&source==a->mapPath.source&&
    a->mapPath.frame==m->lastSelectionFrame&&a->mapPath.goal==a->goal.assignment&&
    !m->nativeClass268&&!a->mapPath.kind&&a->mapPath.category==4&&
    a->defaults.allocation.cell0120==1;
 if(source<1||source>3||source!=a->mapPath.source||a->mapPath.frame!=m->lastSelectionFrame||
    m->nativeClass268||a->mapPath.kind||(a->mapPath.category!=1&&a->mapPath.category!=7))return 0;
 /* A goal write can retire the route immediately before lethal damage.
  * The outgoing MAIN still owns the tags. No old path may survive, and
  * the new goal is checked again by ActorMapDeathReady before SET 6. */
 if(a->mapPath.goal!=a->goal.assignment)
  return !count&&a->mapPath.goal&&a->mapPath.goal<a->goal.assignment&&a->goal.changed&&
     (a->goal.assigned?!a->positionAssignment:a->positionAssignment==a->goal.assignment);
 return count||((source==1||source==3)&&a->mapPath.category==7);
}
static int ActorMapBaseDeath(const cod1ActorRecord_t*a){
 return ActorMapGoalDeath(a)||(ActorMapUnroutedDeath(a)&&
    (a->turretMount.currentStack[0]==6?a->goal.assignment==1:
     (!a->goal.assignment&&!a->goalGraphReceipt)));
}
/* 68C60 sets the override before 570D0 next consumes it. Keep +264,
 * the selected +25C and the Entity suppression bit distinct. */
static int ActorMapDeathPlayback(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return !a->alive&&a->nativeMode264==8&&(a->nativeData.entity.nativeEntityFlags&0x10000u)&&
    a->turretMount.currentStack[0]==6&&a->mapPath.source==GSC_MAP_DEATH&&
    m->currentSource==GSC_MAP_DEATH&&m->actorSerial==a->serial&&
    m->selectionSerial&&m->lastSelectionFrame&&m->entered&&!m->invalid;
}
/* Death remains a controller selection. A live combat actor cannot
 * request the death MAIN and a dying actor cannot resume combat. */
static int ActorMapDeathSource(const cod1ActorRecord_t*a){
 /* 570D0 consumes the outgoing category before clearing +264. A
  * custom rotation can therefore be selected for the first death step. */
 const int rotation=a->mapPath.category==3&&!a->combat.active&&
    a->mapPath.deathFrom==GSC_MAP_CUSTOM&&a->defaults.allocation.cell025c==3;
 return ActorDeathLifetime(a)&&a->turretMount.currentStack[0]==6&&
   a->goalGraphReceipt&&(a->combat.active?a->combat.receipt==a->goalGraphReceipt:
    (ActorMapGunnerDeath(a)||ActorMapBaseDeath(a)))&&
   a->mapPath.frame&&a->mapPath.goal&&a->mapPath.goal==a->goal.assignment&&
   a->mapPath.source==GSC_MAP_DEATH&&!a->mapPath.kind&&
   (a->mapPath.category==4||a->mapPath.category==6||rotation||
    (a->mapPath.category==8&&a->scriptedController.currentSource==GSC_MAP_DEATH&&
     a->scriptedController.selectionSerial))&&
   (!a->nativeMode264||a->nativeMode264==4||a->nativeMode264==6||
    (rotation&&a->nativeMode264==3&&a->scriptedController.currentSource==GSC_MAP_CUSTOM)||
    ActorMapDeathPlayback(a))&&
   a->defaults.allocation.cell0120==1&&
   (a->scriptedController.timer28==400||a->scriptedController.timer28==401);
}
/* The preceding clock pass actually observed bit 16. The VM can clear
 * it before this visit. A suppressed row is never a completed clock or
 * permission to start another MAIN. Only the same retained death owner
 * may use its manually stepped animation and continue the state timer. */
static int ActorMapSuppressedDeath(const cod1ActorRecord_t*a,const C1FaceFrame*f){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return f->suppressed==1&&!f->open&&!f->done&&!f->count&&!f->nextNote&&!f->poisoned&&
    f->selected&&f->scripted&&f->identity&&f->frame&&f->tick==level.time&&f->gameFrame==level.framenum&&
    f->lease.serial&&f->lease.serial==a->serial&&f->lease.serial==m->actorSerial&&
    ActorRefEqual(&f->lease.entity,&a->owner)&&f->runtime==m->runtime&&f->catalog==m->catalog&&
    m->entered&&!m->invalid&&!m->force250&&!m->resumed4&&m->selectionSerial&&
    m->currentSource==GSC_MAP_DEATH&&m->lastSelectionFrame&&m->lastSelectionFrame<=f->frame&&
    f->frame-m->lastSelectionFrame<=1&&a->mapPath.frame>=m->lastSelectionFrame&&
    a->mapPath.frame<=f->frame&&ActorMapDeathSource(a);
}
static int ActorMapRouteDomain(const C1ControllerOperation*o,const cod1ActorRecord_t*a){
 if(o->q.step.locomotion_source==GSC_MAP_CUSTOM)return ActorCustomDomain(o,a);
 const GscActorControllerRequest*q=&o->q.step;
 const cod1ActorLease_t*l=&o->lease;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(m->currentSource==GSC_MAP_CUSTOM){
  if(q->locomotion_source==GSC_MAP_DEATH){
   if(a->alive||a->combat.active||a->mapPath.deathFrom!=GSC_MAP_CUSTOM||m->resumed4||
      a->mapPath.directTree!=o->treeOwnerIdentity||
      memcmp(&a->custom244,&q->custom,sizeof(a->custom244)))return 0;
  }else if(!ActorCustomResumeSelection(o,a))return 0;
 }else if(!m->selectionSerial){
  if(!o->before||q->locomotion_source==GSC_MAP_PAIN||
     ((q->locomotion_source==GSC_MAP_DEATH)!=!a->alive)||
     !ActorMapNewController(a,l,o->map.bank.program)||
     o->before->scriptedController.initTask!=m->initTask)return 0;
 }else if(!m->lastSelectionFrame||m->lastSelectionFrame>q->frame_generation||
    (m->currentSource==4?
       (!m->resumed4&&(q->locomotion_source!=GSC_MAP_DEATH||!ActorMapBaseDeath(a))):
       (m->resumed4||!GscMapControllerSource(m->currentSource))))return 0;
 return o->kind==C1CTRL_SELECT&&o->map.bank.program&&o->map.bank.epoch==l->entity.epoch&&
  !o->map.queued.selection&&!o->replacing9&&o->before&&a->serial==l->serial&&
  GscMapControllerSource(q->locomotion_source)&&q->locomotion_source==a->mapPath.source&&
  q->frame_generation==a->mapPath.frame&&(a->mapPath.goal==a->goal.assignment||ActorMapHeldTravelGoal(a))&&
  (q->locomotion_source==GSC_MAP_DEATH?ActorMapDeathSource(a):
   q->locomotion_source==GSC_MAP_PAIN?ActorMapPainSource(a):
   GscMapTraverseSource(q->locomotion_source)?ActorMapTraverseSource(a):
   GscMapTurretSource(q->locomotion_source)?
      (!a->critical.top&&!a->critical.command_count&&a->turretMount.mounted&&
       ActorMapTurretStack(a)&&ActorMapMountedPhysical(l)):
   a->combat.active?(ActorMapCombatShape(a)||ActorMapHeldTravelGoal(a)):
   (!a->mapPath.kind&&a->mapPath.source<=3&&(a->mapPath.category==1||a->mapPath.category==7)))&&
  !memcmp(&a->goal,&o->before->goal,sizeof(a->goal))&&ActorMapRouteGoal(l,a)&&
  (q->locomotion_source==GSC_MAP_DEATH?!a->pathPlanning:ActorMapControllerPath(a))&&
  !a->motion.busy&&!a->motion.model&&!a->motion.active&&!a->stationaryGoal&&
  m->entered&&!m->invalid&&m->actorSerial==l->serial&&(!m->force250||q->locomotion_source==GSC_MAP_PAIN)&&
  (q->locomotion_source==GSC_MAP_DEATH||ActorMapControllerStack(a))&&!cod1NormalRecords[l->actorIndex]&&
  a->scriptedAux.record==FRESH_AUX_EMPTY&&
  (a->scriptedAux.link==FRESH_LINK_UNATTACHED||ActorLinkedBaseCurrent(a));
}
/* An ordinary MAIN can own the INIT tree without a preceding scripted
 * POP. A factory completion and a placed BSP entry are distinct proofs.
 * The latter must not acquire a factory serial by reusing an Actor slot. */
static int ActorMapDirectInitOwner(const cod1ActorRecord_t*a,const cod1ActorLease_t*l,uint64_t program){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!program||!l->serial||a->serial!=l->serial||!a->positionPostinit||!a->targetAttempted)return 0;
 if(a->spawnCompletion.operation)
  return a->spawnCompletion.program==program&&a->spawnCompletion.serial==l->serial&&
     a->spawnCompletion.runtime==m->runtime&&a->spawnCompletion.catalog==m->catalog&&
     a->dynamicTargetApplied&&!a->placedTargetApplied;
 return program==cod1GenericMapOwner.program&&l->entity.epoch==cod1GenericMapOwner.epoch&&
    !a->spawnCompletion.program&&!a->spawnCompletion.serial&&!a->spawnCompletion.runtime&&
    !a->spawnCompletion.catalog&&a->placedTargetApplied&&!a->dynamicTargetApplied&&
    ActorRefEqual(&a->owner,&l->entity)&&FreshBootstrapTarget(l);
}
/* PostInit can bind a placed ally to the player before any setgoal*
 * call. The order lives on its Sentient. Validate that relation before
 * the first visit and again after FirstGoal binds a position to it.
 * A script assignment or a plain stored origin has its own dispatch. */
static int ActorMapPlacedFollow(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const cod1SentientRecord_t*s,*leader;
 if(!a->alive||a->spawnCompletion.operation||!a->placedTargetApplied||a->dynamicTargetApplied||
    a->stationaryGoal||a->initialGoalAssignment||a->positionAssignment||a->goal.assigned||
    a->goal.changed||!ActorLeaseValid(l))return 0;
 s=cod1Sentients+l->sentientIndex;
 if(s->defaults.team!=2||s->rawGoal.entityGoal.slot||s->rawGoal.entityGoal.epoch!=l->entity.epoch||
    !(leader=ActorFollowTarget(s))||leader->defaults.team!=2||
    !s->chainGraph||s->chainGraph!=G_Cod1PositionGoalGraph(l->entity.epoch))return 0;
 return a->goal.assignment?
    a->goal.assignment==1&&a->goalGraphReceipt==s->chainGraph&&ActorMapRawGoalCurrent(l,a->goal.position):
    !a->goalGraphReceipt&&!s->rawGoal.node0040&&!s->claimGraph;
}
/* 4D84C may complete without an animation request. Perception can already
 * have changed the actual state before this first selection commits. */
static int ActorMapNewController(const cod1ActorRecord_t*a,const cod1ActorLease_t*l,uint64_t program){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const int death=!a->alive&&a->mapPath.source==GSC_MAP_DEATH&&ActorMapDeathSource(a);
 return (a->alive||death)&&ActorMapDirectInitOwner(a,l,program)&&
   (death||a->spawnCompletion.operation||ActorMapPlacedFollow(l,a)||((a->goal.assigned==1||
    (!a->goal.assigned&&a->positionAssignment==a->goal.assignment))&&a->goal.assignment&&
    a->initialGoalAssignment==a->goal.assignment&&a->goalGraphReceipt))&&
   !a->stationaryGoal&&m->initialized&&m->entered&&!m->invalid&&m->initTask&&
   m->actorSerial==l->serial&&m->runtime&&m->catalog&&!m->currentSource&&!m->selectionSerial&&
   !m->lastSelectionFrame&&!m->resumed4&&!m->force250&&
   !a->mapPath.directInit&&!a->mapPath.directTree&&
   !a->mapPath.releasedFrame&&!a->mapPath.releasedSelection&&!a->mapPath.releasedLeaf&&
   !a->mapPath.releasedSerial&&!a->mapPath.releasedSlot&&!a->mapPath.releasedTree&&
   (!a->turretMount.mounted||(ActorMapTurretStack(a)&&ActorMapMountedPhysical(l)))&&
   !a->turretMount.currentTop&&!a->critical.top&&!a->critical.command_count&&
   !a->motion.busy&&!a->motion.active&&!a->motion.model&&!a->pathPlanning&&
   a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&a->scriptedAux.record==FRESH_AUX_EMPTY&&
   a->scriptedAux.link==FRESH_LINK_UNATTACHED&&(death||ActorMapControllerStack(a));
}
/* Shared canonical native MAIN source and actual state queue. The selected
 * ordinary domain admits a single critical section over base 4 or 2. */
static int ActorLocomotionSourceCurrent(const cod1ActorRecord_t*a,uint64_t serial){
 if(a->scriptedController.currentSource==GSC_MAP_CUSTOM)
  return a->serial==serial&&(a->alive?(ActorCustomCurrent(a)||ActorCustomResumeOwner(a)):
    (!a->combat.active&&ActorMapDeathSource(a)));
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return a->dataInitialized&&a->nativeDataInitialized&&m->entered&&!m->invalid&&
  m->actorSerial==serial&&!a->motion.busy&&
  (a->turretMount.currentStack[0]==3?ActorMapTurretStack(a):
   !a->turretMount.mounted&&(!a->alive?ActorMapDeathSource(a):ActorMapTraverseOwned(a)?ActorMapTraverseStack(a):
   (a->combat.active||ActorMapPainCurrent(a))?ActorMapOrdinaryStack(a):
   (a->turretMount.currentStack[0]==4&&(a->turretMount.currentTop==0||
    (a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==8)))))&&
  (a->scriptedAux.link==FRESH_LINK_UNATTACHED||ActorLinkedBaseCurrent(a));
}
static int ActorLocomotionControllerCurrent(const cod1ActorRecord_t*a,uint64_t serial){
 return ActorLocomotionSourceCurrent(a,serial)&&!cod1NormalRecords[a-cod1Actors]&&
        a->scriptedAux.record==FRESH_AUX_EMPTY;
}
static int ActorOrdinarySourceCurrent(const C1GARecord*r){
 const cod1ActorRecord_t*a;const cod1ActorScriptedController_t*m;
 if(!r||!r->used||!r->nodes||!r->notify||r->lease.actorIndex>=COD1_ACTOR_CAPACITY||
    !ActorLeaseValid(&r->lease)||!ActorScriptedClockSelected(r->lease.actorIndex)||
    !ActorLocomotionReady(cod1EntityEpoch))return 0;
 a=cod1Actors+r->lease.actorIndex;m=&a->scriptedController;
 return ActorLocomotionSourceCurrent(a,r->lease.serial)&&m->selectionSerial&&m->nativeClass268==1&&
  (m->currentSource==1||m->currentSource==2)&&m->runtime==r->runtime&&m->catalog==r->catalog;
}
static int ActorOrdinaryClockOwner(const C1GARecord*r){
 return ActorOrdinarySourceCurrent(r)&&!cod1NormalRecords[r->lease.actorIndex]&&
        cod1Actors[r->lease.actorIndex].scriptedAux.record==FRESH_AUX_EMPTY;
}
/* A MAIN can park inside prediction while its own thread relays a
 * notetrack. The 571E1 transfer still precedes 1EEB0. 696E0 writes
 * class 1 for the speculative movement only. The saved class and
 * the selected controller must continue to identify the death path. */
static int ActorMapReservedMain(const cod1ActorRecord_t*a,const GscActorControllerRequest*q){
 const C1ActorReserve*s=&cod1ActorReserve;
 const cod1ActorReadPhase_t*p=&s->phase;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 unsigned i=s->lease.actorIndex;
 return i<COD1_ACTOR_CAPACITY&&a==cod1Actors+i&&q->locomotion_source==GSC_MAP_DEATH&&
    !cod1NativeAnimEnabled&&s->record==cod1GenericActors+i&&
    p->instance&&p->session&&p->session==cod1GenericMapOwner.id&&
    p->epoch==cod1EntityEpoch&&p->generation==q->frame_generation&&
    p->selectedFrame==p->generation&&p->selectedFrame==m->lastSelectionFrame&&
    p->now==level.time&&p->now==q->now_ms&&p->previousTime==level.previousTime&&
    p->gameFrame==level.framenum&&p->selection&&p->selection==m->selectionSerial&&
    p->actorSerial==s->lease.serial&&p->actorSerial==q->actor_serial&&
    s->runtime==q->runtime_identity&&s->catalog==q->catalog_identity&&
    ActorRefEqual(&q->entity,&s->lease.entity)&&p->treeIdentity==s->identity&&
    m->currentSource==GSC_MAP_DEATH&&a->mapPath.frame==p->generation&&
    !s->fields.image[12]&&m->nativeClass268<=1&&ActorMapDeathSource(a)&&
    a->dobj.present&&s->topology&&a->dobj.summary.topologySerial==s->topology&&
    ActorReserveOwnerCurrent(s->record,p->generation);
}
static int ActorLocomotionAnimationScope(const cod1ActorRecord_t*a,const GscActorControllerRequest*q){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(cod1GenericMapOwner.program)
  return GscMapControllerSource(q->locomotion_source)&&
   ActorLocomotionControllerCurrent(a,q->actor_serial)&&m->currentSource==q->locomotion_source&&
   m->selectionSerial&&m->lastSelectionFrame==q->frame_generation&&!m->resumed4&&
   (G_Cod1ActorReserveSettled()?m->nativeClass268==a->mapPath.kind:ActorMapReservedMain(a,q))&&
   a->mapPath.frame==q->frame_generation&&
   a->mapPath.source==m->currentSource&&(a->mapPath.goal==a->goal.assignment||ActorMapHeldTravelGoal(a));
 return (q->locomotion_source==1||q->locomotion_source==2)&&
  ActorLocomotionControllerCurrent(a,q->actor_serial)&&m->currentSource==q->locomotion_source&&
  m->selectionSerial&&m->lastSelectionFrame==q->frame_generation&&m->nativeClass268==1;
}
static int ActorLocomotionState(void*ctx,int phase,int state,int related,int*out){
 cod1ActorRecord_t*a=ctx;(void)related;
 if(!out)return 0;
 /* 5A360 resumes from 8 without running combat entry again. The
  * temporary point claimed by 5A520 belongs to action 211, including
  * its stop MAIN. Only the next search decision may relinquish it. */
 if((state==4||(state==1&&a->combat.active&&related==COD1_CRITICAL_STATE&&ActorCoverBinding(a))||
    (state==2&&a->combat.active&&related==COD1_CRITICAL_STATE&&
     a->sentientIndex<COD1_SENTIENT_CAPACITY&&
     (!cod1Sentients[a->sentientIndex].rawGoal.node0040||
      (a->turretMount.currentStack[0]==2&&a->scriptedController.timer28==211&&
       !a->combat.coverRoot&&a->combat.receipt==a->goalGraphReceipt&&ActorCoverBinding(a)))))&&
    (phase==COD1_ACTOR_STATE_SUSPEND||phase==COD1_ACTOR_STATE_RESUME)){*out=0;return 1;}
 if(state==8){
  if(phase==COD1_ACTOR_STATE_ENTER||phase==COD1_ACTOR_STATE_RESUME)a->scriptedController.criticalEnteredMs=level.time;
  else if(phase!=COD1_ACTOR_STATE_EXIT&&phase!=COD1_ACTOR_STATE_SUSPEND)return 0;
  *out=0;return 1;
 }
 return 0;
}
static void ActorMapSelectCategory(cod1ActorRecord_t*a,int critical){
 ActorSelectCategory(a,a->mapPath.category,(unsigned char)a->mapPath.kind,
    critical&&!ActorMapHeldTravelGoal(a));
}
static int ActorLocomotionSelect(const GscActorControllerRequest*input,GscActorControllerSelection*out,
 char*error,size_t cap,int(*current)(void*),void*ctx,const GscMainReplacementService*service){
 C1ControllerOperation*o=&cod1ControllerOperation;cod1ActorRecord_t*a;cod1ActorScriptedController_t*m;
 cod1ActorActualState_t actual;cod1ActorCriticalState_t queue;cod1ActorStateCallbacks_t cb;
 GscActorControllerSelection result;int source,changed,critical,category,ok=0;uint64_t selection;
 const char*stage="controller ownership";
 if(!input||!out||!current||(input->locomotion_source!=-1&&!GscMapControllerSource(input->locomotion_source))||
    !ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)||ActorOverlap(input,sizeof(*input),out,sizeof(*out)))return 0;
 if(!ActorControllerBegin(input,sizeof(*input),C1CTRL_SELECT,&input->entity,input->now_ms,current,ctx))return 0;
 a=o->stage;m=&a->scriptedController;
 /* The staged copy cannot index allocation tables. Validate that part on the
  * captured canonical owner before consuming any queued command. */
 if((input->locomotion_source==GSC_MAP_CUSTOM?!ActorCustomDomain(o,a):
      !ActorLocomotionControllerCurrent(cod1Actors+o->lease.actorIndex,input->actor_serial))||
    input->actor_serial!=o->lease.serial||m->runtime!=input->runtime_identity||m->catalog!=input->catalog_identity||
    !ActorControllerClosedFrame(o)||a->scriptStateBusy||!C1AST14_State(&a->scriptState))goto done;
 stage="route and frame";
 if((o->map.bank.program?!ActorMapRouteDomain(o,a):
      (input->locomotion_source>2||m->currentSource<0||m->currentSource>2))||
    (m->force250&&(!o->map.bank.program||input->locomotion_source!=GSC_MAP_PAIN))||m->selectionSerial==UINT64_MAX||
    (m->lastSelectionFrame>=input->frame_generation&&
      !(o->map.bank.program&&m->resumed4&&m->lastSelectionFrame==input->frame_generation))||m->revision>=UINT64_MAX-2)goto done;
 if(input->locomotion_source==GSC_MAP_CUSTOM){
  stage="custom state queue";
  if(!service||!service->run||!ActorCustomConsume(o))goto done;
  source=GSC_MAP_CUSTOM;
  ActorSelectCategory(a,4,1,a->turretMount.currentTop==2);
 }else{
 stage="state queue";
 ActorControllerActualRead(a,&actual);queue=ActorStateQueueKernel(a);
 cb.context=a;cb.invoke=ActorLocomotionState;
 if(!Cod1ActorStateConsume(&actual,&queue,o->now,&cb)||actual.stack[0]!=(input->locomotion_source==GSC_MAP_DEATH?6:
    (GscMapTurretSource(input->locomotion_source)||
     (input->locomotion_source==GSC_MAP_PAIN&&a->turretMount.currentStack[0]==3))?3:a->combat.active?(a->turretMount.currentStack[0]==1?1:2):4)||
    (GscMapTraverseSource(input->locomotion_source)?(actual.top!=1||actual.stack[1]!=11):
     input->locomotion_source==GSC_MAP_PAIN?(actual.top!=1||actual.stack[1]!=7):
      (actual.top!=0&&(actual.top!=1||actual.stack[1]!=8)&&
       !(actual.top==2&&actual.stack[1]==7&&actual.stack[2]==8&&o->map.bank.program&&
         ActorMapPainCritical(a)))))goto done;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 stage="source category";
 critical=actual.top>0&&actual.stack[actual.top]==COD1_CRITICAL_STATE;
 source=input->locomotion_source;
 if(source==-1){if(!critical||!m->currentSource)goto done;source=m->currentSource;}
 else if(critical&&m->currentSource&&source!=m->currentSource)goto done;
 category=critical?(int)a->defaults.allocation.cell025c:(source==1?7:1);if(!category)goto done;
 if(o->map.bank.program)ActorMapSelectCategory(a,critical);
 else ActorSelectCategory(a,(uint32_t)category,1,critical);
 }
 stage="previous MAIN";
 changed=m->force250||m->currentSource!=source;selection=m->selectionSerial;
 if(changed){
  if((selection!=0)!=!!(service&&service->run))goto done;
  if(service&&(!ActorControllerReplacement(service,0,selection,o)||!ActorControllerCurrent(o)))goto done;
   /* 570D0 has already applied the mode of the outgoing cover MAIN.
    * Pin it before clearing +264. Keep the newly selected route. */
   if(o->map.bank.program&&selection&&!critical&&
      m->currentSource>=GSC_MAP_COVER_FIRST&&m->currentSource<=GSC_MAP_COVER_LAST&&
      (a->nativeMode264==4||a->nativeMode264==6)&&m->requestedCategory260==a->nativeMode264){
    a->mapPath.motionReturn.selection=selection;
    a->mapPath.motionReturn.frame=input->frame_generation;
    a->mapPath.motionReturn.mode=a->nativeMode264;
    a->mapPath.motionReturn.source=m->currentSource;
   }
   m->force250=0;a->defaults.allocation.cell0134=0;
  a->nativeInteraction1170=0;a->nativeMode264=0;a->nativeData.entity.nativeEntityFlags&=~UINT32_C(0x10000);
  ++m->revision;cod1Actors[o->lease.actorIndex]=*a;*o->before=*a;
  stage="killanimscript";
  if(service&&(!ActorControllerReplacement(service,1,selection,o)||!ActorControllerCurrent(o)))goto done;
  stage="script state";
  if(!C1AST14_MainSelected(&a->scriptState))goto done;
  if(!selection&&o->map.bank.program){
   a->mapPath.directInit=m->initTask;a->mapPath.directTree=o->treeOwnerIdentity;
  }
  /* POP still uses the retired route's lower index until the ordinary
   * selection has actually replaced the scripted MAIN. */
  if(o->map.bank.program&&(m->currentSource==4||
     (m->currentSource==GSC_MAP_CUSTOM&&source==GSC_MAP_DEATH)))
   memset(&a->mapPath.push,0,sizeof(a->mapPath.push));
  if(source==GSC_MAP_CUSTOM&&!ActorCustomNodeSelected(a))goto done;
  m->currentSource=source;m->selectionSerial=selection+1;m->resumed4=0;
 }else if(!selection||!service||!service->run)goto done;
 stage="publish selection";
 ActorFinishCategory(a);m->lastSelectionFrame=input->frame_generation;++m->revision;
 memset(&result,0,sizeof(result));result.certificate.owner=o->lease.entity;result.certificate.serial=o->lease.serial;
 result.certificate.current=ActorInheritedCertificate;result.selection_serial=m->selectionSerial;result.source_changed=changed;
 if(!ActorControllerCurrent(o))goto done;cod1Actors[o->lease.actorIndex]=*a;*out=result;ok=1;
done:
 if(!ok&&o->map.bank.program){
  if(error&&cap)snprintf(error,cap,"%s for actor %u/%u (%d -> %d)",stage,o->lease.entity.slot,
     o->lease.entity.generation,cod1ControllerWorkspace.before.scriptedController.currentSource,o->q.step.locomotion_source);
  G_Printf("[map route] select refused owner=%u tick=%d old=%d frame=%llu selected=%llu revision=%llu path=%d next=%d stage=%s\n",
   o->lease.entity.slot,o->now,cod1ControllerWorkspace.before.scriptedController.currentSource,o->q.step.frame_generation,m->lastSelectionFrame,
   m->revision,C1PFShort((const unsigned char*)a->defaults.pathWords,0x380),o->q.step.locomotion_source,stage);
 }
 ActorControllerEnd();return ok;
}
