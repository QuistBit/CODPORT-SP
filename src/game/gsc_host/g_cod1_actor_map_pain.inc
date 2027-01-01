/* GAME 656C0 through 6588E. State 7 temporarily owns the animation
 * without changing the Actor's script destination or the base timer. */
extern GscLocomotionMainResult gsc_session_owned_pain_status(GscSession*,uint64_t,
 GscEntityExecutionCertificate,uint64_t);
extern int G_Cod1GscMapActorPain(const C1MCRequest*,const C1MCPrepared*);
static int ActorPainRelay(const cod1ActorLease_t*,int);
/* 52A30 is shared by pain, turret and state-4 entry. Precompute the
 * retired path before changing an external node claim. */
static int ActorMapRetirePath(const cod1ActorRecord_t*a,const float*origin,unsigned char*next){
 const unsigned char*path=(const unsigned char*)a->defaults.pathWords;
 if(C1PFShort(path,0x380)-1>C1PFShort(path,0x386)){
  if(!C1PFRetire(next,path,origin))return 0;
 }else memcpy(next,path,C1PF_BYTES);
 C1PFSetWord(next,0x380,0);
 return 1;
}
static void ActorMapRetireCommit(cod1ActorRecord_t*a,const unsigned char*next){
 memcpy(a->defaults.pathWords,next,C1PF_BYTES);
 a->pathGraphReceipt=0;a->defaults.cell0774=0;
}
static int ActorMapClearPath(cod1ActorRecord_t*a,const float*origin){
 unsigned char next[C1PF_BYTES];
 if(!ActorMapRetirePath(a,origin,next))return 0;
 ActorMapRetireCommit(a,next);return 1;
}
typedef struct {
 C1MapEngagement combat;
 char*error;
 size_t cap;
} C1MapOverlay;
static int ActorMapTurretPain(C1MapOverlay*,int,int,int,int*);
static int ActorMapTurretResume(C1MapOverlay*);
static int ActorMapReleaseClaim(C1MapEngagement*c){
 C1AC14Node held;
 if(!c->member->rawGoal.node0040)
  return !c->member->claimGraph&&!c->actor->turretMount.claimedNode40;
 return ActorClaimRead(c->owner,c->now,&held)&&ActorClaimChange(c->owner,c->now,NULL);
}
/* Shared ENTER 4 after a direct SET or a pain POP. The former graph
 * lease belongs to the combat selection. Keep the script goal and its
 * own graph receipt. 65270 performs a final write to +34. */
static void ActorMapResumeGoal(cod1ActorRecord_t*a,int now){
 cod1ActorScriptedController_t*m=&a->scriptedController;
 a->combat.active=0;a->combat.receipt=0;
 memset(&a->combat.enemy,0,sizeof(a->combat.enemy));
 ActorMapCombatTimer(m,now,500);m->timer34=now+2000;
}
/* Stage EXIT 1/2 and ENTER 4 on the actual queue before releasing the
 * physical claim. No callbacks or fallible work after its publication. */
