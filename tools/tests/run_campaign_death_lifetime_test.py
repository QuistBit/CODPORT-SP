"""Exercise linked BSP lifetime and separate clock and goal rights during state 6."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
FIXTURE = r"""
#include <assert.h>
#define ENTITYNUM_WORLD 1022
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "gsc_host/g_cod1_script_damage_plan.h"
enum { MAX_GENTITIES=32, COD1_ACTOR_CAPACITY=1, COD1_ACTOR_LEASE_ACTOR=2 };
typedef struct { uint64_t epoch; unsigned slot,generation; } GscEntityRef;
typedef struct { GscEntityRef entity; unsigned actorIndex,sentientIndex,kind; uint64_t serial; } cod1ActorLease_t;
typedef struct {
 int timer28,entered,invalid,currentSource,nativeClass268;
 uint64_t lastSelectionFrame,selectionSerial,actorSerial;
 int initialized,initTask,resumed4,force250;
 uint64_t runtime,catalog;
} cod1ActorScriptedController_t;
typedef struct {int posePresent;char pose[32];} cod1ActorScriptStrings_t;
#define CONTENTS_CORPSE 0x04000000u
typedef struct {
 int alive,nativeDataInitialized,dataInitialized,initialized,modelBusy,modelMethodBusy;
 GscEntityRef owner;
 unsigned sentientIndex;
 uint64_t serial,damageWorldEpoch;
 int damageStateUnavailable,damageLocation230,damageTaken21c;
 struct { GscEntityRef owner; uint64_t serial; } damageAttacker;
 struct { int currentTop,currentStack[4],mounted,claimedNode40;GscEntityRef occupiedGun,requestedGun; } turretMount;
 cod1ActorCriticalState_t critical;
 int allowDeathCC;
 struct { struct { int health;unsigned nativeEntityFlags,nativeContents;float origin[3]; } entity;
  struct { int dontavoidplayer,dropweapon,drawoncompass,pacifist; uint16_t chainfallback; uint8_t useable;uint32_t zeroCells[6]; } actor;
 } nativeData;
 struct { int linked,busy; } spatial;
 struct { int busy,active,model; } dobj,motion;
 struct { unsigned lifeWords[32],pathWords[256]; struct { int followmin,followmax,cell0120,cell025c; } allocation; } defaults;
 struct { int active; uint64_t receipt; GscEntityRef enemy; } combat;
 struct { int assigned,changed,assignment; } goal;
 struct { int frame,goal,source,category,kind,deathFrom;uint64_t deathSelection,deathGoal,directTree; } mapPath;
 cod1ActorScriptedController_t scriptedController;
 uint64_t goalGraphReceipt,pathGraphReceipt,positionAssignment;
 int pathPlanning,stationaryGoal;
 struct {int link,record;} scriptedAux;
 uint32_t nativeMode264;
 cod1ActorScriptStrings_t scriptStrings;
} cod1ActorRecord_t;
static unsigned cod1ActorByEntity[MAX_GENTITIES];
static cod1ActorRecord_t cod1Actors[1];
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r->epoch==5&&r->slot==22&&r->generation==19;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return l&&G_Cod1EntitySameAllocation(&l->entity)&&l->serial==123&&l->sentientIndex==7&&
     l->kind==COD1_ACTOR_LEASE_ACTOR&&!l->actorIndex;
}
@REGISTRY@
@LEASES@
enum { COD1_ACTOR_LEASE_PLAYER=1 };
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){return 0;}
static int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*r,uint64_t serial){return 0;}
#include "cod1_gsc/gsc_map_ordinary_source.h"
enum { GSC_ACTOR_ANIMATION_SET=2,GSC_ACTOR_ANIMATION_CLEAR=1,GSC_ACTOR_INTERRUPT_POINT=15,GSC_ACTOR_ANIMATION_ORIENT_MODE=8 };
typedef struct { unsigned method,scalar_bits[3];char notify[64]; } GscActorAnimationRequest;
/* This test has no mounted allocation. The state-3 lifetime has a
 * separate fixture in turret_visit and death_entry. */
static int ActorMapGunnerDeath(const cod1ActorRecord_t*a){return 0;}
#define ActorMapDirectInitOwner(a,l,p) 0
#define ActorCustomDeathPath(a) (assert(0),0)
static int ActorMapPendingNode(const cod1ActorRecord_t*a,const GscActorAnimationRequest*q){
 assert(0);return 0;
}
static int unbound;
static int ActorMapFaceBound(unsigned i){return !i&&!unbound;}
typedef struct {uint64_t frame;int done,open,suppressed,count,nextNote;int tick,gameFrame;uint64_t runtime,catalog,identity;} C1FaceFrame;
static C1FaceFrame cod1FaceFrames[1];
@PATH_WORDS@
static int cod1EntityReady=1;
static struct { int spawning,restarted,time,framenum,previousTime; } level;
static uint64_t cod1ActorEngineSceneBusyEpoch;
static struct {struct {unsigned team;} defaults;} cod1Sentients[8];
enum { C1_POSE_DEATH_SIGHT=2 };
typedef struct {int pendingMuzzle;} C1ActorPoseRead;
typedef struct {int reading;const GscEntityRef*ref;const C1ActorPoseRead*prior;} C1SightPeer;
typedef struct {int now,cancelled;C1SightPeer*pair;cod1ActorLease_t target;} C1ActorSight;
typedef struct {
 int (*current)(void*);void*context;const GscEntityRef*borrowed;
 const C1ActorPoseRead*poseRead;int now;char copiedName[24];cod1ActorLease_t lease;
} C1FActorTagCall;
static C1ActorSight*cod1Sight;
static int ActorSightCurrent(void*ctx){return ctx==cod1Sight;}
static int ActorMapInitDeath(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return 0;}
/* position_goal exercises the full released selection, graph and tree checks. */
static int releasedPose;
static int ActorMapScriptedDeathPose(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return releasedPose&&ActorLeaseValid(l)&&a==cod1Actors&&a->scriptedController.currentSource==4;
}
static int blendPartial,blendStepped;
static int G_Cod1GscMapPathStepped(const cod1ActorLease_t*l,uint64_t id,uint64_t frame){
 return blendStepped&&ActorLeaseValid(l)&&id==43&&frame==10;
}
static int G_Cod1GscMapPathPartial(const cod1ActorLease_t*l,uint64_t id,uint64_t frame){
 return blendPartial&&ActorLeaseValid(l)&&id==43&&frame==10;
}
@FLOAT@
static void check_sight(const GscEntityRef*r,const cod1ActorLease_t*l){
 C1ActorPoseRead prior={C1_POSE_DEATH_SIGHT};
 C1SightPeer p={1,r,NULL};
 C1ActorSight o={195750,0,&p,*l};
 C1FActorTagCall c={ActorSightCurrent,&o,r,NULL,o.now,"BIP01 HEAD"};
 GscEntityRef other=*r;
 cod1Sight=&o;
 for(int prev=0;prev<2;prev++){
  c.poseRead=p.prior=prev?&prior:NULL;
  assert(ActorSightDeathTagLease(&c)&&!memcmp(&c.lease,l,sizeof(*l)));
  c.borrowed=&other;assert(!ActorSightDeathTagLease(&c));c.borrowed=r;
  c.context=NULL;assert(!ActorSightDeathTagLease(&c));c.context=&o;
  c.current=NULL;assert(!ActorSightDeathTagLease(&c));c.current=ActorSightCurrent;
  c.poseRead=prev?NULL:&prior;assert(!ActorSightDeathTagLease(&c));c.poseRead=p.prior;
  ++c.now;assert(!ActorSightDeathTagLease(&c));--c.now;
  o.cancelled=1;assert(!ActorSightDeathTagLease(&c));o.cancelled=0;
  p.reading=0;assert(!ActorSightDeathTagLease(&c));p.reading=1;
  ++o.target.serial;assert(!ActorSightDeathTagLease(&c));--o.target.serial;
  strcpy(c.copiedName,"tag_flash");assert(!ActorSightDeathTagLease(&c));strcpy(c.copiedName,"BIP01 HEAD");
  if(prev){prior.pendingMuzzle=1;assert(!ActorSightDeathTagLease(&c));prior.pendingMuzzle=C1_POSE_DEATH_SIGHT;}
 }
 cod1Sight=NULL;assert(!ActorSightDeathTagLease(&c));
}
/* Dawnville: EXIT 9 has released the clip. The observer visits the
 * combatant before the pending SET 6 selects the death MAIN. */
