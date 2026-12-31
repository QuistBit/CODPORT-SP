/* This private caller is available only in the tail of the synchronously
 * held UPDATE that published this very record. It cannot certify INIT, a
 * later frame, a replacement task or a copied request. No global capability. */
struct C1MapPerception {
 C1ControllerOperation *owner;
 C1MapPathOperation *path;
 C1ControllerOperation seal;
 C1ControllerNotes notes;
};
/* A held claim survives cantAttackFromCover until EXIT1. Validate the
 * physical ledger even when the last firing arc has already expired. */
static int ActorMapHeldCover(int now,const cod1ActorLease_t*l,const cod1ActorRecord_t*a,C1AC14Node*n){
 const cod1ActorTurretMount_t*t=&a->turretMount;
 return t->initialized&&t->serial==l->serial&&!t->mounted&&!t->requestedGun.epoch&&
    !t->occupiedGun.epoch&&!t->pendingOwnerNotify&&!t->pendingStateNotify&&!t->pendingStand&&
    t->blocker1164Known&&!t->blocker1164&&!a->motion.active&&!a->pathPlanning&&
    t->currentStack[0]==1&&ActorClaimRead(l,now,n)&&C1AC14Valid(n);
}
/* A timed scripted MAIN may return straight into combat. ENTER can
 * also choose a physical cover node before the second sight pass. At
 * that point there is still no previous locomotion MAIN to validate. */
static int ActorMapCoverReceipt(int now,const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const float*origin=g_entities[l->entity.slot].r.currentOrigin;
 const int action=a->scriptedController.timer28;
 C1AC14Node n;
 if(a->critical.top||a->critical.stack[0]!=1||a->critical.command_count||
    !GscMapCoverSource(a->combat.coverRoot)||!ActorMapHeldCover(now,l,a,&n))return 0;
 if(action==100)return ActorMapCoverPath(a,origin,&n);
 return action==101&&ActorMapAtCover(origin,&n);
}
/* 58E10 can run from the outgoing MAIN after SELECT. The next state
 * visit consumes a real SET(2) or evaluates travel to the new claim.
 * Neither case changes what the previous pose was allowed to do. */
