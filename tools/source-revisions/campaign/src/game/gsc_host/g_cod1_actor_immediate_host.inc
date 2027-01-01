static int ActorOrientationPrivate(const void*,size_t);
static void ActorOrientationReset(void);
/* Included after the genuine full catalog generic owner. */
#include "../g_cod1_actor_immediate.h"
#include "../bg_cod1_actor_immediate14.h"
static int ActorAnimationMotionPrivate(const void*,size_t);
static void ActorAnimationMotionReset(void);
static int ActorAnimationMotionInvoke(const GscActorAnimationRequest*,char*,size_t,int(*)(void*),void*);
static int ActorModeNumber(const char*);
static int ActorModeStore(cod1ActorRecord_t*,int);
static int ActorMapModeReady(unsigned);
static struct {int busy,cancelled;uint64_t serial;void*stage;size_t bytes;} cod1ActorImmediateOperation;
static GscActorAnimationHost cod1ActorImmediateFacade;
static int ActorImmediatePrivate(const void*p,size_t n){return ActorOrientationPrivate(p,n)||MoveDeltaGamePrivate(p,n)||ActorFloatPrivate(p,n)||ActorStancePrivate(p,n)||ActorAnimationMotionPrivate(p,n)||ActorOverlap(p,n,&cod1ActorImmediateOperation,sizeof(cod1ActorImmediateOperation))||ActorOverlap(p,n,cod1ActorImmediate,sizeof(cod1ActorImmediate))||ActorOverlap(p,n,&cod1ActorImmediateFacade,sizeof(cod1ActorImmediateFacade))||(cod1ActorImmediateOperation.stage&&ActorOverlap(p,n,cod1ActorImmediateOperation.stage,cod1ActorImmediateOperation.bytes));}
static void ActorImmediateReset(void){ActorOrientationReset();ActorAnimationMotionReset();if(cod1ActorImmediateOperation.busy)cod1ActorImmediateOperation.cancelled=1;if(cod1ActorImmediateOperation.serial!=UINT64_MAX)cod1ActorImmediateOperation.serial++;memset(cod1ActorImmediate,0,sizeof(cod1ActorImmediate));}
typedef struct {GscActorAnimationRequest q;cod1ActorLease_t lease;uint64_t serial,epoch;cod1ActorRecord_t actor;gentity_t body;C1AIRecord previous;C1GARecord aimTree;C1ActorMapCommand*map;const GscActorAnimationRequest*source;int(*current)(void*);void*ctx;} C1AICall;
/* A late script thread can restore default facing while SET 6 is
 * queued or store an angle during death. Its request and Actor clock
 * must both survive each fence. No other immediate action inherits it. */
static int ActorImmediateLease(const GscActorAnimationRequest*q,C1ActorMapCommand*map,
 int(*current)(void*),void*ctx,cod1ActorLease_t*l){
 /* A placed command already owns a map tree and its optional turret
  * peer. Recheck that exact borrow at entry and around every callback. */
 if(ActorGoalLease(&q->entity,l))return !map||ActorMapCommandCurrent(map,q,l,current,ctx);
 return map&&map->q==q&&q->method==GSC_ACTOR_ANIMATION_ORIENT_MODE&&
  ActorClockLease(&q->entity,l)&&
  (ActorMapPendingCommand(cod1Actors+l->actorIndex,q)||ActorMapDeathFacing(cod1Actors+l->actorIndex,q))&&
  ActorMapCommandCurrent(map,q,l,current,ctx);
}
static int ActorImmediateScope(C1AICall*c){cod1ActorLease_t after;
 return c&&cod1ActorImmediateOperation.busy&&!cod1ActorImmediateOperation.cancelled&&c->serial==cod1ActorImmediateOperation.serial&&c->epoch==cod1EntityEpoch&&
  (c->q.method!=GSC_ACTOR_ANIMATION_AIM_NODES||
   (cod1GenericEpoch==c->epoch&&!cod1GenericOperation.busy&&
    !memcmp(&c->aimTree,cod1GenericActors+c->lease.actorIndex,sizeof(c->aimTree))))&&
  c->q.now_ms==level.time&&cod1EntityReady&&!level.spawning&&!level.restarted&&ActorMapAvailable()&&
  (c->map||TurretAnimationMapCurrent(cod1TurretAnimationReceipt))&&
  ActorGoalBuffers(c->source,sizeof(*c->source),NULL,0,NULL,0)&&!ActorImmediatePrivate(c->source,sizeof(*c->source))&&!memcmp(c->source,&c->q,sizeof(c->q))&&
  ActorImmediateLease(c->source,c->map,c->current,c->ctx,&after)&&!memcmp(&after,&c->lease,sizeof(after))&&
  !memcmp(&c->actor,&cod1Actors[c->lease.actorIndex],sizeof(c->actor))&&!memcmp(&c->body,g_entities+c->q.entity.slot,sizeof(c->body))&&!memcmp(&c->previous,cod1ActorImmediate+c->lease.actorIndex,sizeof(c->previous));
}
static int ActorImmediateFence(C1AICall*c){return ActorImmediateScope(c)&&c->current(c->ctx)==1&&ActorImmediateScope(c);}
static void ActorStoreAimNodes(cod1ActorRecord_t*a,const GscActorAnimationRequest*q){
 unsigned i;
 for(i=0;i<6;i++)a->aimNodes154[i]=q->animation[i].ordinal;
 a->aimNodesRuntime=q->runtime_identity;a->aimNodesCatalog=q->catalog_identity;a->aimNodesSet=1;
 if(g_debugMove.integer>1)G_Printf("[397 aim nodes] owner=%u/%u tick=%d nodes=%u,%u,%u,%u,%u,%u\n",
   q->entity.slot,q->entity.generation,q->now_ms,a->aimNodes154[0],a->aimNodes154[1],a->aimNodes154[2],
   a->aimNodes154[3],a->aimNodes154[4],a->aimNodes154[5]);
}
/* 68E1E. All successful facing changes replace the three angle words,
 * whether applied permanently or as part of a speculative movement. */
static void ActorStoreFacing(const cod1ActorLease_t*l,const GscActorAnimationRequest*q,const uint32_t staged[5]){
 C1AIRecord record={0};
 record.known144=1;record.cell0144=staged[4];record.tick=q->now_ms;
 record.lease=*l;record.runtime=q->runtime_identity;record.catalog=q->catalog_identity;
 record.knownAngle=1;record.cell0138=staged[1];record.cell013c=staged[2];record.cell0140=staged[3];
 memcpy(cod1Actors[l->actorIndex].orientAngles138,staged+1,12);
 cod1Actors[l->actorIndex].defaults.allocation.cell0134=staged[0];
 cod1ActorImmediate[l->actorIndex]=record;
}
static int ActorMapPredictionAngle(const GscActorAnimationRequest*q,uint32_t staged[5]){
 static const GscAnimationLengthRequest empty[6]={{0}};
 return q&&q->method==GSC_ACTOR_ANIMATION_ORIENT_MODE&&memchr(q->notify,0,sizeof(q->notify))&&
    !strcmp(q->notify,"face angle")&&!q->scalar_bits[1]&&!q->scalar_bits[2]&&
    !memcmp(q->animation,empty,sizeof(empty))&&C1AI14_OrientAngle(q->scalar_bits[0],staged);
}
/* 66CF0 stores six declarations and 68C60 sets the next movement
 * override. Neither advances the tree. Recheck the live receiver and
 * consume exactly one command from its current MAIN. */