static int released_sight(const GscEntityRef*r,const cod1ActorLease_t*l){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1ActorLease_t k;
 assert(!a->alive&&a->combat.active&&a->turretMount.currentStack[0]==2&&!a->turretMount.currentTop);
 assert(a->critical.command_count==1&&a->critical.commands[0].operation==1&&a->critical.commands[0].state==6);
 m->currentSource=4;m->timer28=203;m->actorSerial=l->serial;
 m->initialized=m->initTask=1;m->selectionSerial=23;
 a->mapPath.frame=a->mapPath.goal=a->mapPath.source=0;
 a->turretMount.currentStack[1]=9;
 cod1ActorRecord_t pending=*a;
 releasedPose=1;
 assert(ActorMapPendingTagLease(r,&k)&&!memcmp(&k,l,sizeof(k)));
 if(!ActorMapDeathSightLease(r,&k))return 0;
 assert(!memcmp(&k,l,sizeof(k))&&!ActorMapFallingLease(r,&k,1)&&!ActorGoalLease(r,&k));
 check_sight(r,l);
 assert(!memcmp(a,&pending,sizeof(pending)));
 releasedPose=0;assert(!ActorMapDeathSightLease(r,&k));releasedPose=1;
 cod1Sentients[7].defaults.team=3;assert(!ActorMapDeathSightLease(r,&k));
 cod1Sentients[7].defaults.team=2;assert(ActorMapDeathSightLease(r,&k));
 cod1Sentients[7].defaults.team=1;
 a->spatial.linked=0;assert(!ActorMapDeathSightLease(r,&k));a->spatial.linked=1;
 a->critical.commands[0].state=7;assert(!ActorMapDeathSightLease(r,&k));a->critical.commands[0].state=6;
 unbound=1;assert(!ActorMapDeathSightLease(r,&k));unbound=0;
 assert(ActorMapDeathSightLease(r,&k)&&!memcmp(a,&pending,sizeof(pending)));
 releasedPose=0;return 1;
}
static void check_heading(void){
 float x,aim[2]={-1,0},v[3]={0,-125,0};
 assert(ActorFloatRouteAngle(0,aim,v,0,&x)&&x==-90);
 assert(ActorFloatRouteAngle(0,aim,v,300,&x)&&x==-30);
 assert(ActorFloatRouteAngle(2,aim,v,0,&x)&&x==180);
 v[1]=1;assert(ActorFloatRouteAngle(0,aim,v,45,&x)&&x==0);
 v[2]=1;assert(ActorFloatRouteAngle(0,aim,v,45,&x)&&x==45);
 v[0]=NAN;assert(!ActorFloatRouteAngle(0,aim,v,0,&x));
}
#define Q_stricmp _stricmp
typedef struct { int type; int32_t integer;char string[32]; } GscStringCastValue;
static int ActorPoseLease(const GscEntityRef*r,cod1ActorLease_t*l){return ActorGoalLease(r,l);}
typedef struct {
 struct {int linked,contents,bmodel,svFlags;} r;
 int clipmask,client,physicsObject,neverFree,radius;
} gentity_t;
static gentity_t g_entities[MAX_GENTITIES];
@FIELDS@
enum{SVF_CASTAI=2,SVF_BOT=4};
static int poseOwned;
static int ActorArguments(const void*p,size_t n,void*d,size_t m,char*e,size_t z){return p&&n&&!d&&!m&&!e&&!z;}
static int ScriptSentientProtected(const void*p,size_t n){return 0;}
static int ActorOverlap(const void*p,size_t n,const void*q,size_t z){return p==q;}
static void EntityError(char*e,size_t n,const char*m){assert(!e&&!n&&m);}
static int ActorMapSuppressedDeath(const cod1ActorRecord_t*a,const C1FaceFrame*f){assert(0);return 0;}

