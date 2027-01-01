/* This fresh Actor belongs to a map controller. A direct, stand-alone
 * script entry has a different operation and cannot consume the queue. */
extern GscActorCatalogView G_Cod1MapStartView(const cod1ActorBankOwner_t*,
 const GscActorScriptedStartHost*,const GscActorScriptedPrefixRequest*,int(*)(void*),void*,int,
 const cod1ActorLease_t*,uint64_t,uint64_t,uint64_t);
typedef struct {
 cod1ActorRecord_t actor;gentity_t entity;
 C1GARecord graph;C1FaceFrame frame;c1XAnimTree_t tree;
 cod1ActorBankOwner_t bank;GscActorCatalogView view;
 C1MapClipRead clips[2];C1MCResources resources;
 uint64_t identity;C1MapQueued queued;
} C1MapStartSeal;
/* Only a genuine fresh MAIN may consume the replacement. Its captured
 * request is already authenticated by G_Cod1MapStartView on both passes. */
static int ActorMapStartPredecessor(const C1MapStartSeal*s,const cod1ActorLease_t*l,
 const cod1ActorRecord_t*a,const C1GARecord*r,const C1FaceFrame*f){
 const C1MapQueued*q=&s->queued;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!q->selection){
  if(memcmp(q,&cod1MapTrees.projection[l->actorIndex].queued,sizeof(*q)))return 0;
  if(!a->mapPath.push.selection)return m->selectionSerial==1&&ActorMapBeforeBody(r);
  /* The selected MAIN consumed the real prior reference in this frame.
   * Check the same live tree again before cancelling any body tracks. */
  return a->mapPath.push.selection!=UINT64_MAX&&m->selectionSerial==a->mapPath.push.selection+1&&
     m->lastSelectionFrame==f->frame&&a->mapPath.push.frame==f->frame&&
     a->mapPath.push.tree==s->identity&&a->mapPath.push.registration==r->notify->serial&&
     !m->force250&&!m->resumed4&&a->scriptedAux.admitted==1;
 }
 return ActorMapQueuedTree(q,l,r,s->identity,f->frame)&&
     m->selectionSerial==q->selection+1&&!m->force250&&!m->resumed4&&
     a->scriptedAux.admitted==1&&a->scriptedAux.revision==q->aux+1;
}

static int ActorMapRecordOwner(C1NormalOperation*o,C1MapStartSeal*s,int finish){
 const GscActorScriptedPrefixRequest*q=&o->q;
 const cod1ActorLease_t*l=&o->record->lease;
 unsigned i=l->actorIndex,n=q->animation.ordinal,root=q->root.ordinal;
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 const cod1ActorScriptedAux_t*aux;
 const C1GARecord*r;
 const C1FaceFrame*f;
 const C1ActorXAnim*x;
 const gentity_t*ent;
 cod1ActorLease_t current;
 GscAnimationLengthRequest args[2];
 GscActorCatalogView view;
 C1MCResources resources=G_Cod1ActorMapClockResources();
 if(!o->busy||o->cancelled||o->checking||o->direct!=l->serial||i>=COD1_ACTOR_CAPACITY||
    memcmp(o->input,q,sizeof(*q))||!q->runtime_identity||!q->catalog_identity||q->argc!=6||
    q->root_present!=1||q->now_ms!=level.time||!q->notify[0]||
    !memchr(q->notify,0,sizeof(q->notify))||strlen(q->notify)>=64||
    !n||n>=C1GA_COUNT||!root||root>=C1GA_COUNT||!(q->root.flags&GSC_ANIMATION_NODE_BRANCH)||
    !cod1GenericDefinitions[root].children||cod1GenericDefinitions[n].children||
    !ActorGenericBinding(&q->animation,q->runtime_identity)||!ActorGenericBinding(&q->root,q->runtime_identity)||
    !cod1EntityActive||!cod1EntityReady||level.spawning||level.restarted||
    !ActorGoalLease(&q->entity,&current)||memcmp(l,&current,sizeof(current))||
    !ActorCriticalReady(l)||!ActorInheritedCertificate(&l->entity,l->serial)||
    !ActorControllerAnimationMutationAllowed()||!ActorControllerForeignMutationAllowed()||
    cod1ControllerOperation.busy||cod1ActorCriticalBusy||cod1GenericOperation.busy||cod1GenericOperation.cancelled||
    cod1TurretAnimationOperation.busy||cod1ActorLookOperation.busy||cod1FaceFrameOperation||freshOperation.busy||
    cod1NormalUpdate.busy||cod1NormalRecords[i]||actorStop.busy||cod1MapActorCall||
    cod1NativeAnimEnabled||cod1NativeDObjEnabled||cod1MapReview||cod1DisplacedReview||
    cod1MapTrees.poseBusy||cod1MapTrees.closing||cod1MapTrees.moving||cod1MapTrees.deferred[i].used||
    !G_Cod1ActorReserveSettled()||!G_Cod1ActorPlacedMapDataCurrent(&s->bank,C1GA_COUNT-1)||
    !C1AGO14_Matches(&cod1GenericSourceOrder,C1GA_COUNT,cod1EntityEpoch,s->bank.program)||
    !resources.bankGeneration||memcmp(&s->resources,&resources,sizeof(resources))||
    o->record->resources!=cod1ScriptedResources.revision)return 0;
 a=cod1Actors+i;m=&a->scriptedController;aux=&a->scriptedAux;
 r=cod1GenericActors+i;f=cod1FaceFrames+i;x=cod1ActorXAnim+i;ent=g_entities+l->entity.slot;
 if(!m->initialized||!m->entered||!m->initTask||m->invalid||m->actorSerial!=l->serial||
    m->runtime!=q->runtime_identity||m->catalog!=q->catalog_identity||m->currentSource!=4||
    !m->selectionSerial||m->lastSelectionFrame!=f->frame||!ActorMapScriptedStartDomain(l,a,NULL)||
    !ActorMapScriptedStack(l,a,s->identity,0)||
    (a->nativeData.entity.nativeEntityFlags&0x30000u)!=0x20000u||a->nativeData.entity.nativeKind!=0x0bu||
    ent->health<=0||a->modelBusy||a->modelMethodBusy||a->dobj.busy||a->spatial.busy||!ActorMapLookModel(l,a)||
    aux->actorSerial!=l->serial||!aux->revision||aux->revision==UINT64_MAX||aux->revision!=o->auxRevision||
    aux->record!=FRESH_AUX_EMPTY||!EntityLinkScripted(a)||aux->prefix!=FRESH_PREFIX_QUEUE_COMMITTED||
    !s->identity||!f->selected||!f->scripted||f->open||!f->done||f->poisoned||f->count||f->nextNote||
    f->tick!=q->now_ms||f->gameFrame!=level.framenum||!f->frame||f->identity!=s->identity||
    f->runtime!=m->runtime||f->catalog!=m->catalog||memcmp(&f->lease,l,sizeof(*l))||
    !r->used||r->detachedMG||r->tick!=f->tick||r->runtime!=m->runtime||r->catalog!=m->catalog||
    memcmp(&r->lease,l,sizeof(*l))||!r->nodes||!r->names||!r->notify||r->notify->ownerIdentity!=s->identity||
    !ActorMapStartPredecessor(s,l,a,r,f)||r->notify->serial==UINT64_MAX||
    ActorOrdinaryClockOwner(r)||!ActorReserveProjection(r)||
    x->identity!=s->identity||x->importChecked||x->importedRevision||x->commandBaseValid||x->closureBaseValid||
    ActorMapTreeForLease(l)!=&x->tree||!x->tree.revision||x->tree.revision==UINT64_MAX||
    x->tree.revision!=cod1MapTrees.projection[i].tree||!r->revision||r->revision==UINT64_MAX||
    r->revision!=cod1MapTrees.projection[i].record)return 0;
 if(a->spawnCompletion.operation){
  if(a->spawnCompletion.program!=s->bank.program||!ActorFactoryCompletedTarget(l,m->runtime,m->catalog))return 0;
 }else if(!FreshBootstrapTarget(l))return 0;
 if(finish){
  if(memcmp(a,&s->actor,sizeof(*a))||memcmp(ent,&s->entity,sizeof(*ent))||
     memcmp(f,&s->frame,sizeof(*f))||memcmp(r,&s->graph,sizeof(*r))||
     memcmp(&x->tree,&s->tree,sizeof(x->tree)))return 0;
 }else{
  memcpy(&s->actor,a,sizeof(*a));memcpy(&s->entity,ent,sizeof(*ent));
  memcpy(&s->frame,f,sizeof(*f));memcpy(&s->graph,r,sizeof(*r));memcpy(&s->tree,&x->tree,sizeof(x->tree));
 }
 view=G_Cod1MapStartView(&s->bank,&cod1DirectHost,o->input,o->current,o->context,!finish,
       l,s->identity,m->selectionSerial,f->frame);
 if(!view.source||view.declared!=C1GA_COUNT-1||!view.definition||!view.nodes||
    view.instance!=r->runtime||view.space!=r->catalog||view.program!=s->bank.program||
    (finish&&!ActorMapSameView(&s->view,&view)))return 0;
 if(!finish)s->view=view;
 args[0]=q->animation;args[1]=q->root;
 return ActorMapReadList(args,2,&view,&x->tree,s->bank.epoch,s->clips,finish);
}
/* 47D500 clears tokens below the submitted root. Do not lose an
 * unrelated face track or cancel an event awaiting delivery. Only the
 * transaction changes here. Names remain live until the tree commits. */
