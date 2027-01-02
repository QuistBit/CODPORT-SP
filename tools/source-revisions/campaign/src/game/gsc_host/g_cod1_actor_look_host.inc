static int ActorProneFrame(const GscEntityRef*,int,int(*)(void*),void*);
static int ActorOrientationFrame(const GscEntityRef*,int,int(*)(void*),void*);
/* Included after the concrete generic graph transaction owner and current-tag
 * service. No successful generic visibility/perception replacement is supplied. */
#include "../g_cod1_actor_look.h"
#include "g_cod1_actor_bullet.h"
#include "../g_cod1_turret_actor_tags.h"
#include "../g_cod1_actor_unmounted_tags.h"
/* Native registered geteye: sentient732F0 -> Actor4FAA0 queries BIP01 HEAD
 * once per GAME time and retains world XYZ in Actor+1A8. This allocation-
 * owned cache is distinct from the revision-keyed model-space DObj cache. */
typedef struct {cod1ActorLease_t lease;int valid,tick,direction;float origin[3],forward[3];} C1ActorEyeCache;
static int ActorEyeHeading(const float[16],float[3]);
static void ActorSightCancel(void);
static C1ActorEyeCache cod1ActorEyes[COD1_ACTOR_CAPACITY];
typedef struct {uint64_t epoch,lease;int tick,valid;float origin[3],forward[3];} C1AMuzzle;
static C1AMuzzle cod1ActorMuzzles[COD1_ACTOR_CAPACITY];
static GscActorLookHost cod1ActorLookFacade;
static GscSpatialNativeHost cod1ActorEyeFacade;
/* The one GAME tag sample is shared between origin and angles. A new
 * allocation or resource must never observe its predecessor's sample. */
typedef struct {
    cod1ActorBankOwner_t bank;
    GscEntityRef owner;
    GscTreeModel model;
    int tick;
    unsigned index;
    char tag[sizeof(((GscActorLookRequest*)0)->tag)];
    float world[16];
} C1ScriptTagCache;
static C1ScriptTagCache scriptTagCache;
static int ActorLookPrivate(const void*p,size_t n){return ActorOverlap(p,n,&scriptTagCache,sizeof(scriptTagCache))||ActorOverlap(p,n,cod1ActorLookOperation.readStage,cod1ActorLookOperation.readBytes)||ActorOverlap(p,n,cod1ActorEyes,sizeof(cod1ActorEyes))||ActorOverlap(p,n,cod1ActorMuzzles,sizeof(cod1ActorMuzzles))||ActorOverlap(p,n,&cod1ActorLookOperation,sizeof(cod1ActorLookOperation))||ActorOverlap(p,n,cod1ActorLookClocks,sizeof(cod1ActorLookClocks))||ActorOverlap(p,n,&cod1ActorLookFacade,sizeof(cod1ActorLookFacade))||ActorOverlap(p,n,&cod1ActorEyeFacade,sizeof(cod1ActorEyeFacade))||ActorOverlap(p,n,cod1ActorLookOperation.stage,cod1ActorLookOperation.bytes);}
static void ActorLookReset(void){ActorSightCancel();memset(&scriptTagCache,0,sizeof(scriptTagCache));if(cod1ActorLookOperation.busy)cod1ActorLookOperation.cancelled=1;if(cod1ActorLookOperation.serial!=UINT64_MAX)cod1ActorLookOperation.serial++;memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));memset(cod1ActorLookClocks,0,sizeof(cod1ActorLookClocks));memset(cod1ActorMuzzles,0,sizeof(cod1ActorMuzzles));}
/* The map owns a separate sparse graph. An eye query may observe only
 * a committed pose, including one stopped at a scheduler boundary.
 * It must never import the Training banks or drive time. */
typedef struct C1MapEyeRead {
 uint64_t frame,tree,record,identity,bank,initTask,initRevision;
 int gameFrame,tick,partial;
 const void *initInstance;
 uint64_t initGeneration,initSession,shotSelection,shotRevision;
} C1MapEyeRead;
enum { C1_EYE_NATIVE=1, C1_EYE_NOTE_LOOK, C1_EYE_NOTE_SHOT, C1_EYE_NOTE_ORIGIN, C1_EYE_NOTE_TAG, C1_EYE_NOTE_SCRIPT_ORIGIN,
       C1_EYE_NOTE_SCRIPT_TARGET, C1_EYE_NOTE_SCRIPT_STOP };
/* The first trigger wave of the next frame can address INIT before the
 * Actor clock runs. Preserve both times and the actual owner across calls.
 * Pose queries still acquire their own physical read before sampling. */
static int ActorMapInitLookPrevious(const cod1ActorLease_t*l,const C1FaceFrame*f,int now,
 int allowed,C1MapEyeRead*out){
 cod1ActorReadPhase_t p={0};
 const C1ActorLookClock*clock=cod1ActorLookClocks+l->actorIndex;
 if(!allowed||clock->lease!=l->serial||clock->epoch!=l->entity.epoch||
    clock->tick!=f->tick||f->tick!=level.previousTime||f->tick<0||(int64_t)now-f->tick!=50||
    level.framenum<=0||f->gameFrame!=level.framenum-1||
    !G_Cod1GscActorReadPhase(&p)||!G_Cod1GscMapTriggerPhase(&p)||!p.instance||!p.generation||
    p.epoch!=l->entity.epoch||p.session!=cod1GenericMapOwner.id||
    p.now!=now||p.previousTime!=f->tick||p.gameFrame!=level.framenum)return 0;
 out->initInstance=p.instance;out->initGeneration=p.generation;out->initSession=p.session;
 return 1;
}
/* INIT publishes a committed graph before the first STEP owns a frame.
 * The caller still has to pin the clock, pose and current read phase. */
static int ActorMapPoseCommitted(const cod1ActorLease_t*l,const C1FaceFrame*f){
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 if(f->open||f->poisoned||f->count||f->nextNote)return 0;
 if(f->frame)return f->done;
 return !f->done&&!f->suppressed&&
    a->alive&&!a->initialized&&a->nativeDataInitialized&&a->dataInitialized&&
    m->initialized&&m->entered&&!m->invalid&&m->actorSerial==l->serial&&
    m->initTask&&m->revision&&!m->currentSource&&!m->selectionSerial&&m->entered_ms==f->tick&&
    m->runtime==f->runtime&&m->catalog==f->catalog;
}
static int ActorMapEyeReadScoped(const cod1ActorLease_t*l,int now,C1MapEyeRead*out,int verify,
 int allowed,const cod1ActorScriptedController_t*shot){
 unsigned i;
 C1MapEyeRead p={0};
 const C1FaceFrame*f;
 if(!l||!out||(i=l->actorIndex)>=COD1_ACTOR_CAPACITY||now!=level.time||
    !ActorMapOutsideClock()||cod1GenericOperation.busy||cod1MapReview||cod1DisplacedReview||
    !ActorMapFaceBound(i)||memcmp(l,&cod1GenericActors[i].lease,sizeof(*l))||
    cod1LocoResources.busy||cod1LocoResources.epoch!=l->entity.epoch||
    cod1LocoResources.revision==UINT64_MAX||cod1LocoStage)return 0;
 f=cod1FaceFrames+i;
 p.partial=!f->done&&f->open;
 if(f->poisoned||f->count||f->nextNote||f->tick>now)return 0;
 if(shot){
  /* An attached target can be in a manually stepped death animation.
   * Keep this receipt distinct from a closed pose and a scheduler wake. */
  if(f->suppressed!=1||f->open||f->done||!f->frame||f->tick!=now||f->gameFrame!=level.framenum||
     shot!=&cod1Actors[i].scriptedController||!shot->selectionSerial||!shot->revision)return 0;
  p.shotSelection=shot->selectionSerial;p.shotRevision=shot->revision;
 }else if(!f->frame){
  /* ActorControllerInitClock publishes a tree in the INIT invocation.
   * ActorMapClock advances it only on the next GAME frame. A synchronous
   * read here must keep the actual INIT owner and its committed revision. */
  const cod1ActorRecord_t*a=cod1Actors+i;
  const cod1ActorScriptedController_t*m=&a->scriptedController;
  if(!ActorMapPoseCommitted(l,f)||
     (f->tick==now?f->gameFrame!=level.framenum:!ActorMapInitLookPrevious(l,f,now,allowed,&p)))return 0;
  p.initTask=m->initTask;p.initRevision=m->revision;
 }else if((p.partial?(f->tick!=now||(allowed<=C1_EYE_NATIVE&&!G_Cod1GscMapPathPartial(l,f->identity,f->frame))):(!f->done||f->open))||
          (f->tick==now?f->gameFrame!=level.framenum:
           f->gameFrame==INT_MAX||f->gameFrame+1!=level.framenum))return 0;
 if(p.partial&&allowed>C1_EYE_NATIVE)p.partial=allowed; /* keep controller and native wakes distinct */
 p.frame=f->frame;p.tree=cod1ActorXAnim[i].tree.revision;p.identity=f->identity;
 p.record=cod1GenericActors[i].revision;p.bank=cod1LocoResources.revision;
 p.tick=f->tick;p.gameFrame=f->gameFrame;
 if(verify)return p.initTask==out->initTask&&p.initRevision==out->initRevision&&
  p.initInstance==out->initInstance&&p.initGeneration==out->initGeneration&&p.initSession==out->initSession&&
  p.shotSelection==out->shotSelection&&p.shotRevision==out->shotRevision&&
  p.partial==out->partial&&p.frame==out->frame&&p.tree==out->tree&&p.identity==out->identity&&
   p.record==out->record&&p.bank==out->bank&&p.tick==out->tick&&p.gameFrame==out->gameFrame;
 *out=p;return 1;
}
typedef struct {GscEntityRef entity;cod1ActorLease_t lease;uint64_t epoch,serial;int now,sourceOwned,mapEye;C1MapEyeRead eye;const void*source;size_t bytes;const void*copy;int(*current)(void*);void*ctx;const C1ActorPoseRead*poseRead;C1ActorMapCommand*mapCommand,*aimCommand;
 cod1ActorBankOwner_t lookBank;uint64_t lookPeer;
} C1ALCall;
static int ActorMapEyeRead(const cod1ActorLease_t*l,int now,C1MapEyeRead*out,int verify){
 return ActorMapEyeReadScoped(l,now,out,verify,0,NULL);
}
static int ActorLookCommandRead(C1ALCall*c,int verify);
static int ActorMapLookFrameCurrent(void*);
extern int MapSessionLookCaller(int(*)(void*));
static int ActorDeathTagRead(const C1ALCall*c){
 const GscActorLookRequest*q;
 if(c->mapCommand||!MapSessionLookCaller(c->current))return 0;
 /* The validation half has only an entity. ActorMapTagRead checks
  * the exact method and the Session's borrowed tag view on both sides. */
 if(c->bytes==sizeof(GscEntityRef))return 1;
 if(c->bytes!=sizeof(*q)||!(q=c->copy)||!ActorRefEqual(&q->entity,&c->entity))return 0;
 return q->method==GSC_ACTOR_LOOK_TAG_ORIGIN||q->method==GSC_ACTOR_LOOK_TAG_ANGLES;
}
extern int MapSessionPendingLookReceiver(const GscEntityRef*,const GscActorLookRequest*,int,int(*)(void*),void*);
/* An outgoing combat MAIN can resume fire or receive its melee note
 * between SET 6 and killanimscript. Melee needs the exact VM and Session
 * request for both matrices. The ordinary trace and damage path still
 * owns the action and its same-tick suppression. */
static int ActorMapPendingMuzzle(const C1ALCall*c,cod1ActorLease_t*l){
 const GscActorLookRequest*q;
 if(c->mapEye!=2||c->mapCommand||c->bytes!=sizeof(*q)||!(q=c->copy)||
    q->now_ms!=c->now||!ActorRefEqual(&q->entity,&c->entity))return 0;
 if(q->method==GSC_ACTOR_LOOK_MELEE){
  const GscActorLookRequest*input=c->source;
  if(!input||memcmp(input,q,sizeof(*input))||
     MapSessionPendingLookReceiver(&input->entity,input,c->now,c->current,c->ctx)!=GSC_ACTOR_LOOK_MELEE)return 0;
 }else if(q->method!=GSC_ACTOR_LOOK_CAN_SHOOT&&q->method!=GSC_ACTOR_LOOK_SHOOT)return 0;
 return ActorMapPendingTagLease(&c->entity,l);
}
extern int MapSessionEyeReceiver(const GscSpatialNativeRequest*,int,int(*)(void*),void*);
extern int MapSessionOwnEyeReceiver(const GscSpatialNativeRequest*,int,uint64_t,int(*)(void*),void*);
/* The outgoing combat task may query its own muzzle offset. An
 * opponent also remains visible while its selected death is attached
 * (action 400). Carry the narrower head-only mode to the prior pose
 * reader. No script eye query can borrow a detached body or a blast. */