int G_Cod1GscMapPoseStore(const cod1ActorLease_t*l,uint64_t id,const GscEntityRef*r,
 const GscStringCastValue*v,uint64_t runtime,uint64_t catalog,uint64_t selection,
 uint64_t frame,int source,uint64_t selected,int partial){
 return poseOwned&&ActorLeaseValid(l)&&id==92&&G_Cod1EntitySameAllocation(r)&&v&&runtime==11&&
     catalog==23&&selection==93&&frame==10&&selected==9&&
     ((poseOwned==1&&!partial&&source==2)||(poseOwned==6&&partial==1&&source>=1&&source<=3)||
      (poseOwned==8&&partial==2&&source==2)||(poseOwned==(partial?5:2)&&source==GSC_MAP_DEATH)||
      (poseOwned==(partial?4:3)&&source==GSC_MAP_PAIN)||
      (poseOwned==9&&partial==1&&source==GSC_MAP_REACQUIRE)||
      (poseOwned==7&&partial==1&&source==GSC_MAP_COMBAT));
}
enum{FRESH_AUX_EMPTY=0,FRESH_LINK_UNATTACHED=0};
static int cod1NormalRecords[1];
typedef struct {cod1ActorLease_t lease;} C1MCPrepared;
static struct {struct {struct {uint64_t selection;} queued;} projection[1];} cod1MapTrees;
static int ActorMapScriptedDeathReady(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,uint64_t f){return 0;}
static int routeCurrent;
static int ActorMapRouteGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return routeCurrent&&ActorLeaseValid(l)&&a==cod1Actors;
}
@DEATH_READY@
/* A retained death owner cannot enter the live controller branches. */
#define ActorMapTurretStack(a) (assert(0),0)
#define ActorMapTraverseOwned(a) (assert(0),0)
#define ActorMapTraverseStack(a) (assert(0),0)
#define ActorMapPainCurrent(a) (assert(0),0)
#define ActorMapOrdinaryStack(a) (assert(0),0)
#define ActorCustomCurrent(a) (assert(0),0)
#define ActorCustomResumeOwner(a) 0
#define ActorCustomReturned(a,f) 0
#define ActorLinkedBaseCurrent(a) 0
@POSE@
static void pose_writes(GscEntityRef ref,cod1ActorRecord_t*a){
 cod1ActorRecord_t saved=*a;
 C1FaceFrame*f=cod1FaceFrames,old=*f;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 GscStringCastValue v={1,0,"crouch"};
 gentity_t*e=&g_entities[ref.slot];
 m->actorSerial=a->serial;m->initialized=m->initTask=1;
 m->runtime=f->runtime=11;m->catalog=f->catalog=23;
 f->frame=10;f->identity=92;f->done=1;f->open=f->suppressed=f->count=f->nextNote=0;
 f->tick=level.time=10900;f->gameFrame=level.framenum=214;
 e->r.linked=1;poseOwned=1;
#define WRITE_POSE G_Cod1ActorWriteMapPoseField(&ref,&v,NULL,0)
#define DENY_POSE(x,y) do{unsigned char orig[sizeof(x)];cod1ActorRecord_t snapshot; \
 memcpy(orig,&(x),sizeof(x));(x)=(y);memcpy(&snapshot,a,sizeof(snapshot)); \
 assert(!WRITE_POSE&&!memcmp(&snapshot,a,sizeof(snapshot)));memcpy(&(x),orig,sizeof(x));}while(0)
 assert(WRITE_POSE&&a->scriptStrings.posePresent&&!strcmp(a->scriptStrings.pose,"crouch"));
 {
  cod1ActorRecord_t combat=*a;
  a->turretMount.currentStack[0]=4;a->combat.active=0;a->combat.receipt=0;
  a->mapPath.source=m->currentSource=GSC_MAP_PAIN;m->nativeClass268=a->mapPath.kind=0;
  a->mapPath.category=4;a->defaults.allocation.cell0120=1;
  memset(&a->scriptStrings,0,sizeof(a->scriptStrings));
  assert(!WRITE_POSE);poseOwned=3;
  assert(WRITE_POSE&&a->scriptStrings.posePresent&&!strcmp(a->scriptStrings.pose,"crouch"));
  strcpy(v.string,"stand");
  DENY_POSE(a->mapPath.category,7);DENY_POSE(a->mapPath.goal,0);DENY_POSE(m->actorSerial,124);
  DENY_POSE(m->lastSelectionFrame,8);DENY_POSE(m->selectionSerial,94);DENY_POSE(m->entered,0);
  DENY_POSE(a->critical.command_count,0);DENY_POSE(a->critical.commands[0].state,7);
  DENY_POSE(a->turretMount.currentTop,1);DENY_POSE(a->turretMount.currentStack[0],6);
  DENY_POSE(a->pathGraphReceipt,a->goalGraphReceipt);DENY_POSE(a->mapPath.source,1);
  DENY_POSE(ref.generation,20);DENY_POSE(f->done,0);DENY_POSE(f->open,1);
  DENY_POSE(a->nativeData.actor.zeroCells[4],1);DENY_POSE(f->suppressed,1);DENY_POSE(f->frame,11);
  assert(!ActorPoseWrite(NULL,&ref,"anim_pose",&v,NULL,0));
  assert(!strcmp(a->scriptStrings.pose,"crouch"));
  f->done=0;f->open=1;
  assert(!WRITE_POSE);poseOwned=4;
  assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"stand"));
  strcpy(v.string,"crouch");
  DENY_POSE(f->done,1);DENY_POSE(f->open,2);DENY_POSE(f->nextNote,1);DENY_POSE(f->count,1);
  DENY_POSE(f->identity,91);DENY_POSE(f->frame,11);DENY_POSE(f->gameFrame,213);
  DENY_POSE(a->mapPath.category,7);DENY_POSE(m->force250,1);DENY_POSE(m->resumed4,1);
  DENY_POSE(a->defaults.pathWords[0x380/4],1u);DENY_POSE(a->defaults.pathWords[0x380/4],0x10000u);
  DENY_POSE(a->stationaryGoal,1);DENY_POSE(a->pathPlanning,1);DENY_POSE(m->currentSource,2);
  DENY_POSE(m->actorSerial,124);DENY_POSE(m->selectionSerial,94);DENY_POSE(a->modelBusy,1);
  assert(!strcmp(a->scriptStrings.pose,"stand")&&WRITE_POSE&&!strcmp(a->scriptStrings.pose,"crouch"));
  /* The queued SET 6 has already unwound state 7. A combat
   * selection may retain either the cover or travel base. Neither
   * base is enough without the same goal, receipt and pain owner. */
  for(int base=1;base<=2;base++){
   *a=combat;a->turretMount.currentStack[0]=base;
   assert(a->combat.active&&a->goalGraphReceipt&&a->combat.receipt==a->goalGraphReceipt);
   a->mapPath.source=m->currentSource=GSC_MAP_PAIN;m->nativeClass268=a->mapPath.kind=0;
   a->mapPath.category=4;a->defaults.allocation.cell0120=1;
   strcpy(v.string,"stand");poseOwned=3;
   assert(ActorMapPendingCommand(a,NULL)&&!WRITE_POSE);
   poseOwned=4;
   DENY_POSE(a->combat.active,0);DENY_POSE(a->combat.receipt,103);
   DENY_POSE(a->goalGraphReceipt,0);DENY_POSE(a->goal.assignment,2);
   DENY_POSE(a->critical.command_count,0);DENY_POSE(a->critical.commands[0].state,7);
   DENY_POSE(a->turretMount.currentStack[0],3);DENY_POSE(a->turretMount.currentStack[0],4);
   DENY_POSE(a->mapPath.category,7);DENY_POSE(a->defaults.allocation.cell0120,4);
   DENY_POSE(a->pathGraphReceipt,a->goalGraphReceipt);DENY_POSE(a->pathPlanning,1);
   /* No route receipt may coexist with a nonzero count or total. */
   DENY_POSE(a->defaults.pathWords[0x380/4],1u);DENY_POSE(a->defaults.pathWords[0x380/4],0x10000u);
   DENY_POSE(m->actorSerial,124);DENY_POSE(m->selectionSerial,94);DENY_POSE(f->done,1);
   DENY_POSE(f->nextNote,1);DENY_POSE(f->count,1);DENY_POSE(f->tick,10850);
   m->nativeClass268=a->mapPath.kind=1;
   assert(ActorMapPendingCommand(a,NULL)&&!WRITE_POSE);
   m->nativeClass268=a->mapPath.kind=0;
   assert(!strcmp(a->scriptStrings.pose,"crouch")&&WRITE_POSE&&!strcmp(a->scriptStrings.pose,"stand"));
   assert(a->turretMount.currentStack[0]==base&&a->critical.stack[0]==6&&f->open&&!f->done);
   for(int movement=1;movement<=3;movement++){
    m->currentSource=a->mapPath.source=movement;
    a->mapPath.category=7;a->defaults.allocation.cell0120=4;poseOwned=6;
    assert(WRITE_POSE);
    DENY_POSE(a->mapPath.category,4);DENY_POSE(a->mapPath.kind,1);
    DENY_POSE(a->pathPlanning,1);DENY_POSE(a->stationaryGoal,1);
    DENY_POSE(a->critical.command_count,0);DENY_POSE(a->critical.commands[0].state,7);
    DENY_POSE(m->lastSelectionFrame,8);DENY_POSE(f->done,1);
    DENY_POSE(f->frame,11);DENY_POSE(f->count,1);DENY_POSE(poseOwned,3);
   }
   /* A final gait pose can wake before the victim's next clock.
    * Keep each base tied to its own selected action. */
   {
    const C1FaceFrame savedFrame=*f;
    m->currentSource=a->mapPath.source=2;a->mapPath.category=1;m->timer28=base==1?100:215;
    f->done=1;f->open=0;f->tick=level.previousTime=level.time-50;
    f->gameFrame=level.framenum-1;f->frame=m->lastSelectionFrame;
    strcpy(v.string,"crouch");poseOwned=8;
    assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"crouch"));
    assert(!a->alive&&a->critical.stack[0]==6&&f->done&&!f->open&&f->frame==m->lastSelectionFrame);
    strcpy(v.string,"stand");
    DENY_POSE(level.previousTime,f->tick-50);DENY_POSE(f->tick,level.time);
    DENY_POSE(f->open,1);DENY_POSE(f->done,0);DENY_POSE(f->count,1);DENY_POSE(f->nextNote,1);
    DENY_POSE(f->gameFrame,level.framenum);DENY_POSE(f->gameFrame,level.framenum-2);
    DENY_POSE(f->frame,8);DENY_POSE(f->frame,10);DENY_POSE(m->lastSelectionFrame,8);
    DENY_POSE(a->mapPath.category,7);DENY_POSE(a->mapPath.kind,1);DENY_POSE(a->mapPath.frame,8);
    DENY_POSE(a->critical.command_count,0);DENY_POSE(a->critical.commands[0].state,7);
    DENY_POSE(m->timer28,200);DENY_POSE(a->turretMount.currentStack[0],3-base);
    DENY_POSE(m->timer28,base==1?215:100);DENY_POSE(m->timer28,101);
    DENY_POSE(a->combat.active,0);DENY_POSE(a->combat.receipt,103);
    DENY_POSE(a->goalGraphReceipt,0);DENY_POSE(a->goal.assignment,2);
    DENY_POSE(a->defaults.allocation.cell0120,3);DENY_POSE(m->resumed4,1);
    DENY_POSE(m->selectionSerial,94);DENY_POSE(poseOwned,6);
    assert(!strcmp(a->scriptStrings.pose,"crouch"));
    if(base==2)m->timer28=211;
    else DENY_POSE(m->timer28,211);
    assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"stand"));
    *f=savedFrame;
   }
  }
  /* After the final crouch, cover's stop MAIN can ask which node
   * it still holds. The read never enables the generic field owner. */
  {
   cod1ActorLease_t lease;
   *a=combat;a->turretMount.currentStack[0]=1;a->turretMount.claimedNode40=1;
   m->currentSource=a->mapPath.source=1;m->timer28=100;m->nativeClass268=a->mapPath.kind=0;
   a->mapPath.category=7;a->defaults.allocation.cell0120=4;
   const cod1ActorRecord_t snapshot=*a;
#define READ_HELD ActorMapPendingCoverRead(&ref,"node",&lease)
#define STALE_HELD(x,y) do{unsigned char orig[sizeof(x)];memcpy(orig,&(x),sizeof(x)); \
   (x)=(y);assert(!READ_HELD);memcpy(&(x),orig,sizeof(x));assert(READ_HELD);}while(0)
   assert(READ_HELD&&ActorLeaseValid(&lease)&&ActorMapPendingCoverRead(&ref,"NODE",&lease));
   assert(!ActorRetainedFieldOwner(&ref,"node",&lease)&&!ActorMapPendingCoverRead(&ref,"prevnode",&lease));
   STALE_HELD(ref.generation,20);STALE_HELD(a->turretMount.currentStack[0],2);
   STALE_HELD(a->turretMount.claimedNode40,0);STALE_HELD(a->turretMount.mounted,1);
   STALE_HELD(a->critical.command_count,0);STALE_HELD(a->critical.commands[0].state,8);
   STALE_HELD(a->combat.receipt,a->goalGraphReceipt+1);STALE_HELD(a->mapPath.goal,0);
   STALE_HELD(m->currentSource,2);STALE_HELD(m->timer28,101);STALE_HELD(m->actorSerial,124);
   STALE_HELD(a->mapPath.category,4);STALE_HELD(a->pathGraphReceipt,1);
   STALE_HELD(a->defaults.pathWords[0x380/4],1u);STALE_HELD(a->defaults.allocation.cell0120,2);
   STALE_HELD(m->runtime,12);STALE_HELD(f->open,0);STALE_HELD(f->done,1);
   STALE_HELD(f->frame,11);STALE_HELD(f->tick,level.previousTime);STALE_HELD(f->gameFrame,213);
   STALE_HELD(a->motion.busy,1);STALE_HELD(a->spatial.linked,0);STALE_HELD(f->suppressed,1);
   assert(!memcmp(&snapshot,a,sizeof(snapshot)));