static int ActorMapPathFields(C1ActorMapCommand*m){
 C1MapSetReview review={0};
 C1MapInitialSnapshot*before;
 const GscActorAnimationRequest*q=m->q;
 GscActorAnimationRequest saved;
 const unsigned i=m->lease.actorIndex;
 C1GARecord*r=cod1GenericActors+i;
 cod1ActorRecord_t*a=cod1Actors+i;
 const gentity_t*body=g_entities+m->lease.entity.slot;
 unsigned j;
 int live,ok=0,mode=0,reserved=!G_Cod1ActorReserveSettled();
 int angle=reserved&&q&&q->method==GSC_ACTOR_ANIMATION_ORIENT_MODE;
 uint32_t staged[5]={0};
 C1AIRecord previous={0};
 if(!q||!m->current||
    (!angle&&q->method!=GSC_ACTOR_ANIMATION_AIM_NODES&&q->method!=GSC_ACTOR_ANIMATION_ANIM_MODE)||
    q->precision_bits!=53||q->rounding||(!angle&&q->scalar_bits[0])||q->scalar_bits[1]||q->scalar_bits[2]||
    cod1MapReview||cod1GenericOperation.busy||cod1ActorImmediateOperation.busy||
    !r->used||r->runtime!=q->runtime_identity||r->catalog!=q->catalog_identity||
    !ActorMapPathReview(m,&review,0,reserved)||!ActorMapPathCommandCurrent(m,0))return 0;
 if(angle){
  if(!ActorMapPredictionAngle(q,staged)||!ActorMapModeReady(i))return 0;
  memcpy(&previous,cod1ActorImmediate+i,sizeof(previous));
 }else if(q->method==GSC_ACTOR_ANIMATION_ANIM_MODE){
  if(!memchr(q->notify,0,sizeof(q->notify))||!ActorMapModeReady(i))return 0;
  for(j=0;j<6;j++)if(q->animation[j].ordinal)return 0;
  mode=ActorModeNumber(q->notify);if(mode<0)return 0;
 }else{
  if(q->notify[0])return 0;
  for(j=0;j<6;j++)if(!q->animation[j].ordinal||!ActorGenericBinding(q->animation+j,q->runtime_identity))return 0;
 }
 before=malloc(sizeof(*before));if(!before)return 0;
 saved=*q;
 memcpy(&before->actor,a,sizeof(*a));memcpy(&before->entity,body,sizeof(*body));memcpy(&before->graph,r,sizeof(*r));
 cod1MapReview=&review;cod1GenericOperation.busy=1;
 live=m->current(m->ctx)==1;
 cod1GenericOperation.busy=0;cod1MapReview=NULL;
 if(live&&!memcmp(q,&saved,sizeof(saved))&&!memcmp(&before->actor,a,sizeof(*a))&&
    !memcmp(&before->entity,body,sizeof(*body))&&!memcmp(&before->graph,r,sizeof(*r))&&
    (!angle||!memcmp(&previous,cod1ActorImmediate+i,sizeof(previous)))&&
    (saved.method==GSC_ACTOR_ANIMATION_AIM_NODES||ActorMapModeReady(i))&&
    ActorMapPathReview(m,&review,1,reserved)&&ActorMapPathCommandCurrent(m,1)){
  if(angle){ActorStoreFacing(&m->lease,&saved,staged);ok=1;}
  else if(saved.method==GSC_ACTOR_ANIMATION_ANIM_MODE){
   ok=ActorModeStore(a,mode);
   if(ok&&g_debugMove.integer>1)
    G_Printf("[map animMode] owner=%u tick=%d mode=%d\n",q->entity.slot,q->now_ms,mode);
  }else{ActorStoreAimNodes(a,&saved);ok=1;}
 }
 free(before);return ok;
}
static int ActorImmediateInvokeCore(void*unused,const GscActorAnimationRequest*input,char*error,size_t cap,int(*current)(void*),void*ctx,int sourceOwned,C1ActorMapCommand*map){
 C1AICall*c=NULL;GscActorAnimationRequest q;cod1ActorLease_t lease;C1AIRecord record;uint32_t cells[5]={0},staged[5];int ok=0;(void)unused;
 if(!input||!current||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||ActorImmediatePrivate(input,sizeof(*input))||ActorImmediatePrivate(error,cap))return 0;
 q=*input;
 if(q.method==GSC_ACTOR_ANIMATION_PRONE_NODES||q.method==GSC_ACTOR_ANIMATION_ENTER_PRONE||q.method==GSC_ACTOR_ANIMATION_EXIT_PRONE||q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE)return ActorProneInvoke(input,error,cap,current,ctx);
 if(q.method==GSC_ACTOR_ANIMATION_FLAGGED_ALL && q.animation[0].ordinal==131 &&
    !strcmp(q.animation[0].tree,"generic_human"))
  return ActorScriptedInvoke(NULL,input,error,cap,current,ctx);
 if(q.method!=GSC_ACTOR_ANIMATION_AIM_NODES&&q.method!=GSC_ACTOR_ANIMATION_EXIT_PRONE&&q.method!=GSC_ACTOR_ANIMATION_UPDATE_PRONE&&q.method!=GSC_ACTOR_ANIMATION_ORIENT_MODE&&q.method!=GSC_ACTOR_ANIMATION_ORIENT_ERROR_PREFIX)return ActorGenericInvoke(NULL,input,error,cap,current,ctx);
 if(!sourceOwned&&!ActorControllerForeignMutationAllowed())return 0;
 if(cod1ActorImmediateOperation.busy){cod1ActorImmediateOperation.cancelled=1;return 0;}
 if(q.precision_bits!=53||q.rounding||!q.runtime_identity||!q.catalog_identity||q.now_ms!=level.time||
    cod1ActorImmediateOperation.serial==UINT64_MAX||!ActorImmediateLease(input,map,current,ctx,&lease))return 0;
 if(q.method==GSC_ACTOR_ANIMATION_AIM_NODES){
  const C1GARecord*t=cod1GenericActors+lease.actorIndex;unsigned i;
  /* Resolve against this actor's owned generic_human tree, as native66CF0
   * resolves202DFCF0[actorIndex]. Global catalog membership is insufficient. */
  if(cod1GenericEpoch!=cod1EntityEpoch||cod1GenericOperation.busy||!t->used||!t->nodes||!t->notify||!t->names||
     t->runtime!=q.runtime_identity||t->catalog!=q.catalog_identity||memcmp(&t->lease,&lease,sizeof(lease)))return 0;
  for(i=0;i<6;i++)if(!ActorGenericBinding(q.animation+i,q.runtime_identity))return 0;
  if(q.scalar_bits[0]||q.scalar_bits[1]||q.scalar_bits[2]||q.notify[0])return 0;
 }
 else if(q.method==GSC_ACTOR_ANIMATION_ORIENT_ERROR_PREFIX){
  static const GscAnimationLengthRequest emptyAnimation[6]={{0}};
  if(!memchr(q.notify,0,sizeof(q.notify))||(strcmp(q.notify,"face angle")&&strcmp(q.notify,"face direction"))||
     q.scalar_bits[0]||q.scalar_bits[1]||q.scalar_bits[2]||
     memcmp(q.animation,emptyAnimation,sizeof(emptyAnimation)))return 0;
 }
 else if(q.method==GSC_ACTOR_ANIMATION_ORIENT_MODE){
  if(!memchr(q.notify,0,sizeof(q.notify))||(strcmp(q.notify,"face default")&&strcmp(q.notify,"face angle")&&
     strcmp(q.notify,"face direction")&&strcmp(q.notify,"face current")&&strcmp(q.notify,"face enemy")&&strcmp(q.notify,"face motion")))return 0;
  if(!strcmp(q.notify,"face direction")){
   static const GscAnimationLengthRequest emptyAnimation[6]={{0}};
   if(memcmp(q.animation,emptyAnimation,sizeof(emptyAnimation))||
      !C1AI14_OrientDirection(q.scalar_bits,staged))return 0;
  }else if(!strcmp(q.notify,"face angle")&&!C1AI14_OrientAngle(q.scalar_bits[0],staged))return 0;
 }
 else if(q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE){unsigned i;for(i=0;i<2;i++)if(!ActorGenericBinding(q.animation+i,q.runtime_identity))return 0;for(i=0;i<3;i++){uint32_t bits=q.scalar_bits[i];if(bits>>31||(bits&0x7fffffff)>0x44160000u||((bits&0x7fffffff)&&!(bits&0x7f800000u)))return 0;}if(!C1AI14_ExitFresh(cod1Actors[lease.actorIndex].nativeData.actor.zeroCells))return 0;}
 else {uint32_t bits=q.scalar_bits[0];if(bits>>31||(bits&0x7fffffff)>0x44160000u||((bits&0x7fffffff)&&!(bits&0x7f800000u)))return 0;if(!C1AI14_ExitFresh(cod1Actors[lease.actorIndex].nativeData.actor.zeroCells))return 0;}
 c=malloc(sizeof(*c));if(!c)return 0;memset(c,0,sizeof(*c));c->q=q;c->lease=lease;c->map=map;c->source=input;c->current=current;c->ctx=ctx;c->epoch=cod1EntityEpoch;c->previous=cod1ActorImmediate[lease.actorIndex];
 if(q.method==GSC_ACTOR_ANIMATION_AIM_NODES)c->aimTree=cod1GenericActors[lease.actorIndex];
 memcpy(&c->actor,cod1Actors+lease.actorIndex,sizeof(c->actor));memcpy(&c->body,g_entities+q.entity.slot,sizeof(c->body));
 cod1ActorImmediateOperation.stage=c;cod1ActorImmediateOperation.bytes=sizeof(*c);cod1ActorImmediateOperation.busy=1;cod1ActorImmediateOperation.cancelled=0;c->serial=++cod1ActorImmediateOperation.serial;
 if(!ActorImmediateFence(c)||!ActorImmediateFence(c)||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||ActorImmediatePrivate(error,cap))goto done;
 if(q.method==GSC_ACTOR_ANIMATION_AIM_NODES){
  ActorStoreAimNodes(cod1Actors+lease.actorIndex,&q);
 }
 else if(q.method==GSC_ACTOR_ANIMATION_ORIENT_ERROR_PREFIX){
  memset(&record,0,sizeof(record));
  if(c->previous.runtime==q.runtime_identity&&c->previous.catalog==q.catalog_identity&&!memcmp(&c->previous.lease,&lease,sizeof(lease))){record.knownAngle=c->previous.knownAngle;record.cell0138=c->previous.cell0138;record.cell013c=c->previous.cell013c;record.cell0140=c->previous.cell0140;}
  record.known144=1;record.cell0144=0;record.tick=q.now_ms;record.lease=lease;record.runtime=q.runtime_identity;record.catalog=q.catalog_identity;
  /* Native order: +144=0 before +134=1. No angle kernel, rollback or
   * successful orientation publication; retained angle knowledge stays owned. */
  cod1ActorImmediate[lease.actorIndex]=record;
  cod1Actors[lease.actorIndex].defaults.allocation.cell0134=1;
 }
 else if(q.method==GSC_ACTOR_ANIMATION_ORIENT_MODE){
  /* Canonical allocation-owned angles preserve native untouched cells. */
  cells[0]=c->actor.defaults.allocation.cell0134;
  memcpy(cells+1,c->actor.orientAngles138,12);
  /* Direct angles and directions were staged before the callbacks.
   * Their input and receiver are still the ones checked above. */
  if(!strcmp(q.notify,"face current")){
   if(c->actor.desiredAngleUnavailable||(c->actor.desiredAngle148&0x7fffffff)>0x49742400u||
      !C1AI14_OrientCurrent(cells,c->actor.desiredAngle148,staged))goto done;
  }else if(strcmp(q.notify,"face angle")&&strcmp(q.notify,"face direction")){
   if(!C1AI14_OrientDefault(cells,staged))goto done;
   /* 68E1E. The generic entry clears +144 and preserves the three
    * angle words. 55840 resolves the live target at movement time. */
   if(!strcmp(q.notify,"face enemy"))staged[0]=3;
   else if(!strcmp(q.notify,"face motion"))staged[0]=2; /* 68E97 */
  }
  /* The selected death MAIN owns its heading. Keep the written angle
   * for this receiver without re-enabling a locomotion override. */
  if(c->actor.scriptedController.currentSource==GSC_MAP_DEATH)staged[0]=0;
  ActorStoreFacing(&lease,&q,staged);
 }
 /* Fresh ExitProne is an actual native early return, with every byte retained.
  * There is no fabricated transition, successful active-prone fallback/event. */
 ok=1;
done:cod1ActorImmediateOperation.stage=NULL;cod1ActorImmediateOperation.bytes=0;cod1ActorImmediateOperation.busy=0;free(c);return ok;
}
/* Six-node AIM uses kind4; actual fresh ExitProne uses separate kind6.
 * Consume the exact
 * VM/Session offer before Core callbacks; retain the ordinary owner fences.
 * Every early Core refusal closes and poisons the once-only source receipt. */