static int ActorBlastEyeCurrent(void*);
static int TurretTurnEyeReceiver(const GscSpatialNativeRequest*,int,int(*)(void*),void*,cod1ActorLease_t*);
static int TurretUseEyeReceiver(const GscSpatialNativeRequest*,int,int(*)(void*),void*,cod1ActorLease_t*);
static int ActorMapPendingEye(const GscSpatialNativeRequest*q,int now,int(*current)(void*),
 void*ctx,cod1ActorLease_t*l){
 if(!q||q->kind!=GSC_SPATIAL_GET_EYE||q->now_ms!=now||
    q->other.epoch||q->other.slot||q->other.generation)return 0;
 if(current==ActorBlastEyeCurrent){
  /* A second blast may run before this frame's fall animation.
   * Only a still attached death MAIN owns its preceding HEAD pose. */
  if(ActorMapPendingTagLease(&q->receiver,l)||ActorMapDeathPoseLease(&q->receiver,l))return 1;
  return ActorMapDeathSightLease(&q->receiver,l)?C1_POSE_DEATH_SIGHT:0;
 }
 if(TurretTurnEyeReceiver(q,now,current,ctx,l)||TurretUseEyeReceiver(q,now,current,ctx,l))
  return C1_POSE_DEATH_SIGHT;
 if(!MapSessionEyeReceiver(q,now,current,ctx))return 0;
 if(ActorMapPendingTagLease(&q->receiver,l))return 1;
 if(ActorMapDeathSightLease(&q->receiver,l))return C1_POSE_DEATH_SIGHT;
 return ActorMapDeathSelfLease(&q->receiver,l)&&MapSessionOwnEyeReceiver(q,now,l->serial,current,ctx)?
    C1_POSE_DEATH_SELF:0;
}
static int ActorMapPendingEyeRead(const C1ALCall*c,cod1ActorLease_t*l){
 const GscSpatialNativeRequest*q;
 if(c->mapEye!=1||c->mapCommand||c->bytes!=sizeof(*q)||!(q=c->source)||
    !c->copy||memcmp(q,c->copy,sizeof(*q))||!ActorRefEqual(&q->receiver,&c->entity))return 0;
 return ActorMapPendingEye(q,c->now,c->current,c->ctx,l);
}
/* ActorMapTagRead takes the paired VM and Session view before preparing
 * the pose. Use the same committed muzzle as the subsequent CanShoot. */
static int ActorMapPendingQuery(const C1ALCall*c,cod1ActorLease_t*l){
 const GscActorLookRequest*q;
 if(c->mapEye==1)return ActorMapPendingEyeRead(c,l);
 if(ActorMapPendingMuzzle(c,l))return 1;
 return c->mapEye==2&&c->bytes==sizeof(*q)&&(q=c->copy)!=NULL&&c->source&&
    q->method==GSC_ACTOR_LOOK_TAG_ORIGIN&&q->now_ms==c->now&&
    !memcmp(q->tag,"tag_flash",sizeof("tag_flash"))&&!memcmp(c->source,q,sizeof(*q))&&
    ActorDeathTagRead(c)&&ActorMapPendingTagLease(&c->entity,l);
}
static int ActorMapDeathLookLease(const GscEntityRef*,cod1ActorLease_t*);
/* Validation has only the receiver. The VM identifies the precise
 * operation in both phases. Only stopLookAt can edit the 64-byte Look
 * state after death selection. It cannot sample a muzzle or edit nodes. */
static int ActorMapPendingLook(const C1ALCall*c,cod1ActorLease_t*l){
 const GscActorLookRequest*q=NULL;
 const GscEntityRef*ref;
 int method;
 if(c->mapCommand||!c->source)return 0;
 if(c->bytes==sizeof(GscEntityRef)){
  if(c->mapEye)return 0;
  ref=c->source;
 }else{
  if(c->bytes!=sizeof(*q)||!(q=c->source)||q->now_ms!=c->now||
     !c->copy||memcmp(q,c->copy,sizeof(*q))||
     (c->mapEye==2?q->method!=GSC_ACTOR_LOOK_STOP:c->mapEye||q->method!=GSC_ACTOR_LOOK_MAY_MOVE))return 0;
  ref=&q->entity;
 }
 if(!ActorRefEqual(ref,&c->entity))return 0;
 method=MapSessionPendingLookReceiver(ref,q,c->now,c->current,c->ctx);
 if(!method||(q&&method!=q->method))return 0;
 if(method==GSC_ACTOR_LOOK_STOP)return ActorMapDeathLookLease(&c->entity,l);
 return ActorMapPendingTagLease(&c->entity,l);
}
static int ActorFireEyeCurrent(void*ctx);
/* Only the current opponent's head. Sight, fire and side-probe reads
 * share a target lifetime, never the right to animate or move it. */
static int ActorMapOpponentLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 return ActorGoalLease(ref,l)||ActorMapDeathSightLease(ref,l);
}
/* A running burst can keep its opponent between SET 6 and the
 * Sentient detach. The shooter can only read the opponent's head.
 * A suppressed clock grants no general playback or tag authority. */
static int ActorMapShotTargetRead(const cod1ActorLease_t*l,int now,C1MapEyeRead*out,int verify){
 cod1ActorLease_t current;
 const cod1ActorRecord_t*a;
 if(!l||l->actorIndex>=COD1_ACTOR_CAPACITY)return 0;
 if(!cod1FaceFrames[l->actorIndex].suppressed)return ActorMapEyeRead(l,now,out,verify);
 a=cod1Actors+l->actorIndex;
 return ActorMapDeathSightLease(&l->entity,&current)&&!memcmp(l,&current,sizeof(*l))&&
    ActorMapSuppressedDeath(a,cod1FaceFrames+l->actorIndex)&&
    ActorMapEyeReadScoped(l,now,out,verify,0,&a->scriptedController);
}
static int ActorMapShotTargetCurrent(C1ALCall*c){
 const GscActorLookRequest*q;
 return !c->mapCommand&&!c->poseRead&&c->mapEye==2&&c->current==ActorFireEyeCurrent&&
    c->bytes==sizeof(*q)&&(q=c->copy)!=NULL&&q->now_ms==c->now&&
    (q->method==GSC_ACTOR_LOOK_SHOOT||q->method==GSC_ACTOR_LOOK_MELEE)&&!q->tag[0]&&
    ActorMapShotTargetRead(&c->lease,c->now,&c->eye,1);
}
static int ActorMapOpponentPrior(C1ALCall*c,C1ActorPoseRead*read){
 cod1ActorLease_t l;
 int live;
 if(c->eye.tick==c->now)return 1;
 if(c->eye.tick>c->now||c->poseRead)return 0;
 live=ActorGoalLease(&c->entity,&l);
 if((!live&&!ActorMapDeathSightLease(&c->entity,&l))||memcmp(&l,&c->lease,sizeof(l))||
    !(live?ActorPoseReadBegin(&c->entity,c->now,read):
       ActorPoseReadBeginMode(&c->entity,c->now,read,C1_POSE_DEATH_SIGHT)))return 0;
 c->poseRead=read;return 1;
}
extern int MapSessionActiveAim(const GscActorLookRequest*,int,int(*)(void*),void*);
static int ActorMapPendingAimRead(const C1ALCall*c,cod1ActorLease_t*l){
 const GscActorLookRequest*q;
 if(c->mapEye!=2||c->mapCommand||c->bytes!=sizeof(*q)||!(q=c->source)||!c->copy||
    q->method!=GSC_ACTOR_LOOK_AIM_AT_POS||q->now_ms!=c->now||
    memcmp(q,c->copy,sizeof(*q))||!ActorRefEqual(&q->entity,&c->entity)||
    !MapSessionActiveAim(q,c->now,c->current,c->ctx)||
    !ActorMapPendingTagLease(&c->entity,l))return 0;
 return ActorMapPendingAim(cod1Actors+l->actorIndex,NULL,q);
}
static int ActorLookAllocation(C1ALCall*c,cod1ActorLease_t*l){
 if(!c->mapCommand&&((c->mapEye==5&&c->current==ActorMapLookFrameCurrent&&c->bytes==sizeof(GscEntityRef))||
    (c->mapEye==2&&c->current==ActorFireEyeCurrent)))return ActorMapOpponentLease(&c->entity,l);
 if(c->mapCommand&&c->mapCommand->q&&c->mapCommand->q==c->source&&
    c->bytes==sizeof(GscActorAnimationRequest))
  return ActorMapAnimationLease(&c->entity,l,c->mapCommand->q,NULL)&&
    !memcmp(&c->mapCommand->lease,l,sizeof(*l));
 /* A live frame needs no death tag or second XAnim projection check. */
 if(ActorGoalLease(&c->entity,l)||ActorMapPendingMuzzle(c,l)||
    ActorMapPendingEyeRead(c,l)||ActorMapPendingLook(c,l)||ActorMapPendingAimRead(c,l))return 1;
 if(ActorDeathTagRead(c)&&ActorMapPendingTagLease(&c->entity,l))return 1;
 return ((c->current==ActorMapLookFrameCurrent&&!c->mapCommand&&c->bytes==sizeof(GscEntityRef))||
    ActorDeathTagRead(c))&&ActorMapDeathPoseLease(&c->entity,l);
}
static int ActorLookScope(C1ALCall*c){cod1ActorLease_t lease;
 return c&&cod1ActorLookOperation.busy&&!cod1ActorLookOperation.cancelled&&c->serial==cod1ActorLookOperation.serial&&c->epoch==cod1EntityEpoch&&cod1EntityReady&&!level.spawning&&!level.restarted&&level.time==c->now&&ActorMapAvailable()&&
  (c->mapCommand?(!c->poseRead&&c->bytes==sizeof(GscActorAnimationRequest)&&
   ActorMapCommandCurrent(c->mapCommand,c->source,&c->lease,c->current,c->ctx)):
   c->mapEye?ActorLookCommandRead(c,1):
   c->lookBank.program?(c->lookBank.id&&c->lookBank.epoch==c->entity.epoch&&
     c->lookPeer==cod1GenericMapPeer&&G_Cod1ActorPlacedMapDataCurrent(&c->lookBank,C1GA_COUNT-1)):
   !cod1GenericMapOwner.program&&TurretAnimationMapCurrent(cod1TurretAnimationReceipt))&&
  ActorGoalBuffers(c->source,c->bytes,NULL,0,NULL,0)&&!ActorLookPrivate(c->source,c->bytes)&&!memcmp(c->source,c->copy,c->bytes)&&ActorLookAllocation(c,&lease)&&!memcmp(&lease,&c->lease,sizeof(lease))&&(!c->poseRead||ActorPoseReadAllowed(cod1GenericActors+lease.actorIndex,c->now,c->poseRead));
}
static int ActorLookFence(void*context){C1ALCall*c=context;return ActorLookScope(c)&&c->current(c->ctx)==1&&ActorLookScope(c);}
/* The readonly unmounted sampler requires the real graph clock at this
 * actual GAME tick. A query can be the first clock consumer before Session's
 * frame hook; same-tick preparation never advances phases a second time. */
static int ActorLookPreparePose(C1ALCall*c){C1GARecord*r;
 if(!ActorLookFence(c))return 0;
 if(cod1Actors[c->lease.actorIndex].turretMount.mounted)return 1;
 r=cod1GenericActors+c->lease.actorIndex;
 if(!r->used||r->tick>c->now)return 0;
 if(r->tick<c->now&&!G_Cod1ActorGenericFrame(&c->entity,c->now,ActorLookFence,c))return 0;
 return ActorLookFence(c)&&r->used&&r->tick==c->now;
}
/* A synchronous native getter can read the previously committed selected
 * tree before its dedicated frame owner runs. Physical host time stays now;
 * only this stack receipt certifies the distinct tree time and live owner. */
