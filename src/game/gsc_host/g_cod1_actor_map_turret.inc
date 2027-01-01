/* Map Actor state 3 shares the selected human tree with movement and
 * combat. Its weapon has its own linked MAIN and gun animation clock. */

/* 6BCD0 writes only the opposite team's +814 deadlines. Pin the
 * physical members before releasing a claim. A reused slot may retain
 * earlier observations, but is never assigned their old live binding. */
static int ActorMapTurretOrders(const cod1ActorLease_t*l,uint64_t*out){
 static const unsigned opponent[5]={0,2,1,0,0};
 c1per14ScanCell_t cells[C1PER14_SLOTS];
 unsigned team,from=0;
 uint64_t mask=0;
 int i;
 if(!out||C1PER14_SLOTS>64||!ActorPerceptionTailTeam(l,&team))return 0;
 if(opponent[team]){
  if(!ActorPerceptionPoolRead(cells))return 0;
  while((i=C1PER14_Scan(cells,from,UINT32_C(1)<<opponent[team]))>=0){
   cod1ActorLease_t target;
   if(!ActorPerceptionMemberLease(cod1Sentients+i,&target)||
      !ActorVisibilityBinding(cod1Actors+l->actorIndex,&target))return 0;
   mask|=UINT64_C(1)<<i;from=(unsigned)i+1;
  }
  if(i!=C1PER14_NONE)return 0;
 }
 *out=mask;return 1;
}
/* Synchronous GAME commit after the scan. No script or world query
 * may separate the two parts. Change the same word in the retirement
 * witness only when its existing bytes passed ActorVisibilityBinding. */
static void ActorMapTurretResetOrders(const cod1ActorLease_t*l,uint64_t mask){
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 for(unsigned i=0;i<C1PER14_SLOTS;i++)if(mask&(UINT64_C(1)<<i)){
  if(!a->observations.row[i].word[7])continue;
  if(!a->observationTargets[i].serial)cod1History[l->actorIndex][i].tail[6]=0;
  a->observations.row[i].word[7]=0;
 }
}

static int ActorMapTurretEnter(void*ctx,int phase,int state,int related,int*out){
 C1MapEngagement*c=ctx;
 if(!out)return 0;
 *out=0;
 /* 58C70, 5A2E0 and 652E0 relinquish the actual +40 claim. */
 if(phase==COD1_ACTOR_STATE_EXIT&&(state==1||state==2||state==4)&&related==3)
  return ActorMapReleaseClaim(c);
 return phase==COD1_ACTOR_STATE_ENTER&&state==3&&(related==1||related==2||related==4)&&
   !c->member->rawGoal.node0040&&!c->member->claimGraph&&!c->actor->turretMount.claimedNode40;
}
/* 4DEA0 queues a replacement. 4DC40 performs the old EXIT and the new
 * ENTER together. Preflight link, path, observations and state before
 * allowing the callback to release an owned cover node. */