extern int MapSessionBeginCommand(const GscActorAnimationRequest*,int(*)(void*),void*);
/* 69010..69075 only stores the typed declaration at +11B4. The
 * command already owns MapSessionBeginCommand and the second, post-
 * callback ActorMapReceiverValidate pair. Recheck that exact tree and
 * allocation without advancing weights or requiring a mounted gun. */
static int ActorMapSelectTurret(C1ActorMapCommand*m){
 static const GscAnimationLengthRequest empty[5]={{0}};
 const GscActorAnimationRequest*q=m->q;
 cod1ActorLease_t lease;
 cod1ActorRecord_t*a;
 if(!q||q->method!=GSC_ACTOR_ANIMATION_SET_TURRET||!m->current||
    q->precision_bits!=53||q->rounding||q->notify[0]||
    q->scalar_bits[0]||q->scalar_bits[1]||q->scalar_bits[2]||
    memcmp(q->animation+1,empty,sizeof(empty))||
    !q->runtime_identity||!q->catalog_identity||!q->animation[0].ordinal||
    !ActorGenericBinding(q->animation,q->runtime_identity)||
    cod1MapReview||cod1ActorImmediateOperation.busy||!G_Cod1ActorReserveSettled()||
    !ActorMapAnimationLease(&q->entity,&lease,q,NULL)||
    !ActorMapCommandCurrent(m,q,&lease,m->current,m->ctx))return 0;
 a=cod1Actors+lease.actorIndex;
 a->turretAnimRuntime=q->runtime_identity;
 a->turretAnimCatalog=q->catalog_identity;
 a->turretAnim11B4=q->animation[0].ordinal;
 return 1;
}
/* Side knobs belong to the configured Look groups. Before movement
 * starts the receiver may have its INIT tree or an active scripted
 * state 9. A closed facial SetAnim already has its own clock path. */