static int ActorMapClearRegistrations(c1XAnimTxn_t*tx,const C1GARecord*r,unsigned root){
 unsigned i,face=0;
 if(!r->notify||!r->names||!r->nodes||r->notify->nameCount>C1GA_COUNT||
    r->notify->serial==UINT64_MAX||root>=C1GA_COUNT)return 0;
 for(i=0;i<r->notify->nameCount;i++){
  const unsigned n=r->names[i].ordinal;
  const c1XAnimRow_t*old,*row;
  c1XAnimRow_t*edit;
  if(!n||n>=C1GA_COUNT||(i&&n<=r->names[i-1].ordinal)||
     !(old=C1XAnimGet(tx->tree,n))||!(row=C1XAnimRead(tx,n))||
     !old->generation||row->generation!=old->generation||
     !old->registrationGeneration||old->registrationGeneration>r->notify->serial||
     row->registrationGeneration!=old->registrationGeneration||
     old->registrationGeneration!=r->notify->generation[n]||old->flag.token!=n+1||
     memcmp(&old->flag,r->notify->flags+n,sizeof(old->flag))||
     memcmp(&old->server,r->nodes+n,sizeof(old->server))||
     r->notify->pending[n]||r->notify->pendingTick[n]||
     !*ActorGenericName(r,n)||!memchr(ActorGenericName(r,n),0,64))return 0;
  if(row->flag.token){
   if(face++||memcmp(&row->flag,&old->flag,sizeof(row->flag))||
      memcmp(&row->server,&old->server,sizeof(row->server))||!ActorMapFaceRegistration(r,tx->tree,old,0))return 0;
   continue;
  }
  if(n==root||!C1AGT14_Descendant(cod1GenericDefinitions,n,root)||
     row->flag.cursor!=-1||!(edit=C1XAnimEdit(tx,n)))return 0;
  edit->registrationGeneration=0;
 }
 return 1;
}
static void ActorMapCommitRegistrations(C1GARecord*r,const c1XAnimTxn_t*tx,unsigned n,const char*name){
 unsigned i;
 for(i=0;i<tx->count;i++){
  const unsigned k=tx->changes[i].ordinal;
  if(k==n||!r->notify->generation[k]||r->notify->flags[k].token)continue;
  /* ClearOne retains the descendant. Keep the actual mirrored flags. */
  r->notify->generation[k]=0;
  (void)ActorGenericNameSet(r,k,NULL,0);
 }
 r->notify->generation[n]=++r->notify->serial;
 (void)ActorGenericNameSet(r,n,name,strlen(name));
}
/* Run the native clear-children and named SetAnim commands on one journal.
 * The registration, root correction and record must all be available before
 * the tree is applied. No external callbacks occur after the final review. */
