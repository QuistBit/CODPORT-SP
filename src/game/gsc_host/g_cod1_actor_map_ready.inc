/* A suppressed clock grants no transition. A retained death MAIN can
 * continue manual playback using its separately recorded pass. */
extern int FoleyPrivateQueuedController(const GscEntityRef*,int,uint64_t,uint64_t*);
/* A returned state-9 record no longer participates in prefix dispatch.
 * A running ordinary MAIN still owns its animation clock on later frames. */
/* setgoalnode in a running MAIN has no state-9 record. Bind its actual
 * actor, sparse tree and graph receipt on both sides of node callbacks. */
static int ActorMapStoredGoal(const cod1ActorLease_t*,const cod1ActorRecord_t*);
/* A script may delete an actor as soon as its goal notification resumes.
 * Validate the same owner without copying a goal-write snapshot into
 * each of the delete transaction's repeated lifetime checks. */
static const char*ActorMapRunningGoalProblem(const cod1ActorLease_t*l,int writing){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1GARecord*r=cod1GenericActors+i;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const C1FaceFrame*f=cod1FaceFrames+i;
 if(!a->alive||!ActorGenericMapMatches(&cod1GenericMapOwner)||cod1GenericMapOwner.epoch!=l->entity.epoch)
    return "goal actor or map";
 if(!ActorMapFaceBound(i)||memcmp(l,&r->lease,sizeof(*l)))return "goal face owner";
 if(cod1MapTrees.projection[i].queued.selection)return "goal queued selection";
 if(!ActorLocomotionControllerCurrent(a,l->serial))return "goal locomotion controller";
 if(!m->initTask||m->force250||m->resumed4||!m->selectionSerial)return "goal controller state";
 if(!GscMapControllerSource(m->currentSource)||m->currentSource!=a->mapPath.source)
    return "goal MAIN source";
 if(!m->lastSelectionFrame||m->lastSelectionFrame!=a->mapPath.frame)return "goal selection frame";
 if(m->nativeClass268!=a->mapPath.kind)return "goal movement class";
 if(m->runtime!=r->runtime||m->catalog!=r->catalog||!ActorMapControllerStack(a))return "goal state stack";
 if(a->motion.active||a->motion.model||a->stationaryGoal||a->pathPlanning)return "goal motion";
 if(!a->mapPath.goal||a->mapPath.goal>a->goal.assignment)return "goal assignment";
 if(!!cod1ActorGoalBusy!=writing||(writing&&cod1ActorGoalCancelled))return "goal operation";
 if(!ActorMapStoredGoal(l,a))return "goal target";
 if(f->tick>level.time||f->count||f->nextNote)return "goal notification cursor";
 if(!(f->done&&!f->open||(!f->done&&f->open&&G_Cod1GscMapPathPartial(l,f->identity,f->frame))))
    return "goal face frame";
 if(C1PFShort(p,0x380)?(a->pathGraphReceipt!=a->goalGraphReceipt||
    !C1PFData(p,g_entities[l->entity.slot].r.currentOrigin)):a->pathGraphReceipt!=0)return "goal path";
 return NULL;
}
static int ActorMapRunningGoalSnapshot(const cod1ActorLease_t*l,C1MapGoalOwner*out){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const C1GARecord*r=cod1GenericActors+i;
 memset(out,0,sizeof(*out));
 out->controller=a->scriptedController;out->aux=a->scriptedAux.revision;
 out->program=cod1GenericMapOwner.program;out->bank=cod1GenericMapOwner.id;
 out->early=cod1GenericMapOwner.early;out->peer=cod1GenericMapPeer;
 out->resources=cod1LocoResources.revision;out->revision=r->revision;out->tree=cod1FaceFrames[i].identity;
 out->slot=cod1ActorXAnim[i].tree.revision;out->registration=r->notify->serial;
 return 2;
}
/* A setgoalnode following animscripted in the same wake runs before the
 * queued PUSH is consumed. Keep this admission local to the node setter,
 * separate from ordinary movement, stance, deletion and follow checks. */
static int ActorMapNodeGoalCapture(const cod1ActorLease_t*l,C1MapGoalOwner*out){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const int writing=!!cod1ActorGoalBusy;
 uint64_t frame;
 if(!a->mapPath.frame||a->scriptedAux.prefix!=FRESH_PREFIX_QUEUE_COMMITTED)
  return ActorMapGoalCapture(l,out);
 if(!a->alive||!ActorGenericMapMatches(&cod1GenericMapOwner)||cod1GenericMapOwner.epoch!=l->entity.epoch||
    !ActorMapFaceBound(i)||cod1MapTrees.projection[i].queued.selection||
    f->count||f->nextNote||!f->frame||f->frame==UINT64_MAX)return -1;
 if(f->tick==level.previousTime&&f->done&&!f->open)frame=f->frame+1;
 else if(f->tick==level.time&&((f->done&&!f->open)||
         (!f->done&&f->open&&G_Cod1GscMapPathPartial(l,f->identity,f->frame))))frame=f->frame;
 else return -1;
 if(!ActorMapTravelPushNode(a,frame,0)||
    !ActorMapRouteScriptOwner(l,a,NULL,frame,f->identity,cod1GenericMapOwner.program,writing))return -1;
 return ActorMapRunningGoalSnapshot(l,out);
}
static int ActorMapRunningGoalOwner(const cod1ActorLease_t*l,C1MapGoalOwner*out,int writing){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const char*problem=ActorMapRunningGoalProblem(l,writing);
 if(problem){
  if(g_debugMove.integer||(!writing&&a->mapPath.goal<a->goal.assignment))
   G_Printf("[map goal] refused owner=%u tick=%d reason=%s writing=%d source=%d action=%d top=%d/%d pending=%d goals=%llu/%llu path=%d\n",
    l->entity.slot,level.time,problem,writing,m->currentSource,m->timer28,
    a->turretMount.currentTop,a->critical.top,a->critical.command_count,a->mapPath.goal,
    a->goal.assignment,C1PFShort((const unsigned char*)a->defaults.pathWords,0x380));
  return -1;
 }
 return ActorMapRunningGoalSnapshot(l,out);
}
/* The ally array still contains a lethally hit combatant until 59510
 * detaches its Sentient. A follow order in that same script wave must
 * update the formation while leaving SET 6 and the physical claim to
 * EXIT. This is a Sentient edit, never a new movement selection. */
static int ActorMapFollowCapture(const cod1ActorLease_t*l,C1MapGoalOwner*out){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 if(a->alive){
  const int owner=ActorMapGoalCapture(l,out);
  /* A linked passenger's script node cannot start a follow order. */
  return (owner==4||owner==5)&&a->scriptedAux.link==FRESH_LINK_ATTACHED?-1:owner;
 }
 if(!cod1GenericMapOwner.program||!a->critical.command_count)return 0;
 if((a->turretMount.currentStack[0]!=1&&a->turretMount.currentStack[0]!=2)||
    !ActorMapPendingCommand(a,NULL)||!ActorGenericMapMatches(&cod1GenericMapOwner)||
    cod1GenericMapOwner.epoch!=l->entity.epoch||!ActorMapFaceBound(i)||
    m->actorSerial!=l->serial||!m->initTask||m->force250||m->resumed4||
    a->stationaryGoal||a->turretMount.mounted||cod1NormalRecords[i]||
    a->scriptedAux.record!=FRESH_AUX_EMPTY||a->scriptedAux.link!=FRESH_LINK_UNATTACHED||
    cod1MapTrees.projection[i].queued.selection||(cod1ActorGoalBusy&&cod1ActorGoalCancelled)||
    !f->done||f->open||f->count||f->nextNote||
    (f->tick!=level.previousTime&&f->tick!=level.time)||
    (f->frame!=a->mapPath.frame&&
     (f->tick!=level.time||f->frame<=a->mapPath.frame||f->frame-a->mapPath.frame!=1))||
    (C1PFShort(p,0x380)?(a->pathGraphReceipt!=a->goalGraphReceipt||
       !C1PFData(p,g_entities[l->entity.slot].r.currentOrigin)):a->pathGraphReceipt!=0)||
    !ActorMapStoredGoal(l,a))return -1;
 return ActorMapRunningGoalSnapshot(l,out);
}
/* ActorDamageFinish has already popped state 9 and freed its record.
 * Do not treat this as a completed clip or grant a live actor a resume. */
