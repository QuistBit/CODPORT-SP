/* Actual1EEB0 service: invoke122 again on SAME prepared tree. No repeated
 * cmd123/weights/oldPhase preparation, no extra50ms frame. */
#include "g_cod1_actor_map_step_types.inc"
typedef struct {
 C1MapControllerStep map;
 int busy,cancelled,checking,vm_running,now,framePermit;uint64_t epoch,resources,controllerRevision;
 GscActorControllerRequest q;const GscActorControllerRequest*input;
 GscActorControllerAnimationServices api;const GscActorControllerAnimationServices*borrowed;
 cod1ActorLease_t lease;cod1ActorDObjState_t dobj;int(*current)(void*);void*context;
 int sourceActive,sourceChecking;GscActorAnimationRequest sourceRequest;GscActorSourceAnimationReceipt sourceReceipt;
 const void*sourceBorrowed,*sourceUser;int(*sourceCurrent)(void*);void*sourceContext;
 int lookSourceActive,lookSourceChecking;GscActorLookRequest lookSourceRequest;GscActorSourceLookReceipt lookSourceReceipt;
 const void*lookSourceBorrowed,*lookSourceUser;int(*lookSourceCurrent)(void*);void*lookSourceContext;
 GscEntityRef frameOwner;int(*frameCurrent)(void*);void*frameContext;
} C1ControllerAnimationOperation;
static C1ControllerAnimationOperation cod1ControllerAnimation;
static int ActorMapMethodRun(C1ControllerAnimationOperation*);
static int ActorMapStepBegin(C1ControllerAnimationOperation*);
static int ActorMapStepOwner(const C1ControllerAnimationOperation*);
static int ActorControllerAnimationDeny(void){if(cod1ControllerAnimation.busy)cod1ControllerAnimation.cancelled=1;cod1ControllerAnimation.framePermit=0;return 0;}
static int ActorControllerAnimationMutationAllowed(void){return !cod1ControllerAnimation.busy?1:ActorControllerAnimationDeny();}
/* run_current includes foreign certificate/resource callbacks. Its dynamic
 * extent is NOT authority for a source-owned animation mutation. The fresh
 * normal-body prefix requires none here; such source branches remain HELD
 * until an exact VM->Session->provider one-shot owner is supplied. */
