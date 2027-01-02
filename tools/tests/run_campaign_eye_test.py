"""Exercise the actual map eye reader and its allocation, frame and graph checks."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_look_host.inc"

FIXTURE = r"""
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define COD1_ACTOR_CAPACITY 2
typedef struct { uint64_t epoch; unsigned slot,generation; } GscEntityRef;
typedef struct { uint64_t epoch,early,id,program; } cod1ActorBankOwner_t;
typedef struct { GscEntityRef entity; unsigned actorIndex,serial; } cod1ActorLease_t;
typedef struct {
 uint64_t frame,identity,runtime,catalog;
 int done,open,count,nextNote,tick,gameFrame,poisoned,suppressed;
 int selected,scripted;
 cod1ActorLease_t lease;
} C1FaceFrame;
typedef struct {
 uint64_t actorSerial,revision,runtime,catalog,initTask,selectionSerial,lastSelectionFrame;
 int currentSource,initialized,entered,invalid,entered_ms,force250,resumed4;
} cod1ActorScriptedController_t;
typedef struct {
 int selected,alive,initialized,nativeDataInitialized,dataInitialized;
 cod1ActorScriptedController_t scriptedController;
 struct {uint64_t frame;}mapPath;
 uint64_t serial;GscEntityRef owner;
} cod1ActorRecord_t;
static cod1ActorRecord_t cod1Actors[2];
typedef struct { int pendingMuzzle; } C1ActorPoseRead;
typedef struct { unsigned method,tag; } GscActorAnimationRequest;
typedef struct { const GscActorAnimationRequest*q;cod1ActorLease_t lease; } C1ActorMapCommand;
static int insideClock,invalid,cod1MapReview,cod1DisplacedReview,cod1LocoStage;
static struct { int time,framenum,previousTime,spawning,restarted; } level={250,5,200};
static struct { int busy; } cod1GenericOperation;
static struct { int busy; uint64_t epoch,revision; } cod1LocoResources={0,5,0};
static struct { cod1ActorLease_t lease; uint64_t revision; } cod1GenericActors[2];
static struct { struct { uint64_t revision; } tree; } cod1ActorXAnim[2];
static C1FaceFrame cod1FaceFrames[2];
static int ActorMapOutsideClock(void){return !insideClock;}
static int ActorMapFaceBound(unsigned i){return i==1&&!invalid;}
static int inBucket;
static int inController;
#include "cod1_gsc/gsc_map_ordinary_source.h"
static int ActorMapLookWake(const cod1ActorLease_t*l,uint64_t identity,uint64_t frame,int kind,uint64_t serial){
 return inController&&GscMapWakeSource(inController==2?0:GSC_MAP_COMBAT,kind)&&
    l->actorIndex==1&&l->serial==19&&identity==8&&frame==9;
}
int G_Cod1GscMapPathPartial(const cod1ActorLease_t*l,uint64_t identity,uint64_t frame){
 return inBucket&&l->actorIndex==1&&l->serial==19&&identity==8&&frame==9;
}
/* Shared by the map reader, the nested GetEye fence and the command test. */
enum {GSC_ACTOR_LOOK_NODES=1,GSC_ACTOR_LOOK_TARGET,GSC_ACTOR_LOOK_YAW_LIMITS,GSC_ACTOR_LOOK_STOP,
 GSC_ACTOR_LOOK_TAG_ANGLES,GSC_ACTOR_LOOK_CAN_SEE,GSC_ACTOR_LOOK_TAG_ORIGIN,GSC_ACTOR_LOOK_CAN_SHOOT,
 GSC_ACTOR_LOOK_SHOOT,GSC_ACTOR_LOOK_AIM_AT_POS,GSC_ACTOR_LOOK_MAY_MOVE,GSC_ACTOR_LOOK_CHECK_PRONE,
 GSC_ACTOR_TRAVERSE_MODE,GSC_ACTOR_NEGOTIATION_END,GSC_ACTOR_LOOK_MELEE};
typedef struct {int method;char tag[24];GscEntityRef entity;int now_ms;
 uint64_t runtime_identity,catalog_identity;unsigned precision_bits,rounding;
 uint32_t vector_bits[3],scalar_bits[3];
} GscActorLookRequest;
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
typedef struct {uint64_t epoch,lease;int tick;} C1ActorLookClock;
static C1ActorLookClock cod1ActorLookClocks[COD1_ACTOR_CAPACITY];
static cod1ActorBankOwner_t cod1GenericMapOwner;
typedef struct {const void *instance;uint64_t epoch,session,generation;
 int now,previousTime,gameFrame,nativeStage;} cod1ActorReadPhase_t;
static cod1ActorReadPhase_t phase;
static int reading;
static int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*p){
 if(!reading)return 0;
 *p=phase;return 1;
}
enum {NATIVE_TRIGGERS=1};
static struct {const void *session;uint64_t epoch,id,generation;int now;} bucket,*gscMapTriggerBucket;
/* trigger phase */
/* reader */
typedef struct {
 int (*current)(void*);void*context;int scripted,jumper;
 const GscEntityRef*borrowed;const C1ActorPoseRead*poseRead;
 int now;char copiedName[32];cod1ActorLease_t lease;
 uint64_t treeOwnerIdentity;struct { uint64_t revision; } genericBefore;
 int sourcePose;uint64_t sourceRevision;
} C1FActorTagCall;
static int ActorLookScope(C1ALCall*c){return ActorLookCommandRead(c,1);}
static int ActorLookFence(void*p){return ActorLookScope(p);}
/* Keep the Session and frame callback bodies distinct under /OPT:ICF. */
static int SessionTag(void*p){return p==cod1FaceFrames;}
static int MapSessionLookCaller(int(*current)(void*)){return current==SessionTag;}
/* death tag */
/* Unique callback identity for the per-frame tag reader. */
static int ActorMapLookFrameCurrent(void*p){return p!=NULL;}
/* tag */
static int live=1,normalReads,deathReads,animationReads,pending;
static int SessionShot(void*ctx){return ctx==&pending;}
static GscEntityRef muzzleOwner={5,11,3};
static GscActorLookRequest stepRequest;
static int receiverMethod=GSC_ACTOR_LOOK_MAY_MOVE;

static int cod1EntityReady=1;
static uint64_t cod1ActorEngineSceneBusyEpoch=99;
static int ActorClockLease(const GscEntityRef*e,cod1ActorLease_t*l){
 if(memcmp(e,&muzzleOwner,sizeof(*e)))return 0;
 l->entity=*e;l->actorIndex=1;l->serial=19;return 1;
}
static int ActorMapDeathSource(const cod1ActorRecord_t*a){return a->selected;}
/* death clock */
static int MapSessionPendingLookReceiver(const GscEntityRef*input,const GscActorLookRequest*move,int now,int(*current)(void*),void*ctx){
 return (move?move==&stepRequest&&input==&move->entity:input==&muzzleOwner)&&
    current==SessionShot&&ctx==&pending&&now==250?(move?move->method:receiverMethod):0;
}
static int ActorMapPendingTagLease(const GscEntityRef*e,cod1ActorLease_t*l){return pending;}
enum {GSC_SPATIAL_GET_EYE=2,C1_POSE_DEATH_SIGHT=2,C1_POSE_DEATH_SELF=5};
typedef struct {GscEntityRef receiver,other;int kind,now_ms;} GscSpatialNativeRequest;
static GscSpatialNativeRequest mapped;
/* Pending-eye selection compares callback identities. It must not
 * invoke the blast owner recursively while selecting the lease. */
static int ActorBlastEyeCurrent(void*p){assert(0);return 0;}
static int MapSessionEyeReceiver(const GscSpatialNativeRequest*q,int now,int(*current)(void*),void*ctx){
 return q==&mapped&&now==250&&current==SessionShot&&ctx==&mapped;
}
static int MapSessionTagReader(const GscEntityRef*e,const GscActorLookRequest*q,uint64_t rt,int now,int(*cb)(void*),void*p){return 0;}
static int ActorMapShotTargetCurrent(C1ALCall*);
static int ActorMapShotTargetRead(const cod1ActorLease_t*,int,C1MapEyeRead*,int);
/* initial request */
static int ActorGoalLease(const GscEntityRef*e,cod1ActorLease_t*l){++normalReads;return live;}
static int priorFall;
static int ActorMapDeathPoseLease(const GscEntityRef*e,cod1ActorLease_t*l){++deathReads;return !live&&!priorFall;}
static int attached;
static int ActorFireEyeCurrent(void*p){return p==&attached;}
static int ActorMapDeathSightLease(const GscEntityRef*e,cod1ActorLease_t*l){
 if(!attached||live)return 0;
 *l=cod1GenericActors[1].lease;return 1;
}
/* falling target */
static int retainedSelf,ownTask;
static int ActorMapDeathSelfLease(const GscEntityRef*e,cod1ActorLease_t*l){
 if(!retainedSelf||live)return 0;
 *l=cod1GenericActors[1].lease;return 1;
}
static int MapSessionOwnEyeReceiver(const GscSpatialNativeRequest*q,int now,uint64_t serial,int(*current)(void*),void*ctx){
 return ownTask&&serial==19&&MapSessionEyeReceiver(q,now,current,ctx);
}
static int ActorMapAnimationLease(const GscEntityRef*e,cod1ActorLease_t*l,const GscActorAnimationRequest*q,void*w){
 ++animationReads;return q->method==1;
}
/* Only the issued request is live. Keep the two callback identities
 * and address of the forwarded command distinct. */