typedef struct {int base,exited,entered;} C1CombatExit;
static int ActorMapCombatExitState(void*ctx,int phase,int state,int related,int*out){
 C1CombatExit*x=ctx;
 if(!out||x->entered)return 0;
 *out=0;
 if(!x->exited){
  if(phase!=COD1_ACTOR_STATE_EXIT||state!=x->base||related!=4)return 0;
  x->exited=1;
 }else{
  if(phase!=COD1_ACTOR_STATE_ENTER||state!=4||related!=x->base)return 0;
  x->entered=1;
 }
 return 1;
}
static int ActorMapEndCombat(C1MapEngagement*c){
 const cod1ActorLease_t*l=c->owner;
 cod1ActorRecord_t*a=c->actor;
 const cod1SentientRecord_t*t=c->member;
 const GscEntityRef empty={0};
 C1CombatExit x={a->turretMount.currentStack[0]};
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t queue;
 cod1ActorStateCallbacks_t callbacks={&x,ActorMapCombatExitState};
 unsigned char path[C1PF_BYTES];
 if(!ActorLeaseValid(l)||a!=cod1Actors+l->actorIndex||t!=cod1Sentients+l->sentientIndex||
    !ActorMapPathOwner(c->operation)||c->now!=level.time||c->now<0||c->now>INT_MAX-2000||
    !a->alive||!a->combat.active||!a->goalGraphReceipt||a->combat.receipt!=a->goalGraphReceipt||
    !t->enemyKnown||!ActorRefEqual(&t->enemy,&empty)||!ActorRefEqual(&a->combat.enemy,&empty)||
    (x.base!=1&&x.base!=2)||a->critical.top||a->turretMount.currentTop||a->critical.command_count||
    !ActorMapOrdinaryStack(a)||!a->scriptedController.revision||a->scriptedController.revision==UINT64_MAX||
    !ActorMapRetirePath(a,g_entities[l->entity.slot].r.currentOrigin,path))return 0;
 queue=ActorStateQueueKernel(a);ActorControllerActualRead(a,&actual);
 if(queue.stack[0]!=x.base||actual.stack[0]!=x.base||!Cod1ActorCriticalAppend(&queue,1,4))return 0;
 queue.stack[0]=4;
 if(!Cod1ActorStateConsume(&actual,&queue,c->now,&callbacks)||!x.entered||
    actual.top||queue.top||queue.command_count||actual.stack[0]!=4||queue.stack[0]!=4||
    !ActorMapReleaseClaim(c))return 0;
 ActorMapRetireCommit(a,path);
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 ActorMapResumeGoal(a,c->now);
 ++a->scriptedController.revision;
 return 1;
}
/* 5C700 forwards SUSPEND to EXIT. The 5C720 and 5A360
 * resumes from 7, 9, 10 and 11 run the underlying entry, including cover selection. */