static int ActorMapPendingCoverTransition(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const int source=a->mapPath.source;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 C1AC14Node held;
 if(!a->combat.active||!a->goalGraphReceipt||a->combat.receipt!=a->goalGraphReceipt||
    a->turretMount.currentTop||source<GSC_MAP_COVER_FIRST||source>GSC_MAP_COVER_LAST||
    a->mapPath.kind!=1||a->mapPath.category<2||a->mapPath.category>7||
    a->defaults.allocation.cell0120!=1||!a->mapPath.frame||!a->mapPath.goal||
    a->mapPath.goal!=a->goal.assignment)return 0;
 if(a->scriptedController.timer28==101){
  /* A failed last shot clears the arc and queues the return to exposed
   * combat, retaining the physical reservation until the state consumer.
   * This receipt admits readiness only. It cannot authorize firing,
   * movement or the second sight pass on a retired cover source. */
  return !a->combat.coverRoot&&!a->pathGraphReceipt&&!C1PFWord(p,0x380)&&
     ActorMapCoverExitQueued(a)&&ActorMapHeldCover(level.time,l,a,&held);
 }
 return a->scriptedController.timer28==100&&C1PFShort(p,0x380)>0&&
    ActorMapCoverReceipt(level.time,l,a);
}
static int ActorMapCombatReturnSame(const C1MapPathOperation*c,const cod1ActorLease_t*l,
                                    const cod1ActorRecord_t*a,uint64_t graph){
 const GscActorControllerPrefixRun*run=c->returned;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return run&&!memcmp(run,&c->completion,sizeof(*run))&&
   run->frontier==GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD&&!run->record_present&&
   run->task_serial&&run->main_receipt&&run->actor_serial==l->serial&&
   ActorRefEqual(&l->entity,&run->entity)&&run->selection_serial==m->selectionSerial&&
   m->selectionSerial&&m->lastSelectionFrame&&m->lastSelectionFrame<c->frame.request.generation&&
   m->resumed4&&m->currentSource==4&&!m->force250&&
   !a->turretMount.currentTop&&!a->mapPath.frame&&!a->mapPath.goal&&a->goal.assignment&&
   /* The 65320 sight decision precedes SET 2. Require the exact
    * released MAIN even when this is the first target query. */
   (!a->combat.active?(!graph&&ActorMapResumedOwner(l,a,run,c->frame.request.generation)):
    a->turretMount.currentStack[0]==2?ActorControllerUnrouted(a):
    (graph?ActorCoverBinding(a):ActorMapCoverReceipt(c->frame.request.now,l,a)))&&
   ActorMapSightGoal(l,a,graph);
}
static int ActorMapPathSightCheck(const C1MapPathOperation*c,uint64_t graph){
 const cod1ActorLease_t*l;
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 if(!c||cod1ControllerOperation.busy||cod1SpawnControllerScope.active||
    cod1PlacedControllerScope.active||cod1PlacedInitBusy||cod1FaceFrameOperation||
    cod1GenericOperation.busy||cod1NormalUpdate.busy||
    cod1ControllerProviderGate.parent||cod1ControllerProviderGate.pending||
    !ActorMapPathPlanning((void*)c))return 0;
 l=&c->frame.clock.owner.lease;
 a=cod1Actors+l->actorIndex;m=&a->scriptedController;
 if(c->customSelection){
  return !c->firstInit&&!c->returned&&!c->mount.key&&!c->traverseSelection&&!c->interrupt&&!c->cover&&
   ActorLeaseValid(l)&&(ActorCustomCurrent(a)||(m->resumed4&&ActorCustomResumeOwner(a)&&ActorMapControllerStack(a)))&&
   ActorLocomotionControllerCurrent(a,l->serial)&&
   m->selectionSerial==c->customSelection&&m->lastSelectionFrame==c->frame.request.generation&&
   (!graph||graph==a->goalGraphReceipt)&&ActorMapSightGoal(l,a,graph);
 }
 if(!ActorLeaseValid(l)||!a->alive||!ActorLocomotionControllerCurrent(a,l->serial)||
    !ActorMapControllerStack(a)||a->scriptedAux.record!=FRESH_AUX_EMPTY||
    (a->scriptedAux.link!=FRESH_LINK_UNATTACHED&&!ActorLinkedBaseCurrent(a)))return 0;
 if(graph&&graph!=a->goalGraphReceipt)return 0;
 if(c->mount.key)return ActorMapTurretSightSame(c,l,a,graph);
 if(a->turretMount.mounted)return 0;
 if(c->firstInit)return !c->returned&&c->firstInit==m->initTask&&
   !a->mapPath.frame&&!a->mapPath.source&&!a->mapPath.goal&&
   ActorMapNewController(a,l,c->frame.request.binding.bank.program)&&ActorMapSightGoal(l,a,graph);
 if(c->returned)return ActorMapCombatReturnSame(c,l,a,graph);
 return a->mapPath.frame&&a->mapPath.frame<c->frame.request.generation&&
   a->mapPath.goal&&a->mapPath.goal<=a->goal.assignment&&(a->goal.assigned||ActorMapSightGoal(l,a,graph))&&
   m->lastSelectionFrame==a->mapPath.frame&&m->currentSource==a->mapPath.source&&
   (GscMapOrdinarySource(m->currentSource)||ActorMapPreviousTurret(c,a)||ActorMapTraversalSight(c,a)||
    (m->force250&&ActorMapPainCurrent(a)&&a->turretMount.currentStack[0]==3&&
     m->currentSource==a->mapTurret.source&&ActorMapTurretStack(a)))&&
   m->selectionSerial&&m->nativeClass268==a->mapPath.kind&&
   !m->resumed4;
}
static int ActorMapPathSightSame(const C1MapPathOperation*c){
 return ActorMapPathSightCheck(c,0);
}
static const cod1ActorLease_t *ActorMapSenseLease(const C1MapPerception*p){
 return p->path?&p->path->frame.clock.owner.lease:&p->seal.lease;
}
static const cod1ActorBankOwner_t *ActorMapSenseBank(const C1MapPerception*p){
 return p->path?&p->path->frame.request.binding.bank:&p->seal.map.bank;
}
/* The perception snapshot includes the staged actor. A standalone
 * read must also validate the controller's live body and tree. Across
 * a provider call ActorControllerCurrent owns that part on both sides. */