static int ActorMapDeathPosition(const cod1ActorLease_t*,const cod1ActorRecord_t*,uint64_t*);
static int ActorMapScriptedDeathPose(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const unsigned i=l->actorIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 uint64_t graph;
 const int base=a->turretMount.currentStack[0];
 return ActorDeathLifetime(a)&&(base==4||((base==1||base==2)&&a->combat.active))&&
    ActorMapBaseDeath(a)&&m->currentSource==4&&!m->resumed4&&!m->force250&&
    m->entered&&m->initialized&&m->initTask&&!m->invalid&&m->actorSerial==l->serial&&
    m->selectionSerial&&m->lastSelectionFrame&&
    !a->mapPath.frame&&!a->mapPath.goal&&!a->mapPath.source&&
    /* GAME stores the frame of the initial selection. The VM separately
     * proves that the same task ran in the preceding update. */
    a->mapPath.releasedFrame==m->lastSelectionFrame&&
    a->mapPath.releasedSelection==m->selectionSerial&&a->mapPath.releasedLeaf&&
    a->mapPath.releasedSlot&&a->mapPath.releasedSerial&&a->mapPath.releasedTree&&
    a->mapPath.releasedTree==cod1FaceFrames[i].identity&&
    !a->motion.busy&&!a->motion.active&&!a->motion.model&&!a->stationaryGoal&&
    !cod1NormalRecords[i]&&!cod1MapTrees.projection[i].queued.selection&&
    a->scriptedAux.actorSerial==l->serial&&a->scriptedAux.revision&&
    a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&ActorMapFaceBound(i)&&
    (a->goal.assignment?ActorMapRouteGoal(l,a):ActorMapDeathPosition(l,a,&graph));
}
/* A damage command can immediately be followed by a blast. Its
 * synchronous head query reads the released clip, but a change of
 * controller still needs a strictly newer selection frame. */
static int ActorMapScriptedDeathReady(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,uint64_t frame){
 return a->scriptedController.lastSelectionFrame<frame&&ActorMapScriptedDeathPose(l,a);
}
/* The command is queued after PLAYER think. Wait for a complete next
 * frame, including the previous MAIN's notes, before changing source. */
static int ActorMapInitDeath(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const unsigned i=l->actorIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 uint64_t graph;
 /* Damage can queue SET 6 on an idle actor after INIT, before it has
  * ever owned a MAIN. Bind the real INIT task and its untouched body.
  * The state consumer will acquire the position graph on ENTER. */
 return a->turretMount.currentStack[0]==4&&!m->currentSource&&!m->selectionSerial&&
     ActorDeathLifetime(a)&&ActorMapBaseDeath(a)&&
     ActorMapDirectInitOwner(a,l,cod1GenericMapOwner.program)&&!m->lastSelectionFrame&&
     m->initialized&&m->entered&&m->initTask&&!m->invalid&&!m->force250&&!m->resumed4&&
     m->actorSerial==l->serial&&m->runtime&&m->catalog&&
     !a->mapPath.frame&&!a->mapPath.goal&&!a->mapPath.source&&!a->mapPath.contact.serial&&
     !a->mapPath.directInit&&!a->mapPath.directTree&&!a->mapPath.releasedFrame&&
     !a->mapPath.releasedSelection&&!a->mapPath.releasedTree&&!a->mapPath.releasedLeaf&&
     !a->mapPath.releasedSerial&&!a->mapPath.releasedSlot&&!a->mapPath.push.selection&&
     !a->motion.busy&&!a->motion.active&&!a->motion.model&&!a->stationaryGoal&&
     !cod1NormalRecords[i]&&!cod1MapTrees.projection[i].queued.selection&&
     a->scriptedAux.actorSerial==l->serial&&a->scriptedAux.revision&&
     a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
     a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&ActorMapFaceBound(i)&&ActorMapDeathPosition(l,a,&graph);
}
/* Damage can unwind state 10 before an earlier Actor samples this
 * target. Bind the outgoing selection to the same INIT tree for both
 * that sight read and SET 6. The sight reader checks its own clock. */
static int ActorMapCustomDeathPose(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const unsigned i=l->actorIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return m->currentSource==GSC_MAP_CUSTOM&&a->turretMount.currentStack[0]==4&&
    a==cod1Actors+i&&m->actorSerial==l->serial&&ActorMapGoalDeath(a)&&
    a->mapPath.directTree==cod1FaceFrames[i].identity&&
    !a->motion.busy&&!a->motion.active&&!a->motion.model&&!a->stationaryGoal&&
    !cod1NormalRecords[i]&&!cod1MapTrees.projection[i].queued.selection&&
    ActorMapDirectInitOwner(a,l,a->custom244.program)&&ActorMapRouteGoal(l,a)&&ActorMapFaceBound(i);
}
static int ActorMapDeathReady(const C1MCPrepared*row,uint64_t frame){
 const cod1ActorLease_t*l=&row->lease;
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const int base=a->turretMount.currentStack[0];
 if((base==1||base==2||base==4)&&m->currentSource==4)return ActorMapScriptedDeathReady(l,a,frame);
 if(base==4&&!m->currentSource&&!m->selectionSerial)return frame&&ActorMapInitDeath(l,a);
 if(base==4&&m->currentSource==GSC_MAP_CUSTOM)
  return frame&&m->lastSelectionFrame==frame-1&&ActorMapCustomDeathPose(l,a);
 return ActorDeathLifetime(a)&&a->goalGraphReceipt&&
    (base==6?ActorMapDeathSource(a):base==3?ActorMapGunnerDeath(a):
     base==4?ActorMapGoalDeath(a):
     (base==1||base==2)&&a->combat.active&&a->combat.receipt==a->goalGraphReceipt)&&
    a->mapPath.frame&&a->mapPath.frame==m->lastSelectionFrame&&m->lastSelectionFrame<frame&&
    m->selectionSerial&&m->actorSerial==l->serial&&m->entered&&m->initTask&&!m->invalid&&
    !m->force250&&!m->resumed4&&m->nativeClass268==a->mapPath.kind&&m->currentSource==a->mapPath.source&&
    (base==3||GscMapOrdinarySource(m->currentSource))&&((base==6)==(m->currentSource==GSC_MAP_DEATH))&&
    !a->motion.busy&&!a->motion.active&&!a->motion.model&&!a->pathPlanning&&!a->stationaryGoal&&
    !cod1NormalRecords[i]&&!cod1MapTrees.projection[i].queued.selection&&
    a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    (base==4||a->mapPath.goal==a->goal.assignment)&&ActorMapRouteGoal(l,a)&&ActorMapFaceBound(i);
}
/* The outgoing MAIN still owns this pose between lethal damage and
 * the next state selection. Limit access to the borrowed tag reader.
 * Its clock, tree and tag receipts are checked again by ActorMapEyeRead. */
static int ActorMapPendingTagLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 const cod1ActorRecord_t*a;
 if(!cod1EntityReady||level.spawning||level.restarted||!ActorClockLease(ref,l)||
    cod1ActorEngineSceneBusyEpoch==ref->epoch||!ActorMapFaceBound(l->actorIndex))return 0;
 a=cod1Actors+l->actorIndex;
 return !a->alive&&(ActorMapPendingCommand(a,NULL)||ActorMapInitDeath(l,a)||
   (a->scriptedController.currentSource==4&&ActorMapScriptedDeathPose(l,a))||
   (a->turretMount.currentStack[0]==3&&ActorMapGunnerDeath(a)));
}
/* 6AA70 selects opponents. Physical location traces can independently
 * intersect a neutral body with actor contents until 596A7. The pose
 * reader must still bind the selected death MAIN and the face frame.
 * 72F60 detaches the target at action 401. */