static int ActorMapOverlayTransition(void*ctx,int phase,int state,int related,int*out){
 C1MapOverlay*p=ctx;
 C1MapEngagement*c=&p->combat;
 cod1ActorRecord_t*a=c->actor;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 const cod1ActorLease_t*l=c->owner;
 const cod1SentientRecord_t*t=c->member;
 const float*origin=g_entities[l->entity.slot].r.currentOrigin;
 if(!out||!ActorMapPathOwner(c->operation)||!ActorLeaseValid(l))return 0;
 *out=0;
 if(state==7){
  if(related==8&&phase==COD1_ACTOR_STATE_SUSPEND){
   if(!m->force250||m->painEnteredMs!=c->now||!ActorMapPainCriticalShape(a,1))return 0;
   m->force250=0;
   return 1;
  }
  if(related==8&&phase==COD1_ACTOR_STATE_RESUME){
   if(m->force250||!ActorMapPainCritical(a))return 0;
   /* Start the reaction on its first unsuspended visit. There is no
    * pain MAIN to poll until SELECT has actually replaced combat. */
   m->painEnteredMs=c->now;m->requestedCategory260=4;m->requestedClass269=0;m->force250=1;
   return 1;
  }
  if(phase==COD1_ACTOR_STATE_EXIT)return ActorPainRelay(l,c->now);
  if(phase!=COD1_ACTOR_STATE_ENTER)return 0;
  /* PUSH first runs SUSPEND on the base. REPLACE(8,7) goes directly
   * from EXIT8 to ENTER7, keeping the base node just like REPLACE(8,11).
   * A second injury may replace the active overlay, not its claim. */
  if(a->turretMount.currentStack[0]!=3){
   const unsigned node=t->rawGoal.node0040;
   if(node){
    C1AC14Node held;
    /* A second hit can reduce to POP8, REPLACE7. RESUME7 has
     * run locally, while the published stack still contains 8. */
    if(!a->combat.active||(a->turretMount.currentTop!=1&&
       !(related==7&&a->turretMount.currentTop==2&&a->critical.top==1&&
         a->critical.command_count==2&&m->force250&&m->painEnteredMs==c->now&&
         ActorMapPainCriticalShape(a,1)))||
       a->turretMount.currentStack[1]!=related||node>UINT16_MAX||
       (related==8?m->painHeldNode!=0:(related!=7||m->painHeldNode!=node))||
       !ActorClaimRead(l,c->now,&held))return 0;
   }else if(m->painHeldNode||a->turretMount.claimedNode40||t->claimGraph)return 0;
   if(!ActorMapClearPath(a,origin))return 0;
   m->painHeldNode=(uint16_t)node;
  }else if(!ActorMapClearPath(a,origin))return 0;
  m->painEnteredMs=c->now;m->requestedCategory260=4;m->requestedClass269=0;m->force250=1;
  return 1;
 }
 if(a->turretMount.currentStack[0]==3)return ActorMapTurretPain(p,phase,state,related,out);
 if(state==8){
  if(phase==COD1_ACTOR_STATE_ENTER&&m->painEnteredMs==c->now&&!m->force250&&
     ActorMapPainCriticalShape(a,1)){
   m->criticalEnteredMs=c->now;return 1;
  }
  return phase==COD1_ACTOR_STATE_EXIT&&(related==7||related==11);
 }
 if(state==4){
  if(phase==COD1_ACTOR_STATE_SUSPEND||phase==COD1_ACTOR_STATE_RESUME)return related==7||related==11;
  if(phase!=COD1_ACTOR_STATE_ENTER||(related!=1&&related!=2)||
     (t->enemy.epoch&&(related!=1||!ActorMapCoverReplace(c,phase,state,related,out)))||
     c->now>INT_MAX-2000||!ActorMapClearPath(a,origin))return 0;
  ActorMapResumeGoal(a,c->now);
  return 1;
 }
 if((state!=1&&state!=2)||!a->combat.active)return 0;
 if(phase==COD1_ACTOR_STATE_SUSPEND)return (related==7||related==11)&&ActorMapReleaseClaim(c);
 if(phase==COD1_ACTOR_STATE_EXIT){
  if(state==2&&related==1)return ActorMapCoverEnter(c,phase,state,related,out);
  return (related==4||(state==1&&related==2))&&ActorMapReleaseClaim(c);
 }
 if(phase==COD1_ACTOR_STATE_ENTER){
  if(state==1)return ActorMapCoverEnter(c,phase,state,related,out);
  return ActorMapCoverReplace(c,phase,state,related,out);
 }
 if(phase!=COD1_ACTOR_STATE_RESUME||
    (related!=7&&related!=11&&!(related==9&&c->operation->returned)&&
     !(related==10&&c->operation->customSelection)))return 0;
 /* Re-entry, not EXIT7, retires the base claim. EXIT7 can be
  * immediately followed by ENTER7 after another hit. */
 if(related==7&&m->painHeldNode!=t->rawGoal.node0040)return 0;
 if(t->rawGoal.node0040&&((related!=11&&related!=7&&!(related==9&&state==1))||
     !ActorMapReleaseClaim(c)))return 0;
 if(related==7)m->painHeldNode=0;
 if(!t->enemy.epoch&&!ActorMapPathObserve(c->operation,p->error,p->cap))return 0;
 if(!t->enemyKnown)return 0;
 if(!t->enemy.epoch){*out=4;return 1;}
 a->combat.enemy=t->enemy;
 if(state==1)return ActorMapCoverReplace(c,COD1_ACTOR_STATE_ENTER,1,1,out);
 {
  cod1ActorLease_t enemy;
  if(!SentientLeaseForEntity(&t->enemy,&enemy)||enemy.sentientIndex==l->sentientIndex||
     !ActorMapCoverAttempt(c,&enemy,1))return 0;
  if(c->choice.kind){
   if(!ActorMapTakeCover(c,0))return 0;
   *out=1;
  }
  return 1;
 }
}
/* Resume the suspended combat entry after the script releases
 * the clip. The state consumer already did EXIT9 or EXIT10 and popped the stack.
 * Run the remaining re-entry here with the live session and map pose,
 * before choosing a new source. A redirected return runs the real
 * EXIT and ENTER of the next base. A resumed cover visit may stay in 1. */