#undef STALE_HELD
#undef READ_HELD
  }
  /* A search MAIN completing stop in STEP must retain the actual
   * path, receipt, selection and pending death on this actor. */
  *a=combat;a->turretMount.currentStack[0]=2;
  m->currentSource=a->mapPath.source=GSC_MAP_REACQUIRE;
  m->nativeClass268=a->mapPath.kind=0;m->timer28=203;
  a->mapPath.category=2;a->defaults.allocation.cell0120=4;
  a->pathGraphReceipt=a->goalGraphReceipt;
  a->defaults.pathWords[0x380/4]=0x00030003u;
  strcpy(v.string,"stand");poseOwned=9;
  assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"stand"));
  strcpy(v.string,"crouch");
  DENY_POSE(a->turretMount.currentStack[0],1);DENY_POSE(a->turretMount.claimedNode40,1);
  DENY_POSE(a->combat.active,0);DENY_POSE(a->combat.receipt,a->goalGraphReceipt+1);
  DENY_POSE(a->goal.assignment,2);DENY_POSE(a->critical.command_count,0);
  DENY_POSE(a->critical.commands[0].state,7);DENY_POSE(a->defaults.allocation.cell0120,3);
  DENY_POSE(m->timer28,202);DENY_POSE(m->timer28,207);
  DENY_POSE(a->mapPath.category,7);DENY_POSE(a->mapPath.kind,1);
  DENY_POSE(a->pathGraphReceipt,0);DENY_POSE(a->pathGraphReceipt,a->goalGraphReceipt+1);
  DENY_POSE(a->defaults.pathWords[0x380/4],0);DENY_POSE(a->defaults.pathWords[0x380/4],0x00020003u);
  DENY_POSE(a->defaults.pathWords[0x380/4],0x00210021u);DENY_POSE(a->defaults.pathWords[0],0x7fc00000u);
  DENY_POSE(a->stationaryGoal,1);DENY_POSE(a->pathPlanning,1);DENY_POSE(m->force250,1);DENY_POSE(m->resumed4,1);
  DENY_POSE(f->done,1);DENY_POSE(f->nextNote,1);DENY_POSE(f->count,1);DENY_POSE(f->frame,11);
  DENY_POSE(m->lastSelectionFrame,8);DENY_POSE(m->selectionSerial,94);DENY_POSE(poseOwned,7);
  m->timer28=206;
  assert(!strcmp(a->scriptStrings.pose,"stand")&&WRITE_POSE&&!strcmp(a->scriptStrings.pose,"crouch"));
  *a=combat;a->turretMount.currentStack[0]=2;
  m->currentSource=a->mapPath.source=GSC_MAP_COMBAT;
  m->nativeClass268=a->mapPath.kind=0;m->timer28=200;
  a->mapPath.category=4;a->defaults.allocation.cell0120=3;
  strcpy(v.string,"stand");poseOwned=7;
  assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"stand"));
  strcpy(v.string,"crouch");
  DENY_POSE(a->turretMount.currentStack[0],1);DENY_POSE(a->combat.active,0);
  DENY_POSE(a->combat.receipt,a->goalGraphReceipt+1);DENY_POSE(a->mapPath.goal,0);
  DENY_POSE(a->critical.command_count,0);DENY_POSE(a->critical.commands[0].state,7);
  DENY_POSE(a->defaults.allocation.cell0120,4);DENY_POSE(m->timer28,202);
  DENY_POSE(a->mapPath.category,7);DENY_POSE(a->mapPath.kind,1);
  DENY_POSE(a->defaults.pathWords[0x380/4],1u);DENY_POSE(a->defaults.pathWords[0x380/4],0x10000u);
  DENY_POSE(a->stationaryGoal,1);DENY_POSE(a->pathPlanning,1);DENY_POSE(a->pathGraphReceipt,1);
  DENY_POSE(f->done,1);DENY_POSE(f->nextNote,1);DENY_POSE(f->count,1);DENY_POSE(f->frame,11);
  DENY_POSE(m->lastSelectionFrame,8);DENY_POSE(m->selectionSerial,94);DENY_POSE(poseOwned,3);
  assert(!strcmp(a->scriptStrings.pose,"stand")&&WRITE_POSE);
  {
   const cod1ActorRecord_t saved=*a;
   cod1ActorLease_t lease;
   assert(Cod1ActorCriticalBegin(&a->critical,0)==COD1_CRITICAL_READ_LABEL);
   assert(a->critical.top==1&&a->critical.stack[1]==COD1_CRITICAL_STATE&&
          a->critical.command_count==1&&a->critical.commands[0].operation==1&&
          a->critical.commands[0].state==6&&ActorMapPendingCommand(a,NULL));
   assert(ActorClockLease(&ref,&lease)&&G_Cod1BspLinkedOwner(&lease)&&!ActorGoalLease(&ref,&lease));
#define DENY_OVERLAY(field,value) do{int old=(field);(field)=(value); \
    assert(!ActorDeathLifetime(a)&&!ActorMapPendingCommand(a,NULL));(field)=old;}while(0)
   DENY_OVERLAY(a->critical.stack[1],7);DENY_OVERLAY(a->critical.top,2);
   DENY_OVERLAY(a->critical.command_count,2);DENY_OVERLAY(a->critical.command_count,0);
   DENY_OVERLAY(a->critical.commands[0].state,8);DENY_OVERLAY(a->critical.commands[0].operation,2);
   DENY_OVERLAY(a->turretMount.currentTop,1);DENY_OVERLAY(a->damageLocation230,0);
