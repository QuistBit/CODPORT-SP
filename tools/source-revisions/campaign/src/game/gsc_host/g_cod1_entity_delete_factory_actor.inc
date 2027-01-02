/* A spawned Actor owns its factory receipt independently of its spawner.
 * A running scripted animation owns a heap record and may own a parent
 * edge. Retire them in that order after the VM has delivered death. */
static int FactoryRetireEdge(const GscEntityRef *child,const GscEntityRef *parent){
 uint32_t cursor,steps=0;
 int found=0;
 if(!parent->epoch||parent->slot>=MAX_GENTITIES||child->slot>=MAX_GENTITIES||
    child->slot==parent->slot||cod1EntityLinkHeads[child->slot]||
    !EntityLinkSame(parent,cod1EntityLinkParents+parent->slot))return 0;
 cursor=cod1EntityLinkHeads[parent->slot];
 while(cursor){
  const C1EntityLink *edge;
  if(cursor>MAX_GENTITIES||++steps>MAX_GENTITIES)return 0;
  edge=cod1EntityLinks+cursor-1;
  if(edge->owner.slot!=cursor-1||!EntityLinkSame(&edge->parent,parent))return 0;
  if(cursor==child->slot+1){
   if(found||!EntityLinkSame(child,&edge->owner))return 0;
   found=1;
  }
  cursor=edge->next;
 }
 return found;
}
/* A forced spawn can reclaim a selected death MAIN before 59510.
 * Check the last physical visit, not the next clock waiting for scripts.
 * 59693 switches contents at 500 ms. 59510 runs 750 ms after +2C,
 * which 595B0 sets one game tick after entry. Neither runs here. */
static int FactoryRetireDying(const cod1ActorLease_t*l){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const C1FaceFrame*f=cod1FaceFrames+l->actorIndex;
 const int tick=f->open?level.previousTime:f->tick;
 return m->timer28==400&&m->base_entered_ms>=0&&m->base_entered_ms<=INT_MAX-550&&
    m->timer2c==m->base_entered_ms+50&&m->timer34==m->base_entered_ms+550&&
    (tick==level.time||tick==level.previousTime)&&tick>=m->base_entered_ms&&
    tick-m->timer2c<750&&s->defaults.team>=1&&s->defaults.team<=3&&
    a->nativeData.entity.nativeContents==(tick-m->base_entered_ms<500?
       COD1_SPATIAL_ACTOR_CONTENTS:CONTENTS_CORPSE);
}
/* Check the same hidden allocation across both free callbacks, including
 * the stage where its DObj has gone away. */
static int FactoryRetireTopology(const GscEntityRef *ref,const cod1ActorLease_t *l){
 const cod1ActorRecord_t *a;
 if(DeleteTransactionTopology(ref,l))return 1;
 if(!DeleteTransactionShape(ref,l)||!ActorHiddenTopology(l,0,1))return 0;
 a=cod1Actors+l->actorIndex;
 if(a->modelBusy||a->modelMethodBusy||!a->spawnCompletion.operation||
    a->scriptedController.currentSource!=GSC_MAP_DEATH||!ActorMapDeathSource(a))return 0;
 if(a->scriptedController.timer28==400)return FactoryRetireDying(l);
 return a->scriptedController.timer28==401&&a->nativeData.entity.nativeContents==CONTENTS_CORPSE&&
    cod1Sentients[l->sentientIndex].defaults.team==4;
}
static int FactoryRetireCandidate(const GscEntityRef *ref,cod1ActorLease_t *lease){
 return ActorClockLease(ref,lease)&&cod1Actors[lease->actorIndex].spawnCompletion.operation&&
    (cod1Actors[lease->actorIndex].alive||FactoryRetireTopology(ref,lease));
}
/* The spawner can retire a gunner during its running weapon MAIN.
 * Both allocations must still name each other. A pending UseTurret
 * request is not an occupied gun and must never release its operator. */
