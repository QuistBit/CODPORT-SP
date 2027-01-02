static int ActorMapOutsideClock(void);
/* The script issuing animscripted can run on a different entity. Capture
 * the receiver, its unreleased record and its own phase of this map frame. */
typedef struct {
 C1MapSetReview review;
 C1NormalRecord record;
 C1FaceFrame frame;
 C1MapQueued queued;
 c1XAnimRow_t row;
 uint64_t dispatch;
} C1MapPrevious;
/* Trigger dispatch precedes this frame's Actor clocks. Bind a replacement
 * to the current VM frame while keeping the receiver's actual closed pose
 * and record untouched until the normal state-9 transaction commits. */
static uint64_t ActorMapPrefixFrame(const C1FaceFrame*f){
 cod1ActorReadPhase_t p={0};
 if(!f->frame||!f->selected||!f->scripted||f->poisoned||f->count||f->nextNote)return 0;
 if(f->tick==level.time&&f->gameFrame==level.framenum)
  return ((f->open==1&&!f->done)||(!f->open&&f->done==1))?f->frame:0;
 if(f->open||f->done!=1||f->tick!=level.previousTime||level.previousTime>=level.time||
    level.framenum<=0||f->gameFrame!=level.framenum-1||f->frame==UINT64_MAX||
    !G_Cod1GscActorReadPhase(&p)||!G_Cod1GscMapTriggerPhase(&p)||
    p.now!=level.time||p.previousTime!=f->tick||p.gameFrame!=level.framenum||
    p.epoch!=f->lease.entity.epoch||p.session!=cod1GenericMapOwner.id||
    p.generation!=f->frame+1)return 0;
 return p.generation;
}
static int ActorMapQueuedRebind(const cod1ActorLease_t*,const cod1ActorRecord_t*,
 const C1GARecord*,const C1NormalRecord*);
static int ActorMapPreviousOwner(FreshPrefixCall*c,C1MapPrevious*old,int finish){
 const cod1ActorLease_t*l=&c->lease;
 unsigned i=l->actorIndex,n;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1NormalRecord*p=cod1NormalRecords[i];
 const C1GARecord*r=cod1GenericActors+i;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const C1ActorXAnim*x=cod1ActorXAnim+i;
 const c1XAnimRow_t*row;
 uint64_t dispatch;
 const C1MapQueued*pending=&cod1MapTrees.projection[i].queued;
 if(!p)return !old&&!pending->selection&&!c->previousRecord&&a->scriptedAux.record==FRESH_AUX_EMPTY;
 if(!old||!(dispatch=ActorMapPrefixFrame(f))||cod1ControllerOperation.busy||!ActorMapOutsideClock()||actorStop.busy||
    !ActorControllerAnimationMutationAllowed()||!ActorControllerForeignMutationAllowed()||
    (!ActorControllerFreshDomain(a)&&!ActorMapRestartPosition(l,a))||
    a->scriptStateBusy||!a->dobj.present||
    a->scriptedAux.record!=FRESH_AUX_OWNED||a->scriptedAux.revision>=UINT64_MAX-2||
    !m->initialized||!m->entered||!m->initTask||m->invalid||m->resumed4||m->force250||
    m->actorSerial!=l->serial||m->runtime!=r->runtime||m->catalog!=r->catalog||
    m->currentSource!=4||!m->selectionSerial||m->selectionSerial==UINT64_MAX||
    !m->lastSelectionFrame||m->lastSelectionFrame>=dispatch||
    a->turretMount.currentTop!=1||a->turretMount.currentStack[1]!=9||
    (a->turretMount.currentStack[0]!=4&&
      (!ActorMapRestartPosition(l,a)||!ActorMapScriptedPush(a,c->treeIdentity,p->mapRegistration)))||
    (a->mapPath.push.selection&&((a->turretMount.currentStack[0]==4&&a->goal.assigned)||
       (a->positionAssignment&&!a->initialGoalAssignment&&a->goal.assignment>1))&&
       a->scriptedAux.link==FRESH_LINK_ATTACHED&&
       (p->parent.epoch!=l->entity.epoch||!ActorRefEqual(&p->parent,&cod1EntityLinks[l->entity.slot].parent)||
        !p->mapRegistration||!ActorMapScriptedPush(a,c->treeIdentity,p->mapRegistration)))||
    (a->mapPath.push.selection&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
      (!p->mapRegistration||!ActorMapScriptedPush(a,c->treeIdentity,p->mapRegistration)))||

    a->critical.top!=1||a->critical.stack[0]!=a->turretMount.currentStack[0]||a->critical.stack[1]!=9||
    (pending->selection?!ActorMapQueuedRebind(l,a,r,p):a->critical.command_count!=0)||
    (a->nativeData.entity.nativeEntityFlags&0x30000u)!=0x20000u||
    !p->present||!p->revision||p->clockSelection||p->created>p->updated||
    p->updated!=level.previousTime||p->updated>=level.time||!p->value.firstUpdate||
    !C1ASR14_Record(&p->value)||p->resources!=c->scriptedRevision||
    p->runtime!=r->runtime||p->catalog!=r->catalog||memcmp(&p->lease,l,sizeof(*l))||
    f->identity!=c->treeIdentity||
    f->runtime!=m->runtime||f->catalog!=m->catalog||memcmp(&f->lease,l,sizeof(*l))||
    x->importChecked||x->importedRevision||x->commandBaseValid||x->closureBaseValid||
    r->tick!=f->tick||r->revision==UINT64_MAX||x->tree.revision==UINT64_MAX)return 0;
 n=p->value.clip?p->value.clip:p->endOrdinal;
 if(!ActorMapReplacementLeaf(p,n,dispatch)||cod1GenericDefinitions[n].children||
    p->clipNative!=cod1GenericSourceOrder.order[n]||
    r->notify->serial==UINT64_MAX||
    (!p->value.clip?!ActorMapDisarmedLeaf(r,&x->tree,n,p->mapSlot,p->mapRegistration):
      !ActorMapRecordTracks(r,n,p->mapRegistration,!pending->selection))||
    !(row=C1XAnimGet(&x->tree,n))||
    !row->generation||row->registrationGeneration!=(!p->value.clip||pending->selection?0:p->mapRegistration)||
    row->server.goalWeight<=0||memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag))||
    memcmp(&row->server,r->nodes+n,sizeof(row->server)))return 0;
 if(p->mapSelection!=m->selectionSerial||p->mapIdentity!=c->treeIdentity||
    p->mapSlot!=row->generation)return 0;
 if(finish)return dispatch==old->dispatch&&p==c->previousRecord&&p->revision==c->previousRevision&&n==c->previousClip&&
   !memcmp(pending,&old->queued,sizeof(*pending))&&!memcmp(p,&old->record,sizeof(*p))&&!memcmp(f,&old->frame,sizeof(*f))&&!memcmp(row,&old->row,sizeof(*row));
 old->dispatch=dispatch;memcpy(&old->queued,pending,sizeof(*pending));
 c->previousRecord=p;c->previousRevision=p->revision;c->previousClip=n;
 memcpy(&old->record,p,sizeof(*p));memcpy(&old->frame,f,sizeof(*f));memcpy(&old->row,row,sizeof(*row));
 return 1;
}
/* Replacing and cancelling a live state-9 clip disarm the same named
 * leaf. Preserve its clocks and every unrelated registration. */