#undef DENY_OVERLAY
   a->turretMount.currentStack[0]=6;a->critical.command_count=0;
   assert(!ActorDeathLifetime(a));a->critical.top=0;assert(ActorDeathLifetime(a));
   *a=saved;
  }
  puts("PASS interrupted combat stance while SET 6 is pending on the current STEP");
  f->done=1;f->open=0;
  poseOwned=1;*a=combat;
  puts("PASS pending pain note on bases 1, 2 and 4, owner and pose guards");
 }
 strcpy(v.string,"stand");
 assert(!ActorPoseWrite(NULL,&ref,"anim_pose",&v,NULL,0));
 assert(!ActorPoseWriteSelected(1,&ref,"anim_movement",&v,NULL,0));
 DENY_POSE(ref.epoch,9);DENY_POSE(ref.generation,20);DENY_POSE(ref.slot,21);
 DENY_POSE(a->serial,124);DENY_POSE(m->actorSerial,124);DENY_POSE(m->runtime,12);
 DENY_POSE(m->catalog,24);DENY_POSE(m->initTask,0);DENY_POSE(m->initialized,0);
 DENY_POSE(m->selectionSerial,94);DENY_POSE(m->invalid,1);DENY_POSE(a->mapPath.frame,8);
 DENY_POSE(a->combat.active,0);DENY_POSE(a->combat.receipt,103);
 DENY_POSE(a->critical.command_count,0);DENY_POSE(a->critical.commands[0].operation,2);
 DENY_POSE(a->critical.commands[0].state,5);DENY_POSE(a->critical.stack[0],1);
 DENY_POSE(a->turretMount.currentStack[0],6);DENY_POSE(a->turretMount.mounted,1);
 DENY_POSE(a->dobj.busy,1);DENY_POSE(a->spatial.busy,1);DENY_POSE(a->modelBusy,1);
 DENY_POSE(a->modelMethodBusy,1);DENY_POSE(a->motion.active,1);DENY_POSE(a->motion.busy,1);
 DENY_POSE(a->motion.model,1);DENY_POSE(a->spatial.linked,0);DENY_POSE(e->r.linked,0);
 DENY_POSE(e->r.contents,1);DENY_POSE(e->clipmask,1);DENY_POSE(e->client,1);
 DENY_POSE(e->r.svFlags,SVF_CASTAI);DENY_POSE(e->r.bmodel,1);DENY_POSE(e->physicsObject,1);
 DENY_POSE(cod1ActorEngineSceneBusyEpoch,ref.epoch);DENY_POSE(level.restarted,1);
 DENY_POSE(f->done,0);DENY_POSE(f->open,1);DENY_POSE(f->suppressed,1);DENY_POSE(f->count,1);
 DENY_POSE(f->nextNote,1);DENY_POSE(f->tick,10850);DENY_POSE(f->gameFrame,213);
 DENY_POSE(f->frame,9);DENY_POSE(f->frame,11);DENY_POSE(f->identity,91);DENY_POSE(unbound,1);
 DENY_POSE(poseOwned,0);DENY_POSE(v.type,2);DENY_POSE(a->nativeData.actor.zeroCells[4],1);
 assert(!strcmp(a->scriptStrings.pose,"crouch"));
 assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"stand"));
 memset(v.string,'x',sizeof(v.string));assert(!WRITE_POSE);
 strcpy(v.string,"prone");assert(!WRITE_POSE&&!strcmp(a->scriptStrings.pose,"stand"));
 a->nativeData.actor.zeroCells[4]=1;assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"prone"));
 DENY_POSE(a->nativeData.actor.zeroCells[5],UINT32_MAX);
 /* Transfer to state 6 retires this route even when the actor's
  * allocation and its row survive. Death has its own setter. */
 a->turretMount.currentStack[0]=6;a->critical.command_count=0;
 assert(ActorDeathLifetime(a)&&!WRITE_POSE);
 poseOwned=0;m->currentSource=a->mapPath.source=GSC_MAP_DEATH;
 m->nativeClass268=a->mapPath.kind=0;m->lastSelectionFrame=a->mapPath.frame=f->frame;
 assert(ActorMapDeathSource(a)&&WRITE_POSE);
 /* A drain can wake the retained death MAIN exactly one frame later.
  * A detached actor still needs a bound corpse and the same task. */
 a->nativeData.actor.zeroCells[4]=0;strcpy(v.string,"crouch");
 m->lastSelectionFrame=a->mapPath.frame=9;m->timer28=400;
 assert(!WRITE_POSE);poseOwned=1;assert(!WRITE_POSE);poseOwned=2;
 assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"crouch"));
 strcpy(v.string,"stand");
 assert(!ActorPoseWrite(NULL,&ref,"anim_pose",&v,NULL,0));
 assert(!ActorPoseWriteSelected(1,&ref,"anim_alertness",&v,NULL,0));
 DENY_POSE(a->pathPlanning,1);DENY_POSE(a->stationaryGoal,1);DENY_POSE(m->force250,1);
 DENY_POSE(a->scriptedAux.link,1);DENY_POSE(a->scriptedAux.record,1);DENY_POSE(cod1NormalRecords[0],1);
 DENY_POSE(m->timer28,401);DENY_POSE(m->entered,0);DENY_POSE(m->resumed4,1);
 DENY_POSE(m->invalid,1);DENY_POSE(m->currentSource,2);DENY_POSE(m->selectionSerial,94);
 DENY_POSE(m->lastSelectionFrame,8);DENY_POSE(a->mapPath.frame,8);
 DENY_POSE(a->mapPath.source,2);DENY_POSE(a->turretMount.currentStack[0],1);
 DENY_POSE(ref.generation,20);DENY_POSE(m->actorSerial,124);DENY_POSE(m->runtime,12);
 DENY_POSE(unbound,1);DENY_POSE(a->motion.active,1);DENY_POSE(a->dobj.busy,1);
 DENY_POSE(a->spatial.linked,0);DENY_POSE(e->r.linked,0);DENY_POSE(e->r.contents,1);
 DENY_POSE(f->done,0);DENY_POSE(f->open,1);DENY_POSE(f->suppressed,1);DENY_POSE(f->nextNote,1);
 DENY_POSE(f->count,1);DENY_POSE(f->identity,91);DENY_POSE(f->tick,10850);DENY_POSE(f->frame,11);
 DENY_POSE(v.type,2);DENY_POSE(a->nativeData.actor.zeroCells[4],1);
 assert(!strcmp(a->scriptStrings.pose,"crouch"));
 assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"stand"));
 f->open=1;f->done=0;
 strcpy(v.string,"crouch");assert(!WRITE_POSE);poseOwned=5;
 assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"crouch"));
 strcpy(v.string,"stand");
 DENY_POSE(f->done,1);DENY_POSE(f->open,2);DENY_POSE(f->suppressed,1);DENY_POSE(f->count,1);
 DENY_POSE(f->nextNote,1);DENY_POSE(f->tick,10850);DENY_POSE(f->frame,11);
 DENY_POSE(m->timer28,401);DENY_POSE(m->selectionSerial,94);DENY_POSE(m->lastSelectionFrame,8);
 DENY_POSE(m->invalid,1);DENY_POSE(a->mapPath.kind,1);DENY_POSE(a->stationaryGoal,1);
 assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"stand"));
 m->timer28=401;a->nativeData.entity.nativeContents=CONTENTS_CORPSE;
 strcpy(v.string,"crouch");
 DENY_POSE(f->done,1);DENY_POSE(f->nextNote,1);DENY_POSE(f->frame,11);
 DENY_POSE(poseOwned,0);DENY_POSE(m->timer28,402);DENY_POSE(m->selectionSerial,94);
 assert(WRITE_POSE&&!strcmp(a->scriptStrings.pose,"crouch"));
 f->done=1;f->open=0;strcpy(v.string,"stand");assert(!WRITE_POSE);
 poseOwned=2;
 DENY_POSE(f->done,0);DENY_POSE(f->done,2);DENY_POSE(f->frame,11);DENY_POSE(f->count,1);
 DENY_POSE(m->timer28,402);DENY_POSE(m->selectionSerial,94);DENY_POSE(m->lastSelectionFrame,8);
 DENY_POSE(a->mapPath.kind,1);DENY_POSE(a->nativeData.entity.nativeContents,0);
 DENY_POSE(a->spatial.linked,0);DENY_POSE(ref.generation,20);DENY_POSE(poseOwned,0);
 assert(!strcmp(a->scriptStrings.pose,"crouch")&&WRITE_POSE&&!strcmp(a->scriptStrings.pose,"stand"));
 puts("PASS death MAIN pose during STEP and final script drain, detached notes and stale selection refusals");
 *a=saved;*f=old;
