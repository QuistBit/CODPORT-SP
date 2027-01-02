/* E0508: animcustom already admitted (or rejected) PUSH 10 and reduced
 * conflicting overlays. Consume that exact queue. Do not select by label,
 * manufacture a successful POP 9 or treat category 4 as scripted state 9. */
/* A scripted 9 remembers when it was selected. Its previous UPDATE is
 * authenticated by the normal record and the retained VM owner. In 10
 * the selector runs every visit and must have completed the prior frame. */
static int ActorCustomPreviousFrame(const cod1ActorScriptedController_t*m,uint64_t frame){
 return m->lastSelectionFrame&&m->lastSelectionFrame<frame&&
   (m->currentSource==4||(m->currentSource==GSC_MAP_CUSTOM&&m->lastSelectionFrame==frame-1));
}
/* A scripted SET 9 replaces the custom action, optionally after
 * leaving its critical transition. DC40 consumes both commands in
 * order. Neither a plain POP nor another custom call matches here. */
static int ActorCustomScriptQueue(const cod1ActorRecord_t*a){
 const int top=a->turretMount.currentTop;
 const int base=a->turretMount.currentStack[0];
 const cod1ActorStateCommand_t*cmd=a->critical.commands;
 if((top!=1&&top!=2)||(base!=4&&base!=1&&base!=2)||
    a->turretMount.currentStack[1]!=10||a->critical.top!=1||
    a->critical.stack[0]!=base||a->critical.stack[1]!=9||
    a->critical.command_count!=top)return 0;
 if(top==2&&(a->turretMount.currentStack[2]!=COD1_CRITICAL_STATE||
    cmd[0].operation!=3||cmd[0].state))return 0;
 return cmd[top-1].operation==1&&cmd[top-1].state==9;
}
static int ActorCustomGroundDomain(const cod1ActorRecord_t*,int);
static int ActorCustomBase(const cod1ActorRecord_t*);
static int ActorCustomScriptOwner(const cod1ActorRecord_t*a,uint64_t program){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const int base=a->turretMount.currentStack[0];
 /* A linked passenger can replace 10 with 9 while combat stays suspended.
  * Keep its position or replacement node and released clip through EXIT10. ENTER9
  * records its own selection on the same tree. A queued POP 8 must
  * leave a transition entered on this combat base, before the SET 9. */
 if(base==2&&(a->scriptedAux.link!=FRESH_LINK_ATTACHED||!EntityLinkScripted(a)||
    (a->turretMount.currentTop==2&&m->criticalEnteredMs<m->base_entered_ms)||
    a->scriptedAux.prefix!=FRESH_PREFIX_QUEUE_COMMITTED||a->scriptedAux.record!=FRESH_AUX_EMPTY||
    !ActorCustomBase(a)||(!a->goal.assigned&&!a->positionAssignment&&
      (!a->spawnCompletion.operation||a->spawnCompletion.serial!=a->serial||
       a->dynamicTargetApplied!=1||a->placedTargetApplied))||
    a->turretMount.claimedNode40||a->combat.coverRoot||a->mapPath.push.heldNode||
    a->mapPath.contact.serial||!a->mapPath.releasedTree||
    a->mapPath.goal!=a->goal.assignment||a->mapPath.source!=GSC_MAP_CUSTOM||
    a->mapPath.kind!=1||a->mapPath.frame!=m->lastSelectionFrame))return 0;
 return ActorCustomScriptQueue(a)&&a->alive&&ActorControllerUnrouted(a)&&
   m->currentSource==GSC_MAP_CUSTOM&&m->nativeClass268==1&&
   a->custom244.program==program&&a->custom244.runtime==m->runtime&&
   a->custom244.module>=0&&a->custom244.function>=0&&
   !memcmp(a->customLabel248,"<custom>",sizeof(a->customLabel248))&&
   !a->pathGraphReceipt&&!a->mapTraverse.serial&&!a->mapTurret.source&&
   !a->mapPath.directInit&&!a->mapPath.directTree&&
   (a->scriptedAux.link==FRESH_LINK_UNATTACHED?ActorCustomGroundDomain(a,1):
    (a->scriptedAux.link==FRESH_LINK_ATTACHED&&!a->mapPath.push.selection&&
     (base==2||(base==4&&!a->combat.active))));
}
static int ActorCustomSet(const cod1ActorRecord_t*a){
 return a->critical.command_count==1&&a->critical.commands[0].operation==1&&
        a->critical.commands[0].state==10;
}
static int ActorCustomRequested(const cod1ActorRecord_t*a){
 return a->alive&&((a->critical.top>=1&&a->critical.stack[1]==10)||
        (a->turretMount.currentTop>=1&&a->turretMount.currentStack[1]==10));
}
/* Actual and planned state are distinct. A MAIN may push 8 inside
 * PlayTransition and still set its flagged animation in this dispatch.
 * Only the canonical push, reduced replace, pop or unchanged stack can
 * keep this particular 10 owner. A new SET 10 is a replacement. */
static int ActorCustomStack(const cod1ActorRecord_t*a){
 const int actual=a->turretMount.currentTop,planned=a->critical.top;
 const cod1ActorStateCommand_t*command=a->critical.commands;
 if((actual!=1&&actual!=2)||(planned!=1&&planned!=2)||
    (a->turretMount.currentStack[0]!=4&&a->turretMount.currentStack[0]!=2&&
      ((a->turretMount.currentStack[0]!=1&&a->turretMount.currentStack[0]!=3)||
       a->turretMount.currentStack[1]!=10))||
    a->turretMount.currentStack[0]!=a->critical.stack[0]||a->critical.stack[1]!=10||
    (actual==2&&a->turretMount.currentStack[2]!=COD1_CRITICAL_STATE)||
    (planned==2&&a->critical.stack[2]!=COD1_CRITICAL_STATE))return 0;
 if(a->turretMount.currentStack[1]==9)
  return actual==1&&planned==1&&ActorCustomSet(a);
 if(a->turretMount.currentStack[1]!=10)return 0;
 if(!a->critical.command_count)return actual==planned;
 if(a->critical.command_count!=1)return 0;
 if(actual==planned)return command->operation==1&&command->state==a->critical.stack[planned];
 return planned==2?(command->operation==2&&command->state==COD1_CRITICAL_STATE):
                   (command->operation==3&&!command->state);
}
static int ActorCustomShape(const cod1ActorRecord_t*a){
 return ActorCustomStack(a)&&
   a->custom244.program&&a->custom244.runtime&&a->custom244.module>=0&&a->custom244.function>=0&&
   !memcmp(a->customLabel248,"<custom>",sizeof(a->customLabel248));
}
/* The vehicle still owns the pose when a group order supersedes the
 * passenger's position. No node claim or movement path is transferred. */
static int ActorCustomPassengerNode(const cod1ActorRecord_t*a){
 const int base=a->turretMount.currentStack[0];
 if(!a->alive||!a->spawnCompletion.operation||a->spawnCompletion.serial!=a->serial||
    a->dynamicTargetApplied!=1||a->placedTargetApplied||a->scriptedAux.link!=FRESH_LINK_ATTACHED||
    a->goal.assigned!=1||!a->goalGraphReceipt||a->positionAssignment||
    a->turretMount.claimedNode40||a->combat.coverRoot||a->mapPath.push.heldNode||
    a->mapPath.contact.serial||a->pathPlanning||a->pathGraphReceipt)return 0;
 /* A passenger can receive the node during boarding or later while
  * the custom MAIN owns its first implicit position. Only a complete
  * chain of node writes can replace the selected position in place. */
 if(base==4&&!a->combat.active&&!a->combat.receipt)
  return a->goal.assignment==1?a->initialGoalAssignment==1:
     a->goal.assignment>1&&!a->initialGoalAssignment&&a->scriptedController.currentSource==GSC_MAP_CUSTOM&&
     a->mapPath.replacement==a->goal.assignment;
 return base==2&&a->combat.active==1&&a->goal.assignment>1&&!a->initialGoalAssignment;
}
/* REPLACE(9,10) does not pop or resume a suspended combat base.
 * Before EXIT9 use the same PUSH witness as a linked clip restart.
 * Once the custom MAIN is installed, that witness is retired and
 * the released clip must precede the live selection on this actor. */