static int ActorMapRecordStage(C1NormalOperation*o,C1MapSetReview*check,C1GARecord*r){
 C1NormalRecord*record=o->record;
 const GscActorScriptedPrefixRequest*q=&o->q;
 const unsigned n=q->animation.ordinal,root=q->root.ordinal;
 const c1anm14Metadata_t*meta=cod1LocoResources.metadata[n];
 const c1ar14Root_t*bank[1]={cod1LocoResources.leaf[n].root};
 c1arc14Node_t node={0};c1arc14Result_t sample;
 c1XAnimTxn_t*tx=&check->tx;
 c1XAnimCommand_t cmd;
 c1XAnimRow_t*leaf;
 c1al14State_t look;
 const gentity_t*ent=g_entities+q->entity.slot;
 float origin[3],angles[3];
 unsigned i;
 if(!meta||!bank[0]||!meta->count)return 0;
 memcpy(origin,q->origin_bits,12);memcpy(angles,q->angles_bits,12);
 if(!C1ASR14_NormalBasis(&record->value,n,root,origin,angles))return 0;
 memcpy(&look,r->lookCells,sizeof(look));
 if(!isfinite(look.yaw))return 0;
 if(look.yaw!=0&&look.ready){
  unsigned s=look.nodes[0],l=look.nodes[1],rr=look.nodes[2],side;
  if(s!=4||l!=2040||rr!=2059||strcmp(cod1GenericNames[s].name,"look_straight")||
     strcmp(cod1GenericNames[l].name,"look_left")||strcmp(cod1GenericNames[rr].name,"look_right"))return 0;
  side=r->nodes[l].currentWeight>0?l:rr;
  if(r->nodes[side].currentWeight>0){
   cmd=(c1XAnimCommand_t){C1XANIM_KNOB_ALL,side,cod1GenericDefinitions[side].parent,0,
       r->nodes[side].currentWeight,.2f,1,0};
   if(!C1XAnimCommandStage(tx,&cmd,cod1LocoResources.metadata))return 0;
  }
  cmd=(c1XAnimCommand_t){C1XANIM_SET,s,0,0,r->nodes[s].currentWeight,.2f,1,0};
  if(!C1XAnimCommandStage(tx,&cmd,cod1LocoResources.metadata))return 0;
 }
 cmd=(c1XAnimCommand_t){C1XANIM_CLEAR_CHILDREN,root,0,0,0,.2f,0,0};
 if(!C1XAnimCommandStage(tx,&cmd,cod1LocoResources.metadata)||
    !ActorMapClearRegistrations(tx,r,root))return 0;
 cmd=(c1XAnimCommand_t){C1XANIM_SET,n,0,n+1,1,.2f,1,!meta->loop};
 if(!C1XAnimCommandStage(tx,&cmd,cod1LocoResources.metadata))return 0;
 leaf=C1XAnimEdit(tx,n);
 if(!leaf||leaf->flag.token!=n+1||leaf->registrationGeneration||leaf->flag.cursor<0||
    (unsigned)leaf->flag.cursor>=meta->count||!C1XAnimValidClock(&leaf->server))return 0;
 leaf->registrationGeneration=r->notify->serial+1;
 record->clipNative=cod1GenericSourceOrder.order[n];
 node.ordinal=record->clipNative;node.parent=-1;node.leaf=0;node.runtime_present=1;
 node.goalWeight=leaf->server.goalWeight;node.currentWeight=leaf->server.currentWeight;node.phase=leaf->server.phase;
 if(!C1ARC14_Current(bank,1,&node,1,0,&sample)||
    !C1ASR14_StartCorrection(&record->value,sample.q2,sample.translation,ent->r.currentOrigin,ent->r.currentAngles)||
    !C1ASR14_Record(&record->value))return 0;
 for(i=0;i<tx->count;i++){
  const c1XAnimChange_t*edit=tx->changes+i;
  const c1XAnimRow_t*row=&edit->row;
  unsigned k=edit->ordinal;
  C1MapClipRead read={0};
  if(!edit->present||k>=C1GA_COUNT||row->ordinal!=k||!C1XAnimValidClock(&row->server)||
     r->notify->pending[k]||r->notify->pendingTick[k]||
     (k!=n&&(row->flag.token||row->registrationGeneration))||
     (!tx->tree->slots[k]&&(r->nodes[k].currentWeight||r->nodes[k].goalWeight))||
     (!cod1GenericDefinitions[k].children&&(row->server.currentWeight||row->server.goalWeight)&&
      !ActorMapClipRead(k,cod1EntityEpoch,&read)))return 0;
 }
 if(cod1EntityLinks[q->entity.slot].actorSerial){
    float parent[12];
    if(!EntityLinkScriptedFrame(&record->lease,parent)||
       !C1EL_Inverse(parent,record->bindInverse))return 0;
    record->parent=cod1EntityLinks[q->entity.slot].parent;
 }
 record->present=1;record->created=q->now_ms;record->updated=-1;record->revision=1;
 return 1;
}
static int ActorMapRecordStart(const GscActorScriptedPrefixRequest*input,char*error,size_t cap,
 int(*current)(void*),void*ctx,const cod1ActorLease_t*l,uint64_t serial){
 C1NormalOperation*o=&cod1NormalOperation;
 C1MapSetReview check={0};
 C1NormalRecord*record=NULL;
 C1MapStartSeal*s=NULL;
 C1GARecord*r;
 unsigned i=l->actorIndex,n;
 int ok=0,live;
 if(actorStop.busy){actorStop.cancelled=1;return 0;}
 if(o->busy){o->cancelled=1;return 0;}
 if(!input||!current||!serial||serial!=l->serial||i>=COD1_ACTOR_CAPACITY||
    !ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||
    !FreshExternal(input,sizeof(*input))||!FreshExternal(error,cap)||
    ActorNormalPrivate(input,sizeof(*input))||ActorNormalPrivate(error,cap))return 0;
 memset(o,0,sizeof(*o));o->q=*input;o->input=input;o->current=current;o->context=ctx;
 n=o->q.animation.ordinal;
 record=calloc(1,sizeof(*record));s=calloc(1,sizeof(*s));if(!record||!s)goto done;
 o->direct=serial;o->record=record;o->auxRevision=cod1Actors[i].scriptedAux.revision;
 record->lease=*l;record->runtime=o->q.runtime_identity;record->catalog=o->q.catalog_identity;
 record->resources=cod1ScriptedResources.revision;
 s->resources=G_Cod1ActorMapClockResources();s->identity=cod1ActorXAnim[i].identity;
 s->bank=cod1GenericMapOwner;s->queued=cod1MapTrees.projection[i].queued;
 r=cod1GenericActors+i;check.items=check.local;check.capacity=4;
 check.snapshot=s;check.snapshotBytes=sizeof(*s);o->busy=1;
 if(!ActorMapRecordOwner(o,s,0)||!C1XAnimStart(&check.tx,&cod1ActorXAnim[i].tree)||
    !ActorMapReviewRows(&check,r,0))goto done;
 cod1MapReview=&check;o->checking=1;
 live=current(ctx)==1;
 o->checking=0;cod1MapReview=NULL;
 if(!live||!ActorMapRecordOwner(o,s,1)||!ActorMapReviewRows(&check,r,1)||
    !ActorMapRecordStage(o,&check,r)||!C1XAnimApply(&check.tx))goto done;
 /* The reviewed leaf is clear. Independent face notes retain their
  * own generation. The new name fits one preallocated cell. */
 ActorXAnimFrameMirror(r,&check.tx,0);
 ActorMapCommitRegistrations(r,&check.tx,n,o->q.notify);
 cod1MapTrees.projection[i].record=++r->revision;
 cod1MapTrees.projection[i].tree=cod1ActorXAnim[i].tree.revision;
 record->mapSelection=s->actor.scriptedController.selectionSerial;record->mapIdentity=s->identity;
 record->mapSlot=C1XAnimGet(&cod1ActorXAnim[i].tree,n)->generation;record->mapRegistration=r->notify->serial;
 memset(&cod1MapTrees.projection[i].queued,0,sizeof(C1MapQueued));
 cod1NormalRecords[i]=record;record=NULL;
 cod1Actors[i].scriptedAux.record=FRESH_AUX_OWNED;
 cod1Actors[i].scriptedAux.prefix=FRESH_PREFIX_UNUSED;
 ++cod1Actors[i].scriptedAux.revision;
 ok=1;
done:
 C1XAnimDiscard(&check.tx);
 if(check.items!=check.local)free(check.items);
 free(s);free(record);memset(o,0,sizeof(*o));return ok;
}