static int ActorMapUnroutedLook(const C1ActorMapCommand*m){
 const unsigned i=m->lease.actorIndex;
 const GscActorAnimationRequest*q=m->q;
 if(cod1Actors[i].mapPath.frame||cod1GenericActors[i].tick>m->now)return 0;
 /* The face clock keeps advancing on idle Actors with no body MAIN.
  * A look task can run both on the new INIT tree and immediately
  * after the first face clock closes. The owner is checked below. */
 if(q->method==GSC_ACTOR_ANIMATION_KNOB_ALL&&
    (cod1FaceFrames[i].frame||cod1GenericActors[i].tick==m->now)&&
    !cod1Actors[i].scriptedController.currentSource&&!cod1Actors[i].scriptedController.selectionSerial)return 1;
 if(cod1FaceFrames[i].frame)
  return cod1FaceFrames[i].tick==cod1GenericActors[i].tick&&
     q->method==GSC_ACTOR_ANIMATION_KNOB_ALL&&cod1Actors[i].scriptedController.currentSource==4;
 if(cod1GenericActors[i].tick==m->now)
  return !cod1Actors[i].scriptedController.currentSource&&
     !cod1Actors[i].scriptedController.selectionSerial&&q->method==GSC_ACTOR_ANIMATION_SET&&
     ActorMapFacialPose(q);
 return q->method==GSC_ACTOR_ANIMATION_KNOB_ALL||
    (q->method==GSC_ACTOR_ANIMATION_SET&&ActorMapFacialPose(q));
}
/* A named facial restart may reach a freshly entered Actor in the
 * spawn or trigger wave before STEP. This predicate only routes the
 * request. The complete INIT lease, clock and resource checks run on
 * both sides of current() in ActorMapLookBlendReview. */
static int ActorMapInitFaceRestart(const C1ActorMapCommand*m){
 const unsigned i=m->lease.actorIndex;
 const GscActorAnimationRequest*q=m->q;
 return q&&q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART&&
    !cod1Actors[i].mapPath.frame&&!cod1FaceFrames[i].frame&&
    (cod1GenericActors[i].tick<m->now||
     (cod1GenericActors[i].tick==m->now&&cod1FaceFrames[i].tick==m->now&&
      cod1FaceFrames[i].gameFrame==level.framenum&&
      !memcmp(q->notify,GSC_MAP_FACE_NOTIFY,sizeof(GSC_MAP_FACE_NOTIFY))))&&ActorMapFacialPose(q);
}
/* Use the declared Look groups and the VM's current task, never an
 * animation name, mission or entity number. MAIN commands retain the
 * movement gate even if they happen to edit one of these groups. */
extern uint64_t MapSessionSideTask(const GscActorAnimationRequest*,int(*)(void*),void*,uint64_t,int);
static uint64_t ActorMapPathSideTask(const C1ActorMapCommand*m){
 const unsigned i=m->lease.actorIndex;
 const GscActorAnimationRequest*q=m->q;
 const C1GARecord*r=cod1GenericActors+i;
 c1al14State_t look;
 if(!q||q->method!=GSC_ACTOR_ANIMATION_KNOB_ALL||!cod1Actors[i].mapPath.frame||
    !r->used||r->tick>m->now||!q->animation[1].ordinal)return 0;
 /* The look thread can wake during STEP or after it closes, before
  * movement selects a body. A partial row must belong to this STEP. */
 if(r->tick==m->now){
  const C1FaceFrame*f=cod1FaceFrames+i;
  if(!f->frame||f->suppressed||f->tick!=m->now||
     !((f->done==1&&!f->open)||(!f->done&&f->open==1&&
          G_Cod1GscMapPathPartial(&m->lease,f->identity,f->frame)))||
     f->gameFrame!=level.framenum||f->frame-1!=cod1Actors[i].mapPath.frame)return 0;
 }
 memcpy(&look,r->lookCells,sizeof(look));
 return look.ready&&C1AL14_StateValid(&look)&&
   (q->animation[1].ordinal==look.nodes[1]||q->animation[1].ordinal==look.nodes[2])?
    MapSessionSideTask(q,m->current,m->ctx,m->lease.serial,0):0;
}
typedef struct C1MapLookBlend {
 uint64_t sideTask,scriptedTask,pathGoal,assignment,graph;
 unsigned coverSlot;
 GscEntityRef combatEnemy;
 C1MapEyeRead eye;
 const C1NormalRecord*source;
 C1NormalRecord record;
 cod1ActorScriptedController_t controller;
 cod1ActorScriptedAux_t aux;
 cod1ActorQueuedState_t queue;
 C1MapQueued replacement;
 C1ActorLookClock idleClock;
 c1al14State_t look;
 c1XAnimRow_t body;
} C1MapLookBlend;
/* A sparse insertion can relink an adjacent sibling or a shared parent.
 * Preserve both clock banks and the registration on every named path.
 * Concurrent dialogue has its own generation, distinct from the body. */
static int ActorMapLookTrack(unsigned n,unsigned root,const C1ActorXAnimCommand*edit){
 if(!n||n>=C1GA_COUNT||C1AGT14_Descendant(cod1GenericDefinitions,n,root))return 0;
 if(!edit)return 1;
 for(;;n=cod1GenericDefinitions[n].parent){
  const c1XAnimRow_t*old=C1XAnimGet(edit->tx.tree,n);
  const c1XAnimRow_t*next=C1XAnimRead(&edit->tx,n);
  if(!old||!next||next->generation!=old->generation||next->slot!=old->slot||
     next->registrationGeneration!=old->registrationGeneration||
     memcmp(&next->server,&old->server,sizeof(old->server))||
     memcmp(&next->client,&old->client,sizeof(old->client))||
     memcmp(&next->flag,&old->flag,sizeof(old->flag)))return 0;
  if(!n)break;
 }
 return 1;
}
static int ActorMapLookTracks(const C1GARecord*r,unsigned root,const C1ActorXAnimCommand*edit){
 for(unsigned j=0;j<r->notify->nameCount;++j)
  if(!ActorMapLookTrack(r->names[j].ordinal,root,edit))return 0;
 return 1;
}
/* SELECT records the frame of the last source change. Many later UPDATEs
 * can advance the scripted body without selecting a new MAIN. Bind that
 * exact record at the preceding closed tick. When a note wakes the look
 * thread after face preparation but before UPDATE, that same record
 * still belongs to the previous tick. The face read checks the active
 * STEP bucket on both sides of the edit for a partially advanced row. */