static int ActorCustomBase(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(a->turretMount.currentStack[0]==4){
  if(a->goal.assigned&&!ActorCustomPassengerNode(a))return 0;
  return !a->combat.active&&!a->combat.receipt&&!a->combat.enemy.epoch&&
     !a->mapPath.push.selection&&!a->positionAssignment;
 }
 if(a->turretMount.currentStack[0]!=2||a->combat.active!=1||
    !a->goalGraphReceipt||a->combat.receipt!=a->goalGraphReceipt||
    !a->goal.assignment||a->initialGoalAssignment!=a->positionAssignment||
    (a->goal.assigned?!ActorCustomPassengerNode(a):
     (a->positionAssignment?a->positionAssignment!=a->goal.assignment:a->goal.assignment!=1))||
    a->mapPath.push.lower)return 0;
 if(m->currentSource==4)
  return a->mapPath.push.registration&&ActorMapScriptedPush(a,a->mapPath.push.tree,0);
 return m->currentSource==GSC_MAP_CUSTOM&&!a->mapPath.push.selection&&
    !a->mapPath.push.frame&&!a->mapPath.push.tree&&!a->mapPath.push.registration&&
    a->mapPath.releasedFrame&&a->mapPath.releasedFrame<m->lastSelectionFrame&&
    a->mapPath.releasedSelection&&a->mapPath.releasedSelection<m->selectionSerial&&
    a->mapPath.releasedSerial&&a->mapPath.releasedLeaf&&a->mapPath.releasedSlot;
}
/* The arrival notify can wake a script before the next stationary
 * visit. In that case the incoming walk/run still owns a real path and
 * the original INIT tree, with no preceding scripted leaf. Retire that
 * path only in ENTER10, on the private state being selected. */
static int ActorCustomArrival(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 /* Acquiring an enemy on the initial route changes the base to 2.
  * The same node, path and INIT tree must still own the arrival.
  * The controller compares this opponent with the live Sentient. */
 if(a->turretMount.currentStack[0]==2){
  if(a->combat.active!=1||!a->goalGraphReceipt||a->combat.receipt!=a->goalGraphReceipt||
     a->turretMount.claimedNode40||a->combat.coverRoot)return 0;
  /* The first sight pass inside 10 can rank every opponent out.
   * Keep the selected MAIN for a fully cleared enemy reference.
   * Admission of the original PUSH still requires a real opponent. */
  if(a->combat.enemy.epoch){
   if(a->combat.enemy.epoch!=a->owner.epoch||!a->combat.enemy.generation||
      a->combat.enemy.slot==a->owner.slot)return 0;
  }else if(m->currentSource!=GSC_MAP_CUSTOM||a->combat.enemy.slot||a->combat.enemy.generation)return 0;
 }else if(a->turretMount.currentStack[0]!=4)return 0;
 /* 4E2D0 updates the live range after root motion. Only a crossing
  * recorded during this custom selection can outlive that bit. It
  * belongs to the original PUSH until POP transfers it to RESUME. */
 if(!a->rawGoalCell078f){
  if(a->turretMount.currentStack[0]!=4||!m->lastSelectionFrame||
     a->mapPath.goal!=a->goal.assignment)return 0;
  if(a->mapPath.push.selection){
   const uint64_t left=a->mapPath.push.leftFrame;
   if(!left||!a->mapPath.push.frame||left<a->mapPath.push.frame||left>m->lastSelectionFrame||
      a->mapPath.push.tree!=a->mapPath.directTree||a->mapPath.push.selection>=m->selectionSerial||
      a->customReturn.selection||a->customReturn.leftFrame||m->timer28!=500||
      m->currentSource!=GSC_MAP_CUSTOM||m->nativeClass268!=1||
      a->mapPath.source!=GSC_MAP_CUSTOM||a->mapPath.kind!=1)return 0;
  }else if(!a->customReturn.selection||!a->customReturn.leftFrame||a->mapPath.push.leftFrame||
     a->customReturn.leftFrame>a->customReturn.frame||a->customReturn.frame!=m->lastSelectionFrame||
     a->mapPath.frame!=a->customReturn.frame||a->customReturn.arrivalTree!=a->mapPath.directTree||
     a->customReturn.arrivalGoal!=a->goal.assignment)return 0;
 }else if(a->rawGoalCell078f!=1||a->mapPath.push.leftFrame)return 0;
 /* A dynamic actor can keep its INIT tree while several explicit
  * orders replace the spawn point. The current node must be the one
  * certified by the final write, reached by STOP on the ground. */
 if(a->mapPath.replacement){
  if(a->mapPath.replacement!=a->goal.assignment||a->mapPath.goal!=a->goal.assignment||
     a->goal.assignment<=1||a->initialGoalAssignment||a->turretMount.currentStack[0]!=4||
     !a->alive||!a->serial||!a->spawnCompletion.operation||a->spawnCompletion.serial!=a->serial||
     a->dynamicTargetApplied!=1||a->placedTargetApplied||a->scriptedAux.link!=FRESH_LINK_UNATTACHED||
     (m->currentSource!=1&&m->currentSource!=GSC_MAP_CUSTOM)||m->timer28!=500||
     !a->goalGraphReceipt||a->pathGraphReceipt||a->pathPlanning||a->mapPath.contact.serial||
     a->turretMount.claimedNode40||a->combat.active||a->combat.receipt||a->combat.coverRoot||
     a->defaults.pathWords[(0x6f4-0x374)/4]||ActorMapYieldState(a))return 0;
 }else if(a->initialGoalAssignment!=a->goal.assignment)return 0;
 /* STOP can reach the node long after a detour expired.
  * +770 keeps the old deadline. It cannot grant an active wait,
  * release a remaining peer, or replace a route on ENTER 10. */
 if(a->mapPath.timeout){
  const int tail=C1PFShort((const unsigned char*)a->defaults.pathWords,0x38a);
  if(a->mapPath.timeout<0||a->mapPath.timeout>=level.time||
    a->turretMount.currentStack[0]!=4||m->timer28!=500||
    (m->currentSource!=1&&m->currentSource!=GSC_MAP_CUSTOM)||
    a->mapPath.goal!=a->goal.assignment||a->pathGraphReceipt||a->mapPath.contact.serial||
    a->defaults.cell0774||ActorMapYieldState(a)||a->defaults.pathWords[(0x6f4-0x374)/4]||
    (tail!=2047&&
     /* Retiring both counts can leave the previous blocker at +6FE.
      * It is not a reference. Do not query or reacquire that slot. */
     (!a->mapPath.replacement||tail<=0||tail>=2046||tail==(int)a->owner.slot)))return 0;
 }
 return a->goal.assigned==1&&a->goal.assignment&&
   !a->positionAssignment&&!a->mapPath.singleWait&&
   m->initTask&&a->mapPath.directInit==m->initTask&&
   a->mapPath.directTree&&!a->mapPath.releasedSerial&&!a->mapPath.releasedTree&&
   !a->mapPath.releasedLeaf&&!a->mapPath.releasedSlot&&!a->mapPath.releasedFrame&&
   !a->mapPath.releasedSelection&&!a->mapPath.releasedAux&&!a->mapPath.releasedQueueFrame;
}
/* Lethal damage unwinds 10 without POP, RESUME or a return marker.
 * For a ground arrival the original INIT node and the unconsumed PUSH
 * still identify the outgoing MAIN. SET 6 keeps that witness until its
 * first successful selection replaces the callable. */