static int ActorMapPerceptionSnapshot(const C1MapPerception*p){
 const C1ControllerOperation*o=&cod1ControllerOperation;
 if(p&&p->path)return !p->owner&&ActorMapPathSightSame(p->path);
 return p&&p->owner==o&&o->busy&&!o->checking&&!o->cancelled&&
  o->kind==C1CTRL_UPDATE&&o->map.bank.program&&o->recordPointerBefore&&
  o->recordBefore.present&&o->recordBefore.updated==o->now&&!o->expected&&
  !cod1SpawnControllerScope.active&&!cod1PlacedControllerScope.active&&!cod1PlacedInitBusy&&
  !cod1FaceFrameOperation&&!cod1GenericOperation.busy&&!cod1NormalUpdate.busy&&
  !cod1ControllerProviderGate.parent&&!cod1ControllerProviderGate.pending&&
  o->before&&o->stage&&ActorControllerHoldSame(o,&p->seal,&p->notes)&&
  R242ExactATRBytesEqual(o->before,o->stage,sizeof(*o->before));
}
static int ActorMapPerceptionSame(const C1MapPerception*p){
 return ActorMapPerceptionSnapshot(p)&&(p->path||ActorControllerScope(p->owner));
}
static int ActorMapPerceptionCurrent(const C1MapPerception*p){
 return ActorMapPerceptionSnapshot(p)&&(p->path||
   (ActorControllerCurrent(p->owner)&&ActorMapPerceptionSnapshot(p)));
}
/* All callbacks have returned. Mirror only the fields just published by
 * ActorSightStore and its binding. A different actor byte is a failure. */