static int ActorMapStageDisarm(c1XAnimTxn_t*tx,c1XAnimTree_t*t,unsigned n,uint64_t slot,uint64_t registration){
 c1XAnimCommand_t cmd={C1XANIM_SET,n,0,0,1,.2f,1,0};
 c1XAnimRow_t*leaf;
 unsigned j;
 if(!slot||!registration||tx->tree!=t||tx->revision!=t->revision||tx->failed||tx->count||
    !C1XAnimCommandStage(tx,&cmd,cod1LocoResources.metadata)||!(leaf=C1XAnimEdit(tx,n))||
    leaf->generation!=slot||leaf->registrationGeneration!=registration||
    leaf->flag.token||leaf->flag.cursor!=-1||leaf->flag.descendant||
    leaf->server.goalWeight!=1||leaf->server.rate!=1)return 0;
 leaf->registrationGeneration=0;
 for(j=0;j<tx->count;++j){
  const c1XAnimChange_t*edit=tx->changes+j;
  const c1XAnimRow_t*v=&edit->row,*before=C1XAnimGet(t,edit->ordinal);
  if(!before||!edit->present||edit->created||edit->ordinal>=C1GA_COUNT||
     v->ordinal!=edit->ordinal||v->generation!=before->generation||v->slot!=before->slot||
     !C1XAnimValidClock(&v->server)||v->registrationGeneration||
     v->flag.token||v->flag.cursor!= -1||v->flag.descendant||
     memcmp(&v->client,&before->client,sizeof(v->client))||
     memcmp(&v->server.currentWeight,&before->server.currentWeight,sizeof(float))||
     memcmp(&v->server.phase,&before->server.phase,sizeof(float))||
     v->server.oldPhase!=before->server.oldPhase||v->server.cycle!=before->server.cycle||
     v->server.oldCycle!=before->server.oldCycle)return 0;
 }
 return !tx->failed&&tx->count&&t->live<=t->capacity&&t->capacity<=t->count&&t->revision!=UINT64_MAX;
}
/* Predict EXIT9 and RESUME of the suspended base without releasing
 * a record. Keep the base between callbacks, then mark the pair done.
 * Only the checked tree edit and retained VM waiter can publish it. */