static int ActorCustomDeathPath(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const int base=a->turretMount.currentStack[0];
 const unsigned lower=a->defaults.pathWords[(0x6f8-0x374)/4]>>16;
 if(a->alive||a->turretMount.currentTop||a->combat.active||a->combat.coverRoot||
    a->turretMount.claimedNode40||a->pathGraphReceipt||a->pathPlanning||
    a->mapPath.contact.serial||a->mapTraverse.serial||a->mapTurret.source||
    !a->mapPath.directTree||!m->initTask||m->initTask!=a->mapPath.directInit||
    a->mapPath.goal!=a->goal.assignment||a->goal.assigned!=1||a->positionAssignment||
    a->initialGoalAssignment!=a->goal.assignment||a->mapPath.replacement||
    m->force250||m->resumed4||a->customReturn.selection||a->customReturn.frame||a->customReturn.leftFrame||
    a->customReturn.arrivalTree||a->customReturn.arrivalGoal||a->customReturn.gunTree||
    a->scriptedAux.actorSerial!=a->serial||!a->scriptedAux.revision||
    a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||a->scriptedAux.record!=FRESH_AUX_EMPTY||
    a->scriptedAux.link!=FRESH_LINK_UNATTACHED)return 0;
 if(base==6&&m->currentSource==GSC_MAP_DEATH)
  return !a->mapPath.push.selection&&!a->mapPath.push.frame&&!a->mapPath.push.tree&&
     !a->mapPath.push.registration&&!a->mapPath.push.lower&&!a->mapPath.push.heldNode&&!a->mapPath.push.leftFrame;
 if(m->currentSource!=GSC_MAP_CUSTOM||!m->runtime||m->runtime!=a->custom244.runtime||
    !a->custom244.program||a->custom244.program!=cod1GenericMapOwner.program||
    a->custom244.module<0||a->custom244.function<0||
    memcmp(a->customLabel248,"<custom>",sizeof(a->customLabel248))||
    a->mapPath.push.tree!=a->mapPath.directTree||a->mapPath.push.heldNode||
    lower>32||a->mapPath.push.lower!=lower||!a->mapPath.push.selection||
    a->mapPath.push.selection>=m->selectionSerial||!a->mapPath.push.frame||
    a->mapPath.push.frame>m->lastSelectionFrame)return 0;
 if(base==6)return a->mapPath.frame&&a->mapPath.frame-1==m->lastSelectionFrame&&m->timer28==400;
 return base==4&&m->timer28==500&&ActorCustomArrival(a)&&m->nativeClass268==1&&
    a->mapPath.kind==1&&a->mapPath.source==GSC_MAP_CUSTOM&&a->mapPath.frame==m->lastSelectionFrame&&
    a->mapPath.category==a->defaults.allocation.cell025c&&
    (a->mapPath.category==3||a->mapPath.category==4);
}
/* A later PUSH on the same INIT goal can come from STOP after RUN
 * retired the route. Validate the preceding gait before Visit replaces
 * mapPath.source, then check its controller and path again on ENTER. */
static int ActorCustomArrivalEntry(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const unsigned counts=a->defaults.pathWords[(0x6f4-0x374)/4];
 if(a->rawGoalCell078f!=1||a->mapPath.push.leftFrame)return 0;
 if(m->currentSource==1)
  return a->turretMount.currentStack[0]==4&&m->timer28==500&&
     a->defaults.allocation.cell025c==7&&!a->pathGraphReceipt&&!counts;
 if(m->currentSource==GSC_MAP_REACQUIRE)
  return a->turretMount.currentStack[0]==2&&m->timer28==210&&
     a->defaults.allocation.cell0120==4&&!a->pathGraphReceipt&&!counts;
 return (m->currentSource==2||m->currentSource==3)&&
    m->timer28==(a->turretMount.currentStack[0]==2?215:500)&&
    a->pathGraphReceipt&&a->pathGraphReceipt==a->goalGraphReceipt&&(counts&0xffffu);
}
static int ActorCustomArrivalPath(const cod1ActorRecord_t*a){
 const unsigned lower=a->defaults.pathWords[(0x6f8-0x374)/4]>>16;
 if(!ActorCustomArrival(a)||a->mapPath.push.tree!=a->mapPath.directTree||
    !a->mapPath.push.selection||!a->mapPath.push.frame||lower>32||
    a->mapPath.push.lower!=lower)return 0;
 if(!a->turretMount.currentTop||a->turretMount.currentStack[1]==COD1_CRITICAL_STATE)
  return ActorCustomArrivalEntry(a)&&ActorCustomGroundPush(a);
 return !a->pathGraphReceipt&&ActorControllerUnrouted(a);
}
/* STOP can be waiting on another Actor with a live route to a script
 * position. PUSH 10 suspends the wait. Keep the assigned destination
 * separate from node arrival. An initial setgoalpos carries the INIT
 * tree rather than a registration from a previously released clip. */
static int ActorCustomInitialPosition(const cod1ActorRecord_t*a){
 return !a->goal.assigned&&a->goal.assignment==1&&a->initialGoalAssignment==a->goal.assignment&&
    a->positionAssignment==a->goal.assignment&&!a->mapPath.replacement&&
    a->scriptedController.initTask&&a->mapPath.directInit==a->scriptedController.initTask&&
    a->mapPath.directTree&&!a->mapPath.releasedSerial&&!a->mapPath.releasedTree&&
    !a->mapPath.releasedLeaf&&!a->mapPath.releasedSlot&&!a->mapPath.releasedFrame&&
    !a->mapPath.releasedSelection&&!a->mapPath.releasedAux&&!a->mapPath.releasedQueueFrame;
}
static int ActorCustomPositionStop(const cod1ActorRecord_t*a){
 return a->turretMount.currentStack[0]==4&&a->critical.stack[0]==4&&
    a->scriptedController.timer28==500&&a->defaults.allocation.cell0120==2&&
    !a->goal.assigned&&a->goal.assignment&&a->positionAssignment==a->goal.assignment&&
    a->mapPath.goal==a->goal.assignment&&
    (a->mapPath.directInit?ActorCustomInitialPosition(a):
     (!a->initialGoalAssignment&&!a->mapPath.directTree&&a->mapPath.releasedSerial))&&
    a->mapPath.timeout>0&&!a->mapPath.contact.serial&&!a->mapPath.push.leftFrame;
}
/* Visit has validated the outgoing STOP and assigned the PUSH. Only
 * ENTER may retire the path. The path lower index survives that write. */
static int ActorCustomPositionPath(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return ActorCustomPositionStop(a)&&m->currentSource==1&&ActorCustomGroundPush(a)&&
    a->pathGraphReceipt==a->goalGraphReceipt&&a->pathGraphReceipt&&
    a->mapPath.push.selection==m->selectionSerial&&a->mapPath.push.frame&&
    a->mapPath.push.frame-1==m->lastSelectionFrame&&a->mapPath.frame==a->mapPath.push.frame&&
    (a->mapPath.directInit?(!a->rawGoalCell078f&&a->mapPath.push.tree==a->mapPath.directTree):
      (a->mapPath.push.tree==a->mapPath.releasedTree&&
       a->mapPath.push.registration>=a->mapPath.releasedSerial))&&
    a->mapPath.push.lower==a->defaults.pathWords[(0x6f8-0x374)/4]>>16&&
    C1PFData((const unsigned char*)a->defaults.pathWords,g_entities[a->owner.slot].r.currentOrigin);
}
/* A wait on the first position is not a goal notification. The path
 * belongs to STOP until ENTER 10 clears it, leaving the same lower index. */
static int ActorCustomDirectPath(const cod1ActorRecord_t*a){
 if(a->goal.assigned)return ActorCustomArrivalPath(a);
 return ActorCustomInitialPosition(a)&&ActorCustomPositionStop(a)&&
    a->mapPath.push.selection&&a->mapPath.push.frame&&a->mapPath.push.tree==a->mapPath.directTree&&
    (a->pathGraphReceipt?ActorCustomPositionPath(a):a->turretMount.currentTop&&ActorControllerUnrouted(a));
}
/* STOP after a scripted clip can still own the spawned Actor's first
 * target node. It has no path to retire. ActorMapRouteGoal verifies the
 * raw goal, graph and node coordinates before and after the MAIN. */
static int ActorCustomLaterNode(const cod1ActorRecord_t*a){
 return a->turretMount.currentStack[0]==4&&a->critical.stack[0]==4&&
    a->scriptedAux.link==FRESH_LINK_UNATTACHED&&a->spawnCompletion.operation&&
    a->spawnCompletion.serial==a->serial&&a->dynamicTargetApplied==1&&!a->placedTargetApplied&&
    a->goal.assigned==1&&a->goal.assignment>1&&!a->initialGoalAssignment&&
    !a->positionAssignment&&!a->mapPath.replacement&&
    !a->mapPath.directInit&&!a->mapPath.directTree&&!a->stationaryGoal&&
    !a->turretMount.claimedNode40&&!a->combat.coverRoot&&
    !a->combat.active&&!a->combat.receipt&&!a->combat.enemy.epoch;
}
static int ActorCustomScriptedNode(const cod1ActorRecord_t*a){
 return !a->pathGraphReceipt&&ActorCustomLaterNode(a);
}
/* A SET from STOP retains its own PUSH. Only the direct handoff from
 * a playing clip loses that PUSH at EXIT9. */