static int ActorMapTurretStart(C1MapEngagement*c,C1TRecord*r,int source,int resume){
 const cod1ActorLease_t*l=c->owner;
 cod1ActorRecord_t*a=c->actor;
 cod1ActorTurretMount_t next=a->turretMount;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t callbacks={c,ActorMapTurretEnter};
 c1ttConfig_t config=r->config;
 unsigned char path[C1PF_BYTES];
 uint64_t orders;
 ActorControllerActualRead(a,&actual);
 config.minYaw=-r->arc[1];config.maxYaw=r->arc[0];
 if(!GscMapTurretSource(source)||!m->revision||m->revision>=UINT64_MAX-3||
    next.mounted||next.occupiedGun.epoch||next.pendingOwnerNotify||next.pendingStateNotify||
    next.pendingStand||!next.claimedNode40Known||r->actor.epoch||r->pendingStateNotify||
    !ActorRefEqual(&r->owner,&next.requestedGun)||!C1TT_Config(&config)||!C1TT_State(&r->tracking)||
    actual.top||queue.top||queue.command_count||queue.stack[0]!=actual.stack[0]||
    !TurretMountRelative(&next,&l->entity,&r->owner)||
    !ActorMapRetirePath(a,g_entities[l->entity.slot].r.currentOrigin,path)||
    !ActorMapTurretOrders(l,&orders)||!ActorMapPathOwner(c->operation))return 0;
 if(resume){
  if(actual.stack[0]!=3||m->currentSource!=GSC_MAP_PAIN||a->mapPath.source!=GSC_MAP_PAIN||
     !m->selectionSerial||m->lastSelectionFrame!=a->mapPath.frame||a->combat.active||
     next.claimedNode40||c->member->rawGoal.node0040||c->member->claimGraph)return 0;
 }else{
  if(!ActorMapOrdinaryStack(a)||(actual.stack[0]!=1&&actual.stack[0]!=2&&actual.stack[0]!=4)||
     !Cod1ActorCriticalAppend(&queue,1,3))return 0;
  queue.stack[0]=3;
  if(!Cod1ActorStateConsume(&actual,&queue,c->now,&callbacks)||actual.top||actual.stack[0]!=3||
     queue.top||queue.stack[0]!=3||queue.command_count)return 0;
 }
 /* 6BD50. No intervening GSC execution. The ordinary SELECT below
  * owns the MAIN, so the training startStand callback is not used. */
 next.occupiedGun=next.requestedGun;next.mounted=1;next.claimedNode40=0;
 next.pendingOwnerNotify=1;next.pendingStateNotify=r->tracking.trackingState!=0;
 a->turretMount=next;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 a->combat.active=0;memset(&a->combat.enemy,0,sizeof(a->combat.enemy));
 r->actor=l->entity;r->tracking.trackingState=0;
 r->tracking.flags=(r->tracking.flags&~(resume?0xe8u:0xf8u))|0x100u;
 if(!resume)memset(&r->attacker58,0,sizeof(r->attacker58));
 r->config=config;
 ActorMapTurretResetOrders(l,orders);
 ActorMapRetireCommit(a,path);
 a->turretAnim11B4=0;a->turretAnimRuntime=a->turretAnimCatalog=0;
 a->mapTurret.gun=r->owner;a->mapTurret.source=source;
 a->mapTurret.program=c->operation->frame.request.binding.bank.program;
 a->mapPath.source=source;a->mapPath.category=7;a->mapPath.kind=0;
 a->mapPath.goal=a->goal.assignment;
 if(!resume)++m->revision;
 return 1;
}
/* Session notifications queue waiters. Consume each pending bit before
 * entry and recheck both allocations, the gun record and the Actor copy
 * on return. No direct thread start and no repeated notification on a
 * later state-3 visit. */
static int ActorMapTurretEvents(C1MapEngagement*c,C1TRecord*r,char*error,size_t cap){
 C1MapPathOperation*op=c->operation;
 cod1ActorTurretMount_t*t=&c->actor->turretMount;
 while(t->pendingOwnerNotify||t->pendingStateNotify){
  int owner=t->pendingOwnerNotify!=0,awakened=0,ok;
  C1TRecord gun=*r;
  GscEntityRef ref=r->owner;
  if(!ActorMapMountedPhysical(c->owner)||!ActorMapPathOwner(op))return 0;
  if(owner)t->pendingOwnerNotify=0;else t->pendingStateNotify=0;
  op->actor=*c->actor;op->sentient=*c->member;
  ok=gsc_session_notify_entity(c->session,c->id,&ref,
         owner?"turretownerchange":"turretstatechange",&awakened,error,cap);
  if(!ActorMapPathPlanning(op)||!ActorMapMountedPhysical(c->owner)||
     TurretFind(&ref)!=r||memcmp(&gun,r,sizeof(gun)))return 0;
  if(!ok){
   if(owner)t->pendingOwnerNotify=1;else t->pendingStateNotify=1;
   return 0;
  }
 }
 return !t->pendingStand;
}
/* While 6CF50 performs its observation the old MAIN still owns the
 * previous frame. Only this invocation can bridge the old selection
 * and the mounted stacks before SELECT has replaced that MAIN. */