static int ActorMapSequenceExit(void*context,int phase,int state,int related,int*out){
 int*step=context;
 if(!out||!step)return 0;
 if(!*step&&phase==COD1_ACTOR_STATE_EXIT&&state==9&&
    (related==4||related==2||related==1))*step=related;
 else if(*step>0&&phase==COD1_ACTOR_STATE_RESUME&&state==*step&&related==9)*step=-1;
 else return 0;
 *out=0;return 1;
}
/* A final note can cancel the current wait and issue a new node order
 * before the next controller visit. A stopped MAIN has a suspended
 * selection too. Check it against the live clip and the new node while
 * the record still owns the tree. Never reuse a displaced cover claim. */
static int ActorMapSequenceOwner(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,const C1NormalRecord*p){
 const cod1SentientRecord_t*s;
 if(a->turretMount.currentStack[0]!=4)return ActorMapScriptedClockOwner(l,a,p);
 if(!a->mapPath.push.selection)return ActorMapScriptedBase(l,a);
 if(!cod1GenericMapOwner.program||cod1GenericMapOwner.epoch!=l->entity.epoch||
    a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||!p->present||!p->revision||!p->mapSlot||
    !p->mapRegistration||p->mapIdentity!=cod1FaceFrames[l->actorIndex].identity||
    !ActorMapScriptedPush(a,p->mapIdentity,p->mapRegistration)||
    a->mapPath.push.heldNode||a->mapPath.push.lower||a->turretMount.claimedNode40||
    a->combat.enemy.slot||a->combat.enemy.generation||a->goal.assigned!=1||
    a->goal.assignment<=1||a->initialGoalAssignment||a->positionAssignment||
    !ActorLeaseValid(l)||!ActorMapScriptedGoal(l,a,0))return 0;
 s=cod1Sentients+l->sentientIndex;
 return !s->rawGoal.node0040&&!s->claimGraph&&!s->rawGoal.node004c&&
        !s->rawGoal.entityGoal.epoch&&!s->followPending;
}
static int ActorMapSequencePop(C1ControllerOperation*o,cod1ActorActualState_t*actual){
 const unsigned i=o->lease.actorIndex;
 const C1NormalRecord*p=&o->recordBefore;
 const unsigned n=p->value.clip;
 cod1ActorRecord_t*a=o->stage;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t cb;
 C1GARecord*r=cod1GenericActors+i;
 c1XAnimTree_t*t=&cod1ActorXAnim[i].tree;
 c1XAnimTxn_t tx={0};
 const int base=a->turretMount.currentStack[0];
 int step=0,ok=0;
 if(o->kind!=C1CTRL_UPDATE||!o->map.bank.program||o->map.queued.selection||
    !o->q.step.ended_selection||o->q.step.ended_selection!=m->selectionSerial||
    !m->lastSelectionFrame||m->lastSelectionFrame>=o->q.step.frame_generation||
    actual->top!=1||actual->stack[0]!=base||actual->stack[1]!=9||
    queue.top!=1||queue.stack[0]!=base||queue.stack[1]!=9||queue.command_count||
    !a->alive||a->mapPath.releasedFrame||memcmp(&p->lease,&o->lease,sizeof(o->lease))||
    !ActorMapSequenceOwner(&o->lease,a,p)||
    a->scriptedAux.link!=FRESH_LINK_UNATTACHED||a->scriptedAux.record!=FRESH_AUX_OWNED||
    !a->scriptedAux.revision||a->scriptedAux.revision==UINT64_MAX||
    !o->recordPointerBefore||!p->value.firstUpdate||p->updated!=level.previousTime||
    p->mapSelection!=m->selectionSerial||p->mapIdentity!=o->treeOwnerIdentity||
    !ActorMapLiveRecord(r,t,p)||r->revision==UINT64_MAX||!ActorControllerCurrent(o))return 0;
 cb.context=&step;cb.invoke=ActorMapSequenceExit;
 if(Cod1ActorScriptedQueuePop(&queue)!=1||!Cod1ActorStateConsume(actual,&queue,o->now,&cb)||
    step!=-1||actual->top||actual->stack[0]!=base||queue.top||queue.stack[0]!=base||queue.command_count||
    !C1XAnimStart(&tx,t)||!ActorMapStageDisarm(&tx,t,n,p->mapSlot,p->mapRegistration)||
    !ActorControllerCurrent(o)||!ActorMapLiveRecord(r,t,p)||!C1XAnimApply(&tx))goto done;
 ActorXAnimFrameMirror(r,&tx,0);
 ActorGenericNamedCancelCell(r,n);
 cod1MapTrees.projection[i].record=++r->revision;
 cod1MapTrees.projection[i].tree=t->revision;
 ActorNormalReleaseOwned(i,&a->scriptedAux);
 ActorControllerActualCommit(a,actual);ActorStateQueueCommit(a,&queue);
 a->mapPath.releasedFrame=o->q.step.frame_generation;
 a->mapPath.releasedTree=p->mapIdentity;a->mapPath.releasedSlot=p->mapSlot;
 a->mapPath.releasedSerial=p->mapRegistration;a->mapPath.releasedSelection=p->mapSelection;
 a->mapPath.releasedLeaf=n;
 memset(&a->mapPath.releasedParent,0,sizeof(a->mapPath.releasedParent));
 a->mapPath.releasedAux=0;
 m->resumed4=1;++m->revision;
 cod1Actors[i]=*a;ok=1;
done:
 C1XAnimDiscard(&tx);
 return ok;
}
/* GAME queues state 9 before service 109. The map tree is already live.
 * Preflight the reducer and a bounded edit on existing rows. No allocator,
 * user callback, pose change or task switch occurs between the two commits. */