typedef struct {
 const GscActorLookRequest *borrowed;GscActorLookRequest q;
 int checking,committed,taken,hostNow,valid;uintptr_t nonce;
} SessionMapActorLookLease;
static SessionMapActorLookLease*sessionMapLookValidation;
static int session_map_look_nodes_current(void*ctx){return ctx==&live;}
static int session_map_actor_look_scope(const SessionMapActorLookLease*l){return l->valid;}
static int ActorMapPendingAim(const cod1ActorRecord_t*a,const GscActorAnimationRequest*q,const GscActorLookRequest*look){
 return a==cod1Actors&&!q&&look&&look->method==GSC_ACTOR_LOOK_AIM_AT_POS;
}
/* active aim */
/* look lease */
/* head */
static int count;
#define CHANGE(x,val) do{ \
 unsigned char tmp[sizeof(x)];memcpy(tmp,&(x),sizeof(x));(x)=(val);++count; \
 assert(!ActorMapEyeTagOwned(&t,NULL));memcpy(&(x),tmp,sizeof(x)); \
 assert(ActorMapEyeTagOwned(&t,NULL)); \
}while(0)
int main(void){
 C1ALCall c={0}; C1FActorTagCall t={0};C1ActorPoseRead receipt={0};
 C1FaceFrame*f=cod1FaceFrames+1;C1MapEyeRead saved;
 GscEntityRef copy;
 {
  C1ALCall call={0};GscActorLookRequest q={0};
  call.current=SessionTag;call.bytes=sizeof(GscEntityRef);call.entity.generation=3;
  assert(ActorDeathTagRead(&call));
  call.bytes=sizeof(q);call.copy=&q;q.entity=call.entity;
  q.method=GSC_ACTOR_LOOK_TAG_ORIGIN;assert(ActorDeathTagRead(&call));
  q.method=GSC_ACTOR_LOOK_TAG_ANGLES;assert(ActorDeathTagRead(&call));
  ++q.entity.generation;assert(!ActorDeathTagRead(&call));--q.entity.generation;
  q.method=GSC_ACTOR_LOOK_AIM_AT_POS;assert(!ActorDeathTagRead(&call));
  call.current=ActorMapLookFrameCurrent;q.method=GSC_ACTOR_LOOK_TAG_ORIGIN;
  assert(!ActorDeathTagRead(&call));
 }
 {
  unsigned i;C1ALCall call={0};cod1ActorLease_t lease={0};
  GscActorAnimationRequest q={0};C1ActorMapCommand m={0};
  call.current=ActorMapLookFrameCurrent;call.bytes=sizeof(GscEntityRef);
  for(i=0;i<4096;i++)assert(ActorLookAllocation(&call,&lease));
  assert(normalReads==4096&&!deathReads&&!animationReads);
  live=0;assert(ActorLookAllocation(&call,&lease)&&deathReads==1);
  call.current=ActorLookFence;assert(!ActorLookAllocation(&call,&lease)&&deathReads==1);
  pending=1;call.current=SessionTag;
  assert(ActorLookAllocation(&call,&lease)&&deathReads==1);
  {GscActorLookRequest tag={0};
   call.copy=&tag;call.bytes=sizeof(tag);tag.entity=call.entity;
   tag.method=GSC_ACTOR_LOOK_TAG_ORIGIN;assert(ActorLookAllocation(&call,&lease));
   tag.method=GSC_ACTOR_LOOK_TAG_ANGLES;assert(ActorLookAllocation(&call,&lease));
   ++tag.entity.generation;assert(!ActorLookAllocation(&call,&lease));--tag.entity.generation;
   tag.method=GSC_ACTOR_LOOK_SHOOT;assert(!ActorLookAllocation(&call,&lease));
   tag.method=GSC_ACTOR_LOOK_AIM_AT_POS;assert(!ActorLookAllocation(&call,&lease));
   {
    C1ALCall sample=call;SessionMapActorLookLease s={0};
    cod1ActorLease_t bind={0};GscActorLookRequest copy;
    sample.mapEye=2;sample.now=s.hostNow=tag.now_ms=250;
    s.q=copy=tag;s.valid=1;s.borrowed=&tag;
    sample.copy=&copy;sample.source=&s.q;
    sample.current=session_map_look_nodes_current;sample.ctx=&sample;
    s.nonce=(uintptr_t)&sample;
    assert(!ActorMapPendingAimRead(&sample,&bind));sessionMapLookValidation=&s;
    for(int stage=0;stage<3;stage++){
     s.taken=stage;
     assert(ActorMapPendingAimRead(&sample,&bind));
#define NO_AIM(field,bad) do{unsigned char save[sizeof(field)];memcpy(save,&(field),sizeof(field));(field)=(bad); \
     assert(!ActorMapPendingAimRead(&sample,&bind));memcpy(&(field),save,sizeof(field));}while(0)
     NO_AIM(s.taken,-1);NO_AIM(s.taken,3);NO_AIM(s.valid,0);NO_AIM(s.checking,1);
     NO_AIM(s.committed,1);NO_AIM(s.hostNow,249);NO_AIM(s.borrowed,NULL);
     NO_AIM(sample.ctx,&s);NO_AIM(sample.source,&copy);NO_AIM(sample.copy,NULL);
     NO_AIM(sample.current,SessionTag);NO_AIM(sample.mapEye,1);NO_AIM(sample.mapCommand,&m);
     NO_AIM(sample.bytes,1);NO_AIM(copy.method,GSC_ACTOR_LOOK_SHOOT);
     NO_AIM(sample.entity.generation,sample.entity.generation+1);NO_AIM(pending,0);
#undef NO_AIM
    }
    sessionMapLookValidation=NULL;
    puts("PASS issued AimAtPos before SET 6, 51 stale and wrong-lane refusals");
   }
   assert(deathReads==1);
  }
  pending=0;call.copy=NULL;call.current=ActorLookFence;
  live=1;call.mapCommand=&m;call.source=m.q=&q;call.bytes=sizeof(q);
  assert(!ActorLookAllocation(&call,&lease));q.method=1;assert(ActorLookAllocation(&call,&lease));
  ++m.lease.serial;assert(!ActorLookAllocation(&call,&lease));
  assert(normalReads==4104&&deathReads==1&&animationReads==3);
  {
   GscActorLookRequest shot={0};
   live=0;pending=1;call.mapCommand=NULL;call.source=call.copy=&shot;
   call.bytes=sizeof(shot);shot.now_ms=call.now=level.time;shot.entity=call.entity;
   shot.method=GSC_ACTOR_LOOK_SHOOT;assert(!ActorLookAllocation(&call,&lease));
   call.mapEye=2;assert(ActorLookAllocation(&call,&lease));
   ++shot.entity.generation;assert(!ActorLookAllocation(&call,&lease));--shot.entity.generation;
   ++shot.now_ms;assert(!ActorLookAllocation(&call,&lease));--shot.now_ms;
   call.mapCommand=&m;assert(!ActorLookAllocation(&call,&lease));call.mapCommand=NULL;
   shot.method=GSC_ACTOR_LOOK_MELEE;assert(!ActorLookAllocation(&call,&lease));
   shot.method=GSC_ACTOR_LOOK_AIM_AT_POS;assert(!ActorLookAllocation(&call,&lease));
   shot.method=GSC_ACTOR_LOOK_CAN_SHOOT;assert(ActorLookAllocation(&call,&lease));
   pending=0;assert(!ActorLookAllocation(&call,&lease));
   shot.method=GSC_ACTOR_LOOK_SHOOT;assert(!ActorLookAllocation(&call,&lease));
   assert(deathReads==1&&animationReads==3);
   {
    C1ALCall peer={0};
    peer.current=ActorMapLookFrameCurrent;peer.mapEye=5;peer.bytes=sizeof(GscEntityRef);
    assert(!ActorLookAllocation(&peer,&lease));
    attached=1;assert(ActorLookAllocation(&peer,&lease));
    peer.current=ActorFireEyeCurrent;peer.mapEye=2;peer.bytes=sizeof(shot);
    assert(ActorLookAllocation(&peer,&lease));
    attached=0;assert(!ActorLookAllocation(&peer,&lease));
    assert(deathReads==1);
    puts("PASS opponent eye lease ends on detach even with a readable death animation");
   }
   /* First the Session validates only a receiver, then it invokes the
    * typed operation. Losing the pending transition invalidates both. */
   call=(C1ALCall){0};call.current=SessionShot;call.ctx=&pending;
   call.now=250;call.bytes=sizeof(muzzleOwner);call.source=&muzzleOwner;
   call.entity=muzzleOwner;pending=1;
   assert(ActorLookAllocation(&call,&lease));
   call.current=ActorLookFence;assert(!ActorLookAllocation(&call,&lease));call.current=SessionShot;
   call.ctx=NULL;assert(!ActorLookAllocation(&call,&lease));call.ctx=&pending;
   call.source=&call.entity;assert(!ActorLookAllocation(&call,&lease));call.source=&muzzleOwner;
   --call.now;assert(!ActorLookAllocation(&call,&lease));++call.now;
   call.mapCommand=&m;assert(!ActorLookAllocation(&call,&lease));call.mapCommand=NULL;
   pending=0;assert(!ActorLookAllocation(&call,&lease));
   stepRequest.method=GSC_ACTOR_LOOK_MAY_MOVE;stepRequest.now_ms=250;stepRequest.entity=muzzleOwner;
   call.bytes=sizeof(stepRequest);call.source=&stepRequest;shot=stepRequest;call.copy=&shot;pending=1;
   assert(ActorLookAllocation(&call,&lease)&&!ActorMapPendingMuzzle(&call,&lease));
   call.mapEye=2;assert(!ActorLookAllocation(&call,&lease));call.mapEye=0;
   ++shot.entity.generation;assert(!ActorLookAllocation(&call,&lease));shot=stepRequest;
   call.source=&shot;assert(!ActorLookAllocation(&call,&lease));call.source=&stepRequest;
   shot.method=stepRequest.method=GSC_ACTOR_LOOK_MELEE;assert(!ActorLookAllocation(&call,&lease));
   call.mapEye=2;
   assert(ActorLookAllocation(&call,&lease)&&ActorMapPendingMuzzle(&call,&lease));
   call.source=&shot;assert(!ActorLookAllocation(&call,&lease));call.source=&stepRequest;
   ++shot.entity.generation;assert(!ActorLookAllocation(&call,&lease));shot=stepRequest;
   pending=0;assert(!ActorLookAllocation(&call,&lease));pending=1;
   call.mapEye=0;
   shot.method=stepRequest.method=GSC_ACTOR_LOOK_MAY_MOVE;assert(ActorLookAllocation(&call,&lease));
   pending=0;assert(!ActorLookAllocation(&call,&lease));
   puts("PASS pending fire and side-step validation with independent read scopes");
   {
    cod1ActorRecord_t*a=cod1Actors+1;
    receiverMethod=shot.method=stepRequest.method=GSC_ACTOR_LOOK_STOP;
    a->selected=1;a->scriptedController.currentSource=GSC_MAP_DEATH;
    a->scriptedController.actorSerial=19;a->scriptedController.selectionSerial=41;
    a->scriptedController.entered=1;
    f->runtime=a->scriptedController.runtime=54;f->catalog=a->scriptedController.catalog=33;
    a->mapPath.frame=a->scriptedController.lastSelectionFrame=9;
    f->frame=9;f->identity=8;f->done=1;f->tick=200;f->gameFrame=4;
    call.bytes=sizeof(muzzleOwner);call.source=&muzzleOwner;
    assert(ActorLookAllocation(&call,&lease));
    receiverMethod=GSC_ACTOR_LOOK_MELEE;assert(!ActorLookAllocation(&call,&lease));
    receiverMethod=GSC_ACTOR_LOOK_STOP;
    call.bytes=sizeof(stepRequest);call.source=&stepRequest;
    assert(!ActorLookAllocation(&call,&lease));call.mapEye=2;
    assert(ActorLookAllocation(&call,&lease)&&!ActorMapPendingMuzzle(&call,&lease));
#define REJECT_STOP(x,v) do{unsigned char b[sizeof(x)];memcpy(b,&(x),sizeof(x));(x)=(v); \
 assert(!ActorLookAllocation(&call,&lease));memcpy(&(x),b,sizeof(x));assert(ActorLookAllocation(&call,&lease));}while(0)
    REJECT_STOP(call.now,251);REJECT_STOP(call.mapCommand,&m);REJECT_STOP(call.current,ActorLookFence);
    REJECT_STOP(shot.entity.generation,99);REJECT_STOP(stepRequest.method,GSC_ACTOR_LOOK_CAN_SHOOT);
    REJECT_STOP(level.spawning,1);REJECT_STOP(level.restarted,1);
    REJECT_STOP(cod1ActorEngineSceneBusyEpoch,muzzleOwner.epoch);REJECT_STOP(invalid,1);
    REJECT_STOP(a->selected,0);REJECT_STOP(a->scriptedController.currentSource,3);
    REJECT_STOP(a->scriptedController.lastSelectionFrame,7);REJECT_STOP(f->frame,10);
    REJECT_STOP(f->open,1);REJECT_STOP(f->done,0);REJECT_STOP(f->count,1);
    REJECT_STOP(f->poisoned,1);REJECT_STOP(f->nextNote,1);REJECT_STOP(f->tick,150);
    REJECT_STOP(f->gameFrame,INT_MAX);REJECT_STOP(f->gameFrame,3);
    f->gameFrame=5;f->tick=250;assert(ActorLookAllocation(&call,&lease));
    REJECT_STOP(f->gameFrame,4);REJECT_STOP(f->tick,200);
    /* A combat child woken by killanimscript can run after the next
     * clock step and before the death controller has been revisited. */
    a->mapPath.frame=a->scriptedController.lastSelectionFrame=8;
    assert(ActorLookAllocation(&call,&lease)&&!ActorMapPendingMuzzle(&call,&lease));
    cod1GenericActors[1].lease=lease;
    assert(ActorMapEyeRead(&lease,250,&saved,0)&&ActorMapEyeRead(&lease,250,&saved,1));
    REJECT_STOP(f->tick,200);REJECT_STOP(f->gameFrame,4);REJECT_STOP(f->frame,10);
    REJECT_STOP(f->frame,7);REJECT_STOP(f->suppressed,1);REJECT_STOP(f->open,1);
    REJECT_STOP(f->done,0);REJECT_STOP(f->poisoned,1);REJECT_STOP(f->nextNote,1);
    REJECT_STOP(f->count,1);REJECT_STOP(f->runtime,55);REJECT_STOP(f->catalog,34);
    REJECT_STOP(a->scriptedController.actorSerial,91);REJECT_STOP(a->scriptedController.selectionSerial,0);
    REJECT_STOP(a->scriptedController.entered,0);REJECT_STOP(a->scriptedController.invalid,1);
    REJECT_STOP(a->scriptedController.currentSource,3);REJECT_STOP(a->mapPath.frame,9);
    REJECT_STOP(shot.entity.generation,99);
    f->done=0;f->open=1;
    assert(!ActorLookAllocation(&call,&lease));
    inBucket=1;
    assert(ActorLookAllocation(&call,&lease)&&!ActorMapEyeRead(&lease,250,&saved,1));
    assert(ActorMapEyeRead(&lease,250,&saved,0)&&ActorMapEyeRead(&lease,250,&saved,1));
    REJECT_STOP(f->identity,7);REJECT_STOP(f->count,1);REJECT_STOP(f->nextNote,1);
    REJECT_STOP(f->poisoned,1);REJECT_STOP(f->tick,200);REJECT_STOP(f->done,1);
    call.bytes=sizeof(muzzleOwner);call.source=&muzzleOwner;call.mapEye=0;
    assert(ActorLookAllocation(&call,&lease));
    REJECT_STOP(receiverMethod,GSC_ACTOR_LOOK_MELEE);REJECT_STOP(receiverMethod,GSC_ACTOR_LOOK_MAY_MOVE);
    inBucket=0;assert(!ActorLookAllocation(&call,&lease)&&!ActorMapEyeRead(&lease,250,&saved,1));
    f->open=0;f->done=1;a->mapPath.frame=a->scriptedController.lastSelectionFrame=9;
    puts("PASS ending combat child on the next closed or in-bucket death clock, 27 stale states");
#undef REJECT_STOP
    call.mapEye=0;receiverMethod=GSC_ACTOR_LOOK_MAY_MOVE;
    puts("PASS stopLookAt on the previous and current closed death selection, 23 stale states");
   }
   {
    GscSpatialNativeRequest copy;
    mapped.receiver=call.entity;mapped.kind=GSC_SPATIAL_GET_EYE;mapped.now_ms=250;
    copy=mapped;call.copy=&copy;call.source=call.ctx=&mapped;
    call.bytes=sizeof(mapped);call.mapEye=1;
    assert(!ActorLookAllocation(&call,&lease));
    pending=1;assert(ActorLookAllocation(&call,&lease));
    call.source=&copy;assert(!ActorLookAllocation(&call,&lease));call.source=&mapped;
    call.ctx=&copy;assert(!ActorLookAllocation(&call,&lease));call.ctx=&mapped;
    ++copy.receiver.generation;assert(!ActorLookAllocation(&call,&lease));copy=mapped;
    ++call.entity.generation;assert(!ActorLookAllocation(&call,&lease));--call.entity.generation;
    call.mapEye=2;assert(!ActorLookAllocation(&call,&lease));call.mapEye=1;
    call.mapCommand=&m;assert(!ActorLookAllocation(&call,&lease));call.mapCommand=NULL;
    mapped.kind=copy.kind=3;assert(!ActorLookAllocation(&call,&lease));
    mapped.kind=copy.kind=GSC_SPATIAL_GET_EYE;
    mapped.other.slot=copy.other.slot=2;assert(!ActorLookAllocation(&call,&lease));
    mapped.other.slot=copy.other.slot=0;
    assert(ActorLookAllocation(&call,&lease));
    pending=0;
    assert(!ActorMapPendingEyeRead(&call,&lease));
    attached=1;
    assert(ActorMapPendingEyeRead(&call,&lease)==C1_POSE_DEATH_SIGHT&&ActorLookAllocation(&call,&lease));
    call.ctx=&copy;assert(!ActorLookAllocation(&call,&lease));call.ctx=&mapped;
    ++copy.receiver.generation;assert(!ActorLookAllocation(&call,&lease));copy=mapped;
    call.mapEye=2;assert(!ActorLookAllocation(&call,&lease));call.mapEye=1;
    attached=0;assert(!ActorLookAllocation(&call,&lease));
    call.current=ActorBlastEyeCurrent;
    assert(ActorMapPendingEyeRead(&call,&lease));
    live=1;assert(!ActorMapPendingEyeRead(&call,&lease));
    live=0;priorFall=1;attached=1;
    assert(ActorMapPendingEyeRead(&call,&lease)==C1_POSE_DEATH_SIGHT);
    attached=0;assert(!ActorMapPendingEyeRead(&call,&lease));
    live=1;priorFall=0;
    pending=1;assert(ActorMapPendingEyeRead(&call,&lease));
    ++copy.receiver.generation;assert(!ActorMapPendingEyeRead(&call,&lease));
    pending=0;call.current=SessionShot;
   }
   live=1;
  }
 }
 c.mapEye=1;c.now=250;c.lease.actorIndex=1;c.lease.serial=19;
 c.lease.entity.epoch=5;c.lease.entity.slot=11;c.lease.entity.generation=3;
 c.entity=copy=c.lease.entity;cod1GenericActors[1].lease=c.lease;
 cod1GenericActors[1].revision=97;cod1ActorXAnim[1].tree.revision=41;
 f->frame=9;f->identity=8;f->gameFrame=5;f->tick=250;f->done=1;
 assert(ActorMapEyeRead(&c.lease,250,&c.eye,0));saved=c.eye;
 t.current=ActorLookFence;t.context=&c;t.scripted=1;t.borrowed=&c.entity;
 t.now=c.now;t.lease=c.lease;t.treeOwnerIdentity=8;t.genericBefore.revision=97;
 memcpy(t.copiedName,"BIP01 HEAD",sizeof("BIP01 HEAD"));t.sourceRevision=UINT64_MAX;
 assert(ActorMapEyeTagOwned(&t,&t.sourceRevision)&&!t.sourceRevision);
 t.sourcePose=3;assert(ActorMapEyeTagOwned(&t,NULL));
 {
  C1ALCall before=c;
  GscActorLookRequest shot={0};
  GscSpatialNativeRequest spatial;
  C1ActorMapCommand command={0};
  /* The target has already advanced its animation clock. No previous
   * pose ticket is present, even though its death MAIN is attached. */
  live=0;attached=1;shot.method=GSC_ACTOR_LOOK_SHOOT;shot.now_ms=c.now;
  c.mapEye=2;c.current=ActorFireEyeCurrent;c.ctx=&attached;
  c.copy=c.source=&shot;c.bytes=sizeof(shot);
  assert(ActorMapDeathHeadLease(&t)&&ActorMapEyeTagOwned(&t,NULL));
#define NO_HEAD(x,value) do{ \
 unsigned char keep[sizeof(x)];memcpy(keep,&(x),sizeof(x));(x)=(value); \
 assert(!ActorMapDeathHeadLease(&t));memcpy(&(x),keep,sizeof(x));assert(ActorMapDeathHeadLease(&t)); \
}while(0)
  NO_HEAD(attached,0);NO_HEAD(live,1);NO_HEAD(t.current,SessionShot);
  NO_HEAD(t.context,NULL);NO_HEAD(t.borrowed,&copy);NO_HEAD(t.copiedName[0],'T');
  NO_HEAD(t.now,249);NO_HEAD(c.lease.serial,40);NO_HEAD(c.mapCommand,&command);
  NO_HEAD(shot.method,GSC_ACTOR_LOOK_CAN_SHOOT);NO_HEAD(shot.tag[0],'A');NO_HEAD(shot.now_ms,249);
  shot.method=GSC_ACTOR_LOOK_MELEE;
  assert(ActorMapDeathHeadLease(&t)&&ActorMapEyeTagOwned(&t,NULL));
  NO_HEAD(attached,0);NO_HEAD(c.mapEye,4);NO_HEAD(shot.tag[0],'T');NO_HEAD(c.lease.serial,40);
  shot.method=GSC_ACTOR_LOOK_SHOOT;
  NO_HEAD(c.current,SessionShot);NO_HEAD(c.mapEye,4);NO_HEAD(c.bytes,1);
  NO_HEAD(f->poisoned,1);NO_HEAD(f->identity,11);NO_HEAD(cod1ActorXAnim[1].tree.revision,47);
  {
   cod1ActorRecord_t*a=cod1Actors+1,beforeActor=*a;
   C1FaceFrame beforeFace=*f;
   cod1ActorScriptedController_t*m=&a->scriptedController;
   C1MapEyeRead separate;
   a->selected=1;a->owner=c.lease.entity;a->serial=m->actorSerial=c.lease.serial;
   a->mapPath.frame=m->lastSelectionFrame=8;m->currentSource=GSC_MAP_DEATH;
   m->selectionSerial=30;m->revision=68;m->entered=1;m->invalid=m->force250=m->resumed4=0;
   m->runtime=f->runtime=90;m->catalog=f->catalog=91;
   f->done=0;f->suppressed=f->selected=f->scripted=1;f->lease=c.lease;
   assert(!ActorMapEyeRead(&c.lease,250,&separate,0));
   assert(ActorMapShotTargetRead(&c.lease,250,&c.eye,0)&&!c.eye.partial);
   assert(c.eye.shotSelection==30&&c.eye.shotRevision==68);
   assert(ActorMapDeathHeadLease(&t)&&ActorMapEyeTagOwned(&t,NULL));
   NO_HEAD(f->suppressed,0);NO_HEAD(f->done,1);NO_HEAD(f->open,1);NO_HEAD(f->count,1);
   NO_HEAD(f->nextNote,1);NO_HEAD(f->poisoned,1);NO_HEAD(f->scripted,0);NO_HEAD(f->selected,0);
   NO_HEAD(f->lease.serial,20);NO_HEAD(f->lease.entity.generation,6);NO_HEAD(f->tick,200);
   NO_HEAD(f->gameFrame,4);NO_HEAD(f->identity,22);NO_HEAD(f->runtime,45);NO_HEAD(f->catalog,17);
   NO_HEAD(m->selectionSerial,31);NO_HEAD(m->revision,69);NO_HEAD(m->lastSelectionFrame,7);
   NO_HEAD(m->currentSource,2);NO_HEAD(m->invalid,1);NO_HEAD(m->force250,1);NO_HEAD(m->resumed4,1);
   NO_HEAD(a->selected,0);NO_HEAD(a->serial,20);NO_HEAD(attached,0);
   NO_HEAD(c.current,SessionShot);NO_HEAD(shot.method,GSC_ACTOR_LOOK_CAN_SHOOT);NO_HEAD(shot.tag[0],'T');
   shot.method=GSC_ACTOR_LOOK_MELEE;
   assert(ActorMapDeathHeadLease(&t)&&ActorMapEyeTagOwned(&t,NULL));
   NO_HEAD(m->revision,69);NO_HEAD(attached,0);NO_HEAD(c.current,SessionShot);NO_HEAD(shot.tag[0],'T');
   shot.method=GSC_ACTOR_LOOK_SHOOT;
   NO_HEAD(c.eye.shotSelection,0);NO_HEAD(c.eye.shotRevision,69);NO_HEAD(cod1ActorXAnim[1].tree.revision,47);
   /* After Shoot returns, the same burst may ask the Session for
    * the opponent's eyes while the death tree is still suppressed. */
   {
    C1ALCall previous=c;
    c.mapEye=1;c.current=SessionShot;c.ctx=&mapped;
    spatial=mapped;c.source=&mapped;c.copy=&spatial;c.bytes=sizeof(mapped);
    memset(&c.eye,0,sizeof(c.eye));
    assert(ActorLookCommandRead(&c,0)&&ActorLookCommandRead(&c,1));
    assert(c.eye.shotSelection==30&&c.eye.shotRevision==68&&!c.eye.partial);
    assert(ActorMapDeathHeadLease(&t)&&ActorMapEyeTagOwned(&t,NULL));
#define NO_QUERY(member,value) do{ \
 unsigned char restore[sizeof(member)];memcpy(restore,&(member),sizeof(member));(member)=(value); \
 assert(!ActorLookCommandRead(&c,1));memcpy(&(member),restore,sizeof(member));assert(ActorLookCommandRead(&c,1)); \
}while(0)
    NO_QUERY(c.ctx,&spatial);NO_QUERY(c.current,ActorBlastEyeCurrent);
    NO_QUERY(c.source,&spatial);NO_QUERY(c.bytes,1);NO_QUERY(c.mapEye,3);
    NO_QUERY(c.poseRead,&receipt);NO_QUERY(c.mapCommand,&command);
    NO_QUERY(spatial.receiver.generation,15);NO_QUERY(c.entity.generation,15);
    NO_QUERY(c.lease.serial,40);NO_QUERY(attached,0);NO_QUERY(live,1);
    NO_QUERY(m->selectionSerial,31);NO_QUERY(m->revision,69);NO_QUERY(c.eye.shotRevision,69);
    NO_QUERY(f->tick,200);NO_QUERY(f->suppressed,0);NO_QUERY(f->open,1);
    NO_QUERY(f->count,1);NO_QUERY(f->nextNote,1);NO_QUERY(f->done,1);
#undef NO_QUERY
    c=previous;
    puts("PASS Session GetEye between the final burst and team detach, no generic tag or pose access");
   }
   *f=beforeFace;*a=beforeActor;
   assert(!ActorMapShotTargetRead(&c.lease,250,&c.eye,1));
   c.eye=saved;
   puts("PASS suppressed death head during Shoot, exact selection, target, tick and graph");
  }
  receipt.pendingMuzzle=C1_POSE_DEATH_SIGHT;
  c.poseRead=t.poseRead=&receipt;
  assert(!ActorMapDeathHeadLease(&t));
  f->tick=200;f->gameFrame=4;assert(ActorMapEyeRead(&c.lease,250,&c.eye,0));
  assert(ActorMapDeathHeadLease(&t));NO_HEAD(receipt.pendingMuzzle,1);NO_HEAD(t.poseRead,NULL);
  shot.method=GSC_ACTOR_LOOK_MELEE;
  assert(ActorMapDeathHeadLease(&t));NO_HEAD(receipt.pendingMuzzle,1);NO_HEAD(t.poseRead,NULL);
  shot.method=GSC_ACTOR_LOOK_SHOOT;
  c.poseRead=t.poseRead=NULL;assert(!ActorMapDeathHeadLease(&t));
  f->tick=250;f->gameFrame=5;c.eye=saved;
  c.mapEye=5;c.current=ActorMapLookFrameCurrent;c.bytes=sizeof(c.entity);c.source=c.copy=&c.entity;
  assert(ActorMapDeathHeadLease(&t));NO_HEAD(c.current,SessionShot);NO_HEAD(c.bytes,1);
  c.mapEye=1;c.current=SessionShot;c.ctx=&mapped;
  spatial=mapped;c.source=&mapped;c.copy=&spatial;c.bytes=sizeof(mapped);
  assert(ActorMapDeathHeadLease(&t));NO_HEAD(c.current,ActorBlastEyeCurrent);NO_HEAD(c.ctx,&spatial);
  NO_HEAD(spatial.receiver.generation,15);NO_HEAD(attached,0);
  attached=0;retainedSelf=1;
  assert(!ActorMapDeathHeadLease(&t));
  ownTask=1;
  assert(ActorMapDeathHeadLease(&t));
  NO_HEAD(c.mapEye,2);NO_HEAD(c.lease.serial,40);NO_HEAD(retainedSelf,0);
  NO_HEAD(spatial.receiver.generation,15);NO_HEAD(t.copiedName[0],'T');
  NO_HEAD(c.ctx,&spatial);NO_HEAD(c.current,ActorBlastEyeCurrent);
  retainedSelf=ownTask=0;attached=1;
  {
   C1TMapTurn turn={250};
   C1TTargetRead v={0},alias;
   v.turn=&turn;v.lease=c.lease;v.eye=spatial;v.falling=1;
   alias=v;c.current=TurretTurnTargetCurrent;c.ctx=&v;c.source=&v.eye;
   assert(ActorMapDeathHeadLease(&t));
   NO_HEAD(c.ctx,&alias);NO_HEAD(c.source,&spatial);NO_HEAD(c.current,SessionShot);
   NO_HEAD(v.falling,0);NO_HEAD(turn.now,249);NO_HEAD(v.lease.serial,40);
   NO_HEAD(v.eye.receiver.generation,15);NO_HEAD(t.copiedName[0],'T');NO_HEAD(attached,0);
   puts("PASS current turret opponent HEAD, refuses copied owner, query, wrong tag and detached lease");
  }