static int ActorMapScriptedLookOwner(const C1ActorMapCommand*m,C1MapLookBlend*saved,
 unsigned root,const C1ActorXAnimCommand*edit){
 const cod1ActorLease_t*l=&m->lease;
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*c=&a->scriptedController;
 const cod1ActorScriptedAux_t*aux=&a->scriptedAux;
 const C1NormalRecord*n=cod1NormalRecords[i];
 const C1GARecord*r=cod1GenericActors+i;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const c1XAnimTree_t*tree=&cod1ActorXAnim[i].tree;
 const C1ActorPoseRead*p=m->triggerPose;
 const C1MapQueued*q=&cod1MapTrees.projection[i].queued;
 const c1XAnimRow_t*row;
 C1MapEyeRead trigger={0};
 if(!f->frame||f->suppressed||!f->selected||!f->scripted||
     (p?(p->frame!=f->frame||f->open||f->done!=1||
         !ActorMapInitLookPrevious(l,f,m->now,1,&trigger)||
         trigger.initInstance!=p->phase.instance||trigger.initGeneration!=p->phase.generation||
         trigger.initSession!=p->phase.session):
        (f->tick!=m->now||f->gameFrame!=level.framenum||level.previousTime>=m->now||
         c->lastSelectionFrame>=f->frame||
         !((f->open==1&&!f->done)||(!f->open&&f->done==1))))||
    cod1ControllerOperation.busy||cod1NormalOperation.busy||cod1NormalUpdate.busy||actorStop.busy||
    !a->alive||!a->dobj.present||a->scriptStateBusy||a->mapPath.source||
    !c->initialized||!c->entered||!c->initTask||!c->revision||c->invalid||c->force250||c->resumed4||
    c->actorSerial!=l->serial||c->runtime!=f->runtime||c->catalog!=f->catalog||
    c->currentSource!=4||!c->selectionSerial||!c->lastSelectionFrame||c->lastSelectionFrame>f->frame||
    aux->actorSerial!=l->serial||!aux->revision||
    aux->record!=FRESH_AUX_OWNED||!EntityLinkScripted(a)||
    !n||(edit&&n!=saved->source)||!n->present||!n->revision||n->clockSelection||n->created>n->updated||
     n->updated!=(p?f->tick:level.previousTime)||!n->value.firstUpdate||!C1ASR14_Record(&n->value)||
    n->runtime!=r->runtime||n->catalog!=r->catalog||n->resources!=cod1ScriptedResources.revision||
    memcmp(&n->lease,l,sizeof(*l))||n->mapSelection!=c->selectionSerial||n->mapIdentity!=f->identity||
    !n->value.clip||n->value.clip>=C1GA_COUNT||
    !(row=C1XAnimGet(tree,n->value.clip))||
    (edit&&(edit->tx.tree!=tree||edit->tx.revision!=tree->revision||edit->tx.failed))||
    !ActorMapLookTracks(r,root,edit))return 0;
 if(q->selection){
  /* A side task can wake before SELECT with REPLACE 9 queued.
   * Bind an open STEP through the scoped eye read. A later wake
   * needs the unique completed row on both sides of the edit.
   * The disarmed body remains owned until SELECT consumes the queue. */
  if(q->detached||a->turretMount.currentStack[0]!=4||
     (p?q->frame!=p->phase.generation:
        (q->frame!=f->frame||(f->open?saved->eye.partial!=C1_EYE_NATIVE:
          (saved->eye.partial||!G_Cod1GscMapPathStepped(l,f->identity,f->frame)))))||
     a->mapPath.push.selection||!ActorMapScriptedBase(l,a)||
     n->clipNative!=cod1GenericSourceOrder.order[n->value.clip]||
     !ActorMapQueuedRebind(l,a,r,n)||!ActorMapLookTrack(q->ordinal,root,edit))return 0;
 }else if(aux->prefix!=FRESH_PREFIX_UNUSED||
          !ActorMapScriptedStack(l,a,n->mapIdentity,n->mapRegistration)||
          !ActorMapLiveRecord(r,tree,n))return 0;
 if(!p){
  const C1ActorLookClock*clock=cod1ActorLookClocks+i;
  if(clock->lease!=l->serial||clock->epoch!=l->entity.epoch||
     (clock->tick!=level.previousTime&&clock->tick!=m->now)||
     (edit&&memcmp(clock,&saved->idleClock,sizeof(*clock))))return 0;
  if(!edit){
   saved->idleClock=*clock;
   saved->scriptedTask=MapSessionSideTask(m->q,m->current,m->ctx,l->serial,0);
   if(!saved->scriptedTask)return 0;
  }
 }
 if(edit)return !memcmp(n,&saved->record,sizeof(*n))&&
    !memcmp(q,&saved->replacement,sizeof(*q))&&
    !memcmp(&a->critical,&saved->queue,sizeof(saved->queue))&&
    !memcmp(c,&saved->controller,sizeof(*c))&&!memcmp(aux,&saved->aux,sizeof(*aux))&&
     !memcmp(row,&saved->body,sizeof(*row))&&
     (p||(saved->scriptedTask&&MapSessionSideTask(m->q,m->current,m->ctx,l->serial,1)==saved->scriptedTask));
 saved->source=n;
 saved->replacement=*q;saved->queue=a->critical;
 memcpy(&saved->record,n,sizeof(*n));memcpy(&saved->controller,c,sizeof(*c));
 memcpy(&saved->aux,aux,sizeof(*aux));memcpy(&saved->body,row,sizeof(*row));
 return 1;
}
/* A side knob edits the live sparse tree in the pre-Actor wave.
 * Movement owns the base selection. Bind that selection and its goal
 * without borrowing an instruction from its suspended thread. */
static int ActorMapLookPush(const cod1ActorRecord_t*a,const cod1ActorLease_t*l){
 return !a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&
    a->critical.top==1&&a->critical.stack[0]==4&&a->critical.stack[1]==9&&
    a->critical.command_count==1&&a->critical.commands[0].operation==2&&a->critical.commands[0].state==9&&
    a->scriptedAux.actorSerial==l->serial&&a->scriptedAux.admitted==1&&
    a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED&&
    a->scriptedAux.link==FRESH_LINK_UNATTACHED&&!a->combat.active&&!a->combat.receipt;
}
/* A look side task can outlive sight of a target. Pin the selected
 * combat or search body and its target across the sparse tree edit.
 * The controller still owns every movement and aim instruction. */
static int ActorMapLookPathSource(const C1ActorMapCommand*m,C1MapLookBlend*saved,int finish){
 const cod1ActorLease_t*l=&m->lease;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const int source=a->mapPath.source;
 if(source==GSC_MAP_REACQUIRE&&a->critical.command_count==1&&a->critical.commands[0].state==9){
  /* A trigger can queue PUSH 9 and wake the gaze task before ENTER.
   * Bind the closed search MAIN to the pending movement transition
   * on both reads, leaving the ordinary stack and its queue untouched. */
  const C1ActorPoseRead*p=m->triggerPose;
  if(!p||a->turretMount.currentTop||a->turretMount.currentStack[0]!=2||
     a->scriptedAux.link!=FRESH_LINK_UNATTACHED||a->mapPath.goal!=a->goal.assignment||
     m->bank.epoch!=l->entity.epoch||
     !ActorMapMovementBeforePush(l,a,p->phase.generation,p->identity,m->bank.program))return 0;
 }else{
  if((a->critical.command_count&&
       (a->critical.command_count!=1||(!ActorMapControllerStack(a)&&!ActorMapLookPush(a,l))))||
     !ActorLocomotionControllerCurrent(a,l->serial))return 0;
  if(source>=1&&source<=3)return 1;
  if(source>=GSC_MAP_COVER_FIRST&&source<=GSC_MAP_COVER_LAST){
   /* A gaze task can wake on the last closed cover pose. Pin the
    * physical claim as well as the selected direction and enemy.
    * The side edit cannot transfer ownership to a different node. */
   const cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
   if(!m->triggerPose||a->turretMount.currentTop||a->critical.top||a->critical.command_count||
      !ActorMapCoverFiring(a)||s->rawGoal.node0040>2048||!s->enemyKnown||
      !ActorRefEqual(&s->enemy,&a->combat.enemy)||
      (finish&&saved->coverSlot!=s->rawGoal.node0040))return 0;
   if(!finish)saved->coverSlot=s->rawGoal.node0040;
  }else if(source!=GSC_MAP_COMBAT&&source!=GSC_MAP_REACQUIRE)return 0;
  /* A USE notification can assign the next node before the independent
   * gaze task edits the previous search pose. Only that closed pose can
   * still supply the Look tracks. The retired route cannot move the actor. */
  if(!ActorMapCombatRoot(a)&&
     (source!=GSC_MAP_REACQUIRE||!m->triggerPose||a->critical.command_count||
      a->turretMount.currentTop||a->critical.top||a->goal.changed!=1||
      a->goal.assigned!=1||a->goal.assignment-1!=a->mapPath.goal||
      a->combat.receipt!=a->goalGraphReceipt||!ActorMapDisplacedSearch(a)))return 0;
 }
 if(!a->combat.enemy.epoch||!a->combat.enemy.generation)return 0;
 if(finish)return ActorRefEqual(&saved->combatEnemy,&a->combat.enemy);
 saved->combatEnemy=a->combat.enemy;
 return 1;
}
static int ActorMapPathLookOwner(const C1ActorMapCommand*m,C1MapLookBlend*saved,
 unsigned root,const C1ActorXAnimCommand*edit){
 const cod1ActorLease_t*l=&m->lease;
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*c=&a->scriptedController;
 const C1GARecord*r=cod1GenericActors+i;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const C1ActorPoseRead*p=m->triggerPose;
 const c1XAnimTree_t*tree=&cod1ActorXAnim[i].tree;
 C1MapEyeRead trigger={0};
 if(!saved->sideTask||ActorMapPathSideTask(m)!=saved->sideTask||
    !f->selected||!f->scripted||f->suppressed||
    (p?(!f->done||f->open||!p->frame||p->frame!=f->frame||p->frame!=a->mapPath.frame||
        !ActorMapInitLookPrevious(l,f,m->now,1,&trigger)||
        trigger.initInstance!=p->phase.instance||trigger.initGeneration!=p->phase.generation||
        trigger.initSession!=p->phase.session):
       (r->tick!=m->now||!f->frame||a->mapPath.frame!=f->frame-1))||
    cod1MapTrees.projection[i].queued.selection||
    cod1ControllerOperation.busy||cod1NormalOperation.busy||cod1NormalUpdate.busy||actorStop.busy||
    !a->alive||!a->dobj.present||a->scriptStateBusy||
    !c->initialized||!c->entered||!c->initTask||!c->revision||c->invalid||c->force250||c->resumed4||
    c->actorSerial!=l->serial||c->runtime!=f->runtime||c->catalog!=f->catalog||
    c->currentSource!=a->mapPath.source||
    !c->selectionSerial||c->lastSelectionFrame!=a->mapPath.frame||
    !ActorMapLookPathSource(m,saved,edit!=NULL)||!a->mapPath.goal||
    a->goal.assignment<a->mapPath.goal||!ActorMapRouteGoal(l,a)||
    (edit&&(edit->tx.tree!=tree||edit->tx.revision!=tree->revision||edit->tx.failed))||
    !ActorMapLookTracks(r,root,edit))return 0;
 if(!p){
  const C1ActorLookClock*clock=cod1ActorLookClocks+i;
  if(clock->lease!=l->serial||clock->epoch!=l->entity.epoch||
     (clock->tick!=f->tick&&clock->tick!=level.previousTime)||
     (edit&&memcmp(clock,&saved->idleClock,sizeof(*clock))))return 0;
  if(!edit)saved->idleClock=*clock;
 }
 if(edit)return !memcmp(c,&saved->controller,sizeof(*c))&&
    !memcmp(&a->scriptedAux,&saved->aux,sizeof(saved->aux))&&
    !memcmp(&a->critical,&saved->queue,sizeof(saved->queue))&&
    saved->pathGoal==a->mapPath.goal&&saved->assignment==a->goal.assignment&&
    saved->graph==a->goalGraphReceipt&&
    MapSessionSideTask(m->q,m->current,m->ctx,l->serial,1)==saved->sideTask;
 memcpy(&saved->controller,c,sizeof(*c));memcpy(&saved->aux,&a->scriptedAux,sizeof(saved->aux));
 saved->queue=a->critical;
 saved->pathGoal=a->mapPath.goal;saved->assignment=a->goal.assignment;
 saved->graph=a->goalGraphReceipt;
 return 1;
}
/* The first closed face step can resume the look script before the
 * base controller has ever selected a body. Its look clock is still on
 * the preceding tick. Keep the idle visit distinct from a queued PUSH. */