#undef DENY_POSE
#undef WRITE_POSE
 puts("PASS genuine anim_pose store before SET 6, prone conflicts, owner and phase refusals, normal death route");
}
static void flags(const GscEntityRef*r,cod1ActorRecord_t*a){
 const char*names[]={"DropWeapon","pacifist","dontAvoidPlayer","drawONcompass"};
 const char*denied[]={"allowdeath","weapon","name","team","health","useable","chainfallback",
                      "followmin","followmax","enemy","anim_pose","notAField"};
 cod1ActorRecord_t b=*a;
 int *words[]={&b.nativeData.actor.dropweapon,&b.nativeData.actor.pacifist,
               &b.nativeData.actor.dontavoidplayer,&b.nativeData.actor.drawoncompass};
 GscStringCastValue value={5,1};
 for(unsigned k=0;k<4;k++){
  value.integer=k?INT32_MIN+k:1;
  assert(ActorScriptFlagWrite(r,names[k],&value));*words[k]=value.integer;
  assert(!memcmp(a,&b,sizeof(b)));
  value.integer=0;assert(ActorScriptFlagWrite(r,names[k],&value));*words[k]=0;
  assert(!memcmp(a,&b,sizeof(b)));
 }
 value.integer=1;
 for(unsigned k=0;k<sizeof(denied)/sizeof(*denied);k++)assert(!ActorScriptFlagWrite(r,denied[k],&value));
 value.type=4;assert(!ActorScriptFlagWrite(r,names[0],&value)&&!memcmp(a,&b,sizeof(b)));
}
int main(void){
 static const char *const teams[]={NULL,"axis","allies","neutral","dead"};
 for(unsigned i=1;i<=4;i++)assert(!strcmp(ActorScriptTeamName(i),teams[i]));
 assert(!ActorScriptTeamName(0)&&!ActorScriptTeamName(5)&&!ActorScriptTeamName(UINT32_MAX));
 cod1ActorRecord_t*a=cod1Actors,b;
 cod1ActorLease_t l,k;
 GscEntityRef ref={5,22,19};
 int i,j,cases=0;
 GscStringCastValue setDrop={5,1};
 a->nativeDataInitialized=a->dataInitialized=a->spatial.linked=1;
 a->owner=ref;a->serial=123;a->sentientIndex=7;cod1ActorByEntity[ref.slot]=1;
 check_heading();
 a->alive=1;flags(&ref,a);
 assert(ActorFloatReceiver(&ref,COD1_ACTOR_MOTION_ANGLE,&l));
 assert(ActorFloatReceiver(&ref,R243_ACTOR_FLOAT_PATH,&l));
 assert(!ActorFloatReceiver(&ref,0,&k));
 assert(ActorGoalLease(&ref,&l)&&ActorClockLease(&ref,&k)&&G_Cod1BspLinkedOwner(&l));
 a->alive=0;assert(!ActorClockLease(&ref,&k)&&!G_Cod1BspLinkedOwner(&l));
 a->damageLocation230=3;a->damageTaken21c=96;a->nativeData.entity.health=-95;
 for(i=0;i<2;++i)for(j=0;j<2;++j){
  a->damageWorldEpoch=i?0:5;a->damageAttacker.serial=i?73:0;a->damageAttacker.owner.epoch=i?5:0;
  a->turretMount.currentStack[0]=j?6:2;a->critical.stack[0]=6;
  a->critical.command_count=!j;a->critical.commands[0].operation=1;a->critical.commands[0].state=6;
  a->mapPath.frame=9;a->mapPath.goal=a->goal.assignment=1;
  a->mapPath.source=GSC_MAP_DEATH;a->mapPath.category=4;
  a->defaults.allocation.cell0120=1;a->scriptedController.timer28=400+i;
  a->goalGraphReceipt=71;a->combat.active=i;a->combat.receipt=i?71:0;
  b=*a;
  assert(ActorClockLease(&ref,&k)&&G_Cod1BspLinkedOwner(&l)&&!ActorGoalLease(&ref,&k));
  assert(ActorRetainedFieldOwner(&ref,"weapon",&k)&&ActorRetainedFieldOwner(&ref,"Name",&k));
  assert(ActorRetainedFieldOwner(&ref,"groundType",&k)&&ActorRetainedFieldOwner(&ref,"team",&k));
  assert(ActorFloatReceiver(&ref,R243_ACTOR_FLOAT_ENEMY,&k)&&!memcmp(&k,&l,sizeof(k)));
  assert(!ActorFloatReceiver(&ref,R243_ACTOR_FLOAT_PATH,&k));
  assert(ActorFloatReceiver(&ref,COD1_ACTOR_MOTION_ANGLE,&k)==j);
  if(j)assert(!memcmp(&k,&l,sizeof(k)));
  if(j){
   cod1ActorScriptedController_t *m=&a->scriptedController;
   m->lastSelectionFrame=9;m->selectionSerial=93;m->entered=1;m->currentSource=GSC_MAP_DEATH;
   cod1Sentients[7].defaults.team=2;
   assert(ActorMapDeathSightLease(&ref,&k)==!i);
   if(!i)check_sight(&ref,&l);
   m->timer28=400;assert(ActorMapDeathSightLease(&ref,&k));
   C1FaceFrame*f=cod1FaceFrames;
   *f=(C1FaceFrame){9,1};m->actorSerial=a->serial;
#define BLEND ActorMapDeathBlendLease(&ref,&k)
   assert(BLEND&&!ActorMapPendingTagLease(&ref,&k));
#define NO_BLEND(field,value) do{unsigned char save[sizeof(field)];memcpy(save,&(field),sizeof(field)); \
    (field)=(value);assert(!BLEND);memcpy(&(field),save,sizeof(field));assert(BLEND);}while(0)
   NO_BLEND(m->actorSerial,124);NO_BLEND(m->currentSource,2);NO_BLEND(m->timer28,401);
   NO_BLEND(m->lastSelectionFrame,10);NO_BLEND(m->selectionSerial,0);
   NO_BLEND(m->invalid,1);NO_BLEND(m->entered,0);
   NO_BLEND(a->spatial.linked,0);NO_BLEND(a->turretMount.mounted,1);
   NO_BLEND(a->mapPath.frame,8);NO_BLEND(a->mapPath.source,2);
   NO_BLEND(f->frame,10);NO_BLEND(f->done,0);NO_BLEND(f->open,1);
   NO_BLEND(f->suppressed,1);NO_BLEND(f->count,1);NO_BLEND(f->nextNote,1);
   NO_BLEND(unbound,1);NO_BLEND(level.spawning,1);NO_BLEND(level.restarted,1);
   NO_BLEND(cod1ActorEngineSceneBusyEpoch,ref.epoch);
   /* The next STEP already owns its open pose. The retained MAIN
    * still points at the previous frame until the Actor pass. */
   {
    C1FaceFrame closed=*f;
    f->frame=10;f->identity=43;f->done=0;f->open=1;
    f->tick=level.time;f->gameFrame=level.framenum;
    assert(!BLEND);blendPartial=1;
    assert(BLEND&&!ActorMapPendingTagLease(&ref,&k));
    NO_BLEND(f->identity,42);NO_BLEND(f->frame,11);NO_BLEND(f->frame,9);
    NO_BLEND(f->tick,level.time-1);NO_BLEND(f->gameFrame,level.framenum+1);
    NO_BLEND(f->done,1);NO_BLEND(f->open,0);NO_BLEND(f->suppressed,1);
    NO_BLEND(f->count,1);NO_BLEND(f->nextNote,1);NO_BLEND(m->lastSelectionFrame,8);
    NO_BLEND(a->mapPath.frame,8);NO_BLEND(m->timer28,401);
    NO_BLEND(a->spatial.linked,0);NO_BLEND(m->actorSerial,124);
    /* A note from a later actor can resume the same script after our
     * row closed. Require a unique stepped row before the next MAIN. */
    f->done=1;f->open=0;assert(!BLEND);blendPartial=0;assert(!BLEND);
    blendStepped=1;assert(BLEND);
    NO_BLEND(f->identity,42);NO_BLEND(f->frame,11);NO_BLEND(f->frame,8);
    NO_BLEND(f->tick,level.time-1);NO_BLEND(f->gameFrame,level.framenum+1);
    NO_BLEND(f->open,1);NO_BLEND(f->done,0);NO_BLEND(f->count,1);
    NO_BLEND(m->lastSelectionFrame,8);NO_BLEND(a->mapPath.frame,8);
    NO_BLEND(m->timer28,401);NO_BLEND(m->actorSerial,124);
    *f=closed;blendStepped=0;assert(BLEND);
   }
#undef NO_BLEND
#undef BLEND
   for(unsigned team=0;team<=5;team++){
    cod1Sentients[7].defaults.team=team;
    assert(ActorMapDeathSightLease(&ref,&k)==(team==1||team==2));
    assert(ActorMapFallingLease(&ref,&k,1)==(team>=1&&team<=3));
   }
   cod1Sentients[7].defaults.team=3;
#define NO_BODY(field,value) do{unsigned char save[sizeof(field)];memcpy(save,&(field),sizeof(field)); \
    (field)=(value);assert(!ActorMapFallingLease(&ref,&k,1));memcpy(&(field),save,sizeof(field));}while(0)
   NO_BODY(a->alive,1);NO_BODY(a->spatial.linked,0);NO_BODY(a->turretMount.currentStack[0],3);
   NO_BODY(m->timer28,401);NO_BODY(m->lastSelectionFrame,10);NO_BODY(m->selectionSerial,0);
   NO_BODY(m->invalid,1);NO_BODY(m->entered,0);NO_BODY(m->currentSource,2);
#undef NO_BODY
   assert(ActorMapFallingLease(&ref,&k,1)&&!memcmp(&k,&l,sizeof(k)));
   cod1Sentients[7].defaults.team=4;assert(!ActorMapDeathSightLease(&ref,&k));
   cod1Sentients[7].defaults.team=1;
   m->lastSelectionFrame++;assert(!ActorMapDeathSightLease(&ref,&k));--m->lastSelectionFrame;
   m->invalid=1;assert(!ActorMapDeathSightLease(&ref,&k));m->invalid=0;
   m->timer28=401;assert(!ActorMapDeathSightLease(&ref,&k));
   assert(!ActorMapDeathSelfLease(&ref,&k));
   cod1Sentients[7].defaults.team=4;
   assert(ActorMapDeathSelfLease(&ref,&k)&&!memcmp(&k,&l,sizeof(k))&&
          !ActorMapDeathSightLease(&ref,&k)&&!ActorMapFallingLease(&ref,&k,1));
#define NO_SELF(field,value) do{unsigned char save[sizeof(field)];memcpy(save,&(field),sizeof(field)); \
    (field)=(value);assert(!ActorMapDeathSelfLease(&ref,&k));memcpy(&(field),save,sizeof(field));}while(0)
   NO_SELF(m->timer28,400);NO_SELF(m->selectionSerial,0);NO_SELF(m->actorSerial,124);
   NO_SELF(m->lastSelectionFrame,10);NO_SELF(m->currentSource,2);NO_SELF(m->invalid,1);
   NO_SELF(m->entered,0);NO_SELF(a->spatial.linked,0);NO_SELF(a->turretMount.mounted,1);
   NO_SELF(a->alive,1);NO_SELF(unbound,1);NO_SELF(level.restarted,1);