#undef NO_HEAD
  c=before;live=1;attached=0;
  puts("PASS attached death head, current Shoot and prior pose, side probe and Session GetEye");
 }
 {
  cod1ActorRecord_t*a=cod1Actors+1;
  cod1ActorScriptedController_t*m=&a->scriptedController;
  C1FaceFrame running=*f;
  memset(a,0,sizeof(*a));f->frame=0;f->done=0;
  assert(!ActorMapEyeRead(&c.lease,250,&c.eye,0)&&!memcmp(&c.eye,&saved,sizeof(saved)));
  a->alive=a->nativeDataInitialized=a->dataInitialized=m->initialized=m->entered=1;
  m->actorSerial=c.lease.serial;m->revision=22;m->runtime=f->runtime=51;m->catalog=f->catalog=71;
  m->initTask=UINT64_C(0x10000003a);m->entered_ms=250;
  assert(ActorMapEyeRead(&c.lease,250,&c.eye,0)&&ActorMapEyeTagOwned(&t,NULL));
  assert(!c.eye.frame&&!c.eye.partial&&c.eye.initTask==m->initTask&&c.eye.initRevision==22);
  CHANGE(m->initTask,58);CHANGE(m->initTask,0);CHANGE(m->revision,23);CHANGE(m->actorSerial,21);
  CHANGE(m->runtime,52);CHANGE(m->catalog,72);CHANGE(m->currentSource,1);CHANGE(m->selectionSerial,1);
  CHANGE(m->entered_ms,249);CHANGE(m->initialized,0);CHANGE(m->entered,0);CHANGE(m->invalid,1);
  CHANGE(a->alive,0);CHANGE(a->nativeDataInitialized,0);CHANGE(a->dataInitialized,0);CHANGE(a->initialized,1);
  CHANGE(f->open,1);CHANGE(f->done,1);CHANGE(f->suppressed,1);CHANGE(f->frame,1);CHANGE(f->count,1);
  CHANGE(f->nextNote,1);CHANGE(f->poisoned,1);CHANGE(f->tick,200);CHANGE(f->gameFrame,4);
  CHANGE(cod1ActorXAnim[1].tree.revision,1);CHANGE(cod1GenericActors[1].revision,1);
  level.time=300;level.framenum=6;
  assert(!ActorMapEyeRead(&c.lease,300,&c.eye,0));
  level.time=250;level.framenum=5;*f=running;
  assert(!ActorMapEyeTagOwned(&t,NULL));c.eye=saved;
  assert(ActorMapEyeTagOwned(&t,NULL));
 }
 c.mapEye=3;c.current=ActorMapLookFrameCurrent;
 assert(!ActorMapEyeTagOwned(&t,NULL));
 memcpy(t.copiedName,"TAG_EYE",sizeof("TAG_EYE"));
 assert(ActorMapEyeTagOwned(&t,NULL));
 CHANGE(c.current,NULL);CHANGE(c.current,ActorLookFence);
 CHANGE(c.mapEye,1);CHANGE(t.copiedName[4],'T');
 c.current=NULL;c.mapEye=1;
 memcpy(t.copiedName,"BIP01 HEAD",sizeof("BIP01 HEAD"));
 {
  GscActorLookRequest q={GSC_ACTOR_LOOK_TAG_ORIGIN,"tag_flash"};
  memcpy(t.copiedName,q.tag,sizeof(q.tag));
  assert(!ActorMapEyeTagOwned(&t,NULL));
  c.copy=&q;c.bytes=sizeof(q);c.mapEye=2;
  assert(ActorMapEyeTagOwned(&t,NULL));
  CHANGE(c.bytes,1);CHANGE(c.copy,NULL);CHANGE(c.mapEye,3);CHANGE(c.mapEye,1);
  CHANGE(q.method,0);CHANGE(q.tag[2],'x');CHANGE(q.tag[0],0);CHANGE(t.copiedName[4],'g');
  q.method=GSC_ACTOR_LOOK_CAN_SHOOT;assert(ActorMapEyeTagOwned(&t,NULL));
  q.method=GSC_ACTOR_LOOK_SHOOT;assert(ActorMapEyeTagOwned(&t,NULL));
  memcpy(t.copiedName,"tag_weapon",sizeof("tag_weapon"));memcpy(q.tag,t.copiedName,sizeof(q.tag));
  assert(!ActorMapEyeTagOwned(&t,NULL));
  q.method=GSC_ACTOR_LOOK_TAG_ANGLES;assert(ActorMapEyeTagOwned(&t,NULL));
  memset(q.tag,'X',sizeof(q.tag));assert(!ActorMapEyeTagOwned(&t,NULL));
  {
   C1ActorMapCommand aim={0};
   q.method=GSC_ACTOR_LOOK_AIM_AT_POS;
   memcpy(t.copiedName,"TAG_EYE",sizeof("TAG_EYE"));
   assert(!ActorMapEyeTagOwned(&t,NULL));c.aimCommand=&aim;
   assert(ActorMapEyeTagOwned(&t,NULL));
   CHANGE(t.copiedName[4],'T');CHANGE(q.method,GSC_ACTOR_LOOK_SHOOT);
   c.aimCommand=NULL;
  }
  c.copy=NULL;c.bytes=0;c.mapEye=1;memcpy(t.copiedName,"BIP01 HEAD",sizeof("BIP01 HEAD"));
  assert(ActorMapEyeTagOwned(&t,NULL));
 }
 CHANGE(insideClock,1);CHANGE(invalid,1);CHANGE(cod1MapReview,1);CHANGE(cod1DisplacedReview,1);
 CHANGE(cod1LocoStage,1);CHANGE(cod1GenericOperation.busy,1);CHANGE(cod1LocoResources.busy,1);
 CHANGE(cod1LocoResources.epoch,8);CHANGE(cod1LocoResources.revision,1);
 CHANGE(cod1LocoResources.revision,UINT64_MAX);CHANGE(level.time,251);CHANGE(level.framenum,8);
 CHANGE(cod1GenericActors[1].lease.serial,21);CHANGE(cod1GenericActors[1].lease.entity.generation,4);
 CHANGE(cod1GenericActors[1].revision,98);CHANGE(cod1ActorXAnim[1].tree.revision,42);
 CHANGE(f->frame,0);CHANGE(f->frame,10);CHANGE(f->identity,9);CHANGE(f->done,0);CHANGE(f->open,1);
 CHANGE(f->nextNote,1);CHANGE(f->count,1);CHANGE(f->tick,251);CHANGE(f->gameFrame,4);
 CHANGE(c.mapEye,0);CHANGE(t.scripted,0);CHANGE(t.jumper,1);CHANGE(t.now,249);
 CHANGE(t.lease.serial,20);CHANGE(t.treeOwnerIdentity,10);CHANGE(t.genericBefore.revision,99);
 CHANGE(t.sourcePose,2);CHANGE(t.sourceRevision,1);CHANGE(t.copiedName[0],'T');
 t.borrowed=&copy;assert(!ActorMapEyeTagOwned(&t,NULL));t.borrowed=&c.entity;
 t.poseRead=&receipt;assert(!ActorMapEyeTagOwned(&t,NULL));t.poseRead=NULL;
 assert(!memcmp(&c.eye,&saved,sizeof(saved)));
 CHANGE(f->poisoned,1);
 f->open=1;f->done=0;
 assert(!ActorMapEyeRead(&c.lease,250,&c.eye,0));
 inBucket=1;
 assert(!ActorMapEyeTagOwned(&t,NULL));
 assert(ActorMapEyeRead(&c.lease,250,&c.eye,0)&&ActorMapEyeTagOwned(&t,NULL));
 CHANGE(inBucket,0);CHANGE(f->open,0);CHANGE(f->done,1);CHANGE(f->poisoned,1);
 CHANGE(f->tick,200);CHANGE(f->gameFrame,4);CHANGE(f->frame,10);CHANGE(f->identity,9);
 CHANGE(f->nextNote,1);CHANGE(f->count,1);CHANGE(cod1ActorXAnim[1].tree.revision,44);
 f->open=0;f->done=1;inBucket=0;
 assert(!ActorMapEyeTagOwned(&t,NULL));
 c.eye=saved;
 f->tick=200;f->gameFrame=4;
 assert(!ActorMapEyeTagOwned(&t,NULL));
 c.poseRead=t.poseRead=&receipt;
 assert(ActorMapEyeRead(&c.lease,250,&c.eye,0)&&ActorMapEyeTagOwned(&t,NULL));
 f->gameFrame=INT_MAX;assert(!ActorMapEyeRead(&c.lease,250,&c.eye,0));
 c.lease.actorIndex=2;assert(!ActorMapEyeRead(&c.lease,250,&c.eye,0));
 printf("PASS map eye mutations=%d, INIT, current and previous frame, borrowed addresses\n",count);
 return 0;
}
"""

def trigger_check():
    frame = (HOST.parent / "g_cod1_native_thread_frame.inc").read_text(encoding="utf-8")
    a = frame.index("int G_Cod1GscMapTriggerPhase(const cod1ActorReadPhase_t*phase){")
    return frame[a:frame.index("\n}", a) + 2]


FIXTURE = FIXTURE.replace("/* trigger phase */", trigger_check())

# The command test uses the real Win32 state arithmetic. Unrelated node edits
# and graph mutations are forbidden, including calls with no visible effect.
COMMAND = r"""
#include "bg_cod1_actor_look14.h"
typedef struct {GscEntityRef receiver,other;int kind,now_ms;} GscSpatialNativeRequest;
static struct {int busy,cancelled;uint64_t serial;} cod1ActorLookOperation;
static struct {int integer;} g_debugMove;
static uint64_t cod1EntityEpoch=5,cod1GenericMapPeer;
static int cod1EntityReady=1,projects,callbacks,interruptAt,reenter;
static int ActorLookAllocation(C1ALCall*c,cod1ActorLease_t*l){
 if(!ActorRefEqual(&c->entity,&cod1GenericActors[1].lease.entity))return 0;
 *l=cod1GenericActors[1].lease;return 1;
}
static void ActorMapFaceProject(unsigned i){assert(i==1);++projects;}
#define ActorMapAvailable() 1
#define ActorMapCommandCurrent(...) 0
#define G_Cod1ActorPlacedMapDataCurrent(...) 0
#define TurretAnimationMapCurrent(...) 0
#define ActorGoalBuffers(...) 1
#define ActorLookPrivate(...) 0
#define ActorPoseReadAllowed(...) 0
#define ActorGenericNamedActive(...) (assert(0),0)
#define ActorLookBinding(...) (assert(0),0)
#define Q_stricmp(...) (assert(0),1)
#define C1AGT14_Clear(...) (assert(0),0)
#define C1AGT14_SetAnim(...) (assert(0),0)
#define G_Printf(...) ((void)0)
enum {C1GA_COUNT=2078};
enum { GSC_SPATIAL_GET_EYE=2 };
static const GscSpatialNativeRequest *issuedEye;
static const GscEntityRef *issuedTag;
static int tagMethod;
static int sessionEye(void*p){return p==&issuedEye&&issuedEye!=NULL;}
static int sessionTag(void*p){return p==&issuedTag&&issuedTag!=NULL;}
static int MapSessionEyeReceiver(const GscSpatialNativeRequest*q,int now,int(*cb)(void*),void*p){
 return q==issuedEye&&now==750&&cb==sessionEye&&p==&issuedEye;
}
static int MapSessionLookCaller(int(*cb)(void*)){return cb==sessionTag;}
static int MapSessionTagReader(const GscEntityRef*e,const GscActorLookRequest*q,uint64_t runtime,int now,int(*cb)(void*),void*p){
 return e==issuedTag&&runtime==51&&now==750&&cb==sessionTag&&p==&issuedTag&&
    (!q||e==&q->entity)&&(!q||tagMethod==q->method)&&
    (tagMethod==GSC_ACTOR_LOOK_TAG_ANGLES||tagMethod==GSC_ACTOR_LOOK_TAG_ORIGIN);
}
/* command functions */
static void sessionQueries(int note){
 C1ALCall c={0};
 C1ActorPoseRead prior={0};
 GscEntityRef ref=cod1GenericActors[1].lease.entity,receiver=ref;
 GscSpatialNativeRequest eye={0},snapshot;
 GscActorLookRequest q={0},copy;
 int k;
 eye.kind=GSC_SPATIAL_GET_EYE;eye.receiver=ref;eye.now_ms=750;snapshot=eye;
 issuedEye=&snapshot;
#define BEGIN_EYE() ActorLookBeginScope(&c,&ref,750,&eye,sizeof(eye),&snapshot,sessionEye,&issuedEye,NULL,1)
 assert(!BEGIN_EYE());issuedEye=&eye;
 eye.other=ref;snapshot=eye;assert(!BEGIN_EYE());
 memset(&eye.other,0,sizeof(eye.other));snapshot=eye;
 if(note){
  inController=2;assert(BEGIN_EYE()&&ActorLookFence(&c));
  assert(c.eye.partial==C1_EYE_NOTE_SCRIPT_ORIGIN);
  inController=1;assert(!ActorLookFence(&c));inController=2;
  issuedEye=&snapshot;assert(!ActorLookFence(&c));issuedEye=&eye;
  ++eye.receiver.generation;assert(!ActorLookFence(&c));--eye.receiver.generation;
  assert(ActorLookFence(&c));
  cod1ActorLookOperation.busy=0;inController=1;
 }
 assert(BEGIN_EYE()&&ActorLookFence(&c)&&c.eye.tick==(note?750:700));
 assert(c.eye.partial==(note?C1_EYE_NOTE_ORIGIN:0));
 c.poseRead=&prior;
 assert(ActorLookCommandRead(&c,1));
 if(note){
  inController=0;inBucket=1;assert(!ActorLookCommandRead(&c,1));
  inController=1;inBucket=0;
 }
 issuedEye=&snapshot;assert(!ActorLookCommandRead(&c,1));issuedEye=NULL;
 cod1ActorLookOperation.busy=0;
#undef BEGIN_EYE
 q.entity=ref;q.now_ms=750;q.precision_bits=53;
 q.runtime_identity=51;q.catalog_identity=71;strcpy(q.tag,"TAG_EYE");
 issuedTag=&ref;
 for(k=0;k<2;k++){
  q.method=tagMethod=k?GSC_ACTOR_LOOK_TAG_ANGLES:GSC_ACTOR_LOOK_TAG_ORIGIN;copy=q;
  assert(ActorLookBeginScope(&c,&ref,750,&ref,sizeof(ref),&receiver,sessionTag,&issuedTag,NULL,3));
  assert(c.eye.partial==(note?C1_EYE_NOTE_TAG:0));
  assert(ActorLookFence(&c));tagMethod=GSC_ACTOR_LOOK_SHOOT;
  assert(!ActorLookFence(&c));cod1ActorLookOperation.busy=0;
  issuedTag=&q.entity;tagMethod=q.method;
  assert(ActorLookBeginScope(&c,&ref,750,&q,sizeof(q),&copy,sessionTag,&issuedTag,NULL,2));
  assert(ActorLookFence(&c));
  assert(c.eye.partial==(note?C1_EYE_NOTE_TAG:0));
  if(note){inController=2;assert(!ActorLookFence(&c));inController=1;}
  c.poseRead=&prior;assert(ActorLookCommandRead(&c,1));
  q.tag[0]=copy.tag[0]=0;assert(!ActorLookCommandRead(&c,1));q.tag[0]='T';
  cod1ActorLookOperation.busy=0;issuedTag=&ref;
 }
 issuedTag=NULL;
}
static int current(void*ctx){
 assert(ctx==&callbacks);
 if(++callbacks==interruptAt){
  if(reenter){
   C1ALCall nested;
   assert(!ActorLookBeginScope(&nested,NULL,0,NULL,0,NULL,NULL,NULL,NULL,0));
  }else gscMapTriggerBucket=NULL;
 }
 return 1;
}
static int enter(C1ALCall*c,int mode,const void*q,size_t bytes,const void*copy){
 return ActorLookBeginScope(c,&cod1GenericActors[1].lease.entity,level.time,
                            q,bytes,copy,current,&callbacks,NULL,mode);
}
static void readers(int allow){
 C1ALCall c={0};
 GscEntityRef ref=cod1GenericActors[1].lease.entity,receiver=ref;
 GscSpatialNativeRequest eye={0},snapshot;
 GscActorLookRequest q={0},copy;
 int k;
 eye.kind=2;eye.receiver=ref;eye.now_ms=level.time;snapshot=eye;
 assert(enter(&c,1,&eye,sizeof(eye),&snapshot)==allow);
 assert(cod1ActorLookOperation.busy==allow);cod1ActorLookOperation.busy=0;
 for(k=3;k<=5;k++){
  assert(enter(&c,k,&ref,sizeof(ref),&receiver)==allow);
  assert(cod1ActorLookOperation.busy==allow);cod1ActorLookOperation.busy=0;
 }
 q.entity=ref;q.now_ms=level.time;q.precision_bits=53;
 q.runtime_identity=51;q.catalog_identity=71;strcpy(q.tag,"TAG_EYE");
 for(k=0;k<2;k++){
  q.method=k?GSC_ACTOR_LOOK_TAG_ANGLES:GSC_ACTOR_LOOK_TAG_ORIGIN;copy=q;
  assert(enter(&c,2,&q,sizeof(q),&copy)==allow);
  assert(cod1ActorLookOperation.busy==allow);cod1ActorLookOperation.busy=0;
 }
}
int main(void){
 C1GARecord*r=cod1GenericActors+1,before;
 C1ActorLookClock*clock=cod1ActorLookClocks+1;
 C1FaceFrame*f=cod1FaceFrames+1,savedFrame;
 cod1ActorRecord_t*a=cod1Actors+1;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 C1ActorPoseRead prior={0};C1ActorMapCommand aim={0};
 C1ALCall c={0};C1ALMutation edit={0};
 GscActorLookRequest q={0};
 const uint32_t nodes[]={1,2,3};
 const float xyz[]={100.0f,-25.0f,48.0f},speed=1600.0f;
 c1al14State_t state={0};c1al14Result_t setup;
 C1MapEyeRead original;
 int refused=0,k;
 level.previousTime=650;level.time=700;level.framenum=10;
 r->lease.entity=(GscEntityRef){5,192,1};r->lease.serial=19;r->lease.actorIndex=1;
 *clock=(C1ActorLookClock){5,19,700};
 cod1GenericMapOwner=(cod1ActorBankOwner_t){5,3,82,12};
 cod1ActorXAnim[1].tree.revision=41;r->revision=97;r->used=1;
 f->identity=8;f->gameFrame=10;r->tick=f->tick=700;
 a->alive=a->nativeDataInitialized=a->dataInitialized=m->initialized=m->entered=1;
 m->actorSerial=19;m->revision=22;m->initTask=18;m->entered_ms=700;
 r->runtime=m->runtime=f->runtime=51;r->catalog=m->catalog=f->catalog=71;
 assert(C1AL14_Nodes(&state,nodes,700,&setup));
 memcpy(r->lookCells,&setup.state,sizeof(setup.state));
 /* A spawn observer may use a pinned, closed peer on the INIT to STEP
  * boundary. Once STEP starts it must require an ordinary completion. */
 assert(ActorMapPoseCommitted(&r->lease,f));
#define PENDING(x,bad) do{unsigned char keep[sizeof(x)];memcpy(keep,&(x),sizeof(x)); \
 (x)=(bad);assert(!ActorMapPoseCommitted(&r->lease,f));memcpy(&(x),keep,sizeof(x)); \
}while(0)
 PENDING(f->open,1);PENDING(f->done,1);PENDING(f->suppressed,1);PENDING(f->poisoned,1);
 PENDING(f->count,1);PENDING(f->nextNote,1);PENDING(m->actorSerial,21);PENDING(m->initTask,0);
 PENDING(m->entered_ms,650);PENDING(m->currentSource,2);PENDING(m->selectionSerial,1);
 PENDING(m->runtime,52);PENDING(m->catalog,72);PENDING(a->alive,0);PENDING(a->initialized,1);
 f->frame=1;assert(!ActorMapPoseCommitted(&r->lease,f));
 f->done=1;assert(ActorMapPoseCommitted(&r->lease,f));
 PENDING(f->open,1);PENDING(f->poisoned,1);PENDING(f->nextNote,1);
 f->frame=0;f->done=0;