static int ActorMapFallingLease(const GscEntityRef*ref,cod1ActorLease_t*l,int physical){
 const cod1ActorRecord_t*a;
 unsigned team;
 if(!cod1EntityReady||level.spawning||level.restarted||!ActorClockLease(ref,l)||
    cod1ActorEngineSceneBusyEpoch==ref->epoch||!ActorMapFaceBound(l->actorIndex))return 0;
 a=cod1Actors+l->actorIndex;
 team=cod1Sentients[l->sentientIndex].defaults.team;
 if(a->alive||!a->spatial.linked||(team!=1&&team!=2&&!(physical&&team==3)))return 0;
 /* The sight pass may run after EXIT 9 or 10 and before the target
  * handles SET 6. Only a sight read may borrow that released pose. */
 if(a->turretMount.currentStack[0]!=6)
  return !physical&&(ActorMapPendingCommand(a,NULL)||ActorMapInitDeath(l,a)||ActorMapCustomDeathPose(l,a)||
       (a->scriptedController.currentSource==4&&ActorMapScriptedDeathPose(l,a))||
       (a->turretMount.currentStack[0]==3&&ActorMapGunnerDeath(a)));
 return ActorMapDeathSource(a)&&a->scriptedController.timer28==400&&
   a->scriptedController.currentSource==GSC_MAP_DEATH&&
   a->scriptedController.lastSelectionFrame==a->mapPath.frame&&
   a->scriptedController.selectionSerial&&a->scriptedController.entered&&!a->scriptedController.invalid;
}
static int ActorMapDeathSightLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 return ActorMapFallingLease(ref,l,0);
}
/* The death MAIN starts a blend on self whose child clears it after
 * wait 0.05. SET 6 has already replaced the outgoing combat owner.
 * A tag effect can run on the last completed pose or during the very
 * next STEP, before the next selection. MapSessionPathCommand binds
 * body commands to the MAIN. The independent face reader validates
 * its own trigger, leaf, command and registration on both sides. */
static int ActorMapDeathBlendLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 const C1FaceFrame*f;
 if(!cod1EntityReady||level.spawning||level.restarted||!ActorClockLease(ref,l)||
    cod1ActorEngineSceneBusyEpoch==ref->epoch||!ActorMapFaceBound(l->actorIndex))return 0;
 a=cod1Actors+l->actorIndex;m=&a->scriptedController;f=cod1FaceFrames+l->actorIndex;
 return ActorMapDeathSource(a)&&a->spatial.linked&&!a->turretMount.mounted&&
    m->timer28==400&&m->currentSource==GSC_MAP_DEATH&&m->actorSerial==l->serial&&
    m->lastSelectionFrame==a->mapPath.frame&&m->selectionSerial&&m->entered&&!m->invalid&&
    !f->suppressed&&!f->count&&!f->nextNote&&
    ((m->lastSelectionFrame==f->frame&&f->done==1&&!f->open)||
     (m->lastSelectionFrame&&f->frame>m->lastSelectionFrame&&f->frame-m->lastSelectionFrame==1&&
      f->tick==level.time&&f->gameFrame==level.framenum&&f->identity&&
      ((f->open==1&&!f->done&&G_Cod1GscMapPathPartial(l,f->identity,f->frame))||
       (!f->open&&f->done==1&&G_Cod1GscMapPathStepped(l,f->identity,f->frame)))));
}

/* A delayed node order can reach the Sentient before 59510 detaches
 * it. Keep the first death MAIN and the original position owner. */
static int ActorMapDeathNodeCapture(const cod1ActorLease_t*l,C1MapGoalOwner*out){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 const C1FaceFrame*f=cod1FaceFrames+i;
 cod1ActorLease_t checked;
 if(a->alive||!ActorMapDeathBlendLease(&l->entity,&checked)||!ActorSameSenseOwner(l,&checked)||
    a->goal.assignment!=1||a->goal.assigned||a->initialGoalAssignment||
    !ActorGenericMapMatches(&cod1GenericMapOwner)||cod1GenericMapOwner.epoch!=l->entity.epoch||
    cod1MapTrees.projection[i].queued.selection||cod1NormalRecords[i]||
    (f->tick!=level.previousTime&&f->tick!=level.time)||!f->identity||
    (s->defaults.team!=1&&s->defaults.team!=2)||s->rawGoal.node0040||s->claimGraph||
    s->rawGoal.entityGoal.epoch||s->followSerial||
    a->stationaryGoal||a->motion.busy||a->motion.active||a->motion.model||
    a->mapPath.contact.serial||C1PFWord((const unsigned char*)a->defaults.pathWords,0x380))return -1;
 /* A spawned actor can set its position between scripted clips.
  * SET 6 keeps the outgoing selection and position in that case. */
 if(a->positionAssignment){
  const uint64_t prior=a->mapPath.deathSelection;
  if(a->positionAssignment!=a->goal.assignment||
     !a->spawnCompletion.operation||a->spawnCompletion.serial!=l->serial||
     !a->dynamicTargetApplied||a->placedTargetApplied||a->mapPath.deathFrom!=4||
     a->mapPath.deathGoal!=a->goal.assignment||!prior||prior==UINT64_MAX||
     a->scriptedController.selectionSerial!=prior+1||
     a->combat.active||a->combat.receipt||a->combat.enemy.epoch||
     a->turretMount.claimedNode40||a->pathPlanning||a->pathGraphReceipt)return -1;
 }else if(!ActorMapUnroutedDeath(a)||a->scriptedController.selectionSerial!=1)return -1;
 if(!ActorMapStoredGoal(l,a))return -1;
 return ActorMapRunningGoalSnapshot(l,out);
}

/* Action 401 removes the sentient from target selection. The death
 * MAIN still owns the original actor and its HEAD until BodyTransfer.
 * The Session checks that the reader is a thread on this very actor. */
static int ActorMapDeathSelfLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 if(!cod1EntityReady||level.spawning||level.restarted||!ActorClockLease(ref,l)||
    cod1ActorEngineSceneBusyEpoch==ref->epoch||!ActorMapFaceBound(l->actorIndex))return 0;
 a=cod1Actors+l->actorIndex;m=&a->scriptedController;
 return ActorMapDeathSource(a)&&a->spatial.linked&&!a->turretMount.mounted&&
    cod1Sentients[l->sentientIndex].defaults.team==4&&m->timer28==401&&
    m->currentSource==GSC_MAP_DEATH&&m->actorSerial==l->serial&&
    m->lastSelectionFrame==a->mapPath.frame&&m->selectionSerial&&m->entered&&!m->invalid;
}

/* initAnimTree -> UpdateAnimPose writes the same typed field after
 * ExitProne, on the selected death MAIN. No ordinary setter borrows it. */
static int ActorMapDeathClockLease(const GscEntityRef*ref,cod1ActorLease_t*l,uint64_t predictionFrame){
 const cod1ActorRecord_t*a;
 const C1FaceFrame*f;
 if(!cod1EntityReady||level.spawning||level.restarted||!ActorClockLease(ref,l)||
    cod1ActorEngineSceneBusyEpoch==ref->epoch||!ActorMapFaceBound(l->actorIndex))return 0;
 a=cod1Actors+l->actorIndex;f=cod1FaceFrames+l->actorIndex;
 return ActorMapDeathSource(a)&&a->scriptedController.currentSource==GSC_MAP_DEATH&&
    a->scriptedController.lastSelectionFrame==a->mapPath.frame&&
    f->tick==level.time&&!f->count&&!f->nextNote&&f->gameFrame==level.framenum&&
    ((predictionFrame==f->frame&&ActorMapSuppressedDeath(a,f))||
     (!f->open&&f->done&&(f->frame==a->mapPath.frame||
       (f->frame==predictionFrame&&predictionFrame>a->mapPath.frame)))||
     (predictionFrame==f->frame&&f->open&&!f->done&&f->frame>a->mapPath.frame&&
       G_Cod1GscMapPathPartial(l,f->identity,f->frame)));
}
static int ActorMapDeathPoseLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 return ActorMapDeathClockLease(ref,l,0);
}
/* Lethal damage queues SET 6 before the outgoing MAIN is replaced.
 * A note can resume the outgoing movement or pain MAIN, or the
 * selected death MAIN in its own STEP. Each still needs the exact
 * owner row and the VM's retained root task. */
