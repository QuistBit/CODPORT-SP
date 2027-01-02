"""Exercise the pending muzzle across validation, host time and prior pose reads."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

FIXTURE = r"""
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "g_cod1_actor_read_phase.h"

typedef struct { uint64_t epoch; unsigned slot,generation; } GscEntityRef;
typedef struct { GscEntityRef entity; unsigned actorIndex,serial; } cod1ActorLease_t;
typedef struct { int method,now_ms; GscEntityRef entity; uint64_t runtime_identity,catalog_identity;char tag[24]; } GscActorLookRequest;
typedef struct { GscEntityRef receiver,other;int kind,now_ms; } GscSpatialNativeRequest;
enum {GSC_SPATIAL_GET_EYE=2,GSC_ACTOR_LOOK_TAG_ORIGIN=7,GSC_ACTOR_LOOK_TAG_ANGLES=8};
typedef struct { int map_actor_look_enabled; } GscRuntime;
typedef struct { int context_retired; } Task;
typedef struct {
 const GscRuntime *runtime;
 int checking;
 const GscActorLookRequest *melee;
 int shot,delivering,now;
 const GscActorLookRequest *expected;
 const Task *task;
 uint64_t instance,catalog;
 GscEntityRef entity;
 const GscActorLookRequest *move,*stop;
} R232ActorLookLease;
typedef struct {
 int checking;
 const GscActorLookRequest*borrowed;
 int hostNow;
 GscEntityRef forwardedOwner;
 const GscRuntime *r;
 const GscEntityRef *input;
 int (*current)(void*);
 void *context;
 GscActorLookRequest q;
} SessionMapActorLookLease;
enum {GSC_ACTOR_LOOK_CAN_SHOOT=1,GSC_ACTOR_LOOK_SHOOT=2,GSC_ACTOR_LOOK_MELEE=3,GSC_ACTOR_LOOK_MAY_MOVE=4,GSC_ACTOR_LOOK_STOP=5};
static int vmScope=1,sessionScope=1;
static int actor_look_scope(const R232ActorLookLease*l){return l->task&&vmScope;}
static int session_map_actor_look_scope(const SessionMapActorLookLease*l){return sessionScope;}
static int actor_look_current(void*p){return p==&vmScope;}
static int session_map_actor_look_current(void*p){return p==&sessionScope;}
/* validation */