static int ActorCustomLoopNode(const cod1ActorRecord_t*a){
 const int source=a->scriptedController.currentSource;
 return ActorCustomScriptedNode(a)&&(source==4||(source==GSC_MAP_CUSTOM&&!a->mapPath.nodeStop));
}
static int ActorCustomStoppedNode(const cod1ActorRecord_t*a){
 if(ActorCustomScriptedNode(a)){
  const cod1ActorScriptedController_t*m=&a->scriptedController;
  const uint64_t selection=m->currentSource==GSC_MAP_CUSTOM?m->selectionSerial:a->customReturn.selection;
  const uint64_t prior=a->mapPath.nodeStop?a->mapPath.nodeStop:a->mapPath.releasedSelection;
  if(a->mapPath.goal!=a->goal.assignment||!a->mapPath.releasedSerial||
     !a->mapPath.releasedTree||!a->mapPath.releasedLeaf||!a->mapPath.releasedSlot||
     !a->mapPath.releasedSelection||!a->mapPath.releasedFrame||
     a->mapPath.releasedFrame>=m->lastSelectionFrame)return 0;
  if(m->currentSource==1&&m->timer28==500&&a->critical.top==1&&a->critical.stack[1]==10&&
     a->turretMount.currentTop==1&&
     (a->turretMount.currentStack[1]==COD1_CRITICAL_STATE||a->turretMount.currentStack[1]==10))
   return m->selectionSerial>a->mapPath.releasedSelection&&
     (!a->mapPath.push.selection||a->mapPath.push.selection==m->selectionSerial);
  if(selection<=prior||selection-prior-1!=a->mapPath.nodeResumes)return 0;
  if(a->mapPath.nodeStop){
   if(prior<=a->mapPath.releasedSelection)return 0;
   if(a->turretMount.currentTop)return m->currentSource==GSC_MAP_CUSTOM&&
     a->mapPath.push.selection==prior&&a->mapPath.push.tree==a->mapPath.releasedTree&&
     a->mapPath.push.registration>=a->mapPath.releasedSerial&&
     a->mapPath.push.frame>a->mapPath.releasedFrame&&a->mapPath.push.frame<=m->lastSelectionFrame&&
     !a->mapPath.push.heldNode&&!a->mapPath.push.lower;
  }
  return !a->mapPath.push.selection&&!a->mapPath.push.frame&&!a->mapPath.push.tree&&
    !a->mapPath.push.registration&&!a->mapPath.push.heldNode&&!a->mapPath.push.lower;
 }
 return a->turretMount.currentStack[0]==4&&a->spawnCompletion.operation&&
    a->spawnCompletion.serial==a->serial&&a->dynamicTargetApplied==1&&!a->placedTargetApplied&&
    a->goal.assigned==1&&a->goal.assignment==1&&a->initialGoalAssignment==a->goal.assignment&&
    !a->positionAssignment&&!a->mapPath.replacement&&a->mapPath.goal==a->goal.assignment&&
    !a->mapPath.directInit&&!a->mapPath.directTree&&!a->pathGraphReceipt;
}
/* A critical POP forces selection again even when the callable stays
 * the same. Keep the EXIT9 selection intact. Count only those restarts
 * that passed the previous MAIN and both replacement fences. */
static int ActorCustomNodeSelected(cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!ActorCustomScriptedNode(a))return 1;
 if(m->currentSource==4||m->currentSource==1){
  if(m->currentSource==1&&(!ActorCustomStoppedNode(a)||a->mapPath.push.selection!=m->selectionSerial))return 0;
  a->mapPath.nodeStop=m->currentSource==1?m->selectionSerial:0;
  a->mapPath.nodeResumes=0;
  return 1;
 }
 if(m->currentSource!=GSC_MAP_CUSTOM||m->selectionSerial==UINT64_MAX||
    !ActorCustomStoppedNode(a))return 0;
 ++a->mapPath.nodeResumes;
 return 1;
}
/* SET 10 can directly replace a scripted loop on a later node. Until
 * EXIT9 it owns the recorded PUSH and the live clip. SELECT releases
 * that PUSH, leaving only this clip's registration on the same tree. */
static int ActorCustomGroundLoop(const cod1ActorRecord_t*a,int replacing){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!a->alive||!a->serial||m->actorSerial!=a->serial||!a->goalGraphReceipt||
    a->scriptedAux.actorSerial!=a->serial||m->timer28!=500||!EntityLinkScripted(a)||
    a->scriptedAux.prefix!=(replacing?FRESH_PREFIX_QUEUE_COMMITTED:FRESH_PREFIX_UNUSED)||
    a->pathPlanning||a->motion.busy||a->motion.model||a->mapPath.contact.serial||
    a->mapTraverse.serial||a->mapTurret.source||a->mapPath.push.lower||a->mapPath.push.heldNode||
    !ActorControllerUnrouted(a)||!(replacing?ActorCustomScriptQueue(a):ActorCustomShape(a)))return 0;
 if(m->currentSource==4){
  if(replacing||!a->mapPath.push.registration||!ActorMapScriptedPush(a,a->mapPath.push.tree,0))return 0;
  if(a->turretMount.currentStack[1]==9)
   return a->scriptedAux.record==FRESH_AUX_OWNED&&!m->force250&&!a->mapPath.releasedSerial&&
     (a->mapPath.frame?(a->mapPath.frame>m->lastSelectionFrame&&a->mapPath.goal==a->goal.assignment&&
       a->mapPath.source==GSC_MAP_CUSTOM&&a->mapPath.kind==1):
       (!a->mapPath.source&&!a->mapPath.goal&&!a->mapPath.kind));
  return a->scriptedAux.record==FRESH_AUX_EMPTY&&!a->critical.command_count&&
    a->mapPath.releasedSelection==m->selectionSerial&&a->mapPath.releasedFrame==m->lastSelectionFrame&&
    a->mapPath.releasedLeaf&&a->mapPath.releasedSlot&&a->mapPath.releasedSerial&&
    ActorMapScriptedPush(a,a->mapPath.releasedTree,a->mapPath.releasedSerial);
 }
 return m->currentSource==GSC_MAP_CUSTOM&&a->turretMount.currentStack[1]==10&&
    a->scriptedAux.record==FRESH_AUX_EMPTY&&a->mapPath.source==GSC_MAP_CUSTOM&&
    a->mapPath.kind==1&&ActorCustomStoppedNode(a);
}
/* PUSH 10 from a stationary MAIN retains that MAIN's tree. There is
 * no EXIT9 and no passenger link. The prior released clip remains the
 * registration floor, including while SUSPEND releases a cover node. */