/* A link and its scripted record have independent lifetimes. GAME
 * 44D70 preserves the current world pose and rebases only the record
 * and its remaining corrections. The controller still owns the same
 * clip, registration and eventual completion. */
/* A prefix can cancel the old clip's notification and queue REPLACE 9
 * before the script retags its passenger. Verify the same cleared leaf
 * and dispatch that the selector will consume after the script yields. */
static int ActorMapQueuedRebind(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const C1GARecord*r,const C1NormalRecord*n){
 const C1MapQueued*q=&cod1MapTrees.projection[l->actorIndex].queued;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED&&a->scriptedAux.admitted==1&&
    a->scriptedAux.revision==q->aux&&a->scriptedAux.revision<UINT64_MAX-4&&
    a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==9&&
    a->critical.top==1&&a->critical.stack[1]==9&&a->critical.command_count==1&&
    a->critical.stack[0]==a->turretMount.currentStack[0]&&
    a->critical.commands[0].operation==1&&a->critical.commands[0].state==9&&
    !m->force250&&!m->resumed4&&m->lastSelectionFrame&&m->lastSelectionFrame<q->frame&&
    n->updated==level.previousTime&&n->value.firstUpdate&&n->value.clip==q->ordinal&&
    n->revision==q->record&&n->mapSelection==q->selection&&n->mapRegistration==q->registration&&
    n->mapIdentity==q->identity&&n->mapSlot==q->slot&&!n->endOrdinal&&!n->endFrame&&
    !n->endSlot&&!n->endSelection&&!n->endTree&&!n->endRegistration&&
    ActorMapQueuedTree(q,l,r,n->mapIdentity,ActorMapPrefixFrame(cod1FaceFrames+l->actorIndex));
}
/* A group order can reach a spawned passenger while the vehicle still
 * owns the pose. A fresh idle actor gets a first node. A suspended combat
 * actor keeps the PUSH that owns its position or an intervening node.
 * The attachment and the live leaf must agree on both callback reads. */