static void ActorMapSightMirror(const C1MapPerception*p,const cod1ActorRecord_t*a,unsigned j,int goal){
 C1ControllerOperation*o=p->owner;
 if(p->path){
  cod1ActorRecord_t*d=&p->path->actor;
  d->observations.row[j]=a->observations.row[j];d->observationTargets[j]=a->observationTargets[j];
  if(goal){
   d->rawGoalCell07e4=a->rawGoalCell07e4;
   memcpy(d->goalObservationTail,a->goalObservationTail,3*sizeof(uint32_t));
  }
  return;
 }
 cod1ActorRecord_t*b=o->before,*s=o->stage;
 b->observations.row[j]=s->observations.row[j]=a->observations.row[j];
 b->observationTargets[j]=s->observationTargets[j]=a->observationTargets[j];
 if(goal){
  b->rawGoalCell07e4=s->rawGoalCell07e4=a->rawGoalCell07e4;
  memcpy(b->goalObservationTail,a->goalObservationTail,3*sizeof(uint32_t));
  memcpy(s->goalObservationTail,a->goalObservationTail,3*sizeof(uint32_t));
 }
}
typedef struct {
 const C1MapPerception*update;
 cod1ActorLease_t lease[2];
 C1SentientPosition point[2];
 cod1SentientRecord_t before[2];
 uint64_t graph;
 const char*failure;
 int now,frame;
} C1ThreatNodeRead;
C1EnemyNodeResult G_Cod1NodeThreatPair(uint64_t,int,const C1SentientPosition[2],C1NRTrace,void*);
static int ActorThreatPairSame(const C1ThreatNodeRead*q,uint64_t graph){
 const cod1ActorLease_t*l=q->lease;
 C1SentientPosition point[2]={{0}};
 unsigned i;
 if(cod1Sight||actorEnemyPair||q->now!=level.time||q->frame!=level.framenum||
    !cod1EntityReady||level.spawning||level.restarted||
    !q->before[0].enemyKnown||q->before[0].defaults.team!=2||q->before[1].defaults.team!=1||
    !ActorRefEqual(&q->before[0].enemy,&l[1].entity))return 0;
 for(i=0;i<2;i++){
  if(!ActorEnemyEndpoint(l+i,point+i)||
     memcmp(cod1Sentients+l[i].sentientIndex,q->before+i,sizeof(q->before[i])))return 0;
 }
 return ActorSameEndpoint(point,q->point)&&ActorSameEndpoint(point+1,q->point+1)&&
   ActorVisibilityBinding(cod1Actors+l->actorIndex,l+1)&&
   (q->update?((!graph?ActorMapPerceptionSame(q->update):
     q->update->path?(!q->update->owner&&ActorMapPathSightCheck(q->update->path,graph)):
     (q->update->owner&&ActorMapPerceptionSnapshot(q->update)&&
      ActorControllerScopeGraph(q->update->owner,graph)))&&
      ActorSameSenseOwner(l,ActorMapSenseLease(q->update))):
     cod1SpawnControllerScope.active&&
     ActorSameSenseOwner(l,&cod1SpawnControllerScope.lease)&&!cod1SpawnControllerScope.cancelled);
}
static int ActorThreatPairCurrent(const C1ThreatNodeRead*q){
 return ActorThreatPairSame(q,0)&&(q->update?ActorMapPerceptionCurrent(q->update):
    ActorThreatMapOwner(q->lease)==C1THREAT_INIT)&&ActorThreatPairSame(q,0);
}
static int ActorThreatPairTrace(void*ctx,const float*a,const float*mins,const float*maxs,
 const float*b,unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 /* The graph owns its busy flag during this callback. Validate the
  * sealed frame against that same publication, never an idle lookup. */
 C1ThreatNodeRead*q=ctx;
 if(!ActorThreatPairSame(q,q->graph))q->failure="node owners before trace";
 else if(!ActorRouteSight(NULL,a,mins,maxs,b,pass,pass2,mask,blocked))q->failure="node world trace";
 else if(!ActorThreatPairSame(q,q->graph))q->failure="node owners after trace";
 return !q->failure;
}
static int ActorMapThreatNodeSight(const C1MapPerception*update,const cod1ActorLease_t*l,
 const cod1ActorLease_t*t,int*visible,C1ThreatIssue*d){
 C1ThreatNodeRead q={0};
 C1EnemyNodeResult result;
 unsigned i;
 if(!visible||!ActorLeaseValid(l)||!ActorLeaseValid(t)||l->kind!=COD1_ACTOR_LEASE_ACTOR||
    l->sentientIndex==t->sentientIndex)return ActorThreatReject(d,NULL,"node pair leases");
 q.update=update;q.lease[0]=*l;q.lease[1]=*t;q.now=level.time;q.frame=level.framenum;
 for(i=0;i<2;i++){
  if(!ActorEnemyEndpoint(q.lease+i,q.point+i))return ActorThreatReject(d,q.lease+i,"node endpoint");
  memcpy(q.before+i,cod1Sentients+q.lease[i].sentientIndex,sizeof(q.before[i]));
 }
 if(!ActorThreatPairCurrent(&q))return ActorThreatReject(d,t,"node pair before sight");
 if(update&&update->path){
  q.graph=update->path->actor.goalGraphReceipt;
  if(!q.graph)return ActorThreatReject(d,t,"missing path publication");
 }else if(update&&update->owner){
  const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
  /* Combat can establish the first grounded position without a
   * setgoalpos. The scripted PUSH still owns that graph. Reuse it
   * inside the trace and let ActorMapRecordGoal recheck the record. */
  if(a->positionAssignment||a->goal.assigned||
     (a->combat.active&&a->mapPath.push.selection&&a->goal.assignment==1)){
   q.graph=a->goalGraphReceipt;
   if(!q.graph)return ActorThreatReject(d,t,"missing scripted goal publication");
  }
 }
 result=G_Cod1NodeThreatPair(q.graph,q.now,q.point,ActorThreatPairTrace,&q);
 if(q.failure)return ActorThreatReject(d,t,q.failure);
 if(!result.receipt||(q.graph&&result.receipt!=q.graph))return ActorThreatReject(d,t,"node graph publication");
 if(!ActorThreatPairCurrent(&q))return ActorThreatReject(d,t,"node pair after sight");
 /* Publish only after both lookups. A miss can preserve the previous
  * slot. Keep the saved path snapshot in step with these four fields. */
 for(i=0;i<2;i++)if(result.refresh[i]){
  cod1SentientRecord_t*s=cod1Sentients+q.lease[i].sentientIndex;
  s->nearestGraphReceipt=result.receipt;
  if(result.replace[i])s->observation54=result.slot[i];
  s->observation59=result.fallback[i];s->observation58=1;
  if(!i&&update&&update->path){
   cod1SentientRecord_t*d=&update->path->sentient;
   d->nearestGraphReceipt=s->nearestGraphReceipt;
   d->observation54=s->observation54;d->observation59=s->observation59;d->observation58=1;
  }
 }
 *visible=result.visible;
 return 1;
}
static int ActorMapThreatSelect(const C1MapPerception*p,const cod1ActorLease_t*l,
 unsigned team,unsigned opponent,C1ThreatIssue*d){
 C1ControllerOperation*o;
 const cod1ActorRecord_t*a;
 cod1ActorRecord_t*b,*s;
 if(p&&p->path){
  C1MapPathOperation*c=p->path;
  const cod1SentientRecord_t*t;
  if(p->owner||cod1Sight||l!=&c->frame.clock.owner.lease||!ActorMapPathSightSame(c))
   return ActorThreatReject(d,NULL,"path before ranking");
  if(!ActorThreatUpdate(l,team,opponent,p,d))return 0;
  a=cod1Actors+l->actorIndex;t=cod1Sentients+l->sentientIndex;
  if(c->actor.combat.active&&!ActorRefEqual(&c->sentient.enemy,&t->enemy))
   c->actor.combat.enemy=t->enemy;
  c->actor.nativeThreatCount7c8=a->nativeThreatCount7c8;
  c->actor.scriptedController.timer34=a->scriptedController.timer34;
  c->actor.scriptedController.revision=a->scriptedController.revision;
  c->sentient.enemy=t->enemy;c->sentient.nativeEnemyDeadline38=t->nativeEnemyDeadline38;
  return ActorMapPathSightSame(c)||ActorThreatReject(d,NULL,"path after ranking");
 }
 if(!p||cod1Sight||l!=&cod1ControllerOperation.lease||!ActorMapPerceptionSame(p))
  return ActorThreatReject(d,NULL,"controller before ranking");
 o=p->owner;a=cod1Actors+l->actorIndex;b=o->before;s=o->stage;
 /* The observer and target Sentients are live and are
  * never restored from actor staging. The timer belongs to the actor. */
 if(!ActorThreatUpdate(l,team,opponent,p,d))return 0;
 if(a->combat.active)
  b->combat.enemy=s->combat.enemy=cod1Sentients[l->sentientIndex].enemy;
 b->nativeThreatCount7c8=s->nativeThreatCount7c8=a->nativeThreatCount7c8;
 b->scriptedController.timer34=s->scriptedController.timer34=a->scriptedController.timer34;
 b->scriptedController.revision=s->scriptedController.revision=a->scriptedController.revision;
 return ActorMapPerceptionSame(p)||ActorThreatReject(d,NULL,"controller after ranking");
}
static int ActorMapPerceptionRun(C1ControllerOperation*o,char*error,size_t cap){
 C1MapPerception p;
 if(o!=&cod1ControllerOperation||cod1Sight||!o->map.bank.program||o->kind!=C1CTRL_UPDATE)return 0;
 p.path=NULL;p.owner=o;ActorControllerHold(o,&p.seal,&p.notes);
 return ActorMapPerceptionSame(&p)&&
  ActorVisibilityProcess(&o->lease,error,cap,&p)&&ActorMapPerceptionCurrent(&p)&&
  ActorThreatProcess(&o->lease,error,cap,&p)&&ActorMapPerceptionCurrent(&p);
}