static int ActorMapTurretSightSame(const C1MapPathOperation*op,const cod1ActorLease_t*l,
                                   const cod1ActorRecord_t*a,uint64_t graph){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const GscActorControllerPrefixRun*run=op->returned;
 if(!ActorMapTurretStack(a)||!ActorMapMountedPhysical(l)||!ActorMapSightGoal(l,a,graph)||
    op->mount.key!=a->mapTurret.source||m->selectionSerial!=op->mount.selection||
    m->currentSource!=op->mount.previous||m->force250||a->mapPath.goal>a->goal.assignment)return 0;
 if(op->firstInit)return !run&&m->initTask==op->firstInit&&!a->mapPath.frame&&
   ActorMapNewController(a,l,op->frame.request.binding.bank.program);
 if(!m->selectionSerial||!m->lastSelectionFrame||m->lastSelectionFrame>=op->frame.request.generation)return 0;
 if(run)return !memcmp(run,&op->completion,sizeof(*run))&&m->resumed4&&m->currentSource==4&&
   run->frontier==GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD&&!run->record_present&&
   run->task_serial&&run->main_receipt&&run->actor_serial==l->serial&&
   run->selection_serial==m->selectionSerial&&ActorRefEqual(&run->entity,&l->entity)&&!a->mapPath.frame;
 return !m->resumed4&&a->mapPath.frame==m->lastSelectionFrame&&
    (GscMapOrdinarySource(m->currentSource)||m->currentSource==a->mapTurret.source);
}
/* The outgoing weapon MAIN remains selected until the replacement
 * animation is committed. A previous frame can identify that MAIN only
 * after this same operation has verified a real state-3 release. */
static int ActorMapPreviousTurret(const C1MapPathOperation*op,const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const cod1ActorTurretMount_t*t=&a->turretMount;
 return op&&op->releasedTurret&&op->releasedTurret==m->selectionSerial&&
   !op->returned&&!op->firstInit&&!op->mount.key&&
   !t->mounted&&!t->occupiedGun.epoch&&!t->requestedGun.epoch&&
   !t->pendingOwnerNotify&&!t->pendingStateNotify&&!t->pendingStand&&
   GscMapTurretSource(a->mapTurret.source)&&
   a->mapTurret.program==op->frame.request.binding.bank.program&&
   a->mapTurret.gun.epoch==a->owner.epoch&&a->mapTurret.gun.generation&&
   m->lastSelectionFrame&&!m->force250&&
   (op->customSelection?
     (op->customSelection==m->selectionSerial&&m->currentSource==GSC_MAP_CUSTOM&&
      m->lastSelectionFrame==op->frame.request.generation&&m->resumed4&&ActorCustomResumeOwner(a)):
     ((a->mapTurret.source==m->currentSource||m->currentSource==GSC_MAP_PAIN)&&
      m->lastSelectionFrame<op->frame.request.generation&&!m->resumed4));
}
static int ActorMapTurretLeaveState(void*ctx,int phase,int state,int related,int*out){
 C1MapEngagement*c=ctx;
 cod1ActorRecord_t*a=c->actor;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!out||!ActorMapPreviousTurret(c->operation,a))return 0;
 *out=0;
 if(phase==COD1_ACTOR_STATE_EXIT)return state==3&&
   related==(c->member->enemy.epoch?2:4)&&!c->member->rawGoal.node0040;
 if(phase!=COD1_ACTOR_STATE_ENTER)return 0;
 if(state==2||state==1)return ActorMapEnterCombat(c,phase,state,related,out);
 if(state!=4||related!=3||c->member->enemy.epoch||c->now>INT_MAX-2000||
    !ActorMapClearPath(a,g_entities[c->owner->entity.slot].r.currentOrigin))return 0;
 /* 65270. The write of now+2000 supersedes the normal timer34. */
 ActorMapCombatTimer(m,c->now,500);m->timer34=c->now+2000;
 return 1;
}
/* 6CF97 and 6D146 choose the destination before the next observation.
 * StopUseTurret has already sent the owner change. It is valid for a
 * different Actor to have acquired the released gun in the meantime. */