static int FactoryRetireMounted(const cod1ActorLease_t*l){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 return !cod1TurretBusy&&!cod1TurretFrameBusyEpoch&&!cod1TurretMountBusyEpoch&&
   !cod1TurretShotBusyEpoch&&!cod1TurretFitBusyEpoch&&!cod1TurretMountedBusyEpoch&&
   !cod1TurretAnimationOperation.busy&&!cod1GenericOperation.busy&&
   a->scriptedController.selectionSerial&&GscMapTurretSource(a->scriptedController.currentSource)&&
   a->scriptedController.currentSource==a->mapPath.source&&
   a->scriptedAux.link==FRESH_LINK_UNATTACHED&&!a->turretMount.claimedNode40&&
   ActorMapTurretStack(a)&&ActorMapMountedPhysical(l);
}
/* Until 59510 the original path and enemy may still belong to this
 * allocation. Their release is part of ActorRetireActor, not admission. */
static int FactoryRetireDeathOwners(const cod1ActorLease_t*l){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const int count=C1PFShort(p,0x380),total=C1PFShort(p,0x382);
 const GscEntityRef empty={0};
 cod1ActorLease_t enemy;
 if(a->scriptedController.timer28==401)
    return !count&&!total&&!a->pathGraphReceipt&&ActorRefEqual(&s->enemy,&empty)&&
       ActorRefEqual(&a->combat.enemy,&empty);
 if(count<0||count>total||total>32||
    (count?a->pathGraphReceipt!=a->goalGraphReceipt:(a->pathGraphReceipt||total))||
    !s->enemyKnown||a->grenadePreparation.busy||
    !ActorRefEqual(&a->combat.enemy,a->combat.active?&s->enemy:&empty))return 0;
 if(!s->enemy.epoch)return ActorRefEqual(&s->enemy,&empty);
 return SentientLeaseForEntity(&s->enemy,&enemy)&&enemy.sentientIndex!=l->sentientIndex&&
    cod1Sentients[enemy.sentientIndex].nativeAttackers3c;
}
/* A native MAIN can be deleted without ever owning a state-9 record.
 * Reuse the live path owner proof, including a pending goal assignment.
 * A cover claim belongs to this allocation until ActorRetireSentient
 * releases it through the ordinary free path. */