extern int G_Cod1GscMapPoseStore(const cod1ActorLease_t*,uint64_t,const GscEntityRef*,
 const GscStringCastValue*,uint64_t,uint64_t,uint64_t,uint64_t,int,uint64_t,int);
/* Stop on a held cover node can finish a stance and ask for the
 * facing of that same node in the lethal STEP. Limit this exception to
 * the runtime reader. ActorClaimRead still checks the claim, graph and
 * allocation before the field can return a node reference. */
static int ActorMapPendingCoverRead(const GscEntityRef*ref,const char*name,cod1ActorLease_t*l){
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 const C1FaceFrame*f;
 if(!ref||!name||Q_stricmp(name,"node")||!cod1EntityReady||level.spawning||level.restarted||
    cod1ActorEngineSceneBusyEpoch==ref->epoch||!ActorClockLease(ref,l))return 0;
 a=cod1Actors+l->actorIndex;m=&a->scriptedController;f=cod1FaceFrames+l->actorIndex;
 return a->turretMount.currentStack[0]==1&&a->turretMount.claimedNode40&&
    !a->turretMount.mounted&&a->spatial.linked&&!a->motion.busy&&
    ActorMapPendingCommand(a,NULL)&&m->currentSource==1&&m->timer28==100&&
    m->initialized&&m->initTask&&m->actorSerial==l->serial&&!m->force250&&!m->resumed4&&
    a->mapPath.category==7&&!a->mapPath.kind&&!a->pathPlanning&&!a->pathGraphReceipt&&
    !C1PFWord((const unsigned char*)a->defaults.pathWords,0x380)&&
    a->defaults.allocation.cell0120==4&&m->runtime==f->runtime&&m->catalog==f->catalog&&
    ActorMapFaceBound(l->actorIndex)&&f->open==1&&!f->done&&!f->suppressed&&
    f->tick==level.time&&f->gameFrame==level.framenum&&
    f->frame>m->lastSelectionFrame&&f->frame-m->lastSelectionFrame==1;
}
/* Stop completes the stance and starts a named idle on the same
 * search route before the queued SET 6 consumes it. Both commands
 * still need the pending death, current goal and selection. */
static int ActorMapPendingSearchStop(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 return a->mapPath.source==GSC_MAP_REACQUIRE&&a->turretMount.currentStack[0]==2&&
    !a->turretMount.claimedNode40&&m->timer28>=203&&m->timer28<=206&&
    a->mapPath.category==2&&!a->mapPath.kind&&a->defaults.allocation.cell0120==4&&
    !a->pathPlanning&&!a->stationaryGoal&&!m->force250&&!m->resumed4&&
    a->pathGraphReceipt==a->goalGraphReceipt&&C1PFData(p,a->nativeData.entity.origin);
}
static int ActorMapResumedPoseWrite(const GscEntityRef*ref,const GscStringCastValue*value,cod1ActorLease_t*l){
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 const C1FaceFrame*f;
 const gentity_t*e;
 if(!cod1EntityReady||level.spawning||level.restarted||!ActorClockLease(ref,l)||
    cod1ActorEngineSceneBusyEpoch==ref->epoch)return 0;
 a=cod1Actors+l->actorIndex;f=cod1FaceFrames+l->actorIndex;m=&a->scriptedController;
 e=g_entities+ref->slot;
 if(a->alive)return 0;
 if(m->currentSource==GSC_MAP_DEATH){
  if(a->turretMount.currentStack[0]!=6||!ActorLocomotionControllerCurrent(a,l->serial)||
     a->pathPlanning||a->stationaryGoal||m->force250||m->resumed4||
     /* A death note can resume in STEP or in the final script drain.
      * After sight detaches, require the same selected death owner and
      * the corpse collision transition in either phase. */
     (m->timer28!=400&&!(m->timer28==401&&ActorMapDeathSource(a)&&
                         a->nativeData.entity.nativeContents==CONTENTS_CORPSE))||
     !m->selectionSerial||m->lastSelectionFrame!=a->mapPath.frame)return 0;
 }else if(!ActorMapPendingCommand(a,NULL))return 0;
 /* A fatal hit from an earlier actor can precede the victim's clock.
  * A sleeping RUN can publish its final stance in this same VM wave.
  * Keep the previous pose clock closed and prove the upcoming row and
  * retained MAIN in the host, without advancing either clock here.
  * An approaching fighter can still run on base 1 (100) before
  * switching to the combat base (211 or 215). */
 const int upcoming=!f->open&&f->done==1&&f->tick==level.previousTime&&
    level.previousTime<level.time&&level.framenum>0&&f->gameFrame==level.framenum-1&&
    f->frame&&f->frame<UINT64_MAX&&f->frame==m->lastSelectionFrame&&
    m->lastSelectionFrame==a->mapPath.frame&&m->currentSource>=1&&m->currentSource<=3&&
    a->mapPath.category==1&&
    ((a->turretMount.currentStack[0]==1&&m->timer28==100)||
     (a->turretMount.currentStack[0]==2&&(m->timer28==211||m->timer28==215)));
 if(f->open||upcoming){
  if(!upcoming&&(f->open!=1||f->done))return 0;
  if(m->currentSource==GSC_MAP_DEATH){
   if(!ActorMapDeathSource(a))return 0;
  }else if(m->currentSource>=1&&m->currentSource<=3){
   /* A final gait transition can report a stance after a fatal hit
    * has queued SET 6, before that transition exits its own STEP. */
   if(a->mapPath.kind||(a->mapPath.category!=1&&a->mapPath.category!=7)||
      a->defaults.allocation.cell0120!=4||a->pathPlanning||a->stationaryGoal||
      m->force250||m->resumed4)return 0;
  }else if(m->currentSource==GSC_MAP_REACQUIRE){
   if(!ActorMapPendingSearchStop(a))return 0;
  }else{
   /* The combat MAIN can still own the end of a stance transition
    * when a blast has queued SET 6 on this very animation tick. Only
    * an unmounted, stationary combat base can finish it here. */
   if(m->currentSource==GSC_MAP_COMBAT){
    if(a->turretMount.currentStack[0]!=2||m->timer28!=200||
       a->defaults.allocation.cell0120!=3)return 0;
   }else if(m->currentSource!=GSC_MAP_PAIN||a->defaults.allocation.cell0120!=1)return 0;
   if(a->mapPath.category!=4||a->mapPath.kind||a->pathGraphReceipt||a->pathPlanning||
      C1PFWord((const unsigned char*)a->defaults.pathWords,0x380)||
      a->stationaryGoal||m->force250||m->resumed4)return 0;
  }
 }else if(f->done!=1)return 0;
 if(!a->spatial.linked||!e->r.linked||
    e->r.contents||e->clipmask||e->client||e->r.bmodel||e->physicsObject||e->neverFree||
    (e->r.svFlags&(SVF_CASTAI|SVF_BOT))||a->turretMount.mounted||
    a->motion.busy||a->motion.active||a->motion.model||
    !m->initialized||!m->initTask||m->actorSerial!=l->serial||m->runtime!=f->runtime||m->catalog!=f->catalog||
    !ActorMapFaceBound(l->actorIndex)||f->suppressed||f->count||f->nextNote||
    (!upcoming&&(f->tick!=level.time||f->gameFrame!=level.framenum||
      f->frame<=m->lastSelectionFrame||f->frame-m->lastSelectionFrame!=1)))return 0;
 return G_Cod1GscMapPoseStore(l,f->identity,ref,value,m->runtime,m->catalog,
     m->selectionSerial,f->frame+upcoming,m->currentSource,m->lastSelectionFrame,upcoming?2:f->open);
}
/* Only a selected death MAIN can predict movement of a dead Actor.
 * A corpse, a reused slot or a queued transition is not that controller. */