static int ActorMapIdleLookBase(const cod1ActorRecord_t*a,const cod1ActorLease_t*l){
 return !a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&
    !a->critical.top&&a->critical.stack[0]==4&&!a->critical.command_count&&
    a->scriptedAux.actorSerial==l->serial&&a->scriptedAux.record==FRESH_AUX_EMPTY&&
    a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
    !a->combat.active&&!a->combat.receipt;
}
/* All owners use the same validated request and the same sparse journal.
 * Recheck the phase, pose, resources and registrations across current(). */
static int ActorMapIdleLookOwner(const C1ActorMapCommand*m,C1MapLookBlend*saved,
 unsigned root,const C1ActorXAnimCommand*edit){
 const cod1ActorLease_t*l=&m->lease;
 const unsigned i=l->actorIndex;
 const cod1ActorRecord_t*a=cod1Actors+i;
 const cod1ActorScriptedController_t*c=&a->scriptedController;
 const C1FaceFrame*f=cod1FaceFrames+i;
 const C1ActorPoseRead*p=m->triggerPose;
 const c1XAnimTree_t*tree=&cod1ActorXAnim[i].tree;
 const C1ActorLookClock*clock=cod1ActorLookClocks+i;
 /* Do not advance either clock here. The next controller visit owns
  * the body step, including when a task has already queued PUSH 9. */
 /* INIT can publish Look nodes and set their weights synchronously.
  * No previous pose or completed face step exists in that frame. */
 if(!f->selected||!f->scripted||f->open||f->suppressed||
    (f->frame?!f->done:(p||f->done||clock->tick!=f->tick||
     (!ActorMapIdleLookBase(a,l)&&!(ActorMapInitFaceRestart(m)&&ActorMapLookPush(a,l)))))||
    clock->lease!=l->serial||clock->epoch!=l->entity.epoch||
    (clock->tick!=f->tick&&(p||clock->tick!=level.previousTime||
     clock->tick>=f->tick||(!ActorMapLookPush(a,l)&&!ActorMapIdleLookBase(a,l))))||
    (a->critical.command_count&&!ActorMapLookPush(a,l))||
    (p?(p->frame!=f->frame||!G_Cod1GscMapTriggerPhase(&p->phase)||
        p->phase.session!=cod1GenericMapOwner.id||p->phase.previousTime!=f->tick):
       (f->tick!=m->now||f->gameFrame!=level.framenum))||
    f->tick!=cod1GenericActors[i].tick||!a->alive||!a->dobj.present||a->scriptStateBusy||
    !c->initialized||!c->entered||!c->initTask||!c->revision||c->invalid||c->force250||c->resumed4||
    c->actorSerial!=l->serial||c->runtime!=f->runtime||c->catalog!=f->catalog||
    c->currentSource||c->selectionSerial||c->lastSelectionFrame||a->mapPath.frame||a->mapPath.source||
    cod1NormalRecords[i]||cod1MapTrees.projection[i].queued.selection||
    cod1ControllerOperation.busy||cod1NormalOperation.busy||cod1NormalUpdate.busy||actorStop.busy||
    (edit&&(edit->tx.tree!=tree||edit->tx.revision!=tree->revision||edit->tx.failed))||
    (root&&!ActorMapLookTracks(cod1GenericActors+i,root,edit)))return 0;
 if(edit)return !memcmp(c,&saved->controller,sizeof(*c))&&!memcmp(&a->scriptedAux,&saved->aux,sizeof(saved->aux))&&
     !memcmp(clock,&saved->idleClock,sizeof(*clock))&&!memcmp(&a->critical,&saved->queue,sizeof(saved->queue));
 saved->controller=*c;saved->aux=a->scriptedAux;saved->queue=a->critical;saved->idleClock=*clock;
 return 1;
}
static int ActorMapLookBlendReview(C1ActorMapCommand*m,C1MapSetReview*a,C1MapLookBlend*saved,
 C1MapClipRead*clip,int facial,const C1ActorXAnimCommand*edit){
 if(!m||m->lease.actorIndex>=COD1_ACTOR_CAPACITY||!a||!saved||!clip)return 0;
 C1MapEyeRead*eye=&saved->eye;
 const int finish=edit!=NULL;
 const unsigned i=m->lease.actorIndex;
 const GscActorAnimationRequest*q=m->q;
 const C1ActorPoseRead*p=m->triggerPose;
 const C1GARecord*r=cod1GenericActors+i;
 static const GscActorAnimationRequest empty={0};
 c1al14State_t look;
 unsigned n,root,used=facial?1:2;
 const int restart=facial&&q&&q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART;
 const int initFace=facial&&q&&(q->method==GSC_ACTOR_ANIMATION_SET||restart)&&!p&&
    r->tick==m->now&&!cod1FaceFrames[i].frame;
 const int idle=!facial&&q&&q->method==GSC_ACTOR_ANIMATION_KNOB_ALL&&
    (cod1FaceFrames[i].frame||r->tick==m->now)&&
    !cod1Actors[i].mapPath.frame&&!cod1Actors[i].scriptedController.currentSource;
 const int currentPath=!p&&saved->sideTask&&r->tick==m->now;
 const int currentScripted=!p&&!facial&&q&&q->method==GSC_ACTOR_ANIMATION_KNOB_ALL&&
    r->tick==m->now&&cod1FaceFrames[i].frame&&!cod1Actors[i].mapPath.frame&&
    cod1Actors[i].scriptedController.currentSource==4;
 if(!q||m->lookNodes||q->now_ms!=m->now||(!p&&!idle&&!initFace&&!currentPath&&!currentScripted)||
    (p&&(!p->scripted||p->pendingMuzzle||memcmp(&p->header.lease,&m->lease,sizeof(m->lease))))||
    (!!cod1Actors[i].mapPath.frame!=!!saved->sideTask)||(saved->sideTask&&!currentPath&&(!p||!p->frame))||
    (currentPath||currentScripted||(p&&p->frame)?facial:!!cod1Actors[i].scriptedController.lastSelectionFrame)||
    cod1Actors[i].turretMount.mounted||cod1ActorLookOperation.busy||
    (restart?!ActorMapInitFaceRestart(m):memcmp(q->notify,empty.notify,sizeof(q->notify)))||
    memcmp(q->animation+used,empty.animation+used,sizeof(q->animation)-used*sizeof(q->animation[0]))||
    !G_Cod1ActorReserveSettled()||!ActorMapCommandCurrent(m,q,&m->lease,m->current,m->ctx)||
    !ActorMapReviewRecord(m,a,finish)||!r->used||!ActorPoseReadAllowed(r,m->now,p)||
    !ActorMapEyeReadScoped(&m->lease,m->now,eye,finish,1,NULL))return 0;
 if(p&&!p->frame&&(!eye->initTask||eye->initInstance!=p->phase.instance||
    eye->initGeneration!=p->phase.generation||eye->initSession!=p->phase.session))return 0;
 memcpy(&look,r->lookCells,sizeof(look));
 if(!look.ready||!C1AL14_StateValid(&look)||
    (finish&&memcmp(&look,&saved->look,sizeof(look))))return 0;
 if(!finish)saved->look=look;
 /* Speech is owned by the map facial bank. The ordinary facial
  * resource guard validates the token, cursor, generation, pending
  * delivery, binding and the complete clip before and after the edit.
  * The initial body can inherit one named face on this tree. */
 if(initFace&&restart&&(!ActorMapBeforeBody(r)||
    (r->notify->nameCount&&r->names[0].ordinal!=q->animation[0].ordinal)))return 0;
 if(facial)return (restart||q->method==GSC_ACTOR_ANIMATION_SET)&&
    (!initFace||ActorMapIdleLookOwner(m,saved,0,edit))&&ActorMapFacialResources(m,clip,finish);
 n=q->animation[0].ordinal;root=q->animation[1].ordinal;
 return q->method==GSC_ACTOR_ANIMATION_KNOB_ALL&&n&&n<C1GA_COUNT&&root&&root<C1GA_COUNT&&
    (root==look.nodes[1]||root==look.nodes[2])&&cod1GenericDefinitions[root].children&&
    !cod1GenericDefinitions[n].children&&C1AGT14_Descendant(cod1GenericDefinitions,n,root)&&
    m->clips[0].frames==1&&!m->clips[0].notes&&!m->clips[0].frequencyBits&&
    !r->notify->pending[n]&&!r->notify->pendingTick[n]&&
    !r->notify->pending[root]&&!r->notify->pendingTick[root]&&
    (idle?ActorMapIdleLookOwner(m,saved,root,edit):
     saved->sideTask?ActorMapPathLookOwner(m,saved,root,edit):
      ((p&&!p->frame)||ActorMapScriptedLookOwner(m,saved,root,edit)));
}
/* Pin the previous pose only for the lifetime of this command. Both
 * ActorMapPathReview calls validate it, including after current(). */