static int ActorMapLinkedNode(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const C1GARecord*r,const C1NormalRecord*n){
 const unsigned i=l->actorIndex;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const int base=a->turretMount.currentStack[0];
 if(base==4){
  if(a->goal.assignment||a->goal.assigned||a->positionAssignment||a->initialGoalAssignment||
     a->goalGraphReceipt||a->mapPath.push.selection||a->mapPath.push.frame||
     a->mapPath.push.tree||a->mapPath.push.registration)return 0;
 }else{
  const int position=!a->goal.assigned&&a->positionAssignment==a->initialGoalAssignment&&
     (a->positionAssignment?a->positionAssignment==a->goal.assignment:a->goal.assignment==1);
  const int node=a->goal.assigned==1&&a->goal.assignment>1&&
     !a->initialGoalAssignment&&!a->positionAssignment;
  if(base!=2||(!position&&!node)||!a->mapPath.push.registration||
     !ActorMapScriptedPush(a,n->mapIdentity,n->mapRegistration)||!ActorMapStoredGoal(l,a))return 0;
 }
 return a->alive&&a->spawnCompletion.operation&&a->spawnCompletion.serial==l->serial&&
    a->dynamicTargetApplied==1&&!a->placedTargetApplied&&!a->pathGraphReceipt&&
    !a->pathPlanning&&!a->motion.active&&!a->mapPath.push.lower&&!a->mapPath.push.heldNode&&
    !a->mapPath.frame&&!a->mapPath.source&&!a->mapPath.goal&&!a->mapPath.contact.serial&&
    !a->turretMount.claimedNode40&&!s->rawGoal.node0040&&!s->claimGraph&&
    !s->rawGoal.entityGoal.epoch&&!s->rawGoal.entityGoal.slot&&!s->rawGoal.entityGoal.generation&&
    !s->rawGoal.node004c&&!s->followPending&&
    a->scriptedAux.link==FRESH_LINK_ATTACHED&&EntityLinkScripted(a)&&
    n->parent.epoch==l->entity.epoch&&ActorRefEqual(&n->parent,&cod1EntityLinks[l->entity.slot].parent)&&
    n->value.firstUpdate&&n->updated==level.previousTime&&f->tick==n->updated&&
    f->done&&!f->open&&!f->count&&!f->nextNote&&!f->poisoned&&f->identity==n->mapIdentity&&
    ActorMapLiveRecord(r,&cod1ActorXAnim[i].tree,n);
}
/* An unlinked passenger may be given its first destination before the
 * queued replacement enters. Re-read the same cleared leaf, command and
 * record revisions on each side of the path node callbacks. */
static int ActorMapDetachedNode(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const C1GARecord*r,const C1NormalRecord*n){
 const C1MapQueued*q=&cod1MapTrees.projection[l->actorIndex].queued;
 return q->detached==1&&!n->parent.epoch&&!n->parent.slot&&!n->parent.generation&&
    a->scriptedAux.link==FRESH_LINK_UNATTACHED&&EntityLinkScripted(a)&&
    a->placedTargetApplied&&!a->dynamicTargetApplied&&!a->spawnCompletion.operation&&
    !a->goal.assignment&&!a->goal.assigned&&!a->positionAssignment&&!a->initialGoalAssignment&&
    !a->goalGraphReceipt&&!a->pathGraphReceipt&&!a->pathPlanning&&!a->motion.active&&
    !a->mapPath.push.selection&&!a->mapPath.frame&&!a->mapPath.source&&!a->mapPath.goal&&
    a->turretMount.currentStack[0]==4&&ActorMapScriptedBase(l,a)&&
    ActorMapQueuedRebind(l,a,r,n);
}
/* A spawned actor can receive its first position while the next idle
 * animation is queued, even before leaving a vehicle. Pin the outgoing
 * disarmed leaf and the same parent without consuming REPLACE or unlink. */
static int ActorMapQueuedPosition(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const C1GARecord*r,const C1NormalRecord*n){
 const C1MapQueued*q=&cod1MapTrees.projection[l->actorIndex].queued;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const int attached=a->scriptedAux.link==FRESH_LINK_ATTACHED;
 return !q->detached&&EntityLinkScripted(a)&&
    (attached?(n->parent.epoch==l->entity.epoch&&
      ActorRefEqual(&n->parent,&cod1EntityLinks[l->entity.slot].parent)):
      (a->scriptedAux.link==FRESH_LINK_UNATTACHED&&!n->parent.epoch&&!n->parent.slot&&!n->parent.generation))&&
    a->alive&&a->spawnCompletion.operation&&a->spawnCompletion.serial==l->serial&&
    a->dynamicTargetApplied&&!a->placedTargetApplied&&
    !a->goal.assignment&&!a->goal.assigned&&!a->positionAssignment&&!a->initialGoalAssignment&&
    !a->goalGraphReceipt&&!a->pathGraphReceipt&&!a->pathPlanning&&!a->motion.active&&
    !a->mapPath.push.selection&&!a->mapPath.push.frame&&!a->mapPath.push.tree&&
    !a->mapPath.push.registration&&!a->mapPath.push.lower&&!a->mapPath.push.heldNode&&
    !a->mapPath.frame&&!a->mapPath.source&&!a->mapPath.goal&&!a->mapPath.contact.serial&&
    !a->turretMount.claimedNode40&&!s->rawGoal.node0040&&!s->claimGraph&&
    !s->rawGoal.entityGoal.epoch&&!s->rawGoal.entityGoal.slot&&!s->rawGoal.entityGoal.generation&&
    !s->rawGoal.node004c&&!s->followPending&&
    a->turretMount.currentStack[0]==4&&ActorMapScriptedBase(l,a)&&
    ActorMapQueuedRebind(l,a,r,n);
}
/* A boarding animation can acquire a parent before its record is
 * released. Its old frame is world space. Check the destination chain
 * and every incoming edge before prepending the new owner. */
static int ActorMapFirstParent(const GscEntityRef*child,const GscEntityRef*parent){
 GscEntityRef p=*parent;
 uint32_t cursor;
 unsigned count=0;
 if(!p.epoch||p.epoch!=child->epoch)return 0;
 while(p.epoch){
    if(++count>MAX_GENTITIES||p.slot>=MAX_GENTITIES||p.slot==child->slot||
       !G_Cod1EntitySameAllocation(&p))return 0;
    if(!cod1EntityLinks[p.slot].owner.epoch)break;
    if(!EntityLinkOwner(&p))return 0;
    p=cod1EntityLinks[p.slot].parent;
 }
 cursor=cod1EntityLinkHeads[parent->slot];
 if(cursor&&!EntityLinkSame(parent,cod1EntityLinkParents+parent->slot))return 0;
 count=0;
 while(cursor){
    const C1EntityLink*entry;
    if(++count>MAX_GENTITIES||cursor>MAX_GENTITIES||cursor==child->slot+1)return 0;
    entry=cod1EntityLinks+cursor-1;
    if(entry->owner.slot!=cursor-1||entry->owner.epoch!=parent->epoch||
       !EntityLinkSame(&entry->parent,parent))return 0;
    cursor=entry->next;
 }
 return 1;
}
/* Zero clip is only the short interval between the final update and
 * its normal retirement. A cleared token alone cannot prove completion. */