int G_Cod1ActorMapPredictionRead(const GscEntityRef*ref,const C1MCRequest*q,
 C1MCPrepared*row,uint64_t*selection,uint64_t*selected){
 cod1ActorLease_t lease;
 const C1FaceFrame*f;
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 if(!q||!ref||!row||!selection||!selected||!q->generation||cod1NativeAnimEnabled||
    cod1NativeDObjEnabled||!ActorGenericMapMatches(&q->binding.bank)||
    !ActorMapDeathClockLease(ref,&lease,q->generation))return 0;
 f=cod1FaceFrames+lease.actorIndex;a=cod1Actors+lease.actorIndex;m=&a->scriptedController;
 if(f->frame!=q->generation||!m->selectionSerial||m->resumed4||!m->initTask||
    m->runtime!=q->binding.key.runtime||m->catalog!=q->binding.key.catalog||
    m->runtime!=f->runtime||m->catalog!=f->catalog||
    !ActorLocomotionControllerCurrent(a,lease.serial)||!ActorMapRouteGoal(&lease,a)||
    !ActorPredictionResources())return 0;
 row->lease=lease;row->identity=f->identity;
 *selection=m->selectionSerial;*selected=m->lastSelectionFrame;
 return 1;
}
/* An ending combat child may finish its eye blends after death MAIN
 * was selected. The animation clock can already have stepped once when
 * the scheduler runs this child, before the next controller visit. A
 * still open row needs the same live STEP bucket as the blends. Only
 * stopLookAt can borrow this path. Its state write rechecks the exact
 * tree, projection and clock on both sides of the VM callbacks. */
static int ActorMapDeathLookLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 const C1FaceFrame*f;
 if(!cod1EntityReady||level.spawning||level.restarted||!ActorClockLease(ref,l)||
    cod1ActorEngineSceneBusyEpoch==ref->epoch||!ActorMapFaceBound(l->actorIndex))return 0;
 a=cod1Actors+l->actorIndex;f=cod1FaceFrames+l->actorIndex;m=&a->scriptedController;
 if(!ActorMapDeathSource(a)||m->currentSource!=GSC_MAP_DEATH||!m->entered||m->invalid||
    !m->selectionSerial||m->actorSerial!=l->serial||m->runtime!=f->runtime||m->catalog!=f->catalog||
    !m->lastSelectionFrame||m->lastSelectionFrame!=a->mapPath.frame||
    f->poisoned||f->count||f->nextNote||f->suppressed)return 0;
 if(f->frame==m->lastSelectionFrame)return f->done&&!f->open&&
    ((f->tick==level.time&&f->gameFrame==level.framenum)||
     (f->tick==level.previousTime&&f->tick<level.time&&f->gameFrame>=0&&
      f->gameFrame<INT_MAX&&f->gameFrame+1==level.framenum));
 return f->frame>m->lastSelectionFrame&&f->frame-m->lastSelectionFrame==1&&
    f->tick==level.time&&f->gameFrame==level.framenum&&
    ((!f->open&&f->done)||(f->open&&!f->done&&
      G_Cod1GscMapPathPartial(l,f->identity,f->frame)));
}
static int ActorMapPendingCoverTransition(const cod1ActorLease_t*,const cod1ActorRecord_t*);
/* The scheduler already holds a completed, same-frame clock. A pending
 * scripted record owns its own dispatch and always takes priority. */
static int ActorMapFirstVisit(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const unsigned i=l->actorIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return !a->combat.active&&!a->combat.receipt&&!a->mapPath.frame&&!a->mapPath.source&&
    !a->mapPath.goal&&!a->pathGraphReceipt&&!a->mapPath.contact.serial&&
    !cod1NormalRecords[i]&&!cod1MapTrees.projection[i].queued.selection&&
    ActorMapNewController(a,l,cod1GenericMapOwner.program)&&ActorControllerUnrouted(a)&&
    (!a->spawnCompletion.operation||ActorFactoryCompletedTarget(l,m->runtime,m->catalog))&&
    ActorMapFaceBound(i);
}
/* The caller already checked a running route and the scripted queue.
 * A stored position alone is not a request for this first node visit. */
static int ActorMapFirstDispatch(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 if(!a->spawnCompletion.operation&&(a->scriptedController.selectionSerial||
    (!a->initialGoalAssignment&&!ActorMapPlacedFollow(l,a))))return 0;
 return ActorMapFirstVisit(l,a)?3:-1;
}
/* A placed actor can receive setgoalnode after INIT, before a scripted
 * PUSH. It has a real postinit target, but no spawn operation or MAIN.
 * Prove the idle base state without admitting a factory visit or claiming
 * the destination cover. Selection still needs its own queue and clock. */
static int ActorMapPlacedGoalReady(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const unsigned i=l->actorIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return !a->spawnCompletion.operation&&a->alive&&a->serial==l->serial&&l->serial&&
    ActorRefEqual(&a->owner,&l->entity)&&a->positionPostinit&&a->targetAttempted&&
    a->placedTargetApplied&&!a->dynamicTargetApplied&&
    (!a->stationaryGoal||(a->stationaryGoal==1&&!a->goal.assigned&&!a->goalGraphReceipt&&
      !a->initialGoalAssignment&&a->stationaryGoalTick>=0&&a->stationaryGoalTick<=level.time&&
      a->spatial.linked&&g_entities[l->entity.slot].r.linked&&
      ActorMapRawGoalCurrent(l,a->nativeData.entity.origin)))&&
    m->initialized&&m->entered&&m->initTask&&!m->invalid&&m->actorSerial==l->serial&&
    m->runtime&&m->catalog&&!m->currentSource&&!m->selectionSerial&&!m->lastSelectionFrame&&
    !m->resumed4&&!m->force250&&!a->combat.active&&!a->combat.receipt&&!a->pathPlanning&&
    !a->mapPath.frame&&!a->mapPath.source&&!a->mapPath.goal&&!a->pathGraphReceipt&&
    !a->mapPath.contact.serial&&!a->mapPath.directInit&&!a->mapPath.directTree&&
    !a->mapPath.releasedFrame&&!a->mapPath.releasedSelection&&!a->mapPath.releasedLeaf&&
    !a->mapPath.releasedSerial&&!a->mapPath.releasedSlot&&!a->mapPath.releasedTree&&
    !a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&!a->critical.top&&
    a->critical.stack[0]==4&&!a->critical.command_count&&!a->motion.busy&&!a->motion.model&&
    a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&a->scriptedAux.record==FRESH_AUX_EMPTY&&
    a->scriptedAux.link==FRESH_LINK_UNATTACHED&&!cod1NormalRecords[i]&&
    !cod1MapTrees.projection[i].queued.selection&&ActorControllerUnrouted(a)&&
    FreshBootstrapTarget(l)&&ActorMapFaceBound(i);
}
/* A spawn thread can queue the first scripted PUSH and set its
 * destination before the controller consumes that PUSH. The order owns
 * the INIT actor, not a running record or a first movement selection.
 * A spawner can link the actor to its animation anchor in this window.
 * Revalidate the live link at both goal reads, before any body entry. */