static int ActorCustomGroundDomain(const cod1ActorRecord_t*a,int replacing){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const int base=a->turretMount.currentStack[0];
 const int arrival=a->mapPath.directInit||a->mapPath.directTree;
 if(ActorCustomLoopNode(a))return ActorCustomGroundLoop(a,replacing);
 if(!a->alive||!a->serial||!a->goalGraphReceipt||!a->goal.assignment||
    a->scriptedAux.actorSerial!=a->serial||a->scriptedAux.link!=FRESH_LINK_UNATTACHED||
    a->scriptedAux.prefix!=(replacing?FRESH_PREFIX_QUEUE_COMMITTED:FRESH_PREFIX_UNUSED)||
    a->scriptedAux.record!=FRESH_AUX_EMPTY||
    !EntityLinkScripted(a)||cod1EntityLinks[a->owner.slot].parent.epoch||
    cod1EntityLinks[a->owner.slot].parent.slot||cod1EntityLinks[a->owner.slot].parent.generation||
    a->stationaryGoal||a->pathPlanning||a->motion.busy||a->motion.model||
    a->mapPath.contact.serial||a->mapTraverse.serial||a->mapTurret.source||
    (arrival?(replacing||!ActorCustomDirectPath(a)):
      ((a->goal.assigned&&!ActorCustomStoppedNode(a))||
       (a->pathGraphReceipt?!ActorCustomPositionPath(a):!ActorControllerUnrouted(a))||
       !a->mapPath.releasedSerial||!a->mapPath.releasedLeaf||!a->mapPath.releasedSlot||
       !a->mapPath.releasedTree||!a->mapPath.releasedFrame||!a->mapPath.releasedSelection||
       a->mapPath.push.selection<=a->mapPath.releasedSelection||
       a->mapPath.push.frame<=a->mapPath.releasedFrame||
       a->mapPath.push.tree!=a->mapPath.releasedTree||
       a->mapPath.push.registration<a->mapPath.releasedSerial||
       (a->mapPath.push.lower&&!ActorCustomPositionStop(a))))||
    (!!a->mapPath.push.heldNode!=(base==1&&!a->turretMount.currentTop))||
    a->mapPath.source!=GSC_MAP_CUSTOM||a->mapPath.kind!=1||
    a->mapPath.goal!=a->goal.assignment||a->mapPath.frame<a->mapPath.push.frame||
    a->critical.stack[0]!=base||
    (base==1?(a->combat.active!=1||a->combat.receipt!=a->goalGraphReceipt):
      base==2?!arrival:(base!=4||a->combat.active||a->combat.receipt||a->combat.enemy.epoch)))return 0;
 if(m->currentSource==GSC_MAP_CUSTOM){
  if(m->selectionSerial<=a->mapPath.push.selection||m->lastSelectionFrame<a->mapPath.push.frame)return 0;
 }else{
  if(replacing)return 0;
  if(m->selectionSerial!=a->mapPath.push.selection||m->lastSelectionFrame!=a->mapPath.push.frame-1||
     a->mapPath.frame!=a->mapPath.push.frame||
     (base==1?(m->currentSource<GSC_MAP_COVER_FIRST||m->currentSource>GSC_MAP_COVER_LAST):
      arrival&&a->goal.assigned?(m->currentSource!=2&&m->currentSource!=3&&m->currentSource!=GSC_MAP_REACQUIRE&&
        (m->currentSource!=1||base!=4)):m->currentSource!=1))return 0;
  if(!a->turretMount.currentTop||a->turretMount.currentStack[1]==COD1_CRITICAL_STATE)
   return ActorCustomGroundPush(a)&&(base!=1||ActorCoverBinding(a));
 }
 return !a->turretMount.claimedNode40&&!a->combat.coverRoot&&a->turretMount.currentTop&&
    a->turretMount.currentStack[1]==10&&(replacing?ActorCustomScriptQueue(a):ActorCustomShape(a));
}
static int ActorCustomGroundOwner(const cod1ActorRecord_t*a){
 return ActorCustomGroundDomain(a,0);
}
/* StopUseTurret releases the physical gun immediately. A PUSH 10 in
 * the same wave can suspend state 3 before it has visited EXIT. This
 * predecessor has no scripted 9, so there is no released clip to borrow. */
static int ActorCustomGunnerBase(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return a->alive&&a->serial&&a->owner.epoch&&a->owner.epoch==cod1GenericMapOwner.epoch&&
    a->turretMount.currentStack[0]==3&&a->critical.stack[0]==3&&
    a->turretMount.initialized&&a->turretMount.serial==a->serial&&
    !a->turretMount.mounted&&!a->turretMount.requestedGun.epoch&&!a->turretMount.occupiedGun.epoch&&
    !a->turretMount.pendingOwnerNotify&&!a->turretMount.pendingStateNotify&&!a->turretMount.pendingStand&&
    !a->turretMount.claimedNode40&&!a->combat.active&&!a->combat.receipt&&!a->combat.coverRoot&&
    GscMapTurretSource(a->mapTurret.source)&&a->mapTurret.program==cod1GenericMapOwner.program&&
    a->mapTurret.program&&a->mapTurret.gun.epoch==a->owner.epoch&&a->mapTurret.gun.generation&&
    a->mapTurret.gun.slot!=a->owner.slot&&a->goalGraphReceipt&&a->goal.assigned==1&&
    a->goal.assignment&&a->goal.assignment==a->initialGoalAssignment&&!a->positionAssignment&&
    !a->stationaryGoal&&!a->pathPlanning&&!a->pathGraphReceipt&&!a->mapPath.contact.serial&&
    !a->motion.busy&&!a->motion.model&&!a->mapTraverse.serial&&ActorControllerUnrouted(a)&&
    !a->mapPath.releasedSerial&&!a->mapPath.releasedTree&&!a->mapPath.releasedSelection&&
    !a->mapPath.releasedFrame&&!a->mapPath.releasedSlot&&!a->mapPath.releasedLeaf&&
    m->initTask&&a->mapPath.directInit==m->initTask&&a->mapPath.directTree&&
    a->scriptedAux.actorSerial==a->serial&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&
    EntityLinkScripted(a)&&!cod1EntityLinks[a->owner.slot].parent.epoch&&
    !cod1EntityLinks[a->owner.slot].parent.slot&&!cod1EntityLinks[a->owner.slot].parent.generation&&
    a->custom244.program==a->mapTurret.program&&m->runtime&&a->custom244.runtime==m->runtime&&
    a->custom244.module>=0&&a->custom244.function>=0&&
    !memcmp(a->customLabel248,"<custom>",sizeof(a->customLabel248));
}
static int ActorCustomGunnerPush(const cod1ActorRecord_t*a){
 return !a->turretMount.currentTop&&a->critical.top==1&&a->critical.stack[1]==10&&
    a->critical.command_count==1&&a->critical.commands[0].operation==2&&
    a->critical.commands[0].state==10&&a->scriptedController.currentSource==a->mapTurret.source&&
    !a->scriptedController.nativeClass268&&ActorCustomGunnerBase(a);
}
static int ActorCustomGunnerOwner(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!ActorCustomGunnerBase(a)||a->mapPath.source!=GSC_MAP_CUSTOM||a->mapPath.kind!=1||
    a->mapPath.goal!=a->goal.assignment||a->mapPath.push.lower||a->mapPath.push.heldNode||
    a->mapPath.push.tree!=a->mapPath.directTree||!a->mapPath.push.selection||!a->mapPath.push.frame||
    a->mapPath.frame<a->mapPath.push.frame)return 0;
 if(m->currentSource!=GSC_MAP_CUSTOM){
  if(m->currentSource!=a->mapTurret.source||m->selectionSerial!=a->mapPath.push.selection||
     !m->lastSelectionFrame||m->lastSelectionFrame!=a->mapPath.push.frame-1||
     a->mapPath.frame!=a->mapPath.push.frame)return 0;
  if(!a->turretMount.currentTop)return ActorCustomGunnerPush(a);
 }else if(m->selectionSerial<=a->mapPath.push.selection||m->lastSelectionFrame<a->mapPath.push.frame)return 0;
 return a->turretMount.currentStack[1]==10&&ActorCustomShape(a);
}
static int ActorCustomBody(const cod1ActorRecord_t*a){
 if(a->turretMount.currentStack[0]==3)return ActorCustomGunnerOwner(a);
 if(a->scriptedAux.link==FRESH_LINK_UNATTACHED)return ActorCustomGroundOwner(a);
 return ActorCustomShape(a)&&ActorControllerUnrouted(a)&&ActorCustomBase(a)&&
  !a->mapPath.directInit&&!a->mapPath.directTree&&
  !a->mapPath.contact.serial&&!a->mapTraverse.serial&&!a->mapTurret.source&&
  !a->pathPlanning&&!a->pathGraphReceipt&&!a->motion.busy&&!a->motion.model&&
  !a->stationaryGoal&&
  a->scriptedAux.actorSerial==a->serial&&a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&
  a->scriptedAux.link==FRESH_LINK_ATTACHED&&EntityLinkScripted(a);
}
/* Only the next visit can adopt a replacement between frames. The
 * retained MAIN and motion still require the exact selected order. */
static int ActorCustomSelectionOwner(const cod1ActorRecord_t*a,int visiting){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return m->entered&&!m->invalid&&m->actorSerial==a->serial&&m->runtime==a->custom244.runtime&&
  m->currentSource==GSC_MAP_CUSTOM&&m->selectionSerial&&m->lastSelectionFrame&&
  !m->force250&&!m->resumed4&&m->nativeClass268==1&&
  a->turretMount.currentStack[1]==10&&a->scriptedAux.record==FRESH_AUX_EMPTY&&
  a->mapPath.kind==1&&a->mapPath.source==GSC_MAP_CUSTOM&&a->mapPath.frame==m->lastSelectionFrame&&
   a->mapPath.goal&&(a->mapPath.goal==a->goal.assignment||
     (visiting&&a->goal.changed==1&&a->mapPath.goal<a->goal.assignment&&
      a->mapPath.replacement==a->goal.assignment&&ActorCustomPassengerNode(a)))&&
   (a->turretMount.currentStack[0]==3||ActorCustomArrival(a)||ActorCustomInitialPosition(a)||
    (a->mapPath.releasedSerial&&a->mapPath.releasedTree))&&
   a->custom244.program==cod1GenericMapOwner.program&&ActorCustomBody(a);
}
static int ActorCustomCurrent(const cod1ActorRecord_t*a){
 return ActorCustomSelectionOwner(a,0);
}
/* Clearing the route on ENTER10 does not extend the obstacle timer.
 * Between selection and expiry require the same live yield pair. */