#undef PENDING
 readers(1);
 level.previousTime=700;level.time=750;level.framenum=11;
 reading=1;phase=(cod1ActorReadPhase_t){&bucket,5,82,1,750,700,11,NATIVE_TRIGGERS};
 bucket.session=phase.instance;bucket.epoch=5;bucket.id=82;bucket.generation=1;bucket.now=750;
 gscMapTriggerBucket=&bucket;
 readers(0);
 q.method=GSC_ACTOR_LOOK_TARGET;q.now_ms=750;q.precision_bits=53;
 q.entity=r->lease.entity;q.runtime_identity=51;q.catalog_identity=71;
 memcpy(q.scalar_bits,&speed,4);memcpy(q.vector_bits,xyz,12);edit.q=q;
 memcpy(&before,r,sizeof(before));memcpy(&savedFrame,f,sizeof(savedFrame));
#define REFUSE(x,bad) do{unsigned char keep[sizeof(x)];memcpy(keep,&(x),sizeof(x)); \
 (x)=(bad);edit.q=q;assert(!enter(&c,2,&q,sizeof(q),&edit.q)); \
 assert(!cod1ActorLookOperation.busy);memcpy(&(x),keep,sizeof(x));edit.q=q;++refused; \
}while(0)
 REFUSE(reading,0);REFUSE(gscMapTriggerBucket,NULL);REFUSE(phase.nativeStage,2);
 REFUSE(phase.instance,NULL);REFUSE(bucket.generation,2);REFUSE(phase.generation,0);
 bucket.generation=0;REFUSE(phase.generation,0);bucket.generation=1;
 REFUSE(bucket.epoch,8);REFUSE(bucket.id,3);REFUSE(bucket.now,700);
 REFUSE(phase.previousTime,650);REFUSE(phase.gameFrame,12);REFUSE(cod1GenericMapOwner.id,24);
 REFUSE(level.previousTime,650);REFUSE(f->gameFrame,9);REFUSE(f->tick,650);
 REFUSE(f->open,1);REFUSE(f->done,1);REFUSE(f->suppressed,1);REFUSE(f->poisoned,1);
 REFUSE(f->nextNote,1);REFUSE(f->count,1);REFUSE(invalid,1);REFUSE(insideClock,1);
 REFUSE(clock->epoch,1);REFUSE(clock->lease,21);REFUSE(clock->tick,750);
 REFUSE(m->actorSerial,23);REFUSE(m->initTask,0);REFUSE(m->entered_ms,750);
 REFUSE(m->currentSource,2);REFUSE(m->selectionSerial,1);REFUSE(a->alive,0);REFUSE(a->initialized,1);
 REFUSE(q.now_ms,700);REFUSE(q.entity.generation,2);REFUSE(q.entity.slot,191);REFUSE(q.entity.epoch,8);
 REFUSE(q.runtime_identity,99);REFUSE(q.catalog_identity,99);REFUSE(q.precision_bits,24);REFUSE(q.rounding,1);
 for(k=0;k<=GSC_ACTOR_LOOK_MELEE;k++){
  if(k!=GSC_ACTOR_LOOK_TARGET&&k!=GSC_ACTOR_LOOK_YAW_LIMITS&&k!=GSC_ACTOR_LOOK_STOP)
   REFUSE(q.method,k);
 }
 /* Keep all other times consistent, but skip a simulation period. */
 q.now_ms=phase.now=bucket.now=level.time=800;
 edit.q=q;assert(!enter(&c,2,&q,sizeof(q),&edit.q)&&!cod1ActorLookOperation.busy);++refused;
 q.now_ms=phase.now=bucket.now=level.time=750;edit.q=q;