static int ActorLookPrepareQuery(C1ALCall*c,C1ActorPoseRead*read){
 if(!c||!read||!ActorLookScope(c))return 0;
 if((!cod1Actors[c->lease.actorIndex].turretMount.mounted||c->mapEye)&&
    ActorFaceClockSelected(c->lease.actorIndex)&&cod1GenericActors[c->lease.actorIndex].tick<c->now){
  cod1ActorLookOperation.readStage=read;cod1ActorLookOperation.readBytes=sizeof(*read);
  if(!cod1Actors[c->lease.actorIndex].alive){
   cod1ActorLease_t owner;
   int mode=ActorMapPendingQuery(c,&owner);
   if(!mode||memcmp(&owner,&c->lease,sizeof(owner))||
      !ActorPoseReadBeginMode(&c->entity,c->now,read,mode))return 0;
  }else if(!ActorPoseReadBegin(&c->entity,c->now,read))return 0;
  c->poseRead=read;return 1;
 }
 return ActorLookPreparePose(c);
}
static int ActorLookTagWorld(C1ALCall*c,const char*name,float origin[3],float angles[3]){
 if(c->poseRead){
  /* These are Look's private result temporaries. Use the same real matrix
   * and native matrix-to-angles/range/FP kernel as the public World adapter,
   * then revalidate callbacks before publishing either temporary. */
  float matrix[16],a[3];
  if(!ActorFaceTagMatrixRead(&c->entity,name,c->now,matrix,ActorLookFence,c,c->poseRead)||!C1AT14_MatrixAngles(matrix,a)||!ActorLookFence(c))return 0;
  memcpy(origin,matrix+12,12);memcpy(angles,a,12);return 1;
 }
 if(ActorScriptedClockSelected(c->lease.actorIndex))return G_Cod1ActorFaceTagWorld(&c->entity,name,c->now,origin,angles,ActorLookFence,c);
 return cod1Actors[c->lease.actorIndex].turretMount.mounted?
  G_Cod1TurretActorTagWorld(&c->entity,name,c->now,origin,angles,ActorLookFence,c):
  G_Cod1ActorUnmountedTagWorld(&c->entity,name,c->now,origin,angles,ActorLookFence,c);
}
/* Native324A0 returns the common32360 world matrix translation at+30h.
 * Unlike GetTagAngles, origin does not require matrix-to-angles conversion. */
static int ActorLookTagMatrix(C1ALCall*c,const char*name,float matrix[16]){
 if(c->poseRead)return ActorFaceTagMatrixRead(&c->entity,name,c->now,matrix,ActorLookFence,c,c->poseRead);
 if(ActorScriptedClockSelected(c->lease.actorIndex))return G_Cod1ActorFaceTagMatrix(&c->entity,name,c->now,matrix,ActorLookFence,c);
 return cod1Actors[c->lease.actorIndex].turretMount.mounted?
  G_Cod1TurretActorTagMatrix(&c->entity,name,c->now,matrix,ActorLookFence,c):
  G_Cod1ActorUnmountedTagMatrix(&c->entity,name,c->now,matrix,ActorLookFence,c);
}
/* A server pose is independent of the client packet's leaf vocabulary.
 * Map validation and the actual getter must name the same owner, DObj
 * topology and animation revision. No script_model uses this branch. */
static int ActorMapLookFrameCurrent(void*ctx);
/* The face clock may already have advanced when another MAIN fires.
 * Only a prior pose has a C1ActorPoseRead. Both clocks must name the
 * same head query as the outer call. A retained self read has a
 * separate pose mode and cannot authorize a query by an opponent. */
static int ActorMapDeathHeadLease(C1FActorTagCall*c){
 C1ALCall*v;
 const GscActorLookRequest*q;
 int mode=C1_POSE_DEATH_SIGHT;
 if(c->current!=ActorLookFence||!(v=c->context)||v->mapCommand||c->borrowed!=&v->entity||
    c->now!=v->now||strcmp(c->copiedName,"BIP01 HEAD")||c->poseRead!=v->poseRead||
    (c->poseRead?v->eye.tick>=v->now:v->eye.tick!=v->now))return 0;
 if(v->mapEye==1){
  mode=ActorMapPendingEyeRead(v,&c->lease);
  if(mode!=C1_POSE_DEATH_SIGHT&&mode!=C1_POSE_DEATH_SELF)return 0;
 }else{
  if(v->mapEye==2){
   if(v->current!=ActorFireEyeCurrent||v->bytes!=sizeof(*q)||!(q=v->copy)||
      (q->method!=GSC_ACTOR_LOOK_SHOOT&&q->method!=GSC_ACTOR_LOOK_MELEE)||
      q->tag[0]||q->now_ms!=v->now)return 0;
  }else if(v->mapEye!=5||v->current!=ActorMapLookFrameCurrent||v->bytes!=sizeof(v->entity))return 0;
  if(!ActorMapDeathSightLease(c->borrowed,&c->lease))return 0;
 }
 return (!c->poseRead||c->poseRead->pendingMuzzle==mode)&&
    !memcmp(&c->lease,&v->lease,sizeof(c->lease))&&ActorLookScope(v);
}
static int ActorMapTagName(const C1ALCall*v,const char*name){
 const GscActorLookRequest*q;
 if(v->mapEye==5)return v->current==ActorMapLookFrameCurrent&&!strcmp(name,"BIP01 HEAD");
 if(v->mapEye==4)return v->current==ActorMapLookFrameCurrent&&!strcmp(name,"tag_flash");
 if(v->mapEye==3)return v->current==ActorMapLookFrameCurrent&&!strcmp(name,"TAG_EYE");
 if(v->mapEye==1)return !strcmp(name,"BIP01 HEAD");
 if(v->mapEye!=2||v->bytes!=sizeof(*q)||!(q=v->copy))return 0;
 if(q->method==GSC_ACTOR_LOOK_AIM_AT_POS)return v->aimCommand&&!strcmp(name,"TAG_EYE");
 if((q->method==GSC_ACTOR_LOOK_SHOOT||q->method==GSC_ACTOR_LOOK_MELEE)&&!strcmp(name,"BIP01 HEAD"))return 1;
 if(q->method==GSC_ACTOR_LOOK_CAN_SHOOT||q->method==GSC_ACTOR_LOOK_SHOOT||q->method==GSC_ACTOR_LOOK_MELEE)
  return !strcmp(name,"tag_flash");
 return (q->method==GSC_ACTOR_LOOK_TAG_ORIGIN||q->method==GSC_ACTOR_LOOK_TAG_ANGLES)&&
    memchr(q->tag,0,sizeof(q->tag))&&q->tag[0]&&!strcmp(name,q->tag);
}
static int ActorMapEyeTagMatches(const C1FActorTagCall*c,const C1ALCall*v){
 return c&&c->current==ActorLookFence&&v&&c->context==v&&v->mapEye&&
    c->scripted&&!c->jumper&&c->borrowed==&v->entity&&c->poseRead==v->poseRead&&
    c->now==v->now&&ActorMapTagName(v,c->copiedName)&&
    !memcmp(&c->lease,&v->lease,sizeof(v->lease))&&c->treeOwnerIdentity==v->eye.identity&&
    c->genericBefore.revision==v->eye.record;
}
static int ActorMapEyeTagOwned(const C1FActorTagCall*c,uint64_t*bind){
 C1ALCall*v=c?c->context:NULL;
 if(!ActorMapEyeTagMatches(c,v)||!ActorLookScope(v))return 0;
 if(bind){*bind=v->eye.bank;return 1;}
 return c->sourcePose==3&&c->sourceRevision==v->eye.bank;
}
static int ActorLookBeginScope(C1ALCall*c,const GscEntityRef*entity,int now,const void*source,size_t bytes,const void*copy,int(*current)(void*),void*ctx,C1ActorMapCommand*mapCommand,int eye){
 if(cod1ActorLookOperation.busy){cod1ActorLookOperation.cancelled=1;return 0;}
 if(!entity||!source||!bytes||!copy||!current||now!=level.time||cod1ActorLookOperation.serial==UINT64_MAX||!ActorGoalBuffers(source,bytes,NULL,0,NULL,0)||ActorLookPrivate(source,bytes))return 0;
 memset(c,0,sizeof(*c));c->mapCommand=mapCommand;c->entity=*entity;c->source=source;c->bytes=bytes;c->copy=copy;c->now=now;c->epoch=cod1EntityEpoch;c->current=current;c->ctx=ctx;
 if((eye==1||eye==2||eye==3||eye==5)&&cod1GenericMapOwner.program)c->mapEye=eye;
 /* The ordinary receiver validation and non-pose queries borrow the
  * placed map bank. Pin its owner across callbacks, including the optional
  * turret peer. A map with no turret has a valid zero peer. */
 if(!mapCommand&&!eye){c->lookBank=cod1GenericMapOwner;c->lookPeer=cod1GenericMapPeer;}
 if(!ActorLookAllocation(c,&c->lease))return 0;
 if(eye&&cod1GenericMapOwner.program){
  if(mapCommand||eye<1||eye>5||bytes!=(eye==1?sizeof(GscSpatialNativeRequest):
       eye==2?sizeof(GscActorLookRequest):sizeof(GscEntityRef))||
     !ActorLookCommandRead(c,0))return 0;
  c->mapEye=eye;
 }
 cod1ActorLookOperation.busy=1;cod1ActorLookOperation.cancelled=0;c->serial=++cod1ActorLookOperation.serial;if(!ActorLookFence(c)){cod1ActorLookOperation.busy=0;return 0;}return 1;
}
static int ActorLookBeginSelected(C1ALCall*c,const GscEntityRef*entity,int now,const void*source,size_t bytes,const void*copy,int(*current)(void*),void*ctx,C1ActorMapCommand*mapCommand){
 return ActorLookBeginScope(c,entity,now,source,bytes,copy,current,ctx,mapCommand,0);
}
static int ActorLookBegin(C1ALCall*c,const GscEntityRef*entity,int now,const void*source,size_t bytes,const void*copy,int(*current)(void*),void*ctx){
 return ActorLookBeginSelected(c,entity,now,source,bytes,copy,current,ctx,NULL);
}
extern int MapSessionLookReceiverMethod(const GscEntityRef*,uint64_t,int,int(*)(void*),void*);
extern int MapSessionTagReader(const GscEntityRef*,const GscActorLookRequest*,uint64_t,int,int(*)(void*),void*);
/* The raw eye reader remains unavailable on a preceding INIT. Only the
 * original Session can request an eye or the two halves of a tag read.
 * ActorMapTagRead checks the VM and DObj owner before exposing a matrix. */