static int ActorMapResumeScriptedCombat(C1MapOverlay*p){
 C1MapEngagement*c=&p->combat;
 C1MapPathOperation*op=c->operation;
 cod1ActorRecord_t*a=c->actor;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t callbacks={p,ActorMapOverlayTransition};
 const int base=a->turretMount.currentStack[0];
 int next=0;
 if(!op||!m->resumed4||!m->revision||
    (op->customSelection?
     (op->returned||op->customSelection!=m->selectionSerial||m->currentSource!=GSC_MAP_CUSTOM||
      !ActorCustomReturned(a,op->frame.request.generation)):
     (!op->returned||memcmp(op->returned,&op->completion,sizeof(op->completion))||m->currentSource!=4))||
    m->revision==UINT64_MAX||!a->combat.active||!ActorMapPathPlanning(op)||
    !ActorLeaseValid(c->owner)||!ActorMapRouteGoal(c->owner,a))return 0;
 ActorControllerActualRead(a,&actual);
 if((base!=2&&base!=1)||actual.top||actual.stack[0]!=base||
    queue.top||queue.stack[0]!=base||queue.command_count||
    !ActorMapOverlayTransition(p,COD1_ACTOR_STATE_RESUME,base,op->customSelection?10:9,&next))return 0;
 if(next){
  if((next!=(base==1?2:1)&&next!=4)||!Cod1ActorCriticalAppend(&queue,1,next))return 0;
  queue.stack[0]=next;
  if(!Cod1ActorStateConsume(&actual,&queue,c->now,&callbacks)||actual.top||actual.stack[0]!=next||
     queue.top||queue.stack[0]!=next||queue.command_count||!ActorMapPathOwner(op)||
     !ActorLeaseValid(c->owner))return 0;
  ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 }
 if(actual.stack[0]==2&&!ActorMapOpenCombat(c))return 0;
 if(m->revision==UINT64_MAX)return 0;
 ++m->revision;
 if(g_debugMove.integer>1)
  G_Printf("[map resume] owner=%u tick=%d base=%d next=%d action=%d goal=%llu\n",
   c->owner->entity.slot,c->now,base,actual.stack[0],m->timer28,a->goal.assignment);
 return 1;
}
static int ActorPainConsume(C1MapOverlay*p,int pop){
 C1MapEngagement*c=&p->combat;
 cod1ActorRecord_t*a=c->actor;
 cod1ActorActualState_t actual;
 cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
 cod1ActorStateCallbacks_t callbacks={p,ActorMapOverlayTransition};
 const int base=a->turretMount.currentStack[0];
 ActorControllerActualRead(a,&actual);
 if(pop){
  if(actual.top!=1||actual.stack[1]!=7||queue.top!=1||queue.stack[1]!=7||
     queue.command_count||!Cod1ActorCriticalAppend(&queue,3,0))return 0;
  --queue.top;
 }
 if(!queue.command_count||!Cod1ActorStateConsume(&actual,&queue,c->now,&callbacks)||
    (unsigned)actual.top>2u||queue.command_count||queue.top!=actual.top||
    (actual.top&&(pop||actual.stack[1]!=7))||
    (actual.top==2&&(actual.stack[2]!=8||a->scriptedController.force250||
                     !ActorMapPainCriticalShape(a,1)))||
    (actual.stack[0]!=1&&actual.stack[0]!=2&&actual.stack[0]!=3&&actual.stack[0]!=4)||
    !ActorMapPathOwner(c->operation)||!ActorLeaseValid(c->owner))return 0;
 ActorControllerActualCommit(a,&actual);ActorStateQueueCommit(a,&queue);
 ++a->scriptedController.revision;
 /* RESUME1 can exhaust every node and enter 2. RESUME2 without a
  * claim has the same exposure read. In either case discard the stale
  * action from the interrupted animation only after the actual POP. */
 if(pop&&(base==1||base==2)&&actual.stack[0]==2&&!ActorMapOpenCombat(c))return 0;
 if(!actual.top&&actual.stack[0]==3&&!ActorMapTurretResume(p))return 0;
 if(g_debugMove.integer>1)
  G_Printf("[pain state] owner=%u tick=%d base=%d top=%d action=%d entered=%d\n",
   c->owner->entity.slot,c->now,actual.stack[0],actual.top,a->scriptedController.timer28,
   a->scriptedController.painEnteredMs);
 return 1;
}
/* A completed pain overlay may resume state 4 already inside the
 * destination radius. In that case there is no moving route to publish.
 * Retain the completed selection only for this dispatch after POP. */
static int ActorMapPainRest(const cod1ActorRecord_t*a,uint64_t frame){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 return a->alive&&!a->combat.active&&!a->combat.receipt&&!a->turretMount.currentTop&&
  a->turretMount.currentStack[0]==4&&!a->critical.top&&a->critical.stack[0]==4&&
  !a->critical.command_count&&!m->force250&&!m->resumed4&&!m->painHeldNode&&
  m->currentSource==GSC_MAP_PAIN&&m->selectionSerial&&m->lastSelectionFrame&&
  m->lastSelectionFrame<frame&&m->lastSelectionFrame==a->mapPath.frame&&
  a->mapPath.source==GSC_MAP_PAIN&&a->mapPath.category==4&&!a->mapPath.kind&&
  !a->pathGraphReceipt&&a->goalGraphReceipt&&a->mapPath.goal==a->goal.assignment;
}
/* EXIT7 restores state 4 without selecting a new MAIN. A pending
 * +770 yield still belongs to the interrupted goal. ENTER7 cleared
 * its path, so this admits a stationary scan only. */
