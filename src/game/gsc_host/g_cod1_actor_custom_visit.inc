extern GscLocomotionMainResult gsc_session_owned_custom_main(GscSession*,uint64_t,
 GscEntityExecutionCertificate,GscActorCallable);
/* 57878 queues POP. Only G_Cod1MapActorRoute consumes this internal
 * result. The resumed base owns perception and movement in this visit. */
enum { C1_CUSTOM_RESUME_BASE = 3 };
static int ActorCustomPopState(void*ctx,int phase,int state,int related,int*out){
 const cod1ActorRecord_t*a=ctx;
 if(!a||!out)return 0;
 if(state==10&&related==a->turretMount.currentStack[0]&&phase==COD1_ACTOR_STATE_EXIT){*out=0;return 1;}
 /* The gun has already been released. The next base visit handles
  * the regular EXIT3, including the decision to enter combat. */
 if(state==3&&related==10&&phase==COD1_ACTOR_STATE_RESUME&&ActorCustomGunnerBase(a)){*out=0;return 1;}
 /* RESUME1 and RESUME2 need the map pose. Defer the live observation to Route
  * in this same visit, just like the normal POP9. */
 if((state==2||(state==1&&a->scriptedAux.link==FRESH_LINK_UNATTACHED))&&
    state==a->turretMount.currentStack[0]&&related==10&&phase==COD1_ACTOR_STATE_RESUME&&
    a->combat.active){*out=0;return 1;}
 return state==4&&related==10&&phase==COD1_ACTOR_STATE_RESUME&&
   ActorLocomotionState(ctx,phase,state,related,out);
}
static int ActorCustomPop(cod1ActorRecord_t*a,int now){
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t cb={a,ActorCustomPopState};
 const int arrival=ActorCustomArrival(a)||ActorCustomInitialPosition(a);
 if(!ActorCustomCurrent(a)||queue.command_count||queue.top!=1||queue.stack[1]!=10||
    a->scriptedController.revision>=UINT64_MAX-3||a->scriptedController.selectionSerial==UINT64_MAX||
    !a->scriptedAux.revision||(a->turretMount.currentStack[0]!=3&&!arrival&&
     (!a->mapPath.releasedSelection||a->mapPath.releasedSelection>=a->scriptedController.selectionSerial))||
    !Cod1ActorCriticalAppend(&queue,3,0))return 0;
 --queue.top;
 ActorControllerActualRead(a,&actual);
 if(!Cod1ActorStateConsume(&actual,&queue,now,&cb)||actual.top||
    actual.stack[0]!=a->turretMount.currentStack[0]||queue.top||
    queue.stack[0]!=actual.stack[0]||queue.command_count)return 0;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 memset(&a->customReturn,0,sizeof(a->customReturn));
 a->customReturn.selection=a->scriptedController.selectionSerial;
 a->customReturn.frame=a->scriptedController.lastSelectionFrame;
 a->customReturn.aux=a->scriptedAux.revision;
 a->customReturn.parent=cod1EntityLinks[a->owner.slot].parent;
 a->customReturn.function=a->custom244;
 if(actual.stack[0]==3){
  a->customReturn.gunTree=a->mapPath.push.tree;
  a->customReturn.gunSource=a->mapTurret.source;
  a->customReturn.gun=a->mapTurret.gun;
 }else if(arrival){
  a->customReturn.leftFrame=a->mapPath.push.leftFrame;
  a->customReturn.arrivalTree=a->mapPath.push.tree;
  a->customReturn.arrivalGoal=a->mapPath.goal;
 }else if(a->mapPath.nodeStop&&ActorCustomScriptedNode(a)){
  a->customReturn.stoppedGoal=a->mapPath.goal;
 }
 if(a->scriptedAux.link==FRESH_LINK_UNATTACHED)memset(&a->mapPath.push,0,sizeof(a->mapPath.push));
 a->scriptedController.resumed4=1;
 ++a->scriptedController.revision;
 return ActorCustomReturned(a,a->customReturn.frame);
}
/* Inspect only the active 8. A pending replacement enters with a
 * new timestamp. A scripted leave already owns the single POP. */