static int ActorMapLookWake(const cod1ActorLease_t*,uint64_t,uint64_t,int,uint64_t);
static int ActorSessionLookRequest(const C1ALCall*c,const C1FaceFrame*f,int note){
 const GscActorLookRequest*q;
 if(c->mapCommand||c->aimCommand||!c->copy||!c->source||!c->current)return 0;
 if(c->mapEye==1){
  const GscSpatialNativeRequest*eye=c->source;
  return c->bytes==sizeof(*eye)&&!memcmp(eye,c->copy,sizeof(*eye))&&
     eye->kind==GSC_SPATIAL_GET_EYE&&eye->now_ms==c->now&&
     !eye->other.epoch&&!eye->other.slot&&!eye->other.generation&&
     ActorRefEqual(&eye->receiver,&c->lease.entity)&&
     MapSessionEyeReceiver(eye,c->now,c->current,c->ctx);
 }
 if(c->mapEye==3){
  if(c->poseRead||c->bytes!=sizeof(GscEntityRef)||!MapSessionLookCaller(c->current)||
     !ActorRefEqual(c->source,&c->lease.entity))return 0;
  return MapSessionTagReader(c->source,NULL,f->runtime,c->now,c->current,c->ctx);
 }
 if(c->mapEye!=2||c->bytes!=sizeof(*q))return 0;
 q=c->copy;
 if(!ActorRefEqual(&q->entity,&c->lease.entity)||q->now_ms!=c->now||
    q->runtime_identity!=f->runtime||q->catalog_identity!=f->catalog||
    q->precision_bits!=53||q->rounding)return 0;
 if(q->method==GSC_ACTOR_LOOK_TAG_ORIGIN||q->method==GSC_ACTOR_LOOK_TAG_ANGLES)
  return MapSessionLookCaller(c->current)&&q->tag[0]&&memchr(q->tag,0,sizeof(q->tag))&&
     MapSessionTagReader(&((const GscActorLookRequest*)c->source)->entity,c->source,
        f->runtime,c->now,c->current,c->ctx);
 return !c->poseRead&&((note&&q->method==GSC_ACTOR_LOOK_SHOOT)||q->method==GSC_ACTOR_LOOK_TARGET||
    q->method==GSC_ACTOR_LOOK_YAW_LIMITS||q->method==GSC_ACTOR_LOOK_STOP);
}
static int ActorLookCommandRead(C1ALCall*c,int verify){
 unsigned i=c->lease.actorIndex;
 int allowed=0;
 /* A burst can query the opponent's eyes again after firing. An
  * attached, manually stepped death tree has no ordinary pose row.
  * Use the same current head as Shoot, with the original GetEye
  * request and Session receiver checked again on every read. */
 if(c->mapEye==1&&i<COD1_ACTOR_CAPACITY&&cod1FaceFrames[i].suppressed)
  return !c->poseRead&&ActorRefEqual(&c->entity,&c->lease.entity)&&
     ActorSessionLookRequest(c,cod1FaceFrames+i,0)&&
     ActorMapShotTargetRead(&c->lease,c->now,&c->eye,verify);
 if(verify&&c->eye.shotSelection)return ActorMapShotTargetCurrent(c);
 if(i<COD1_ACTOR_CAPACITY&&!cod1FaceFrames[i].frame&&cod1FaceFrames[i].tick<c->now)
  allowed=ActorSessionLookRequest(c,cod1FaceFrames+i,0);
 if(i<COD1_ACTOR_CAPACITY&&cod1FaceFrames[i].frame&&cod1FaceFrames[i].open&&
    (!verify||c->serial)&&c->copy&&(c->mapEye==1||c->mapEye==3||
       (c->mapEye==2&&c->bytes==sizeof(GscActorLookRequest)))){
  const C1FaceFrame*f=cod1FaceFrames+i;
  const int method=c->mapEye==2?((const GscActorLookRequest*)c->copy)->method:0;
  const int shot=method==GSC_ACTOR_LOOK_SHOOT;
  if(ActorMapLookWake(&c->lease,f->identity,f->frame,shot,verify?c->serial:0)&&
     ActorSessionLookRequest(c,f,1))
   allowed=c->mapEye==1?C1_EYE_NOTE_ORIGIN:shot?C1_EYE_NOTE_SHOT:
       (c->mapEye==3||method==GSC_ACTOR_LOOK_TAG_ORIGIN||method==GSC_ACTOR_LOOK_TAG_ANGLES)?
       C1_EYE_NOTE_TAG:C1_EYE_NOTE_LOOK;
  /* A scripted animation note can resume a look task on the same
   * actor. Bind only its GetEye read to that open record. A combat
   * wake, tag request or state edit cannot refresh this sample. */
  else if(c->mapEye==1&&
     ActorMapLookWake(&c->lease,f->identity,f->frame,GSC_MAP_WAKE_SCRIPT_EYE,verify?c->serial:0)&&
     ActorSessionLookRequest(c,f,1))
   allowed=C1_EYE_NOTE_SCRIPT_ORIGIN;
  /* The resumed task can set the target, blend the static gaze clips
   * and stop looking in the same frame. Each state edit reacquires its
   * own receipt, separate from the GetEye read and clip commands. */
  else if((method==GSC_ACTOR_LOOK_TARGET||method==GSC_ACTOR_LOOK_STOP)&&
     ActorMapLookWake(&c->lease,f->identity,f->frame,GSC_MAP_WAKE_SCRIPT_TARGET,verify?c->serial:0)&&
     ActorSessionLookRequest(c,f,1))
   allowed=method==GSC_ACTOR_LOOK_TARGET?C1_EYE_NOTE_SCRIPT_TARGET:C1_EYE_NOTE_SCRIPT_STOP;
 }
 return ActorMapEyeReadScoped(&c->lease,c->now,&c->eye,verify,allowed,NULL);
}

extern int MapSessionBeginLook(const GscActorLookRequest*,int(*)(void*),void*);
#include "g_cod1_script_model_tags.inc"
static int ActorMapTagRead(const GscEntityRef*input,uint64_t runtime,int now,
 const GscActorLookRequest*q,GscActorLookReply*out,char*error,size_t cap,
 int(*current)(void*),void*ctx){
 C1ALCall c;
 C1ActorPoseRead read;
 GscEntityRef entity;
 GscActorLookRequest request={0};
 GscActorLookReply result={0};
 const cod1ActorRecord_t*a;
 const C1GARecord*g;
 float matrix[16],angles[3];
 uint64_t topology;
 int ok=0,stage=0;
 if(!input||!runtime||!current||!cod1GenericMapOwner.program||
    !ActorGenericMapMatches(&cod1GenericMapOwner)||!G_Cod1EntitySameAllocation(input)||
    !ActorGoalBuffers(input,sizeof(*input),out,out?sizeof(*out):0,error,cap)||
    ActorGenericPrivate(input,sizeof(*input))||ActorGenericPrivate(error,cap)||
    (q&&(!out||input!=&q->entity||q->runtime_identity!=runtime||!q->catalog_identity||q->now_ms!=now||
         q->precision_bits!=53||q->rounding||!memchr(q->tag,0,sizeof(q->tag))||!q->tag[0]||
         ActorGenericPrivate(q,sizeof(*q))||ActorGenericPrivate(out,sizeof(*out))||
         (q->method!=GSC_ACTOR_LOOK_TAG_ORIGIN&&q->method!=GSC_ACTOR_LOOK_TAG_ANGLES))))return 0;
 entity=*input;
 if(q)request=*q;
 if(!ActorLookBeginScope(&c,&entity,now,q?(const void*)q:input,q?sizeof(*q):sizeof(*input),
       q?(const void*)&request:&entity,current,ctx,NULL,q?2:3))goto rejected;
 stage=1;
 a=cod1Actors+c.lease.actorIndex;g=cod1GenericActors+c.lease.actorIndex;
 if(g->runtime!=runtime||(q&&g->catalog!=request.catalog_identity)||
    (a->turretMount.mounted&&!ActorMapMountedPhysical(&c.lease))||
    !a->dobj.present||a->dobj.busy||a->dobj.summary.skippedCount||
    !(topology=a->dobj.summary.topologySerial)||!c.eye.record||
    !G_Cod1MapTagView(&cod1GenericMapOwner,input,runtime,now,current,ctx,q,0,
       c.lease.serial,topology,c.eye.record)||!ActorLookFence(&c))goto done;
 if(q){
  stage=2;
  if(!ActorLookPrepareQuery(&c,&read))goto done;
  stage=3;
  if(!ActorLookTagMatrix(&c,request.tag,matrix)||!ActorLookFence(&c))goto done;
  if(request.method==GSC_ACTOR_LOOK_TAG_ORIGIN)memcpy(result.vector_bits,matrix+12,12);
  else{
   if(!C1AT14_MatrixAngles(matrix,angles))goto done;
   memcpy(result.vector_bits,angles,12);
  }
  result.kind=GSC_ACTOR_LOOK_RESULT_VECTOR;
 }
 stage=4;
 if(!ActorLookFence(&c)||a->dobj.summary.topologySerial!=topology||
    !G_Cod1MapTagView(&cod1GenericMapOwner,input,runtime,now,current,ctx,q,1,
       c.lease.serial,topology,c.eye.record)||!ActorLookFence(&c)||
    a->dobj.summary.topologySerial!=topology||
    !ActorGoalBuffers(input,sizeof(*input),out,out?sizeof(*out):0,error,cap))goto done;
 if(out)*out=result;
 ok=1;
done:
 cod1ActorLookOperation.readStage=NULL;cod1ActorLookOperation.readBytes=0;
 cod1ActorLookOperation.busy=0;
rejected:
 if(!ok&&error&&cap)snprintf(error,cap,"actor tag %s unavailable at stage %d",q?request.tag:"validation",stage);
 return ok;
}

static int ActorLookValidate(void*user,const GscEntityRef*input,uint64_t runtime,int32_t now,char*error,size_t cap,int(*current)(void*),void*ctx){C1ALCall c;GscEntityRef copy;int ok;(void)user;
 if(!input||!runtime||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||ActorLookPrivate(error,cap))return 0;copy=*input;
 if(MapSessionLookCaller(current)){
  int method;
  if(ActorLookPrivate(input,sizeof(*input)))return 0;
  method=MapSessionLookReceiverMethod(input,runtime,now,current,ctx);
  if(method==GSC_ACTOR_LOOK_TAG_ORIGIN||method==GSC_ACTOR_LOOK_TAG_ANGLES)
   return input->slot<MAX_GENTITIES&&cod1ActorByEntity[input->slot]?
    ActorMapTagRead(input,runtime,now,NULL,NULL,error,cap,current,ctx):
    ScriptTagReadMap(input,runtime,now,NULL,NULL,error,cap,current,ctx);
  return (method==GSC_ACTOR_LOOK_NODES||method==GSC_ACTOR_LOOK_AIM_AT_POS)&&current&&now==level.time&&cod1GenericMapOwner.program&&!cod1GenericOperation.busy&&
   !cod1ActorLookOperation.busy&&
   !ActorGenericPrivate(input,sizeof(*input))&&!ActorGenericPrivate(error,cap)&&
   ActorMapReceiverValidate(input,runtime,now,current,ctx,NULL,NULL)&&
   !memcmp(input,&copy,sizeof(copy))&&ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap);
 }
 if(!ActorLookBegin(&c,&copy,now,input,sizeof(*input),&copy,current,ctx))return 0;ok=ActorLookFence(&c)&&ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap);cod1ActorLookOperation.busy=0;return ok;
}
static int ActorLookBinding(const GscAnimationLengthRequest*a,uint64_t runtime,uint32_t*node){const GscAnimationCatalogEntry*e;
 if(!a||!memchr(a->tree,0,sizeof(a->tree))||strcmp(a->tree,"generic_human")||a->runtime_identity!=runtime||!a->ordinal||a->ordinal>=C1GA_COUNT)return 0;e=cod1GenericNames+a->ordinal;
 if(!memchr(a->name,0,sizeof(a->name))||strcmp(a->name,e->name)||a->flags!=e->flags)return 0;*node=a->ordinal;return 1;
}
typedef struct {GscActorLookRequest q;float eye[3],yaw;int frame;} C1ALMutation;
static int ActorLookApply(C1GARecord*r,void*user){C1ALMutation*m=user;c1al14State_t state;c1al14Result_t result;uint32_t nodes[3];float scalar[3],vector[3],weights[3];unsigned i;int ok=0;
 memcpy(&state,r->lookCells,64);memcpy(scalar,m->q.scalar_bits,12);memcpy(vector,m->q.vector_bits,12);
 if(m->frame){for(i=0;i<3;i++){if(state.nodes[i]>=C1GA_COUNT)return 0;weights[i]=r->nodes[state.nodes[i]].currentWeight;}ok=C1AL14_Step(&state,m->q.now_ms,m->eye,m->yaw,weights,&result);}
 else if(m->q.method==GSC_ACTOR_LOOK_NODES){
  static const char*const names[3]={"look_straight","look_left","look_right"};
  /* Original GetAnim(0,1,2) supplies typed bindings, not fixed role names.
   * Without a named owner the normal resource/clock checks qualify them.
   * Keep the existing named domain until general unflagged named writes
   * have their own ownership/notification contract. */
  int named=ActorGenericNamedActive(r);
  for(i=0;i<3;i++)if(!ActorLookBinding(m->q.animation+i,m->q.runtime_identity,nodes+i)||
     (named&&Q_stricmp(cod1GenericNames[nodes[i]].name,names[i])))return 0;
  ok=C1AL14_Nodes(&state,nodes,m->q.now_ms,&result);
 }else if(m->q.method==GSC_ACTOR_LOOK_TARGET){
  /* Original2006744B..20067460 requires configured Look nodes. The neutral
   * arithmetic helper does not own this Actor admission precondition. */
  if(!state.ready)return 0;
  ok=C1AL14_Target(&state,vector,scalar[0],&result);
 }
 else if(m->q.method==GSC_ACTOR_LOOK_YAW_LIMITS)ok=C1AL14_Limits(&state,scalar[0],scalar[1],scalar[2],m->q.now_ms,&result);
 else if(m->q.method==GSC_ACTOR_LOOK_STOP)ok=C1AL14_Stop(&state,scalar[0],&result);
 if(!ok)return 0;
 for(i=0;i<result.count;i++){c1al14Command_t*q=result.command+i;if(q->node>=C1GA_COUNT)return 0;
  if(q->kind==97){if(!C1AGT14_Clear(cod1GenericDefinitions,r->nodes,C1GA_COUNT,q->node,q->blend))return 0;}
  else if(q->kind==109){if(!C1AGT14_SetAnim(cod1GenericDefinitions,r->nodes,C1GA_COUNT,q->node,q->weight,q->blend,q->rate,0))return 0;}else return 0;
 }
 memcpy(r->lookCells,&result.state,64);return 1;
}

