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
} C1FaceFrame;
typedef struct {
 uint64_t actorSerial,revision,runtime,catalog,initTask,selectionSerial,lastSelectionFrame;
 int currentSource,initialized,entered,invalid,entered_ms;
} cod1ActorScriptedController_t;
typedef struct {
 int selected,alive,initialized,nativeDataInitialized,dataInitialized;
 cod1ActorScriptedController_t scriptedController;
 struct {uint64_t frame;}mapPath;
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
int G_Cod1GscMapPathPartial(const cod1ActorLease_t*l,uint64_t identity,uint64_t frame){
 return inBucket&&l->actorIndex==1&&l->serial==19&&identity==8&&frame==9;
}
/* reader */
typedef struct {
 int (*current)(void*);void*context;int scripted,jumper;
 const GscEntityRef*borrowed;const C1ActorPoseRead*poseRead;
 int now;char copiedName[32];cod1ActorLease_t lease;
 uint64_t treeOwnerIdentity;struct { uint64_t revision; } genericBefore;
 int sourcePose;uint64_t sourceRevision;
} C1FActorTagCall;
static int ActorLookScope(C1ALCall*c){return ActorMapEyeRead(&c->lease,c->now,&c->eye,1);}
static int ActorLookFence(void*p){return ActorLookScope(p);}
enum { GSC_ACTOR_LOOK_TAG_ORIGIN=1,GSC_ACTOR_LOOK_TAG_ANGLES,GSC_ACTOR_LOOK_CAN_SHOOT,GSC_ACTOR_LOOK_SHOOT,GSC_ACTOR_LOOK_AIM_AT_POS,GSC_ACTOR_LOOK_MELEE,GSC_ACTOR_LOOK_MAY_MOVE,GSC_ACTOR_LOOK_STOP };
typedef struct {int method;char tag[24];GscEntityRef entity;int now_ms;} GscActorLookRequest;
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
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
enum {GSC_MAP_DEATH=9};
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
enum {GSC_SPATIAL_GET_EYE=2,C1_POSE_DEATH_SIGHT=2};
typedef struct {GscEntityRef receiver,other;int kind,now_ms;} GscSpatialNativeRequest;
static GscSpatialNativeRequest mapped;
/* Pending-eye selection compares callback identities. It must not
 * invoke the blast owner recursively while selecting the lease. */
static int ActorBlastEyeCurrent(void*p){assert(0);return 0;}
static int MapSessionEyeReceiver(const GscSpatialNativeRequest*q,int now,int(*current)(void*),void*ctx){
 return q==&mapped&&now==250&&current==SessionShot&&ctx==&mapped;
}
static int ActorGoalLease(const GscEntityRef*e,cod1ActorLease_t*l){++normalReads;return live;}
static int ActorMapDeathPoseLease(const GscEntityRef*e,cod1ActorLease_t*l){++deathReads;return !live;}
static int attached;
static int ActorFireEyeCurrent(void*p){return p==&attached;}
static int ActorMapDeathSightLease(const GscEntityRef*e,cod1ActorLease_t*l){
 if(!attached||live)return 0;
 *l=cod1GenericActors[1].lease;return 1;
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
  NO_HEAD(shot.method,GSC_ACTOR_LOOK_MELEE);NO_HEAD(shot.tag[0],'A');NO_HEAD(shot.now_ms,249);
  NO_HEAD(c.current,SessionShot);NO_HEAD(c.mapEye,4);NO_HEAD(c.bytes,1);
  NO_HEAD(f->poisoned,1);NO_HEAD(f->identity,11);NO_HEAD(cod1ActorXAnim[1].tree.revision,47);
  receipt.pendingMuzzle=C1_POSE_DEATH_SIGHT;
  c.poseRead=t.poseRead=&receipt;
  assert(!ActorMapDeathHeadLease(&t));
  f->tick=200;f->gameFrame=4;assert(ActorMapEyeRead(&c.lease,250,&c.eye,0));
  assert(ActorMapDeathHeadLease(&t));NO_HEAD(receipt.pendingMuzzle,1);NO_HEAD(t.poseRead,NULL);
  c.poseRead=t.poseRead=NULL;assert(!ActorMapDeathHeadLease(&t));
  f->tick=250;f->gameFrame=5;c.eye=saved;
  c.mapEye=5;c.current=ActorMapLookFrameCurrent;c.bytes=sizeof(c.entity);c.source=c.copy=&c.entity;
  assert(ActorMapDeathHeadLease(&t));NO_HEAD(c.current,SessionShot);NO_HEAD(c.bytes,1);
  c.mapEye=1;c.current=SessionShot;c.ctx=&mapped;
  spatial=mapped;c.source=&mapped;c.copy=&spatial;c.bytes=sizeof(mapped);
  assert(ActorMapDeathHeadLease(&t));NO_HEAD(c.current,ActorBlastEyeCurrent);NO_HEAD(c.ctx,&spatial);
  NO_HEAD(spatial.receiver.generation,15);NO_HEAD(attached,0);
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
enum {TASK_DEAD=2,MAX_FRAMES=64};
typedef struct {uint64_t serial;int status,context_retired,depth;} Task;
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
 running=(Task){17,1,0,3};other=running;++other.serial;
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
    fixture = FIXTURE.replace("/* reader */", source[start:end])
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
        for name, code in (("eye", fixture), ("clock", time_fixture())):
            (path / (name + ".c")).write_text(code, encoding="utf-8")
            subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3",
                            *flags, name + ".c", "/link", "/incremental:no"], cwd=path, check=True)
            subprocess.run([path / (name + ".exe")], cwd=path, check=True)


if __name__ == "__main__":
    main()
