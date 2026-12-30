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
 const cod1ActorStateCommand_t*cmd=a->critical.commands;
 if((top!=1&&top!=2)||a->turretMount.currentStack[0]!=4||
    a->turretMount.currentStack[1]!=10||a->critical.top!=1||
    a->critical.stack[0]!=4||a->critical.stack[1]!=9||
    a->critical.command_count!=top)return 0;
 if(top==2&&(a->turretMount.currentStack[2]!=COD1_CRITICAL_STATE||
    cmd[0].operation!=3||cmd[0].state))return 0;
 return cmd[top-1].operation==1&&cmd[top-1].state==9;
}
static int ActorCustomScriptOwner(const cod1ActorRecord_t*a,uint64_t program){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return ActorCustomScriptQueue(a)&&a->alive&&ActorControllerUnrouted(a)&&
   m->currentSource==GSC_MAP_CUSTOM&&m->nativeClass268==1&&
   a->custom244.program==program&&a->custom244.runtime==m->runtime&&
   a->custom244.module>=0&&a->custom244.function>=0&&
   !memcmp(a->customLabel248,"<custom>",sizeof(a->customLabel248))&&
   !a->combat.active&&!a->pathGraphReceipt&&!a->mapTraverse.serial&&!a->mapTurret.source&&
   !a->mapPath.directInit&&!a->mapPath.directTree&&a->scriptedAux.link==FRESH_LINK_ATTACHED;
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
    (a->turretMount.currentStack[0]!=4&&a->turretMount.currentStack[0]!=2)||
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
/* REPLACE(9,10) does not pop or resume a suspended combat base.
 * Before EXIT9 use the same PUSH witness as a linked clip restart.
 * Once the custom MAIN is installed, that witness is retired and
 * the released clip must precede the live selection on this actor. */
static int ActorCustomBase(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(a->turretMount.currentStack[0]==4)
  return !a->combat.active&&!a->combat.receipt&&!a->combat.enemy.epoch&&
     !a->mapPath.push.selection&&!a->positionAssignment;
 if(a->turretMount.currentStack[0]!=2||a->combat.active!=1||
    !a->goalGraphReceipt||a->combat.receipt!=a->goalGraphReceipt||
    !a->goal.assignment||a->initialGoalAssignment!=a->positionAssignment||
    (a->positionAssignment?a->positionAssignment!=a->goal.assignment:a->goal.assignment!=1)||
    a->mapPath.push.lower)return 0;
 if(m->currentSource==4)
  return a->mapPath.push.registration&&ActorMapScriptedPush(a,a->mapPath.push.tree,0);
 return m->currentSource==GSC_MAP_CUSTOM&&!a->mapPath.push.selection&&
    !a->mapPath.push.frame&&!a->mapPath.push.tree&&!a->mapPath.push.registration&&
    a->mapPath.releasedFrame&&a->mapPath.releasedFrame<m->lastSelectionFrame&&
    a->mapPath.releasedSelection&&a->mapPath.releasedSelection<m->selectionSerial&&
    a->mapPath.releasedSerial&&a->mapPath.releasedLeaf&&a->mapPath.releasedSlot;
}
static int ActorCustomBody(const cod1ActorRecord_t*a){
 return ActorCustomShape(a)&&ActorControllerUnrouted(a)&&ActorCustomBase(a)&&
  !a->mapPath.directInit&&!a->mapPath.directTree&&
  !a->mapPath.contact.serial&&!a->mapTraverse.serial&&!a->mapTurret.source&&
  !a->pathPlanning&&!a->pathGraphReceipt&&!a->motion.busy&&!a->motion.model&&
  !a->stationaryGoal&&!a->goal.assigned&&
  a->scriptedAux.actorSerial==a->serial&&a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&
  a->scriptedAux.link==FRESH_LINK_ATTACHED&&EntityLinkScripted(a);
}
static int ActorCustomCurrent(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return m->entered&&!m->invalid&&m->actorSerial==a->serial&&m->runtime==a->custom244.runtime&&
  m->currentSource==GSC_MAP_CUSTOM&&m->selectionSerial&&m->lastSelectionFrame&&
  !m->force250&&!m->resumed4&&m->nativeClass268==1&&
  a->turretMount.currentStack[1]==10&&a->scriptedAux.record==FRESH_AUX_EMPTY&&
  a->mapPath.kind==1&&a->mapPath.source==GSC_MAP_CUSTOM&&a->mapPath.frame==m->lastSelectionFrame&&
  a->mapPath.goal&&a->mapPath.goal==a->goal.assignment&&a->mapPath.releasedSerial&&
  a->mapPath.releasedTree&&a->custom244.program==cod1GenericMapOwner.program&&ActorCustomBody(a);
}
/* A linked base gets no blanket exemption from the ordinary route
 * checks. Its old link, callable and actor must still be the ones which
 * actually completed EXIT10. The next MAIN owns its own selection. */
static int ActorCustomLinked(const cod1ActorRecord_t*a){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(!a->customReturn.selection||!a->customReturn.frame||!a->customReturn.aux||
    a->scriptedAux.link!=FRESH_LINK_ATTACHED||a->scriptedAux.record!=FRESH_AUX_EMPTY||
    a->scriptedAux.prefix!=FRESH_PREFIX_UNUSED||a->scriptedAux.revision!=a->customReturn.aux||
    !a->alive||!a->serial||!m->entered||m->invalid||m->actorSerial!=a->serial||
    !m->runtime||m->runtime!=a->custom244.runtime||!a->custom244.program||
    a->custom244.program!=cod1GenericMapOwner.program||
    memcmp(&a->customReturn.function,&a->custom244,sizeof(a->custom244))||
    !a->mapPath.releasedTree||!a->mapPath.releasedSerial||a->mapPath.directInit||a->mapPath.directTree||
    !a->mapPath.releasedSelection||a->mapPath.releasedSelection>=a->customReturn.selection||a->turretMount.mounted||
    !EntityLinkScripted(a)||
    !ActorRefEqual(&a->customReturn.parent,&cod1EntityLinks[a->owner.slot].parent))return 0;
 if(m->currentSource==GSC_MAP_CUSTOM)
  return m->resumed4==1&&m->selectionSerial==a->customReturn.selection&&
    m->lastSelectionFrame==a->customReturn.frame&&a->mapPath.frame==a->customReturn.frame;
 return !m->resumed4&&m->selectionSerial>a->customReturn.selection&&
   m->lastSelectionFrame>=a->customReturn.frame&&GscMapOrdinarySource(m->currentSource)&&
   m->currentSource!=GSC_MAP_DEATH&&m->currentSource!=GSC_MAP_PAIN;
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
 return m->currentSource==GSC_MAP_CUSTOM&&ActorCustomLinked(a)&&
   m->lastSelectionFrame==frame&&!m->force250&&m->nativeClass268==1&&
   a->mapPath.source==GSC_MAP_CUSTOM&&a->mapPath.kind==1&&
   !a->turretMount.currentTop&&!a->critical.top&&!a->critical.command_count&&
   a->turretMount.currentStack[0]==a->critical.stack[0]&&ActorCustomBase(a)&&
   a->mapPath.goal&&a->mapPath.goal==a->goal.assignment;
}
static int ActorCustomResumeSelection(const C1ControllerOperation*o,const cod1ActorRecord_t*a){
 const GscActorControllerRequest*q=&o->q.step;
 return a->scriptedController.currentSource==GSC_MAP_CUSTOM&&ActorCustomLinked(a)&&
   q->frame_generation==a->customReturn.frame&&q->runtime_identity==a->custom244.runtime&&
   !memcmp(&q->custom,&a->custom244,sizeof(q->custom))&&
   o->treeOwnerIdentity==a->mapPath.releasedTree&&o->map.bank.program==a->custom244.program&&
   GscMapOrdinarySource(q->locomotion_source)&&q->locomotion_source!=GSC_MAP_DEATH&&
   q->locomotion_source!=GSC_MAP_PAIN;
}
static int ActorCustomDomain(const C1ControllerOperation*o,const cod1ActorRecord_t*a){
 const GscActorControllerRequest*q=&o->q.step;
 const cod1ActorLease_t*l=&o->lease;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 const C1NormalRecord*n;
 if(o->kind!=C1CTRL_SELECT||!o->before||!o->map.bank.program||o->map.bank.epoch!=l->entity.epoch||
    o->map.queued.selection||o->replacing9||q->locomotion_source!=GSC_MAP_CUSTOM||
    q->custom.runtime!=q->runtime_identity||q->custom.program!=o->map.bank.program||
    memcmp(&q->custom,&a->custom244,sizeof(q->custom))||!ActorCustomBody(a)||
    !ActorLeaseValid(l)||a->serial!=l->serial||!ActorRefEqual(&a->owner,&l->entity)||
    !m->entered||m->invalid||m->actorSerial!=l->serial||!m->selectionSerial||m->resumed4||
    !ActorCustomPreviousFrame(m,q->frame_generation)||
    a->mapPath.frame!=q->frame_generation||a->mapPath.source!=GSC_MAP_CUSTOM||a->mapPath.kind!=1||
    a->mapPath.goal!=a->goal.assignment||!a->mapPath.goal||
    memcmp(&o->before->goal,&a->goal,sizeof(a->goal))||!ActorMapRouteGoal(l,a))return 0;
 n=cod1NormalRecords[l->actorIndex];
 if(a->turretMount.currentStack[1]==9)
  return !o->map.exited9&&m->currentSource==4&&!m->force250&&
    a->scriptedAux.record==FRESH_AUX_OWNED&&n&&n->value.clip&&n->updated==level.previousTime&&
    /* Visit already validated the empty restart path. The current
     * request now owns mapPath, so check the same incoming record and
     * combat owner against this selection without expecting it empty. */
    (!a->combat.active||(ActorMapScriptedBase(l,a)&&n->mapIdentity==o->treeOwnerIdentity&&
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
static int ActorCustomTransition(void*ctx,int phase,int state,int related,int*out){
 C1ControllerOperation*o=ctx;
 cod1ActorRecord_t*a=o->stage;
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
 if(!ActorCustomDomain(o,a)||a->scriptedController.force250)return 0;
 ActorControllerActualRead(a,&actual);
 if(!Cod1ActorStateConsume(&actual,&queue,o->now,&cb)||actual.top!=queue.top||
    (actual.top!=1&&actual.top!=2)||actual.stack[0]!=a->turretMount.currentStack[0]||
    actual.stack[0]!=queue.stack[0]||actual.stack[1]!=10||
    (actual.top==2&&actual.stack[2]!=COD1_CRITICAL_STATE)||queue.command_count)return 0;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 *o->before=cod1Actors[o->lease.actorIndex]=*a;
 return ActorControllerCurrent(o);
}