static int ActorMapQueuedInitGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 const unsigned i=l->actorIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return a->alive&&ActorMapDirectInitOwner(a,l,cod1GenericMapOwner.program)&&
    !a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&!a->turretMount.mounted&&
    a->critical.top==1&&a->critical.stack[0]==4&&a->critical.stack[1]==9&&
    a->critical.command_count==1&&a->critical.commands[0].operation==2&&a->critical.commands[0].state==9&&
    a->scriptedAux.actorSerial==l->serial&&a->scriptedAux.admitted==1&&
    a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED&&a->scriptedAux.record==FRESH_AUX_EMPTY&&
    EntityLinkScripted(a)&&!cod1NormalRecords[i]&&!cod1MapTrees.projection[i].queued.selection&&
    !a->combat.active&&!a->combat.receipt&&!a->stationaryGoal&&!a->pathPlanning&&!a->pathGraphReceipt&&
    !a->motion.busy&&!a->motion.active&&!a->motion.model&&
    !a->mapPath.frame&&!a->mapPath.source&&!a->mapPath.goal&&!a->mapPath.contact.serial&&
    !a->mapPath.directInit&&!a->mapPath.directTree&&!a->mapPath.releasedFrame&&!a->mapPath.releasedSelection&&
    !a->mapPath.releasedLeaf&&!a->mapPath.releasedSerial&&!a->mapPath.releasedSlot&&!a->mapPath.releasedTree&&
    m->initialized&&m->entered&&!m->invalid&&m->initTask&&m->actorSerial==l->serial&&m->runtime&&m->catalog&&
    !m->currentSource&&!m->selectionSerial&&!m->lastSelectionFrame&&!m->resumed4&&!m->force250&&
    (!a->spawnCompletion.operation||ActorFactoryCompletedTarget(l,m->runtime,m->catalog))&&
    ActorControllerUnrouted(a)&&ActorMapFaceBound(i);
}
/* Pin the actual placed or spawned owner and the unchanged INIT tree
 * across both node reads. Neither source has selected its first MAIN. */
static int ActorMapInitialGoalOwner(const cod1ActorLease_t*l,C1MapGoalOwner*out){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1GARecord*r=cod1GenericActors+i;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const int queued=a->critical.command_count!=0;
 if(!ActorGenericMapMatches(&cod1GenericMapOwner)||cod1GenericMapOwner.epoch!=l->entity.epoch||
    !(queued?ActorMapQueuedInitGoal(l,a):
      a->spawnCompletion.operation?ActorMapFirstVisit(l,a):ActorMapPlacedGoalReady(l,a))||
    memcmp(&r->lease,l,sizeof(*l))||m->runtime!=r->runtime||
    m->catalog!=r->catalog||f->count||f->nextNote||f->tick>level.time||
    /* Dialogue can run after INIT and before either body entry.
     * Pin the independent face registration across both node reads. */
    !ActorMapBeforeBody(r)||cod1ActorGoalCancelled||
    /* setgoalpos at the current origin can supersede an earlier node.
     * Its nonzero assignment is a sequence number, not a graph handle. */
    (!a->stationaryGoal&&
     (a->goal.assignment?!ActorMapStoredGoal(l,a):(a->goal.assigned||a->goalGraphReceipt))))return -1;
 out->record=queued?(const void*)a->critical.commands:NULL;
 out->controller=*m;out->aux=a->scriptedAux.revision;
 out->program=cod1GenericMapOwner.program;out->bank=cod1GenericMapOwner.id;
 out->early=cod1GenericMapOwner.early;out->peer=cod1GenericMapPeer;
 out->resources=cod1LocoResources.revision;out->revision=r->revision;out->tree=f->identity;
 out->slot=cod1ActorXAnim[i].tree.revision;out->registration=r->notify->serial;
 return 3;
}
/* A closed STEP can have no MAIN to publish. Keep the look clock on
 * that actor's idle frame so the first body pose advances exactly once.
 * There are no eye bones or animation weights to sample before MAIN. */
static void ActorMapIdleLookClock(const cod1ActorLease_t*l,int now){
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*c=&a->scriptedController;
 C1ActorLookClock*clock=cod1ActorLookClocks+i;
 if(clock->epoch==l->entity.epoch&&clock->lease==l->serial&&clock->tick==level.previousTime&&
    now==level.time&&clock->tick>=0&&clock->tick<now&&
    a->alive&&c->initialized&&c->entered&&c->actorSerial==l->serial&&!c->invalid&&
    !c->currentSource&&!c->selectionSerial&&!c->lastSelectionFrame&&!a->mapPath.frame&&
    !cod1NormalRecords[i]&&!cod1MapTrees.projection[i].queued.selection)
  clock->tick=now;
}
/* 5039A can retire the last path during movement, after the travel
 * MAIN has been selected. Keep that owner only across the next
 * decision on the same goal and the same solid. It cannot supply
 * points for another movement step. */
static int ActorMapWallRetired(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const unsigned hit=a->defaults.lifeWords[(0x35c-0x26c)/4];
 const int base=a->combat.active?2:4;
 /* 5B136 rechecks a missing approach. For an unclaimed search step
  * retired against world geometry, 5AE40 also consumes an empty path
  * on the next visit. No movement or claimed observation point here. */
 if(a->combat.active&&((m->timer28!=215&&(m->timer28!=211||hit!=2046))||
    a->turretMount.claimedNode40||a->combat.coverRoot||
    a->combat.receipt!=a->goalGraphReceipt||!ActorMapCombatGaitSelection(a)))return 0;
 return a->alive&&!a->pathPlanning&&!a->pathGraphReceipt&&
   a->goalGraphReceipt&&a->mapPath.goal&&a->mapPath.goal==a->goal.assignment&&
   !a->turretMount.mounted&&a->turretMount.currentStack[0]==base&&!a->turretMount.currentTop&&
   a->critical.stack[0]==base&&!a->critical.top&&!a->critical.command_count&&
   a->serial&&m->actorSerial==a->serial&&m->entered&&!m->invalid&&!m->force250&&!m->resumed4&&
   m->selectionSerial&&m->lastSelectionFrame&&m->lastSelectionFrame==a->mapPath.frame&&
   m->currentSource==a->mapPath.source&&(m->currentSource==2||m->currentSource==3)&&
   !m->nativeClass268&&!a->mapPath.kind&&!a->mapPath.contact.serial&&
   !a->mapPath.singleWait&&a->mapPath.timeout>=0&&a->mapPath.timeout<=level.time&&!ActorMapYieldState(a)&&
   a->mapPath.category==1&&a->defaults.allocation.cell025c==1&&
   (a->defaults.allocation.cell0120==2||a->defaults.allocation.cell0120==4)&&
   !a->defaults.cell0774&&!C1PFWord((const unsigned char*)a->defaults.pathWords,0x380)&&
   hit&&hit!=2047&&!a->contacts.hit.actorSerial&&ActorContactCurrent(hit,&a->contacts.hit);
}
/* Failure-only receipt. Do not query the game, NAV or VM a second time
 * to explain a rejection. Each check below still runs in its original order. */