typedef struct {uint64_t ownerIdentity;} Notes;
typedef struct {
 cod1ActorLease_t lease;
 int used,tick,nodes,names;
 uint64_t runtime,catalog,revision;
 const Notes*notify;
} C1GARecord;
typedef struct {
 cod1ActorLease_t lease;
 int selected,open,poisoned,count,tick,gameFrame,scripted,done,suppressed,nextNote;
 uint64_t runtime,catalog,identity,frame;
} C1FaceFrame;
/* selected pose type */
static struct {int time,framenum;} level={650,13};
static uint64_t cod1EntityEpoch=19;
enum {COD1_SPATIAL_ACTOR_CONTENTS=0x4000,COD1_ACTOR_CAPACITY=1,GSC_MAP_DEATH=17};
typedef struct {
 uint64_t runtime,catalog,actorSerial,selectionSerial,lastSelectionFrame;
 int entered,invalid,force250,resumed4,currentSource;
}cod1ActorScriptedController_t;
typedef struct {
 int alive;
 struct {int mounted,currentStack[2];GscEntityRef occupiedGun;}turretMount;
 struct {uint64_t frame;}mapPath;
 struct {int linked,busy;}spatial;
 struct {struct {uint32_t nativeContents;}entity;}nativeData;
 uint64_t serial;
 GscEntityRef owner;
 cod1ActorScriptedController_t scriptedController;
}cod1ActorRecord_t;
static int ActorMapDeathSource(const cod1ActorRecord_t*a){
 return !a->alive&&a->turretMount.currentStack[0]==6&&a->scriptedController.currentSource==GSC_MAP_DEATH;
}
static cod1ActorRecord_t cod1Actors[1];
static int physical;
static int ActorMapMountedPhysical(const cod1ActorLease_t*l){return l&&l->serial==33&&physical;}
static C1GARecord cod1GenericActors[1];
static C1FaceFrame cod1FaceFrames[1];
static cod1ActorReadPhase_t phase;
static int pending=1,validPhase=1;
static int GscOwner(const GscEntityRef*e,cod1ActorLease_t*l){
 *l=cod1GenericActors[0].lease;
 return !memcmp(e,&l->entity,sizeof(*e));
}
static int ActorGoalLease(const GscEntityRef*e,cod1ActorLease_t*l){
 return cod1Actors->alive&&GscOwner(e,l);
}
static int ActorMapPendingTagLease(const GscEntityRef*e,cod1ActorLease_t*l){
 return pending&&!cod1Actors->alive&&GscOwner(e,l);
}
int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*out){*out=phase;return validPhase;}
static int ActorGenericReadOwnerCurrent(const C1GARecord*g,const C1GARecord*h,uint64_t id){
 return !memcmp(g,h,sizeof(*g))&&g->notify->ownerIdentity==id;
}
static int sight,blend,body=1;
static int collisionBucket;
static int G_Cod1GscMapPathPartial(const cod1ActorLease_t*l,uint64_t identity,uint64_t frame){
 return collisionBucket&&identity==cod1FaceFrames->identity&&frame==10&&!memcmp(l,&cod1FaceFrames->lease,sizeof(*l));
}
static int ActorMapFallingLease(const GscEntityRef*e,cod1ActorLease_t*l,int physical){
 return (physical?body:sight)&&!cod1Actors->alive&&GscOwner(e,l);
}
static int ActorMapDeathBlendLease(const GscEntityRef*e,cod1ActorLease_t*l){
 return blend&&!cod1Actors->alive&&GscOwner(e,l);
}
static int ActorMapDeathSightLease(const GscEntityRef*e,cod1ActorLease_t*l){
 return sight&&!cod1Actors->alive&&GscOwner(e,l);
}
static int ownEye,ownTask;
static int ActorMapDeathSelfLease(const GscEntityRef*e,cod1ActorLease_t*l){
 return ownEye&&!cod1Actors->alive&&GscOwner(e,l);
}
#define C1_ACTOR_MAP_MUZZLE
#include "gsc_host/g_cod1_actor_pose_read.inc"
#undef C1_ACTOR_MAP_MUZZLE
typedef struct {
 int mapEye,mapCommand,now;
 const void*source,*copy;
 size_t bytes;
 GscEntityRef entity;
 cod1ActorLease_t lease;
 int(*current)(void*);
 void*ctx;
 const C1ActorPoseRead*poseRead;
} C1ALCall;
static struct {const void*readStage;size_t readBytes;}cod1ActorLookOperation;
static int ActorFaceClockSelected(unsigned i){return i==0;}
static int ActorLookScope(C1ALCall*c){return c->now==level.time;}
static int ActorLookPreparePose(C1ALCall*c){return 0;}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
enum {GSC_ACTOR_ANIMATION_FLAGGED_RESTART=6};
typedef struct {int method;GscEntityRef entity;} FaceRequest;
typedef struct {cod1ActorLease_t lease;const FaceRequest*q;int now;} C1ActorMapCommand;
/* face restart */
static int death;
static int ActorBlastEyeCurrent(void*ctx){return ctx!=NULL&&death;}
static int ActorMapDeathPoseLease(const GscEntityRef*e,cod1ActorLease_t*l){
 return death&&!pending&&!cod1Actors->alive&&GscOwner(e,l);
}
static int MapSessionLookCaller(int(*current)(void*)){return current==session_map_actor_look_current;}
static int MapSessionEyeReceiver(const GscSpatialNativeRequest*q,int now,int(*current)(void*),void*ctx){
 return q==ctx&&current==actor_look_current&&now==650;
}
static int MapSessionOwnEyeReceiver(const GscSpatialNativeRequest*q,int now,uint64_t serial,int(*current)(void*),void*ctx){
 return ownTask&&serial==33&&MapSessionEyeReceiver(q,now,current,ctx);
}
/* damage pose */
/* query */