static int ActorMapTurretLeave(C1MapEngagement*c){
 C1MapPathOperation*op=c->operation;
 cod1ActorRecord_t*a=c->actor;
 cod1ActorTurretMount_t*t=&a->turretMount;
 const cod1SentientRecord_t*s=c->member;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t callbacks={c,ActorMapTurretLeaveState};
 int next=s->enemy.epoch?2:4;
 if((op->customSelection?
     (t->currentStack[0]!=3||!ActorCustomReturned(a,op->frame.request.generation)):
     !ActorMapTurretStack(a))||t->mounted||!s->enemyKnown||s->rawGoal.node0040||
    s->claimGraph||t->claimedNode40||a->combat.active||m->revision==UINT64_MAX||
    !m->revision||op->releasedTurret||!ActorMapPathOwner(op)||
    (next==2&&(!ActorMapCombatOrder(a,s)||c->now>INT_MAX-550))||
    (next==4&&c->now>INT_MAX-2000)||!Cod1ActorCriticalAppend(&queue,1,next))return 0;
 ActorControllerActualRead(a,&actual);queue.stack[0]=next;
 /* A second request before this Think is cleared at 6CF9A. It is not
  * permission to transfer a live physical link across weapons. */
 memset(&t->requestedGun,0,sizeof(t->requestedGun));
 op->releasedTurret=m->selectionSerial;
 op->actor=*a;op->sentient=*s;
 if(!ActorMapPreviousTurret(op,a)||!ActorMapPathPlanning(op)||
    !Cod1ActorStateConsume(&actual,&queue,c->now,&callbacks)||actual.top||queue.top||
    queue.command_count||actual.stack[0]!=queue.stack[0]||
    actual.stack[0]!=(next==2&&c->choice.kind?1:next)||a->combat.active!=(next==2))return 0;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 ++m->revision;
 return ActorMapOrdinaryStack(a);
}
/* 6D141 performs a physical release when +8 bit 7 has been set by
 * the weapon. This event belongs to GAME, unlike the script command. */
static int ActorMapTurretDrop(C1MapEngagement*c,C1TRecord*r,char*error,size_t cap){
 C1MapPathOperation*op=c->operation;
 GscTurretReply reply={0};
 C1TRecord after;
 int awakened=0;
 if(!ActorMapMountedPhysical(c->owner)||
    !(c->actor->alive?ActorMapTurretStack(c->actor):ActorMapGunnerDeath(c->actor))||
    !TurretActorStop(c->owner,c->now,&reply)||reply.kind!=GSC_TURRET_RESULT_OWNER_RELEASED||
    !ActorRefEqual(&reply.entity,&r->owner)||r->actor.epoch||!ActorMapPathOwner(op))return 0;
 op->actor=*c->actor;op->sentient=*c->member;after=*r;
 return gsc_session_notify_entity(c->session,c->id,&reply.entity,"turretownerchange",&awakened,error,cap)&&
    ActorMapPathPlanning(op)&&TurretFind(&reply.entity)==r&&!memcmp(r,&after,sizeof(after));
}
/* 6BF00 releases an occupied gun on the way to state 6. The last
 * controller note can also have stopped using it before this visit. */
static int ActorMapTurretDeathExit(C1MapEngagement*c,char*error,size_t cap){
 cod1ActorRecord_t*a=c->actor;
 cod1ActorTurretMount_t*t=&a->turretMount;
 C1TRecord*r;
 if(!ActorMapGunnerDeath(a)||t->currentStack[0]!=3||
    c->member->rawGoal.node0040||c->member->claimGraph||!ActorMapPathOwner(c->operation))return 0;
 if(t->mounted){
  r=TurretFind(&t->occupiedGun);
  if(!r||!ActorMapTurretDrop(c,r,error,cap))return 0;
 }else memset(&t->requestedGun,0,sizeof(t->requestedGun));
 return !t->mounted&&!t->occupiedGun.epoch&&!t->requestedGun.epoch&&ActorMapGunnerDeath(a);
}
/* 5C700 calls EXIT3 on SUSPEND. Unlike StopUseTurret it preserves
 * +11B0. The POP after pain invokes START3 again through 5C720. */