static int ActorMapPathFieldsAtClock(C1ActorMapCommand*m){
 C1ActorPoseRead prior;
 int ok;
 if(m->triggerPose)return 0;
 const C1GARecord*r=cod1GenericActors+m->lease.actorIndex;
 const int mode=m->q->method==GSC_ACTOR_ANIMATION_ANIM_MODE;
 if((!mode&&m->q->method!=GSC_ACTOR_ANIMATION_AIM_NODES)||r->tick==m->now)
  return ActorMapPathFields(m);
 if(!G_Cod1ActorReserveSettled()||!(mode?ActorMapTriggerPathEdit(m,r):ActorMapTriggerAim(m))||
    !ActorPoseReadBeginMode(&m->lease.entity,m->now,&prior,!cod1Actors[m->lease.actorIndex].alive))return 0;
 m->triggerPose=&prior;
 ok=ActorMapPathFields(m);
 m->triggerPose=NULL;
 return ok;
}
static int ActorImmediateInvoke(void*unused,const GscActorAnimationRequest*input,char*error,size_t cap,int(*current)(void*),void*ctx){
 GscActorAnimationRequest q;int owned,ok,kind=4;C1ActorMapCommand scope,*mapCommand=NULL;
 /* ActorGoalBuffers checks both nonempty spans through TurretStoragePrivate,
  * including ActorImmediatePrivate and ActorGenericPrivate. The Session
  * selector below compares pointers only. Keep the zero-length checks and
  * do not carry the proof into MapSessionBeginCommand. */
 if(!input||!current||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||
    (!cap&&ActorImmediatePrivate(error,cap)))return 0;
 /* The command has its own one-shot borrow. Reacquire the live Actor
  * and resources around current() before any ordinary map dispatch.
  * The existing mutation and frame checks still apply independently. */
 if(MapSessionValidationCaller(current)){
  if(cod1GenericOperation.busy||!cod1GenericMapOwner.program||input->now_ms!=level.time||
     (!cap&&ActorGenericPrivate(error,cap))||
     !MapSessionBeginCommand(input,current,ctx))return 0;
  if(!ActorMapReceiverValidate(&input->entity,input->runtime_identity,input->now_ms,current,ctx,input,&scope)){
   if(error&&cap&&!error[0])snprintf(error,cap,"animation command receiver tick=%d",level.time);
   return 0;
  }
  mapCommand=&scope;
  if(cod1ControllerAnimation.busy&&(input->method==GSC_ACTOR_ANIMATION_SET||
     input->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART)){
    /* A gaze update weights the four directional leaves and their
     * neutral sibling. Timed expressions below it keep their own clock. */
    return ActorMapFacialPose(input)&&ActorMapBlendCommand(mapCommand,1,NULL);
  }
  if(input->method==GSC_ACTOR_ANIMATION_SET_TURRET)return ActorMapSelectTurret(mapCommand);
  if(input->method==GSC_ACTOR_INTERRUPT_POINT&&cod1Actors[scope.lease.actorIndex].combat.active)
   return ActorMapCombatInterrupt(mapCommand);
  if(input->method==GSC_ACTOR_ANIMATION_ANIM_MODE||
     (input->method==GSC_ACTOR_ANIMATION_ORIENT_MODE&&cod1ActorReserve.record&&
      !cod1Actors[scope.lease.actorIndex].alive&&cod1Actors[scope.lease.actorIndex].scriptedController.currentSource==GSC_MAP_DEATH)||
     (input->method==GSC_ACTOR_ANIMATION_AIM_NODES&&cod1Actors[scope.lease.actorIndex].mapPath.frame)){
   ok=cod1Actors[scope.lease.actorIndex].mapPath.frame&&ActorMapPathFieldsAtClock(mapCommand);
   if(!ok&&error&&cap&&!error[0])snprintf(error,cap,"path fields tick=%d tree=%d",
      scope.now,cod1GenericActors[scope.lease.actorIndex].tick);
   return ok;
  }
  if(ActorFaceCommandCanStage(cod1GenericActors+scope.lease.actorIndex,input))return ActorMapFaceCommand(mapCommand);
  if(ActorMapInitFaceRestart(mapCommand)){
   C1MapLookBlend init={0};
   return ActorMapBlendCommand(mapCommand,1,&init);
  }
  const uint64_t sideTask=ActorMapPathSideTask(mapCommand);
  if(sideTask||ActorMapUnroutedLook(mapCommand)){
   C1MapLookBlend look={0};
   look.sideTask=sideTask;
   return ActorMapBlendCommand(mapCommand,input->method==GSC_ACTOR_ANIMATION_SET,&look);
  }
  if(ActorMapFacialPose(input))return ActorMapBlendCommand(mapCommand,1,NULL);
  if(cod1Actors[scope.lease.actorIndex].mapPath.frame&&
     (input->method==GSC_ACTOR_ANIMATION_SET||input->method==GSC_ACTOR_ANIMATION_KNOB||
      input->method==GSC_ACTOR_ANIMATION_KNOB_RESTART||input->method==GSC_ACTOR_ANIMATION_CLEAR||
      input->method==GSC_ACTOR_ANIMATION_KNOB_ALL||
      input->method==GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART||input->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART||
      input->method==GSC_ACTOR_ANIMATION_FLAGGED_SET||input->method==GSC_ACTOR_ANIMATION_FLAGGED_SET_RESTART||
      input->method==GSC_ACTOR_ANIMATION_FLAGGED_KNOB||input->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL||
      input->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART))
   return ActorMapBlendCommand(mapCommand,0,NULL);
  if(input->method==GSC_ACTOR_ANIMATION_SET||input->method==GSC_ACTOR_ANIMATION_KNOB_RESTART||
     input->method==GSC_ACTOR_ANIMATION_KNOB)return ActorMapInitialSet(mapCommand);
 }
 if(input->method==GSC_ACTOR_ANIMATION_ANIM_MODE)return ActorAnimationMotionInvoke(input,error,cap,current,ctx);
 q=*input;
 if(q.method==GSC_ACTOR_ANIMATION_PRONE_NODES||q.method==GSC_ACTOR_ANIMATION_ENTER_PRONE||q.method==GSC_ACTOR_ANIMATION_EXIT_PRONE||q.method==GSC_ACTOR_ANIMATION_UPDATE_PRONE)return ActorProneInvokeSelected(input,error,cap,current,ctx,mapCommand);
 if(q.method==GSC_ACTOR_ANIMATION_ORIENT_MODE||q.method==GSC_ACTOR_ANIMATION_ORIENT_ERROR_PREFIX){kind=8;}
 else if(q.method==GSC_ACTOR_ANIMATION_EXIT_PRONE&&cod1ControllerAnimation.busy){
  static const GscAnimationLengthRequest empty[6]={{0}};static const char emptyNotify[64]={0};
  if(q.scalar_bits[1]||q.scalar_bits[2]||memcmp(q.animation,empty,sizeof(empty))||memcmp(q.notify,emptyNotify,sizeof(emptyNotify)))return 0;
  kind=6;
 }else if(q.method!=GSC_ACTOR_ANIMATION_AIM_NODES)return ActorImmediateInvokeCore(unused,input,error,cap,current,ctx,0,mapCommand);
 owned=ActorControllerGenericSourceEnter(&input->entity,q.runtime_identity,q.catalog_identity,q.now_ms,input,sizeof(*input),current,ctx,&q,kind);
 if(owned<0)return 0;
 ok=ActorImmediateInvokeCore(unused,input,error,cap,owned?ActorControllerGenericSourceCurrent:current,owned?ActorControllerGenericSourceContext():ctx,owned,mapCommand);
 return ActorControllerGenericSourceFinish(owned,ok);
}
/* Native-time source provider: the Session owns time conversion and the
 * exact GAME_ENTRY pointer. Never pass a source grant through a clock copy. */