#undef REFUSE
 assert(enter(&c,2,&q,sizeof(q),&edit.q));
 memcpy(&original,&c.eye,sizeof(original));
 assert(!original.frame&&original.tick==700&&original.gameFrame==10&&original.initTask==18&&
        original.initRevision==22&&original.record==97&&original.tree==41);
 assert(!ActorMapEyeRead(&c.lease,750,&c.eye,0)&&!ActorMapEyeRead(&c.lease,750,&c.eye,1));
 assert(!memcmp(&c.eye,&original,sizeof(original)));
#define STALE(x,bad) do{unsigned char keep[sizeof(x)];memcpy(keep,&(x),sizeof(x)); \
 (x)=(bad);assert(!ActorLookFence(&c));memcpy(&(x),keep,sizeof(x)); \
 assert(ActorLookFence(&c));++refused; \
}while(0)
 phase.generation=bucket.generation=2;assert(!ActorLookFence(&c));
 phase.generation=bucket.generation=1;assert(ActorLookFence(&c));
 STALE(m->revision,23);STALE(m->initTask,19);STALE(r->revision,98);STALE(f->identity,9);
 STALE(cod1ActorXAnim[1].tree.revision,42);STALE(cod1LocoResources.revision,1);
 STALE(c.poseRead,&prior);STALE(c.aimCommand,&aim);STALE(c.mapCommand,&aim);
 STALE(c.bytes,1);STALE(q.vector_bits[0],0);STALE(c.mapEye,1);STALE(c.lease.serial,25);