static int ActorCustomPositionWait(const cod1ActorRecord_t*a,int now){
 if(a->mapPath.source!=GSC_MAP_CUSTOM||now<0||a->mapPath.timeout<=now||
    a->mapPath.timeout-now>500||!ActorCustomPositionStop(a)||!ActorCustomCurrent(a))return 0;
 const int pair=ActorMapYieldState(a);
 return pair>=0&&(pair?!a->mapPath.singleWait:a->mapPath.singleWait==1);
}
/* Root motion can carry a stopped actor outside the node radius.
 * POP10 was pathless. Only the same visit can plan the return leg and
 * the following base selection must still name that node and graph. */
static int ActorCustomResumeNode(const cod1ActorRecord_t*a){
 const uint64_t selection=a->customReturn.selection,prior=a->mapPath.nodeStop;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 /* The replacement RUN may queue its own PUSH 8 before returning.
  * Its critical visit keeps the same MAIN and rotation until POP.
  * The outgoing custom MAIN cannot own a command on this stack. */
 const int held=a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==COD1_CRITICAL_STATE;
 const int critical=a->critical.top==1&&a->critical.stack[1]==COD1_CRITICAL_STATE;
 const int single=a->critical.command_count==1;
 const int overlay=m->currentSource==a->mapPath.source&&!m->resumed4&&
    m->selectionSerial>selection&&m->selectionSerial-selection==1&&
    (held?((critical&&!a->critical.command_count)||
      (single&&(critical?(a->critical.commands[0].operation==1&&a->critical.commands[0].state==COD1_CRITICAL_STATE):
                (!a->critical.top&&a->critical.commands[0].operation==3&&!a->critical.commands[0].state)))):
     (!a->turretMount.currentTop&&critical&&single&&a->critical.commands[0].operation==2&&
      a->critical.commands[0].state==COD1_CRITICAL_STATE));
 return prior&&selection>prior&&selection-prior-1==a->mapPath.nodeResumes&&
    prior>a->mapPath.releasedSelection&&a->customReturn.stoppedGoal==a->goal.assignment&&
    a->mapPath.goal==a->goal.assignment&&ActorCustomLaterNode(a)&&
    (overlay||(!a->turretMount.currentTop&&!a->critical.top&&!a->critical.command_count))&&
    !a->mapPath.kind&&a->mapPath.category==1&&(a->mapPath.source==2||a->mapPath.source==3)&&
    !a->mapPath.contact.serial&&!a->mapPath.timeout&&!a->mapPath.singleWait&&
    a->pathGraphReceipt&&a->pathGraphReceipt==a->goalGraphReceipt&&
    C1PFData((const unsigned char*)a->defaults.pathWords,g_entities[a->owner.slot].r.currentOrigin);
}
/* Match the callable and the attachment revision that completed EXIT10.
 * A passenger keeps that parent for later updates. The ground actor
 * needs the return only for the same visit and immediate replacement. */
static int ActorCustomResumeOwner(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const int attached=a->scriptedAux.link==FRESH_LINK_ATTACHED;
 const int gunner=a->customReturn.gunTree!=0;
 const int arrival=a->customReturn.arrivalTree!=0;
 if((gunner&&arrival)||arrival!=!!a->customReturn.arrivalGoal||
    !a->customReturn.selection||!a->customReturn.frame||!a->customReturn.aux||
    (!attached&&a->scriptedAux.link!=FRESH_LINK_UNATTACHED)||a->scriptedAux.record!=FRESH_AUX_EMPTY||
    a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||a->scriptedAux.revision!=a->customReturn.aux||
    !a->alive||!a->serial||!m->entered||m->invalid||m->actorSerial!=a->serial||
    !m->runtime||m->runtime!=a->custom244.runtime||!a->custom244.program||
    a->custom244.program!=cod1GenericMapOwner.program||
    memcmp(&a->customReturn.function,&a->custom244,sizeof(a->custom244))||
    (!gunner&&!arrival&&(a->mapPath.directInit||a->mapPath.directTree))||a->turretMount.mounted||
    a->scriptedAux.actorSerial!=a->serial||!EntityLinkScripted(a)||
    !ActorRefEqual(&a->customReturn.parent,&cod1EntityLinks[a->owner.slot].parent))return 0;
 if(arrival){
  if(attached||(!ActorCustomArrival(a)&&!ActorCustomInitialPosition(a))||
     a->mapPath.directTree!=a->customReturn.arrivalTree||
     a->goal.assignment!=a->customReturn.arrivalGoal||!a->goalGraphReceipt||
     a->mapPath.goal!=a->goal.assignment||a->mapTurret.source||a->mapTraverse.serial||
     a->customReturn.gunSource||a->customReturn.gun.epoch||a->customReturn.gun.slot||
     a->customReturn.gun.generation)return 0;
 }else if(gunner){
  if(attached||!GscMapTurretSource(a->customReturn.gunSource)||
     !m->initTask||a->mapPath.directInit!=m->initTask||a->mapPath.directTree!=a->customReturn.gunTree||
     a->customReturn.gunSource!=a->mapTurret.source||a->mapTurret.program!=a->custom244.program||
     !a->customReturn.gun.epoch||a->customReturn.gun.epoch!=a->owner.epoch||!a->customReturn.gun.generation||
     !ActorRefEqual(&a->customReturn.gun,&a->mapTurret.gun)||
     a->turretMount.occupiedGun.epoch||a->turretMount.requestedGun.epoch||
     a->mapPath.releasedSelection||a->mapPath.releasedSerial||a->mapPath.releasedTree||
     a->mapPath.releasedFrame||a->mapPath.releasedSlot||a->mapPath.releasedLeaf)return 0;
 }else if((!attached&&a->goal.assigned&&!ActorCustomStoppedNode(a)&&!ActorCustomResumeNode(a))||
    !a->mapPath.releasedTree||!a->mapPath.releasedSerial||
    !a->mapPath.releasedSelection||a->mapPath.releasedSelection>=a->customReturn.selection)return 0;
 if(!attached&&(a->customReturn.parent.epoch||a->customReturn.parent.slot||a->customReturn.parent.generation||
    (!gunner&&!arrival&&(!a->mapPath.releasedFrame||a->mapPath.releasedFrame>=a->customReturn.frame||
     !a->mapPath.releasedSlot||!a->mapPath.releasedLeaf))||
    a->mapPath.push.selection||a->mapPath.push.frame||a->mapPath.push.tree||
    a->mapPath.push.registration||a->mapPath.push.heldNode||a->mapPath.push.lower||a->mapPath.push.leftFrame||
    a->mapPath.frame!=m->lastSelectionFrame||a->mapPath.frame<a->customReturn.frame||
    (a->mapPath.frame!=a->customReturn.frame&&
      (!a->turretMount.currentTop||!ActorCustomResumeNode(a)))))return 0;
 if(m->currentSource==GSC_MAP_CUSTOM)
  return m->resumed4==1&&m->selectionSerial==a->customReturn.selection&&
    m->lastSelectionFrame==a->customReturn.frame&&a->mapPath.frame==a->customReturn.frame;
 return !m->resumed4&&m->selectionSerial>a->customReturn.selection&&
   (attached||m->selectionSerial==a->customReturn.selection+1)&&
   m->lastSelectionFrame>=a->customReturn.frame&&GscMapOrdinarySource(m->currentSource)&&
   m->currentSource!=GSC_MAP_DEATH&&m->currentSource!=GSC_MAP_PAIN;
}
/* POP10 already pins the outgoing function, tree, goal and selection.
 * On the very next selection 570D0 can choose mode 3 before +264 is
 * cleared. This rotation-only frame can resume travel or STOP at the
 * original node after combat releases its last opponent. A position
 * route interrupted by a custom action can already have a new path
 * when the same base resumes. Only an actual critical overlay on the
 * same replacement selection can retain that rotation into later visits. */