static const char*FactoryRetireRouteProblem(const GscEntityRef *ref,const cod1ActorLease_t *l){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t *a=cod1Actors+i;
 const cod1SentientRecord_t *s=cod1Sentients+l->sentientIndex;
 const C1EntityLink *edge=cod1EntityLinks+ref->slot;
 const C1FaceFrame *frame=cod1FaceFrames+i;
 const char *why;
 C1AC14Node claim;
 /* A forced spawn can fill the last free slot, then select that same
  * completed allocation for eviction before its first MAIN. There is
  * an INIT task to retire but no selected route or animation record. */
 const int initial=!a->scriptedController.selectionSerial;
 if(!a->alive){
  const cod1ActorScriptedController_t *m=&a->scriptedController;
  /* The delayed delete can wake while the next animation frame is
   * suspended in the scheduler. Only that bucket may release its own
   * unconsumed row. The former goal entity may already have retired. */
  if(initial||!m->initTask||m->force250||m->resumed4||m->lastSelectionFrame!=a->mapPath.frame||
     !ActorLocomotionControllerCurrent(a,l->serial)||!ActorMapFaceBound(i)||
     !ActorGenericMapMatches(&cod1GenericMapOwner)||cod1GenericMapOwner.epoch!=ref->epoch||
     cod1MapTrees.projection[i].queued.selection||cod1ActorGoalBusy||
     !a->mapPath.frame||frame->count||frame->nextNote||frame->tick>level.time||
     (frame->open?
       (frame->open!=1||frame->done||frame->suppressed||frame->tick!=level.time||
        frame->gameFrame!=level.framenum||frame->frame<=a->mapPath.frame||
        frame->frame-a->mapPath.frame!=1||!G_Cod1GscMapPathPartial(l,frame->identity,frame->frame)):
       (!frame->done||frame->frame!=a->mapPath.frame)))return "death clock";
  if(a->turretMount.mounted||a->scriptedAux.link!=FRESH_LINK_UNATTACHED||
     a->motion.model||a->stationaryGoal||s->rawGoal.node0040||s->claimGraph||
     a->turretMount.claimedNode40||!FactoryRetireDeathOwners(l))return "death owner";
 }else if(!initial&&!a->turretMount.mounted){
  const int source=a->scriptedController.currentSource;
  /* A lifetime thread can expire during a state-11 edge. Only the
   * active, selected edge owns that MAIN. Its return and pending
   * commands cannot stand in for the live traversal. */
  if(GscMapTraverseSource(source)?!ActorMapTraverseSource(a):
     !GscMapOrdinarySource(source)||source==GSC_MAP_DEATH)return "route MAIN";
 }
 if(a->scriptedAux.record!=FRESH_AUX_EMPTY||cod1NormalRecords[i])return "route scripted record";
 /* A passenger can finish state 9, then run an ordinary combat MAIN
  * while still attached. POP pinned this exact parent and aux revision.
  * Validate the entire incoming list before retiring just this edge. */
 if(a->scriptedAux.link==FRESH_LINK_ATTACHED){
    if(initial||a->scriptedAux.revision==UINT64_MAX||!ActorLinkedBaseCurrent(a)||
       !EntityLinkSame(ref,&edge->owner)||edge->actorSerial!=l->serial||
       !FactoryRetireEdge(ref,&edge->parent))return "route passenger";
 }else if(a->scriptedAux.link!=FRESH_LINK_UNATTACHED||edge->owner.epoch||
          edge->parent.epoch||edge->next||edge->actorSerial||edge->named)
    return "route parent link";
 if(cod1EntityLinkHeads[ref->slot])return "route child links";
 if(!a->alive)return NULL;
 if(initial){
    /* A second forced spawn can run at the start of the next script
     * bucket, before the actor receives its first MAIN. Only the unused
     * clock from the immediately preceding game frame can bridge it. */
    const int previous=frame->tick==level.previousTime&&frame->tick<level.time&&
       !frame->done&&frame->selected&&frame->gameFrame>=0&&frame->gameFrame<INT_MAX&&
       frame->gameFrame+1==level.framenum;
    if(!a->scriptedController.initTask||!ActorMapFirstVisit(l,a)||
       frame->suppressed||frame->count||frame->nextNote||
       (frame->tick!=level.time&&!previous)||cod1ActorGoalBusy)return "initial actor";
    /* PREPARE opens all selected rows before the first note resumes.
     * A forced replacement can retire an INIT task in that bucket only
     * while its own empty row still belongs to the unconsumed suffix. */
    if(frame->open&&(frame->open!=1||frame->done||!frame->selected||
       frame->tick!=level.time||frame->gameFrame!=level.framenum||
       memcmp(l,&frame->lease,sizeof(*l))||
       !G_Cod1GscMapPathPartial(l,frame->identity,frame->frame)))return "initial clock";
    return s->rawGoal.node0040||s->claimGraph||a->turretMount.claimedNode40?
        "initial node owner":NULL;
 }
 /* Phase 3 prepares all clocks before running any of the current
  * scripts. A goal waiter can resume after another actor's note or its
  * own drained note. Only this tick's suspended bucket may release an
  * open row. The goal proof below also checks the actual cursor, lease,
  * generation and tree, and refuses unread notes or an active step. */
 if(frame->open&&(frame->open!=1||frame->done||frame->suppressed||
    frame->tick!=level.time||frame->gameFrame!=level.framenum||
    frame->frame<=a->mapPath.frame||frame->frame-a->mapPath.frame!=1))
    return "route partial clock";
 why=ActorMapRunningGoalProblem(l,0);
 if(why)return why;
 if(s->rawGoal.node0040)
    return level.time<=INT_MAX-5000&&ActorClaimRead(l,level.time,&claim)?NULL:"route node owner";
 return s->claimGraph||a->turretMount.claimedNode40?"route stale claim":NULL;
}
static const char*FactoryRetireProblem(const GscEntityRef *ref,const cod1ActorLease_t *l){
 const cod1ActorRecord_t *a;
 const cod1ActorScriptedAux_t *aux;
 const C1NormalRecord *record;
 const C1GARecord *graph;
 unsigned i;
 if(!FactoryRetireTopology(ref,l))return "entity topology";
 if(!RuntimeActorDeleteIdle()||
    cod1EntityLinkBusy||cod1NormalOperation.busy||cod1NormalUpdate.busy||actorStop.busy||
    cod1ControllerOperation.busy||cod1ControllerAnimation.busy||cod1FaceFrameOperation||
    cod1MapTrees.poseBusy||cod1MapTrees.moving||cod1MapTrees.closing)return "active actor operation";
 i=l->actorIndex;a=cod1Actors+i;aux=&a->scriptedAux;
 graph=cod1GenericActors+i;record=cod1NormalRecords[i];
 if(!cod1GenericMapOwner.program||a->spawnCompletion.program!=cod1GenericMapOwner.program||
    !ActorFactoryCompletedTarget(l,graph->runtime,graph->catalog))return "spawn owner";
 if(!a->spatial.linked||!g_entities[ref->slot].r.linked||!a->dobj.present)return "actor world link";
 if(a->motion.active||a->motion.busy||a->pathPlanning)return "actor motion";
 if(a->turretMount.mounted?!FactoryRetireMounted(l):
    a->turretMount.requestedGun.epoch||a->turretMount.occupiedGun.epoch)return "turret ownership";
 if(a->scriptedController.invalid||a->scriptedController.actorSerial!=l->serial||
    a->scriptedController.runtime!=graph->runtime||a->scriptedController.catalog!=graph->catalog)return "actor controller";
 if(!graph->nodes||!graph->notify||cod1MapTrees.deferred[i].used||
    !ActorMapTreeForLease(l)||!cod1ActorXAnim[i].identity)return "animation tree";
 if(aux->actorSerial!=l->serial||!aux->revision||aux->prefix!=FRESH_PREFIX_UNUSED)return "scripted prefix";
 if(!a->scriptedController.selectionSerial||a->scriptedController.currentSource!=4)
    return FactoryRetireRouteProblem(ref,l);
 if(aux->revision>=UINT64_MAX-1||aux->record!=FRESH_AUX_OWNED||
    !EntityLinkScripted(a)||!record||!record->present||!record->revision||
    memcmp(&record->lease,l,sizeof(*l))||record->runtime!=graph->runtime||
    record->catalog!=graph->catalog||record->resources!=cod1ScriptedResources.revision||
    record->mapSelection!=a->scriptedController.selectionSerial||
    record->mapIdentity!=cod1ActorXAnim[i].identity)return "scripted MAIN";
 if(aux->link==FRESH_LINK_UNATTACHED){
    /* The actor can keep playing its own idle after a carry ends. No
     * residual binding or child may survive a record-only retirement. */
    const C1EntityLink *edge=cod1EntityLinks+ref->slot;
    const GscEntityRef empty={0};
    const float unbound[12]={0};
    if(memcmp(&record->parent,&empty,sizeof(empty))||
       memcmp(record->bindInverse,unbound,sizeof(unbound))||
       memcmp(&edge->owner,&empty,sizeof(empty))||memcmp(&edge->parent,&empty,sizeof(empty))||
       edge->actorSerial||edge->next||edge->named||cod1EntityLinkHeads[ref->slot]||
       cod1MapTrees.projection[i].queued.selection)return "scripted binding";
    return NULL;
 }
 return aux->link==FRESH_LINK_ATTACHED&&
    EntityLinkSame(&record->parent,&cod1EntityLinks[ref->slot].parent)&&
    FactoryRetireEdge(ref,&record->parent)?NULL:"linked MAIN";
}
static int FactoryRetireEntry(const GscEntityRef *ref,const cod1ActorLease_t *l){
 return !FactoryRetireProblem(ref,l);
}
static int FactoryRetireAdmit(const GscEntityRef *ref,const cod1ActorLease_t *l,cod1ActorDeleteReceipt_t *out){
 const C1NormalRecord *record;
 if(!cod1EntityDeleteBusy||!FactoryRetireEntry(ref,l))return 0;
 record=cod1NormalRecords[l->actorIndex];
 memset(out,0,sizeof(*out));
 out->entity=*ref;out->lease=*l;out->epoch=ref->epoch;
 out->receipt=cod1Actors[l->actorIndex].spawnCompletion.operation;
 if(cod1Actors[l->actorIndex].turretMount.mounted)
    out->occupiedGun=cod1Actors[l->actorIndex].turretMount.occupiedGun;
 /* Parent slots and the actor's own slot are distinct. Reserve another
  * row beyond INIT and all passenger rows for an unbound record. */
 if(record){
   out->transaction=record->revision;
   out->scriptedSelection=record->mapSelection;
   out->scriptedAuxRevision=cod1Actors[l->actorIndex].scriptedAux.revision;
   out->row=record->parent.epoch?record->parent.slot:2*MAX_GENTITIES+1;
 }
 else if(!cod1Actors[l->actorIndex].scriptedController.selectionSerial){
  /* INIT and MAIN task numbers may coincide. No physical parent or
   * route slot can have this row. */
  const C1FaceFrame*frame=cod1FaceFrames+l->actorIndex;
  out->transaction=cod1Actors[l->actorIndex].scriptedController.initTask;
  out->row=MAX_GENTITIES;
  if(frame->open){
   out->preparedFrame=frame->frame;
   out->preparedIdentity=frame->identity;
  }
 }
 else{
  out->transaction=cod1Actors[l->actorIndex].scriptedController.selectionSerial;
   /* The same selection can survive 59510. Keep both death phases
    * separate from each other as well as from the live route. */
   out->row=!cod1Actors[l->actorIndex].alive?
       2*MAX_GENTITIES+(cod1Actors[l->actorIndex].scriptedController.timer28==400?3:2):
       cod1Actors[l->actorIndex].scriptedAux.link==FRESH_LINK_ATTACHED?
      MAX_GENTITIES+1+cod1EntityLinks[ref->slot].parent.slot:ref->slot;
 }
 return 1;
}
static int FactoryRetireCurrent(const cod1ActorDeleteReceipt_t *r){
 cod1ActorDeleteReceipt_t live;
 return FactoryRetireAdmit(&r->entity,&r->lease,&live)&&!memcmp(&live,r,sizeof(live));
}
static int FactoryRetireQuiesce(const GscEntityRef *ref,const cod1ActorLease_t *l,
                                int(*current)(void*),void *context){
 cod1ActorScriptedAux_t *aux;
 if(!current||current(context)!=1||!FactoryRetireEntry(ref,l))return 0;
 aux=&cod1Actors[l->actorIndex].scriptedAux;
 if(cod1Actors[l->actorIndex].turretMount.mounted){
    const GscEntityRef gun=cod1Actors[l->actorIndex].turretMount.occupiedGun;
    GscTurretReply reply={0};
    C1TRecord*r;
    /* Death has already been delivered. StopUseTurret transfers the
     * actor tree and retires the fit, publisher and firing owner once. */
    return TurretActorStop(l,level.time,&reply)&&reply.kind==GSC_TURRET_RESULT_OWNER_RELEASED&&
       ActorRefEqual(&gun,&reply.entity)&&(r=TurretFind(&gun))!=NULL&&!r->actor.epoch&&
       !cod1Actors[l->actorIndex].turretMount.mounted&&
       !cod1Actors[l->actorIndex].turretMount.occupiedGun.epoch&&
       !cod1Actors[l->actorIndex].turretMount.requestedGun.epoch;
 }
 /* A routed passenger retains its link after releasing the heap record.
  * Leave the active MAIN and tree intact for the two-stage free. */
 /* No callback between the last check and the two owner releases.
  * The generic free fence takes its before-image after the unlink. */
 if(cod1NormalRecords[l->actorIndex])ActorNormalReleaseOwned(l->actorIndex,aux);
 if(aux->link==FRESH_LINK_UNATTACHED)return aux->record==FRESH_AUX_EMPTY;
 return EntityLinkDetach(ref,1)&&!EntityLinkOwner(ref)&&!cod1NormalRecords[l->actorIndex]&&
        aux->link==FRESH_LINK_UNATTACHED&&aux->record==FRESH_AUX_EMPTY;
}
static int FactoryRetireCommit(const cod1ActorDeleteReceipt_t *r){
 unsigned i=r->lease.actorIndex;
 C1TRecord*gun;
 return cod1EntityDeleteBusy&&r->epoch==cod1EntityEpoch&&r->transaction&&r->receipt&&
    (!r->occupiedGun.epoch||((gun=TurretFind(&r->occupiedGun))!=NULL&&!gun->actor.epoch))&&
    G_Cod1EntityDeleteRetiredIdentity(&r->entity,&r->lease)&&
    !EntityLinkOwner(&r->entity)&&!cod1NormalRecords[i]&&!cod1GenericActors[i].used&&
    !cod1ActorXAnim[i].identity;
}
static void FactoryRetireFail(const cod1ActorDeleteReceipt_t *r){(void)r;}
static const cod1ActorDeleteOwnerHooks_t factoryRetireHooks={
 FactoryRetireCandidate,FactoryRetireAdmit,FactoryRetireCurrent,FactoryRetireCurrent,
 FactoryRetireCommit,FactoryRetireFail
};