#undef STALE
 cod1ActorLookOperation.busy=0;
 for(k=0;k<2;k++){
  reenter=k;callbacks=0;interruptAt=3;
  assert(enter(&c,2,&q,sizeof(q),&edit.q));
  assert(!ActorMapLookCommand(&c,&edit,NULL,0)&&callbacks==3&&!projects);
  assert(!memcmp(r,&before,sizeof(before))&&!memcmp(f,&savedFrame,sizeof(savedFrame)));
  cod1ActorLookOperation.busy=0;gscMapTriggerBucket=&bucket;interruptAt=0;
 }
 for(k=0;k<4;k++){
  const float limits[]={30,45,0};
  q.method=k<2?GSC_ACTOR_LOOK_TARGET:k==2?GSC_ACTOR_LOOK_YAW_LIMITS:GSC_ACTOR_LOOK_STOP;
  if(k==2)memcpy(q.scalar_bits,limits,12);
  edit.q=q;
  assert(enter(&c,2,&q,sizeof(q),&edit.q));
  assert(ActorMapLookCommand(&c,&edit,NULL,0)&&ActorLookFence(&c));
  assert(projects==k+1&&r->revision==98u+k&&c.eye.record==r->revision);
  memcpy(&state,r->lookCells,sizeof(state));assert(C1AL14_StateValid(&state));
  if(!k)assert(state.active&&state.speed==speed&&!memcmp(state.target,xyz,12));
  if(k==3)assert(!state.active);
  assert(!memcmp(f,&savedFrame,sizeof(savedFrame))&&r->tick==700&&clock->tick==700&&
         cod1ActorXAnim[1].tree.revision==41&&m->revision==22);
  cod1ActorLookOperation.busy=0;
 }
 readers(0);
 sessionQueries(0);
 gscMapTriggerBucket=NULL;
 r->tick=f->tick=750;f->gameFrame=11;f->frame=9;f->open=1;f->done=0;
 m->currentSource=5;m->selectionSerial=8;
 q.method=GSC_ACTOR_LOOK_TARGET;memset(q.scalar_bits,0,sizeof(q.scalar_bits));
 memcpy(q.scalar_bits,&speed,4);memcpy(q.vector_bits,xyz,12);edit.q=q;
 assert(!enter(&c,2,&q,sizeof(q),&edit.q));
 inController=1;
 assert(!ActorMapEyeRead(&r->lease,750,&c.eye,0));
 sessionQueries(1);
 assert(enter(&c,2,&q,sizeof(q),&edit.q)&&c.eye.partial==2);
 savedFrame=*f;before=*r;
 inController=0;inBucket=1;
 assert(!ActorLookFence(&c)&&!ActorMapLookCommand(&c,&edit,NULL,0)&&!memcmp(&before,r,sizeof(before)));
 inBucket=0;inController=1;
 assert(ActorLookFence(&c)&&ActorMapLookCommand(&c,&edit,NULL,0));
 assert(r->revision==before.revision+1&&!memcmp(&savedFrame,f,sizeof(savedFrame)));
 cod1ActorLookOperation.busy=0;
 for(k=1;k<=GSC_ACTOR_LOOK_MELEE;k++){
  int ok=k==GSC_ACTOR_LOOK_TARGET||k==GSC_ACTOR_LOOK_YAW_LIMITS||k==GSC_ACTOR_LOOK_STOP;
  q.method=k;edit.q=q;
  assert(enter(&c,2,&q,sizeof(q),&edit.q)==ok);
  cod1ActorLookOperation.busy=0;
 }
 puts("PASS controller note look edit, wake replacement, no pose or weapon query through a state-only clock");
 inController=2;
 for(k=1;k<=GSC_ACTOR_LOOK_MELEE;k++){
  q.method=k;edit.q=q;
  const int stateOnly=k==GSC_ACTOR_LOOK_TARGET||k==GSC_ACTOR_LOOK_STOP;
  assert(enter(&c,2,&q,sizeof(q),&edit.q)==(k==GSC_ACTOR_LOOK_SHOOT||stateOnly));
  if(stateOnly){
   savedFrame=*f;before=*r;
   assert(c.eye.partial==(k==GSC_ACTOR_LOOK_TARGET?C1_EYE_NOTE_SCRIPT_TARGET:C1_EYE_NOTE_SCRIPT_STOP));
   assert(ActorLookFence(&c));
   inController=1;
   assert(!ActorLookFence(&c)&&!ActorMapLookCommand(&c,&edit,NULL,0)&&!memcmp(&before,r,sizeof(before)));
   inController=2;
   assert(ActorLookFence(&c)&&ActorMapLookCommand(&c,&edit,NULL,0));
   assert(r->revision==before.revision+1&&!memcmp(&savedFrame,f,sizeof(savedFrame)));
   assert(before.nodes==r->nodes&&clock->tick==700&&cod1ActorXAnim[1].tree.revision==41);
   memcpy(&state,r->lookCells,sizeof(state));
   assert(state.active==(k==GSC_ACTOR_LOOK_TARGET)&&C1AL14_StateValid(&state));
  }
  if(k==GSC_ACTOR_LOOK_SHOOT){
   assert(c.eye.partial==3&&ActorLookFence(&c));
   inController=1;assert(!ActorLookFence(&c));inController=2;
  }
  cod1ActorLookOperation.busy=0;
 }
 puts("PASS distinct scripted target, stop and weapon notes isolated from combat look");
 printf("PASS previous INIT trigger, four state edits, %d refusals, cancellation, read-only Eye/Tag isolation\n",refused);
 return 0;
}
"""


def initial_request(source):
    start = source.index("static int ActorSessionLookRequest(")
    end = source.index("\n}", source.index("static int ActorLookCommandRead(", start))
    return source[start:end + 2] + "\n"


def command_fixture(source, reader):
    def section(start, end):
        a = source.index(start)
        return source[a:source.index(end, a)]

    prefix = FIXTURE.split("/* reader */")[0].replace(
        "static struct { cod1ActorLease_t lease; uint64_t revision; } cod1GenericActors[2];",
        """typedef struct {cod1ActorLease_t lease;uint64_t revision,runtime,catalog;
 int used,detachedMG,tick;uint32_t lookCells[16];struct {float currentWeight;}*nodes;
} C1GARecord;
static C1GARecord cod1GenericActors[2];""")
    functions = "".join((
        initial_request(source),
        section("static int ActorLookScope(", "/* The readonly unmounted sampler"),
        section("static int ActorLookBeginScope(", "static int ActorLookBeginSelected("),
        section("typedef struct {GscActorLookRequest q;float eye[3]", "/* Original5EA40"),
        section("static int ActorMapLookCommand(", "/* A cover MAIN"),
    ))
    unused = "static int ActorMapShotTargetCurrent(C1ALCall*c){assert(0);return 0;}\n"
    unused += "#define ActorMapShotTargetRead(...) (assert(0),0)\n"
    return prefix + reader + unused + COMMAND.replace("/* command functions */", functions)


TIME = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum {GSC_SPATIAL_IS_TOUCHING=1,GSC_SPATIAL_GET_EYE,GSC_SPATIAL_STANDING_NODE};
enum {GSC_SESSION_RUNNING=1};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {GscEntityRef receiver,other;int kind,now_ms;} GscSpatialNativeRequest;
typedef struct {int kind,value;} GscSpatialNativeResult;
enum {TASK_DEAD=2,MAX_FRAMES=64,V_ENTITY=3};
typedef struct {int kind;GscEntityRef entity;} Self;
typedef struct {uint64_t serial;int status,context_retired,depth;
 struct {int current;uint64_t serial;GscEntityRef owner;} certificate;
 struct {uint64_t serial;} returned_body;Self initial_self;struct {Self self;} frames[MAX_FRAMES];} Task;
static int state_ref_equal(const GscEntityRef*a,const GscEntityRef*b){
 return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
typedef struct {
 int entity_method_busy,spatial_natives_enabled,map_actor_look_enabled,now_ms;
 char error[1];Task*executing_task;struct {void*user;}spatial_natives;
} GscRuntime;
static GscRuntime runtime;
static Task running,other;
typedef struct {
 GscRuntime*runtime;
 struct {int64_t origin_host_ms,last_host_ms,logical_ms;int state;uint64_t session_id;} view;
 int busy,abort_requested,spatial_natives_enabled,map_actor_program_enabled,map_actor_look_enabled;
 struct {void*user;int(*invoke)(void*,const GscSpatialNativeRequest*,GscSpatialNativeResult*,
                               char*,size_t,int(*)(void*),void*);}spatial_natives;
} GscSession;
static int session_reject(char*error,size_t n,const char*reason){
 snprintf(error,n,"%s",reason);return 0;
}
static GscSession s;
static int fault,active,delivered,calls,checks,callbacks;
static int player_native_current(void*v){
 if(fault==18&&!callbacks++)runtime.executing_task=&other;
 return v==&runtime&&active;
}
/* production clock */
static int host(void*v,const GscSpatialNativeRequest*q,GscSpatialNativeResult*out,
                char*error,size_t cap,int(*current)(void*),void*context){
 assert(v==&s&&current(context));calls++;delivered=q->now_ms;
 if(q->kind==GSC_SPATIAL_GET_EYE&&s.map_actor_look_enabled&&s.map_actor_program_enabled){
  GscSpatialNativeRequest copy=*q;
  assert(MapSessionEyeReceiver(q,delivered,current,context));
  assert(!MapSessionEyeReceiver(&copy,delivered,current,context));
  assert(!MapSessionEyeReceiver(q,delivered-1,current,context));
  assert(!MapSessionEyeReceiver(q,delivered,session_player_current,context));
  assert(!MapSessionOwnEyeReceiver(q,delivered,100,current,context));
  assert(!MapSessionOwnEyeReceiver(&copy,delivered,99,current,context));
  assert(MapSessionOwnEyeReceiver(q,delivered,99,current,context));
#define NO_SELF(field,value) do{unsigned char save[sizeof(field)];memcpy(save,&(field),sizeof(field)); \
  (field)=(value);assert(!MapSessionOwnEyeReceiver(q,delivered,99,current,context)); \
  memcpy(&(field),save,sizeof(field));}while(0)
  NO_SELF(running.certificate.current,0);NO_SELF(running.certificate.serial,100);
  NO_SELF(running.certificate.owner.generation,5);NO_SELF(running.returned_body.serial,99);
  NO_SELF(running.initial_self.kind,0);NO_SELF(running.initial_self.entity.epoch,20);
  NO_SELF(running.frames[2].self.kind,0);NO_SELF(running.frames[2].self.entity.slot,164);
  NO_SELF(running.depth,2);NO_SELF(running.context_retired,1);
#undef NO_SELF
 }else assert(!MapSessionEyeReceiver(q,delivered,current,context));
 out->kind=q->kind;out->value=1;
 switch(fault){
 case 1:return 0;
 case 2:s.view.origin_host_ms++;break;
 case 3:s.view.last_host_ms++;break;
 case 4:s.view.logical_ms++;break;
 case 5:s.view.session_id++;break;
 case 6:s.map_actor_look_enabled=0;break;
 case 7:s.map_actor_program_enabled=0;break;
 case 8:s.abort_requested=1;break;
 case 9:active=0;break;
 case 10:((GscSpatialNativeRequest*)q)->now_ms++;break;
 case 11:runtime.executing_task=&other;break;
 case 12:running.context_retired=1;break;
 case 13:running.status=TASK_DEAD;break;
 case 14:running.depth=0;break;
 case 15:runtime.entity_method_busy=0;break;
 case 16:((GscSpatialNativeRequest*)q)->receiver.generation++;break;
 case 17:runtime.spatial_natives.user=NULL;break;
 }
 if(fault>=11&&fault<=17)assert(!MapSessionEyeReceiver(q,delivered,current,context));
 return 1;
}
static void check(int kind,int mode,int logical,int64_t origin,int64_t game,int64_t vm,
                  int failure,int expected,int time){
 GscSpatialNativeRequest q={{19,165,4},{0},kind,logical},saved=q;
 GscSpatialNativeResult result={7,19};
 char error[128]={0};
 memset(&s,0,sizeof(s));
 memset(&runtime,0,sizeof(runtime));
 running=(Task){17,1,0,3};
 running.certificate.current=1;running.certificate.serial=99;running.certificate.owner=q.receiver;
 running.initial_self=running.frames[2].self=(Self){V_ENTITY,q.receiver};
 other=running;++other.serial;
 s.runtime=&runtime;runtime.executing_task=&running;runtime.now_ms=logical;
 runtime.entity_method_busy=runtime.spatial_natives_enabled=runtime.map_actor_look_enabled=1;
 runtime.spatial_natives.user=&s;callbacks=0;
 s.view.state=GSC_SESSION_RUNNING;s.view.session_id=12;
 s.view.origin_host_ms=origin;s.view.logical_ms=vm;s.view.last_host_ms=game;
 s.map_actor_program_enabled=!!(mode&1);s.map_actor_look_enabled=!!(mode&2);
 s.spatial_natives_enabled=s.busy=active=1;s.spatial_natives.user=&s;s.spatial_natives.invoke=host;
 calls=0;delivered=-1;fault=failure;
 assert(session_spatial_native(&s,&q,&result,error,sizeof(error),player_native_current,&runtime)==expected);
 assert(!memcmp(&q,&saved,sizeof(saved))&&delivered==time&&calls==(time!=-1));
 assert(result.kind==(expected?kind:7)&&result.value==(expected?1:19));checks++;
}
int main(void){
 int k,i;
 for(k=2;k<=3;k++){
  for(i=0;i<4;i++)check(k,i,23600,1150,24750,23600,0,1,i==3?24750:23600);
  for(i=1;i<=10;i++)check(k,3,23600,1150,24750,23600,i,0,24750);
  check(k,3,0,1150,1150,0,0,1,1150);
  check(k,3,40,0,40,40,0,1,40);
  check(k,3,40,-1,39,40,0,0,-1);
  check(k,3,-1,1150,1149,-1,0,0,-1);
  check(k,3,40,INT32_MAX-40,INT32_MAX,40,0,1,INT32_MAX);
  check(k,3,40,INT32_MAX-39,INT32_MAX+1LL,40,0,0,-1);
  check(k,3,40,1150,1191,40,0,0,-1);
  check(k,3,40,1150,1190,41,0,0,-1);
 }
 check(1,3,23600,1150,24750,23600,0,1,23600);
 for(i=11;i<=18;i++)check(2,3,23600,1150,24750,23600,i,0,i==18?-1:24750);
 printf("PASS spatial clock cases=%d\n",checks);
 return 0;
}
"""