int main(void){
 const GscEntityRef ref={19,165,4};
 GscActorLookRequest q={GSC_ACTOR_LOOK_CAN_SHOOT,500,{19,165,4},125,22};
 GscRuntime r={1};Task t={0};
 R232ActorLookLease vm={&r,0,0,0,0,500,&q,&t,125,22,{19,165,4}};
 SessionMapActorLookLease session={0,0,650,{19,165,4},&r,&ref,actor_look_current,&vm};
 const GscEntityRef*input=&session.forwardedOwner;
 unsigned count=0;
#define VALID() MapSessionPendingLookReceiver(input,NULL,650,session_map_actor_look_current,&session)
#define FAIL(x,value,test) do{unsigned char b[sizeof(x)];memcpy(b,&(x),sizeof(x));(x)=(value);assert(!(test));memcpy(&(x),b,sizeof(x));assert(test);++count;}while(0)
 assert(VALID());
 assert(!MapSessionPendingLookReceiver(&ref,NULL,650,session_map_actor_look_current,&session));
 assert(!MapSessionPendingLookReceiver(input,NULL,650,actor_look_current,&session));
 assert(!MapSessionPendingLookReceiver(input,NULL,500,session_map_actor_look_current,&session));
 FAIL(session.checking,1,VALID());FAIL(session.borrowed,&q,VALID());FAIL(sessionScope,0,VALID());
 FAIL(session.current,session_map_actor_look_current,VALID());FAIL(session.r,NULL,VALID());
 FAIL(vmScope,0,VALID());FAIL(vm.checking,1,VALID());FAIL(vm.expected,NULL,VALID());
 FAIL(vm.melee,&q,VALID());FAIL(vm.shot,1,VALID());FAIL(vm.delivering,1,VALID());
 FAIL(vm.entity.generation,3,VALID());FAIL(vm.catalog,13,VALID());FAIL(vm.instance,122,VALID());
 FAIL(vm.now,650,VALID());FAIL(vm.runtime,NULL,VALID());FAIL(vm.task,NULL,VALID());
 FAIL(t.context_retired,1,VALID());FAIL(r.map_actor_look_enabled,0,VALID());
 q.method=GSC_ACTOR_LOOK_MELEE;assert(VALID());FAIL(q.entity.generation,5,VALID());
 FAIL(q.method,GSC_ACTOR_LOOK_TAG_ANGLES,VALID());
 q.method=GSC_ACTOR_LOOK_STOP;assert(VALID()==GSC_ACTOR_LOOK_STOP);
 {
  GscActorLookRequest stop=q;
  session.borrowed=vm.stop=&stop;session.input=&stop.entity;
  session.q=stop;session.q.now_ms=650;
#define FINISH() MapSessionPendingLookReceiver(&session.q.entity,&session.q,650,session_map_actor_look_current,&session)
  assert(!VALID()&&FINISH()==GSC_ACTOR_LOOK_STOP);
  FAIL(session.borrowed,&q,FINISH());FAIL(session.input,&ref,FINISH());
  FAIL(session.q.now_ms,500,FINISH());FAIL(session.q.entity.generation,3,FINISH());
  FAIL(session.q.method,GSC_ACTOR_LOOK_MAY_MOVE,FINISH());FAIL(vm.stop,NULL,FINISH());
  FAIL(vm.move,&stop,FINISH());FAIL(vm.melee,&stop,FINISH());FAIL(vm.shot,1,FINISH());
  FAIL(vm.stop,&q,FINISH());FAIL(vm.delivering,1,FINISH());FAIL(vm.expected,NULL,FINISH());
  FAIL(stop.entity.generation,3,FINISH());FAIL(stop.now_ms,650,FINISH());
  FAIL(t.context_retired,1,FINISH());FAIL(sessionScope,0,FINISH());FAIL(vmScope,0,FINISH());
  session.borrowed=vm.stop=NULL;session.input=&ref;
#undef FINISH
 }
 q.method=GSC_ACTOR_LOOK_MAY_MOVE;assert(VALID()==GSC_ACTOR_LOOK_MAY_MOVE);
 {
  GscActorLookRequest step=q;
  session.borrowed=vm.move=&step;session.input=&step.entity;
  session.q=step;session.q.now_ms=650;
#define MOVE() MapSessionPendingLookReceiver(&session.q.entity,&session.q,650,session_map_actor_look_current,&session)
  assert(!VALID()&&MOVE());
  assert(!MapSessionPendingLookReceiver(&step.entity,&step,650,session_map_actor_look_current,&session));
  FAIL(session.borrowed,&q,MOVE());FAIL(session.input,&ref,MOVE());
  FAIL(session.q.now_ms,500,MOVE());FAIL(session.q.entity.generation,5,MOVE());
  FAIL(session.q.method,GSC_ACTOR_LOOK_SHOOT,MOVE());FAIL(vm.move,NULL,MOVE());
  FAIL(vm.stop,&step,MOVE());FAIL(vm.move,&q,MOVE());FAIL(vm.shot,1,MOVE());FAIL(step.now_ms,650,MOVE());
  FAIL(t.context_retired,1,MOVE());FAIL(sessionScope,0,MOVE());FAIL(vmScope,0,MOVE());
  session.borrowed=vm.move=NULL;session.input=&ref;
#undef MOVE
 }
 q.method=GSC_ACTOR_LOOK_SHOOT;assert(VALID());q.now_ms=650;
 {
  Notes notes={6};
  C1ActorPoseRead read={0};
  C1ALCall call={0};
  C1GARecord*g=cod1GenericActors;C1FaceFrame*f=cod1FaceFrames;
  g->lease.entity=ref;g->lease.serial=33;
  g->used=g->nodes=g->names=1;g->notify=&notes;g->tick=600;
  g->catalog=22;g->runtime=125;g->revision=68;
  f->lease=g->lease;f->selected=f->scripted=1;f->tick=600;f->gameFrame=12;
  f->runtime=125;f->catalog=22;f->identity=6;f->frame=9;
  phase.epoch=19;phase.generation=10;phase.now=650;phase.previousTime=600;phase.gameFrame=13;
  call.lease=g->lease;call.mapEye=2;call.bytes=sizeof(q);call.now=650;call.entity=ref;call.copy=&q;
  assert(!ActorPoseReadBegin(&ref,650,&read));
  assert(ActorLookPrepareQuery(&call,&read)&&call.poseRead==&read);
  assert(g->tick==600&&g->revision==68&&f->gameFrame==12&&f->frame==9);
#define CURRENT() ActorPoseReadAllowed(g,650,&read)
  {
   FaceRequest leaf={GSC_ACTOR_ANIMATION_FLAGGED_RESTART,ref};
   C1ActorMapCommand m={g->lease,&leaf,650};
   C1ActorPoseRead prior={0};
#define PRIOR() ActorMapFacePrior(&m,&prior)
#define VALID_FACE() ActorPoseReadAllowed(g,650,&prior)
   assert(PRIOR()&&VALID_FACE()&&prior.pendingMuzzle==1);
   FAIL(leaf.method,0,PRIOR());FAIL(leaf.entity.generation,5,PRIOR());FAIL(m.q,NULL,PRIOR());
   FAIL(m.lease.serial,34,PRIOR());FAIL(m.lease.actorIndex,1,PRIOR());FAIL(m.now,600,PRIOR());
   FAIL(phase.previousTime,550,PRIOR());FAIL(phase.generation,11,PRIOR());
   FAIL(f->open,1,PRIOR());FAIL(f->count,1,PRIOR());FAIL(f->poisoned,1,PRIOR());
   FAIL(pending,0,VALID_FACE());FAIL(cod1Actors->alive,1,VALID_FACE());
   FAIL(g->revision,69,VALID_FACE());FAIL(notes.ownerIdentity,8,VALID_FACE());
   pending=0;blend=sight=1;
   assert(!PRIOR()&&!VALID_FACE());
   blend=sight=0;cod1Actors->alive=1;
   assert(PRIOR()&&VALID_FACE()&&!prior.pendingMuzzle);
   pending=1;cod1Actors->alive=0;
   assert(!VALID_FACE()&&CURRENT());
   assert(g->revision==68&&g->tick==600&&f->gameFrame==12&&f->frame==9);
   puts("PASS timed face restart on outgoing and live pose, no selected death blend or sight");
#undef VALID_FACE
#undef PRIOR
  }
  assert(CURRENT());
  FAIL(pending,0,CURRENT());FAIL(cod1Actors->alive,1,CURRENT());FAIL(validPhase,0,CURRENT());
  FAIL(phase.previousTime,550,CURRENT());FAIL(phase.generation,11,CURRENT());
  FAIL(f->gameFrame,11,CURRENT());FAIL(f->frame,10,CURRENT());FAIL(f->poisoned,1,CURRENT());
  FAIL(f->open,1,CURRENT());FAIL(f->count,1,CURRENT());FAIL(f->identity,7,CURRENT());
  FAIL(g->lease.serial,34,CURRENT());FAIL(g->revision,69,CURRENT());FAIL(notes.ownerIdentity,8,CURRENT());
  call.poseRead=NULL;call.mapEye=0;assert(!ActorLookPrepareQuery(&call,&read));call.mapEye=2;
  q.method=GSC_ACTOR_LOOK_MELEE;assert(!ActorLookPrepareQuery(&call,&read));
  {
   C1ActorPoseRead prior=read;
   C1ALCall melee=call;
   GscActorLookRequest original=q,note;
   original.now_ms=500;note=original;
   vm.expected=&original;session.q=q;
   session.borrowed=vm.melee=&note;session.input=&note.entity;
   melee.source=&session.q;melee.current=session_map_actor_look_current;melee.ctx=&session;
#define NOTE() MapSessionPendingLookReceiver(&session.q.entity,&session.q,650,session_map_actor_look_current,&session)
#define SAMPLE() ActorLookPrepareQuery(&melee,&read)
   assert(!VALID()&&NOTE()&&SAMPLE()&&CURRENT()&&!memcmp(&prior,&read,sizeof(read)));
   FAIL(vm.stop,&note,SAMPLE());FAIL(vm.move,&note,SAMPLE());FAIL(vm.melee,NULL,SAMPLE());FAIL(vm.melee,&original,SAMPLE());
   FAIL(vm.shot,1,SAMPLE());FAIL(vm.delivering,1,SAMPLE());FAIL(vm.checking,1,SAMPLE());
   FAIL(vm.expected,NULL,SAMPLE());FAIL(vmScope,0,SAMPLE());FAIL(sessionScope,0,SAMPLE());
   FAIL(t.context_retired,1,SAMPLE());FAIL(session.checking,1,SAMPLE());
   FAIL(note.entity.generation,5,SAMPLE());FAIL(note.catalog_identity,23,SAMPLE());
   FAIL(note.method,GSC_ACTOR_LOOK_MAY_MOVE,SAMPLE());FAIL(note.now_ms,650,SAMPLE());
   FAIL(original.runtime_identity,99,SAMPLE());FAIL(session.q.method,GSC_ACTOR_LOOK_MAY_MOVE,NOTE());
   FAIL(session.borrowed,&original,SAMPLE());FAIL(session.input,&ref,SAMPLE());
   FAIL(session.q.now_ms,500,SAMPLE());FAIL(session.q.entity.generation,5,SAMPLE());
   FAIL(melee.copy,NULL,SAMPLE());FAIL(melee.source,&q,SAMPLE());FAIL(melee.mapCommand,1,SAMPLE());
   FAIL(melee.mapEye,1,SAMPLE());FAIL(melee.current,actor_look_current,SAMPLE());
   FAIL(melee.lease.serial,34,SAMPLE());FAIL(phase.previousTime,550,SAMPLE());FAIL(pending,0,SAMPLE());
   assert(g->revision==68&&g->tick==600&&f->gameFrame==12&&f->frame==9);
   assert(!memcmp(&prior,&read,sizeof(read)));
   puts("PASS pending melee borrows the original note and previous pose, 30 stale or crossed inputs");
   vm.melee=session.borrowed=NULL;vm.expected=&q;session.input=&ref;
#undef SAMPLE
#undef NOTE
  }
  q.method=GSC_ACTOR_LOOK_MAY_MOVE;assert(!ActorLookPrepareQuery(&call,&read));
  q.method=GSC_ACTOR_LOOK_CAN_SHOOT;assert(ActorLookPrepareQuery(&call,&read)&&CURRENT());
  ++q.entity.generation;assert(!ActorLookPrepareQuery(&call,&read));--q.entity.generation;
  {
   C1ActorPoseRead muzzle=read;
   C1ALCall getter=call;
   GscActorLookRequest input;
   GscSpatialNativeRequest eye={ref,{0},GSC_SPATIAL_GET_EYE,650},copy=eye;
   q.method=GSC_ACTOR_LOOK_TAG_ORIGIN;memcpy(q.tag,"tag_flash",sizeof("tag_flash"));input=q;
   getter.current=session_map_actor_look_current;getter.source=&input;
#define PREPARE() ActorLookPrepareQuery(&getter,&read)
   assert(PREPARE()&&CURRENT()&&!memcmp(&muzzle,&read,sizeof(read)));
   FAIL(getter.current,actor_look_current,PREPARE());
   FAIL(getter.mapCommand,1,PREPARE());FAIL(getter.source,NULL,PREPARE());
   FAIL(getter.lease.serial,34,PREPARE());FAIL(input.entity.generation,5,PREPARE());
   FAIL(getter.entity.generation,5,PREPARE());FAIL(getter.mapEye,1,PREPARE());
   q.method=input.method=GSC_ACTOR_LOOK_TAG_ANGLES;assert(!PREPARE());
   q.method=input.method=GSC_ACTOR_LOOK_TAG_ORIGIN;
   q.tag[8]=input.tag[8]='x';assert(!PREPARE());
   q.tag[8]=input.tag[8]='h';assert(PREPARE());
   getter.source=getter.ctx=&eye;getter.copy=&copy;getter.current=actor_look_current;
   getter.bytes=sizeof(eye);getter.mapEye=1;
   assert(PREPARE()&&CURRENT()&&!memcmp(&muzzle,&read,sizeof(read)));
   FAIL(getter.source,&copy,PREPARE());FAIL(getter.ctx,&copy,PREPARE());
   FAIL(getter.mapCommand,1,PREPARE());FAIL(getter.current,session_map_actor_look_current,PREPARE());
   FAIL(copy.receiver.generation,5,PREPARE());FAIL(getter.lease.serial,34,PREPARE());
   FAIL(phase.previousTime,550,PREPARE());FAIL(pending,0,PREPARE());
   {
    cod1ActorLease_t checked;
    pending=0;death=1;
    assert(!ActorMapPendingEyeRead(&getter,&checked));
    ownEye=1;assert(!PREPARE());ownTask=1;
    assert(PREPARE()&&read.pendingMuzzle==C1_POSE_DEATH_SELF&&CURRENT());
    FAIL(ownEye,0,CURRENT());FAIL(ownTask,0,PREPARE());FAIL(getter.lease.serial,34,PREPARE());
    FAIL(copy.receiver.generation,5,PREPARE());FAIL(phase.previousTime,550,PREPARE());
    assert(!ActorMapDeathSightLease(&ref,&checked));
    ownEye=ownTask=0;
    sight=1;
    assert(ActorMapPendingEyeRead(&getter,&checked)==C1_POSE_DEATH_SIGHT);
    {
     C1TMapTurn turn={650};
     C1TTargetRead v={0},alias;
     C1ALCall orig=getter;
     v.turn=&turn;v.lease=getter.lease;v.eye=eye;v.falling=1;alias=v;
     getter.current=TurretTurnTargetCurrent;getter.ctx=&v;getter.source=&v.eye;
     assert(PREPARE()&&read.pendingMuzzle==C1_POSE_DEATH_SIGHT&&CURRENT());
     FAIL(getter.ctx,&alias,PREPARE());FAIL(getter.source,&copy,PREPARE());
     FAIL(v.lease.serial,34,PREPARE());FAIL(turn.now,649,PREPARE());FAIL(sight,0,PREPARE());
     getter=orig;
     puts("PASS prior pose turret HEAD uses only the issued attached death sight request");
    }
    assert(PREPARE()&&read.pendingMuzzle==C1_POSE_DEATH_SIGHT&&CURRENT());
    {
     const cod1ActorRecord_t saved=*cod1Actors;
     const C1FaceFrame frame=*f;
     death=0; /* The fresh pose is not available in this read phase. */
     cod1Actors->turretMount.currentStack[0]=6;
     cod1Actors->nativeData.entity.nativeContents=COD1_SPATIAL_ACTOR_CONTENTS;
     cod1Actors->spatial.linked=1;cod1Actors->mapPath.frame=f->frame;f->done=1;
     assert(!ActorMapDeathPoseLease(&ref,&checked)&&!ActorMapPendingTagLease(&ref,&checked));
#define HIT() (ActorMapDeathHitLease(&ref,&checked)&&!memcmp(&checked,&g->lease,sizeof(checked)))
#define BODY() (ActorMapPriorHitLease(&ref,&checked,&read)&&!memcmp(&checked,&g->lease,sizeof(checked)))
     assert(!BODY()&&HIT()); /* A sight read cannot authorize a physical borrow. */
     sight=0;
     assert(!ActorPoseReadAllowed(g,level.time,&read)&&HIT());
     assert(ActorPoseReadBeginMode(&ref,level.time,&read,C1_POSE_DEATH_HIT)&&BODY());
     assert(!ActorMapDeathSightLease(&ref,&checked));
     sight=1;
     assert(HIT()&&BODY());
     FAIL(read.pendingMuzzle,C1_POSE_DEATH_SIGHT,BODY());
     FAIL(body,0,HIT());FAIL(body,0,BODY());FAIL(cod1Actors->alive,1,HIT());
     FAIL(cod1Actors->turretMount.currentStack[0],2,HIT());FAIL(cod1Actors->mapPath.frame,8,HIT());
     FAIL(cod1Actors->nativeData.entity.nativeContents,0x4000000,HIT());
     FAIL(cod1Actors->nativeData.entity.nativeContents,0x4000000,BODY());
     FAIL(cod1Actors->spatial.linked,0,HIT());FAIL(cod1Actors->spatial.busy,1,BODY());
     FAIL(f->done,0,HIT());FAIL(f->nextNote,1,HIT());FAIL(f->suppressed,1,HIT());
     FAIL(f->open,1,HIT());FAIL(f->poisoned,1,BODY());FAIL(f->count,1,BODY());
     FAIL(g->lease.serial,34,BODY());FAIL(g->lease.entity.generation,5,HIT());
     FAIL(g->revision,69,BODY());FAIL(read.pendingMuzzle,1,BODY());FAIL(read.header.lease.actorIndex,1,BODY());
     FAIL(read.header.lease.entity.generation,5,BODY());FAIL(read.identity,8,BODY());
     FAIL(phase.generation,11,HIT());FAIL(phase.previousTime,550,HIT());FAIL(validPhase,0,HIT());
     FAIL(f->gameFrame,11,BODY());FAIL(f->frame,10,HIT());FAIL(read.scripted,0,BODY());
     for(int dt=50;dt<=150;dt+=50){
      level.time=phase.now=600+dt;
      assert(HIT()&&ActorPoseReadBeginMode(&ref,level.time,&read,C1_POSE_DEATH_HIT)&&BODY());
     }
     level.time=phase.now=650;assert(!BODY()&&HIT());
     assert(ActorPoseReadBeginMode(&ref,level.time,&read,C1_POSE_DEATH_HIT)&&BODY());
     /* The face pass for the next frame finished before the target's
      * Actor pass. A second Actor can already read this target's head. */
     g->tick=f->tick=level.time;f->gameFrame=level.framenum;f->frame++;
     assert(!BODY()&&!ActorMapDeathPoseLease(&ref,&checked));
     assert(ActorMapDeathSightLease(&ref,&checked));
     sight=0;assert(HIT()&&!ActorMapDeathSightLease(&ref,&checked));sight=1;
     FAIL(body,0,HIT());FAIL(cod1Actors->alive,1,HIT());
     FAIL(cod1Actors->turretMount.currentStack[0],1,HIT());
     FAIL(cod1Actors->nativeData.entity.nativeContents,0x4000000,HIT());
     FAIL(cod1Actors->spatial.linked,0,HIT());FAIL(cod1Actors->spatial.busy,1,HIT());
     FAIL(f->gameFrame,12,HIT());FAIL(f->tick,550,HIT());FAIL(f->frame,11,HIT());
     FAIL(f->frame,8,HIT());FAIL(f->open,1,HIT());FAIL(f->count,1,HIT());
     FAIL(f->done,0,HIT());FAIL(f->nextNote,1,HIT());FAIL(f->suppressed,1,HIT());
     FAIL(f->lease.serial,34,HIT());FAIL(g->lease.entity.generation,5,HIT());
     assert(!ActorMapDeathPoseLease(&ref,&checked)&&!BODY());
     assert(g->revision==68&&g->tick==650&&f->frame==10&&cod1Actors->mapPath.frame==9);
     puts("PASS closed face before Actor, current hit without prior body or script write");
     f->open=1;f->done=0;
     assert(!HIT());collisionBucket=1;
     assert(HIT()&&!BODY()&&!ActorMapDeathPoseLease(&ref,&checked));
     FAIL(f->gameFrame,12,HIT());FAIL(f->tick,550,HIT());FAIL(f->count,1,HIT());
     FAIL(f->poisoned,1,HIT());FAIL(f->nextNote,1,HIT());FAIL(f->suppressed,1,HIT());
     FAIL(f->lease.serial,34,HIT());FAIL(f->done,1,HIT());FAIL(f->open,0,HIT());
     FAIL(cod1Actors->nativeData.entity.nativeContents,0x4000000,HIT());
     collisionBucket=0;f->done=1;f->open=0;
     puts("PASS exact pending face bucket permits collision without granting script write");
     {
      cod1ActorScriptedController_t*m=&cod1Actors->scriptedController;
      f->suppressed=1;f->done=0;
      assert(!HIT()); /* A flag alone grants no pose. */
      m->actorSerial=cod1Actors->serial=f->lease.serial;cod1Actors->owner=f->lease.entity;
      m->runtime=f->runtime;m->catalog=f->catalog;m->entered=1;
      m->selectionSerial=30;m->lastSelectionFrame=cod1Actors->mapPath.frame;m->currentSource=GSC_MAP_DEATH;
      assert(HIT()&&!BODY()&&!ActorMapDeathPoseLease(&ref,&checked));
      FAIL(body,0,HIT());FAIL(cod1Actors->alive,1,HIT());FAIL(cod1Actors->spatial.linked,0,HIT());
      FAIL(cod1Actors->spatial.busy,1,HIT());FAIL(cod1Actors->nativeData.entity.nativeContents,0x4000000,HIT());
      FAIL(f->gameFrame,12,HIT());FAIL(f->tick,550,HIT());FAIL(f->frame,11,HIT());FAIL(f->frame,9,HIT());
      FAIL(f->done,1,HIT());FAIL(f->open,1,HIT());FAIL(f->suppressed,0,HIT());FAIL(f->poisoned,1,HIT());
      FAIL(f->nextNote,1,HIT());FAIL(f->count,1,HIT());FAIL(f->selected,0,HIT());FAIL(f->scripted,0,HIT());
      FAIL(f->lease.serial,34,HIT());FAIL(cod1Actors->owner.generation,5,HIT());FAIL(m->actorSerial,34,HIT());
      FAIL(m->currentSource,2,HIT());FAIL(m->runtime,124,HIT());FAIL(m->catalog,23,HIT());
      FAIL(m->invalid,1,HIT());FAIL(m->selectionSerial,0,HIT());FAIL(m->lastSelectionFrame,8,HIT());
      assert(g->revision==68&&g->tick==650&&f->frame==10&&!f->open&&!f->done&&f->suppressed);
      puts("PASS collision on the suppressed death MAIN before the next Actor visit, 26 stale owners rejected");
     }
     g->tick=600;
     *cod1Actors=saved;*f=frame;death=1;
     assert(PREPARE()&&read.pendingMuzzle==C1_POSE_DEATH_SIGHT&&CURRENT());
     puts("PASS falling body in the pre-Actor phase, three frame gaps, 29 invalidated collision reads");
#undef BODY
#undef HIT
    }
    FAIL(getter.source,&copy,PREPARE());FAIL(getter.ctx,&copy,PREPARE());
    FAIL(copy.receiver.generation,5,PREPARE());FAIL(getter.lease.serial,34,PREPARE());
    FAIL(phase.previousTime,550,PREPARE());FAIL(f->gameFrame,11,PREPARE());
    FAIL(sight,0,CURRENT());FAIL(eye.other.slot,1,PREPARE());
    sight=0;assert(!CURRENT()&&!PREPARE());
    puts("PASS Session GetEye holds prior head through attached death and rejects detach or changed owner");
    getter.current=ActorBlastEyeCurrent;
    assert(ActorMapPendingEyeRead(&getter,&checked)&&checked.serial==33);
    FAIL(death,0,ActorMapPendingEyeRead(&getter,&checked));
    assert(!PREPARE());
    getter.current=actor_look_current;death=0;pending=1;
   }
   assert(g->revision==68&&g->tick==600&&f->gameFrame==12&&f->frame==9);
   q.method=GSC_ACTOR_LOOK_CAN_SHOOT;
   puts("PASS same committed pose for GetTagOrigin, GetEye and CanShoot before death selection");
#undef PREPARE
  }
  pending=0;assert(!ActorLookPrepareQuery(&call,&read));
  assert(!ActorPoseReadBeginMode(&ref,650,&read,C1_POSE_DEATH_SIGHT));
  sight=1;
  assert(ActorPoseReadBeginMode(&ref,650,&read,C1_POSE_DEATH_SIGHT)&&CURRENT());
  FAIL(sight,0,CURRENT());FAIL(cod1Actors->alive,1,CURRENT());FAIL(phase.previousTime,550,CURRENT());
  FAIL(f->gameFrame,11,CURRENT());FAIL(f->frame,10,CURRENT());FAIL(f->open,1,CURRENT());
  FAIL(f->count,1,CURRENT());FAIL(g->revision,69,CURRENT());FAIL(notes.ownerIdentity,8,CURRENT());
  assert(!ActorPoseReadBeginMode(&ref,650,&read,1)&&!ActorPoseReadBegin(&ref,650,&read));
  sight=0;assert(!CURRENT());
 assert(!ActorPoseReadBeginMode(&ref,650,&read,C1_POSE_DEATH_BLEND));
 blend=1;
 assert(ActorPoseReadBeginMode(&ref,650,&read,C1_POSE_DEATH_BLEND)&&CURRENT());
 assert(!ActorPoseReadBeginMode(&ref,650,&read,C1_POSE_DEATH_SIGHT)&&CURRENT());
 assert(!ActorPoseReadBeginMode(&ref,650,&read,1)&&CURRENT());
 FAIL(blend,0,CURRENT());FAIL(phase.generation,11,CURRENT());FAIL(f->identity,7,CURRENT());
 FAIL(g->lease.serial,34,CURRENT());FAIL(g->revision,69,CURRENT());FAIL(f->open,1,CURRENT());
 blend=0;assert(!CURRENT());
 puts("PASS death blend reads the previous tree, no sight or firing rights");
  puts("PASS sight-only previous frame, invalidation after detach and independent muzzle lease");
  cod1Actors->alive=1;assert(ActorPoseReadBegin(&ref,650,&read)&&CURRENT());
  cod1Actors->turretMount.mounted=1;
  cod1Actors->turretMount.occupiedGun=(GscEntityRef){19,25,9};
  assert(!CURRENT()&&!ActorPoseReadBegin(&ref,650,&read));
  physical=1;call.poseRead=NULL;call.mapEye=1;
  assert(ActorLookPrepareQuery(&call,&read)&&call.poseRead==&read&&CURRENT());
  assert(ActorRefEqual(&read.occupiedGun,&cod1Actors->turretMount.occupiedGun));
  FAIL(physical,0,CURRENT());FAIL(cod1Actors->turretMount.mounted,0,CURRENT());
  FAIL(cod1Actors->turretMount.occupiedGun.slot,28,CURRENT());
  FAIL(cod1Actors->turretMount.occupiedGun.epoch,20,CURRENT());
  FAIL(cod1Actors->turretMount.occupiedGun.generation,10,CURRENT());
  assert(g->revision==68&&g->tick==600&&f->gameFrame==12&&f->frame==9);
  pending=1;cod1Actors->alive=0;assert(!CURRENT()&&ActorPoseReadBeginMode(&ref,650,&read,1)&&CURRENT());
  physical=0;assert(!CURRENT()&&!ActorPoseReadBeginMode(&ref,650,&read,1));
  puts("PASS mounted previous pose before Actor step, link identity and five changes");
 }
 printf("PASS pending move and fire, validation and previous pose, %u changed inputs\n",count);
 return 0;
}
"""


def function(text, signature):
    start = text.index(signature)
    return text[start:text.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    vm = (GAME / "cod1_gsc/gsc_vm_r232_actor_look.inc").read_text(encoding="utf-8")
    session = (GAME / "cod1_gsc/gsc_session_map_actor_look.inc").read_text(encoding="utf-8")
    look = (GAME / "gsc_host/g_cod1_actor_look_host.inc").read_text(encoding="utf-8")
    header = (ROOT / "src/game/gsc_host/g_cod1_actor_pose_read.h").read_text(encoding="utf-8")
    pose = header[header.index("typedef struct {"):header.index("} C1ActorPoseRead;") + len("} C1ActorPoseRead;")]
    code = FIXTURE.replace("/* validation */", function(vm, "int R232MapPendingLookReceiver(") + "\n" +
                           function(session, "int MapSessionPendingLookReceiver("))
    code = code.replace("/* selected pose type */", pose)
    placed = (GAME / "gsc_host/g_cod1_actor_placed_init.inc").read_text(encoding="utf-8")
    code = code.replace("/* face restart */", function(placed, "static int ActorMapFacePrior("))
    tags = (GAME / "gsc_host/g_cod1_actor_face_tags.inc").read_text(encoding="utf-8")
    select = (GAME / "gsc_host/g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    code = code.replace("/* damage pose */", function(select, "static int ActorMapSuppressedDeath(") +
                        "\n" + function(tags, "static int ActorMapPriorHitLease(") +
                        "\n" + function(tags, "static int ActorMapCurrentHitLease(") +
                        "\n" + function(tags, "static int ActorMapDeathHitLease("))
    turn = (ROOT / "src/game/gsc_host/g_cod1_turret_map_think.inc").read_text(encoding="utf-8")
    pos = turn.index("} C1TTargetRead;")
    receiver = "typedef struct {int now;} C1TMapTurn;\n"
    # A muzzle read cannot borrow the mount request exercised in turret_use.
    receiver += "#define TurretUseEyeReceiver(...) 0\n"
    receiver += turn[turn.rindex("typedef struct {", 0, pos):turn.index("static int TurretTurnTargetCurrent(", pos)]
    # Choosing the read mode must never reenter the surrounding turn.
    receiver += "static int TurretTurnTargetCurrent(void*p){assert(0);return 0;}\n"
    pos = turn.index("static int TurretTurnEyeReceiver(")
    receiver += turn[pos:turn.index("\n}", pos) + 2] + "\n"
    code = code.replace("/* query */", receiver + "\n".join(function(look, "static int " + name + "(") for name in (
        "ActorDeathTagRead", "ActorMapPendingMuzzle", "ActorMapPendingEye", "ActorMapPendingEyeRead",
        "ActorMapPendingQuery", "ActorLookPrepareQuery")))
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "muzzle.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/I" + str(ROOT / "src/game"),
                        *flags, "muzzle.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "muzzle.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