static int ActorControllerAnimationGenericAllowed(void){return !cod1ControllerAnimation.busy?1:ActorControllerAnimationDeny();}
static int ActorControllerAnimationFrameEnter(const GscEntityRef*owner,int now,int(*current)(void*),void*context){
 C1ControllerAnimationOperation*o=&cod1ControllerAnimation;if(!o->busy)return 1;
 if(o->cancelled||o->checking||!o->framePermit||!owner||!ActorRefEqual(owner,&o->frameOwner)||
    now!=o->now||current!=o->frameCurrent||context!=o->frameContext)return ActorControllerAnimationDeny();
 o->framePermit=0;return 1;
}
static int ActorControllerAnimationArmFrame(C1ControllerAnimationOperation*o,const GscEntityRef*owner,int(*current)(void*),void*context){
 if(!o->busy||o->cancelled||o->checking||o->framePermit||!owner||!ActorRefEqual(owner,&o->q.entity))return ActorControllerAnimationDeny();
 o->framePermit=1;o->frameOwner=*owner;o->frameCurrent=current;o->frameContext=context;return 1;
}
static int ActorControllerAnimationPrivate(const void*p,size_t n){
 const C1MapMethodWake*w=cod1ControllerAnimation.map.wake;
 return ActorOverlap(p,n,&cod1ControllerAnimation,sizeof(cod1ControllerAnimation))||
    (w&&(ActorOverlap(p,n,w,sizeof(*w))||(w->before&&ActorOverlap(p,n,w->before,sizeof(*w->before)))));
}
static void ActorControllerAnimationCancelOwner(const GscEntityRef*owner){
 if(cod1ControllerAnimation.busy&&owner&&ActorRefEqual(owner,&cod1ControllerAnimation.q.entity))ActorControllerAnimationDeny();
}
static void ActorControllerAnimationReset(void){if(cod1ControllerAnimation.busy)ActorControllerAnimationDeny();else memset(&cod1ControllerAnimation,0,sizeof(cod1ControllerAnimation));}
static int ActorControllerFrameLease(const GscActorControllerRequest*q,cod1ActorLease_t*l){
 if(q->locomotion_source!=GSC_MAP_DEATH)return ActorGoalLease(&q->entity,l);
 return cod1GenericMapOwner.program&&ActorClockLease(&q->entity,l)&&q->actor_serial==l->serial&&
    ActorMapDeathSource(cod1Actors+l->actorIndex)&&ActorLocomotionAnimationScope(cod1Actors+l->actorIndex,q);
}
static int ActorControllerAnimationScope(const C1ControllerAnimationOperation*o){
 cod1ActorLease_t lease;const cod1ActorRecord_t*a;const C1GARecord*r;const C1FaceFrame*f;
 if(!o||o!=&cod1ControllerAnimation||!o->busy||o->cancelled||o->now!=level.time||o->epoch!=cod1EntityEpoch||
    !o->input||memcmp(o->input,&o->q,sizeof(o->q))||!o->borrowed||memcmp(o->borrowed,&o->api,sizeof(o->api))||
    !ActorControllerFrameLease(&o->q,&lease)||memcmp(&lease,&o->lease,sizeof(lease))||
    o->resources!=cod1ScriptedResources.revision||!ActorScriptedReady(o->epoch)||!ActorMapStepOwner(o))return 0;
 a=cod1Actors+lease.actorIndex;r=cod1GenericActors+lease.actorIndex;f=cod1FaceFrames+lease.actorIndex;
 return a->scriptedController.entered&&!a->scriptedController.invalid&&a->scriptedController.revision==o->controllerRevision&&
  a->scriptedController.actorSerial==o->q.actor_serial&&
  (o->q.locomotion_source?ActorLocomotionAnimationScope(a,&o->q):
   (a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==9))&&
  (!a->turretMount.mounted||(o->map.mapped&&GscMapTurretSource(o->q.locomotion_source)&&
      ActorMapMountedPhysical(&lease)))&&a->dobj.present&&!a->dobj.busy&&!memcmp(&a->dobj,&o->dobj,sizeof(o->dobj))&&r->used&&r->runtime==o->q.runtime_identity&&
  r->catalog==o->q.catalog_identity&&r->tick==o->now&&!memcmp(&r->lease,&lease,sizeof(lease))&&
  f->scripted&&f->frame==o->q.frame_generation&&f->tick==o->now&&!f->poisoned&&!memcmp(&f->lease,&lease,sizeof(lease));
}
static int ActorControllerAnimationCurrent(void*context){
 C1ControllerAnimationOperation*o=context;int ok;if(!ActorControllerAnimationScope(o))return 0;
 if(o->checking){o->cancelled=1;return 0;}o->checking=1;
 ok=o->current(o->context)==1&&ActorControllerAnimationScope(o)&&o->api.current(o->api.context)==1&&ActorControllerAnimationScope(o);
 o->checking=0;return ok;
}
static int ActorControllerPreparedInvoke(C1ControllerAnimationOperation*o){
 C1FaceFrameCall*c;C1FaceFrame next;GscEntityRef owner=o->q.entity;int ok=0;
 if(!ActorControllerAnimationArmFrame(o,&owner,ActorControllerAnimationCurrent,o))return 0;
 c=ActorFaceFrameRead(&owner,o->now,ActorControllerAnimationCurrent,o);if(!c)return 0;
 if(!c->frame.scripted||c->frame.open||!c->frame.done||c->frame.count||
    c->frame.frame!=o->q.frame_generation||c->frame.tick!=o->now||c->saved.tick!=o->now)goto done;
 next=c->frame;next.open=1;next.done=0;
 ok=ActorFaceFrameCommitMetadata(c,&next);
 done:ActorFaceFrameLeave(c);return ok;
}
static int ActorControllerAnimationDeliver(void*context,const cod1ActorFaceNote_t*note){
 C1ControllerAnimationOperation*o=context;cod1ActorFaceNote_t copied;int ok;
 if(!note||!ActorControllerAnimationCurrent(o))return 0;copied=*note;
 if(!ActorRefEqual(&note->entity,&o->q.entity)||note->produced_ms!=o->now||
    note->frame_generation!=o->q.frame_generation||note->runtime!=o->q.runtime_identity||note->catalog!=o->q.catalog_identity)return 0;
 ok=o->api.notify(o->api.context,&note->entity,note->event,note->payload);
 return ok==1&&!memcmp(note,&copied,sizeof(copied))&&ActorControllerAnimationCurrent(o);
}
static int ActorControllerAnimationStep(void*u,const GscActorControllerRequest*input,
 const GscActorControllerAnimationServices*services,char*error,size_t cap,int(*current)(void*),void*context){
 C1ControllerAnimationOperation*o=&cod1ControllerAnimation;GscEntityRef owner;int resume,iterations=0,ok=0;(void)u;
 uint64_t profileStart=0,profileEpoch=0;unsigned profileOwner=0;int profileNow=0;
 if(o->busy){o->cancelled=1;return 0;}
 if(cod1ControllerOperation.busy||cod1ControllerWorkspace.held){cod1ControllerOperation.cancelled=1;return 0;}
 if(!input||!services||!current||!ActorGoalBuffers(input,sizeof(*input),NULL,0,error,cap)||
    !ActorGoalBuffers(services,sizeof(*services),NULL,0,error,cap))return 0;
 profileEpoch=cod1EntityEpoch;profileOwner=input->entity.slot;profileNow=input->now_ms;profileStart=ActorProfileStart31();
 memset(o,0,sizeof(*o));o->q=*input;o->input=input;o->api=*services;o->borrowed=services;
 if(!o->api.current||!o->api.run_current||!o->api.notify||input->now_ms!=level.time||
    !ActorControllerFrameLease(input,&o->lease))goto done;
 o->now=input->now_ms;o->epoch=cod1EntityEpoch;o->resources=cod1ScriptedResources.revision;
 o->controllerRevision=cod1Actors[o->lease.actorIndex].scriptedController.revision;o->dobj=cod1Actors[o->lease.actorIndex].dobj;
 o->current=current;o->context=context;o->busy=1;owner=o->q.entity;
 if(!ActorMapStepBegin(o)||!ActorControllerAnimationCurrent(o))goto done;
 if(cod1Actors[o->lease.actorIndex].nativeData.entity.nativeEntityFlags&0x10000u){ok=1;goto done;}
 if(!ActorControllerPreparedInvoke(o))goto done;
 do{
  if(++iterations>512||!ActorControllerAnimationCurrent(o)||
     !ActorControllerAnimationArmFrame(o,&owner,ActorControllerAnimationCurrent,o)||
     !G_Cod1ActorFaceFrameStep(&owner,o->now,o->q.frame_generation,&resume,ActorControllerAnimationCurrent,o))goto done;
  if(cod1FaceFrames[o->lease.actorIndex].count&&
     (!ActorControllerAnimationArmFrame(o,&owner,ActorControllerAnimationCurrent,o)||
      !G_Cod1ActorFaceFrameDrain(&owner,o->now,o->q.frame_generation,ActorControllerAnimationCurrent,ActorControllerAnimationDeliver,o)))goto done;
  if(resume){
   /* A delivered note is committed. A successful VM wake alone never
    * completes this phase or grants the subsequent UPDATE. */
   int ran;
   ran=ActorMapMethodRun(o);
   if(ran!=1||!ActorControllerAnimationCurrent(o))goto done;
   if(cod1Actors[o->lease.actorIndex].nativeData.entity.nativeEntityFlags&0x10000u)goto done; /* mid-yield suppression receipt held */
  }
 }while(resume);
 if(ActorControllerAnimationCurrent(o)){
  const C1FaceFrame*f=cod1FaceFrames+o->lease.actorIndex;
  ok=!o->framePermit&&!f->open&&f->done&&!f->count&&!f->nextNote;
 }
done:memset(o,0,sizeof(*o));
 if(profileStart)ActorProfileFinish31(0,profileStart,profileEpoch,profileNow,profileOwner,ok,(unsigned)iterations,0,0,0);
 return ok;
}

#include "g_cod1_actor_source_dispatch.inc"

#include "g_cod1_actor_source_look.inc"