def time_fixture():
    session = (HOST.parent.parent / "cod1_gsc/gsc_session.c").read_text(encoding="utf-8")
    player = (HOST.parent.parent / "cod1_gsc/gsc_vm_player_natives.inc").read_text(encoding="utf-8")
    clock = (ROOT / "src/game/cod1_gsc/gsc_session_r232_actor_animations.inc").read_text(encoding="utf-8")

    def function(text, signature):
        p = text.index(signature)
        return text[p:text.index("\n}", p) + 2] + "\n"

    return TIME.replace("/* production clock */", "".join((
        function(clock, "static int r243_command_host_time("),
        function(session, "typedef struct {GscSession *session;uint64_t id;int (*current)(void *);void *context;} SessionPlayerLease;"),
        function(player, "uint64_t GscVMMapEyeTask("),
        function(player, "int GscVMMapEyeSelf("),
        session[session.index("extern uint64_t GscVMMapEyeTask("):session.index("static int session_spatial_native(")],
        function(session, "static int session_spatial_native("),
    )))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = HOST.read_text(encoding="utf-8")
    ready = (ROOT / "src/game/gsc_host/g_cod1_actor_map_ready.inc").read_text(encoding="utf-8")
    clock = ready.index("static int ActorMapDeathLookLease(")
    start = source.index("/* The map owns a separate sparse graph.")
    end = source.index("static int ActorMapLookFrameCurrent(void*);", start)
    reader = source[start:end]
    fixture = FIXTURE.replace("/* reader */", reader)
    fixture = fixture.replace("/* initial request */", initial_request(source))
    select = HOST.with_name("g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    a = select.index("static int ActorMapSuppressedDeath(")
    b = source.index("static int ActorMapShotTargetRead(")
    fixture = fixture.replace("/* falling target */", select[a:select.index("\n}", a) + 2] + "\n" +
                              source[b:source.index("static int ActorMapOpponentPrior(", b)])
    fixture = fixture.replace("/* death clock */", ready[clock:ready.index("\n}", clock) + 2])
    start = source.index("static int ActorMapTagName(")
    end = source.index("static int ActorLookBeginScope(", start)
    fixture = fixture.replace("/* tag */", source[start:end])
    a = source.index("static int ActorDeathTagRead(")
    fixture = fixture.replace("/* death tag */", source[a:source.index("\n}", a) + 2])
    a = source.index("static int ActorMapDeathHeadLease(")
    fixture = fixture.replace("/* head */", source[a:source.index("\n}", a) + 2])
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    a = source.index("static int ActorMapPendingMuzzle(")
    fixture = fixture.replace("/* look lease */", source[a:source.index("\n}", a) + 2] + "\n/* look lease */")
    a = source.index("static int ActorMapPendingLook(")
    eye = source[source.index("static int ActorMapPendingEye("):source.index("static int ActorMapPendingQuery(")]
    turn = (ROOT / "src/game/gsc_host/g_cod1_turret_map_think.inc").read_text(encoding="utf-8")
    pos = turn.index("} C1TTargetRead;")
    receiver = "typedef struct {int now;} C1TMapTurn;\n"
    # No mount request is active in this fixture. turret_use exercises the live request.
    receiver += "#define TurretUseEyeReceiver(...) 0\n"
    receiver += turn[turn.rindex("typedef struct {", 0, pos):turn.index("static int TurretTurnTargetCurrent(", pos)]
    # Choosing the read mode must never reenter the surrounding turn.
    receiver += "static int TurretTurnTargetCurrent(void*p){assert(0);return 0;}\n"
    pos = turn.index("static int TurretTurnEyeReceiver(")
    receiver += turn[pos:turn.index("\n}", pos) + 2] + "\n"
    fixture = fixture.replace("/* look lease */", receiver + eye + "/* look lease */")
    fixture = fixture.replace("/* look lease */", source[a:source.index("\n}", a) + 2] + "\n/* look lease */")
    a = source.index("static int ActorMapOpponentLease(")
    fixture = fixture.replace("/* look lease */", source[a:source.index("\n}", a) + 2] + "\n/* look lease */")
    session = (HOST.parent.parent / "cod1_gsc/gsc_session_map_actor_look.inc").read_text(encoding="utf-8")
    a = session.index("int MapSessionActiveAim(")
    fixture = fixture.replace("/* active aim */", session[a:session.index("\n}", a) + 2])
    a = source.index("static int ActorMapPendingAimRead(")
    b = source.index("static int ActorLookAllocation(", a)
    fixture = fixture.replace("/* look lease */", source[a:source.index("\n}", b) + 2])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        for name, code in (("eye", fixture), ("init_look", command_fixture(source, reader)),
                           ("clock", time_fixture())):
            (path / (name + ".c")).write_text(code, encoding="utf-8")
            subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3",
                            "/I" + str(ROOT / "src/game"), *flags, name + ".c",
                            "/link", "/incremental:no"], cwd=path, check=True)
            subprocess.run([path / (name + ".exe")], cwd=path, check=True)


if __name__ == "__main__":
    main()