static int ActorLookStateOnlyProposal(int(*mutate)(C1GARecord*,void*),void*user){
 /* Native target/limits/stop edit only the actor's 64-byte Look state.
  * Stop clears active and may set speed (2005ED10..2005ED35); the later
  * dedicated Look step owns decay commands. Nodes/frame are not state-only. */
 const C1ALMutation*m=user;return mutate==ActorLookApply&&m&&!m->frame&&
  (m->q.method==GSC_ACTOR_LOOK_TARGET||m->q.method==GSC_ACTOR_LOOK_YAW_LIMITS||m->q.method==GSC_ACTOR_LOOK_STOP);
}
/* Original5EA40 emits two clears and one SetAnim, without a clock step.
 * It needs the command transaction's deep copy, never state-only borrowing. */
static int ActorLookNodeCommandProposal(int(*mutate)(C1GARecord*,void*),void*user){
 const C1ALMutation*m=user;return mutate==ActorLookApply&&m&&!m->frame&&m->q.method==GSC_ACTOR_LOOK_NODES;
}
static int ActorLookCommandPreservesNamed(const C1GARecord*before,const C1GARecord*after){
 unsigned i,p;
 if(!before||!after||!before->nodes||!after->nodes||!before->notify||!after->notify||!before->names||!after->names||
    before->notify->nameCount>C1GA_COUNT||memcmp(before->notify,after->notify,sizeof(*before->notify))||
    memcmp(before->names,after->names,(size_t)before->notify->nameCount*sizeof(*before->names)))return 0;
 for(i=0;i<C1GA_COUNT;i++)if(before->notify->flags[i].token){
  for(p=i;;p=cod1GenericDefinitions[p].parent){
   if(memcmp(before->nodes+p,after->nodes+p,sizeof(*before->nodes)))return 0;
   if(!p)break;
  }
 }
 return 1;
}
#include "g_cod1_actor_may_move.inc"
#include "g_cod1_actor_check_prone.inc"
#include "g_cod1_actor_canshoot.inc"
#include "g_cod1_actor_shoot.inc"
#include "g_cod1_actor_action.inc"
static int ActorFireAsset(C1ALCall*c,uint32_t revision,uint8_t*asset){
 C1ActorAction action={0};
 action.revision=revision;
 action.strings=cod1Actors[c->lease.actorIndex].scriptStrings;
 if(!ActorActionAsset(c,&action))return 0;
 *asset=action.asset;return 1;
}
#define C1_ACTOR_MAP_AIM 1
#include "g_cod1_actor_aim_at_pos.inc"
#undef C1_ACTOR_MAP_AIM
#include "g_cod1_actor_traverse_methods.inc"
/* Map state commands own only the 64 Look cells. Animation phases and
 * weights are updated once by the closed map pose pass. */
static int ActorMapLookCommand(C1ALCall*c,C1ALMutation*m,char*error,size_t cap){
 const unsigned i=c->lease.actorIndex;
 C1GARecord*r=cod1GenericActors+i,stage=*r;
 C1ActorLookClock clock=cod1ActorLookClocks[i];
 c1al14State_t state;
 if(c->mapEye!=2||c->poseRead||!ActorLookStateOnlyProposal(ActorLookApply,m)||
    !r->used||r->detachedMG||r->revision==UINT64_MAX||r->tick!=c->eye.tick||
    r->runtime!=m->q.runtime_identity||r->catalog!=m->q.catalog_identity||
    clock.epoch!=c->epoch||clock.lease!=c->lease.serial||clock.tick>c->now||
    !ActorLookFence(c)||memcmp(r,&stage,sizeof(stage)))goto fail;
 memcpy(&state,r->lookCells,sizeof(state));
 if(!state.ready||!C1AL14_StateValid(&state)||!ActorLookApply(&stage,m)||
    !ActorLookFence(c)||memcmp(&clock,cod1ActorLookClocks+i,sizeof(clock))||
    memcmp(r->lookCells,&state,sizeof(state))||r->revision!=stage.revision||
    !ActorMapFaceBound(i))goto fail;
 memcpy(r->lookCells,stage.lookCells,sizeof(stage.lookCells));
 ++r->revision;ActorMapFaceProject(i);c->eye.record=r->revision;
 if(g_debugMove.integer>1&&!cod1Actors[i].alive&&m->q.method==GSC_ACTOR_LOOK_STOP)
  G_Printf("[map look] owner=%u tick=%d stop on death selected=%llu clock=%llu partial=%d\n",
   c->entity.slot,c->now,cod1Actors[i].mapPath.frame,c->eye.frame,c->eye.partial);
 if(g_debugMove.integer>1&&!state.active&&m->q.method==GSC_ACTOR_LOOK_TARGET)
  G_Printf("[map look] owner=%u tick=%d acquired speed=%.4g\n",c->entity.slot,c->now,ActorFloatFromBits(m->q.scalar_bits[0]));
 return 1;
fail:
 if(error&&cap)snprintf(error,cap,"map Look command %d refused owner=%u at %d",m->q.method,c->entity.slot,c->now);
 return 0;
}
/* A cover MAIN can teleport to the node and immediately ask to fire.
 * The area walk checks registered bodies before filtering the shooter.
 * Publish the pending pose once, before sampling the shot or saving a
 * body snapshot. Do not advance the animation clock or waive ownership. */
static int ActorLookTracePose(C1ALCall*c,unsigned method){
 const cod1ActorRecord_t*a;
 if(!c||!ActorLeaseValid(&c->lease)||!ActorRefEqual(&c->entity,&c->lease.entity))return 0;
 a=cod1Actors+c->lease.actorIndex;
 if(!a->teleportLinkCount)return 1;
 if((method==GSC_ACTOR_LOOK_SHOOT||method==GSC_ACTOR_LOOK_MELEE)&&
    a->nativeData.actor.lastActionTime==c->now)return 1;
 if(!ActorLookFence(c)||!ActorTeleportPublish(&c->entity)||!ActorLookFence(c)||
    !a->spatial.linked||a->teleportLinkCount)return 0;
 if(g_debugMove.integer>1)G_Printf("[look link] owner=%u tick=%d method=%u count=%d\n",
    c->entity.slot,c->now,method,g_entities[c->entity.slot].r.linkcount);
 return 1;
}
static int ActorMapScriptSight(C1ALCall*,const cod1ActorLease_t*,int,float*,char*,size_t);
static int ActorLookInvokeCore(void*user,const GscActorLookRequest*input,GscActorLookReply*out,char*error,size_t cap,int(*current)(void*),void*ctx,int sourceOwned){
 C1ALCall c;C1ALMutation m;C1ActorPoseRead read;GscActorLookReply reply;cod1ActorNativeData_t native;gentity_t body;float origin[3],angles[3],matrix[16];int ok=0;(void)user;
 if(!input||!out||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)||ActorLookPrivate(out,sizeof(*out))||ActorLookPrivate(error,cap))return 0;
 memset(&m,0,sizeof(m));m.q=*input;memset(&reply,0,sizeof(reply));if(!m.q.runtime_identity||!m.q.catalog_identity||m.q.precision_bits!=53||m.q.rounding||m.q.method<1||m.q.method>GSC_ACTOR_LOOK_MELEE)return 0;
 if(!ActorLookBeginScope(&c,&m.q.entity,m.q.now_ms,input,sizeof(*input),&m.q,current,ctx,NULL,
      (m.q.method==GSC_ACTOR_LOOK_CAN_SHOOT||m.q.method==GSC_ACTOR_LOOK_SHOOT||m.q.method==GSC_ACTOR_LOOK_MELEE||
       ActorLookStateOnlyProposal(ActorLookApply,&m))?2:0))return 0;
 c.sourceOwned=sourceOwned;
 if((m.q.method==GSC_ACTOR_LOOK_CAN_SHOOT||m.q.method==GSC_ACTOR_LOOK_SHOOT||
     m.q.method==GSC_ACTOR_LOOK_MELEE||m.q.method==GSC_ACTOR_LOOK_CHECK_PRONE||
     m.q.method==GSC_ACTOR_LOOK_MAY_MOVE)&&
    !ActorLookTracePose(&c,m.q.method)){
  if(error&&cap)snprintf(error,cap,"actor trace lost its pending spatial link");
  goto done;
 }
 if(m.q.method==GSC_ACTOR_TRAVERSE_MODE||m.q.method==GSC_ACTOR_NEGOTIATION_END){
  ok=ActorTraverseMethod(&c,&m.q,&reply,error,cap);
 }else if(m.q.method==GSC_ACTOR_LOOK_CHECK_PRONE){
  ok=ActorCheckProne(&c,&m.q,&reply,error,cap);
 }else if(m.q.method==GSC_ACTOR_LOOK_MAY_MOVE){
  ok=ActorMayMoveToPoint(&c,&m.q,&reply,error,cap);
 }else if(m.q.method==GSC_ACTOR_LOOK_AIM_AT_POS){
  ok=ActorAimAtPos(&c,&m.q,&reply,error,cap);
 }else if(m.q.method==GSC_ACTOR_LOOK_SHOOT||m.q.method==GSC_ACTOR_LOOK_MELEE){
  if(c.mapEye&&m.q.method==GSC_ACTOR_LOOK_SHOOT&&
     cod1Actors[c.lease.actorIndex].nativeData.actor.lastActionTime!=c.now&&
     !ActorLookPrepareQuery(&c,&read))goto done;
  ok=ActorAction(&c,&m.q,&read,&reply,error,cap);
 }else if(c.mapEye&&ActorLookStateOnlyProposal(ActorLookApply,&m)){
  ok=ActorMapLookCommand(&c,&m,error,cap);
  if(ok)reply.kind=GSC_ACTOR_LOOK_RESULT_VOID;
 }else if(m.q.method==GSC_ACTOR_LOOK_CAN_SHOOT){
  if(c.mapEye&&!ActorLookPrepareQuery(&c,&read))goto done;
  ok=ActorCanShoot(&c,&m.q,&reply,error,cap);
 }else if(m.q.method==GSC_ACTOR_LOOK_TAG_ORIGIN){
  if(!memchr(m.q.tag,0,sizeof(m.q.tag))||!m.q.tag[0])goto done;
  native=cod1Actors[c.lease.actorIndex].nativeData;body=g_entities[c.entity.slot];
  if(!ActorLookPrepareQuery(&c,&read)||!ActorLookTagMatrix(&c,m.q.tag,matrix)||!ActorLookFence(&c)||
     memcmp(&body,g_entities+c.entity.slot,sizeof(body))||memcmp(&native,&cod1Actors[c.lease.actorIndex].nativeData,sizeof(native)))goto done;
  reply.kind=GSC_ACTOR_LOOK_RESULT_VECTOR;memcpy(reply.vector_bits,matrix+12,12);ok=1;
 }else if(m.q.method==GSC_ACTOR_LOOK_TAG_ANGLES){
  if(!memchr(m.q.tag,0,sizeof(m.q.tag))||!m.q.tag[0])goto done;native=cod1Actors[c.lease.actorIndex].nativeData;body=g_entities[c.entity.slot];
  if(!ActorLookPrepareQuery(&c,&read)||!ActorLookTagWorld(&c,m.q.tag,origin,angles)||!ActorLookFence(&c)||memcmp(&body,&g_entities[c.entity.slot],sizeof(body))||memcmp(&native,&cod1Actors[c.lease.actorIndex].nativeData,sizeof(native)))goto done;
  reply.kind=GSC_ACTOR_LOOK_RESULT_VECTOR;memcpy(reply.vector_bits,angles,12);ok=1;
 }else if(m.q.method==GSC_ACTOR_LOOK_CAN_SEE){
  /* Read the current observation after the final task/owner callback. */
  ok=1;
 }else{
  c1al14State_t prior;
  if(g_debugMove.integer && m.q.method==GSC_ACTOR_LOOK_TARGET)
   memcpy(&prior,cod1GenericActors[c.lease.actorIndex].lookCells,sizeof(prior));
  if(!ActorGenericTransaction(&m.q.entity,m.q.runtime_identity,m.q.catalog_identity,m.q.now_ms,input,sizeof(*input),error,cap,ActorLookFence,&c,ActorLookApply,&m))goto done;
  if(g_debugMove.integer && m.q.method==GSC_ACTOR_LOOK_TARGET && !prior.active){
   c1al14State_t state;
   memcpy(&state,cod1GenericActors[c.lease.actorIndex].lookCells,sizeof(state));
   G_Printf("[look acquired] owner=%u name=%s time=%d ready=%u active=%u speedBefore=%.8g speed=%.8g xyz=%.9g,%.9g,%.9g\n",
    c.entity.slot,g_entities[c.entity.slot].targetname?g_entities[c.entity.slot].targetname:"",
    c.now,state.ready,state.active,prior.speed,state.speed,state.target[0],state.target[1],state.target[2]);
  }
  if(m.q.method==GSC_ACTOR_LOOK_NODES){cod1ActorLookClocks[c.lease.actorIndex].epoch=c.entity.epoch;cod1ActorLookClocks[c.lease.actorIndex].lease=c.lease.serial;cod1ActorLookClocks[c.lease.actorIndex].tick=m.q.now_ms;}
  reply.kind=GSC_ACTOR_LOOK_RESULT_VOID;ok=1;
 }