static int ActorMapRunningReject(const C1MCPrepared*row,const char*reason){
 const cod1ActorRecord_t*a=cod1Actors+row->lease.actorIndex;
 const cod1ActorScriptedController_t*c=&a->scriptedController;
 G_Printf("[map run] refused owner=%u tick=%d reason=%s selected=%llu path=%llu goals=%llu/%llu assigned=%d source=%u/%u kind=%d/%d action=%d alive=%d combat=%d cover=%d claim=%d stack=%d/%d:%d resumed=%d planned=%d/%d:%d category=%d queued=%d:%d/%d record=%d link=%d motion=%d/%d planning=%d graph=%llu/%llu/%llu route=%d/%d tail=%d orient=%d wait=%d single=%d pair=%llu/%llu peer=%u contact=%llu retry=%d\n",
  row->lease.entity.slot,level.time,reason,c->lastSelectionFrame,a->mapPath.frame,
  (uint64_t)a->mapPath.goal,(uint64_t)a->goal.assignment,a->goal.assigned,
  c->currentSource,a->mapPath.source,c->nativeClass268,a->mapPath.kind,c->timer28,
  a->alive,a->combat.active,a->combat.coverRoot,a->turretMount.claimedNode40!=0,
  a->turretMount.currentStack[0],a->turretMount.currentStack[1],a->turretMount.currentTop,c->resumed4,
  a->critical.stack[0],a->critical.stack[1],a->critical.top,a->mapPath.category,
  a->critical.command_count,a->critical.commands[0].operation,a->critical.commands[0].state,
  a->scriptedAux.record,a->scriptedAux.link,a->motion.active,a->motion.busy,a->pathPlanning,
  (uint64_t)a->combat.receipt,(uint64_t)a->pathGraphReceipt,(uint64_t)a->goalGraphReceipt,
  C1PFShort((const unsigned char*)a->defaults.pathWords,0x380),
  C1PFShort((const unsigned char*)a->defaults.pathWords,0x382),
  C1PFShort((const unsigned char*)a->defaults.pathWords,0x38a),
  a->defaults.allocation.cell0120,a->mapPath.timeout,a->mapPath.singleWait,
  a->avoidance778.serial,a->avoidance77c.serial,a->avoidance77c.owner.slot,
  a->mapPath.contact.serial,a->defaults.cell0774);
 return -1;
}
static int ActorMapRunningPath(const C1MCPrepared*row,uint64_t frame){
 const unsigned i=row->lease.actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*c=&a->scriptedController;
 if(!a->alive)return ActorMapDeathReady(row,frame)?3:ActorMapRunningReject(row,"death");
 if(!a->mapPath.frame||!c->selectionSerial||!GscMapControllerSource(c->currentSource))return 0;
 if(a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED)return 0;
 if(a->mapPath.goal&&a->goal.assignment>a->mapPath.goal){
  C1MapGoalOwner owner={0};
  if(c->lastSelectionFrame>=frame)return ActorMapRunningReject(row,"replaced-frame");
  return ActorMapRunningGoalOwner(&row->lease,&owner,0)==2?3:ActorMapRunningReject(row,"replaced-goal");
 }
 if(!ActorMapFaceBound(i))return ActorMapRunningReject(row,"face");
 if(c->currentSource!=a->mapPath.source)return ActorMapRunningReject(row,"source");
 if(c->lastSelectionFrame!=a->mapPath.frame||c->lastSelectionFrame>=frame)
  return ActorMapRunningReject(row,"frame");
 if(c->nativeClass268!=a->mapPath.kind||c->resumed4)return ActorMapRunningReject(row,"class");
 if(a->mapPath.goal!=a->goal.assignment)return ActorMapRunningReject(row,"assignment");
 if(!ActorLocomotionControllerCurrent(a,row->lease.serial))return ActorMapRunningReject(row,"controller");
 if(!ActorMapRouteGoal(&row->lease,a))return ActorMapRunningReject(row,"goal");
 if(!ActorMapControllerPath(a)&&!ActorMapPendingCoverTransition(&row->lease,a)&&!ActorMapWallRetired(a))
  return ActorMapRunningReject(row,"path");
 return 3;
}
static int ActorMapControllerReady(const C1MCPrepared*row,int now,uint64_t generation){
 cod1ActorLease_t actual;
 uint64_t serial=0;
 const C1FaceFrame*f;
 unsigned i;
 int ready;
 if(!row||!generation||now!=level.time||!row->identity||
    (i=row->lease.actorIndex)>=COD1_ACTOR_CAPACITY||
    row->lease.entity.epoch!=cod1EntityEpoch)return -1;
 ready=ActorMapPreparedState(row);
 if(ready<0)return ActorMapRunningReject(row,"allocation");
 if(!ready)return 0;
 f=cod1FaceFrames+i;
 if(!ActorClockLease(&row->lease.entity,&actual)||memcmp(&actual,&row->lease,sizeof(actual))||
    f->identity!=row->identity||!ActorScriptedClockSelected(i)||f->gameFrame!=level.framenum||
    f->tick!=now||f->frame!=generation||f->open||f->count||f->nextNote||f->poisoned||
    memcmp(&f->lease,&row->lease,sizeof(f->lease)))return ActorMapRunningReject(row,"clock");
 if(!f->done&&!ActorMapSuppressedDeath(cod1Actors+i,f))return 0;
 if(ActorCustomRequested(cod1Actors+i)&&
    !(cod1Actors[i].scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED&&
      ActorCustomScriptQueue(cod1Actors+i)))return 3;
 ready=ActorMapRunningPath(row,generation);
 if(ready)return ready;
 ready=FoleyPrivateQueuedController(&row->lease.entity,now,generation,&serial);
 if(!ready){
  ready=ActorMapFirstDispatch(&row->lease,cod1Actors+i);
  if(!ready)ActorMapIdleLookClock(&row->lease,now);
  return ready<0?ActorMapRunningReject(row,"first"):ready;
 }
 if(ready<0){
  const cod1ActorRecord_t*a=cod1Actors+i;
  G_Printf("[map ready] refused owner=%u tick=%d source=%u top=%d resume=%d selection=%llu record=%d goal=%d motion=%d queued=%d\n",row->lease.entity.slot,now,a->scriptedController.currentSource,a->turretMount.currentTop,a->scriptedController.resumed4,a->scriptedController.selectionSerial,a->scriptedAux.record,a->goal.assigned,a->motion.active,a->critical.command_count);
 }
 return ready==1&&serial!=row->lease.serial?ActorMapRunningReject(row,"queued-owner"):ready;
}

extern int G_Cod1GscMapPoseCurrent(const C1MCRequest *,const C1MCPrepared *);
/* GAME 4E535 -> 6B3E0 runs once, before 73A80 and state dispatch.
 * Even a zero timestamp participates. Another Actor can have filled
 * this Sentient's nearest cache since the end of its previous Think. */
static void ActorMapExpireSuppression(cod1ActorRecord_t*a,cod1SentientRecord_t*s,int now){
 const int32_t wait=a->defaults.allocation.suppressionwait;
 unsigned i;
 for(i=0;i<sizeof(a->suppressionPlanes)/sizeof(a->suppressionPlanes[0]);i++){
  Cod1ActorSuppressionPlane*p=a->suppressionPlanes+i;
  const uint32_t delta=(uint32_t)now-p->since;
  int32_t age;
  memcpy(&age,&delta,sizeof(age));
  if(age>=wait||(p->friendly&&age>=300)){
   p->since=0;
   s->observation58=0;
  }
 }
}
int G_Cod1MapControllerBegin(const C1MCRequest*q,const C1MCPrepared*row){
 const cod1ActorLease_t*l;
 int ready;
 if(!q||!row||row->body||!G_Cod1GscMapPoseCurrent(q,row))return -1;
 ready=ActorMapControllerReady(row,q->now,q->generation);
 if(ready<=0)return ready;
 l=&row->lease;
 if(l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorLeaseValid(l))return -1;
 ActorMapExpireSuppression(cod1Actors+l->actorIndex,cod1Sentients+l->sentientIndex,q->now);
 return ready;
}

/* This transfer runs between completed Actor visits. Reuse the map clock's
 * allocation and resource checks at each configstring callback. */
typedef struct {
 C1MCOperation clock;
 const C1MCPrepared *borrowed;
 C1MCRequest request;
 uint64_t record,tree;
} C1MapPoseCall;
static int ActorMapPublishCurrent(void*ctx){
 const C1MapPoseCall*c=ctx;
 const C1MCOperation*o=c?&c->clock:NULL;
 const C1MCRequest*q=o?o->q:NULL;
 unsigned i;
 if(!q||!c->borrowed||cod1MapActorCall||!ActorMapOutsideClock()||
    (i=o->owner.lease.actorIndex)>=COD1_ACTOR_CAPACITY||
    memcmp(q,&c->request,sizeof(*q))||memcmp(c->borrowed,&o->owner,sizeof(o->owner))||
    !G_Cod1GscMapPoseCurrent(q,c->borrowed)||!ActorMapClockOwner(o))return 0;
 const C1FaceFrame*f=cod1FaceFrames+i;
 return !f->open&&(f->done||ActorMapSuppressedDeath(cod1Actors+i,f))&&!f->count&&!f->nextNote&&
    f->tick==q->now&&f->frame==q->generation&&
    f->gameFrame==q->gameFrame&&c->record==cod1GenericActors[i].revision&&
    c->tree==cod1ActorXAnim[i].tree.revision;
}
#include "g_cod1_actor_path_step.inc"
static int ActorMapProneFrame(C1MapPoseCall*);
static int ActorMapLookFrame(C1MapPoseCall*,int*);
static int ActorMapDeathGroundFrame(C1MapPoseCall*);
#include "../cod1_gsc/gsc_damage_command.h"
#include "g_cod1_actor_hurt.inc"
extern int G_Cod1GscMapDeferredEvent(const C1MCRequest*,const C1MCPrepared*,int,int32_t);
/* 4E6E8..4E743 (E0467). One tail per outer Think, after all controller
 * visits. A previously prevented death depends on the prospective stack,
 * not on the current allowdeath field. This is native integer damage from
 * WORLD, with a null direction and the Actor's current position. */