/* Source method12 has a separate typed once-only owner. The ordinary
 * R243CommandSessionTake frontdoor remains unchanged and cannot use this.
 * Only the already supplied generic run/aim/face resource domain is admitted. */
static int ActorSourceFlaggedAllInvoke(const GscActorAnimationRequest*input,char*error,size_t cap,int(*current)(void*),void*ctx){
 GscActorAnimationRequest q;int owned,ok;unsigned n;
 if(!input||!current||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||ActorGenericPrivate(input,sizeof(*input))||ActorGenericPrivate(error,cap))return 0;
 q=*input;n=q.animation[0].ordinal;
 if(q.method!=GSC_ACTOR_ANIMATION_FLAGGED_ALL||q.precision_bits!=53||q.rounding||
    !(ActorLocomotionTarget(n)||ActorAimTarget(n)||ActorAimFaceLeaf(n)))return 0;
 owned=ActorControllerGenericSourceEnter(&input->entity,q.runtime_identity,q.catalog_identity,q.now_ms,input,sizeof(*input),current,ctx,&q,5);
 if(owned!=1)return 0;
 ok=ActorGenericTransactionCore(&input->entity,q.runtime_identity,q.catalog_identity,q.now_ms,input,sizeof(*input),error,cap,
    ActorControllerGenericSourceCurrent,ActorControllerGenericSourceContext(),ActorGenericMutate,&q,1);
 return ActorControllerGenericSourceFinish(owned,ok);
}
static int ActorSourceAnimationInvoke(void*u,const GscActorAnimationRequest*q,char*error,size_t cap,int(*current)(void*),void*ctx){
 if(!q||!cod1ControllerAnimation.busy)return 0;
 if(q->method==GSC_ACTOR_ANIMATION_PRONE_NODES||q->method==GSC_ACTOR_ANIMATION_ENTER_PRONE||q->method==GSC_ACTOR_ANIMATION_EXIT_PRONE||q->method==GSC_ACTOR_ANIMATION_UPDATE_PRONE)return ActorProneInvoke(q,error,cap,current,ctx);
 if(q->method==GSC_ACTOR_ANIMATION_ORIENT_MODE||q->method==GSC_ACTOR_ANIMATION_ORIENT_ERROR_PREFIX||q->method==GSC_ACTOR_ANIMATION_AIM_NODES||q->method==GSC_ACTOR_ANIMATION_EXIT_PRONE)return ActorImmediateInvoke(u,q,error,cap,current,ctx);
 if(q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL)return ActorSourceFlaggedAllInvoke(q,error,cap,current,ctx);
 return ActorScriptedInvoke(u,q,error,cap,current,ctx);
}
const GscActorAnimationHost *G_Cod1ActorSourceAnimationHost(void){
 static const GscActorAnimationHost h={NULL,ActorGenericValidate,ActorSourceAnimationInvoke};return &h;
}
const GscActorAnimationHost *G_Cod1ActorComposedAnimationHost(void){cod1ActorImmediateFacade.user=NULL;cod1ActorImmediateFacade.validate=ActorGenericValidate;cod1ActorImmediateFacade.invoke=ActorImmediateInvoke;return &cod1ActorImmediateFacade;}
#include "g_cod1_actor_animation_motion.inc"

#include "g_cod1_actor_orientation.inc"