static int ActorTeleportPublish(const GscEntityRef*);
static int ActorMapPathObserve(C1MapPathOperation*c,char*error,size_t cap){
 C1MapPerception p={0};
 const cod1ActorLease_t*l=&c->frame.clock.owner.lease;
 const char*phase="lease";
 if(cod1Sight||!ActorLeaseValid(l))goto rejected;
 p.path=c;
 c->actor=cod1Actors[l->actorIndex];c->sentient=cod1Sentients[l->sentientIndex];
 /* A running MAIN can teleport between cover poses after the previous
  * physics link. Publish that pose before the ENGINE point query.
  * Only consume the pending count in the saved copy. Other changes
  * must still fail the owner comparison below. */
 if(!c->returned&&c->actor.teleportLinkCount){
  phase="before teleport";
  if(!ActorMapPathSightSame(c))goto rejected;
  phase="teleport link";
  if(!ActorTeleportPublish(&l->entity)||cod1Sight)goto rejected;
  c->actor.teleportLinkCount=0;
 }
 phase="before visibility";
 if(!ActorMapPathSightSame(c))goto rejected;
 phase="visibility";
 if(!ActorVisibilityProcess(l,error,cap,&p))goto rejected;
 phase="after visibility";
 if(!ActorMapPathSightSame(c))goto rejected;
 phase="threat";
 if(!ActorThreatProcess(l,error,cap,&p))goto rejected;
 phase="after threat";
 if(!ActorMapPathSightSame(c))goto rejected;
 return 1;
rejected:
 /* A callback may already have invalidated the owner. Never rerun it
  * for diagnosis or replace a more precise error from either scan. */
 if(error&&cap&&!error[0])snprintf(error,cap,"actor %u/%u observation: %s",
  l->entity.slot,l->entity.generation,phase);
 return 0;
}