done:if(ok&&(!(sourceOwned?(ActorLookScope(&c)&&ActorControllerLookSourcePure()):ActorLookFence(&c))||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)||ActorLookPrivate(out,sizeof(*out))||ActorLookPrivate(error,cap)))ok=0;
 if(ok&&m.q.method==GSC_ACTOR_LOOK_CAN_SEE){
  cod1ActorLease_t target;
  const cod1ActorRecord_t*a=cod1Actors+c.lease.actorIndex;
  float fraction;
  int latency=a->defaults.allocation.defaultsightlatency;
  ok=SentientLeaseForEntity(&m.q.argument,&target)&&target.sentientIndex!=c.lease.sentientIndex;
  if(ok&&!ActorMapSightFraction(a,&target,c.now,latency,&fraction))
     ok=ActorMapScriptSight(&c,&target,latency,&fraction,error,cap);
  if(ok){
   reply.kind=GSC_ACTOR_LOOK_RESULT_FLOAT;
   memcpy(reply.vector_bits,&fraction,4);
  }else if(error&&cap&&!*error)snprintf(error,cap,"CanSee: current target observation unavailable");
 }
 if(ok)*out=reply;cod1ActorLookOperation.readStage=NULL;cod1ActorLookOperation.readBytes=0;cod1ActorLookOperation.busy=0;return ok;
}
static int ActorLookInvoke(void*user,const GscActorLookRequest*input,GscActorLookReply*out,char*error,size_t cap,int(*current)(void*),void*ctx){
 GscActorLookRequest q;int owned,ok;
 if(!input||!out||!current||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)||ActorLookPrivate(input,sizeof(*input))||ActorLookPrivate(out,sizeof(*out))||ActorLookPrivate(error,cap))return 0;
 q=*input;
 if(MapSessionLookCaller(current)){
  C1ActorMapCommand scope;
  if(q.method==GSC_ACTOR_LOOK_TAG_ORIGIN||q.method==GSC_ACTOR_LOOK_TAG_ANGLES)
   return q.entity.slot<MAX_GENTITIES&&cod1ActorByEntity[q.entity.slot]?
    ActorMapTagRead(&input->entity,q.runtime_identity,q.now_ms,input,out,error,cap,current,ctx):
    ScriptTagReadMap(&input->entity,q.runtime_identity,q.now_ms,input,out,error,cap,current,ctx);
  if((q.method!=GSC_ACTOR_LOOK_NODES&&q.method!=GSC_ACTOR_LOOK_AIM_AT_POS)||q.now_ms!=level.time||!cod1GenericMapOwner.program||
     !q.runtime_identity||!q.catalog_identity||q.precision_bits!=53||q.rounding||
     cod1GenericOperation.busy||cod1ActorLookOperation.busy||cod1ActorLookOperation.serial==UINT64_MAX||
     ActorGenericPrivate(input,sizeof(*input))||ActorGenericPrivate(out,sizeof(*out))||ActorGenericPrivate(error,cap)||
     !MapSessionBeginLook(input,current,ctx))return 0;
  if(q.method==GSC_ACTOR_LOOK_AIM_AT_POS){
   C1ALCall c;C1ActorPoseRead prior;
   GscActorLookReply result={0};
   if(!ActorLookBeginScope(&c,&q.entity,q.now_ms,input,sizeof(*input),&q,current,ctx,NULL,2))return 0;
   c.aimCommand=&scope;
   ok=ActorMapReceiverSelected(&input->entity,q.runtime_identity,q.now_ms,current,ctx,NULL,input,&scope)&&
      !memcmp(&scope.lease,&c.lease,sizeof(c.lease))&&ActorLookScope(&c)&&
      ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)&&
      ActorMapAimBindPose(&c,&prior)&&ActorAimAtPos(&c,&q,&result,error,cap);
   cod1ActorLookOperation.readStage=NULL;cod1ActorLookOperation.readBytes=0;
   cod1ActorLookOperation.busy=0;
   if(ok)*out=result;
   return ok;
  }
  cod1ActorLookOperation.busy=1;cod1ActorLookOperation.cancelled=0;++cod1ActorLookOperation.serial;
  ok=ActorMapReceiverSelected(&input->entity,q.runtime_identity,q.now_ms,current,ctx,NULL,input,&scope)&&
     !memcmp(input,&q,sizeof(q))&&!cod1ActorLookOperation.cancelled&&
     ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)&&ActorMapInitialWrite(&scope);
  cod1ActorLookOperation.busy=0;
  if(ok){memset(out,0,sizeof(*out));out->kind=GSC_ACTOR_LOOK_RESULT_VOID;}
  return ok;
 }
 if(q.method!=GSC_ACTOR_LOOK_AIM_AT_POS)return ActorLookInvokeCore(user,input,out,error,cap,current,ctx,0);
 owned=ActorControllerLookSourceEnter(&input->entity,q.runtime_identity,q.catalog_identity,q.now_ms,input,sizeof(*input),current,ctx,&q);
 if(owned<0)return 0;
 ok=ActorLookInvokeCore(user,input,out,error,cap,owned?ActorControllerLookSourceCurrent:current,owned?ActorControllerLookSourceContext():ctx,owned);
 return ActorControllerLookSourceFinish(owned,ok);
}
static int ActorSourceLookInvoke(void*u,const GscActorLookRequest*q,GscActorLookReply*out,char*error,size_t cap,int(*current)(void*),void*ctx){
 if(!q||q->method!=GSC_ACTOR_LOOK_AIM_AT_POS||!cod1ControllerAnimation.busy)return 0;
 return ActorLookInvoke(u,q,out,error,cap,current,ctx);
}
const GscActorLookHost*G_Cod1ActorSourceLookHost(void){static const GscActorLookHost h={NULL,ActorLookValidate,ActorSourceLookInvoke};return &h;}
const GscActorLookHost*G_Cod1ActorLookHost(void){cod1ActorLookFacade.user=NULL;cod1ActorLookFacade.validate=ActorLookValidate;cod1ActorLookFacade.invoke=ActorLookInvoke;return &cod1ActorLookFacade;}
/* Actor and player share the existing typed GetEye descriptor. The actor
 * branch uses the native head/eye-cache contract; player dispatch is separate.
 * Missing-head/native fallback semantics are not supplied by a bind pose. */
typedef struct {cod1ActorRecord_t actor;gentity_t body;} C1ALEyeSnapshot;
static int ActorEyeSnapshots(const C1ALCall*c,const C1ALEyeSnapshot*s){return ActorLookScope((C1ALCall*)c)&&R242ExactATRBytesEqual(&s->actor,cod1Actors+c->lease.actorIndex,sizeof(s->actor))&&R242ExactATRBytesEqual(&s->body,g_entities+c->entity.slot,sizeof(s->body));}
/* Preserve the World adapter's range and caller FP state while reading
 * the translation consumed by GETEYE. All matrix entries share that gate. */
static int ActorEyeMatrixOrigin(const float matrix[16],float origin[3]){
 unsigned i;
 for(i=0;i<16;i++){
  uint32_t bits;
  memcpy(&bits,matrix+i,sizeof(bits));
  if((bits&UINT32_C(0x7fffffff))>UINT32_C(0x49742400))return 0;
 }
 memcpy(origin,matrix+12,12);return 1;
}
static int ActorEyeInvoke(void*unused,const GscSpatialNativeRequest*input,GscSpatialNativeResult*out,char*error,size_t cap,int(*current)(void*),void*ctx){
 GscSpatialNativeRequest q;GscSpatialNativeResult reply;cod1ActorLease_t lease;C1ALCall c;C1ALEyeSnapshot*s=NULL;C1ActorEyeCache next,*cache;C1ActorPoseRead read;float matrix[16];int hit=0,ok=0,stage=0;(void)unused;
 if(cod1ActorLookOperation.busy){cod1ActorLookOperation.cancelled=1;return 0;}
 if(!input||!out||!current||!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)||ActorLookPrivate(input,sizeof(*input))||ActorLookPrivate(out,sizeof(*out))||ActorLookPrivate(error,cap))return 0;
 q=*input;
 if(q.kind==GSC_SPATIAL_STANDING_NODE){
  GscNodeRef node={0};
  if(q.now_ms!=level.time||q.other.epoch||!ActorGoalLease(&q.receiver,&lease)||!current(ctx))return 0;
  if(!ActorLeaseValid(&lease)||!G_Cod1StandingNode(g_entities[q.receiver.slot].r.currentOrigin,
      &cod1Actors[lease.actorIndex].standingNode,&node)||!current(ctx)||!ActorLeaseValid(&lease)||memcmp(input,&q,sizeof(q)))return 0;
  memset(&reply,0,sizeof(reply));reply.kind=GSC_SPATIAL_RESULT_NODE;reply.value=node.generation;
  reply.node.epochLo=(uint32_t)node.epoch;reply.node.epochHi=(uint32_t)(node.epoch>>32);reply.node.index=node.index;
  if(!cod1Actors[lease.actorIndex].standingNode.generation && node.generation)
    G_Printf("[Training standing node] owner=%u node=%u xyz=%.2f %.2f %.2f\n",q.receiver.slot,node.index,
     g_entities[q.receiver.slot].r.currentOrigin[0],g_entities[q.receiver.slot].r.currentOrigin[1],g_entities[q.receiver.slot].r.currentOrigin[2]);
  cod1Actors[lease.actorIndex].standingNode=node;*out=reply;return 1;
 }
 if(q.kind!=GSC_SPATIAL_GET_EYE||(!ActorGoalLease(&q.receiver,&lease)&&
    !(cod1GenericMapOwner.program&&ActorMapPendingEye(input,level.time,current,ctx,&lease)))){
  const GscSpatialNativeHost*host=G_Cod1SpatialNativeHost();
  int accepted=host&&host->invoke&&host->invoke(host->user,input,out,error,cap,current,ctx)==1;
  if(!accepted&&q.kind==GSC_SPATIAL_GET_EYE&&g_debugMove.integer)
   G_Printf("[map eye] refused owner=%u/%u tick=%d no active actor or player eye\n",
            q.receiver.slot,q.receiver.generation,q.now_ms);
  return accepted;
 }
 if(q.other.epoch||q.other.slot||q.other.generation||q.now_ms!=level.time)return 0;
 s=malloc(sizeof(*s));if(!s)return 0;memcpy(&s->actor,cod1Actors+lease.actorIndex,sizeof(s->actor));memcpy(&s->body,g_entities+q.receiver.slot,sizeof(s->body));
 cod1ActorLookOperation.stage=s;cod1ActorLookOperation.bytes=sizeof(*s);
 if(!ActorLookBeginScope(&c,&q.receiver,q.now_ms,input,sizeof(*input),&q,current,ctx,NULL,1))goto done;
 memset(&reply,0,sizeof(reply));
 stage=1;if(!ActorEyeSnapshots(&c,s))goto done;
 cache=cod1ActorEyes+c.lease.actorIndex;
 hit=cache->valid&&cache->tick==c.now&&!memcmp(&cache->lease,&c.lease,sizeof(c.lease));
 if(hit)memcpy(reply.vector,cache->origin,12);
 else{
  stage=2;if(!ActorLookPrepareQuery(&c,&read))goto done;
  char headTag[]="BIP01 HEAD";
  stage=3;if(!ActorLookTagMatrix(&c,headTag,matrix)||!ActorEyeMatrixOrigin(matrix,reply.vector))goto done;
 }
 stage=4;if(!ActorLookFence(&c)||!ActorEyeSnapshots(&c,s))goto done;
 if(!isfinite(reply.vector[0])||!isfinite(reply.vector[1])||!isfinite(reply.vector[2]))goto done;
 reply.kind=GSC_SPATIAL_RESULT_VECTOR;
 if(!ActorGoalBuffers(input,sizeof(*input),out,sizeof(*out),error,cap)||ActorLookPrivate(out,sizeof(*out))||ActorLookPrivate(error,cap)||!ActorEyeSnapshots(&c,s))goto done;
 /* Publish only after every fallible callback/buffer/owner check. A failed
  * refresh cannot bless an old value with the new time or a recycled lease. */
 if(!hit){memset(&next,0,sizeof(next));next.lease=c.lease;next.valid=1;next.tick=c.now;memcpy(next.origin,reply.vector,12);
  /* 4FAA0 stores both HEAD position and horizontal heading. */
  if(!s->actor.turretMount.mounted||c.mapEye)next.direction=ActorEyeHeading(matrix,next.forward);
  *cache=next;}
 *out=reply;ok=1;