static int ActorMapPreviousCommit(const FreshPrefixCall*c,C1MapPrevious*old,int*admitted){
 const unsigned i=c->lease.actorIndex,n=c->previousClip;
 cod1ActorRecord_t*a=cod1Actors+i;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 C1GARecord*r=cod1GenericActors+i;
 c1XAnimTxn_t*tx=&old->review.tx;
 c1XAnimTree_t*t=&cod1ActorXAnim[i].tree;
 if(old->queued.selection){
  /* Multiple scripts can replace the same passenger before SELECT.
   * The first request already cleared the leaf and queued EXIT/ENTER.
   * Preserve those edits, and advance the seal with the prefix only. */
  C1MapQueued*pending=&cod1MapTrees.projection[i].queued;
  const C1NormalRecord*p=cod1NormalRecords[i];
  if(!p||p!=c->previousRecord||memcmp(p,&old->record,sizeof(*p))||
     memcmp(pending,&old->queued,sizeof(*pending))||pending->frame!=old->dispatch||
     pending->ordinal!=n||!ActorMapQueuedRebind(&c->lease,a,r,p)||
     !ActorCriticalReady(&c->lease)||cod1ActorCriticalBusy||
     tx->tree!=t||tx->revision!=t->revision||tx->failed||tx->count)return 0;
  ++pending->aux;
  *admitted=1;
  return 1;
 }
 if(!queue.native_cell02a4||Cod1ActorScriptedQueuePush(&queue)!=1||
    queue.top!=1||queue.stack[0]!=a->turretMount.currentStack[0]||queue.stack[1]!=9||queue.command_count!=1||
    queue.commands[0].operation!=1||queue.commands[0].state!=9||
    !ActorCriticalReady(&c->lease)||cod1ActorCriticalBusy)return 0;
 if(old->record.value.clip){
  if(!ActorMapStageDisarm(tx,t,n,old->row.generation,old->row.registrationGeneration))return 0;
  ActorStateQueueCommit(a,&queue);
  if(!C1XAnimApply(tx))return 0;
  ActorXAnimFrameMirror(r,tx,0);
  ActorGenericNamedCancelCell(r,n);
  cod1MapTrees.projection[i].record=++r->revision;
  cod1MapTrees.projection[i].tree=t->revision;
 }else{
  /* No second SET or token cancellation after the final update. */
  const C1NormalRecord*p=cod1NormalRecords[i];
  if(!p||p!=c->previousRecord||memcmp(p,&old->record,sizeof(*p))||
     !ActorMapReplacementLeaf(p,n,old->dispatch)||
     !ActorMapDisarmedLeaf(r,t,n,p->mapSlot,p->mapRegistration)||
     tx->tree!=t||tx->revision!=t->revision||tx->failed||tx->count)return 0;
  ActorStateQueueCommit(a,&queue);
 }
 {
  C1MapQueued*q=&cod1MapTrees.projection[i].queued;
  memset(q,0,sizeof(*q));
  q->selection=a->scriptedController.selectionSerial;
  q->lease=c->lease.serial;q->identity=c->treeIdentity;q->frame=old->dispatch;
  q->registration=old->record.mapRegistration;q->slot=old->row.generation;
  q->record=c->previousRevision;q->aux=a->scriptedAux.revision+1;q->ordinal=n;
 }
 *admitted=1;
 return 1;
}