static int ActorCustomArrivalMotion(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const int position=!a->goal.assigned;
 if(!a->customReturn.selection||a->defaults.allocation.cell025c!=3)return 0;
 if(position){
  if(!ActorCustomPositionStop(a)||a->combat.receipt||a->combat.enemy.epoch||
     a->turretMount.claimedNode40||a->combat.coverRoot||a->rawGoalCell078f||
     !a->goalGraphReceipt)return 0;
  if(a->pathGraphReceipt){
   if(a->pathGraphReceipt!=a->goalGraphReceipt||
      !C1PFData((const unsigned char*)a->defaults.pathWords,g_entities[a->owner.slot].r.currentOrigin))return 0;
  }else if(m->currentSource!=1||!ActorControllerUnrouted(a))return 0;
 }else if(!a->customReturn.arrivalTree&&!ActorCustomResumeNode(a))return 0;
 return m->lastCategory258==3&&!m->requestedCategory260&&!a->nativeMode264&&
   !m->nativeClass268&&!m->force250&&m->timer28==500&&
   m->currentSource==a->mapPath.source&&!a->mapPath.kind&&
   ((!a->turretMount.currentTop&&!a->critical.top&&!a->critical.command_count)||ActorCustomResumeNode(a))&&
   a->critical.stack[0]==4&&a->turretMount.currentStack[0]==4&&!a->combat.active&&
   (m->currentSource==1?
     (a->mapPath.category==7&&(position||(!a->pathGraphReceipt&&!a->defaults.pathWords[(0x6f4-0x374)/4]))):
     ((m->currentSource==2||m->currentSource==3)&&a->mapPath.category==1&&
      a->pathGraphReceipt==a->goalGraphReceipt))&&ActorCustomResumeOwner(a);
}
static int ActorCustomLinked(const cod1ActorRecord_t*a){
 return a->scriptedAux.link==FRESH_LINK_ATTACHED&&ActorCustomResumeOwner(a);
}
/* An ordinary passenger can finish a scripted clip without running a
 * custom function. POP pins the attachment separately from EXIT10.
 * A later relink, even to the same parent, has a different revision. */
static int ActorLinkedBaseCurrent(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(ActorCustomLinked(a))return 1;
 if(a->customReturn.selection||!a->alive||!a->serial||m->actorSerial!=a->serial||
    !m->entered||m->invalid||!m->runtime||a->turretMount.mounted||
    !a->mapPath.releasedAux||a->mapPath.releasedAux!=a->scriptedAux.revision||
    !a->mapPath.releasedTree||!a->mapPath.releasedLeaf||!a->mapPath.releasedSlot||
    !a->mapPath.releasedSelection||!a->mapPath.releasedSerial||!a->mapPath.releasedFrame||
    a->mapPath.directInit||a->mapPath.directTree||a->scriptedAux.link!=FRESH_LINK_ATTACHED||
    a->scriptedAux.record!=FRESH_AUX_EMPTY||a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||
    !EntityLinkScripted(a)||!ActorRefEqual(&a->mapPath.releasedParent,
      &cod1EntityLinks[a->owner.slot].parent))return 0;
 if(m->currentSource==4)return m->resumed4==1&&m->selectionSerial==a->mapPath.releasedSelection&&
    m->lastSelectionFrame&&m->lastSelectionFrame<a->mapPath.releasedFrame;
 return !m->resumed4&&m->selectionSerial>a->mapPath.releasedSelection&&
    m->lastSelectionFrame>=a->mapPath.releasedFrame&&GscMapOrdinarySource(m->currentSource)&&
    m->currentSource!=GSC_MAP_DEATH&&m->currentSource!=GSC_MAP_PAIN;
}
static int ActorCustomReturned(const cod1ActorRecord_t*a,uint64_t frame){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const int cover=a->turretMount.currentStack[0]==1;
 return m->currentSource==GSC_MAP_CUSTOM&&ActorCustomResumeOwner(a)&&
   m->lastSelectionFrame==frame&&!m->force250&&m->nativeClass268==1&&
   a->mapPath.source==GSC_MAP_CUSTOM&&a->mapPath.kind==1&&
   !a->turretMount.currentTop&&!a->critical.top&&!a->critical.command_count&&
   a->turretMount.currentStack[0]==a->critical.stack[0]&&
    (a->customReturn.gunTree?ActorCustomGunnerBase(a):
     a->scriptedAux.link==FRESH_LINK_ATTACHED?ActorCustomBase(a):
    (!a->turretMount.claimedNode40&&!a->combat.coverRoot&&a->goalGraphReceipt&&
     ((cover||(a->customReturn.arrivalTree&&a->turretMount.currentStack[0]==2))?
       (a->combat.active==1&&a->combat.receipt==a->goalGraphReceipt):
      (a->turretMount.currentStack[0]==4&&!a->combat.active&&!a->combat.receipt&&!a->combat.enemy.epoch))))&&
   a->mapPath.goal&&a->mapPath.goal==a->goal.assignment;
}
static int ActorCustomResumeSelection(const C1ControllerOperation*o,const cod1ActorRecord_t*a){
 const GscActorControllerRequest*q=&o->q.step;
 return a->scriptedController.currentSource==GSC_MAP_CUSTOM&&ActorCustomResumeOwner(a)&&
   q->frame_generation==a->customReturn.frame&&q->runtime_identity==a->custom244.runtime&&
   !memcmp(&q->custom,&a->custom244,sizeof(q->custom))&&
    o->treeOwnerIdentity==(a->customReturn.gunTree?a->customReturn.gunTree:
      a->customReturn.arrivalTree?a->customReturn.arrivalTree:a->mapPath.releasedTree)&&
    o->map.bank.program==a->custom244.program&&
   GscMapOrdinarySource(q->locomotion_source)&&q->locomotion_source!=GSC_MAP_DEATH&&
   q->locomotion_source!=GSC_MAP_PAIN;
}
static int ActorCustomDomain(const C1ControllerOperation*o,const cod1ActorRecord_t*a){
 const GscActorControllerRequest*q=&o->q.step;
 const cod1ActorLease_t*l=&o->lease;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1NormalRecord*n;
 const int loop=ActorCustomLoopNode(a);
 const int ground=a->scriptedAux.link==FRESH_LINK_UNATTACHED&&!loop;
 const int entering=ground&&m->currentSource!=GSC_MAP_CUSTOM;
 if(o->kind!=C1CTRL_SELECT||!o->before||!o->map.bank.program||o->map.bank.epoch!=l->entity.epoch||
    o->map.queued.selection||o->replacing9||q->locomotion_source!=GSC_MAP_CUSTOM||
    q->custom.runtime!=q->runtime_identity||q->custom.program!=o->map.bank.program||
    memcmp(&q->custom,&a->custom244,sizeof(q->custom))||!ActorCustomBody(a)||
    !ActorLeaseValid(l)||a->serial!=l->serial||!ActorRefEqual(&a->owner,&l->entity)||
    !m->entered||m->invalid||m->actorSerial!=l->serial||!m->selectionSerial||m->resumed4||
    (entering?(!q->frame_generation||m->lastSelectionFrame!=q->frame_generation-1):
     !ActorCustomPreviousFrame(m,q->frame_generation))||
    a->mapPath.frame!=q->frame_generation||a->mapPath.source!=GSC_MAP_CUSTOM||a->mapPath.kind!=1||
    a->mapPath.goal!=a->goal.assignment||!a->mapPath.goal||
    memcmp(&o->before->goal,&a->goal,sizeof(a->goal))||!ActorMapRouteGoal(l,a))return 0;
 n=cod1NormalRecords[l->actorIndex];
 if(ground){
  const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
  const C1GARecord*r=cod1GenericActors+l->actorIndex;
  return !n&&!o->map.exited9&&a->mapPath.push.tree==o->treeOwnerIdentity&&r->notify&&
     r->notify->ownerIdentity==o->treeOwnerIdentity&&r->notify->serial>=a->mapPath.push.registration&&
     (!entering||r->notify->serial==a->mapPath.push.registration)&&
     ((ActorCustomCoverPush(a)||a->turretMount.currentStack[0]==2)?
       ActorMapScriptedBase(l,a):(!s->rawGoal.node0040&&!s->claimGraph));
 }
 if(a->turretMount.currentStack[1]==9)
  return !o->map.exited9&&m->currentSource==4&&!m->force250&&
    a->scriptedAux.record==FRESH_AUX_OWNED&&n&&n->value.clip&&n->updated==level.previousTime&&
    /* Visit already validated the empty restart path. The current
     * request now owns mapPath, so check the same incoming record and
     * combat owner against this selection without expecting it empty. */
     ((!loop&&!a->combat.active)||(ActorMapScriptedBase(l,a)&&n->mapIdentity==o->treeOwnerIdentity&&
      n->mapSelection==m->selectionSerial&&n->mapRegistration&&!memcmp(&n->lease,l,sizeof(*l))&&
      ActorMapScriptedPush(a,n->mapIdentity,n->mapRegistration)));
 if(n||a->scriptedAux.record!=FRESH_AUX_EMPTY||!a->mapPath.releasedSerial||
    a->mapPath.releasedTree!=o->treeOwnerIdentity)return 0;
 if(m->currentSource==4)return o->map.exited9&&!a->critical.command_count&&
   a->mapPath.releasedFrame==m->lastSelectionFrame&&a->mapPath.releasedSelection==m->selectionSerial;
 return m->currentSource==GSC_MAP_CUSTOM&&m->nativeClass268==1&&!o->map.exited9;
}
static int ActorLocomotionState(void*,int,int,int,int*);
/* 5C700 suspends 10 through its empty EXIT. 5C720 resumes it through
 * 577A0, including the empty-route reset and the forced MAIN change.
 * State 8 owns only its entry clock. Its selector keeps the selected
 * class and category just as for a transition on an ordinary route. */