done:cod1ActorLookOperation.readStage=NULL;cod1ActorLookOperation.readBytes=0;cod1ActorLookOperation.stage=NULL;cod1ActorLookOperation.bytes=0;cod1ActorLookOperation.busy=0;free(s);
 if(cod1GenericMapOwner.program&&g_debugMove.integer&&(!ok||g_debugMove.integer>1))
  G_Printf("[map eye] owner=%u tick=%d stage=%d cache=%d ok=%d xyz=%.2f %.2f %.2f\n",q.receiver.slot,q.now_ms,stage,hit,ok,ok?reply.vector[0]:0,ok?reply.vector[1]:0,ok?reply.vector[2]:0);
 return ok;
}
/* 18D2C uses the same Sentient eye as getEye. A damage query borrows
 * this target only. Sampling a missing pose is never a bounds fallback. */
typedef struct {
 const cod1ActorBlastTarget_t*input;
 cod1ActorBlastTarget_t target;
 int now;
 int(*current)(void*);
 void*user;
} C1BlastEye;
static int ActorBlastEyeMatches(const C1BlastEye*b){
 return b->now==level.time&&G_Cod1ActorShotActive()&&
    b->target.serial&&b->target.serial==G_Cod1ActorDamageIdentity(b->target.entity)&&
    b->input->serial==b->target.serial&&ActorRefEqual(&b->input->entity,&b->target.entity);
}
static int ActorBlastEyeCurrent(void*p){
 const C1BlastEye*b=p;
 return b&&ActorBlastEyeMatches(b)&&b->current(b->user)==1&&ActorBlastEyeMatches(b);
}
int G_Cod1ActorBlastEye(const cod1ActorBlastTarget_t*target,float*eye,int(*current)(void*),void*user){
 C1BlastEye b;
 cod1ActorLease_t lease;
 GscSpatialNativeRequest q={0};
 GscSpatialNativeResult reply={0};
 const C1ActorEyeCache*cache;
 if(!target||!current||!eye||!target->serial||target->entity.slot>=ENTITYNUM_WORLD||
    !ActorGoalBuffers(target,sizeof(*target),eye,12,NULL,0)||ActorLookPrivate(eye,12))return 0;
 b.input=target;b.target=*target;b.now=level.time;b.current=current;b.user=user;
 if(!ActorBlastEyeCurrent(&b)||!ActorClockLease(&b.target.entity,&lease)||
    lease.serial!=b.target.serial||g_entities[b.target.entity.slot].client)return 0;
 cache=cod1ActorEyes+lease.actorIndex;
 if(cache->valid&&cache->tick==b.now&&!memcmp(&cache->lease,&lease,sizeof(lease))){
  if(!C1TeleportFinite(cache->origin))return 0;
  memcpy(eye,cache->origin,12);return 1;
 }
 q.kind=GSC_SPATIAL_GET_EYE;q.receiver=b.target.entity;q.now_ms=b.now;
 if(!ActorEyeInvoke(NULL,&q,&reply,NULL,0,ActorBlastEyeCurrent,&b)||
    reply.kind!=GSC_SPATIAL_RESULT_VECTOR||!C1TeleportFinite(reply.vector)||
    !ActorBlastEyeCurrent(&b)||!cache->valid||cache->tick!=b.now||
    memcmp(&cache->lease,&lease,sizeof(lease))||memcmp(cache->origin,reply.vector,12))return 0;
 memcpy(eye,reply.vector,12);return 1;
}
const GscSpatialNativeHost*G_Cod1ActorSpatialNativeHost(void){cod1ActorEyeFacade.user=NULL;cod1ActorEyeFacade.invoke=ActorEyeInvoke;return &cod1ActorEyeFacade;}
int G_Cod1ActorLookFrame(const GscEntityRef*input,int now,int(*current)(void*),void*ctx){
 C1ALCall c;GscEntityRef ref;C1ALMutation m;C1GARecord saved;C1GARecord*row;c1al14State_t state;float angles[3];uint32_t yaw;int index,ok=0;
 if(!ActorOrientationFrame(input,now,current,ctx)||!ActorProneFrame(input,now,current,ctx))return 0;
 if(!input||!ActorGoalBuffers(input,sizeof(*input),NULL,0,NULL,0))return 0;ref=*input;if(!ActorLookBegin(&c,&ref,now,input,sizeof(*input),&ref,current,ctx))return 0;index=c.lease.actorIndex;row=cod1GenericActors+index;
 if(!row->used){ok=1;goto done;}saved=*row;memcpy(&state,row->lookCells,64);if(!state.ready){ok=1;goto done;}
 if(cod1ActorLookClocks[index].epoch!=ref.epoch||cod1ActorLookClocks[index].lease!=c.lease.serial||now<cod1ActorLookClocks[index].tick)goto done;
 if(now==cod1ActorLookClocks[index].tick){ok=1;goto done;}memcpy(&yaw,&state.yaw,4);
 if(!state.active&&!(yaw&0x7fffffffu)){cod1ActorLookClocks[index].tick=now;ok=1;goto done;}
 if(now-cod1ActorLookClocks[index].tick!=50)goto done;
 if(!ActorLookPreparePose(&c))goto done;saved=*row;
 memset(&m,0,sizeof(m));m.frame=1;m.q.entity=ref;m.q.now_ms=now;m.q.runtime_identity=row->runtime;m.q.catalog_identity=row->catalog;
 char eyeTag[]="TAG_EYE";
 if(!ActorLookTagWorld(&c,eyeTag,m.eye,angles)||!ActorLookFence(&c)||memcmp(row,&saved,sizeof(saved)))goto done;m.yaw=g_entities[ref.slot].r.currentAngles[1];
 if(!ActorGenericTransaction(&ref,m.q.runtime_identity,m.q.catalog_identity,now,&m.q,sizeof(m.q),NULL,0,ActorLookFence,&c,ActorLookApply,&m))goto done;
 cod1ActorLookClocks[index].tick=now;ok=1;
done:if(ok&&!ActorLookFence(&c))ok=0;cod1ActorLookOperation.busy=0;return ok;
}

/* 5EA40 installs the Look nodes. SetLookAt, limits and stop change the
 * input state. Consume it after motion on the completed server clock,
 * preserving the current tree when any weight cannot be staged. */
static int ActorMapLookFrameCurrent(void*ctx){
 const C1MapPoseCall*p=ctx;
 const unsigned i=p->clock.owner.lease.actorIndex;
 return i<COD1_ACTOR_CAPACITY&&p->record==cod1GenericActors[i].revision&&
   p->tree==cod1ActorXAnim[i].tree.revision&&
   !memcmp(p->clock.q,&p->request,sizeof(p->request))&&
   !memcmp(p->borrowed,&p->clock.owner,sizeof(p->clock.owner))&&
   G_Cod1GscMapPoseCurrent(p->clock.q,p->borrowed);
}
/* 6AA10 uses the enemy eye sixteen units below the view origin, the
 * current muzzle and the same 6A970 shot trace as script canShoot. */
static int ActorSightPlayer(const float origin[3],float height,float yaw,float lean,float out[3]);
/* The ranked scan may have sampled a different actor this tick. The
 * remembered visibility fraction is still usable, but a side trace needs
 * a fresh head. Sample it once before the decision, never during a
 * recheck of an already issued trace. Do not spend a visibility query. */
static int ActorMapRefreshEnemyHead(C1MapPoseCall*p,const cod1ActorLease_t*target){
 const cod1ActorLease_t*l;
 const cod1SentientRecord_t*s;
 C1ActorEyeCache before,next={0},*cache;
 C1ALCall call;
 C1ActorPoseRead prior;
 GscEntityRef ref;
 cod1ActorLease_t actual;
 float matrix[16];
 const int now=level.time;
 int ok;
 if(!p||!target||target->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorMapPublishCurrent(p)||
    !ActorMapOpponentLease(&target->entity,&actual)||memcmp(target,&actual,sizeof(actual))||
    g_entities[target->entity.slot].client)return 0;
 l=&p->clock.owner.lease;
 s=cod1Sentients+l->sentientIndex;
 if(l->sentientIndex==target->sentientIndex||!s->enemyKnown||
    !ActorRefEqual(&s->enemy,&target->entity))return 0;
 cache=cod1ActorEyes+target->actorIndex;
 if(cache->valid){
  if(cache->tick>now||memcmp(&cache->lease,target,sizeof(*target)))return 0;
  if(cache->tick==now&&cache->direction)return C1TeleportFinite(cache->origin);
 }
 before=*cache;ref=target->entity;
 if(!ActorLookBeginScope(&call,&ref,now,&target->entity,sizeof(ref),&ref,
      ActorMapLookFrameCurrent,p,NULL,5))return 0;
 char headTag[]="BIP01 HEAD";
 ok=!memcmp(&call.lease,target,sizeof(*target))&&!call.eye.partial&&
    ActorMapOpponentPrior(&call,&prior)&&ActorLookFence(&call)&&
    ActorLookTagMatrix(&call,headTag,matrix)&&ActorEyeMatrixOrigin(matrix,next.origin)&&
    ActorEyeHeading(matrix,next.forward)&&ActorLookFence(&call);
 cod1ActorLookOperation.busy=0;
 if(!ok||!ActorMapPublishCurrent(p)||!s->enemyKnown||!ActorRefEqual(&s->enemy,&ref)||
    !ActorMapOpponentLease(&ref,&actual)||memcmp(&actual,target,sizeof(actual))||
    memcmp(cache,&before,sizeof(before))||!C1TeleportFinite(next.origin)||
    !C1TeleportFinite(next.forward))return 0;
 next.lease=actual;next.tick=now;next.direction=next.valid=1;*cache=next;
 return 1;
}
static int ActorMapReacquireEye(const cod1ActorLease_t*target,float point[3]){
 const gentity_t*e;
 const playerState_t*ps;
 if(!target||!point)return 0;
 if(target->kind==COD1_ACTOR_LEASE_ACTOR){
  cod1ActorLease_t actual;
  C1MapEyeRead frame;
  const C1ActorEyeCache*eye;
  /* 6A2B0 publishes the peer's animated head even when the trace
   * is blocked. Side probes use that same target in the same visit.
   * Never substitute the actor origin or a previous occupant's pose. */
  if(!ActorMapOpponentLease(&target->entity,&actual)||memcmp(&actual,target,sizeof(actual))||
     g_entities[target->entity.slot].client||!ActorMapShotTargetRead(target,level.time,&frame,0))return 0;
  eye=cod1ActorEyes+target->actorIndex;
  if(!eye->valid||!eye->direction||eye->tick!=level.time||memcmp(&eye->lease,target,sizeof(*target))||
     !C1TeleportFinite(eye->origin))return 0;
  memcpy(point,eye->origin,12);
  return 1;
 }
 if(target->kind!=COD1_ACTOR_LEASE_PLAYER||!ActorLeaseValid(target)||
    (e=G_Cod1CompletedLocalPlayer())!=g_entities+target->entity.slot||!e->client)return 0;
 ps=&e->client->ps;
 if(!ActorSightPlayer(e->r.currentOrigin,BG_Cod1LeanEyeHeight(ps),ps->viewangles[YAW],ps->leanf,point))return 0;
 return C1TeleportFinite(point);
}
static int ActorMapReacquirePoint(const cod1ActorLease_t*target,float point[3]){
 if(!ActorMapReacquireEye(target,point))return 0;
 point[2]-=16.0f;
 return C1TeleportFinite(point);
}
/* PutGunInHand can deliberately leave both hands empty, even while the
 * Actor keeps a weapon definition. Reacquisition is a feasibility test.
 * Only a fully registered human assembly can prove the absence of a hand
 * attachment. Mounted weapons and unresolved poses use the normal query. */