static int ActorMapFirstRecord(const C1GARecord*r,const c1XAnimTree_t*tree,
 const C1NormalRecord*n){
 const C1FaceFrame*f=cod1FaceFrames+n->lease.actorIndex;
 const unsigned k=n->endOrdinal;
 if(!n->value.firstUpdate||n->updated<n->created||
    (n->updated!=level.previousTime&&n->updated!=level.time))return 0;
 if(n->value.clip)return ActorMapLiveRecord(r,tree,n);
 return k&&k<C1GA_COUNT&&n->revision>=3&&n->clipNative==cod1GenericSourceOrder.order[k]&&
    n->endFrame&&n->endFrame==f->frame&&!f->poisoned&&n->updated==f->tick&&
    n->endTree==n->mapIdentity&&n->endTree==f->identity&&n->endSelection==n->mapSelection&&
    n->endSlot==n->mapSlot&&n->endRegistration==n->mapRegistration&&
    ActorMapDisarmedLeaf(r,tree,k,n->endSlot,n->endRegistration);
}
static int ActorMapUnlinkOwner(const cod1ActorLease_t*l,const C1EntityLink*edge,
 const C1NormalRecord*n,const GscEntityRef*first){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 const C1GARecord*r;
 const c1XAnimTree_t*tree;
 if(i>=COD1_ACTOR_CAPACITY||!n||!cod1EntityLinkBusy||cod1EntityLinkCancelled||
    !G_Cod1ScriptFrameEntered()||!EntityLinkCapable(&l->entity)||
    !ActorLeaseValid(l)||!l->serial||
    memcmp(edge,cod1EntityLinks+l->entity.slot,sizeof(*edge))||
    cod1ControllerOperation.busy||cod1NormalOperation.busy||cod1NormalUpdate.busy||
    cod1GenericOperation.busy||cod1FaceFrameOperation||actorStop.busy||cod1MapActorCall||
    cod1MapTrees.poseBusy||cod1MapTrees.moving||cod1MapTrees.closing||cod1MapTrees.deferred[i].used||
    cod1NormalRecords[i]!=n||!(tree=ActorMapTreeForLease(l)))return 0;
 a=cod1Actors+i;m=&a->scriptedController;r=cod1GenericActors+i;
 if(!a->alive||!a->spatial.linked||a->spatial.busy||!a->dobj.present||a->dobj.busy||
    a->scriptedAux.actorSerial!=l->serial||
    a->scriptedAux.record!=FRESH_AUX_OWNED||
    !a->scriptedAux.revision||a->scriptedAux.revision>=UINT64_MAX-1||
    !m->initialized||!m->entered||m->invalid||m->actorSerial!=l->serial||m->currentSource!=4||
    !m->selectionSerial||m->selectionSerial!=n->mapSelection||
    !r->used||!r->notify||!r->runtime||!r->catalog||memcmp(&r->lease,l,sizeof(*l))||
    !tree->revision||tree->revision!=cod1MapTrees.projection[i].tree||
    !r->revision||r->revision!=cod1MapTrees.projection[i].record||
    m->runtime!=r->runtime||m->catalog!=r->catalog||n->runtime!=r->runtime||n->catalog!=r->catalog||
    !n->present||!n->revision||n->revision>=UINT64_MAX-1||n->clockSelection||
    n->created>level.time||n->updated>level.time||n->resources!=cod1ScriptedResources.revision||
    memcmp(&n->lease,l,sizeof(*l))||!EntityLinkSame(&n->parent,&edge->parent)||
    !n->mapIdentity||n->mapIdentity!=cod1ActorXAnim[i].identity||r->notify->ownerIdentity!=n->mapIdentity||
    !n->mapRegistration||!n->mapSlot||!C1ASR14_Record(&n->value))return 0;
 if(first){
    static const C1EntityLink emptyEdge={0};
    static const C1LinkTag emptyTag={0};
    static const float unbound[12]={0};
    return a->scriptedAux.link==FRESH_LINK_UNATTACHED&&a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&
       !m->resumed4&&!m->force250&&!cod1MapTrees.projection[i].queued.selection&&
       !memcmp(edge,&emptyEdge,sizeof(*edge))&&
       !memcmp(cod1LinkTags+l->entity.slot,&emptyTag,sizeof(emptyTag))&&
       !memcmp(n->bindInverse,unbound,sizeof(unbound))&&
       ActorMapFirstParent(&l->entity,first)&&ActorMapFirstRecord(r,tree,n);
 }
 if(a->scriptedAux.link!=FRESH_LINK_ATTACHED||edge->actorSerial!=l->serial||
    !EntityLinkSame(&edge->owner,&l->entity)||!edge->parent.epoch||
    !G_Cod1EntitySameAllocation(&edge->parent)||edge->parent.slot==l->entity.slot)return 0;
 if(a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED)return ActorMapQueuedRebind(l,a,r,n);
 return !cod1MapTrees.projection[i].queued.selection&&ActorMapLiveRecord(r,tree,n);
}
static int ActorMapUnlinkRecord(const GscEntityLinkRequest*input,const GscEntityLinkRequest*q,
 int(*current)(void*),void*ctx){
 const GscEntityRef*child=&q->child;
 const GscEntityRef*destination,*first;
 uint32_t head;
 cod1ActorLease_t l;
 C1EntityLink edge;
 C1NormalRecord*n,before,after;
 cod1ActorScriptedAux_t*aux;
 uint64_t revision;
 float parent[12];
 gentity_t childBefore,parentBefore;
 C1LinkTag tag,replacement={0};
 C1MapQueued pending;
 float target[12],local[12];
 const int rebind=q->operation==GSC_ENTITY_LINK_ATTACH;
 int frame=level.framenum,now=level.time;
 if((rebind?(!q->tag[0]||(q->explicit_offsets&&(q->explicit_offsets!=1||q->argc<4))):
            q->operation!=GSC_ENTITY_UNLINK)||
    !ActorGoalLease(child,&l)||
    l.actorIndex>=COD1_ACTOR_CAPACITY||!EntityLinkSame(&l.entity,child))return 0;
 edge=cod1EntityLinks[child->slot];n=cod1NormalRecords[l.actorIndex];
 destination=rebind?&q->parent:&edge.parent;
 first=rebind&&!edge.parent.epoch?destination:NULL;
 if(destination->slot>=MAX_GENTITIES||!ActorMapUnlinkOwner(&l,&edge,n,first)||
    (rebind&&!first&&!EntityLinkSame(&edge.parent,destination)))return 0;
 head=cod1EntityLinkHeads[destination->slot];
 aux=&cod1Actors[l.actorIndex].scriptedAux;revision=aux->revision;
 pending=cod1MapTrees.projection[l.actorIndex].queued;
 if(!!pending.selection!=(aux->prefix==FRESH_PREFIX_QUEUE_COMMITTED))return 0;
 memcpy(&before,n,sizeof(before));memcpy(&after,n,sizeof(after));
 childBefore=g_entities[child->slot];parentBefore=g_entities[destination->slot];
 if(edge.named)memcpy(&tag,cod1LinkTags+child->slot,sizeof(tag));
 /* A seat change carries the old tag into world space first. An
  * unbound record is already there and keeps its entire authored pose.
  * Explicit offsets describe the local seat, including an exact zero
  * offset. The animation still follows only the new parent's motion
  * since attachment. */
 if((!first&&(!EntityLinkParentFrame(child,&edge.parent,edge.named?&tag:NULL,0,parent)||
       !C1EL_DetachRecord(&after.value,before.bindInverse,parent)))||
    (rebind&&((!first&&revision>=UINT64_MAX-2)||
       !EntityLinkLookup(q,&replacement)||
       !EntityLinkParentFrame(child,destination,&replacement,0,target)||
       !C1EL_Bind(target,q->explicit_offsets,
         q->explicit_offsets?q->origin:childBefore.r.currentOrigin,
         q->explicit_offsets?q->angles:childBefore.r.currentAngles,local,after.bindInverse)))||
    !EntityLinkContext(q,current,ctx)||memcmp(input,q,sizeof(*q))||level.framenum!=frame||
    !ActorMapUnlinkOwner(&l,&edge,n,first)||aux->revision!=revision||memcmp(n,&before,sizeof(before))||
    memcmp(&pending,&cod1MapTrees.projection[l.actorIndex].queued,sizeof(pending))||
    level.time!=now||memcmp(&childBefore,g_entities+child->slot,sizeof(childBefore))||
    head!=cod1EntityLinkHeads[destination->slot]||
    memcmp(&parentBefore,g_entities+destination->slot,sizeof(parentBefore))||
    (edge.named&&(memcmp(&tag,cod1LinkTags+child->slot,sizeof(tag))||
        !EntityLinkModelCurrent(&edge.parent,&tag))))return 0;
 if(rebind){
  if(!EntityLinkModelCurrent(destination,&replacement))return 0;
  after.parent=*destination;
 }else{
  memset(&after.parent,0,sizeof(after.parent));
  memset(after.bindInverse,0,sizeof(after.bindInverse));
 }
 ++after.revision;
 /* All fallible parent reads are over. The link removal checks the
  * incoming list before making its first store and calls no provider. */
 if(!first&&!EntityLinkDetachChecked(child,1,aux))return 0;
 if(rebind){
  C1EntityLink*link=cod1EntityLinks+child->slot;
  link->owner=*child;link->actorSerial=l.serial;link->named=1;link->parent=*destination;
  link->next=cod1EntityLinkHeads[destination->slot];
  memcpy(link->local,local,sizeof(local));
  cod1LinkTags[child->slot]=replacement;
  cod1EntityLinkParents[destination->slot]=*destination;
  cod1EntityLinkHeads[destination->slot]=child->slot+1;
  aux->link=FRESH_LINK_ATTACHED;++aux->revision;
  link->actorBinding=aux->revision;
 }
 /* The queued clip survives either kind of link edit. Its current
  * record is now in the new parent frame or in world space. */
 if(pending.selection){
  pending.aux=aux->revision;pending.record=after.revision;
  pending.detached=!rebind;
  cod1MapTrees.projection[l.actorIndex].queued=pending;
 }
 memcpy(n,&after,sizeof(*n));
 if(g_debugMove.integer>1)
    G_Printf("[actor %s] owner=%u parent=%u tick=%d clip=%u updated=%d\n",
        first?"link":"unlink",child->slot,destination->slot,level.time,n->value.clip,n->updated);
 return 1;
}