#undef NO_SELF
   cod1Sentients[7].defaults.team=1;
   *a=b;
  }
  if(!j&&i){
   cod1ActorScriptedController_t *m=&a->scriptedController;
   m->lastSelectionFrame=a->mapPath.frame;m->selectionSerial=93;m->entered=1;
   m->currentSource=a->mapPath.source=2;m->nativeClass268=a->mapPath.kind=1;
   pose_writes(ref,a);
   cod1ActorRecord_t pending=*a;
   {
    C1MCPrepared row={l};
    a->turretMount.currentStack[0]=4;a->combat.active=0;a->combat.receipt=0;
    m->actorSerial=a->serial;m->initTask=1;
    m->currentSource=a->mapPath.source=3;m->nativeClass268=a->mapPath.kind=0;
    a->mapPath.category=1;a->mapPath.goal=3;
    a->goal.changed=a->goal.assigned=1;a->goal.assignment=4;
    routeCurrent=1;
    assert(ActorMapPendingTagLease(&ref,&k)&&!memcmp(&k,&l,sizeof(k)));
    assert(!ActorMapDeathBlendLease(&ref,&k)&&!ActorGoalLease(&ref,&k));
    assert(ActorMapDeathReady(&row,10)&&!ActorMapDeathReady(&row,9));
    routeCurrent=0;assert(!ActorMapDeathReady(&row,10));routeCurrent=1;
    --row.lease.serial;assert(!ActorMapDeathReady(&row,10));++row.lease.serial;
    a->goal.changed=0;
    assert(!ActorMapPendingTagLease(&ref,&k)&&!ActorMapDeathReady(&row,10));
    *a=pending;
   }
   assert(!ActorMapDeathBlendLease(&ref,&k));
#define ANGLE ActorFloatReceiver(&ref,COD1_ACTOR_MOTION_ANGLE,&k)
   cod1Sentients[7].defaults.team=1;
   check_sight(&ref,&l);
   if(!released_sight(&ref,&l)){fputs("FAIL sight after EXIT 9 before SET 6\n",stderr);return 1;}
   *a=pending;
#define NO_READ(x) do{x;assert(!ANGLE&&!ActorMapDeathSightLease(&ref,&k));*a=pending;++cases;}while(0)
   assert(ANGLE&&!memcmp(&k,&l,sizeof(k))&&!memcmp(&pending,a,sizeof(pending)));
   assert(!ActorMapFallingLease(&ref,&k,1));
   assert(!ActorFloatReceiver(&ref,R243_ACTOR_FLOAT_PATH,&k)&&!ActorGoalLease(&ref,&k));
   NO_READ(--m->lastSelectionFrame);NO_READ(m->invalid=1);NO_READ(m->selectionSerial=0);
   NO_READ(++m->nativeClass268);NO_READ(++m->currentSource);NO_READ(m->entered=0);
   NO_READ(a->combat.active=0);NO_READ(++a->combat.receipt);NO_READ(++a->goal.assignment);
   NO_READ(a->critical.command_count=0);NO_READ(a->critical.commands[0].state=5);
   NO_READ(a->critical.commands[0].operation=2);NO_READ(a->turretMount.currentStack[0]=6);
   NO_READ(a->dobj.busy=1);NO_READ(a->spatial.busy=1);NO_READ(a->modelBusy=1);
   NO_READ(a->serial++);NO_READ(a->damageAttacker.owner.epoch++);
   unbound=1;assert(!ANGLE);unbound=0;
   level.spawning=1;assert(!ANGLE);level.spawning=0;
   level.restarted=1;assert(!ANGLE);level.restarted=0;
   cod1ActorEngineSceneBusyEpoch=ref.epoch;assert(!ANGLE);cod1ActorEngineSceneBusyEpoch=0;
   assert(ANGLE);*a=b;
#undef NO_READ
#undef ANGLE
  }
  a->mapPath.source=0;assert(!ActorFloatReceiver(&ref,COD1_ACTOR_MOTION_ANGLE,&k));*a=b;
  a->goalGraphReceipt=0;assert(!ActorFloatReceiver(&ref,COD1_ACTOR_MOTION_ANGLE,&k));*a=b;
  a->serial++;assert(!ActorFloatReceiver(&ref,COD1_ACTOR_MOTION_ANGLE,&k));*a=b;
  flags(&ref,a);
  assert(ActorRetainedFieldOwner(&ref,"health",&k)&&ActorRetainedFieldOwner(&ref,"dropweapon",&k));
  assert(ActorRetainedFieldOwner(&ref,"radius",&k)&&ActorScriptInt32Cell(&k,"radius")==&g_entities[ref.slot].radius);
  assert(!ActorRetainedFieldOwner(&ref,"goalradius",&k));
  assert(ActorRetainedFieldOwner(&ref,"accuracy",&k)==!j);
  assert(ActorRetainedFieldOwner(&ref,"accuracyStationaryMod",&k)==!j);
  assert(ActorRetainedFieldOwner(&ref,"favoriteenemy",&k)==!j);
  assert(!ActorRetainedFieldOwner(&ref,"grenadeawareness",&k));
  assert(!ActorRetainedFieldOwner(&ref,"interval",&k));
  assert(ActorRetainedFieldOwner(&ref,"chainfallback",&k)&&ActorRetainedFieldOwner(&ref,"useable",&k));
  assert(!ActorRetainedFieldOwner(&ref,"grenade",&k)&&!ActorRetainedFieldOwner(&ref,"node",&k));
  assert(!ActorRetainedFieldOwner(&ref,"anim_pose",&k));
  assert(ActorRetainedFieldOwner(&ref,"lookForward",&k)&&ActorRetainedFieldOwner(&ref,"LOOKRIGHT",&k)&&
         ActorRetainedFieldOwner(&ref,"lookup",&k)&&!memcmp(&k,&l,sizeof(k)));
  assert(!ActorScriptFlagWrite(&ref,"lookforward",&setDrop)&&
         !ActorScriptFlagWrite(&ref,"lookright",&setDrop)&&!ActorScriptFlagWrite(&ref,"lookup",&setDrop));
  assert(!ActorRetainedFieldOwner(&ref,"lookat",&k)&&!ActorPoseLease(&ref,&k));
  assert(!memcmp(a,&b,sizeof(*a)));
  cod1ActorEngineSceneBusyEpoch=ref.epoch;assert(!ActorRetainedFieldOwner(&ref,"weapon",&k));
  assert(!ActorRetainedFieldOwner(&ref,"lookforward",&k));
  cod1ActorEngineSceneBusyEpoch=0;a->motion.busy=1;assert(!ActorRetainedFieldOwner(&ref,"weapon",&k));
  assert(!ActorRetainedFieldOwner(&ref,"lookup",&k));
  assert(!ActorScriptFlagWrite(&ref,"dropweapon",&setDrop));
  a->motion.busy=0;
  level.restarted=1;assert(!ActorScriptFlagWrite(&ref,"dropweapon",&setDrop));level.restarted=0;
  level.spawning=1;assert(!ActorScriptFlagWrite(&ref,"dropweapon",&setDrop));level.spawning=0;
  cod1ActorEngineSceneBusyEpoch=ref.epoch;assert(!ActorScriptFlagWrite(&ref,"dropweapon",&setDrop));
  cod1ActorEngineSceneBusyEpoch=0;
  assert(!memcmp(&b,a,sizeof(b)));