static int ActorMapTurretPain(C1MapOverlay*p,int phase,int state,int related,int*out){
 C1MapEngagement*c=&p->combat;
 cod1ActorRecord_t*a=c->actor;
 cod1ActorTurretMount_t*t=&a->turretMount;
 C1MapPathOperation*op=c->operation;
 C1TRecord*r=NULL;
 GscEntityRef ref=t->requestedGun;
 if(!out)return 0;
 *out=0;
 if(op->releasedTurret)return ActorMapTurretLeaveState(c,phase,state,related,out);
 if(state!=3||related!=7||!ActorMapTurretStack(a))return 0;
 if(ref.epoch){
  if(!(r=TurretFind(&ref))||!G_Cod1EntitySameAllocation(&ref))return 0;
 }
 if(phase==COD1_ACTOR_STATE_SUSPEND){
  if(t->mounted){
   if(!r||!ActorMapTurretDrop(c,r,p->error,p->cap))return 0;
   t->requestedGun=ref;
  }
  return !t->mounted&&!t->occupiedGun.epoch;
 }
 if(phase!=COD1_ACTOR_STATE_RESUME||t->mounted||t->occupiedGun.epoch||
    !ActorMapPainSource(a)||a->scriptedController.currentSource!=GSC_MAP_PAIN||
    !c->member->enemyKnown)return 0;
 if(r&&!r->actor.epoch)return 1;
 if(r){
  GscEntityRef other;
  if(!TurretMountOwnerCurrent(r,c->now,&other)||ActorRefEqual(&other,&c->owner->entity))return 0;
 }
 /* 6BE22. No available gun. Return the base replacement to the actual
  * consumer, which runs EXIT3 before it attempts ENTER2/4. */
 if(c->member->enemy.epoch&&!ActorMapCombatOrder(a,c->member))return 0;
 memset(&t->requestedGun,0,sizeof(t->requestedGun));
 op->releasedTurret=a->scriptedController.selectionSerial;
 op->actor=*a;op->sentient=*c->member;
 *out=c->member->enemy.epoch?2:4;
 return ActorMapPreviousTurret(op,a)&&ActorMapPathPlanning(op);
}
/* Only a successful POP to 3 reaches this body. Both stacks must be
 * visible before the gun can publish an owner change. */
static int ActorMapTurretResume(C1MapOverlay*p){
 C1MapEngagement*c=&p->combat;
 cod1ActorRecord_t*a=c->actor;
 C1TRecord*r;
 char module[128];
 int source;
 if(c->operation->releasedTurret||!ActorMapPathOwner(c->operation)||
    !ActorLeaseValid(c->owner)||!TurretMapGunSelected()||!ActorMapRouteGoal(c->owner,a)||
    !(r=TurretFind(&a->turretMount.requestedGun))||!TurretRecordModule(r,module,sizeof(module)))return 0;
 source=gsc_session_map_turret_source(c->session,c->id,c->owner->entity.epoch,module);
 return GscMapTurretSource(source)&&ActorMapTurretStart(c,r,source,1)&&
    ActorMapTurretEvents(c,r,p->error,p->cap)&&ActorMapTurretStack(a);
}
/* 590D7 / 5B347 / 65373. Hazards take priority over a pending
 * request. A gun acquired earlier in the frame cancels the later
 * request without suppressing the loser's normal Think. */