static int ActorMapPainWait(const cod1ActorRecord_t*a,int now,uint64_t frame){
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 int pair;
 if(now<0||now>=a->mapPath.timeout||a->mapPath.timeout-now>500||
    !ActorMapPainRest(a,frame)||!a->serial||m->actorSerial!=a->serial||!m->entered||m->invalid||
    !a->mapPath.goal||a->pathPlanning||a->defaults.allocation.cell0120!=1||
    C1PFWord((const unsigned char*)a->defaults.pathWords,0x380))return 0;
 pair=ActorMapYieldState(a);
 return pair>=0&&(pair?a->mapPath.singleWait==0:a->mapPath.singleWait==1);
}
/* A returned MAIN requests POP. The caller runs the resumed Think
 * in this dispatch, without a second selection or a second animation step. */
static int ActorMapPainStep(GscSession*s,uint64_t id,C1MapPathOperation*operation,
 int*selected,char*error,size_t cap){
 C1MapPoseCall*f=&operation->frame;
 const cod1ActorLease_t*l=&f->clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 const int now=f->request.now;
 C1MapOverlay p={{l,a,cod1Sentients+l->sentientIndex,now,operation,s,id},error,cap};
 *selected=0;
 if(now<0||now>INT_MAX-2000||m->revision>=UINT64_MAX-4||
    !ActorMapPathOwner(operation)||!ActorLeaseValid(l)||!ActorMapControllerStack(a))return 0;
 if(a->turretMount.currentTop==2&&!a->critical.command_count){
  if(!ActorMapPainCritical(a)||m->criticalEnteredMs<0||now<m->criticalEnteredMs)return 0;
  if(now-m->criticalEnteredMs>10000){
   cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
   if(Cod1ActorCriticalEnd(&queue,0)!=COD1_CRITICAL_LEFT)return 0;
   ActorStateQueueCommit(a,&queue);
  }
 }
 if(a->critical.command_count&&!ActorPainConsume(&p,0))return 0;
 if(!ActorMapPainCurrent(a))return ActorMapControllerStack(a);
 if(m->painEnteredMs<0||now<m->painEnteredMs)return 0;
 if(now>m->painEnteredMs){
  GscEntityExecutionCertificate cert={0};
  GscLocomotionMainResult result;
  if(m->force250||!ActorMapPainSource(a)||m->currentSource!=GSC_MAP_PAIN)return 0;
  cert.owner=l->entity;cert.serial=l->serial;cert.current=ActorInheritedCertificate;
  result=gsc_session_owned_pain_status(s,id,cert,m->selectionSerial);
  if(!ActorMapPathOwner(operation)||!ActorLeaseValid(l))return 0;
  if(result.ok==GSC_MAP_PAIN_ENDED)return ActorPainConsume(&p,1)&&ActorMapControllerStack(a);
  if(result.ok!=GSC_MAP_MAIN_RUNNING){
   if(error&&cap&&*result.error)Q_strncpyz(error,result.error,cap);
   return 0;
  }
 }
 /* A completed pain MAIN returns to ordinary dispatch above. A
  * continuing one keeps the same neighbour checks on its own step. */
 if(!ActorMapContactDispatch(l,a,now)||
    !G_Cod1GscMapActorPain(f->clock.q,f->borrowed)||!ActorMapPathOwner(operation)||
    !ActorLeaseValid(l)||!ActorMapPainCurrent(a)||
    (now-m->painEnteredMs>=500&&!ActorPainRelay(l,now))||
    !ActorMapPathObserve(operation,error,cap))return 0;
 a->defaults.allocation.cell0120=1;
 a->mapPath.frame=f->request.generation;a->mapPath.goal=a->goal.assignment;
 a->mapPath.source=GSC_MAP_PAIN;a->mapPath.category=4;a->mapPath.kind=0;
 *selected=1;
 return ActorMapPainSource(a)&&ActorMapControllerStack(a);
}