/* Both delete and lethal damage can interrupt a linked animscripted.
 * Validate the same record as unlink and walk the incoming list before
 * removing the edge. Neither caller resumes the old clip. */
static int ActorMapReleaseRecordEdge(const cod1ActorLease_t*l,int commit,int dying){
 const unsigned i=l->actorIndex;
 C1EntityLink edge;
 cod1ActorScriptedAux_t*aux;
 int ok;
 if(i>=COD1_ACTOR_CAPACITY||l->entity.slot>=MAX_GENTITIES)return 0;
 aux=&cod1Actors[i].scriptedAux;
 if(aux->link!=FRESH_LINK_ATTACHED||aux->record!=FRESH_AUX_OWNED||
    (aux->prefix!=FRESH_PREFIX_UNUSED&&(!dying||aux->prefix!=FRESH_PREFIX_QUEUE_COMMITTED))||
    cod1Actors[i].mapPath.releasedQueueFrame||cod1EntityLinkBusy||cod1EntityLinkCancelled)return 0;
 edge=cod1EntityLinks[l->entity.slot];
 cod1EntityLinkBusy=1;
 ok=ActorMapUnlinkOwner(l,&edge,cod1NormalRecords[i],NULL);
 if(ok&&commit)ok=EntityLinkDetachChecked(&l->entity,1,aux);
 /* ActorMapUnlinkOwner also verified a queued replacement against the
  * old clip's cleared notification. Death supersedes that replacement.
  * Consume it only after publishing the pose and unlinking succeeded. */
 if(ok&&commit&&dying&&aux->prefix==FRESH_PREFIX_QUEUE_COMMITTED){
  cod1Actors[i].mapPath.releasedQueueFrame=cod1MapTrees.projection[i].queued.frame;
  memset(&cod1MapTrees.projection[i].queued,0,sizeof(C1MapQueued));
  aux->prefix=FRESH_PREFIX_UNUSED;
 }
 cod1EntityLinkBusy=0;
 return ok;
}
static int ActorMapRetireLinkedRecord(const cod1ActorLease_t*l,int commit){
 cod1ActorScriptedAux_t*aux;
 if(l->actorIndex>=COD1_ACTOR_CAPACITY||!!commit!=!!cod1EntityDeleteBusy)return 0;
 aux=&cod1Actors[l->actorIndex].scriptedAux;
 if(aux->link!=FRESH_LINK_ATTACHED||aux->record!=FRESH_AUX_OWNED)return 1;
 if(!ActorMapReleaseRecordEdge(l,commit,0))return 0;
 if(commit)ActorNormalReleaseOwned(l->actorIndex,aux);
 return 1;
}
static int ActorMapDetachDyingRecord(const cod1ActorLease_t*l,int commit){
 /* EXIT9 keeps the animation until its leaf has been recorded. */
 return !cod1EntityDeleteBusy&&ActorMapReleaseRecordEdge(l,commit,1);
}
/* A passenger can finish a clip and resume its base MAIN while still
 * attached. On lethal damage preserve the last published world pose
 * before the living Actor lease expires. No record or POP remains to
 * consume. The parent list and the returned controller must agree. */