static int ActorMapTurretVisit(C1MapEngagement*c,const GscActorControllerPrefixRun*run,
                               int*selected,char*error,size_t cap){
 const cod1ActorLease_t*l=c->owner;
 cod1ActorRecord_t*a=c->actor;
 cod1ActorTurretMount_t*t=&a->turretMount;
 C1MapPathOperation*op=c->operation;
 cod1ActorLease_t lease;
 C1TRecord*r;
 char module[128];
 int source;
 *selected=0;
 if(!op||!c->session||!c->id||c->id!=op->frame.request.binding.bank.id||
    c->now!=level.time||op->frame.request.now!=c->now||cod1TurretMountBusyEpoch||
    !TurretMapGunSelected()||memcmp(l,&op->frame.clock.owner.lease,sizeof(*l))||
    !TurretMountLease(&l->entity,&lease)||memcmp(l,&lease,sizeof(lease))||
    a!=cod1Actors+l->actorIndex||c->member!=cod1Sentients+l->sentientIndex||
    t->currentTop||a->critical.top||a->critical.command_count||!t->blocker1164Known||
    !ActorMapPathOwner(op)||!ActorMapRouteGoal(l,a))return 0;
 if(t->currentStack[0]==3&&!t->mounted)return !run&&ActorMapTurretLeave(c);
 /* An existing gunner can see a live free-flying grenade between
  * broadcasts. The observation does not grant a mount or change the
  * owner. Validate the gun and its physical binding below as usual. */
 if(t->blocker1164)return 0;
 if(a->grenade1164.epoch){
  GscEntityRef live;
  if(!t->mounted||t->currentStack[0]!=3||
     !G_Cod1EntitySameAllocation(&a->grenade1164)||
     !G_Cod1NativeGrenadeFrameRef(g_entities+a->grenade1164.slot,&live)||
     !ActorRefEqual(&live,&a->grenade1164)||cod1EntityLinks[live.slot].parent.epoch)return 0;
 }else if(a->grenade1164.slot||a->grenade1164.generation)return 0;
 if(!t->requestedGun.epoch||!(r=TurretFind(&t->requestedGun))||
    !G_Cod1EntitySameAllocation(&r->owner)||!ActorRefEqual(&r->owner,&t->requestedGun))return 0;
 if(!t->mounted&&r->actor.epoch){
  GscEntityRef other;
  if(t->currentStack[0]==3||!TurretMountOwnerCurrent(r,c->now,&other)||ActorRefEqual(&other,&l->entity))return 0;
  memset(&t->requestedGun,0,sizeof(t->requestedGun));return 1;
 }
 if(!TurretRecordModule(r,module,sizeof(module)))return 0;
 source=gsc_session_map_turret_source(c->session,c->id,l->entity.epoch,module);
 if(!GscMapTurretSource(source)||!ActorMapPathOwner(op))return 0;
 if(!t->mounted){
  if(!ActorMapTurretStart(c,r,source,0))return 0;
 }else if(!ActorMapMountedPhysical(l)||!ActorRefEqual(&a->mapTurret.gun,&r->owner)||
          a->mapTurret.source!=source||a->mapTurret.program!=op->frame.request.binding.bank.program)return 0;
 if(!ActorMapTurretEvents(c,r,error,cap)||!ActorMapTurretStack(a))return 0;
 if(r->tracking.flags&0x80u)return !run&&ActorMapTurretDrop(c,r,error,cap)&&ActorMapTurretLeave(c);
 if(a->favoriteEnemy10f8.epoch){
  cod1ActorLease_t target;
  if(!SentientLeaseForEntity(&a->favoriteEnemy10f8,&target)||!ActorVisibilityBinding(a,&target)||
     !ActorObservationWriteBody(l,cod1Sentients+target.sentientIndex,&target))return 0;
 }
 if(run){op->returned=run;op->completion=*run;}
 op->mount.key=source;op->mount.previous=a->scriptedController.currentSource;
 op->mount.selection=a->scriptedController.selectionSerial;
 if(!ActorMapPathObserve(op,error,cap)||!ActorMapMountedPhysical(l)||
    !ActorMapPathPlanning(op)||!ActorMapTurretStack(a))return 0;
 a->mapPath.goal=a->goal.assignment;
 a->mapPath.frame=op->frame.request.generation;
 *selected=1;return 1;
}