/* 6A680 can request 6A2B0 after 6AA70 spent its trace on another
 * candidate. Query only the selected enemy. Keep the ranked scan's cursor,
 * timer and threat result, and publish through the ordinary sight owner. */
static int ActorMapEnemySight(C1MapPathOperation*c,const cod1ActorLease_t*t,
                              int now,int latency,float*visibility){
 const cod1ActorLease_t*l;
 const cod1ActorRecord_t*a;
 const uint32_t*row;
 C1VisibilityPlan plan={0};
 C1MapPerception update={0};
 char error[192]={0};
 float previous;
 if(!c||!t||!visibility||cod1Sight||c->interrupt||c->cover||now<0||now!=level.time||
    latency<0||!ActorMapPathSightSame(c)||!ActorLeaseValid(t))return 0;
 l=&c->frame.clock.owner.lease;
 if(t->sentientIndex==l->sentientIndex||!c->sentient.enemyKnown||
    !ActorRefEqual(&t->entity,&c->sentient.enemy))return 0;
 a=cod1Actors+l->actorIndex;
 if(!ActorVisibilityBinding(a,t))return 0;
 row=a->observations.row[t->sentientIndex].word;
 memcpy(&previous,row+1,sizeof(previous));
 /* A freed sentient can leave a recent sample in a reused row.
  * ActorVisibilityBinding has authenticated that history, but its
  * timestamp cannot postpone the first trace for this allocation. */
 if(!isfinite(previous)||previous<0||previous>1||row[2]>(uint32_t)now||
    (row[2]&&a->observationTargets[t->sentientIndex].serial&&
     (int64_t)row[2]+latency>=now))return 0;
 plan.observer=*l;plan.frame=level.framenum;plan.now=now;
 plan.queries=a->nativeVisibilityQueriesF0;
 update.path=c;
 if(!ActorSpawnSight(&plan,t,error,sizeof(error),&update)){
  if(error[0])G_Printf("[combat sight] %s\n",error);
  return 0;
 }
 return !cod1Sight&&ActorMapPathSightSame(c)&&ActorLeaseValid(t)&&
    ActorRefEqual(&t->entity,&c->sentient.enemy)&&row[2]==(uint32_t)now&&
    ActorMapSightFraction(a,t,now,latency,visibility);
}