static int ActorMapDeferredHit(C1MapPoseCall*c){
 const C1MCRequest*q=c->clock.q;
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 gentity_t*e;
 C1ScriptDamage input={0},plan;
 cod1ActorCriticalState_t states;
 const uint64_t runtime=q->binding.key.runtime;
 int32_t amount;
 int killed,filter;
 float point[3],coefficient;
 /* D0 survives the native handler. A pending or entered death never
  * schedules another hit. A later allocation has its own zeroed D0. */
 if(!G_Cod1GscHurtDrain(q,c->borrowed))return 0;
 if(!a->alive||!a->deathPendingD0)return 1;
 if(!ActorMapPublishCurrent(c)||
    !G_Cod1ActorDamageDeferredRead(l->entity,l->serial,&amount))return 0;
 if(!amount)return 1;
 filter=ActorDamageFilter(a,runtime);
 if(filter==C1_DAMAGE_IGNORED)return 1;
 if(filter!=C1_DAMAGE_APPLIED||!G_Cod1DamageTableCurrent(l->entity.epoch)||
    !G_Cod1GscMapDeferredEvent(q,c->borrowed,DD_CHECK,0)||!ActorMapPublishCurrent(c)||
    !G_Cod1ActorDamageDeferredRead(l->entity,l->serial,&amount)||!amount||
    !a->alive||!G_Cod1DamageTableCurrent(l->entity.epoch)||
    ActorDamageFilter(a,runtime)!=C1_DAMAGE_APPLIED)return 0;
 e=g_entities+l->entity.slot;
 coefficient=cod1DamageTable.values[C1_DAMAGE_SCRIPT_LOCATION];
 if(!isfinite(coefficient)||coefficient<0)return 0;
 memcpy(point,e->r.currentOrigin,sizeof(point));
 if(!isfinite(point[0])||!isfinite(point[1])||!isfinite(point[2]))return 0;
 /* The WORLD event still has a null direction. Carry only the protected
  * impact into the Actor animation fields so a deferred pain/death visit
  * can read a deterministic damageYaw without borrowing another hit. */
 if(a->deferredDirectionValid){
  input.hasActorVector=1;
  memcpy(input.direction,a->deferredDirection,sizeof(input.direction));
 }
 input.amount=amount;states=ActorStateQueueKernel(a);
 if(!SDTake(SD_ACTOR,e->health,a->allowDeathCC,coefficient,&states,input,&plan)||
    plan.prevented||!plan.take||!ActorDamageAdmitted(a,runtime,&plan))return 0;
 e->health=a->nativeData.entity.health=plan.after;
 /* As in 18800, publish damage before re-reading health and applying
  * the -999 floor. Never restore health into a replacement allocation. */
 if(!G_Cod1GscMapDeferredEvent(q,c->borrowed,DD_DAMAGE,plan.take)||!ActorMapPublishCurrent(c))return 0;
 killed=G_Cod1ActorDamageAfterNotify(l->entity,l->serial);
 if(killed<0)return 0;
 if(killed){
  if(!G_Cod1GscMapDeferredEvent(q,c->borrowed,DD_DEATH,0)||!ActorMapPublishCurrent(c))return 0;
 }
 return G_Cod1ActorDamageComplete(l->entity,l->serial,runtime,point,&plan,killed)&&
        G_Cod1GscMapPoseCurrent(q,c->borrowed)&&ActorLeaseValid(l);
}
#include "g_cod1_actor_map_mounted_pose.inc"
/* 4E685: invalidate the nearest-node result once at the common end
 * of an Actor think, after movement and touch. State changes can dispatch
 * again before reaching this point. Keep the node and fallback byte for
 * 735D0: a new lookup without candidates can still use the old pointer. */
static int ActorMapEndThink(C1MapPoseCall*c,unsigned body,int mounted,char*error,size_t cap){
 const cod1ActorLease_t*l=&c->clock.owner.lease;
 if(l->kind!=COD1_ACTOR_LEASE_ACTOR||l->actorIndex>=COD1_ACTOR_CAPACITY)return 0;
 if(cod1Actors[l->actorIndex].mapPath.frame&&(!body||(!mounted&&!ActorMapMotionStep(c,error,cap))))return 0;
 if(!ActorMapPublishCurrent(c)||!ActorLeaseValid(l))return 0;
 cod1Sentients[l->sentientIndex].observation58=0;
 return 1;
}
int G_Cod1MapActorPublish(const C1MCRequest*q,const C1MCPrepared*row,char*error,size_t cap){
 unsigned i,j,body=0;
 int mounted;
 C1MapPoseCall call={0};
 c1asp14Packet_t packet;
 c1asp14Decoded_t decoded;
 C1MapClipRead read;
 GscEntityRef ref;
 const c1XAnimTree_t*tree;
 if(!q||!row||(i=row->lease.actorIndex)>=COD1_ACTOR_CAPACITY||
    !G_Cod1GscMapPoseCurrent(q,row))return 0;
 ref=row->lease.entity;tree=&cod1ActorXAnim[i].tree;
 call.clock.q=q;call.clock.owner=*row;call.borrowed=row;call.request=*q;
 call.record=cod1GenericActors[i].revision;call.tree=tree->revision;
 if(!ActorMapPublishCurrent(&call))return 0;
 mounted=cod1Actors[i].turretMount.mounted;
 if((mounted&&!ActorMapMountedPose(&call))||!C1XAnimCollectPose(tree,&packet,&decoded))return 0;
 for(j=0;j<decoded.leaves;j++){
  unsigned resource=decoded.resource[j],n=c1asp14Source[resource];
  if(strcmp(cod1GenericNames[n].name,c1asp14Name[resource])||
     !ActorMapClipRead(n,ref.epoch,&read))return 0;
  if(C1AGT14_Descendant(cod1GenericDefinitions,n,5))body=n;
 }
 if(!ActorMapEndThink(&call,body,mounted,error,cap))return 0;
 if(!body)return ActorMapDeferredHit(&call);
 {
  const uint64_t before=tree->revision;
  int changed;
  if(!(cod1Actors[i].alive?ActorMapProneFrame(&call):ActorMapDeathGroundFrame(&call))||
     !ActorMapLookFrame(&call,&changed)||
     (!mounted&&!(cod1Actors[i].mapPath.frame?ActorMapGoalFrame(&call):
                                               ActorMapScriptedPositionFrame(&call))))return 0;
  if((changed||before!=tree->revision)&&!C1XAnimCollectPose(tree,&packet,&decoded))return 0;
 }
 if(!ActorPronePosePacket(cod1Actors+i,q->now,packet.controller)||
    !ActorPublishUnmounted(&ref,q->now,ActorMapPublishCurrent,&call,&packet)||
    !ActorMapPublishCurrent(&call))return 0;
 if(g_debugMove.integer&&(q->now%1000==0||cod1Actors[i].scriptedController.lastSelectionFrame==q->generation&&
    (cod1Actors[i].scriptedController.selectionSerial==1||q->now%500==0)))
  G_Printf("[map pose] owner=%u tick=%d clip=%u phase=%.5f leaves=%u models=%u wire=%d at=%.1f %.1f %.1f\n",
    ref.slot,q->now,body,cod1GenericActors[i].nodes[body].phase,decoded.leaves,
    cod1Actors[i].dobj.summary.modelCount,g_entities[ref.slot].s.cod1TurretActorVersion,
    g_entities[ref.slot].r.currentOrigin[0],g_entities[ref.slot].r.currentOrigin[1],g_entities[ref.slot].r.currentOrigin[2]);
 return ActorMapDeferredHit(&call);
}

#include "g_cod1_actor_map_route.inc"