static int ActorMapEmptyHands(const cod1ActorRecord_t*a){
 const cod1ActorModelComposition_t*m=&a->modelComposition;
 unsigned i;
 if(!a->alive||a->turretMount.mounted||!a->dobj.present||a->dobj.busy||
    a->dobj.summary.skippedCount||!m->descriptorCount||m->descriptorCount>COD1_DOBJ_MODELS_MAX||
    m->descriptorCount!=a->dobj.summary.modelCount)return 0;
 for(i=0;i<m->descriptorCount;i++){
  const cod1DObjModel_t*d=m->descriptors+i;
  if(!d->model[0]||!memchr(d->model,0,sizeof(d->model))||!memchr(d->tag,0,sizeof(d->tag))||
     !Q_stricmp(d->tag,"tag_weapon_right")||!Q_stricmp(d->tag,"tag_weapon_left"))return 0;
 }
 return 1;
}
/* The VM has matched the detached hand weapon to a sleeping run MAIN
 * and the returned INIT. Recheck the live link, arrival, model, route
 * and queued PUSH on that same selection before delaying its wake. */
int G_Cod1MapDisarmedRun(const GscEntityRef*ref,uint64_t serial,uint64_t runtime,uint64_t catalog,
 uint64_t selection,uint64_t frame,int now){
 cod1ActorLease_t lease;
 const cod1ActorRecord_t*a;
 const cod1ActorScriptedController_t*m;
 if(!ref||!serial||!runtime||!catalog||!selection||!frame||now!=level.time||
    !cod1EntityActive||!cod1EntityReady||level.spawning||level.restarted||
    ref->epoch!=cod1EntityEpoch||!ActorGoalLease(ref,&lease)||lease.serial!=serial||
    lease.actorIndex>=COD1_ACTOR_CAPACITY||!ActorRefEqual(&lease.entity,ref))return 0;
 a=cod1Actors+lease.actorIndex;m=&a->scriptedController;
 return m->runtime==runtime&&m->catalog==catalog&&m->selectionSerial==selection&&
    m->currentSource==2&&a->mapPath.category==1&&!a->mapPath.kind&&a->rawGoalCell078f==1&&
    !a->turretMount.currentTop&&a->turretMount.currentStack[0]==2&&
    a->critical.command_count==1&&a->critical.commands[0].operation==2&&
    a->critical.commands[0].state==9&&a->scriptedAux.link==FRESH_LINK_ATTACHED&&
    !a->modelBusy&&!a->modelMethodBusy&&!a->spatial.busy&&
    ActorMapEmptyHands(a)&&ActorMapLookModel(&lease,a)&&
    ActorMapMovementBeforePush(&lease,a,frame,cod1ActorXAnim[lease.actorIndex].identity,
                                cod1GenericMapOwner.program);
}
static int ActorMapReacquireFire(C1MapPoseCall*p,const cod1ActorLease_t*target,int*answer,char*error,size_t cap){
 const cod1ActorLease_t*l=&p->clock.owner.lease;
 const int now=p->request.now;
 GscEntityRef ref=l->entity;
 const float offset[3]={0};
 float point[3],after[3];
 C1ALCall call;
 int result,ok;
 if(!ActorMapPublishCurrent(p)||!ActorMapReacquirePoint(target,point)||
    !ActorLookBeginScope(&call,&ref,now,&l->entity,sizeof(ref),&ref,ActorMapLookFrameCurrent,p,NULL,4))return 0;
 result=0;
 ok=call.eye.tick==now&&!call.eye.partial&&
    (ActorMapEmptyHands(cod1Actors+l->actorIndex)||ActorCanShootPoint(&call,point,offset,&result,error,cap))&&
    ActorLookFence(&call);
 cod1ActorLookOperation.busy=0;
 if(!ok||!ActorMapPublishCurrent(p)||!ActorMapReacquirePoint(target,after)||
    memcmp(point,after,sizeof(point))||!ActorRefEqual(&cod1Sentients[l->sentientIndex].enemy,&target->entity))return 0;
 *answer=result;return 1;
}
#include "g_cod1_actor_reacquire.inc"
static int ActorMapLookFrame(C1MapPoseCall*p,int*changed){
 const cod1ActorLease_t*l=&p->clock.owner.lease;
 const unsigned i=l->actorIndex;
 const int now=p->request.now;
 C1GARecord*r=cod1GenericActors+i;
 C1ActorLookClock*clock=cod1ActorLookClocks+i,before=*clock;
 c1al14State_t state;
 c1al14Result_t change;
 C1ActorXAnimCommand edit={0};
 C1ALCall call;
 GscEntityRef ref=l->entity;
 float eye[3],weights[3],matrix[16];
 int stage=1,ok=0;
 *changed=0;
 memcpy(&state,r->lookCells,sizeof(state));
 if(!state.ready)return 1;
 if(!C1AL14_StateValid(&state)||clock->epoch!=ref.epoch||clock->lease!=l->serial||
    clock->tick>now||!ActorMapPublishCurrent(p)||!ActorMapFaceBound(i))goto done;
 if(clock->tick==now)return 1;
 if(!state.active&&!state.yaw){clock->tick=now;return 1;}
 stage=2;
 if(now-clock->tick!=50||r->revision==UINT64_MAX||!r->nodes||!r->notify||!r->names||
    !ActorLookBeginScope(&call,&ref,now,&l->entity,sizeof(ref),&ref,ActorMapLookFrameCurrent,p,NULL,3))goto done;
 stage=3;
 char eyeTag[]="TAG_EYE";
 ok=call.eye.tick==now&&!call.eye.partial&&ActorLookTagMatrix(&call,eyeTag,matrix)&&
    ActorEyeMatrixOrigin(matrix,eye)&&ActorLookFence(&call);
 cod1ActorLookOperation.busy=0;
 if(!ok)goto done;
 ok=0;
 if(!ActorMapPublishCurrent(p)||memcmp(&before,clock,sizeof(before))||
    memcmp(&state,r->lookCells,sizeof(state)))goto done;
 stage=4;
 for(unsigned j=0;j<3;j++){
  const unsigned n=state.nodes[j];
  if(n>=C1GA_COUNT)goto done;
  weights[j]=r->nodes[n].currentWeight;
 }
 if(!C1AL14_Step(&state,now,eye,g_entities[ref.slot].r.currentAngles[YAW],weights,&change)||
    change.count>3||!C1AL14_StateValid(&change.state))goto done;
 stage=5;
 if(change.count){
  edit.owner=cod1ActorXAnim+i;edit.source=edit.stage=r;edit.direct=1;
  edit.identity=edit.owner->identity;edit.revision=r->revision;
  if(!C1XAnimStart(&edit.tx,&edit.owner->tree))goto done;
  for(unsigned j=0;j<change.count;j++){
   const c1al14Command_t*cmd=change.command+j;
   c1XAnimCommand_t v={0};
   if((cmd->kind!=97&&cmd->kind!=109)||
      (cmd->node!=state.nodes[0]&&cmd->node!=state.nodes[1]&&cmd->node!=state.nodes[2]))goto done;
   v.kind=cmd->kind==97?C1XANIM_CLEAR:C1XANIM_SET;v.target=cmd->node;
   v.weight=cmd->weight;v.blend=cmd->blend;v.rate=cmd->rate;
   if(!C1XAnimCommandStage(&edit.tx,&v,cod1LocoResources.metadata))goto done;
  }
  /* A look blend cannot retire a notification owned by another script. */
  for(unsigned j=0;j<edit.tx.count;j++){
   unsigned n=edit.tx.changes[j].ordinal;
   const c1XAnimRow_t*row=C1XAnimGet(&edit.owner->tree,n);
   if(row&&(row->flag.token||row->flag.clientType||row->flag.cursor!=-1||row->flag.descendant||
      row->registrationGeneration||r->notify->pending[n]||ActorGenericName(r,n)[0]))goto done;
  }
 }
 stage=6;
 if(!ActorMapPublishCurrent(p)||!ActorMapFaceBound(i)||memcmp(&before,clock,sizeof(before))||
    memcmp(&state,r->lookCells,sizeof(state)))goto done;
 if(change.count){
  if(!C1XAnimApply(&edit.tx))goto done;
  ActorXAnimPublishRows(&edit);*changed=1;
 }else ++r->revision;
 memcpy(r->lookCells,&change.state,sizeof(change.state));clock->tick=now;
 ActorMapFaceProject(i);p->record=r->revision;p->tree=cod1ActorXAnim[i].tree.revision;
 ok=1;
 if(g_debugMove.integer>1&&(now%250==0||!state.yaw))
  G_Printf("[map look step] owner=%u tick=%d yaw=%.3f cmd=%u weights=%.4f %.4f %.4f\n",
    ref.slot,now,change.state.yaw,change.count,weights[0],weights[1],weights[2]);
done:
 C1XAnimDiscard(&edit.tx);
 if(!ok)G_Printf("[map look] owner=%u tick=%d failed at stage %d prior=%d\n",ref.slot,now,stage,clock->tick);
 return ok;
}

/* In a live frame GetEye, a method tag and the three frame tags all
 * run ActorLookCommandRead on the same closed or partial row. The open
 * bucket also reads only local state. With a live ActorGoalLease the
 * opponent and normal allocation paths need no pending or death reader.
 * Never extend the GetEye-only proof for lookup or result buffers. */
static int ActorMapEyeScopeLocal(const C1FActorTagCall*c,const C1ALCall*v,int tags){
 unsigned i;
 cod1ActorLease_t live;
 return c==cod1FaceTagOperation&&!cod1FaceTagExhausted&&c->serial==cod1FaceTagSerial&&
    c->sourcePose==3&&!c->poseRead&&v&&(v->mapEye==1||tags)&&!v->mapCommand&&!v->poseRead&&
    (v->mapEye==1?v->bytes==sizeof(GscSpatialNativeRequest):
     memchr(c->copiedName,0,sizeof(c->copiedName))&&
     (v->mapEye==2?v->bytes==sizeof(GscActorLookRequest):
      v->mapEye>=3&&v->mapEye<=5&&v->bytes==sizeof(GscEntityRef)))&&v->eye.tick==v->now&&
    !cod1NativeDObjEnabled&&c->genericBefore.used&&c->actorBefore.alive&&
    !c->actorBefore.turretMount.mounted&&!cod1TurretWatches[0].base&&!cod1TurretWatches[1].base&&
    (i=v->lease.actorIndex)<COD1_ACTOR_CAPACITY&&cod1FaceFrames[i].frame&&
    (v->eye.partial?(!cod1FaceFrames[i].done&&cod1FaceFrames[i].open):
                    (cod1FaceFrames[i].done&&!cod1FaceFrames[i].open))&&cod1Actors[i].alive&&
    !cod1Actors[i].turretMount.mounted&&ActorMapEyeTagMatches(c,v)&&
    ActorGoalLease(&v->entity,&live)&&!memcmp(&live,&v->lease,sizeof(live));
}
static int ActorMapEyeTagStep(C1FActorTagCall*c){
 C1ALCall*v=c->context;
 int eye;
 /* ActorFaceTagCurrent just called ActorLookScope through ActorMapEyeTagOwned. */
 if(!ActorMapEyeScopeLocal(c,v,1))return ActorLookFence(v)==1&&ActorFaceTagCurrent(c);
 eye=v->mapEye;
 if(v->current(v->ctx)!=1)return 0;
 /* The method matcher reads v->copy. Run the entire inner return check
  * first for that route and every route change. Otherwise the first owner
  * test in ActorFaceTagCurrent checks the source again after the callback. */
 if((eye==2||v->mapEye!=eye||!ActorMapEyeScopeLocal(c,v,1))&&!ActorLookScope(v))return 0;
 return ActorFaceTagCurrent(c);
}
static int ActorMapEyeTagInputsHeld(const C1FActorTagCall*c){
 return ActorMapEyeScopeLocal(c,c->context,0);
}

/* Campaign map projection only. Issue after the opening provider fence,
 * never from a cached owner, and discard before the next provider. */
#define C1_ACTOR_LOOK_LEAF_OWNER 1
static const C1ALCall*ActorMapEyeLeafOwner(const C1FActorTagCall*c){
 return c->sourcePose==3&&c->current==ActorLookFence&&
    ActorMapEyeScopeLocal(c,c->context,1)?c->context:NULL;
}
static int ActorMapEyeLeafMatches(const C1FActorTagCall*c,const C1ALCall*v){
 /* The request and its copy are borrowed. Compare their current bytes
  * and resolve the method, tag and lease again on every issued leaf. */
 return ActorMapEyeTagMatches(c,v)&&!memcmp(v->source,v->copy,v->bytes)&&
    c->sourcePose==3&&c->sourceRevision==v->eye.bank;
}
