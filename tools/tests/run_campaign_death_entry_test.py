"""Exercise scripted, combat and cover exits to death on the actual state consumer."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bg_cod1_active_prone14.h"
#include "cod1_spatial.h"
#include "surfaceflags.h"
#include "g_cod1_actor_state_consumer_core.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
typedef struct { unsigned slot; uint64_t epoch;unsigned generation; } GscEntityRef;
static struct { uint64_t program,epoch; } cod1GenericMapOwner={55,101};
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){
 return a->slot==b->slot&&a->generation==b->generation&&a->epoch==b->epoch;
}
enum { GSC_ACTOR_ANIMATION_SET=2,GSC_ACTOR_ANIMATION_CLEAR=1,GSC_ACTOR_INTERRUPT_POINT=15,GSC_ACTOR_ANIMATION_ORIENT_MODE=8 };
typedef struct {unsigned ordinal;} GscAnimationLengthRequest;
typedef struct { unsigned method,scalar_bits[3];char notify[64];GscAnimationLengthRequest animation[6];
 uint64_t runtime_identity,catalog_identity; } GscActorAnimationRequest;
enum { GSC_ACTOR_ANIMATION_SET_TURRET=20,GSC_ACTOR_ANIMATION_ANIM_MODE=10,GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART=17,
 GSC_ACTOR_ANIMATION_PRONE_NODES=3,GSC_ACTOR_ANIMATION_ENTER_PRONE=4,
 GSC_ACTOR_ANIMATION_EXIT_PRONE=5,GSC_ACTOR_ANIMATION_UPDATE_PRONE=9 };
typedef struct { int method; } GscActorLookRequest;
enum { GSC_ACTOR_ANIMATION_AIM_NODES=18,GSC_ACTOR_LOOK_AIM_AT_POS=1 };
enum { COD1_ACTOR_CAPACITY=1,C1GA_COUNT=64,GSC_ACTOR_ANIMATION_FLAGGED_RESTART=6,GSC_ACTOR_ANIMATION_KNOB=14,GSC_ACTOR_ANIMATION_FLAGGED_ALL=12,
       GSC_ACTOR_ANIMATION_KNOB_ALL=7,GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART=11,GSC_ACTOR_ANIMATION_FLAGGED_KNOB=16,GSC_ACTOR_ANIMATION_KNOB_RESTART=19 };
typedef struct { int children;unsigned flags,parent; } c1agt14Definition_t;
static c1agt14Definition_t cod1GenericDefinitions[C1GA_COUNT];
typedef struct { struct { float goalWeight,currentWeight,rate; } server;struct {unsigned token;} flag;
 uint64_t registrationGeneration; } c1XAnimRow_t;
typedef struct { unsigned ordinal;char text[64]; } C1GANameEntry;
typedef struct { unsigned nameCount;uint64_t serial,generation[C1GA_COUNT],pending[C1GA_COUNT];
 int pendingTick[C1GA_COUNT];struct { unsigned token; } flags[C1GA_COUNT]; } Registration;
typedef struct { Registration*notify;C1GANameEntry*names; } C1GARecord;
static C1GARecord cod1GenericActors[1];
static struct { int tree; } cod1ActorXAnim[1];
static c1XAnimRow_t weighted,*shoot;
static c1XAnimRow_t* C1XAnimGet(int*tree,unsigned n){assert(tree==&cod1ActorXAnim->tree);return n==14?&weighted:n==13?shoot:NULL;}
typedef struct { unsigned actorIndex,sentientIndex; GscEntityRef entity;uint64_t serial; } cod1ActorLease_t;
typedef struct {cod1ActorLease_t lease;} C1MCPrepared;
enum { FRESH_AUX_EMPTY=0,FRESH_PREFIX_UNUSED=0,FRESH_LINK_UNATTACHED=0 };
typedef struct {uint64_t identity,frame;int tick,done,open,count,nextNote;
 uint64_t runtime,catalog;int gameFrame,suppressed;} C1FaceFrame;
static C1FaceFrame cod1FaceFrames[1];
static struct { C1GARecord*record;struct {uint64_t actorSerial;}phase;uint64_t frame; } cod1ActorReserve;
#define G_Cod1ActorReserveSettled() (!cod1ActorReserve.record)
#define ActorReserveOwnerCurrent(r,f) 0
#define ActorMapFacialPose(q) 0
typedef struct { struct { cod1ActorLease_t lease; } owner; const void*q; } Clock;
typedef struct {
 Clock clock;struct { int now;uint64_t generation; } request;void*borrowed;
} C1MapPoseCall;
typedef struct {
 int timer28,timer2c,timer34,base_entered_ms;
 int currentSource,nativeClass268,entered,invalid,initialized,resumed4,force250;
 uint64_t initTask;
 uint64_t lastSelectionFrame,selectionSerial;
 uint64_t runtime,catalog,revision,actorSerial;
} cod1ActorScriptedController_t;
typedef struct { int mounted,claimedNode40,currentTop,currentStack[COD1_CRITICAL_STACK_CAPACITY];
  int initialized,claimedNode40Known,pendingOwnerNotify,pendingStand,pendingStateNotify;
  uint64_t serial;GscEntityRef occupiedGun,requestedGun;
} cod1ActorTurretMount_t;
typedef struct {
 cod1ActorTurretMount_t turretMount;
 uint64_t turretAnimRuntime,turretAnimCatalog;
 unsigned turretAnim11B4;
 GscEntityRef owner;uint64_t serial;
 struct {GscEntityRef gun;uint64_t program;int source;} mapTurret;
 cod1ActorCriticalState_t critical;
 struct { struct { int cell025c,cell0120,cell0134; } allocation; uint32_t pathWords[246],cell0774; } defaults;
 struct { int active,coverRoot;uint64_t receipt;GscEntityRef enemy; } combat;
 struct { uint64_t frame,goal,deathSelection,deathGoal;int source,category,kind,deathFrom;
  uint64_t directInit,directTree,releasedSerial,releasedTree,releasedSlot,releasedLeaf,releasedFrame;
  uint64_t releasedSelection,releasedAux,releasedQueueFrame,replacement;
  int timeout,singleWait;struct {uint64_t serial;}contact;
  struct {uint64_t tree,selection,frame,registration,leftFrame;unsigned lower,heldNode;}push;
 } mapPath;
 struct {uint64_t program,runtime;int module,function;}custom244;
 char customLabel248[9];
 struct {uint64_t selection,frame,arrivalTree,arrivalGoal,gunTree,leftFrame;}customReturn;
 struct {uint64_t actorSerial,revision;int prefix,record,link;}scriptedAux;
 struct {uint64_t serial;}mapTraverse;
 struct {int busy,active,model;}motion;
 uint64_t initialGoalAssignment;
 int rawGoalCell078f,stationaryGoal;
 struct { uint64_t assignment;int assigned,changed;float position[3]; } goal;
 struct { struct { unsigned nativeContents,nativeEntityFlags; int cell01b4; float origin[3]; } entity; } nativeData;
 int alive,pathPlanning,dynamicTargetApplied,placedTargetApplied,yieldPair;
 struct {uint64_t serial,operation;} spawnCompletion;
 uint32_t nativeMode264;
 struct { uint64_t frame; } towerTouch;
 struct { int present; } dobj;
 struct { int linked; } spatial;
 uint64_t goalGraphReceipt,pathGraphReceipt,positionAssignment;
 cod1ActorScriptedController_t scriptedController;
 c1apr14State_t pose;
 unsigned aimNodes154[6];
} cod1ActorRecord_t;
typedef struct { unsigned node; } C1AC14Node;
static struct { int integer; } g_debugMove;
#define G_Printf printf
static struct { struct { unsigned node0040; float position[3]; } rawGoal;struct {unsigned team;}defaults; } cod1Sentients[1];
static cod1ActorRecord_t cod1Actors[1];
static int ActorMapYieldState(const cod1ActorRecord_t*a){return a->yieldPair;}
static int cod1EntityReady=1;
static uint64_t cod1ActorEngineSceneBusyEpoch;
#define Q_stricmp _stricmp
static struct {int spawning,restarted,time,previousTime,framenum;}level;
static int ActorClockLease(const GscEntityRef*r,cod1ActorLease_t*l){
 if(!r||!ActorRefEqual(r,&cod1Actors->owner))return 0;
 memset(l,0,sizeof(*l));l->entity=*r;l->serial=cod1Actors->serial;return 1;
}
static int mountPhysical;
static int ActorMapMountedPhysical(const cod1ActorLease_t*l){
 return mountPhysical&&l->serial==cod1Actors->serial&&ActorRefEqual(&l->entity,&cod1Actors->owner);
}
static int ActorMapScriptedDeathPose(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return 0;}
typedef struct { int active,hasDObj;uint64_t topologySerial;unsigned contents; } cod1SpatialActorState_t;
static struct { struct { int linked; } r; } g_entities[1];
static int failure,traces,released,links,detached;
static int reactionDispatches;
static int ActorMapContactDispatch(const cod1ActorLease_t*l,cod1ActorRecord_t*a,int now){
 assert(l&&a==cod1Actors&&!a->alive&&a->turretMount.currentStack[0]==6&&!a->critical.command_count);
 assert(a->scriptedController.timer28==400||a->scriptedController.timer28==401);
 ++reactionDispatches;return failure!=12;
}
static int ActorDeathDetach(C1MapPoseCall*c){++detached;return failure!=9;}
static int ActorThreatSigned(uint32_t n){int32_t s;memcpy(&s,&n,4);return s;}
static int ActorLeaseValid(const cod1ActorLease_t*l){return l&&!l->actorIndex;}
static int MotionLink(const cod1ActorLease_t*l){
 assert(ActorLeaseValid(l)&&cod1Actors->nativeData.entity.nativeContents==CONTENTS_CORPSE);
 ++links;return failure!=8;
}
static int ActorMapPublishCurrent(C1MapPoseCall*c){return c&&failure!=1;}
static int ActorDeathLifetime(const cod1ActorRecord_t*a){return a==cod1Actors&&!a->alive&&failure!=2;}
static int ActorClaimRead(const cod1ActorLease_t*l,int n,C1AC14Node*v){return !l->sentientIndex&&failure!=3;}
static int BodyPoseUnattached(const GscEntityRef*r){return r&&failure!=4;}
static void ActorProneRead(const cod1ActorRecord_t*a,c1apr14State_t*s){*s=a->pose;}
static int ActorDeathGround(C1MapPoseCall*c,c1apr14State_t*s,int entry){
 ++traces;assert(entry&&s->disabled&&s->start==c->request.now&&s->duration==500);
 assert(!s->bodyPitch&&!s->feetPitch);s->bodyPitch=13;return failure!=5;
}
static cod1ActorCriticalState_t ActorStateQueueKernel(const cod1ActorRecord_t*a){return a->critical;}
#include "bg_cod1_path_follow.h"
static int ActorMapDeathPosition(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,uint64_t*g){
 *g=13;return !a->goal.assignment&&!a->goalGraphReceipt&&failure!=11;
}
static int ActorMapDeathReady(const void*p,uint64_t f){return p&&f&&failure!=6;}
static int ActorMapDirectInitOwner(const cod1ActorRecord_t*a,const cod1ActorLease_t*l,uint64_t program){
 return l->serial==a->serial&&program==55&&failure!=14;
}
static int ActorMapScriptedDeathReady(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,uint64_t frame){return 0;}
static int ActorMapInitDeath(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return 0;}
static int ActorMapFaceBound(unsigned i){return !i&&failure!=15;}
static int ActorMapRouteGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return !l->actorIndex&&failure!=16;}
static void*cod1NormalRecords[1];
static struct {struct {struct {unsigned selection;}queued;}projection[1];}cod1MapTrees;
static int ActorClaimChange(const cod1ActorLease_t*l,int n,const C1AC14Node*node){
 assert(node==NULL&&cod1Sentients->rawGoal.node0040==142);
 if(failure==7)return 0;
 ++released;cod1Sentients->rawGoal.node0040=0;return 1;
}
static void ActorStateQueueCommit(cod1ActorRecord_t*a,const cod1ActorCriticalState_t*q){a->critical=*q;}
static void ActorProneWrite(cod1ActorRecord_t*a,const c1apr14State_t*s,uint64_t r,uint64_t cat,int now){a->pose=*s;}
static int touches;
static int ActorMapControllerStack(const cod1ActorRecord_t*a){return a->turretMount.currentStack[0]==2;}
static int ActorMapControllerPath(const cod1ActorRecord_t*a){assert(0);return 0;}
static int touchWorld(void*v){return v==&touches;}
static int G_Cod1GscMapPathTouch(const void*q,const void*o,const GscEntityRef*t,int(*check)(void*),void*w){
 if(q!=o||!t||!check(w))return 0;
 ++touches;if(failure==10)failure=1;
 return 1;
}
@ACTUAL@
/* ActorDeathLifetime has independent damage and queue controls. Exercise
 * the actual pending command and node predicates after its positive grant. */
static void pendingNamedLeaf(cod1ActorRecord_t*a){
 const cod1ActorRecord_t initial=*a;
 int checks=0,accepted=0;
 assert(!a->alive&&a->critical.stack[0]==6&&a->critical.command_count==1&&
        a->critical.commands[0].operation==1&&a->critical.commands[0].state==6&&!failure);
 for(int source=GSC_MAP_COMBAT;source<=GSC_MAP_PAIN;++source)
 for(int base=1;base<=2;++base)for(int change=0;change<32;++change){
  const int family=(base==1&&source>=GSC_MAP_COVER_FIRST&&source<=GSC_MAP_COVER_LAST)||
                   (base==2&&source==GSC_MAP_COMBAT);
  GscActorAnimationRequest q={0};
  cod1ActorScriptedController_t*m=&a->scriptedController;
  *a=initial;
  a->turretMount.currentStack[0]=base;
  m->currentSource=a->mapPath.source=source;
  q.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL;
  q.animation[0].ordinal=14;q.animation[1].ordinal=2;
  q.scalar_bits[0]=0x3f800000u;q.scalar_bits[1]=0x3e4ccccdu;q.scalar_bits[2]=0x3f666666u;
  strcpy(q.notify,"cycle");
  weighted=(c1XAnimRow_t){{1,.75f},{0}};
  cod1GenericDefinitions[2]=(c1agt14Definition_t){1,0,0};
  cod1GenericDefinitions[5]=(c1agt14Definition_t){1,0,2};
  cod1GenericDefinitions[13]=cod1GenericDefinitions[14]=(c1agt14Definition_t){0,0,5};
  switch(change){
   case 1:q.scalar_bits[2]=0x3f8ccc99u;break;
   case 2:q.scalar_bits[2]=0x00800000u;break;
   case 3:q.scalar_bits[2]=0x42c80000u;break;
   case 4:q.scalar_bits[1]=0;break;
   case 5:q.animation[0].ordinal=13;break;
   case 6:q.animation[1].ordinal=5;q.scalar_bits[1]=0x3dcccccdu;break;
   case 7:q.scalar_bits[2]=0;break;
   case 8:q.scalar_bits[2]=0x80000000u;break;
   case 9:q.scalar_bits[2]=0x007fffffu;break;
   case 10:q.scalar_bits[2]=0x42c80001u;break;
   case 11:q.scalar_bits[2]=0xbf800000u;break;
   case 12:q.scalar_bits[2]=0x7fc00000u;break;
   case 13:q.scalar_bits[2]=0x7f800000u;break;
   case 14:q.scalar_bits[0]=0x3f400000u;break;
   case 15:q.scalar_bits[1]=0xbf800000u;break;
   case 16:q.scalar_bits[1]=0x7f800000u;break;
   case 17:weighted.flag.token=15;break;
   case 18:q.notify[0]=0;break;
   case 19:q.animation[1].ordinal=13;break;
   case 20:cod1GenericDefinitions[14].children=1;break;
   case 21:++m->currentSource;break;
   case 22:--m->lastSelectionFrame;break;
   case 23:++a->mapPath.goal;break;
   case 24:--a->combat.receipt;break;
   case 25:m->selectionSerial=0;break;
   case 26:a->alive=1;break;
   case 27:q.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART;break;
   case 28:m->invalid=1;break;
   case 29:failure=2;break;
   case 30:cod1GenericDefinitions[5].parent=0;break;
   case 31:a->combat.active=0;break;
  }
  int ok=ActorMapPendingCommand(a,&q);
  assert(ok==(family&&change<=6));++checks;accepted+=ok;failure=0;
 }
 *a=initial;
 assert(checks==896&&accepted==77);
 printf("PASS %d pending leaf checks, %d grants for cover and combat MAIN families\n",checks,accepted);
}
static void pendingCoverAngle(cod1ActorRecord_t*a){
 cod1ActorRecord_t saved=*a;
 C1FaceFrame savedFrame=cod1FaceFrames[0];
 cod1ActorLease_t l;GscActorAnimationRequest q;
 for(int k=0;k<=17;k++){
  *a=saved;memset(&q,0,sizeof(q));failure=0;
  cod1ActorScriptedController_t*m=&a->scriptedController;
  C1FaceFrame*f=cod1FaceFrames;
  q.method=GSC_ACTOR_ANIMATION_ORIENT_MODE;strcpy(q.notify,"face angle");
  q.scalar_bits[0]=0x42b40000u;
  a->owner.epoch=19;a->owner.generation=3;a->serial=7;
  a->turretMount.claimedNode40=1;a->spatial.linked=1;
  m->currentSource=a->mapPath.source=1;m->timer28=100;
  m->initialized=1;m->initTask=4;m->actorSerial=a->serial;
  m->nativeClass268=a->mapPath.kind=0;a->mapPath.category=7;
  a->defaults.allocation.cell0120=4;
  memset(f,0,sizeof(*f));f->open=1;f->tick=level.time;
  f->gameFrame=level.framenum;f->frame=m->lastSelectionFrame+1;
  f->runtime=m->runtime=q.runtime_identity=8;
  f->catalog=m->catalog=q.catalog_identity=12;
  switch(k){
  case 1:failure=3;break;
  case 2:a->turretMount.claimedNode40=0;break;
  case 3:++q.runtime_identity;break;
  case 4:++q.catalog_identity;break;
  case 5:++f->frame;break;
  case 6:f->open=0;break;
  case 7:f->suppressed=1;break;
  case 8:--f->tick;break;
  case 9:--m->timer28;break;
  case 10:++a->goal.assignment;break;
  case 11:q.scalar_bits[2]=1;break;
  case 12:q.animation[0].ordinal=9;break;
  case 13:strcpy(q.notify,"face angleX");break;
  case 14:q.method=GSC_ACTOR_ANIMATION_SET;break;
  case 15:failure=2;break;
  case 16:a->motion.busy=1;break;
  case 17:++a->mapPath.kind;break;
  }
  assert(ActorMapAnimationLease(&a->owner,&l,&q,NULL)==(k==0));
  if(!k){
   assert(!ActorMapDeathFacing(&l,NULL));
   ++l.serial;assert(!ActorMapDeathFacing(&l,&q));
  }
 }
 failure=0;*a=saved;cod1FaceFrames[0]=savedFrame;
}
static void pendingSearchAim(cod1ActorRecord_t*a){
 const cod1ActorRecord_t saved=*a;
 C1GARecord*r=cod1GenericActors,prior=*r;
 c1XAnimRow_t*old=shoot;
 Registration note={0};
 cod1GenericDefinitions[5]=(c1agt14Definition_t){2,0,2};
 for(int k=0;k<29;k++){
  GscActorAnimationRequest q={0};
  cod1ActorScriptedController_t*m=&a->scriptedController;
  *a=saved;r->notify=&note;memset(&note,0,sizeof(note));
  a->mapPath.source=m->currentSource=GSC_MAP_REACQUIRE;
  a->mapPath.kind=m->nativeClass268=0;
  a->mapPath.category=2;m->timer28=203;
  cod1GenericDefinitions[13]=(c1agt14Definition_t){7,0,5};
  cod1GenericDefinitions[39]=cod1GenericDefinitions[50]=(c1agt14Definition_t){4,0,13};
  weighted=(c1XAnimRow_t){{1,.75f,1},{0}};shoot=&weighted;
  q.method=GSC_ACTOR_ANIMATION_KNOB;q.animation[0].ordinal=13;
  q.scalar_bits[0]=q.scalar_bits[2]=0x3f800000u;q.scalar_bits[1]=0x3e4ccccdu;
  switch(k){
   case 1:q.animation[0].ordinal=50;break;
   case 2:q.animation[0].ordinal=39;break;
   case 3:shoot=NULL;break;
   case 4:a->alive=1;break;
   case 5:failure=2;break;
   case 6:q.animation[0].ordinal=5;break;
   case 7:q.animation[0].ordinal=50;cod1GenericDefinitions[50].parent=5;break;
   case 8:cod1GenericDefinitions[13].children=0;break;
   case 9:cod1GenericDefinitions[13].flags=1;break;
   case 10:weighted.flag.token=14;break;
   case 11:weighted.registrationGeneration=14;break;
   case 12:note.generation[13]=2;break;
   case 13:note.pending[13]=3;break;
   case 14:note.pendingTick[13]=1;break;
   case 15:note.flags[13].token=14;break;
   case 16:q.notify[0]='x';break;
   case 17:q.animation[1].ordinal=5;break;
   case 18:--q.scalar_bits[0];break;
   case 19:q.scalar_bits[1]=0x7f800000u;break;
   case 20:q.scalar_bits[2]=0;break;
   case 21:++a->combat.receipt;break;
   case 22:++m->lastSelectionFrame;break;
   case 23:++a->goal.assignment;break;
   case 24:m->force250=1;break;
   case 25:a->pathPlanning=1;break;
   case 26:a->turretMount.mounted=1;break;
   case 27:weighted.server.currentWeight=NAN;break;
   case 28:q.method=GSC_ACTOR_ANIMATION_KNOB_RESTART;break;
  }
  const cod1ActorRecord_t before=*a;
  assert(ActorMapPendingCommand(a,&q)==(k<4&&a->turretMount.currentStack[0]==2));
  assert(!memcmp(a,&before,sizeof(before)));failure=0;
 }
 *a=saved;shoot=old;*r=prior;
}
static void pendingSearchIdle(cod1ActorRecord_t*a){
 const cod1ActorRecord_t saved=*a;
 for(int k=0;k<27;k++){
  GscActorAnimationRequest q={0};
  cod1ActorScriptedController_t*m=&a->scriptedController;
  *a=saved;
  a->mapPath.source=m->currentSource=GSC_MAP_REACQUIRE;
  a->mapPath.kind=m->nativeClass268=0;
  a->mapPath.category=2;m->timer28=203;a->defaults.allocation.cell0120=4;
  a->pathGraphReceipt=a->goalGraphReceipt;
  a->defaults.pathWords[0x380/4]=0x00030003u;
  q.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART;
  q.animation[0].ordinal=14;q.animation[1].ordinal=2;
  q.scalar_bits[0]=q.scalar_bits[2]=0x3f800000u;q.scalar_bits[1]=0x3dcccccdu;
  strcpy(q.notify,"idleanim");
  weighted=(c1XAnimRow_t){{1,.75f},{0}};
  cod1GenericDefinitions[13]=cod1GenericDefinitions[14]=(c1agt14Definition_t){0,0,5};
  cod1GenericDefinitions[5]=(c1agt14Definition_t){2,0,2};
  cod1GenericDefinitions[2]=(c1agt14Definition_t){1,0,0};
  switch(k){
   case 1:m->timer28=206;break;
   case 2:q.animation[0].ordinal=13;break;
   case 3:q.animation[1].ordinal=0;break;
   case 4:q.animation[1].ordinal=14;break;
   case 5:q.animation[0].ordinal=5;break;
   case 6:q.notify[0]=0;break;
   case 7:memset(q.notify,'x',sizeof(q.notify));break;
   case 8:q.scalar_bits[0]--;break;
   case 9:q.scalar_bits[2]=0;break;
   case 10:q.scalar_bits[1]=0x7f800000u;break;
   case 11:q.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL;break;
   case 12:weighted.flag.token=15;break;
   case 13:weighted.server.goalWeight=NAN;break;
   case 14:a->combat.receipt++;break;
   case 15:a->pathGraphReceipt++;break;
   case 16:a->goal.assignment++;break;
   case 17:failure=2;break; /* lifetime fixture rejects this death */
   case 18:a->mapPath.category=4;break;
   case 19:a->defaults.allocation.cell0120=3;break;
   case 20:a->defaults.pathWords[0x380/4]=0;break;
   case 21:a->turretMount.claimedNode40=5;break;
   case 22:m->timer28=207;break;
   case 23:m->force250=1;break;
   case 24:m->lastSelectionFrame++;break;
   case 25:a->pathPlanning=1;break;
   case 26:a->stationaryGoal=1;break;
  }
  const int accepted=ActorMapPendingCommand(a,&q);
  if(accepted!=(k<3&&a->turretMount.currentStack[0]==2))
   fprintf(stderr,"pending search case %d, base %d, command %d, stop %d, gait %d, accepted %d\n",
     k,a->turretMount.currentStack[0],ActorMapPendingCommand(a,NULL),
     ActorMapPendingSearchStop(a),ActorMapPendingGait(0,&q),accepted);
  assert(accepted==(k<3&&a->turretMount.currentStack[0]==2));
  failure=0;
 }
 *a=saved;
}
static unsigned restartChecks;
/* A hit may queue death while exposed combat reuses its current
 * named movement leaf. Never release or consume that note here. */
static void sameMovementLeaf(cod1ActorRecord_t*a){
 Registration note;
 C1GANameEntry names[C1GA_COUNT];
 C1GARecord*r=cod1GenericActors;
 const cod1ActorRecord_t saved=*a;
 for(int k=0;k<29;k++){
  GscActorAnimationRequest q={0};
  memset(&note,0,sizeof(note));memset(names,0,sizeof(names));
  *a=saved;r->notify=&note;r->names=names;
  q.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL;
  q.animation[0].ordinal=14;q.animation[1].ordinal=2;
  q.scalar_bits[0]=q.scalar_bits[2]=0x3f800000u;q.scalar_bits[1]=0x3e19999au;
  strcpy(q.notify,"sideStepAnim");assert(ActorGenericNameSet(r,14,q.notify,12));
  weighted=(c1XAnimRow_t){{1,1,1},{15},8};
  note.flags[14].token=15;note.serial=9;note.generation[14]=8;
  cod1GenericDefinitions[14]=(c1agt14Definition_t){0,0,5};
  cod1GenericDefinitions[5]=(c1agt14Definition_t){3,1,2};
  cod1GenericDefinitions[2]=(c1agt14Definition_t){1,0,0};
  switch(k){
   case 1:note.serial=8;break;
   case 2:weighted.flag.token=33;break;
   case 3:weighted.server.currentWeight=.5f;break;
   case 4:weighted.server.goalWeight=0;break;
   case 5:weighted.server.rate=0;break;
   case 6:q.scalar_bits[0]=0;break;
   case 7:q.scalar_bits[2]=0x3f000000u;break;
   case 8:q.notify[0]='X';break;
   case 9:q.notify[0]=0;break;
   case 10:memset(q.notify,'X',sizeof(q.notify));break;
   case 11:q.animation[1].ordinal=14;break;
   case 12:cod1GenericDefinitions[14].children=1;break;
   case 13:cod1GenericDefinitions[5].flags=2;break;
   case 14:q.method=GSC_ACTOR_ANIMATION_FLAGGED_KNOB;break;
   case 15:cod1GenericDefinitions[14].parent=0;break;
   case 16:note.pending[14]=8;break;
   case 17:note.pendingTick[14]=1;break;
   case 18:note.generation[14]=7;break;
   case 19:note.serial=UINT64_MAX;break;
   case 20:note.serial=7;break;
   case 21:note.flags[14].token=0;break;
   case 22:r->notify=NULL;break;
   case 23:r->names=NULL;break;
   case 24:weighted.registrationGeneration=note.generation[14]=0;break;
   case 25:a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_REACQUIRE;break;
   case 26:a->mapPath.frame++;break;
   case 27:note.nameCount=C1GA_COUNT+1;break;
   case 28:weighted.flag.token=note.flags[14].token=14;break;
  }
  assert(ActorMapPendingCommand(a,&q)==(k<2&&a->turretMount.currentStack[0]==2));
  assert(weighted.registrationGeneration==(k==24?0:8)&&note.pending[14]==(k==16?8:0));
 }
 *a=saved;memset(r,0,sizeof(*r));
}
static void repeatRegistration(cod1ActorRecord_t*a){
 Registration note;
 C1GANameEntry names[C1GA_COUNT];
 C1GARecord*r=cod1GenericActors;
 const cod1ActorRecord_t saved=*a;
 for(int k=0;k<28;k++){
  GscActorAnimationRequest q={0};
  memset(&note,0,sizeof(note));memset(names,0,sizeof(names));
  *a=saved;r->notify=&note;r->names=names;
  q.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;q.animation[0].ordinal=14;
  q.scalar_bits[0]=q.scalar_bits[2]=0x3f800000u;
  strcpy(q.notify,"cycle");assert(ActorGenericNameSet(r,14,q.notify,5));
  weighted=(c1XAnimRow_t){{1,.75f},{15},8};
  cod1GenericDefinitions[14]=(c1agt14Definition_t){6,2,13};
  note.flags[14].token=15;note.serial=9;note.generation[14]=8;
  switch(k){
   case 1:note.serial=8;break;
   case 2:weighted.flag.token=33;break;
   case 3:weighted.server.currentWeight=0;break;
   case 4:weighted.server.goalWeight=0;break;
   case 5:weighted.server.currentWeight=NAN;break;
   case 6:weighted.server.goalWeight=1.1f;break;
   case 7:q.animation[1].ordinal=13;break;
   case 8:q.scalar_bits[0]=0;break;
   case 9:q.scalar_bits[1]=0x3d4ccccdu;break;
   case 10:q.scalar_bits[2]=0;break;
   case 11:q.notify[0]=0;break;
   case 12:strcpy(q.notify,"changed");break;
   case 13:memset(names[0].text,'q',sizeof(names[0].text));break;
   case 14:cod1GenericDefinitions[14].children=0;break;
   case 15:cod1GenericDefinitions[14].flags=1;break;
   case 16:note.pending[14]=1;break;
   case 17:note.pendingTick[14]=1;break;
   case 18:note.generation[14]=7;break;
   case 19:note.serial=UINT64_MAX;break;
   case 20:note.serial=7;break;
   case 21:note.flags[14].token=0;break;
   case 22:r->notify=NULL;break;
   case 23:r->names=NULL;break;
   case 24:weighted.registrationGeneration=note.generation[14]=0;break;
   case 25:a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_REACQUIRE;break;
   case 26:a->mapPath.frame++;break;
   case 27:note.nameCount=C1GA_COUNT+1;break;
  }
  if(ActorMapPendingCommand(a,&q)!=(k<2)){
   fprintf(stderr,"unexpected restart eligibility base=%d case=%d\n",a->turretMount.currentStack[0],k);
   exit(1);
  }
  assert(weighted.registrationGeneration==(k==24?0:8));
  restartChecks++;
 }
 *a=saved;memset(r,0,sizeof(*r));
}
/* Damage can land during the wait between the paused automatic group
 * and its firing restart. Neither checking the command nor rejecting
 * stale registrations may clear the old note or consume SET 6. */
static unsigned automaticChecks;
static void automaticRegistration(cod1ActorRecord_t*a){
 Registration note;
 C1GANameEntry names[C1GA_COUNT];
 C1GARecord*r=cod1GenericActors;
 const cod1ActorRecord_t saved=*a;
 for(int k=0;k<38;k++){
  GscActorAnimationRequest q={0};
  memset(&note,0,sizeof(note));memset(names,0,sizeof(names));
  *a=saved;r->notify=&note;r->names=names;
  q.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;q.animation[0].ordinal=14;
  q.scalar_bits[0]=0x3f800000u;q.scalar_bits[1]=0x3d4ccccdu;q.scalar_bits[2]=0x3f4ccccdu;
  strcpy(q.notify,"shootdone");assert(ActorGenericNameSet(r,14,"animdone",8));
  weighted=(c1XAnimRow_t){{1,1,0},{15},8};
  cod1GenericDefinitions[14]=(c1agt14Definition_t){6,1,13};
  note.flags[14].token=15;note.serial=9;note.generation[14]=8;
  switch(k){
  case 1:note.serial=8;q.scalar_bits[2]=0x3f800000u;break;
  case 2:weighted.flag.token=0;break;
  case 3:weighted.server.currentWeight=.75f;break;
  case 4:weighted.server.goalWeight=.75f;break;
  case 5:weighted.server.rate=.8f;break;
  case 6:weighted.server.rate=NAN;break;
  case 7:q.animation[1].ordinal=13;break;
  case 8:q.scalar_bits[0]=0;break;
  case 9:q.scalar_bits[1]=0;break;
  case 10:q.scalar_bits[2]=0;break;
  case 11:q.notify[0]=0;break;
  case 12:strcpy(q.notify,"animdone");break;
  case 13:memset(names[0].text,'q',sizeof(names[0].text));break;
  case 14:cod1GenericDefinitions[14].children=0;break;
  case 15:cod1GenericDefinitions[14].flags=2;break;
  case 16:note.pending[14]=8;break;
  case 17:note.pendingTick[14]=1;break;
  case 18:note.generation[14]=7;break;
  case 19:note.serial=UINT64_MAX;break;
  case 20:note.serial=7;break;
  case 21:note.flags[14].token=0;break;
  case 22:r->notify=NULL;break;
  case 23:r->names=NULL;break;
  case 24:weighted.registrationGeneration=note.generation[14]=0;break;
  case 25:a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_REACQUIRE;break;
  case 26:a->mapPath.frame++;break;
  case 27:note.nameCount=C1GA_COUNT+1;break;
  case 28:q.scalar_bits[1]=0x7f800000u;break;
  case 29:q.scalar_bits[2]=0x42c80001u;break;
  case 30:q.scalar_bits[2]=1;break;
  case 31:q.scalar_bits[1]=0xbd4ccccdu;break;
  case 32:weighted.flag.token=note.flags[14].token=14;break;
  case 33:q.method=GSC_ACTOR_ANIMATION_FLAGGED_KNOB;break;
  case 34:memset(q.notify,'q',sizeof(q.notify));break;
  case 35:cod1GenericDefinitions[14].flags=0;break;
  case 36:a->alive=1;break;
  case 37:a->scriptedController.invalid=1;break;
  }
  if(ActorMapPendingCommand(a,&q)!=(k<2)){
   fprintf(stderr,"unexpected paused restart eligibility base=%d case=%d\n",a->turretMount.currentStack[0],k);
   exit(1);
  }
  assert(weighted.registrationGeneration==(k==24?0:8)&&note.pending[14]==(k==16?8:0));
  assert(a->critical.command_count==1&&a->critical.commands[0].state==6&&a->critical.stack[0]==6);
  automaticChecks++;
 }
 *a=saved;memset(r,0,sizeof(*r));
}
static unsigned gaitChecks;
static void gaitBucket(cod1ActorRecord_t*a){
 cod1ActorRecord_t saved=*a;
 const unsigned methods[]={GSC_ACTOR_ANIMATION_KNOB_ALL,GSC_ACTOR_ANIMATION_FLAGGED_KNOB,
  GSC_ACTOR_ANIMATION_SET,GSC_ACTOR_ANIMATION_KNOB,GSC_ACTOR_ANIMATION_FLAGGED_ALL,
  GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART,GSC_ACTOR_ANIMATION_FLAGGED_RESTART};
 GscActorAnimationRequest clear={0};
 clear.method=GSC_ACTOR_ANIMATION_CLEAR;clear.animation[0].ordinal=14;
 clear.scalar_bits[0]=0x3f19999a;
 assert(ActorMapPendingCommand(a,&clear));
 for(unsigned op=0;op<7;op++)for(int k=0;k<23;k++){
  const int all=!op||op==4||op==5,named=op==1||op>=4;
  GscActorAnimationRequest q={0};
  cod1GenericDefinitions[5]=(c1agt14Definition_t){1,0,0};
  cod1GenericDefinitions[7]=(c1agt14Definition_t){1,1,5};
  cod1GenericDefinitions[9]=(c1agt14Definition_t){1,0,7};
  cod1GenericDefinitions[14]=(c1agt14Definition_t){op==0||op==2,0,9};
  q.method=methods[op];q.animation[0].ordinal=14;q.animation[1].ordinal=all?5:0;
  q.scalar_bits[0]=0x3f800000u;q.scalar_bits[1]=0x3f000000u;q.scalar_bits[2]=0x3f800000u;
  if(named)strcpy(q.notify,"move");
  weighted=(c1XAnimRow_t){{0,.6f},{0}};
  switch(k){
  case 1:q.scalar_bits[0]=0x3dcccccdu;q.scalar_bits[2]=0x3fa00000u;break;
  case 2:weighted.server.currentWeight=0;if(named)weighted.flag.token=15;break;
  case 3:q.animation[0].ordinal=0;break;
  case 4:q.animation[0].ordinal=C1GA_COUNT;break;
  case 5:q.animation[1].ordinal=all?0:5;break;
  case 6:q.animation[1].ordinal=14;break;
  case 7:q.animation[1].ordinal=C1GA_COUNT;break;
  case 8:cod1GenericDefinitions[14].parent=all?2:0;break;
  case 9:cod1GenericDefinitions[9].children=0;break;
  case 10:if(named)q.notify[0]=0;else strcpy(q.notify,"x");break;
  case 11:memset(q.notify,'x',sizeof(q.notify));break;
  case 12:weighted.flag.token=9;break;
  case 13:weighted.server.currentWeight=NAN;break;
  case 14:weighted.server.goalWeight=1.1f;break;
  case 15:q.scalar_bits[0]=0x3f800001u;break;
  case 16:q.scalar_bits[1]=0x7f800000u;break;
  case 17:q.scalar_bits[2]=0xbf800000u;break;
  case 18:a->mapPath.frame--;break;
  case 19:a->scriptedController.selectionSerial=0;break;
  case 20:a->scriptedController.currentSource=GSC_MAP_DEATH;break;
  case 21:a->mapPath.goal++;break;
  case 22:q.method=511;break;
  }
  assert(ActorMapPendingCommand(a,&q)==(k<=2));gaitChecks++;
  *a=saved;
 }
 memset(cod1GenericDefinitions,0,sizeof(cod1GenericDefinitions));memset(&weighted,0,sizeof(weighted));
}
int main(void){
 C1MapPoseCall c={0};
 cod1ActorRecord_t*a=cod1Actors,saved;
 int cases=0,base,claim,i,j,k,category,now=3200;
 int durations[]={-500,-50,0,50,500};
 int starts[]={0,2100,2699,2700,2701,3149,3150,3151,3200};
 c.request.now=now;c.request.generation=55;c.borrowed=&c;
 assert(GscMapOrdinarySource(GSC_MAP_DEATH)&&!strcmp(GscMapOrdinaryModule(GSC_MAP_DEATH),"animscripts/death"));
 assert(!GscMapOrdinarySource(4)&&!GscMapOrdinarySource(0));
 for(i=1;i<=4;++i)for(j=0;j<2+(i==3);++j){
  cod1ActorScriptedController_t*m=&a->scriptedController;
  const int count=(i==4||(i==1&&!j)||j==2)?0:4;
  unsigned char*p=(unsigned char*)a->defaults.pathWords;
  memset(a,0,sizeof(*a));released=traces=0;
  a->owner.epoch=101;a->serial=m->actorSerial=47;m->entered=1;
  a->turretMount.currentStack[0]=4;a->critical.stack[0]=6;
  a->critical.command_count=1;a->critical.commands[0].operation=1;a->critical.commands[0].state=6;
  m->currentSource=i;m->lastSelectionFrame=54;m->selectionSerial=105;
  a->goal.assigned=j;a->goal.assignment=j?13:1;a->goalGraphReceipt=9;
  a->goal.position[1]=-48;
  if(i!=4){
   a->mapPath.goal=a->goal.assignment;a->mapPath.source=i;
   a->mapPath.frame=m->lastSelectionFrame;a->mapPath.category=i==1||j==2?7:1;
  }
  if(count){
   a->pathGraphReceipt=a->goalGraphReceipt;C1PFSetShort(p,0x380,count);C1PFSetShort(p,0x382,7);
  }
  assert(ActorMapGoalDeath(a)&&ActorMapPendingCommand(a,NULL)==(i!=4));
  if(i!=4)gaitBucket(a);
#define BAD_DEATH(field) do{ ++field;saved=*a;assert(!ActorMapDeathStep(&c)&&!memcmp(a,&saved,sizeof(saved)));--field; }while(0)
  BAD_DEATH(a->combat.receipt);BAD_DEATH(a->combat.enemy.epoch);BAD_DEATH(a->turretMount.requestedGun.epoch);
  BAD_DEATH(a->pathGraphReceipt);BAD_DEATH(a->mapPath.goal);BAD_DEATH(a->mapPath.frame);
  BAD_DEATH(a->mapPath.deathSelection);BAD_DEATH(a->mapPath.deathFrom);BAD_DEATH(m->actorSerial);
  BAD_DEATH(a->turretMount.claimedNode40);BAD_DEATH(a->pathPlanning);BAD_DEATH(a->mapPath.source);
  if(count){
   C1PFSetShort(p,0x382,count-1);assert(!ActorMapDeathStep(&c));
   C1PFSetShort(p,0x382,33);assert(!ActorMapDeathStep(&c));C1PFSetShort(p,0x382,7);
  }
#undef BAD_DEATH
  if(i==4)for(int base=1;base<=2;++base){
   cod1ActorRecord_t scripted=*a;
   a->turretMount.currentStack[0]=base;
   a->combat.active=1;a->combat.receipt=a->goalGraphReceipt;
   a->combat.enemy.epoch=a->owner.epoch;
   assert(ActorMapGoalDeath(a));
   ++a->combat.receipt;assert(!ActorMapGoalDeath(a));--a->combat.receipt;
   assert(ActorMapDeathStep(&c)&&ActorMapDeathSource(a)&&ActorMapBaseDeath(a));
   assert(a->mapPath.goal==a->goal.assignment&&a->mapPath.deathSelection==105&&a->mapPath.deathFrom==4);
   assert(a->combat.active&&!memcmp(&a->goal,&scripted.goal,sizeof(a->goal)));
   ++a->combat.receipt;assert(!ActorMapDeathSource(a)&&!ActorMapBaseDeath(a));--a->combat.receipt;
   *a=scripted;
  }
  saved=*a;assert(ActorMapDeathStep(&c)&&ActorMapDeathSource(a)&&!released);
  assert(!memcmp(&saved.goal,&a->goal,sizeof(a->goal))&&a->goalGraphReceipt==9);
  assert(!memcmp(saved.defaults.pathWords,p,sizeof(saved.defaults.pathWords)));
  assert(a->mapPath.deathFrom==i&&a->mapPath.deathSelection==105&&a->mapPath.deathGoal==a->goal.assignment);
  assert(!ActorMapPendingCommand(a,NULL)&&!a->combat.active&&!a->combat.receipt);
  m->currentSource=GSC_MAP_DEATH;assert(!ActorMapDeathSource(a));++m->selectionSerial;
  assert(ActorMapDeathSource(a)&&ActorMapMovementState(a));
  ++m->selectionSerial;assert(!ActorMapDeathSource(a));--m->selectionSerial;
  ++a->mapPath.deathGoal;assert(!ActorMapDeathSource(a));--a->mapPath.deathGoal;
  assert(ActorMapDeathStep(&c)&&ActorMapDeathSource(a));
  C1PFSetWord(p,0x380,0);a->pathGraphReceipt=0;m->timer28=401;
  assert(ActorMapDeathSource(a)&&ActorMapMovementState(a));
 }
 puts("PASS 9 base-4 deaths retaining stop, run, separating walk and script goals across SET 6");
 for(i=1;i<=3;i++)for(j=0;j<2;j++){
  cod1ActorScriptedController_t*m=&a->scriptedController;
  unsigned char*p=(unsigned char*)a->defaults.pathWords;
  memset(a,0,sizeof(*a));released=traces=0;
  a->owner.epoch=101;a->serial=m->actorSerial=47;m->entered=1;
  a->turretMount.currentStack[0]=4;a->critical.stack[0]=6;
  a->critical.command_count=1;a->critical.commands[0].operation=1;a->critical.commands[0].state=6;
  m->currentSource=a->mapPath.source=i;m->lastSelectionFrame=a->mapPath.frame=54;
  m->selectionSerial=105;a->mapPath.category=i==1?7:1;
  a->goal.changed=1;a->goal.assigned=j;a->positionAssignment=j?0:4;
  a->goal.assignment=4;a->mapPath.goal=3;a->goalGraphReceipt=9;
  a->goal.position[1]=-48;
  assert(ActorMapGoalDeath(a)&&ActorMapPendingCommand(a,NULL));
#define BAD_CHANGE(expr) do{cod1ActorRecord_t before=*a;expr;saved=*a; \
   assert(!ActorMapGoalDeath(a)&&!ActorMapPendingCommand(a,NULL)); \
   assert(!ActorMapDeathStep(&c)&&!memcmp(a,&saved,sizeof(saved)));*a=before;}while(0)
  BAD_CHANGE(a->mapPath.goal=0);BAD_CHANGE(a->mapPath.goal=5);
  BAD_CHANGE(a->goal.changed=0);BAD_CHANGE(a->goalGraphReceipt=0);
  BAD_CHANGE(a->positionAssignment=3);BAD_CHANGE(a->pathGraphReceipt=9);
  BAD_CHANGE(a->mapPath.frame--);BAD_CHANGE(a->mapPath.kind=1);
  BAD_CHANGE(a->mapPath.category=4);BAD_CHANGE(a->mapPath.source++);
  BAD_CHANGE(a->mapPath.deathSelection=105);BAD_CHANGE(m->actorSerial++);
  BAD_CHANGE(C1PFSetShort(p,0x382,1));
  BAD_CHANGE(C1PFSetShort(p,0x380,1);C1PFSetShort(p,0x382,1);a->pathGraphReceipt=9);
#undef BAD_CHANGE
  saved=*a;assert(ActorMapDeathStep(&c)&&ActorMapDeathSource(a)&&!released);
  assert(!memcmp(&saved.goal,&a->goal,sizeof(a->goal))&&a->goalGraphReceipt==9);
  assert(a->mapPath.goal==4&&a->mapPath.deathGoal==4&&a->mapPath.deathFrom==i);
  assert(a->mapPath.deathSelection==105&&!ActorMapPendingCommand(a,NULL));
  m->currentSource=GSC_MAP_DEATH;++m->selectionSerial;
  assert(ActorMapDeathStep(&c)&&ActorMapDeathSource(a));
 }
 puts("PASS goal replacement before lethal SET 6, six outgoing selections and stale route refusals");
  /* A lethal hit has popped state 10. Its outgoing selection at the
   * original node still owns the frame until SET 6 replaces the MAIN.
   * Include a transition that moved beyond the arrival radius. */
  for(int outside=0;outside<=1;outside++)for(j=0;j<=1;j++){
   cod1ActorScriptedController_t*m=&a->scriptedController;
   C1MCPrepared row={0};
   memset(a,0,sizeof(*a));released=traces=0;
   a->owner.epoch=101;a->serial=m->actorSerial=a->scriptedAux.actorSerial=row.lease.serial=47;
   a->scriptedAux.revision=7;m->entered=m->initialized=1;
   a->turretMount.currentStack[0]=4;a->critical.stack[0]=6;
   a->critical.command_count=1;a->critical.commands[0].operation=1;a->critical.commands[0].state=6;
   a->custom244.program=55;a->custom244.runtime=m->runtime=14;
   a->custom244.module=71;a->custom244.function=767;
   memcpy(a->customLabel248,"<custom>",9);
   m->currentSource=a->mapPath.source=GSC_MAP_CUSTOM;m->lastSelectionFrame=a->mapPath.frame=54;
   m->nativeClass268=a->mapPath.kind=1;m->timer28=500;
   m->initTask=a->mapPath.directInit=21;
   a->mapPath.directTree=a->mapPath.push.tree=cod1FaceFrames[0].identity=83;
   a->mapPath.push.selection=104;a->mapPath.push.frame=51;m->selectionSerial=105;
   a->mapPath.push.registration=3;
   a->mapPath.category=a->defaults.allocation.cell025c=3;a->nativeMode264=j?3:0;
   a->defaults.allocation.cell0120=5;a->defaults.allocation.cell0134=1;
   a->goal.assigned=a->goal.assignment=a->initialGoalAssignment=a->mapPath.goal=a->rawGoalCell078f=1;
   a->goalGraphReceipt=9;
   assert(ActorMapGoalDeath(a)&&DeathReady(&row,55)&&!ActorMapPendingCommand(a,NULL));
   /* An earlier actor can sample this peer before it consumes SET 6.
    * A physical trace, tag read or pending animation gets no such grant. */
   cod1ActorLease_t peer;
   a->spatial.linked=1;a->owner.slot=490;a->owner.generation=4;
   row.lease.entity=a->owner;cod1Sentients->defaults.team=1;
#define SEE_CUSTOM() ActorMapDeathSightLease(&row.lease.entity,&peer)
   /* A separate tracking thread can wake in the trigger wave with
    * this exact SET 6 pending. Validation has no request. The command
    * must then prove its own payload against the same closed frame. */
   GscActorAnimationRequest angle={0};
   GscActorLookRequest look={GSC_ACTOR_LOOK_AIM_AT_POS};
   angle.method=GSC_ACTOR_ANIMATION_ORIENT_MODE;strcpy(angle.notify,"face angle");
   angle.scalar_bits[0]=0x43070000;angle.runtime_identity=m->runtime;angle.catalog_identity=m->catalog=52;
   level.previousTime=cod1FaceFrames->tick=178400;level.time=178450;
   cod1FaceFrames->done=1;cod1FaceFrames->frame=54;
#define MAY_FACE(q) ActorMapAnimationLease(&row.lease.entity,&peer,(q),NULL)
   assert(MAY_FACE(NULL)&&MAY_FACE(&angle)&&!ActorMapPendingCommand(a,&angle));
   assert(!ActorMapAnimationLease(&row.lease.entity,&peer,NULL,&look));
   /* An outgoing aim waiter drops the existing shoot group. It has
    * no authority to start another clip or set a different binding. */
   {
    static const unsigned nodes[]={42,40,41,17,15,16};
    GscActorAnimationRequest end={0};
    Registration note={0};C1GARecord prior=*cod1GenericActors;
    c1XAnimRow_t root={{1,.25f,1},{0}};
    shoot=&root;cod1GenericActors->notify=&note;
    end.method=GSC_ACTOR_ANIMATION_SET;end.animation[0].ordinal=13;
    end.scalar_bits[1]=0x3e4ccccdu;end.scalar_bits[2]=0x3f800000u;
    end.runtime_identity=m->runtime;end.catalog_identity=m->catalog;
    memcpy(a->aimNodes154,nodes,sizeof(nodes));
    cod1GenericDefinitions[13].children=3;
    cod1GenericDefinitions[14].parent=13;cod1GenericDefinitions[14].children=3;
    for(int k=15;k<=17;k++)cod1GenericDefinitions[k].parent=14;
    saved=*a;
    assert(MAY_FACE(&end)&&!ActorMapPendingCommand(a,&end)&&!memcmp(a,&saved,sizeof(saved)));
#define NO_END(field,value) do{unsigned char temp[sizeof(field)];memcpy(temp,&(field),sizeof(field));     (field)=(value);assert(!MAY_FACE(&end));memcpy(&(field),temp,sizeof(field));assert(MAY_FACE(&end));}while(0)
    NO_END(end.method,GSC_ACTOR_ANIMATION_CLEAR);NO_END(end.method,GSC_ACTOR_ANIMATION_KNOB);
    NO_END(end.method,GSC_ACTOR_ANIMATION_AIM_NODES);NO_END(end.notify[0],'x');
    NO_END(end.scalar_bits[0],0x3f800000u);NO_END(end.scalar_bits[1],0x7f800000u);
    NO_END(end.scalar_bits[1],0xbf800000u);NO_END(end.scalar_bits[2],0);
    NO_END(end.animation[0].ordinal,14);NO_END(end.animation[0].ordinal,39);
    NO_END(end.animation[1].ordinal,13);NO_END(end.animation[5].ordinal,42);
    NO_END(end.runtime_identity,99);NO_END(end.catalog_identity,99);
    NO_END(a->aimNodes154[0],0);NO_END(a->aimNodes154[3],42);
    NO_END(cod1GenericDefinitions[13].children,0);NO_END(cod1GenericDefinitions[13].flags,2);
    NO_END(cod1GenericDefinitions[15].parent,0);NO_END(cod1GenericDefinitions[16].children,1);
    NO_END(shoot,NULL);NO_END(root.flag.token,14);NO_END(root.server.goalWeight,0);
    NO_END(root.server.goalWeight,1.1f);NO_END(root.server.currentWeight,NAN);
    NO_END(cod1GenericActors->notify,NULL);NO_END(note.pending[13],3);NO_END(note.pendingTick[13],20);
    NO_END(note.flags[13].token,14);NO_END(cod1FaceFrames->done,0);NO_END(cod1FaceFrames->open,1);
    NO_END(cod1FaceFrames->count,1);NO_END(cod1FaceFrames->tick,level.time);
    NO_END(cod1FaceFrames->identity,9);NO_END(cod1ActorReserve.record,cod1GenericActors);
    NO_END(m->actorSerial,9);NO_END(a->mapPath.push.selection,0);NO_END(failure,2);
#undef NO_END
    assert(!memcmp(a,&saved,sizeof(saved))&&root.server.goalWeight==1&&!note.serial);
    memset(cod1GenericDefinitions,0,sizeof(cod1GenericDefinitions));
    memset(a->aimNodes154,0,sizeof(a->aimNodes154));*cod1GenericActors=prior;shoot=NULL;
   }
#define WRONG_ANGLE(edit) do{GscActorAnimationRequest bad=angle;edit;assert(!MAY_FACE(&bad));}while(0)
   WRONG_ANGLE(bad.method=GSC_ACTOR_ANIMATION_CLEAR);
   WRONG_ANGLE(bad.method=GSC_ACTOR_ANIMATION_AIM_NODES);
   WRONG_ANGLE(strcpy(bad.notify,"face default"));WRONG_ANGLE(strcpy(bad.notify,"face direction"));
   WRONG_ANGLE(strcpy(bad.notify,"face anglex"));WRONG_ANGLE(bad.notify[0]=0);
   WRONG_ANGLE(bad.animation[0].ordinal=14);WRONG_ANGLE(bad.animation[5].ordinal=14);
   WRONG_ANGLE(bad.scalar_bits[1]=1);WRONG_ANGLE(bad.scalar_bits[2]=1);
   WRONG_ANGLE(++bad.runtime_identity);WRONG_ANGLE(++bad.catalog_identity);
#undef WRONG_ANGLE
#define NO_FRAME(edit) do{C1FaceFrame keep=*cod1FaceFrames;edit;assert(!MAY_FACE(NULL)&&!MAY_FACE(&angle));*cod1FaceFrames=keep;}while(0)
   NO_FRAME(cod1FaceFrames->open=1);NO_FRAME(cod1FaceFrames->done=0);
   NO_FRAME(cod1FaceFrames->count=1);NO_FRAME(cod1FaceFrames->nextNote=1);
   NO_FRAME(++cod1FaceFrames->identity);NO_FRAME(--cod1FaceFrames->frame);NO_FRAME(++cod1FaceFrames->frame);
   NO_FRAME(cod1FaceFrames->tick=level.time);NO_FRAME(--cod1FaceFrames->tick);
#undef NO_FRAME
   cod1ActorReserve.record=cod1GenericActors;assert(!MAY_FACE(NULL)&&!MAY_FACE(&angle));cod1ActorReserve.record=NULL;
   for(failure=14;failure<=16;failure++)assert(!MAY_FACE(NULL)&&!MAY_FACE(&angle));failure=0;
   ++row.lease.entity.generation;assert(!MAY_FACE(NULL)&&!MAY_FACE(&angle));--row.lease.entity.generation;
   saved=*a;
   assert(SEE_CUSTOM()&&!memcmp(&peer,&row.lease,sizeof(peer))&&!memcmp(&saved,a,sizeof(saved)));
   assert(!ActorMapPendingTagLease(&row.lease.entity,&peer)&&!ActorMapFallingLease(&row.lease.entity,&peer,1));
   for(failure=14;failure<=16;failure++)assert(!SEE_CUSTOM());failure=0;
   ++row.lease.entity.generation;assert(!SEE_CUSTOM());--row.lease.entity.generation;
   ++cod1FaceFrames[0].identity;assert(!SEE_CUSTOM());--cod1FaceFrames[0].identity;
   cod1Sentients->defaults.team=2;assert(SEE_CUSTOM());
   cod1Sentients->defaults.team=3;assert(!SEE_CUSTOM());cod1Sentients->defaults.team=1;
   a->spatial.linked=0;assert(!SEE_CUSTOM());a->spatial.linked=1;
   cod1ActorEngineSceneBusyEpoch=a->owner.epoch;assert(!SEE_CUSTOM());cod1ActorEngineSceneBusyEpoch=0;
   cod1NormalRecords[0]=a;assert(!SEE_CUSTOM());cod1NormalRecords[0]=NULL;
   cod1MapTrees.projection[0].queued.selection=1;assert(!SEE_CUSTOM());cod1MapTrees.projection[0].queued.selection=0;
   a->motion.busy=1;assert(!SEE_CUSTOM());a->motion.busy=0;
   assert(SEE_CUSTOM()&&!memcmp(&saved,a,sizeof(saved)));
   assert(!DeathReady(&row,54)&&!DeathReady(&row,56));
   for(failure=14;failure<=16;failure++)assert(!DeathReady(&row,55));failure=0;
   ++cod1FaceFrames[0].identity;assert(!DeathReady(&row,55));--cod1FaceFrames[0].identity;
   ++row.lease.serial;assert(!DeathReady(&row,55));--row.lease.serial;
#define BAD_CUSTOM(edit) do{cod1ActorRecord_t before=*a;edit;saved=*a; \
   assert(!ActorMapGoalDeath(a)&&!DeathReady(&row,55)&&!SEE_CUSTOM()&&!MAY_FACE(&angle)); \
   assert(!ActorMapDeathStep(&c)&&!memcmp(a,&saved,sizeof(saved)));*a=before;}while(0)
   BAD_CUSTOM(a->mapPath.kind=0);BAD_CUSTOM(m->nativeClass268=0);BAD_CUSTOM(m->currentSource=3);
   BAD_CUSTOM(a->mapPath.source=1);BAD_CUSTOM(a->mapPath.frame--);BAD_CUSTOM(a->mapPath.goal++);
   BAD_CUSTOM(a->mapPath.push.frame=55);BAD_CUSTOM(a->mapPath.push.selection++);
   BAD_CUSTOM(a->mapPath.push.tree++);BAD_CUSTOM(a->mapPath.push.lower++);BAD_CUSTOM(a->mapPath.push.heldNode=1);
   BAD_CUSTOM(a->mapPath.directInit++);BAD_CUSTOM(a->mapPath.releasedSerial=1);
   BAD_CUSTOM(a->goal.assignment++);BAD_CUSTOM(a->initialGoalAssignment++);BAD_CUSTOM(a->rawGoalCell078f=0);
   BAD_CUSTOM(a->mapPath.replacement=2);BAD_CUSTOM(a->goalGraphReceipt=0);BAD_CUSTOM(a->pathGraphReceipt=9);
   BAD_CUSTOM(a->combat.active=1);BAD_CUSTOM(a->turretMount.claimedNode40=1);
   BAD_CUSTOM(a->custom244.runtime++);BAD_CUSTOM(a->custom244.program++);BAD_CUSTOM(a->custom244.module=-1);
   BAD_CUSTOM(a->customLabel248[0]=0);BAD_CUSTOM(a->customReturn.selection=104);BAD_CUSTOM(m->resumed4=1);
   BAD_CUSTOM(a->scriptedAux.link=1);BAD_CUSTOM(a->scriptedAux.record=1);BAD_CUSTOM(a->scriptedAux.actorSerial++);
   BAD_CUSTOM(a->mapPath.deathSelection=105);BAD_CUSTOM(a->mapPath.deathFrom=GSC_MAP_CUSTOM);
   BAD_CUSTOM(a->mapPath.contact.serial=2);BAD_CUSTOM(a->mapTraverse.serial=1);
   BAD_CUSTOM(a->mapPath.category=7);BAD_CUSTOM(m->timer28=215);
   BAD_CUSTOM(a->mapPath.push.leftFrame=53);
   if(outside){
    a->rawGoalCell078f=0;a->mapPath.push.leftFrame=53;
    assert(ActorMapGoalDeath(a)&&DeathReady(&row,55)&&SEE_CUSTOM()&&MAY_FACE(NULL)&&MAY_FACE(&angle));
    BAD_CUSTOM(a->mapPath.push.leftFrame=50);BAD_CUSTOM(a->mapPath.push.leftFrame=55);
    BAD_CUSTOM(a->customReturn.leftFrame=53);BAD_CUSTOM(a->mapPath.push.frame=54);
   }
#undef BAD_CUSTOM
#undef SEE_CUSTOM
#undef MAY_FACE
   saved=*a;assert(ActorMapDeathStep(&c)&&ActorMapDeathSource(a)&&!released);
   assert(a->mapPath.deathFrom==GSC_MAP_CUSTOM&&a->mapPath.deathSelection==105&&a->mapPath.deathGoal==1);
   assert(!memcmp(&saved.goal,&a->goal,sizeof(a->goal))&&a->goalGraphReceipt==9);
   assert(a->mapPath.category==(j?3:4)&&a->mapPath.kind==0&&a->defaults.allocation.cell0120==1);
   --m->selectionSerial;assert(!ActorMapDeathSource(a));++m->selectionSerial;
   ++a->mapPath.push.tree;assert(!ActorMapDeathSource(a));--a->mapPath.push.tree;
   m->nativeClass268=0;a->defaults.allocation.cell025c=a->mapPath.category;
   a->defaults.allocation.cell0134=a->nativeMode264=0;
   assert(ActorMapDeathSource(a));
   m->currentSource=GSC_MAP_DEATH;m->lastSelectionFrame=55;++m->selectionSerial;
   assert(!ActorMapDeathSource(a));
   memset(&a->mapPath.push,0,sizeof(a->mapPath.push));
   assert(ActorMapDeathSource(a)&&ActorMapMovementState(a));
   a->mapPath.push.leftFrame=53;assert(!ActorMapDeathSource(a));a->mapPath.push.leftFrame=0;
   ++a->mapPath.deathSelection;assert(!ActorMapDeathSource(a));--a->mapPath.deathSelection;
   ++a->mapPath.deathGoal;assert(!ActorMapDeathSource(a));--a->mapPath.deathGoal;
   assert(ActorMapDeathStep(&c)&&ActorMapDeathSource(a)&&a->mapPath.category==4);
  }
  puts("PASS pending custom angle, receiver preflight, exact closed frame, stale payloads and reserve refusals");
  puts("PASS interrupted custom arrival inside and outside the radius, SET 6, death selection and stale owners");
  /* Two successive pain selections over the same base can leave only
  * the latest receipt when damage pops the overlay and queues SET 6. */
 for(j=0;j<=1;++j){
  cod1ActorScriptedController_t*m=&a->scriptedController;
  unsigned char*p=(unsigned char*)a->defaults.pathWords;
  memset(a,0,sizeof(*a));released=traces=0;
  a->owner.epoch=101;a->serial=m->actorSerial=47;m->entered=1;
  a->turretMount.currentStack[0]=4;a->critical.stack[0]=6;
  a->critical.command_count=1;a->critical.commands[0].operation=1;a->critical.commands[0].state=6;
  m->currentSource=a->mapPath.source=GSC_MAP_PAIN;m->lastSelectionFrame=a->mapPath.frame=54;
  m->selectionSerial=105;a->mapPath.category=4;a->defaults.allocation.cell0120=1;
  a->goal.assigned=j;a->mapPath.goal=a->goal.assignment=j?13:1;a->goalGraphReceipt=9;
  a->goal.position[1]=-48;
  assert(ActorMapGoalDeath(a)&&ActorMapPendingCommand(a,NULL));
#define BAD_PAIN(x,y) do{cod1ActorRecord_t before=*a;(x)=(y);saved=*a; \
  assert(!ActorMapGoalDeath(a)&&!ActorMapPendingCommand(a,NULL)); \
  assert(!ActorMapDeathStep(&c)&&!memcmp(a,&saved,sizeof(saved)));*a=before;}while(0)
  BAD_PAIN(a->mapPath.category,7);BAD_PAIN(a->defaults.allocation.cell0120,0);
  BAD_PAIN(a->mapPath.kind,1);BAD_PAIN(m->nativeClass268,1);
  BAD_PAIN(a->mapPath.source,1);BAD_PAIN(m->currentSource,GSC_MAP_DEATH);
  BAD_PAIN(a->mapPath.frame,53);BAD_PAIN(a->mapPath.goal,99);BAD_PAIN(m->selectionSerial,UINT64_MAX);
  BAD_PAIN(m->actorSerial,48);BAD_PAIN(a->goalGraphReceipt,0);BAD_PAIN(a->combat.active,1);
  BAD_PAIN(a->mapPath.deathFrom,1);BAD_PAIN(a->mapPath.deathSelection,104);
  BAD_PAIN(a->turretMount.claimedNode40,1);BAD_PAIN(a->pathGraphReceipt,9);
  /* The companion lifetime test exercises the actual SET 6 queue guard. */
#undef BAD_PAIN
  C1PFSetShort(p,0x380,1);C1PFSetShort(p,0x382,1);a->pathGraphReceipt=9;
  assert(!ActorMapGoalDeath(a));C1PFSetWord(p,0x380,0);a->pathGraphReceipt=0;
  saved=*a;assert(ActorMapDeathStep(&c)&&ActorMapDeathSource(a)&&!released);
  assert(!memcmp(&saved.goal,&a->goal,sizeof(a->goal))&&a->goalGraphReceipt==9);
  assert(a->mapPath.deathFrom==GSC_MAP_PAIN&&a->mapPath.deathSelection==105&&a->mapPath.deathGoal==a->goal.assignment);
  assert(!ActorMapPendingCommand(a,NULL));
  --m->selectionSerial;assert(!ActorMapDeathSource(a));++m->selectionSerial;
  m->currentSource=GSC_MAP_DEATH;assert(!ActorMapDeathSource(a));++m->selectionSerial;
  assert(ActorMapDeathSource(a)&&ActorMapMovementState(a));
  ++a->mapPath.deathSelection;assert(!ActorMapDeathSource(a));--a->mapPath.deathSelection;
  ++a->mapPath.deathGoal;assert(!ActorMapDeathSource(a));--a->mapPath.deathGoal;
  a->mapPath.deathFrom=GSC_MAP_DEATH;assert(!ActorMapDeathSource(a));a->mapPath.deathFrom=GSC_MAP_PAIN;
  assert(ActorMapDeathStep(&c)&&ActorMapDeathSource(a));
 }
 puts("PASS retained pain source on base 4, SET 6 and next death selection, assigned and initial goals");
 for(i=GSC_MAP_TURRET_FIRST;i<GSC_MAP_TURRET_LIMIT;i++)for(j=0;j<2;j++){
  cod1ActorScriptedController_t*m=&a->scriptedController;
  memset(a,0,sizeof(*a));released=traces=0;
  a->owner.epoch=101;a->turretMount.serial=a->serial=47;
  a->turretMount.initialized=a->turretMount.claimedNode40Known=1;
  a->turretMount.currentStack[0]=3;a->critical.stack[0]=6;
  a->critical.command_count=1;a->critical.commands[0].operation=1;a->critical.commands[0].state=6;
  a->mapTurret.program=55;a->mapTurret.gun=(GscEntityRef){89,101,77};a->mapTurret.source=i;
  a->mapPath.source=m->currentSource=j?GSC_MAP_PAIN:i;a->mapPath.category=j?4:7;
  a->mapPath.frame=m->lastSelectionFrame=54;m->selectionSerial=105;
  a->goal.assigned=1;a->goal.assignment=a->mapPath.goal=13;
  a->goalGraphReceipt=9;a->goal.position[1]=-48;
  assert(ActorMapGunnerDeath(a));
  a->turretMount.occupiedGun=a->turretMount.requestedGun=a->mapTurret.gun;
  a->turretMount.mounted=1;assert(!ActorMapDeathStep(&c));
  {
   cod1ActorRecord_t saved=*a,valid;
   cod1ActorLease_t lease;
   GscActorAnimationRequest cmd={0};
   assert(ActorClockLease(&a->owner,&lease));
   m->actorSerial=a->serial;m->entered=1;
   m->runtime=cmd.runtime_identity=27;m->catalog=cmd.catalog_identity=31;
   a->scriptedAux.link=FRESH_LINK_UNATTACHED;a->scriptedAux.record=FRESH_AUX_EMPTY;
   cmd.method=GSC_ACTOR_ANIMATION_SET_TURRET;cmd.animation[0].ordinal=33;
   assert(!ActorMapPendingGunner(&lease,&cmd));
   mountPhysical=1;
   assert(ActorMapAnimationLease(&a->owner,&lease,NULL,NULL)==!j);
   assert(ActorMapAnimationLease(&a->owner,&lease,&cmd,NULL)==!j);
   cmd.method=GSC_ACTOR_ANIMATION_KNOB_RESTART;
   assert(!ActorMapAnimationLease(&a->owner,&lease,&cmd,NULL));
   a->turretAnim11B4=33;a->turretAnimRuntime=27;a->turretAnimCatalog=31;
   assert(ActorMapAnimationLease(&a->owner,&lease,&cmd,NULL)==!j);
   valid=*a;
#define BAD_GUN(field) do{++a->field;assert(!ActorMapPendingGunner(&lease,&cmd));*a=valid;}while(0)
   BAD_GUN(turretAnimRuntime);BAD_GUN(turretAnimCatalog);BAD_GUN(turretAnim11B4);
   BAD_GUN(turretMount.occupiedGun.generation);BAD_GUN(turretMount.requestedGun.slot);
   BAD_GUN(mapTurret.program);BAD_GUN(mapPath.goal);BAD_GUN(mapPath.frame);
   BAD_GUN(scriptedController.actorSerial);BAD_GUN(scriptedController.resumed4);
   BAD_GUN(scriptedController.invalid);BAD_GUN(scriptedController.nativeClass268);
   BAD_GUN(scriptedAux.record);BAD_GUN(scriptedAux.link);BAD_GUN(motion.busy);
#undef BAD_GUN
   cmd.notify[0]='x';assert(!ActorMapPendingGunner(&lease,&cmd));cmd.notify[0]=0;
   cmd.animation[1].ordinal=5;assert(!ActorMapPendingGunner(&lease,&cmd));cmd.animation[1].ordinal=0;
   cmd.method=GSC_ACTOR_ANIMATION_SET;assert(!ActorMapPendingGunner(&lease,&cmd));
   *a=saved;mountPhysical=0;
  }
  a->turretMount.mounted=0;
  memset(&a->turretMount.requestedGun,0,sizeof(GscEntityRef));
  memset(&a->turretMount.occupiedGun,0,sizeof(GscEntityRef));
  ++a->mapTurret.program;assert(!ActorMapDeathStep(&c));--a->mapTurret.program;
  assert(ActorMapDeathStep(&c)&&ActorMapDeathSource(a)&&!released);
  assert(a->goal.assignment==13&&a->mapPath.goal==13&&a->goal.position[1]==-48&&a->goal.assigned);
  m->currentSource=GSC_MAP_DEATH;assert(ActorMapMovementState(a));
  ++a->mapTurret.gun.epoch;assert(!ActorMapDeathSource(a));
 }
 puts("PASS 64 gunner deaths with an existing script goal and no invented combat state");
 for(base=1;base<=2;++base)for(claim=0;claim<2;++claim)
 for(i=0;i<9;++i)for(j=0;j<5;++j)for(k=0;k<2;++k)for(category=1;category<=8;++category){
  int start=starts[i],dur=durations[j];
  int sample=category!=8&&(!start||k||(dur<0&&start-dur<now));
  memset(a,0,sizeof(*a));released=traces=0;
  a->turretMount.currentStack[0]=base;a->combat.active=1;a->critical.stack[0]=6;
  a->combat.receipt=a->goalGraphReceipt=9;a->goal.assignment=a->mapPath.goal=13;
  a->critical.command_count=1;a->critical.commands[0].operation=1;a->critical.commands[0].state=6;
  cod1Sentients->rawGoal.node0040=claim?142:0;a->defaults.allocation.cell025c=category;
  a->pose.disabled=k;a->pose.start=start;a->pose.duration=dur;
  a->pose.bodyPitch=5;a->pose.feetPitch=-5;
  {
   GscActorAnimationRequest q={0};
   cod1ActorScriptedController_t*m=&a->scriptedController;
   m->lastSelectionFrame=a->mapPath.frame=54;m->entered=1;m->selectionSerial=90;
   m->currentSource=a->mapPath.source=base==1?GSC_MAP_COVER_FIRST:GSC_MAP_COMBAT;
   m->nativeClass268=a->mapPath.kind=1;
   if(!claim&&!i&&!j&&!k&&category==1){
    const int previous=m->currentSource;
    /* An outgoing pose can still request state 8. The zero life word
     * keeps SET 6 as the only operation. Check the real consumer below. */
    assert(Cod1ActorCriticalBegin(&a->critical,0)==COD1_CRITICAL_READ_LABEL);
    assert(a->critical.top==1&&a->critical.stack[1]==COD1_CRITICAL_STATE&&
           a->critical.command_count==1&&ActorMapPendingCommand(a,NULL));
    if(base==1){pendingNamedLeaf(a);pendingCoverAngle(a);}
    for(int gait=1;gait<=3;++gait){
     m->currentSource=a->mapPath.source=gait;
     gaitBucket(a);
    }
    m->currentSource=a->mapPath.source=previous;
   }
   if(!claim&&!i&&!j&&!k&&category==1){pendingSearchAim(a);pendingSearchIdle(a);sameMovementLeaf(a);repeatRegistration(a);automaticRegistration(a);}
   for(int change=0;change<=16;change++){
    GscActorAnimationRequest shot={0};
    shot.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;
    strcpy(shot.notify,"shot");shot.animation[0].ordinal=14;
    shot.scalar_bits[0]=shot.scalar_bits[2]=0x3f800000;
    weighted=(c1XAnimRow_t){{1,.75f},{0}};
    cod1GenericDefinitions[14].children=0;cod1GenericDefinitions[14].flags=0;
    switch(change){
    case 1:shot.animation[0].ordinal=0;break;
    case 2:shot.animation[0].ordinal=C1GA_COUNT;break;
    case 3:shot.animation[0].ordinal=4;break;
    case 4:shot.notify[0]=0;break;
    case 5:memset(shot.notify,'x',sizeof(shot.notify));break;
    case 6:shot.scalar_bits[1]=1;break;
    case 7:cod1GenericDefinitions[14].children=1;break;
    case 8:weighted.server.currentWeight=0;break;
    case 9:weighted.server.goalWeight=0;break;
    case 10:weighted.flag.token=15;break;
    case 11:weighted.server.goalWeight=-1;break;
    case 12:case 13:case 14:case 15:case 16:
     cod1GenericDefinitions[14].children=6;
     cod1GenericDefinitions[14].flags=change==13?1u:change==14?3u:2u;
     if(change==15)weighted.flag.token=33;
     if(change==16)weighted.server.currentWeight=0;
     break;
    }
    assert(ActorMapPendingCommand(a,&shot)==(!change||change==12));
   }
   for(int change=0;change<=12;change++){
    GscActorAnimationRequest pose={0};
    pose.method=GSC_ACTOR_ANIMATION_KNOB;
    pose.animation[0].ordinal=14;
    pose.scalar_bits[0]=0x3f800000u;pose.scalar_bits[1]=0x3e19999au;
    weighted=(c1XAnimRow_t){{1,.75f},{0}};
    cod1GenericDefinitions[14].children=0;cod1GenericDefinitions[14].flags=0;
    switch(change){
    case 1:pose.animation[0].ordinal=4;break;
    case 2:pose.animation[0].ordinal=0;break;
    case 3:pose.animation[0].ordinal=C1GA_COUNT;break;
    case 4:pose.scalar_bits[0]=0;break;
    case 5:pose.scalar_bits[1]=0xbf800000u;break;
    case 6:pose.scalar_bits[2]=0x3f800000u;break;
    case 7:cod1GenericDefinitions[14].children=1;break;
    case 8:weighted.flag.token=18;break;
    case 9:strcpy(pose.notify,"shot");break;
    case 10:case 11:case 12:
     cod1GenericDefinitions[14].children=6;
     cod1GenericDefinitions[14].flags=change==11?1u:2u;
     if(change==12)weighted.flag.token=51;
     break;
    }
    assert(ActorMapPendingCommand(a,&pose)==(change<=1||change==10));
   }
   /* An outgoing volley first selects the regular parent group at
    * unit rate. The second call poses its sync child at rate zero. */
   for(int change=0;change<=14;change++){
    GscActorAnimationRequest parent={0};
    parent.method=GSC_ACTOR_ANIMATION_KNOB;
    parent.animation[0].ordinal=14;
    parent.scalar_bits[0]=parent.scalar_bits[2]=0x3f800000u;
    parent.scalar_bits[1]=0x3e19999au;
    weighted=(c1XAnimRow_t){{1,.75f},{0}};
    cod1GenericDefinitions[14].children=6;cod1GenericDefinitions[14].flags=0;
    cod1GenericDefinitions[13].children=3;cod1GenericDefinitions[13].flags=0;
    switch(change){
    case 1:parent.animation[0].ordinal=13;break;
    case 2:parent.scalar_bits[2]=0;break;
    case 3:parent.scalar_bits[2]=0xbf800000u;break;
    case 4:cod1GenericDefinitions[14].children=0;break;
    case 5:cod1GenericDefinitions[14].flags=1;break;
    case 6:cod1GenericDefinitions[14].flags=2;break;
    case 7:cod1GenericDefinitions[14].flags=3;break;
    case 8:weighted.flag.token=18;break;
    case 9:strcpy(parent.notify,"shot");break;
    case 10:parent.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;break;
    case 11:parent.scalar_bits[0]=0;break;
    case 12:parent.scalar_bits[1]=0x7f800000u;break;
    case 13:--m->lastSelectionFrame;break;
    case 14:a->alive=1;break;
    }
    assert(ActorMapPendingCommand(a,&parent)==(change<=1));
    if(change==13)++m->lastSelectionFrame;
    if(change==14)a->alive=0;
   }
   for(int change=0;change<=17;change++){
    GscActorAnimationRequest blend={0};
    blend.method=GSC_ACTOR_ANIMATION_SET;blend.animation[0].ordinal=14;
    blend.scalar_bits[0]=0x3e800000u;blend.scalar_bits[1]=0x3e4ccccdu;
    blend.scalar_bits[2]=0x3f800000u;
    cod1GenericDefinitions[13].children=cod1GenericDefinitions[14].children=0;
    cod1GenericDefinitions[14].parent=0;
    weighted=(c1XAnimRow_t){{1,.75f},{0}};
    switch(change){
    case 1:blend.animation[0].ordinal=13;break;
    case 2:blend.scalar_bits[0]=0x3f800000u;break;
    case 3:blend.scalar_bits[0]=0;break;
    case 4:blend.scalar_bits[0]=0x3f800001u;break;
    case 5:blend.scalar_bits[0]=0xbf800000u;break;
    case 6:blend.scalar_bits[0]=0x7fc00000u;break;
    case 7:blend.scalar_bits[1]=0x7f800000u;break;
    case 8:blend.scalar_bits[1]=0xbf000000u;break;
    case 9:blend.scalar_bits[2]=0;break;
    case 10:blend.animation[0].ordinal=C1GA_COUNT;break;
    case 11:blend.animation[0].ordinal=0;break;
    case 12:blend.animation[1].ordinal=9;break;
    case 13:blend.notify[0]='x';break;
    case 14:weighted.flag.token=1;break;
    case 15:cod1GenericDefinitions[14].children=1;break;
    case 16:--m->lastSelectionFrame;break;
    case 17:a->alive=1;break;
    }
    assert(ActorMapPendingCommand(a,&blend)==(change<=3));
    if(change==16)++m->lastSelectionFrame;
    if(change==17)a->alive=0;
   }
   /* Directional aim updates target the parents, not the shot clips.
    * The old cover owner may also select a clip within each live group. */
   for(int op=0;op<4;op++)for(int change=0;change<=20;change++){
    GscActorAnimationRequest direction={0};
    direction.method=op==0?GSC_ACTOR_ANIMATION_SET:op==1?GSC_ACTOR_ANIMATION_KNOB:
                     op==2?GSC_ACTOR_ANIMATION_FLAGGED_KNOB:GSC_ACTOR_ANIMATION_KNOB_RESTART;
    direction.animation[0].ordinal=op?13:14;
    direction.scalar_bits[0]=op?0x3f800000u:0x3c23d70au;
    direction.scalar_bits[1]=0x3dcccccdu;direction.scalar_bits[2]=op==3?0:0x3f800000u;
    if(op==2)strcpy(direction.notify,"finished");
    cod1GenericDefinitions[5]=(c1agt14Definition_t){7,0,0};
    cod1GenericDefinitions[14]=(c1agt14Definition_t){5,0,5};
    cod1GenericDefinitions[13]=(c1agt14Definition_t){0,0,14};
    weighted=(c1XAnimRow_t){{.01f,.75f},{0}};
    switch(change){
    case 1:weighted.server.currentWeight=0;break;
    case 2:direction.scalar_bits[1]=0;break;
    case 3:direction.scalar_bits[0]=0x3f800000u;break;
    case 4:weighted.server.goalWeight=0;break;
    case 5:weighted.server.goalWeight=NAN;break;
    case 6:weighted.server.currentWeight=INFINITY;break;
    case 7:weighted.flag.token=1;break;
    case 8:cod1GenericDefinitions[14].flags=1;break;
    case 9:cod1GenericDefinitions[14].flags=2;break;
    case 10:cod1GenericDefinitions[op?13:14].parent=0;break;
    case 11:cod1GenericDefinitions[op?13:14].parent=C1GA_COUNT;break;
    case 12:cod1GenericDefinitions[op?13:14].parent=op?13:14;break;
    case 13:direction.scalar_bits[1]=0x7f800000u;break;
    case 14:direction.scalar_bits[0]=0x3f800001u;break;
    case 15:direction.scalar_bits[2]=0xbf800000u;break;
    case 16:direction.animation[1].ordinal=5;break;
    case 17:direction.notify[0]=op==2?0:'x';break;
    case 18:--m->lastSelectionFrame;break;
    case 19:++a->mapPath.goal;break;
    case 20:a->alive=1;break;
    }
    assert(ActorMapPendingCommand(a,&direction)==((base==1||op==2)&&change<=3));
    if(change==18)++m->lastSelectionFrame;
    if(change==19)--a->mapPath.goal;
    if(change==20)a->alive=0;
   }
   /* The second command can run before the group's first blend tick.
    * The old selection must own both requests independently. */
   for(int leaf=0;leaf<2;leaf++)for(int change=0;change<=20;change++){
    GscActorAnimationRequest pick={0};
    pick.method=leaf?GSC_ACTOR_ANIMATION_FLAGGED_KNOB:GSC_ACTOR_ANIMATION_KNOB_ALL;
    pick.animation[0].ordinal=leaf?13:14;pick.animation[1].ordinal=leaf?0:5;
    pick.scalar_bits[0]=pick.scalar_bits[2]=0x3f800000u;
    pick.scalar_bits[1]=leaf?0x3e19999au:0x3d4ccccdu;
    if(leaf)strcpy(pick.notify,"strike");
    cod1GenericDefinitions[5]=(c1agt14Definition_t){1,0,0};
    cod1GenericDefinitions[14]=(c1agt14Definition_t){1,0,5};
    cod1GenericDefinitions[13]=(c1agt14Definition_t){0,0,14};
    weighted=(c1XAnimRow_t){{1,0},{0}};
    switch(change){
    case 1:weighted.server.currentWeight=.75f;break;
    case 2:pick.scalar_bits[1]=0;break;
    case 3:pick.animation[1].ordinal=leaf?5:0;break;
    case 4:pick.animation[1].ordinal=C1GA_COUNT;break;
    case 5:pick.animation[0].ordinal=C1GA_COUNT;break;
    case 6:pick.animation[0].ordinal=0;break;
    case 7:pick.notify[0]=leaf?0:'x';break;
    case 8:memset(pick.notify,'x',sizeof(pick.notify));break;
    case 9:weighted.flag.token=1;break;
    case 10:cod1GenericDefinitions[14].flags=2;break;
    case 11:cod1GenericDefinitions[14].children=0;break;
    case 12:cod1GenericDefinitions[leaf?13:14].parent=0;break;
    case 13:pick.scalar_bits[0]=0;break;
    case 14:pick.scalar_bits[1]=0x7f800000u;break;
    case 15:pick.scalar_bits[2]=0;break;
    case 16:--m->lastSelectionFrame;break;
    case 17:if(leaf)weighted.server.goalWeight=0;else cod1GenericDefinitions[5].children=0;break;
    case 18:if(leaf)weighted.server.goalWeight=NAN;else pick.animation[1].ordinal=14;break;
    case 19:if(leaf)cod1GenericDefinitions[13].parent=5;else cod1GenericDefinitions[14].parent=2;break;
    case 20:a->alive=1;break;
    }
    /* Automatic fire can stage a named leaf paused before its
     * rate change. Only combat, on an active parent, can do so. */
    if(leaf&&base==2&&change==15){
     strcpy(pick.notify,"animdone");
     assert(ActorMapPendingCommand(a,&pick));
     weighted.server.goalWeight=0;assert(!ActorMapPendingCommand(a,&pick));weighted.server.goalWeight=1;
     pick.scalar_bits[2]=0x80000000u;assert(!ActorMapPendingCommand(a,&pick));
     pick.scalar_bits[2]=0x3f000000u;assert(!ActorMapPendingCommand(a,&pick));
     pick.scalar_bits[2]=0;
     m->currentSource=a->mapPath.source=GSC_MAP_REACQUIRE;assert(!ActorMapPendingCommand(a,&pick));
     m->currentSource=a->mapPath.source=GSC_MAP_COMBAT;
     pick.notify[0]=0;assert(!ActorMapPendingCommand(a,&pick));
     strcpy(pick.notify,"animdone");
     {
      c1XAnimRow_t idle={{0,0,1},{0},0};
      cod1GenericDefinitions[13].children=3;cod1GenericDefinitions[13].flags=5;
      assert(!shoot&&!ActorMapPendingCommand(a,&pick));
      shoot=&idle;assert(ActorMapPendingCommand(a,&pick));
      for(int fault=0;fault<12;fault++){
       c1XAnimRow_t saved=idle;
       switch(fault){
       case 0:idle.server.currentWeight=.1f;break;
       case 1:idle.server.goalWeight=1;break;
       case 2:idle.server.rate=0;break;
       case 3:idle.flag.token=14;break;
       case 4:idle.registrationGeneration=9;break;
       case 5:cod1GenericDefinitions[13].flags=6;break;
       case 6:pick.scalar_bits[2]=0x3f800000u;break;
       case 7:pick.animation[1].ordinal=5;break;
       case 8:weighted.flag.token=15;break;
       case 9:weighted.server.goalWeight=0;break;
       case 10:cod1GenericDefinitions[13].flags=0;break;
       case 11:idle.server.currentWeight=NAN;break;
       }
       assert(!ActorMapPendingCommand(a,&pick));idle=saved;
       cod1GenericDefinitions[13].flags=5;pick.scalar_bits[2]=0;pick.animation[1].ordinal=0;
       weighted.flag.token=0;weighted.server.goalWeight=1;
      }
      shoot=NULL;cod1GenericDefinitions[13]=(c1agt14Definition_t){0,0,14};
     }
    }
    assert(ActorMapPendingCommand(a,&pick)==(change<=2||(leaf&&base==2&&change==15)));
    if(!leaf&&!change){
     const int old=a->mapPath.source;
     /* A cover MAIN can resume SetAnimKnobAll on the outgoing aim
      * group after damage. A search or mismatched cover cannot. */
     pick.scalar_bits[1]=0x3e4ccccdu;
     for(int src=GSC_MAP_REACQUIRE;src<=GSC_MAP_COVER_LAST;src++){
      m->currentSource=a->mapPath.source=src;
      assert(ActorMapPendingCommand(a,&pick)==(base==1&&src>=GSC_MAP_COVER_FIRST));
     }
     m->currentSource=a->mapPath.source=old;
    }
    if(change==16)++m->lastSelectionFrame;
    if(change==20)a->alive=0;
   }
   for(int change=0;change<=18;change++){
    GscActorAnimationRequest step={0};
    step.method=GSC_ACTOR_ANIMATION_FLAGGED_ALL;
    step.animation[0].ordinal=14;step.animation[1].ordinal=2;
    step.scalar_bits[0]=step.scalar_bits[2]=0x3f800000u;step.scalar_bits[1]=0x3e19999au;
    memcpy(step.notify,"sideStepAnim",sizeof("sideStepAnim"));
    weighted=(c1XAnimRow_t){{1,.75f},{0}};
    cod1GenericDefinitions[14].children=0;
    cod1GenericDefinitions[13].parent=cod1GenericDefinitions[14].parent=5;
    cod1GenericDefinitions[2].children=cod1GenericDefinitions[5].children=1;
    cod1GenericDefinitions[5].parent=2;
    switch(change){
    case 1:step.animation[0].ordinal=13;break;
    case 2:step.animation[1].ordinal=5;step.scalar_bits[1]=0;break;
    case 3:step.method=11;break;
    case 4:step.animation[0].ordinal=C1GA_COUNT;break;
    case 5:step.animation[1].ordinal=C1GA_COUNT;break;
    case 6:step.animation[1].ordinal=14;break;
    case 7:step.animation[1].ordinal=0;break;
    case 8:cod1GenericDefinitions[14].parent=0;break;
    case 9:cod1GenericDefinitions[14].children=1;break;
    case 10:cod1GenericDefinitions[2].children=0;break;
    case 11:step.notify[0]=0;break;
    case 12:memset(step.notify,'x',sizeof(step.notify));break;
    case 13:weighted.flag.token=15;break;
    case 14:step.scalar_bits[0]=0;break;
    case 15:step.scalar_bits[1]=0x7f800000u;break;
    case 16:step.scalar_bits[1]=0xbf800000u;break;
    case 17:step.scalar_bits[2]=0;break;
    case 18:--m->lastSelectionFrame;break;
    }
    assert(ActorMapPendingCommand(a,&step)==(change<=2));
    if(change==18)++m->lastSelectionFrame;
   }
   q.method=GSC_ACTOR_ANIMATION_SET;
   assert(ActorMapPendingCommand(a,0)&&ActorMapPendingCommand(a,&q));
   {
    GscActorAnimationRequest aim={0};
    GscActorLookRequest look={GSC_ACTOR_LOOK_AIM_AT_POS};
    const unsigned nodes[6]={42,40,41,17,15,16};
    unsigned j;
    aim.method=GSC_ACTOR_ANIMATION_AIM_NODES;
    for(j=0;j<6;j++)a->aimNodes154[j]=aim.animation[j].ordinal=nodes[j];
    assert(ActorMapPendingAim(a,&aim,0)&&ActorMapPendingAim(a,0,&look));
    assert(!ActorMapPendingAim(a,&aim,&look)&&!ActorMapPendingAim(a,0,0));
    {
     static const unsigned special[][6]={{20,43,19,20,18,19},{29,54,31,29,30,31},{57,55,56,34,32,33}};
     for(unsigned k=0;k<3;k++){
      for(j=0;j<6;j++)a->aimNodes154[j]=aim.animation[j].ordinal=special[k][j];
      assert(ActorMapPendingAim(a,&aim,0)&&ActorMapPendingAim(a,0,&look));
      for(j=0;j<6;j++){
       a->aimNodes154[j]=aim.animation[j].ordinal=nodes[j];
       assert(!ActorMapPendingAim(a,&aim,0)&&!ActorMapPendingAim(a,0,&look));
       a->aimNodes154[j]=aim.animation[j].ordinal=special[k][j];
      }
     }
     for(j=0;j<6;j++)a->aimNodes154[j]=aim.animation[j].ordinal=nodes[j];
    }
    for(j=0;j<6;j++){
     aim.animation[j].ordinal=a->aimNodes154[j]=18;
     assert(!ActorMapPendingAim(a,&aim,0)&&!ActorMapPendingAim(a,0,&look));
     aim.animation[j].ordinal=a->aimNodes154[j]=nodes[j];
    }
#define CHECK_OLD_AIM(change,restore) do{change; \
    assert(!ActorMapPendingAim(a,&aim,0)&&!ActorMapPendingAim(a,0,&look));restore;}while(0)
    CHECK_OLD_AIM(--m->lastSelectionFrame,++m->lastSelectionFrame);
    CHECK_OLD_AIM(++m->currentSource,--m->currentSource);
    CHECK_OLD_AIM(a->alive=1,a->alive=0);
    CHECK_OLD_AIM(++a->combat.receipt,--a->combat.receipt);
    CHECK_OLD_AIM(++a->goal.assignment,--a->goal.assignment);
    CHECK_OLD_AIM(m->invalid=1,m->invalid=0);
#undef CHECK_OLD_AIM
    assert(ActorMapPendingAim(a,&aim,0)&&ActorMapPendingAim(a,0,&look));
    puts("PASS active outgoing aim and look, invalid terminal lifetimes rejected");
    memset(a->aimNodes154,0,sizeof(a->aimNodes154));
   }
   assert(ActorStanceAccess(a,0)&&!ActorStanceAccess(a,1));
   --m->lastSelectionFrame;assert(!ActorStanceAccess(a,0));++m->lastSelectionFrame;
   ++m->currentSource;assert(!ActorStanceAccess(a,0));--m->currentSource;
   a->alive=1;assert(ActorStanceAccess(a,0)&&ActorStanceAccess(a,1));a->alive=0;
   q.scalar_bits[0]=0x80000000u;assert(ActorMapPendingCommand(a,&q));
   q.scalar_bits[0]=1;assert(!ActorMapPendingCommand(a,&q));
   q.method=GSC_ACTOR_ANIMATION_CLEAR;assert(ActorMapPendingCommand(a,&q));
   q.notify[0]='x';assert(!ActorMapPendingCommand(a,&q));q.notify[0]=0;
   --m->lastSelectionFrame;assert(!ActorMapPendingCommand(a,&q));++m->lastSelectionFrame;
   ++m->currentSource;assert(!ActorMapPendingCommand(a,&q));--m->currentSource;
   q.method=GSC_ACTOR_INTERRUPT_POINT;assert(ActorMapPendingCommand(a,&q));
   q.method=16;assert(!ActorMapPendingCommand(a,&q));
   q.method=GSC_ACTOR_ANIMATION_ORIENT_MODE;q.scalar_bits[0]=0;
   strcpy(q.notify,"face default");assert(ActorMapPendingCommand(a,&q));
   q.scalar_bits[1]=1;assert(!ActorMapPendingCommand(a,&q));q.scalar_bits[1]=0;
   strcpy(q.notify,"face current");assert(!ActorMapPendingCommand(a,&q));
   strcpy(q.notify,"face defaultx");assert(!ActorMapPendingCommand(a,&q));
   memset(q.notify,0,sizeof(q.notify));q.method=16;
  }
  assert(ActorMapDeathStep(&c)&&a->turretMount.currentStack[0]==6&&!a->critical.command_count);
  assert(!ActorMapPendingCommand(a,0));
  assert(!a->critical.top&&a->critical.stack[0]==6&&a->scriptedController.base_entered_ms==now);
  assert(a->scriptedController.timer28==400&&a->scriptedController.timer2c==now+50&&a->scriptedController.timer34==now+550);
  assert(!cod1Sentients->rawGoal.node0040&&released==claim&&traces==sample);
  assert(a->pose.bodyPitch==(sample?13:5)&&a->pose.feetPitch==(sample?0:-5));
  if(!sample)assert(a->pose.duration==((category!=8&&dur>0&&start+dur<now)?0:dur));
  { int count=reactionDispatches;
   failure=12;assert(!ActorMapDeathStep(&c)&&reactionDispatches==count+1);
   failure=0;assert(ActorMapDeathStep(&c)&&released==claim&&traces==sample&&reactionDispatches==count+2);
  }
  /* The current category belongs to this selection. A subsequent
   * animMode store is consumed by the following selection. */
  {
   cod1ActorRecord_t keep=*a;
   a->scriptedController.currentSource=GSC_MAP_DEATH;
   assert(a->mapPath.category==4&&ActorMapMovementState(a));
   a->nativeMode264=6;
   assert(a->mapPath.category==4&&ActorMapMovementState(a));
   assert(ActorMapDeathStep(&c)&&a->mapPath.category==6&&ActorMapMovementState(a));
   assert(a->mapPath.kind==0&&a->defaults.allocation.cell0120==1);
   a->nativeMode264=4;
   assert(ActorMapDeathStep(&c)&&a->mapPath.category==4&&ActorMapMovementState(a));
   a->nativeMode264=0;
   assert(ActorMapDeathStep(&c)&&a->mapPath.category==4&&ActorMapMovementState(a));
   for(unsigned mode=0;mode<=9;mode++){
    a->mapPath.category=mode;
    /* A completed playback can leave +25C at 8 until next SELECT
     * even after +264 and the suppression bit have been cleared. */
    assert(ActorMapDeathSource(a)==(mode==4||mode==6||mode==8));
    if(mode==8){
     uint64_t serial=a->scriptedController.selectionSerial;
     a->scriptedController.selectionSerial=0;assert(!ActorMapDeathSource(a));
     a->scriptedController.selectionSerial=serial;
     a->scriptedController.currentSource=GSC_MAP_COMBAT;assert(!ActorMapDeathSource(a));
     a->scriptedController.currentSource=GSC_MAP_DEATH;
    }
   }
   a->mapPath.category=6;
   for(unsigned mode=0;mode<=9;mode++){
    a->nativeMode264=mode;
    assert(ActorMapDeathSource(a)==(!mode||mode==4||mode==6));
    if(mode==8){
     a->scriptedController.actorSerial=a->serial=21;
     a->nativeData.entity.nativeEntityFlags=0x10000;
     assert(ActorMapDeathPlayback(a)&&ActorMapDeathSource(a));
     ++a->scriptedController.actorSerial;assert(!ActorMapDeathSource(a));
     a->nativeData.entity.nativeEntityFlags=0;
    }
   }
   *a=keep;
  }
  {
   cod1ActorRecord_t keep=*a;
   GscEntityRef trigger={37};
   c.clock.q=c.borrowed;touches=0;
   a->nativeData.entity.cell01b4=1;
   a->scriptedController.currentSource=GSC_MAP_DEATH;
   assert(ActorMapPathTouch(&c,&trigger,touchWorld,&touches)&&touches==1);
   ++a->mapPath.frame;assert(!ActorMapPathTouch(&c,&trigger,touchWorld,&touches));--a->mapPath.frame;
   ++a->goal.assignment;assert(!ActorMapPathTouch(&c,&trigger,touchWorld,&touches));--a->goal.assignment;
   a->scriptedController.currentSource=5;assert(!ActorMapPathTouch(&c,&trigger,touchWorld,&touches));
   a->scriptedController.currentSource=GSC_MAP_DEATH;
   a->towerTouch.frame=1;assert(!ActorMapPathTouch(&c,&trigger,touchWorld,&touches));a->towerTouch.frame=0;
   a->pathPlanning=1;assert(!ActorMapPathTouch(&c,&trigger,touchWorld,&touches));a->pathPlanning=0;
   a->alive=1;assert(!ActorMapPathTouch(&c,&trigger,touchWorld,&touches));
   a->turretMount.currentStack[0]=2;assert(ActorMapPathTouch(&c,&trigger,touchWorld,&touches)&&touches==2);
   a->alive=0;assert(!ActorMapPathTouch(&c,&trigger,touchWorld,&touches));
   a->turretMount.currentStack[0]=6;
   failure=10;assert(!ActorMapPathTouch(&c,&trigger,touchWorld,&touches)&&touches==3);
   failure=0;*a=keep;
  }
  a->dobj.present=a->spatial.linked=g_entities->r.linked=1;
  a->nativeData.entity.nativeContents=COD1_SPATIAL_ACTOR_CONTENTS;
  links=0;c.request.now=now+499;assert(ActorDeathRelink(&c)&&!links);
  c.request.now=now+500;failure=8;
  assert(!ActorDeathRelink(&c)&&links==1&&a->nativeData.entity.nativeContents==COD1_SPATIAL_ACTOR_CONTENTS);
  failure=0;assert(ActorDeathRelink(&c)&&links==2&&a->nativeData.entity.nativeContents==CONTENTS_CORPSE);
  c.request.now+=50;assert(ActorDeathRelink(&c)&&links==3);
  detached=0;c.request.now=now+799;assert(ActorMapDeathStep(&c)&&!detached);
  failure=9;c.request.now++;
  assert(!ActorMapDeathStep(&c)&&detached==1&&a->scriptedController.timer28==400);
  failure=0;assert(ActorMapDeathStep(&c)&&detached==2);
  assert(a->scriptedController.timer28==401&&a->scriptedController.timer2c==now+850&&a->scriptedController.timer34==now+1350);
  c.request.now+=50;assert(ActorMapDeathStep(&c)&&detached==2);
  c.request.now=now;
  ++cases;
 }
 a->turretMount.currentStack[0]=1;a->critical.command_count=1;
 a->defaults.allocation.cell025c=1;a->pose.start=0;
 cod1Sentients->rawGoal.node0040=142;released=0;saved=*a;
 for(failure=1;failure<=7;++failure){
  assert(!ActorMapDeathStep(&c)&&!memcmp(&saved,a,sizeof(saved)));
  assert(!released&&cod1Sentients->rawGoal.node0040==142);
 }
 {
  /* SET 6 after the scripted overlay has already been popped. No
   * combat receipt, assigned node, generated path or normal release. */
  int rejected=0;
  memset(a,0,sizeof(*a));a->turretMount.currentStack[0]=4;
  a->critical.stack[0]=6;a->critical.command_count=1;
  a->critical.commands[0].operation=1;a->critical.commands[0].state=6;
  cod1Sentients->rawGoal.node0040=0;cod1Sentients->rawGoal.position[1]=-34.5f;
  a->scriptedController.currentSource=4;
  failure=0;released=0;
#define REFUSE(field) do{field=1;saved=*a;assert(!ActorMapDeathStep(&c)&&!memcmp(a,&saved,sizeof(saved)));field=0;++rejected;}while(0)
  REFUSE(a->combat.receipt);REFUSE(a->combat.enemy.epoch);
  REFUSE(a->turretMount.mounted);REFUSE(a->turretMount.claimedNode40);
  REFUSE(a->pathGraphReceipt);REFUSE(a->goal.assigned);REFUSE(a->goal.changed);
  REFUSE(a->defaults.pathWords[0x380/4]);REFUSE(a->pathPlanning);
  REFUSE(a->goal.assignment);REFUSE(a->goalGraphReceipt);REFUSE(cod1Sentients->rawGoal.node0040);
#undef REFUSE
  failure=11;saved=*a;assert(!ActorMapDeathStep(&c)&&!memcmp(a,&saved,sizeof(saved)));
  failure=0;assert(ActorMapDeathStep(&c)&&ActorMapDeathSource(a));
  assert(!released&&!a->goal.assigned&&a->goal.assignment==1&&a->mapPath.goal==1);
  assert(a->goalGraphReceipt==13&&a->goal.position[1]==-34.5f);
  assert(a->turretMount.currentStack[0]==6&&a->scriptedController.timer28==400);
  assert(!a->combat.active&&!a->combat.receipt&&!a->critical.command_count);
  assert(ActorMapDeathStep(&c)&&a->goal.assignment==1);
  printf("PASS scripted death, %d refusals\n",rejected+1);
 }
 {
  unsigned n,values[]={0,COD1_SPATIAL_ACTOR_CONTENTS,CONTENTS_CORPSE,0xdead};
  cod1SpatialActorState_t s={0};
  cod1SpatialActorLink_t q={0};
  for(n=0;n<256;n++){
   int valid;
   q.hasDObj=n&1;s.active=(n>>1)&1;s.hasDObj=(n>>2)&1;s.topologySerial=(n>>3)&1;
   s.contents=values[(n>>4)&3];q.nativeContents=values[n>>6];
   valid=q.nativeContents==COD1_SPATIAL_ACTOR_CONTENTS?
    (!s.active||s.contents!=CONTENTS_CORPSE):
    q.nativeContents==CONTENTS_CORPSE&&(n&15)==15&&
    (s.contents==COD1_SPATIAL_ACTOR_CONTENTS||s.contents==CONTENTS_CORPSE);
   assert(CS_ActorRelinkContents(&q,&s)==valid);
  }
 }
 {
  float source[3]={10,-1,2},peer[3]={1034,-1,2};uint32_t w[16]={0};
  assert(ActorImpactInRange(source,peer,0)==1&&!ActorImpactInRange(source,peer,1));
  peer[1]=0;assert(!ActorImpactInRange(source,peer,0));
  peer[0]=522;peer[1]=-1;
  assert(ActorImpactInRange(source,peer,1)==1);
  peer[1]=0;assert(!ActorImpactInRange(source,peer,1)&&ActorImpactInRange(source,peer,0));
  assert(ActorImpactRefresh(w,3200));w[6]=1201;assert(!ActorImpactRefresh(w,3200));
  w[7]=3200;assert(!ActorImpactRefresh(w,3200));w[7]=3201;assert(ActorImpactRefresh(w,3200));
  w[7]=0;w[6]=1200;assert(ActorImpactRefresh(w,3200));
 }
 assert(automaticChecks==76);
 printf("PASS %u paused automatic volley restart controls in combat and cover\n",automaticChecks);
 assert(restartChecks==56);
 printf("PASS %u repeated named sync-group restart controls in combat and cover\n",restartChecks);
 assert(gaitChecks==2093);
 printf("PASS %u gait command checks between damage and SET 6, 3 gait sources and 7 methods\n",gaitChecks);
 printf("PASS %d death transitions, directional cover group and child selection, named side steps, final blends, interrupt, release, 500/800 ms deadlines, 256 masks, notice boundaries\n",cases);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    def function(text, name):
        import re
        start = re.search(r"^static (?:void|int) " + name + r"\([^;\n]*\)\s*\{", text, re.M).start()
        return text[start:text.index("\n}", start) + 2]

    overlay = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
    step = (HOST / "g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
    death = (HOST / "g_cod1_actor_map_death.inc").read_text(encoding="utf-8")
    combat = (overlay / "g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    controller = (overlay / "g_cod1_actor_scripted_controller.inc").read_text(encoding="utf-8")
    selection = (overlay / "g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    custom = (HOST / "g_cod1_actor_custom_select.inc").read_text(encoding="utf-8")
    ready = (HOST / "g_cod1_actor_map_ready.inc").read_text(encoding="utf-8")
    placed = (overlay / "g_cod1_actor_placed_init.inc").read_text(encoding="utf-8")
    stance = (overlay / "g_cod1_r243_stance.inc").read_text(encoding="utf-8")
    spatial = (overlay.parents[1] / "server/sv_cod1_spatial.inc").read_text(encoding="utf-8")
    tree = (ROOT / "src/qcommon/cod1_actor_generic_tree14.h").read_text(encoding="utf-8")
    names = (HOST / "g_cod1_actor_notify_names.inc").read_text(encoding="utf-8")
    actual = [names[names.index("static const char actorGenericEmptyName"):names.index("static int ActorGenericNamesEqual")],
              function(spatial, "CS_ActorRelinkContents"), function(tree, "C1AGT14_Descendant"),
              function(custom, "ActorCustomArrival"), function(custom, "ActorCustomDeathPath"),
              function(selection, "ActorMapUnroutedDeath"), function(selection, "ActorMapGoalDeath"),
              function(selection, "ActorMapBaseDeath"),
              function(ready, "ActorMapPendingSearchStop"),
              function(placed, "ActorMapPendingGait"), function(placed, "ActorMapPendingRegistration"),
              *(next(line for line in (overlay / "g_cod1_actor_locomotion_resources.inc").read_text(encoding="utf-8").splitlines()
                     if line.startswith("static int " + name + "(")) for name in ("ActorAimLeaf", "ActorAimTarget")),
              function(placed, "ActorMapPendingNode"), function(placed, "ActorMapPendingCommand"),
              function((overlay / "g_cod1_actor_locomotion_resources.inc").read_text(encoding="utf-8"), "ActorMapAimNodes"),
              placed[placed.index("static int ActorMapPendingAim("):placed.index("\n}", placed.index("static int ActorMapPendingAim("))+2],
              function(stance, "ActorStanceAccess"),
              function(controller, "ActorControllerActualRead"),
              function(controller, "ActorControllerActualCommit"),
              function(combat, "ActorMapCombatTimer"),
              function(selection, "ActorMapDeathPlayback"),
              function(selection, "ActorMapGunnerDeath"),
              function(selection, "ActorMapDeathSource"),
              function(ready, "ActorMapCustomDeathPose"),
              function(ready, "ActorMapPendingCoverRead"),
              function(placed, "ActorMapPendingAnimation"), function(placed, "ActorMapPendingGunner"),
        function(placed, "ActorMapDeathFacing"),
              function(placed, "ActorMapDeathAimEnd"),
              placed[placed.index("static int ActorMapAnimationLease("):placed.index("\n}", placed.index("static int ActorMapAnimationLease("))+2],
              function(ready, "ActorMapDeathReady").replace("ActorMapDeathReady(", "DeathReady("),
              function(ready, "ActorMapPendingTagLease"),function(ready, "ActorMapFallingLease"),
              function(ready, "ActorMapDeathSightLease"),
              function(step, "ActorMapMovementState"),
              function(step, "ActorMapPathTouch"),
              function(death, "ActorDeathTerrain"),
              function(death, "ActorImpactRefresh"),
              function(death, "ActorImpactInRange"),
              death[death.index("typedef struct {", death.index("/* Stage EXIT")) :
                    death.index("/* 5967D after 530C0")]]
    code = FIXTURE.replace("@ACTUAL@", "\n".join(actual))
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