static int ActorCustomCriticalTransition(cod1ActorRecord_t*a,int phase,int state,int related,int*out){
 if(!out||a->turretMount.currentStack[1]!=10)return 0;
 if(state==COD1_CRITICAL_STATE)
  return (phase==COD1_ACTOR_STATE_ENTER||phase==COD1_ACTOR_STATE_EXIT)&&
     ActorLocomotionState(a,phase,state,related,out);
 if(state!=10||related!=COD1_CRITICAL_STATE)return 0;
 if(phase==COD1_ACTOR_STATE_RESUME){
  ActorControllerRouteEmptyEnter(a);
  a->scriptedController.force250=1;
 }else if(phase!=COD1_ACTOR_STATE_SUSPEND)return 0;
 *out=0;
 return 1;
}
/* DC40 suspends the base, increments top and then enters the slot.
 * The ENTER argument is the slot's previous value, including a popped
 * critical or scripted state. It is not necessarily the base. */
static int ActorCustomGroundTransition(void*ctx,int phase,int state,int related,int*out){
 cod1ActorRecord_t*a=ctx;
 if(!a||!out||(!ActorCustomGroundPush(a)&&!ActorCustomGunnerPush(a)))return 0;
 *out=0;
 if(phase==COD1_ACTOR_STATE_SUSPEND)
  return !a->turretMount.currentTop&&state==a->turretMount.currentStack[0]&&related==10;
 if(phase==COD1_ACTOR_STATE_EXIT)
  return a->turretMount.currentTop==1&&state==COD1_CRITICAL_STATE&&related==10;
 if(phase!=COD1_ACTOR_STATE_ENTER||state!=10||related!=a->turretMount.currentStack[1])return 0;
 if((a->turretMount.currentStack[0]==4||a->turretMount.currentStack[0]==2)&&a->mapPath.directInit){
  if(!ActorCustomDirectPath(a)||
     !ActorMapClearPath(a,g_entities[a->owner.slot].r.currentOrigin))return 0;
  memset(&a->customReturn,0,sizeof(a->customReturn));
 }else if(a->pathGraphReceipt){
  if(!ActorCustomPositionPath(a)||
     !ActorMapClearPath(a,g_entities[a->owner.slot].r.currentOrigin))return 0;
 }
 ActorControllerRouteEmptyEnter(a);
 a->scriptedController.force250=1;
 return 1;
}
/* The ground actor keeps the base orientation from its suspended
 * Think. When the animation sets an explicit angle or enemy, 55840
 * uses the alternate block. Movement revalidates that block and its
 * producer before taking the root interval. */
static int ActorCustomGroundFacing(const cod1ActorRecord_t*a){
 const unsigned base=a->defaults.allocation.cell0120,mode=a->defaults.allocation.cell0134;
 return a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    (base==1||((base==3||base==4)&&(mode==1||mode==3))||
     /* ENTER10 can retain a path heading after arrival or EXIT9.
      * On a later node require the actual released loop and selected
      * MAIN. Motion checks the producer of the fixed angle. */
     (mode==1&&a->turretMount.currentStack[0]==4&&
      (base==2?(ActorCustomArrival(a)||ActorCustomPositionStop(a)||
                (ActorCustomLoopNode(a)&&ActorCustomGroundLoop(a,0))):
       base==5&&a->scriptedController.timer28==500&&
        (ActorCustomStoppedNode(a)||ActorCustomArrival(a)))&&ActorCustomCurrent(a)));
}
static int ActorCustomTransition(void*ctx,int phase,int state,int related,int*out){
 C1ControllerOperation*o=ctx;
 cod1ActorRecord_t*a=o->stage;
 if(ActorCustomGroundPush(a)||ActorCustomGunnerPush(a))return ActorCustomGroundTransition(a,phase,state,related,out);
 if(!ActorCustomSet(a))return ActorCustomCriticalTransition(a,phase,state,related,out);
 if(!out)return 0;
 *out=0;
 if(phase==COD1_ACTOR_STATE_EXIT&&related==10){
  if(state==10)return !o->recordPointerBefore&&a->scriptedAux.record==FRESH_AUX_EMPTY;
  if(state==9){
   const C1NormalRecord*n=o->recordPointerBefore;
   if(!n||!n->value.clip||!n->mapSelection||!n->mapRegistration||!n->mapSlot||
      n->mapIdentity!=o->treeOwnerIdentity||n->mapSelection!=a->scriptedController.selectionSerial)return 0;
   /* EXIT9 frees only the scripted pose allocation. The leaf is still
    * owned by the map. Only a genuine XAnim transaction may disarm it. */
   a->mapPath.releasedFrame=a->scriptedController.lastSelectionFrame;
   a->mapPath.releasedTree=n->mapIdentity;a->mapPath.releasedSlot=n->mapSlot;
   a->mapPath.releasedSerial=n->mapRegistration;a->mapPath.releasedLeaf=n->value.clip;
   a->mapPath.releasedSelection=n->mapSelection;
   if(!ActorControllerExitNine(o))return 0;
   o->map.exited9=1;return 1;
  }
 }
 if(phase!=COD1_ACTOR_STATE_ENTER||state!=10||(related!=9&&related!=10)||
    (related==9)!=!!o->map.exited9||o->recordPointerBefore||
    a->scriptedAux.record!=FRESH_AUX_EMPTY)return 0;
 ActorControllerRouteEmptyEnter(a);
 a->scriptedController.force250=1;
 return 1;
}
static int ActorCustomConsume(C1ControllerOperation*o){
 cod1ActorRecord_t*a=o->stage;
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t cb={o,ActorCustomTransition};
 const int cover=ActorCustomCoverPush(a);
 if(!ActorCustomDomain(o,a)||a->scriptedController.force250)return 0;
 ActorControllerActualRead(a,&actual);
 if(!Cod1ActorStateConsume(&actual,&queue,o->now,&cb)||actual.top!=queue.top||
    (actual.top!=1&&actual.top!=2)||actual.stack[0]!=a->turretMount.currentStack[0]||
    actual.stack[0]!=queue.stack[0]||actual.stack[1]!=10||
    (actual.top==2&&actual.stack[2]!=COD1_CRITICAL_STATE)||queue.command_count)return 0;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 if(cover){
  C1AC14Node held;
  if(!ActorClaimRead(&o->lease,o->now,&held)||held.index+1!=a->mapPath.push.heldNode)return 0;
  if(!ActorControllerCurrent(o))return 0;
  if(!ActorClaimChange(&o->lease,o->now,NULL))return 0;
  a->turretMount.claimedNode40=0;a->combat.coverRoot=0;a->mapPath.push.heldNode=0;
 }
 *o->before=cod1Actors[o->lease.actorIndex]=*a;
 return ActorControllerCurrent(o);
}