static int FactoryRetireEdge(const GscEntityRef*,const GscEntityRef*);
static int ActorLinkedBaseCurrent(const cod1ActorRecord_t*);
static int ActorMapDetachDyingPassenger(const cod1ActorLease_t*l,uint64_t runtime,int commit){
 cod1ActorRecord_t*a;
 const C1EntityLink*edge;
 const cod1ActorScriptedAux_t*aux;
 int ok;
 if(!l||l->actorIndex>=COD1_ACTOR_CAPACITY||l->entity.slot>=MAX_GENTITIES||
    !runtime||!l->serial||cod1EntityDeleteBusy||cod1EntityLinkBusy||cod1EntityLinkCancelled||
    !ActorLeaseValid(l))return 0;
 a=cod1Actors+l->actorIndex;aux=&a->scriptedAux;edge=cod1EntityLinks+l->entity.slot;
 if(!a->alive||a->serial!=l->serial||!ActorRefEqual(&a->owner,&l->entity)||
    a->scriptedController.runtime!=runtime||a->turretMount.currentTop||
    aux->actorSerial!=l->serial||!aux->revision||aux->revision==UINT64_MAX||
    aux->link!=FRESH_LINK_ATTACHED||aux->record!=FRESH_AUX_EMPTY||aux->prefix!=FRESH_PREFIX_UNUSED||
    cod1NormalRecords[l->actorIndex]||cod1MapTrees.projection[l->actorIndex].queued.selection||
    !EntityLinkSame(&edge->owner,&l->entity)||edge->actorSerial!=l->serial||
    !edge->actorBinding||edge->actorBinding>aux->revision||!ActorLinkedBaseCurrent(a)||
    !FactoryRetireEdge(&l->entity,&edge->parent))return 0;
 if(!commit)return 1;
 cod1EntityLinkBusy=1;
 ok=EntityLinkDetach(&l->entity,1);
 cod1EntityLinkBusy=0;
 if(ok){
  a->mapPath.releasedAux=0;
  memset(&a->mapPath.releasedParent,0,sizeof(a->mapPath.releasedParent));
 }
 return ok;
}
/* A group cleanup may call stopanimscripted after a spawned actor has
 * already returned to its base state. Accept that empty stop without
 * granting a pop, a clip edit or a record release to a new owner. */
static int ActorStopTarget(const cod1ActorLease_t*l,const GscActorScriptedPrefixRequest*q){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 if(i>=COD1_ACTOR_CAPACITY)return 0;
 a=cod1Actors+i;m=&a->scriptedController;
 if(!a->spawnCompletion.operation)return FreshBootstrapTarget(l);
 return cod1GenericMapOwner.program&&cod1GenericMapOwner.epoch==l->entity.epoch&&
    a->spawnCompletion.program==cod1GenericMapOwner.program&&ActorGenericMapMatches(&cod1GenericMapOwner)&&
    ActorFactoryCompletedTarget(l,q->runtime_identity,q->catalog_identity)&&ActorMapFaceBound(i)&&
    a->alive&&a->serial==l->serial&&a->dynamicTargetApplied==1&&!a->placedTargetApplied&&
    m->actorSerial==l->serial&&m->runtime==q->runtime_identity&&m->catalog==q->catalog_identity&&
    !m->invalid&&!m->resumed4&&m->selectionSerial&&m->lastSelectionFrame&&
    ((m->currentSource>=1&&m->currentSource<=3)||
     m->currentSource==GSC_MAP_COMBAT||m->currentSource==GSC_MAP_REACQUIRE)&&
    m->currentSource==a->mapPath.source&&m->lastSelectionFrame==a->mapPath.frame&&
    !a->turretMount.currentTop&&!a->critical.top&&!a->critical.command_count&&
    a->turretMount.currentStack[0]==a->critical.stack[0]&&
    (a->critical.stack[0]==2||a->critical.stack[0]==4)&&
    a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&a->scriptedAux.record==FRESH_AUX_EMPTY&&
    a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    !cod1NormalRecords[i]&&!cod1MapTrees.projection[i].queued.selection;
}