static int ActorCustomCriticalTimeout(cod1ActorRecord_t*a,int now){
 cod1ActorCriticalState_t queue;
 int limit;
 if(a->turretMount.currentTop!=2||a->critical.command_count)return 1;
 if(!ActorCustomStack(a))return 0;
 limit=ActorMapCriticalLimit(now,a->scriptedController.criticalEnteredMs);
 if(limit<0)return 0;
 if(limit>0)G_Printf("[map critical] owner=%u tick=%d entered=%d limit=%d abort=%d label=%s\n",
   a->owner.slot,now,a->scriptedController.criticalEnteredMs,limit,limit==10000,
   a->criticalHasLabel?a->criticalLabel:"");
 if(limit!=10000)return 1;
 queue=ActorStateQueueKernel(a);
 if(Cod1ActorCriticalEnd(&queue,0)!=COD1_CRITICAL_LEFT)return 0;
 ActorStateQueueCommit(a,&queue);
 return ActorCustomStack(a);
}
static int ActorCustomVisit(GscSession*s,uint64_t id,const C1MCRequest*q,const C1MCPrepared*row,
                            char*error,size_t cap){
 const cod1ActorLease_t*l=&row->lease;
 const unsigned i=l->actorIndex;
 cod1ActorRecord_t*a=cod1Actors+i;
 const cod1SentientRecord_t*t=cod1Sentients+l->sentientIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const GscActorCallable fn=a->custom244;
 const uint64_t selection=m->selectionSerial;
 const int gunner=ActorCustomGunnerPush(a);
 const int push=gunner||ActorCustomGroundPush(a);
 const int arrival=push&&!gunner&&a->mapPath.directInit&&a->goal.assigned;
 const int yielding=push&&!gunner&&!arrival&&a->pathGraphReceipt;
 int replace;
 GscEntityExecutionCertificate cert={0};
 GscLocomotionMainResult run;
 C1MapPathOperation*c=NULL;
 const char*gate="entry";
 uint64_t graph;
 int ok=0;
 if((!push&&!ActorCustomBody(a))||!ActorMapFaceBound(i)||!m->entered||!selection||selection==UINT64_MAX||
    (!push&&!ActorCustomPreviousFrame(m,q->generation))||m->resumed4||m->force250||
    fn.program!=q->binding.bank.program||fn.runtime!=q->binding.key.runtime||
    ((!push||!ActorCustomCoverPush(a))&&(t->claimGraph||t->rawGoal.node0040))||t->rawGoal.entityGoal.epoch||
    cod1MapTrees.projection[i].queued.selection)goto done;
 if(gunner){
  const C1GARecord*r=cod1GenericActors+i;
  gate="released gunner";
  if(!m->initialized||!m->initTask||m->invalid||m->actorSerial!=l->serial||
     a->mapPath.directTree!=row->identity||!ActorMapDirectInitOwner(a,l,fn.program)||
     !m->lastSelectionFrame||!q->generation||m->lastSelectionFrame!=q->generation-1||
     a->mapPath.frame!=m->lastSelectionFrame||a->mapPath.goal!=a->goal.assignment||
     a->mapPath.source!=m->currentSource||a->mapPath.category!=7||a->mapPath.kind||
     a->mapPath.push.selection||a->mapPath.push.frame||a->mapPath.push.tree||
     a->mapPath.push.registration||a->mapPath.push.lower||a->mapPath.push.heldNode||
     cod1NormalRecords[i]||!row->identity||!r->notify||r->notify->ownerIdentity!=row->identity||
     r->notify->serial==UINT64_MAX||r->runtime!=m->runtime||r->catalog!=m->catalog||
     memcmp(&r->lease,l,sizeof(*l)))goto done;
 }else if(push){
  gate=arrival?"arrival owner":yielding?"yielding position owner":"stationary owner";
  if(!ActorMapRouteScriptOwner(l,a,NULL,q->generation,row->identity,fn.program,0)||
     a->mapPath.push.heldNode||a->mapPath.push.lower||a->mapPath.push.selection)goto done;
  if(arrival){
   if(!ActorCustomArrival(a)||!ActorCustomArrivalEntry(a)||
      a->mapPath.push.frame||a->mapPath.push.tree||a->mapPath.push.registration||
      a->mapPath.contact.serial||a->mapTraverse.serial||a->mapTurret.source||
      a->mapPath.category!=(m->currentSource==1?7:m->currentSource==GSC_MAP_REACQUIRE?2:1)||a->mapPath.kind||
      (a->defaults.pathWords[(0x6f8-0x374)/4]>>16)>32)goto done;
  }else if(yielding){
   if(m->currentSource!=1||a->mapPath.timeout<=q->now||
      a->defaults.allocation.cell025c!=7||!ActorCustomPositionStop(a)||!ActorMapTravelStop(a,q->now)||
      a->mapPath.push.frame||a->mapPath.push.tree||a->mapPath.push.registration||
      a->mapTraverse.serial||a->mapTurret.source)goto done;
  }else if(!ActorControllerUnrouted(a)||a->pathGraphReceipt||
     (a->goal.assigned&&!ActorCustomStoppedNode(a))||
     a->mapPath.directInit||a->mapPath.directTree||!a->mapPath.releasedSerial)goto done;
 }else if(a->turretMount.currentStack[1]==9){
  const C1NormalRecord*n=cod1NormalRecords[i];
  gate="scripted owner";
  if(!ActorCustomSet(a)||m->currentSource!=4||!n||!n->value.clip||!n->mapRegistration||
     n->mapIdentity!=row->identity||n->updated!=level.previousTime||
     n->mapSelection!=selection||memcmp(&n->lease,l,sizeof(*l))||
     (a->combat.active&&(!ActorMapRestartPosition(l,a)||
      !ActorMapScriptedPush(a,row->identity,n->mapRegistration)))||
     a->mapPath.frame||a->mapPath.source||a->mapPath.goal||
     !ActorMapLiveRecord(cod1GenericActors+i,&cod1ActorXAnim[i].tree,n))goto done;
  /* Same position proof as the first base-4 visit: the actual post-init
   * position, untouched raw goal, no script claim or synthetic path. */
  gate="position";
  if(!a->goal.assignment){
   if(!ActorMapDeathPosition(l,a,&graph)||!ActorLeaseValid(l)||!G_Cod1GscMapPoseCurrent(q,row))goto done;
   memcpy(a->goal.position,t->rawGoal.position,12);
   a->goal.assignment=1;a->goalGraphReceipt=graph;
  }
 }else if(!ActorCustomSelectionOwner(a,1)||cod1NormalRecords[i])goto done;
 gate="goal";
 if(!ActorMapRouteGoal(l,a)||!G_Cod1GscMapPoseCurrent(q,row)||!ActorLeaseValid(l))goto done;
 gate="critical";
 if(!ActorCustomCriticalTimeout(a,q->now))goto done;
 replace=push||ActorCustomSet(a)||(a->turretMount.currentTop==2&&a->critical.top==1);
 c=calloc(1,sizeof(*c));if(!c)goto done;
 if(push){
  a->mapPath.push.selection=selection;
  a->mapPath.push.frame=q->generation;
  a->mapPath.push.tree=row->identity;
  a->mapPath.push.registration=cod1GenericActors[i].notify->serial;
  a->mapPath.push.heldNode=t->rawGoal.node0040;
  if(arrival||yielding)a->mapPath.push.lower=a->defaults.pathWords[(0x6f8-0x374)/4]>>16;
 }
 a->mapPath.frame=q->generation;a->mapPath.goal=a->goal.assignment;
 a->mapPath.source=GSC_MAP_CUSTOM;a->mapPath.kind=1;
 a->mapPath.category=a->critical.top==2?a->defaults.allocation.cell025c:
    a->nativeMode264?a->nativeMode264:4;
 gate="MAIN";
 cert.owner=l->entity;cert.serial=l->serial;cert.current=ActorInheritedCertificate;
 run=gsc_session_owned_custom_main(s,id,cert,fn);
 if(!run.ok){
  if(error&&cap&&*run.error)Q_strncpyz(error,run.error,cap);
  goto done;
 }
 gate="retained owner";
 if(!G_Cod1GscMapPoseCurrent(q,row)||!ActorLeaseValid(l)||!ActorCustomCurrent(a)||
    memcmp(&a->custom244,&fn,sizeof(fn))||m->selectionSerial!=selection+replace||
    m->lastSelectionFrame!=q->generation||cod1NormalRecords[i]||!ActorMapRouteGoal(l,a))goto done;
 if(run.ok==GSC_MAP_OVERLAY_ENDED){
  gate="POP10";
  if(ActorCustomPop(a,q->now))ok=C1_CUSTOM_RESUME_BASE;
  goto done;
 }
 if(run.ok!=GSC_MAP_MAIN_RUNNING)goto done;
 c->frame.clock.q=q;c->frame.clock.owner=*row;c->frame.borrowed=row;c->frame.request=*q;
 c->frame.record=cod1GenericActors[i].revision;c->frame.tree=cod1ActorXAnim[i].tree.revision;
 c->customSelection=m->selectionSerial;
 gate="favorite";
 if(!ActorMapPublishCurrent(&c->frame))goto done;
 if(a->favoriteEnemy10f8.epoch){
  cod1ActorLease_t target;
  if(!SentientLeaseForEntity(&a->favoriteEnemy10f8,&target)||!ActorVisibilityBinding(a,&target)||
     !ActorObservationWriteBody(l,cod1Sentients+target.sentientIndex,&target))goto done;
 }else if(a->favoriteEnemy10f8.slot||a->favoriteEnemy10f8.generation)goto done;
 gate="sight";
 ok=ActorMapPathObserve(c,error,cap)&&ActorMapPathPlanning(c)&&ActorCustomCurrent(a)&&
    m->selectionSerial==c->customSelection&&m->lastSelectionFrame==q->generation&&
    !memcmp(&a->custom244,&fn,sizeof(fn));
done:
 if(!ok){
  G_Printf("[custom Think] owner=%u/%u tick=%d gate=%s function=%d/%d selection=%llu\n",
    l->entity.slot,l->entity.generation,q->now,gate,fn.module,fn.function,(unsigned long long)selection);
  if(error&&cap&&!*error)snprintf(error,cap,"actor %u/%u custom Think: %s",l->entity.slot,l->entity.generation,gate);
 }
 free(c);
 return ok;
}