#define BAD(expr) do{expr;assert(!ActorRetainedFieldOwner(&ref,"lookright",&k)&&!ActorScriptFlagWrite(&ref,"dropweapon",&setDrop)&&!G_Cod1BspLinkedOwner(&l)&&!ActorClockLease(&ref,&k)&&!ActorFloatReceiver(&ref,COD1_ACTOR_MOTION_ANGLE,&k));*a=b;++cases;}while(0)
  BAD(a->damageLocation230=0);BAD(a->damageTaken21c=0);BAD(a->damageStateUnavailable=1);
  BAD(a->dataInitialized=0);BAD(a->nativeDataInitialized=0);BAD(a->nativeData.entity.health=1);
  BAD(a->defaults.lifeWords[(0x2a4-0x26c)/4]=1);BAD(a->turretMount.currentTop=1);BAD(a->owner.epoch=0);
  BAD(a->critical.top=1);BAD(a->critical.stack[0]=4);BAD(a->critical.command_count=2);
  if(i){BAD(a->damageAttacker.owner.epoch=4);BAD(a->damageWorldEpoch=5);}
  else BAD(a->damageWorldEpoch=4);
  a->damageWorldEpoch=0;a->damageAttacker.serial=0;a->damageAttacker.owner=(GscEntityRef){5,173,9};
  assert(ActorClockLease(&ref,&k)&&G_Cod1BspLinkedOwner(&l)&&!ActorGoalLease(&ref,&k));
  assert(ActorRetainedFieldOwner(&ref,"weapon",&k));
  a->damageAttacker.owner.generation=0;assert(!ActorClockLease(&ref,&k));*a=b;
  if(!j){BAD(a->critical.commands[0].state=7);BAD(a->critical.commands[0].operation=2);BAD(a->critical.command_count=0);}
  else BAD(a->critical.command_count=1);
  a->spatial.linked=0;assert(!G_Cod1BspLinkedOwner(&l)&&!ActorRetainedFieldOwner(&ref,"lookforward",&k));*a=b;
  a->dobj.busy=1;assert(!ActorClockLease(&ref,&k)&&!ActorFloatReceiver(&ref,R243_ACTOR_FLOAT_ENEMY,&k)&&
                   !ActorFloatReceiver(&ref,COD1_ACTOR_MOTION_ANGLE,&k));*a=b;
  k=l;++k.serial;assert(!G_Cod1BspLinkedOwner(&k));
  k=l;++k.entity.generation;assert(!ActorRetainedFieldOwner(&k.entity,"lookright",&l));assert(!ActorScriptFlagWrite(&k.entity,"dropweapon",&setDrop));assert(!G_Cod1BspLinkedOwner(&k)&&!ActorClockLease(&k.entity,&l));
  assert(!ActorFloatReceiver(&k.entity,COD1_ACTOR_MOTION_ANGLE,&l));
 }
 puts("PASS head-only sight after EXIT 9, pending SET 6 and action 400, both frames, detach and changed owner");
 puts("PASS 4 direct flags on live and dying actors, queued and selected state 6, 12 excluded fields and rejected stale writes");
 printf("PASS four team names, state 6 clock and BSP lifetime, outgoing run and selected death headings, WORLD and player, %d invalid states, stale leases and goal refusal\n",cases);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    registry = (HOST / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    goal = (HOST / "g_cod1_actor_goal.inc").read_text(encoding="utf-8")
    lifetime = registry[registry.index("static int ActorDeathLifetime("):registry.index("int G_Cod1ActorLinkedAndAlive(")]
    lease = goal[goal.index("static int ActorClockLease("):]
    lease = lease[:lease.index("\n}", lease.index("static int ActorGoalLease(")) + 2]
    fields = (HOST / "g_cod1_actor_script_fields.inc").read_text(encoding="utf-8")
    setters = fields[fields.index("static int ActorPoseWriteSelected("):
                     fields.index("const GscEntityFieldHost *G_Cod1ActorPoseFieldHost(void) {")]
    team = fields[fields.index("static const char *ActorScriptTeamName("):]
    team = team[:team.index("\n}") + 2]
    cells = fields[fields.index("static void *ActorScriptFlagCell("):]
    cells = cells[:cells.index("\n}", cells.index("static uint8_t *ActorScriptByteCell(")) + 2]
    fields = fields[fields.index("static int ActorRetainedFieldOwner("):]
    fields = fields[:fields.index("\n}", fields.index("static int ActorScriptFlagWrite(")) + 2]
    code = FIXTURE.replace("@FIELDS@", cells + "\n" + fields + "\n" + team).replace("@REGISTRY@", lifetime).replace("@LEASES@", lease)
    follow = (ROOT / "src/game/bg_cod1_path_follow.h").read_text(encoding="utf-8")
    code = code.replace("@PATH_WORDS@", follow[follow.index("static int C1PFShort("):
                                              follow.index("static void C1PFSetShort(")] +
                        follow[follow.index("static int C1PFData("):follow.index("/* Native62040")])
    query = (HOST / "g_cod1_actor_float.inc").read_text(encoding="utf-8")
    selection = (HOST / "g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    profile = (HOST.parent / "cod1_gsc/actor-float-profile.h").read_text(encoding="utf-8")
    methods = profile[profile.index("#define R243_ACTOR_FLOAT_PATH"):profile.index("/* Distances")]
    sources = selection[selection.index("static int ActorMapUnroutedDeath("):
                        selection.index("static int ActorMapSuppressedDeath(")]
    lease = query[query.index("static int ActorFloatLease("):query.index("static int ActorFloatNearer(")]
    angle = query[query.index("static int ActorFloatRouteAngle("):]
    angle = angle[:angle.index("\n}") + 2]
    placed = (HOST / "g_cod1_actor_placed_init.inc").read_text(encoding="utf-8")
    pending = placed[placed.index("static int ActorMapPendingCommand(const cod1ActorRecord_t*a,"):]
    pending = pending[:pending.index("\n}") + 2]
    ready = (ROOT / "src/game/gsc_host/g_cod1_actor_map_ready.inc").read_text(encoding="utf-8")
    start = ready.index("static int ActorMapCustomDeathPose(")
    end = ready.index("static int ActorMapDeathReady(", start)
    code = code.replace("@DEATH_READY@", ready[start:ready.index("\n}", end)+2])
    p = ready.index("static int ActorMapPendingCoverRead(")
    death = ready[ready.index("static int ActorMapDeathClockLease("):ready.index("extern int G_Cod1GscMapPoseStore(")]
    controller = selection[selection.index("static int ActorLocomotionSourceCurrent("):
                           selection.index("static int ActorOrdinarySourceCurrent(")]
    code = code.replace("@POSE@", controller + death + ready[p:ready.index("\n}", ready.index("static int ActorMapResumedPoseWrite(", p))+2] + "\n" + setters)
    tags = ready[ready.index("static int ActorMapPendingTagLease("):]
    tags = tags[:tags.index("\n}") + 2]
    sight = (ROOT / "src/game/gsc_host/g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    d = ready.index("static int ActorMapDeathBlendLease(")
    e = ready.index("static int ActorMapDeathSelfLease(")
    a = ready.index("static int ActorMapDeathSightLease(")
    b = sight.index("static int ActorSightDeathTagLease(")
    code = code.replace("@FLOAT@", "\n".join([methods, sources, pending, tags, lease, angle,
                          ready[ready.index("static int ActorMapFallingLease("):ready.index("\n}",a)+2],
                          ready[d:ready.index("\n}",d)+2], ready[e:ready.index("\n}",e)+2],
                          sight[b:sight.index("\n}",b)+2]]))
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
