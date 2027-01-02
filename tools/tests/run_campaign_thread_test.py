"""Run the real movement MAIN and VM thread lineage checks against distinct task births."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = ROOT / "tools/source-revisions/campaign/src/game/cod1_gsc"

POP = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "g_cod1_actor_state_consumer_core.h"
#include "g_cod1_actor_scripted_queue_core.h"
#include "bg_cod1_path_follow.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
enum {FRESH_LINK_UNATTACHED=0,FRESH_LINK_ATTACHED=1,FRESH_AUX_EMPTY=0,FRESH_AUX_OWNED=1,FRESH_PREFIX_UNUSED=0,FRESH_PREFIX_QUEUE_COMMITTED=1};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {uint64_t program,runtime;int module,function;} GscActorCallable;
typedef struct {
 int entered,invalid,currentSource,force250,resumed4,nativeClass268,base_entered_ms,criticalEnteredMs;
 int timer28,requestedClass269;unsigned requestedCategory260,lastCategory258;
 uint64_t selectionSerial,lastSelectionFrame,actorSerial,runtime,revision,initTask;
} cod1ActorScriptedController_t;
typedef struct {
 uint64_t serial,pathGraphReceipt,positionAssignment,initialGoalAssignment,goalGraphReceipt;
 int alive,pathPlanning,stationaryGoal,dynamicTargetApplied,placedTargetApplied,rawGoalCell078f;
 struct {uint64_t operation,serial;} spawnCompletion;
 GscEntityRef owner;
 GscActorCallable custom244;
 char customLabel248[9];
 struct {uint64_t selection,frame,aux;GscEntityRef parent;GscActorCallable function;
         uint64_t gunTree,arrivalTree,arrivalGoal,leftFrame,stoppedGoal;GscEntityRef gun;int gunSource;}customReturn;
 struct {unsigned lifeWords[32],pathWords[246],cell0774;
  struct {unsigned cell0120,cell0134,cell025c;}allocation;
 }defaults;
 unsigned nativeMode264;
 struct {struct {float history[3];} orientation;struct {unsigned nativeEntityFlags;} entity;} nativeData;
 struct {int currentTop,currentStack[COD1_CRITICAL_STACK_CAPACITY],mounted,claimedNode40;
         int initialized,pendingOwnerNotify,pendingStateNotify,pendingStand;
         uint64_t serial;GscEntityRef requestedGun,occupiedGun;}turretMount;
 struct {int active,coverRoot;uint64_t receipt;GscEntityRef enemy;}combat;
 struct {int busy,model;}motion;
 struct {int assigned,changed;uint64_t assignment;}goal;
 struct {int kind,source,category;uint64_t goal,replacement,frame,releasedTree,releasedSelection,releasedSerial,directInit,directTree;
         uint64_t releasedFrame,releasedSlot,releasedLeaf,releasedAux,releasedQueueFrame,nodeStop,nodeResumes;
         int singleWait,timeout;GscEntityRef releasedParent;
          struct {uint64_t serial;}contact;struct {uint64_t selection,frame,tree,registration,leftFrame;unsigned lower,heldNode;}push;}mapPath;
 struct {uint64_t serial;}mapTraverse;
 struct {int source;GscEntityRef gun;uint64_t program;}mapTurret;
 struct {uint64_t actorSerial,revision;int prefix,record,link;}scriptedAux;
 cod1ActorCriticalState_t critical;
 cod1ActorScriptedController_t scriptedController;
} cod1ActorRecord_t;
typedef struct {
 int locomotion_source;
 uint64_t frame_generation,runtime_identity;
 GscActorCallable custom;
} GscActorControllerRequest;
typedef struct {
 uint64_t treeOwnerIdentity;struct {GscActorControllerRequest step;}q;
 struct {struct {uint64_t program;}bank;}map;
} C1ControllerOperation;
static struct {uint64_t program,epoch;}cod1GenericMapOwner;
static struct {GscEntityRef parent;}cod1EntityLinks[2];
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static struct {struct {float currentOrigin[3];}r;}g_entities[2];
static int ActorControllerMobileBase(const cod1ActorRecord_t*a){return !a->turretMount.mounted;}
static int yieldPair;
static struct { int time; } level={1600};
static int ActorMapYieldState(const cod1ActorRecord_t*a){return yieldPair;}
static int ActorCoverBinding(const cod1ActorRecord_t*a){return a->turretMount.claimedNode40&&a->combat.coverRoot;}
static int EntityLinkScripted(const cod1ActorRecord_t*a){
 if(a->scriptedAux.link==FRESH_LINK_UNATTACHED)return !cod1EntityLinks[1].parent.epoch;
 return a->owner.slot==1&&a->scriptedAux.link==FRESH_LINK_ATTACHED&&
        a->scriptedAux.actorSerial==a->serial&&cod1EntityLinks[1].parent.epoch;
}
static int resumes;
static int ActorLocomotionState(void*ctx,int phase,int state,int related,int*out){
 assert(ctx&&phase==COD1_ACTOR_STATE_RESUME&&state==4&&related==10&&out);
 ++resumes;*out=0;return 1;
}
/* imported POP */
int main(void){
 cod1ActorRecord_t a={0},before;
 cod1ActorScriptedController_t*m=&a.scriptedController;
 C1ControllerOperation op={0};
 GscActorControllerRequest*q=&op.q.step;
 a.owner.epoch=7;a.owner.slot=1;a.owner.generation=3;
 cod1EntityLinks[1].parent=a.owner;cod1EntityLinks[1].parent.slot=0;
 a.alive=m->entered=1;a.serial=a.scriptedAux.actorSerial=m->actorSerial=123;
 a.scriptedAux.revision=9;a.scriptedAux.link=FRESH_LINK_ATTACHED;
 a.custom244.runtime=m->runtime=q->runtime_identity=70;
 a.custom244.program=op.map.bank.program=cod1GenericMapOwner.program=42;
 a.custom244.module=8;a.custom244.function=12;q->custom=a.custom244;
 memcpy(a.customLabel248,"<custom>",sizeof(a.customLabel248));
 m->revision=20;m->selectionSerial=4;m->base_entered_ms=50;
 m->currentSource=a.mapPath.source=GSC_MAP_CUSTOM;
 m->lastSelectionFrame=a.mapPath.frame=q->frame_generation=32;
 m->nativeClass268=a.mapPath.kind=1;
 a.goal.assignment=a.mapPath.goal=1;
 a.mapPath.releasedSerial=11;a.mapPath.releasedTree=op.treeOwnerIdentity=9;
 a.mapPath.releasedSelection=2;
 a.turretMount.currentTop=a.critical.top=1;
 a.turretMount.currentStack[0]=a.critical.stack[0]=4;
 a.turretMount.currentStack[1]=a.critical.stack[1]=10;
 {
  cod1ActorRecord_t ride=a;
  ride.goal.assigned=1;ride.initialGoalAssignment=ride.goal.assignment;
  ride.goalGraphReceipt=9;ride.spawnCompletion.operation=5;
  ride.spawnCompletion.serial=ride.serial;ride.dynamicTargetApplied=1;
  assert(ActorCustomCurrent(&ride));
#define BAD_NODE(v) do{++(v);assert(!ActorCustomCurrent(&ride));--(v);}while(0)
  BAD_NODE(ride.initialGoalAssignment);BAD_NODE(ride.positionAssignment);
  BAD_NODE(ride.spawnCompletion.serial);BAD_NODE(ride.dynamicTargetApplied);
  BAD_NODE(ride.placedTargetApplied);BAD_NODE(ride.goal.assigned);
  BAD_NODE(ride.turretMount.claimedNode40);BAD_NODE(ride.combat.coverRoot);
  BAD_NODE(ride.mapPath.push.heldNode);BAD_NODE(ride.scriptedAux.link);
#undef BAD_NODE
  ride.goalGraphReceipt=0;assert(!ActorCustomCurrent(&ride));
  ride.goalGraphReceipt=9;ride.initialGoalAssignment=0;
  ride.goal.assignment=ride.mapPath.replacement=2;ride.goal.changed=1;
  assert(!ActorCustomCurrent(&ride)&&ActorCustomSelectionOwner(&ride,1));
#define BAD_SUPERSEDED(v) do{++(v);assert(!ActorCustomSelectionOwner(&ride,1));--(v);}while(0)
  BAD_SUPERSEDED(ride.mapPath.replacement);BAD_SUPERSEDED(ride.initialGoalAssignment);
  BAD_SUPERSEDED(ride.positionAssignment);BAD_SUPERSEDED(ride.combat.receipt);
  BAD_SUPERSEDED(ride.spawnCompletion.serial);BAD_SUPERSEDED(ride.mapPath.contact.serial);
  BAD_SUPERSEDED(ride.turretMount.claimedNode40);BAD_SUPERSEDED(ride.scriptedAux.link);
#undef BAD_SUPERSEDED
  ride.goal.changed=0;assert(!ActorCustomSelectionOwner(&ride,1));ride.goal.changed=1;
  ride.mapPath.goal=2;assert(ActorCustomCurrent(&ride));
  ride.mapPath.replacement=0;assert(!ActorCustomCurrent(&ride));
 }
 assert(ActorCustomCurrent(&a)&&!ActorCustomLinked(&a));
 /* SET 10 can replace an on-foot scripted loop on a later node.
  * Validate its original PUSH before EXIT9 and the released leaf
  * after SELECT clears the old push. Never fabricate a ground PUSH. */
 {
  const GscEntityRef parent=cod1EntityLinks[1].parent;
  cod1ActorRecord_t x=a,b;
  cod1ActorScriptedController_t*c=&x.scriptedController;
  cod1EntityLinks[1].parent=(GscEntityRef){0};
  x.scriptedAux.link=FRESH_LINK_UNATTACHED;x.scriptedAux.record=FRESH_AUX_OWNED;
  x.goalGraphReceipt=8;x.goal.assigned=x.goal.changed=x.dynamicTargetApplied=1;
  x.goal.assignment=3;x.spawnCompletion.operation=17;x.spawnCompletion.serial=x.serial;
  c->timer28=500;c->currentSource=4;c->lastSelectionFrame=4390;c->selectionSerial=15;
  x.turretMount.currentStack[1]=9;x.critical.command_count=1;
  x.critical.commands[0].operation=1;x.critical.commands[0].state=10;
  memset(&x.mapPath,0,sizeof(x.mapPath));
  x.mapPath.push.frame=4390;x.mapPath.push.tree=9;
  x.mapPath.push.selection=14;x.mapPath.push.registration=274;
  assert(ActorCustomBody(&x)&&!ActorCustomGroundPush(&x)&&!ActorCustomCurrent(&x));
#define BAD_LOOP(v) do{b=x;v;assert(!ActorCustomBody(&b));}while(0)
  BAD_LOOP(b.critical.commands[0].operation=2);BAD_LOOP(b.critical.commands[0].state=9);
  BAD_LOOP(b.mapPath.push.selection++);BAD_LOOP(b.mapPath.push.frame--);
  BAD_LOOP(b.mapPath.push.tree=0);BAD_LOOP(b.mapPath.push.registration=0);
  BAD_LOOP(b.goal.assigned=0);BAD_LOOP(b.goal.assignment=1);BAD_LOOP(b.positionAssignment=3);
  BAD_LOOP(b.spawnCompletion.serial++);BAD_LOOP(b.scriptedAux.record=FRESH_AUX_EMPTY);
  BAD_LOOP(b.turretMount.claimedNode40=1);BAD_LOOP(b.mapPath.contact.serial=9);
  BAD_LOOP(b.combat.active=1);BAD_LOOP(b.pathGraphReceipt=8);BAD_LOOP(b.mapPath.directTree=9);
  x.mapPath.frame=4432;x.mapPath.source=GSC_MAP_CUSTOM;x.mapPath.kind=1;x.mapPath.goal=3;
  assert(ActorCustomBody(&x));
  x.mapPath.releasedFrame=4390;x.mapPath.releasedTree=9;x.mapPath.releasedSelection=15;
  x.mapPath.releasedSlot=11;x.mapPath.releasedLeaf=1102;x.mapPath.releasedSerial=276;
  x.scriptedAux.record=FRESH_AUX_EMPTY;x.turretMount.currentStack[1]=10;
  x.critical.command_count=0;c->force250=1;
  assert(ActorCustomBody(&x));
  BAD_LOOP(b.mapPath.releasedTree++);BAD_LOOP(b.mapPath.releasedSerial=274);
  BAD_LOOP(b.mapPath.releasedSelection--);BAD_LOOP(b.mapPath.releasedFrame++);
  x.mapPath.nodeResumes=2;assert(ActorCustomNodeSelected(&x)&&!x.mapPath.nodeResumes);
  c->force250=0;c->currentSource=GSC_MAP_CUSTOM;c->lastSelectionFrame=4432;
  ++c->selectionSerial;memset(&x.mapPath.push,0,sizeof(x.mapPath.push));
  assert(ActorCustomCurrent(&x)&&ActorCustomStoppedNode(&x));
  x.defaults.allocation.cell0120=2;x.defaults.allocation.cell0134=1;
  assert(ActorCustomGroundFacing(&x));
  b=x;b.defaults.allocation.cell0134=0;assert(!ActorCustomGroundFacing(&b));
  b=x;b.defaults.allocation.cell0134=3;assert(!ActorCustomGroundFacing(&b));
  b=x;b.mapPath.releasedSelection--;assert(!ActorCustomGroundFacing(&b));
  b=x;b.mapPath.releasedLeaf=0;assert(!ActorCustomGroundFacing(&b));
  b=x;b.mapPath.push.registration=274;assert(!ActorCustomGroundFacing(&b));
  b=x;b.goal.assignment++;assert(!ActorCustomGroundFacing(&b));
  BAD_LOOP(b.mapPath.releasedSelection--);BAD_LOOP(b.mapPath.releasedSlot=0);
  BAD_LOOP(b.mapPath.releasedFrame=4432);BAD_LOOP(b.mapPath.push.selection=14);
  BAD_LOOP(b.mapPath.goal--);BAD_LOOP(b.goal.assignment++);
  BAD_LOOP(b.mapPath.releasedLeaf=0);BAD_LOOP(b.mapPath.releasedTree=0);
  BAD_LOOP(b.scriptedController.timer28=215);
  /* RESUME10 starts the same MAIN again, without a second EXIT9. */
  b=x;b.scriptedController.selectionSerial++;assert(!ActorCustomNodeSelected(&b));
  b=x;b.mapPath.releasedSelection--;assert(!ActorCustomNodeSelected(&b));
  b=x;b.mapPath.releasedSlot=0;assert(!ActorCustomNodeSelected(&b));
  for(int n=1;n<=2;n++){
   assert(ActorCustomNodeSelected(&x));++c->selectionSerial;
   assert(x.mapPath.nodeResumes==n&&x.mapPath.releasedSelection==15);
   assert(ActorCustomCurrent(&x)&&ActorCustomGroundFacing(&x));
   BAD_LOOP(--b.mapPath.nodeResumes);BAD_LOOP(++b.mapPath.releasedSelection);
   BAD_LOOP(b.scriptedController.selectionSerial--);BAD_LOOP(b.mapPath.goal--);
  }
#undef BAD_LOOP
  x.mapPath.frame=c->lastSelectionFrame=4433;
  assert(ActorCustomCurrent(&x));
  assert(ActorCustomPop(&x,222550)&&ActorCustomReturned(&x,4433));--resumes;
  b=x;b.mapPath.releasedSelection--;assert(!ActorCustomReturned(&b,4433));
  cod1EntityLinks[1].parent=parent;
  puts("PASS unlinked SET 9 to 10 on a later node, retained leaf, release and resume");
 }
 /* A move to a later node can finish with STOP in critical state 8.
  * The outgoing selection is newer than the last scripted clip. */
 {
  cod1ActorRecord_t x=a,b;
  cod1ActorScriptedController_t*c=&x.scriptedController;
  cod1ActorActualState_t actual;
  cod1ActorStateCallbacks_t cb={&x,ActorCustomGroundTransition};
  const GscEntityRef parent=cod1EntityLinks[1].parent;
  cod1EntityLinks[1].parent=(GscEntityRef){0};
  x.scriptedAux.link=FRESH_LINK_UNATTACHED;
  x.turretMount.currentStack[1]=COD1_CRITICAL_STATE;
  x.critical.command_count=1;x.critical.commands[0].operation=1;x.critical.commands[0].state=10;
  x.goalGraphReceipt=8;x.goal.assigned=x.rawGoalCell078f=x.dynamicTargetApplied=1;
  x.goal.assignment=x.mapPath.goal=6;x.spawnCompletion.operation=17;x.spawnCompletion.serial=x.serial;
  c->timer28=500;c->currentSource=1;c->lastSelectionFrame=31;c->selectionSerial=40;
  c->criticalEnteredMs=1400;
  x.defaults.allocation.cell0120=4;x.defaults.allocation.cell025c=7;
  x.mapPath.releasedFrame=21;x.mapPath.releasedSlot=12;x.mapPath.releasedLeaf=7;
  assert(ActorCustomGroundPush(&x)&&ActorCustomStoppedNode(&x)&&!ActorCustomLoopNode(&x));
  x.mapPath.push.frame=32;x.mapPath.push.selection=c->selectionSerial;
  x.mapPath.push.tree=x.mapPath.releasedTree;x.mapPath.push.registration=15;
  assert(ActorCustomGroundOwner(&x)&&!ActorCustomCurrent(&x));
#define STALE_STOP(v) do{b=x;v;assert(!ActorCustomGroundOwner(&b));}while(0)
  STALE_STOP(b.mapPath.releasedSelection=40);STALE_STOP(b.mapPath.releasedFrame=31);
  STALE_STOP(b.mapPath.releasedTree++);STALE_STOP(b.mapPath.releasedSlot=0);
  STALE_STOP(b.mapPath.push.selection--);STALE_STOP(b.mapPath.push.registration=10);
  STALE_STOP(b.mapPath.goal--);STALE_STOP(b.mapPath.push.lower++);
  STALE_STOP(b.initialGoalAssignment++);STALE_STOP(b.positionAssignment++);
  STALE_STOP(b.mapPath.contact.serial++);STALE_STOP(b.mapPath.timeout++);
  STALE_STOP(b.mapPath.replacement++);STALE_STOP(b.mapPath.singleWait=1);
  STALE_STOP(b.pathGraphReceipt=8);STALE_STOP(b.rawGoalCell078f=0);
  STALE_STOP(b.critical.commands[0].operation=2);STALE_STOP(b.critical.commands[0].state=9);
  STALE_STOP(b.spawnCompletion.serial++);STALE_STOP(b.scriptedController.timer28=215);
  ActorControllerActualRead(&x,&actual);
  assert(Cod1ActorStateConsume(&actual,&x.critical,1500,&cb)&&actual.top==1&&actual.stack[1]==10);
  ActorControllerActualCommit(&x,&actual);
  assert(ActorCustomGroundOwner(&x)&&ActorCustomNodeSelected(&x));
  c->force250=0;c->currentSource=GSC_MAP_CUSTOM;c->lastSelectionFrame=32;++c->selectionSerial;
  assert(ActorCustomCurrent(&x)&&x.mapPath.nodeStop==40&&!x.mapPath.nodeResumes);
  STALE_STOP(b.mapPath.nodeStop--);STALE_STOP(b.mapPath.nodeStop=0);
  STALE_STOP(b.mapPath.push.selection--);STALE_STOP(b.mapPath.nodeResumes++);
  STALE_STOP(b.mapPath.releasedSelection=40);STALE_STOP(b.mapPath.push.tree++);
  STALE_STOP(memset(&b.mapPath.push,0,sizeof(b.mapPath.push)));
  assert(ActorCustomNodeSelected(&x));++c->selectionSerial;
  assert(ActorCustomCurrent(&x)&&x.mapPath.nodeResumes==1);
  assert(ActorCustomPop(&x,1550)&&ActorCustomReturned(&x,32));--resumes;
  b=x;b.mapPath.nodeStop++;assert(!ActorCustomReturned(&b,32));
  b=x;b.mapPath.nodeResumes=0;assert(!ActorCustomReturned(&b,32));
  assert(x.customReturn.stoppedGoal==x.goal.assignment);
  /* A turn can leave the actor a few units outside the node radius.
   * Planning the return route shares the POP visit, not the next one. */
  for(int source=2;source<=3;source++){
   cod1ActorRecord_t r=x;
   cod1ActorScriptedController_t*m=&r.scriptedController;
   unsigned char*f=(unsigned char*)r.defaults.pathWords;
   r.pathGraphReceipt=r.goalGraphReceipt;r.rawGoalCell078f=0;
   C1PFSetShort(f,0x380,2);C1PFSetShort(f,0x382,2);
   C1PFSetFloat(f,0,2);C1PFSetFloat(f,16,1);C1PFSetFloat(f,20,6);
   C1PFSetFloat(f,0x3c4,1);C1PFSetFloat(f,0x3b0,3);
   r.mapPath.source=source;r.mapPath.kind=0;r.mapPath.category=1;
   q->locomotion_source=source;
   assert(!ActorCustomStoppedNode(&r)&&ActorCustomResumeNode(&r)&&ActorCustomResumeSelection(&op,&r));
   m->currentSource=source;m->nativeClass268=0;m->selectionSerial++;m->resumed4=0;
   r.nativeMode264=3;r.defaults.allocation.cell0134=0;
   ActorSelectCategory(&r,r.mapPath.category,0,0);
   assert(!ActorCustomArrivalMotion(&r));
   r.nativeMode264=0;ActorFinishCategory(&r);
   assert(ActorCustomArrivalMotion(&r)&&ActorCustomResumeOwner(&r));
#define STALE_LEG(field) do{b=r;++b.field;assert(!ActorCustomArrivalMotion(&b));}while(0)
   STALE_LEG(mapPath.nodeResumes);STALE_LEG(mapPath.nodeStop);STALE_LEG(customReturn.stoppedGoal);
   STALE_LEG(goal.assignment);STALE_LEG(mapPath.goal);STALE_LEG(pathGraphReceipt);
   STALE_LEG(turretMount.currentTop);STALE_LEG(mapPath.category);STALE_LEG(mapPath.contact.serial);
   STALE_LEG(mapPath.timeout);STALE_LEG(mapPath.singleWait);STALE_LEG(mapPath.replacement);
   STALE_LEG(scriptedController.selectionSerial);STALE_LEG(scriptedController.lastSelectionFrame);
   STALE_LEG(mapPath.frame);STALE_LEG(customReturn.frame);STALE_LEG(combat.active);
   STALE_LEG(spawnCompletion.serial);STALE_LEG(mapPath.push.selection);
   r.critical.top=1;r.critical.stack[1]=8;r.critical.command_count=1;
   r.critical.commands[0].operation=2;r.critical.commands[0].state=8;
   assert(ActorCustomArrivalMotion(&r)&&ActorCustomResumeNode(&r));
   STALE_LEG(critical.top);STALE_LEG(critical.stack[1]);STALE_LEG(critical.command_count);
   STALE_LEG(critical.commands[0].state);STALE_LEG(critical.commands[0].operation);
   STALE_LEG(scriptedController.resumed4);STALE_LEG(scriptedController.currentSource);
   STALE_LEG(scriptedController.selectionSerial);
   b=r;b.scriptedController.currentSource=GSC_MAP_CUSTOM;b.scriptedController.resumed4=1;
   b.scriptedController.selectionSerial--;assert(!ActorCustomResumeNode(&b));
   r.turretMount.currentTop=1;r.turretMount.currentStack[1]=8;r.critical.command_count=0;
   assert(ActorCustomArrivalMotion(&r));
   r.mapPath.frame++;assert(!ActorCustomArrivalMotion(&r));m->lastSelectionFrame++;
   assert(ActorCustomArrivalMotion(&r));
   STALE_LEG(turretMount.currentStack[1]);STALE_LEG(critical.stack[1]);STALE_LEG(turretMount.currentTop);
   STALE_LEG(critical.command_count);STALE_LEG(scriptedController.selectionSerial);
   STALE_LEG(scriptedController.lastSelectionFrame);STALE_LEG(mapPath.frame);
   STALE_LEG(customReturn.stoppedGoal);STALE_LEG(pathGraphReceipt);
   b=r;b.turretMount.currentTop=0;b.critical.top=0;assert(!ActorCustomArrivalMotion(&b));
   r.critical.command_count=1;r.critical.commands[0].operation=1;
   assert(ActorCustomArrivalMotion(&r));
   r.critical.top=0;r.critical.commands[0].operation=3;r.critical.commands[0].state=0;
   assert(ActorCustomArrivalMotion(&r));
   STALE_LEG(critical.commands[0].state);STALE_LEG(critical.commands[0].operation);
#undef STALE_LEG
   b=r;b.defaults.pathWords[0x380/4]=0;assert(!ActorCustomArrivalMotion(&b));
  }
  q->locomotion_source=0;
  cod1EntityLinks[1].parent=parent;
#undef STALE_STOP
  puts("PASS stopped later node, SET 8 to 10, retained tree, reselection and POP");
 }
 /* A rooted, unlinked custom MAIN has a different predecessor from
  * the passenger branch. Check both bases and a spawned Actor keeping
  * its initial node when STOP follows the release of a scripted clip. */
 for(int variant=0;variant<3;variant++){
  const int base=variant?4:1;
  const int stoppedNode=variant==2;
  cod1ActorRecord_t x=a;
  cod1ActorScriptedController_t*c=&x.scriptedController;
  const GscEntityRef parent=cod1EntityLinks[1].parent;
  cod1EntityLinks[1].parent=(GscEntityRef){0};
  x.scriptedAux.link=FRESH_LINK_UNATTACHED;
  x.goalGraphReceipt=8;x.combat.active=base==1;
  x.combat.receipt=base==1?8:0;
  x.turretMount.currentStack[0]=x.critical.stack[0]=base;
  x.turretMount.currentTop=0;x.turretMount.currentStack[1]=9;
  x.critical.command_count=1;x.critical.commands[0].operation=2;x.critical.commands[0].state=10;
  x.mapPath.releasedFrame=21;x.mapPath.releasedSlot=12;x.mapPath.releasedLeaf=7;
  x.mapPath.push.frame=32;x.mapPath.push.selection=c->selectionSerial=3;
  x.mapPath.push.tree=x.mapPath.releasedTree;x.mapPath.push.registration=15;
  x.turretMount.claimedNode40=x.combat.coverRoot=base==1;
  x.mapPath.push.heldNode=base==1?354:0;
  c->currentSource=base==1?GSC_MAP_COVER_FIRST:1;c->lastSelectionFrame=31;
  if(stoppedNode){
   x.goal.assigned=x.goal.changed=x.dynamicTargetApplied=1;
   x.initialGoalAssignment=x.goal.assignment;x.spawnCompletion.operation=17;
   x.spawnCompletion.serial=x.serial;c->timer28=500;
  }
  assert(ActorCustomGroundPush(&x)&&ActorCustomGroundOwner(&x)&&!ActorCustomCurrent(&x));
   for(unsigned face=0;face<6;++face)for(unsigned mode=0;mode<4;++mode){
    cod1ActorRecord_t b=x;
    b.defaults.allocation.cell0120=face;b.defaults.allocation.cell0134=mode;
    assert(ActorCustomGroundFacing(&b)==(face==1||((face==3||face==4)&&(mode==1||mode==3))));
    b.scriptedAux.link=FRESH_LINK_ATTACHED;assert(!ActorCustomGroundFacing(&b));
   }
  for(int prior=0;prior<=11;++prior){
   cod1ActorRecord_t a=x;
   cod1ActorActualState_t actual;
   cod1ActorStateCallbacks_t cb={&a,ActorCustomGroundTransition};
   cod1ActorCriticalState_t queue=a.critical;
   int out;
   a.turretMount.currentStack[1]=prior;
   a.defaults.cell0774=123;
   ActorControllerActualRead(&a,&actual);
   assert(!ActorCustomGroundTransition(&a,COD1_ACTOR_STATE_ENTER,10,prior+1,&out)&&
      !a.scriptedController.force250&&a.defaults.cell0774==123);
   assert(Cod1ActorStateConsume(&actual,&queue,1600,&cb));
   assert(actual.top==1&&actual.stack[0]==base&&actual.stack[1]==10&&!queue.command_count);
   assert(!a.defaults.cell0774&&a.scriptedController.force250&&actual.base_entered_ms==50);
  }
  ++x.critical.commands[0].operation;assert(!ActorCustomGroundOwner(&x));--x.critical.commands[0].operation;
  x.turretMount.currentTop=1;x.turretMount.currentStack[1]=10;x.critical.command_count=0;
  if(base==1)assert(!ActorCustomGroundOwner(&x));
  x.turretMount.claimedNode40=x.combat.coverRoot=0;
  if(base==1)assert(!ActorCustomGroundOwner(&x));
  x.mapPath.push.heldNode=0;
  assert(ActorCustomGroundOwner(&x)&&!ActorCustomCurrent(&x));
  c->currentSource=GSC_MAP_CUSTOM;c->lastSelectionFrame=32;c->selectionSerial++;
  assert(ActorCustomCurrent(&x)&&!ActorCustomLinked(&x));
  /* The selected MAIN can set a fixed angle on the spawn node
   * while keeping the suspended STOP orientation in the base. */
  x.defaults.allocation.cell0120=5;
  for(unsigned mode=0;mode<5;mode++){
   x.defaults.allocation.cell0134=mode;
   assert(ActorCustomGroundFacing(&x)==(stoppedNode&&mode==1));
  }
  x.defaults.allocation.cell0134=1;
  {
   cod1ActorRecord_t y=x;
   y.scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
   y.critical.command_count=1;y.critical.stack[1]=9;
   y.critical.commands[0].operation=1;y.critical.commands[0].state=9;
   assert(ActorCustomScriptOwner(&y,42)&&!ActorCustomGroundOwner(&y));
#define BAD_CHAIN(v) do{++(v);assert(!ActorCustomScriptOwner(&y,42));--(v);}while(0)
   BAD_CHAIN(y.mapPath.push.selection);BAD_CHAIN(y.mapPath.push.tree);BAD_CHAIN(y.mapPath.push.heldNode);
   BAD_CHAIN(y.mapPath.push.frame);BAD_CHAIN(y.scriptedAux.actorSerial);BAD_CHAIN(y.scriptedAux.record);
   BAD_CHAIN(y.combat.receipt);BAD_CHAIN(y.turretMount.claimedNode40);BAD_CHAIN(y.custom244.program);
   BAD_CHAIN(y.critical.stack[0]);BAD_CHAIN(y.critical.commands[0].operation);BAD_CHAIN(y.scriptedAux.prefix);
#undef BAD_CHAIN
   assert(ActorCustomScriptOwner(&y,42)&&!ActorCustomScriptOwner(&y,43));
  }
#define STALE_GROUND(v) do{++(v);assert(!ActorCustomCurrent(&x)&&!ActorCustomGroundFacing(&x));--(v);}while(0)
  STALE_GROUND(x.mapPath.push.selection);STALE_GROUND(x.mapPath.push.tree);
  STALE_GROUND(x.mapPath.push.heldNode);STALE_GROUND(x.mapPath.push.lower);
  STALE_GROUND(x.mapPath.push.frame);STALE_GROUND(x.mapPath.releasedSelection);
  STALE_GROUND(x.scriptedAux.actorSerial);STALE_GROUND(x.turretMount.claimedNode40);
  STALE_GROUND(x.combat.coverRoot);STALE_GROUND(x.combat.receipt);
  STALE_GROUND(x.critical.stack[0]);STALE_GROUND(x.custom244.program);
  STALE_GROUND(x.mapPath.contact.serial);STALE_GROUND(x.mapPath.directInit);
  if(stoppedNode){
   STALE_GROUND(x.spawnCompletion.serial);STALE_GROUND(x.dynamicTargetApplied);
   STALE_GROUND(x.placedTargetApplied);STALE_GROUND(x.initialGoalAssignment);
   STALE_GROUND(x.positionAssignment);STALE_GROUND(x.mapPath.replacement);
   STALE_GROUND(x.goal.assigned);STALE_GROUND(x.pathGraphReceipt);
   x.spawnCompletion.operation=0;
   assert(!ActorCustomCurrent(&x)&&!ActorCustomGroundFacing(&x));x.spawnCompletion.operation=17;
   assert(ActorCustomGroundFacing(&x));
   c->timer28=215;assert(!ActorCustomGroundFacing(&x));c->timer28=500;
   assert(ActorCustomGroundFacing(&x));
  }else STALE_GROUND(x.goal.assigned);
#undef STALE_GROUND
  {
   cod1ActorRecord_t exit=x;
   cod1ActorScriptedController_t*b=&exit.scriptedController;
   int count=resumes;
   q->locomotion_source=base==1?GSC_MAP_REACQUIRE:1;
   cod1EntityLinks[1].parent.slot=3;
   assert(!ActorCustomPop(&exit,1550)&&!memcmp(&exit,&x,sizeof(x))&&resumes==count);
   cod1EntityLinks[1].parent.slot=0;
   cod1EntityLinks[1].parent.generation=7;
   assert(!ActorCustomPop(&exit,1550)&&!memcmp(&exit,&x,sizeof(x))&&resumes==count);
   cod1EntityLinks[1].parent.generation=0;
   assert(ActorCustomPop(&exit,1550)&&resumes==count+(base==4));
   resumes=count;
   assert(!ActorCustomCurrent(&exit)&&!ActorCustomLinked(&exit)&&!ActorLinkedBaseCurrent(&exit));
   assert(ActorCustomReturned(&exit,32)&&ActorCustomResumeSelection(&op,&exit));
   assert(!ActorCustomReturned(&exit,33)&&!ActorCustomReturned(&exit,31));
#define STALE_POP(v) do{++(v);assert(!ActorCustomReturned(&exit,32));--(v);}while(0)
   STALE_POP(exit.customReturn.parent.epoch);STALE_POP(exit.customReturn.aux);
   STALE_POP(exit.scriptedAux.actorSerial);STALE_POP(exit.customReturn.function.module);
   STALE_POP(exit.combat.receipt);STALE_POP(exit.turretMount.claimedNode40);
   STALE_POP(exit.mapPath.push.frame);STALE_POP(exit.scriptedAux.revision);
   STALE_POP(exit.customReturn.frame);STALE_POP(exit.customReturn.selection);
   STALE_POP(exit.combat.coverRoot);
   if(stoppedNode){
    STALE_POP(exit.spawnCompletion.serial);STALE_POP(exit.initialGoalAssignment);
    STALE_POP(exit.positionAssignment);STALE_POP(exit.mapPath.replacement);
   }
   ++exit.mapPath.releasedTree;assert(!ActorCustomResumeSelection(&op,&exit));--exit.mapPath.releasedTree;
#undef STALE_POP
   exit.mapPath.kind=b->nativeClass268=0;
   exit.mapPath.source=q->locomotion_source;
   assert(!ActorCustomReturned(&exit,32)&&ActorCustomResumeSelection(&op,&exit));
   b->currentSource=exit.mapPath.source;b->selectionSerial++;b->resumed4=0;
   assert(ActorCustomResumeOwner(&exit)&&!ActorCustomLinked(&exit));
   b->lastSelectionFrame++;exit.mapPath.frame++;assert(!ActorCustomResumeOwner(&exit));
  }
  x.mapPath.push.registration=x.mapPath.releasedSerial-1;assert(!ActorCustomCurrent(&x));
  cod1EntityLinks[1].parent=parent;
 }
 /* A recruit can yield on a position route when the script queues
  * PUSH 10 or replaces critical state 8. Only ENTER retires the path. The earlier registration,
  * destination, lower index and bounded delay remain independently checked. */
 for(int critical=0;critical<=1;critical++)
 for(int initial=0;initial<=1;initial++)for(unsigned lower=0;lower<=1;++lower){
  cod1ActorRecord_t x=a,invalid;
  cod1ActorScriptedController_t*c=&x.scriptedController;
  cod1ActorActualState_t actual;
  cod1ActorStateCallbacks_t cb={&x,ActorCustomGroundTransition};
  cod1ActorCriticalState_t queue;
  const GscEntityRef parent=cod1EntityLinks[1].parent;
  int count=resumes;
  unsigned char*path=(unsigned char*)x.defaults.pathWords;
  cod1EntityLinks[1].parent=(GscEntityRef){0};
  x.scriptedAux.link=FRESH_LINK_UNATTACHED;
  x.turretMount.currentTop=0;x.turretMount.currentStack[1]=0;
  x.critical.command_count=1;x.critical.commands[0].operation=2;x.critical.commands[0].state=10;
  x.mapPath.releasedFrame=20;x.mapPath.releasedLeaf=91;x.mapPath.releasedSlot=21;
  x.mapPath.push.frame=32;x.mapPath.push.lower=lower;
  x.mapPath.push.selection=c->selectionSerial=4;
  x.mapPath.push.tree=x.mapPath.releasedTree;x.mapPath.push.registration=x.mapPath.releasedSerial;
  x.pathGraphReceipt=x.goalGraphReceipt=280;
  x.positionAssignment=x.goal.assignment=x.mapPath.goal=initial?1:3;x.goal.changed=1;
  if(initial){
   x.initialGoalAssignment=x.goal.assignment;
   x.mapPath.directInit=c->initTask=101;
   x.mapPath.directTree=x.mapPath.push.tree;
   x.mapPath.releasedSerial=x.mapPath.releasedTree=x.mapPath.releasedSelection=0;
   x.mapPath.releasedFrame=x.mapPath.releasedLeaf=x.mapPath.releasedSlot=0;
   x.mapPath.push.registration=0;
  }
  x.defaults.allocation.cell0120=2;x.defaults.allocation.cell025c=7;
  x.mapPath.timeout=2050;
  if(critical){
   x.turretMount.currentTop=1;x.turretMount.currentStack[1]=COD1_CRITICAL_STATE;
   x.critical.commands[0].operation=1;
   c->base_entered_ms=1050;c->criticalEnteredMs=1400;
  }
  c->currentSource=1;c->lastSelectionFrame=31;c->nativeClass268=0;c->timer28=500;
  C1PFSetShort(path,0x380,4);C1PFSetShort(path,0x382,4);C1PFSetShort(path,0x386,lower);
  C1PFSetFloat(path,2*28,2);C1PFSetFloat(path,2*28+16,1);C1PFSetFloat(path,2*28+20,6);
  C1PFSetFloat(path,0x3c4,1);C1PFSetFloat(path,0x3b0,3);
  assert(ActorCustomPositionPath(&x)&&ActorCustomGroundOwner(&x)&&!ActorCustomCurrent(&x));
#define DENY_YIELD(edit) do{invalid=x;edit;assert(!ActorCustomGroundOwner(&invalid));}while(0)
  DENY_YIELD(invalid.positionAssignment--);DENY_YIELD(invalid.goal.assigned=1);
  DENY_YIELD(invalid.initialGoalAssignment=3);DENY_YIELD(invalid.pathGraphReceipt++);
  DENY_YIELD(invalid.mapPath.push.tree++);DENY_YIELD(invalid.mapPath.push.lower++);
  DENY_YIELD(invalid.mapPath.push.frame++);
  if(initial){
   DENY_YIELD(invalid.mapPath.directTree++);DENY_YIELD(invalid.mapPath.directInit++);
   DENY_YIELD(invalid.mapPath.releasedFrame++);DENY_YIELD(invalid.mapPath.releasedSlot++);
   DENY_YIELD(invalid.mapPath.releasedSerial++);DENY_YIELD(invalid.mapPath.releasedAux++);
   DENY_YIELD(invalid.mapPath.releasedSelection++);DENY_YIELD(invalid.mapPath.releasedQueueFrame++);
   DENY_YIELD(invalid.mapPath.replacement++);DENY_YIELD(invalid.rawGoalCell078f=1);
   DENY_YIELD(invalid.initialGoalAssignment=0);
  }else{DENY_YIELD(invalid.mapPath.push.registration--);}
  DENY_YIELD(invalid.mapPath.goal++);DENY_YIELD(invalid.mapPath.contact.serial=1);
  DENY_YIELD(invalid.mapPath.timeout=0);DENY_YIELD(invalid.mapPath.push.leftFrame=10);
  DENY_YIELD(invalid.scriptedController.currentSource=2);DENY_YIELD(invalid.scriptedController.timer28=215);
  DENY_YIELD(invalid.defaults.allocation.cell0120=4);
  DENY_YIELD(invalid.defaults.pathWords[0x380/4]=0x00030004u);
  if(critical){
   DENY_YIELD(invalid.critical.commands[0].operation=2);
   DENY_YIELD(invalid.turretMount.currentStack[1]=7);
   DENY_YIELD(invalid.scriptedController.criticalEnteredMs=1049);
   DENY_YIELD(invalid.defaults.allocation.cell025c=1);
   DENY_YIELD(invalid.mapPath.replacement=3);
  }
#undef DENY_YIELD
  ActorControllerActualRead(&x,&actual);queue=x.critical;
  assert(Cod1ActorStateConsume(&actual,&queue,1600,&cb));
  ActorControllerActualCommit(&x,&actual);ActorStateQueueCommit(&x,&queue);
  assert(!x.pathGraphReceipt&&!C1PFWord(path,0x380)&&C1PFShort(path,0x386)==lower);
  assert(x.mapPath.timeout==2050&&x.positionAssignment==(initial?1:3)&&x.goal.assignment==x.positionAssignment&&c->force250);
  assert(ActorCustomGroundOwner(&x)&&ActorControllerUnrouted(&x)&&!ActorCustomCurrent(&x));
  x.defaults.allocation.cell0134=1;c->currentSource=GSC_MAP_CUSTOM;c->nativeClass268=1;
  c->lastSelectionFrame=32;c->selectionSerial++;c->force250=0;
  assert(ActorCustomCurrent(&x)&&ActorCustomGroundFacing(&x));
  yieldPair=2;
  assert(ActorCustomPositionWait(&x,1550)&&ActorCustomPositionWait(&x,2049));
  assert(!ActorCustomPositionWait(&x,1549)&&!ActorCustomPositionWait(&x,2050));
  invalid=x;invalid.mapPath.push.tree++;assert(!ActorCustomPositionWait(&invalid,1600));
  yieldPair=-1;assert(!ActorCustomPositionWait(&x,1600));
  yieldPair=0;assert(!ActorCustomPositionWait(&x,1600));
  x.mapPath.singleWait=1;assert(ActorCustomPositionWait(&x,1600));
  yieldPair=1;assert(!ActorCustomPositionWait(&x,1600));x.mapPath.singleWait=0;
  assert(ActorCustomPop(&x,1700)&&resumes==count+1&&ActorCustomReturned(&x,32));
  assert(!ActorCustomPositionWait(&x,1700)&&!x.mapPath.push.selection&&x.positionAssignment==(initial?1:3));
  assert(!x.goal.assigned&&!x.rawGoalCell078f&&x.mapPath.timeout==2050);
  if(initial){
   assert(x.customReturn.arrivalGoal==1&&x.customReturn.arrivalTree==x.mapPath.directTree);
   invalid=x;invalid.customReturn.arrivalTree++;assert(!ActorCustomResumeOwner(&invalid));
   invalid=x;invalid.positionAssignment=0;assert(!ActorCustomResumeOwner(&invalid));
   invalid=x;invalid.mapPath.releasedTree++;assert(!ActorCustomResumeOwner(&invalid));
  }
  /* The cancelled custom action yields to a new path on this
   * position. Only the first replacement frame inherits mode 3. */
  for(int source=1;source<=3;source++){
   cod1ActorRecord_t r=x;
   cod1ActorScriptedController_t*m=&r.scriptedController;
   unsigned char*f=(unsigned char*)r.defaults.pathWords;
   r.pathGraphReceipt=r.goalGraphReceipt;
   C1PFSetShort(f,0x380,4);C1PFSetShort(f,0x382,4);
   C1PFSetFloat(f,2*28,2);C1PFSetFloat(f,2*28+16,1);C1PFSetFloat(f,2*28+20,6);
   C1PFSetFloat(f,0x3c4,1);C1PFSetFloat(f,0x3b0,3);
   r.mapPath.source=m->currentSource=source;r.mapPath.kind=m->nativeClass268=0;
   r.mapPath.category=source==1?7:1;
   m->selectionSerial++;m->resumed4=0;
   r.nativeMode264=3;r.defaults.allocation.cell0134=0;
   ActorSelectCategory(&r,r.mapPath.category,0,0);
   assert(!ActorCustomArrivalMotion(&r));
   r.nativeMode264=0;ActorFinishCategory(&r);
   assert(ActorCustomArrivalMotion(&r));
#define INVALID_RESUME(field) do{invalid=r;++invalid.field;assert(!ActorCustomArrivalMotion(&invalid));}while(0)
   INVALID_RESUME(positionAssignment);INVALID_RESUME(mapPath.goal);
   INVALID_RESUME(customReturn.frame);INVALID_RESUME(scriptedController.selectionSerial);
   INVALID_RESUME(pathGraphReceipt);INVALID_RESUME(mapPath.contact.serial);
   INVALID_RESUME(mapPath.category);INVALID_RESUME(combat.receipt);INVALID_RESUME(combat.enemy.epoch);
   INVALID_RESUME(turretMount.claimedNode40);INVALID_RESUME(rawGoalCell078f);
#undef INVALID_RESUME
   invalid=r;invalid.defaults.pathWords[0x380/4]=0;assert(!ActorCustomArrivalMotion(&invalid));
   /* An actor still yielding after POP may have no path yet. A
    * cleared count pair cannot belong to WALK or RUN. */
   invalid.pathGraphReceipt=0;
   invalid.defaults.pathWords[0x384/4]=0;
   assert(ActorCustomArrivalMotion(&invalid)==(source==1));
   invalid.defaults.pathWords[0x380/4]=0x10000;assert(!ActorCustomArrivalMotion(&invalid));
   invalid=r;invalid.pathGraphReceipt=0;assert(!ActorCustomArrivalMotion(&invalid));
   ActorSelectCategory(&r,r.mapPath.category,0,0);ActorFinishCategory(&r);
   assert(r.defaults.allocation.cell025c==r.mapPath.category&&!ActorCustomArrivalMotion(&r));
  }
  --resumes;yieldPair=0;
  cod1EntityLinks[1].parent=parent;
 }
 /* The arrival callback can queue custom movement on a direct INIT
  * route. Preserve both the live tree and the retired path index. */
 for(int combat=0;combat<=1;combat++)for(int replace=0;replace<=1-combat;replace++)
 for(int index=0;index<2+combat;index++)for(int lower=0;lower<=1;lower++){
  const int sources[]={2,3,GSC_MAP_REACQUIRE};
  const int gait=sources[index],search=gait==GSC_MAP_REACQUIRE;
  cod1ActorRecord_t x=a,invalid;
  cod1ActorScriptedController_t*c=&x.scriptedController;
  cod1ActorActualState_t actual;
  cod1ActorStateCallbacks_t cb={&x,ActorCustomGroundTransition};
  cod1ActorCriticalState_t queue;
  const GscEntityRef parent=cod1EntityLinks[1].parent;
  int count=resumes;
  unsigned char*path=(unsigned char*)x.defaults.pathWords;
  cod1EntityLinks[1].parent=(GscEntityRef){0};
  x.scriptedAux.link=FRESH_LINK_UNATTACHED;
  x.turretMount.currentTop=0;x.turretMount.currentStack[1]=0;
  x.critical.command_count=1;x.critical.commands[0].operation=2;x.critical.commands[0].state=10;
  x.mapPath.releasedSerial=x.mapPath.releasedTree=x.mapPath.releasedSelection=0;
  x.mapPath.directInit=c->initTask=101;
  x.mapPath.directTree=x.mapPath.push.tree=op.treeOwnerIdentity;
  x.mapPath.push.frame=32;x.mapPath.push.lower=lower;
  x.mapPath.push.selection=c->selectionSerial=1;
  x.pathGraphReceipt=x.goalGraphReceipt=280;
  x.goal.assigned=x.rawGoalCell078f=1;x.initialGoalAssignment=x.goal.assignment;
  c->currentSource=gait;c->lastSelectionFrame=31;c->nativeClass268=0;
  c->timer28=search?210:combat?215:500;
  if(combat){
   x.turretMount.currentStack[0]=x.critical.stack[0]=2;
   x.combat.active=1;x.combat.receipt=x.goalGraphReceipt;
   x.combat.enemy=(GscEntityRef){x.owner.epoch,4,1};
   x.defaults.allocation.cell0120=4;
  }
  C1PFSetShort(path,0x380,4);C1PFSetShort(path,0x382,4);C1PFSetShort(path,0x386,lower);
  C1PFSetFloat(path,2*28,2);C1PFSetFloat(path,2*28+16,1);C1PFSetFloat(path,2*28+20,6);
  C1PFSetFloat(path,0x3c4,1);C1PFSetFloat(path,0x3b0,3);
  assert(C1PFData(path,g_entities[1].r.currentOrigin)&&!ActorControllerUnrouted(&x));
  if(search){
   assert(!ActorCustomGroundPush(&x)&&!ActorCustomGroundOwner(&x));
   C1PFSetShort(path,0x380,0);C1PFSetShort(path,0x382,0);
   assert(!ActorCustomGroundPush(&x)&&!ActorCustomGroundOwner(&x));
   x.pathGraphReceipt=0;
  }
  assert(ActorCustomGroundPush(&x)&&ActorCustomGroundOwner(&x)&&!ActorCustomCurrent(&x));
#define BAD_ARRIVE(edit) do{invalid=x;edit;assert(!ActorCustomGroundOwner(&invalid));}while(0)
  BAD_ARRIVE(invalid.rawGoalCell078f=0);BAD_ARRIVE(invalid.goal.assigned=0);
  BAD_ARRIVE(invalid.positionAssignment++);BAD_ARRIVE(invalid.initialGoalAssignment++);
  BAD_ARRIVE(invalid.pathGraphReceipt++);BAD_ARRIVE(invalid.goalGraphReceipt++);
  BAD_ARRIVE(invalid.mapPath.directTree++);BAD_ARRIVE(invalid.mapPath.directInit++);
  BAD_ARRIVE(invalid.mapPath.push.lower++);BAD_ARRIVE(invalid.mapPath.push.selection++);
  BAD_ARRIVE(invalid.mapPath.push.frame++);BAD_ARRIVE(invalid.mapPath.releasedTree++);
  BAD_ARRIVE(invalid.mapPath.releasedAux++);BAD_ARRIVE(invalid.mapPath.releasedQueueFrame++);
  BAD_ARRIVE(invalid.mapPath.timeout++);BAD_ARRIVE(invalid.mapPath.singleWait++);
  BAD_ARRIVE(invalid.mapPath.contact.serial++);BAD_ARRIVE(invalid.mapPath.replacement++);
  BAD_ARRIVE(invalid.turretMount.claimedNode40++);BAD_ARRIVE(invalid.combat.active=!combat);
  if(combat){
   BAD_ARRIVE(invalid.combat.receipt++);BAD_ARRIVE(invalid.combat.coverRoot=1);
   BAD_ARRIVE(invalid.combat.enemy.epoch++);BAD_ARRIVE(invalid.combat.enemy.generation=0);
   BAD_ARRIVE(invalid.combat.enemy.slot=invalid.owner.slot);
   BAD_ARRIVE(memset(&invalid.combat.enemy,0,sizeof(invalid.combat.enemy)));
   BAD_ARRIVE(invalid.scriptedController.timer28=500);BAD_ARRIVE(invalid.scriptedController.timer28=211);
   BAD_ARRIVE(invalid.defaults.allocation.cell0120=2);
  }
  BAD_ARRIVE(invalid.scriptedAux.link=FRESH_LINK_ATTACHED);
  BAD_ARRIVE(invalid.scriptedController.lastSelectionFrame--);
  BAD_ARRIVE(invalid.critical.commands[0].state=9);
  BAD_ARRIVE(invalid.scriptedController.currentSource=1);
  if(!combat){
   cod1ActorRecord_t arrived=x;
   arrived.pathGraphReceipt=0;arrived.defaults.pathWords[0x380/4]=0;
   arrived.defaults.allocation.cell025c=7;arrived.defaults.allocation.cell0120=5;
   arrived.scriptedController.currentSource=1;arrived.mapPath.timeout=750;
   C1PFSetShort(arrived.defaults.pathWords,0x38a,2047);
   assert(ActorCustomArrival(&arrived)&&ActorCustomArrivalEntry(&arrived)&&ActorCustomGroundOwner(&arrived));
#define STALE_ARRIVAL(change) do{invalid=arrived;change;assert(!ActorCustomArrival(&invalid));}while(0)
   STALE_ARRIVAL(invalid.mapPath.timeout=-1);STALE_ARRIVAL(invalid.mapPath.timeout=1600);
   STALE_ARRIVAL(invalid.mapPath.timeout=1601);STALE_ARRIVAL(invalid.mapPath.contact.serial=1);
   STALE_ARRIVAL(invalid.defaults.cell0774=1700);STALE_ARRIVAL(invalid.pathGraphReceipt=280);
   STALE_ARRIVAL(invalid.defaults.pathWords[0x380/4]=1);STALE_ARRIVAL(invalid.mapPath.singleWait=1);
   STALE_ARRIVAL(invalid.scriptedController.currentSource=2);STALE_ARRIVAL(invalid.mapPath.goal++);
   STALE_ARRIVAL(C1PFSetShort(invalid.defaults.pathWords,0x38a,184));
   yieldPair=1;assert(!ActorCustomArrival(&arrived));yieldPair=0;
   arrived.mapPath.replacement=arrived.goal.assignment=arrived.mapPath.goal=4;
   arrived.initialGoalAssignment=0;arrived.spawnCompletion.operation=57;
   arrived.spawnCompletion.serial=arrived.serial;arrived.dynamicTargetApplied=1;
   arrived.placedTargetApplied=0;
   assert(ActorCustomArrival(&arrived)&&ActorCustomArrivalEntry(&arrived)&&ActorCustomGroundOwner(&arrived));
   STALE_ARRIVAL(--invalid.mapPath.replacement);STALE_ARRIVAL(++invalid.spawnCompletion.serial);
   STALE_ARRIVAL(invalid.spawnCompletion.operation=0);STALE_ARRIVAL(invalid.dynamicTargetApplied=0);
   STALE_ARRIVAL(invalid.placedTargetApplied=1);STALE_ARRIVAL(invalid.initialGoalAssignment=4);
   STALE_ARRIVAL(invalid.mapPath.goal++);STALE_ARRIVAL(invalid.scriptedAux.link=FRESH_LINK_ATTACHED);
   STALE_ARRIVAL(invalid.pathGraphReceipt=280);STALE_ARRIVAL(invalid.combat.receipt=280);
   STALE_ARRIVAL(invalid.pathPlanning=1);STALE_ARRIVAL(invalid.turretMount.claimedNode40=1);
   C1PFSetShort(arrived.defaults.pathWords,0x38a,184);
   assert(ActorCustomArrival(&arrived)&&ActorCustomGroundOwner(&arrived));
   STALE_ARRIVAL(C1PFSetShort(invalid.defaults.pathWords,0x38a,0));
   STALE_ARRIVAL(C1PFSetShort(invalid.defaults.pathWords,0x38a,2046));
   STALE_ARRIVAL(C1PFSetShort(invalid.defaults.pathWords,0x38a,arrived.owner.slot));
   STALE_ARRIVAL(invalid.mapPath.contact.serial=1);STALE_ARRIVAL(invalid.mapPath.timeout=1700);
#undef STALE_ARRIVAL
  }
#undef BAD_ARRIVE
  x.customReturn.arrivalGoal=85;x.customReturn.arrivalTree=34;
  C1PFSetShort(path,0x382,3);
  ActorControllerActualRead(&x,&actual);queue=x.critical;
  assert(!Cod1ActorStateConsume(&actual,&queue,1600,&cb)&&x.pathGraphReceipt==(search?0:280));
  assert(!c->force250&&x.customReturn.arrivalGoal==85&&x.customReturn.arrivalTree==34);
  C1PFSetShort(path,0x382,search?0:4);
  ActorControllerActualRead(&x,&actual);queue=x.critical;
  assert(Cod1ActorStateConsume(&actual,&queue,1600,&cb));
  ActorControllerActualCommit(&x,&actual);ActorStateQueueCommit(&x,&queue);
  assert(!x.pathGraphReceipt&&!C1PFWord(path,0x380)&&C1PFShort(path,0x386)==lower);
  assert(!x.customReturn.arrivalTree&&!x.customReturn.arrivalGoal&&c->force250);
  assert(ActorCustomGroundOwner(&x)&&ActorControllerUnrouted(&x)&&!ActorCustomCurrent(&x));
  /* An explicit angle overrides the suspended travel orientation.
   * Only the committed custom selection can consume that override. */
  x.defaults.allocation.cell0120=2;x.defaults.allocation.cell0134=1;
  assert(!ActorCustomGroundFacing(&x));
  c->currentSource=GSC_MAP_CUSTOM;c->nativeClass268=1;c->lastSelectionFrame=32;
  c->selectionSerial++;c->force250=0;
  assert(ActorCustomCurrent(&x)&&!ActorCustomLinked(&x));
  if(combat){
   assert(!ActorCustomGroundFacing(&x));x.defaults.allocation.cell0120=4;
   assert(ActorCustomGroundFacing(&x));x.defaults.allocation.cell0120=2;
  }
  for(unsigned mode=0;mode<5;mode++){
   x.defaults.allocation.cell0134=mode;
   assert(ActorCustomGroundFacing(&x)==(!combat&&mode==1));
  }
  x.defaults.allocation.cell0134=1;
#define BAD_FACE(edit) do{invalid=x;edit;assert(!ActorCustomGroundFacing(&invalid));}while(0)
  BAD_FACE(invalid.mapPath.push.tree++);BAD_FACE(invalid.mapPath.push.frame++);
  BAD_FACE(invalid.mapPath.push.lower++);BAD_FACE(invalid.mapPath.directInit++);
  BAD_FACE(invalid.scriptedController.selectionSerial--);BAD_FACE(invalid.mapPath.goal++);
  BAD_FACE(invalid.scriptedAux.link=FRESH_LINK_ATTACHED);BAD_FACE(invalid.rawGoalCell078f=0);
  BAD_FACE(invalid.critical.stack[1]=9);BAD_FACE(invalid.mapPath.releasedSerial=1);
#undef BAD_FACE
  x.pathGraphReceipt=280;assert(!ActorCustomCurrent(&x)&&!ActorCustomGroundFacing(&x));x.pathGraphReceipt=0;
  if(combat){
   cod1ActorRecord_t cleared=x;
   /* Ranking can lose the target while an actual 2/10 has queued
    * its first critical 8. The next controller still owns the POP. */
   memset(&cleared.combat.enemy,0,sizeof(cleared.combat.enemy));
   cleared.defaults.allocation.cell0120=x.defaults.allocation.cell0120=4;
   cleared.critical.top=2;cleared.critical.stack[2]=COD1_CRITICAL_STATE;
   cleared.critical.command_count=1;cleared.critical.commands[0].operation=2;
   cleared.critical.commands[0].state=COD1_CRITICAL_STATE;
   assert(ActorCustomCurrent(&cleared)&&ActorCustomGroundFacing(&cleared));
   cleared.combat.enemy.slot=4;assert(!ActorCustomCurrent(&cleared));cleared.combat.enemy.slot=0;
   cleared.combat.enemy.generation=1;assert(!ActorCustomCurrent(&cleared));cleared.combat.enemy.generation=0;
   cleared.critical=x.critical;
   assert(ActorCustomPop(&cleared,1650)&&ActorCustomReturned(&cleared,32)&&resumes==count);
   q->locomotion_source=1;assert(ActorCustomResumeSelection(&op,&cleared));
  }
  assert(ActorCustomPop(&x,1650)&&resumes==count+!combat);resumes=count;
  assert(!x.mapPath.push.selection&&!x.mapPath.push.lower&&!x.mapPath.push.tree);
  if(!combat)assert(!ActorCustomGroundFacing(&x));
  assert(!x.customReturn.gunTree&&x.customReturn.arrivalTree==op.treeOwnerIdentity);
  assert(x.customReturn.arrivalGoal==x.goal.assignment&&ActorCustomReturned(&x,32));
  q->locomotion_source=1;
  assert(ActorCustomResumeSelection(&op,&x));
#define BAD_RETURN(edit) do{invalid=x;edit;assert(!ActorCustomResumeSelection(&op,&invalid));}while(0)
  BAD_RETURN(invalid.customReturn.arrivalTree=0);BAD_RETURN(invalid.customReturn.arrivalGoal=0);
  BAD_RETURN(invalid.customReturn.arrivalTree++);BAD_RETURN(invalid.customReturn.arrivalGoal++);
  BAD_RETURN(invalid.customReturn.gunTree++);BAD_RETURN(invalid.customReturn.gun.slot++);
  BAD_RETURN(invalid.mapPath.directInit++);BAD_RETURN(invalid.mapPath.directTree++);
  BAD_RETURN(invalid.mapPath.releasedSerial++);BAD_RETURN(invalid.mapPath.push.selection++);
  BAD_RETURN(invalid.scriptedAux.revision++);BAD_RETURN(invalid.mapPath.frame++);
  BAD_RETURN(invalid.goal.assignment++);BAD_RETURN(invalid.scriptedController.initTask++);
  if(combat){
   BAD_RETURN(invalid.combat.active=0);BAD_RETURN(invalid.combat.receipt++);
   BAD_RETURN(invalid.combat.enemy.epoch++);BAD_RETURN(invalid.combat.enemy.generation=0);
   BAD_RETURN(invalid.combat.coverRoot++);BAD_RETURN(invalid.turretMount.claimedNode40++);
  }
#undef BAD_RETURN
  ++op.treeOwnerIdentity;assert(!ActorCustomResumeSelection(&op,&x));--op.treeOwnerIdentity;
  x.mapPath.source=c->currentSource=1;x.mapPath.kind=c->nativeClass268=0;
  c->selectionSerial++;c->resumed4=0;
  assert(ActorCustomResumeOwner(&x)&&!ActorCustomLinked(&x));
  if(combat){
   assert(!ActorCustomArrivalMotion(&x));
   /* The lost opponent sends RESUME2 straight to STOP on base 4.
    * The old custom mode lasts only for this first stationary frame. */
   x.combat.active=0;x.combat.receipt=0;x.combat.enemy=(GscEntityRef){0};
   x.turretMount.currentStack[0]=x.critical.stack[0]=4;
   c->timer28=500;x.nativeMode264=3;x.mapPath.category=7;
   x.defaults.allocation.cell0120=5;x.defaults.allocation.cell0134=0;
   ActorSelectCategory(&x,7,0,0);
   assert(!ActorCustomArrivalMotion(&x));
   x.nativeMode264=0;ActorFinishCategory(&x);
   assert(ActorCustomArrivalMotion(&x));
#define BAD_STOP(edit) do{invalid=x;edit;assert(!ActorCustomArrivalMotion(&invalid));}while(0)
   BAD_STOP(invalid.customReturn.frame++);BAD_STOP(invalid.customReturn.arrivalGoal++);
   BAD_STOP(invalid.mapPath.directTree++);BAD_STOP(invalid.mapPath.category=1);
   BAD_STOP(invalid.mapPath.source++);BAD_STOP(invalid.scriptedController.currentSource++);
   BAD_STOP(invalid.pathGraphReceipt=invalid.goalGraphReceipt);
   BAD_STOP(invalid.defaults.pathWords[(0x6f4-0x374)/4]=1);
   BAD_STOP(invalid.defaults.pathWords[(0x6f4-0x374)/4]=0x10000);
   BAD_STOP(invalid.combat.active=1);BAD_STOP(invalid.critical.command_count++);
   BAD_STOP(invalid.critical.stack[0]=2);BAD_STOP(invalid.turretMount.currentStack[0]=2);
   BAD_STOP(invalid.nativeMode264=3);BAD_STOP(invalid.scriptedController.timer28=215);
#undef BAD_STOP
   ActorSelectCategory(&x,7,0,0);ActorFinishCategory(&x);
   assert(x.defaults.allocation.cell025c==7&&!ActorCustomArrivalMotion(&x));
   ++c->lastSelectionFrame;++x.mapPath.frame;assert(!ActorCustomResumeOwner(&x));
   cod1EntityLinks[1].parent=parent;
   continue;
  }
  /* The outgoing custom MAIN leaves +264 at mode 3. Selection reads
   * it before clearing it. The next ordinary visit uses category 1. */
  x.mapPath.source=c->currentSource=gait;
  x.mapPath.category=1;x.pathGraphReceipt=x.goalGraphReceipt;
  c->timer28=500;x.nativeMode264=3;
  x.defaults.allocation.cell0120=4;x.defaults.allocation.cell0134=0;
  ActorSelectCategory(&x,1,0,0);
  assert(!ActorCustomArrivalMotion(&x));
  x.nativeMode264=0;ActorFinishCategory(&x);
  assert(ActorCustomArrivalMotion(&x));
#define BAD_MODE(edit) do{invalid=x;edit;assert(!ActorCustomArrivalMotion(&invalid));}while(0)
  BAD_MODE(invalid.customReturn.arrivalTree++);BAD_MODE(invalid.customReturn.arrivalGoal++);
  BAD_MODE(invalid.customReturn.frame++);BAD_MODE(invalid.customReturn.selection++);
  BAD_MODE(invalid.customReturn.function.function++);BAD_MODE(invalid.scriptedAux.revision++);
  BAD_MODE(invalid.pathGraphReceipt++);BAD_MODE(invalid.mapPath.frame++);
  BAD_MODE(invalid.defaults.allocation.cell025c=1);BAD_MODE(invalid.scriptedController.lastCategory258=4);
  BAD_MODE(invalid.nativeMode264=3);BAD_MODE(invalid.scriptedController.requestedCategory260=3);
  BAD_MODE(invalid.scriptedController.timer28=400);BAD_MODE(invalid.mapPath.category=2);
  BAD_MODE(invalid.scriptedController.nativeClass268=1);BAD_MODE(invalid.mapPath.kind=1);
  BAD_MODE(invalid.scriptedController.force250=1);BAD_MODE(invalid.combat.active=1);
  BAD_MODE(invalid.turretMount.currentTop=1);BAD_MODE(invalid.critical.top=1);
  BAD_MODE(invalid.critical.command_count=1);BAD_MODE(invalid.critical.stack[0]=1);
  BAD_MODE(invalid.scriptedController.currentSource=1);
#undef BAD_MODE
  ActorSelectCategory(&x,1,0,0);ActorFinishCategory(&x);
  assert(x.defaults.allocation.cell025c==1&&!ActorCustomArrivalMotion(&x));
  ++c->lastSelectionFrame;++x.mapPath.frame;
  assert(!ActorCustomResumeOwner(&x));
  /* The first POP can resume RUN, which reaches STOP before the
   * same node orders another custom MAIN. No path is left to retire.
   * The previous POP must not certify this new entry or its return. */
  x.pathGraphReceipt=0;x.mapPath.category=7;
  x.mapPath.source=c->currentSource=1;x.defaults.allocation.cell0120=5;
  ++c->selectionSerial;c->lastSelectionFrame=x.mapPath.frame=50;
  ActorSelectCategory(&x,7,0,0);ActorFinishCategory(&x);
  x.critical.native_cell02a4=1;
  if(replace){
   /* Leaving the critical stop and requesting a custom action in
    * one visit reduces POP8 + PUSH10 to SET10 over a suspended 4. */
   c->base_entered_ms=1600;c->criticalEnteredMs=2500;
   x.defaults.allocation.cell0120=4;
   x.turretMount.currentTop=x.critical.top=1;
   x.turretMount.currentStack[1]=x.critical.stack[1]=COD1_CRITICAL_STATE;
   assert(Cod1ActorCriticalEnd(&x.critical,0)==COD1_CRITICAL_LEFT);
  }
  assert(!x.critical.top&&Cod1ActorCriticalAppend(&x.critical,2,10));
  x.critical.top=1;x.critical.stack[1]=10;
  assert(x.critical.command_count==1&&x.critical.commands[0].operation==(replace?1:2));
  assert(ActorCustomGroundPush(&x)&&!ActorCustomResumeOwner(&x));
  x.mapPath.push.frame=x.mapPath.frame=51;x.mapPath.push.selection=c->selectionSerial;
  x.mapPath.push.tree=x.mapPath.directTree;x.mapPath.push.lower=lower;
  x.mapPath.source=GSC_MAP_CUSTOM;x.mapPath.kind=1;x.mapPath.category=4;
  assert(ActorCustomGroundOwner(&x)&&!ActorCustomCurrent(&x));
#define BAD_REPEAT(edit) do{invalid=x;edit;assert(!ActorCustomGroundOwner(&invalid));}while(0)
  BAD_REPEAT(invalid.rawGoalCell078f=0);BAD_REPEAT(invalid.initialGoalAssignment++);
  BAD_REPEAT(invalid.mapPath.directTree++);BAD_REPEAT(invalid.mapPath.directInit++);
  BAD_REPEAT(invalid.mapPath.push.frame++);BAD_REPEAT(invalid.mapPath.push.selection++);
  BAD_REPEAT(invalid.mapPath.push.lower++);BAD_REPEAT(invalid.mapPath.push.tree++);
  BAD_REPEAT(invalid.scriptedController.timer28=215);BAD_REPEAT(invalid.scriptedController.currentSource=gait);
  BAD_REPEAT(invalid.defaults.allocation.cell025c=1);BAD_REPEAT(invalid.pathGraphReceipt=x.goalGraphReceipt);
  BAD_REPEAT(invalid.defaults.pathWords[(0x6f4-0x374)/4]=1);
  BAD_REPEAT(invalid.defaults.pathWords[(0x6f4-0x374)/4]=0x10000);
  BAD_REPEAT(invalid.mapPath.contact.serial++);BAD_REPEAT(invalid.mapPath.timeout++);
  BAD_REPEAT(invalid.critical.commands[0].operation=replace?2:1);BAD_REPEAT(invalid.critical.commands[0].state=9);
  if(replace){
   int out;
   BAD_REPEAT(invalid.turretMount.currentTop=2);
   BAD_REPEAT(invalid.turretMount.currentStack[1]=9);
   BAD_REPEAT(invalid.scriptedController.criticalEnteredMs=c->base_entered_ms-1);
   BAD_REPEAT(invalid.defaults.allocation.cell0120=5);
   BAD_REPEAT(invalid.critical.command_count=2);
   BAD_REPEAT(invalid.mapPath.replacement=x.goal.assignment);
   BAD_REPEAT(invalid.positionAssignment=x.goal.assignment);
   BAD_REPEAT(invalid.turretMount.claimedNode40=1);
   BAD_REPEAT(invalid.combat.active=1);
   assert(!ActorCustomGroundTransition(&x,COD1_ACTOR_STATE_SUSPEND,4,10,&out));
   assert(!ActorCustomGroundTransition(&x,COD1_ACTOR_STATE_EXIT,9,10,&out));
   assert(!ActorCustomGroundTransition(&x,COD1_ACTOR_STATE_EXIT,8,9,&out));
   assert(!ActorCustomGroundTransition(&x,COD1_ACTOR_STATE_ENTER,10,9,&out));
   assert(!c->force250&&x.customReturn.arrivalGoal);
  }
#undef BAD_REPEAT
  ActorControllerActualRead(&x,&actual);queue=x.critical;
  assert(Cod1ActorStateConsume(&actual,&queue,2550,&cb));
  ActorControllerActualCommit(&x,&actual);ActorStateQueueCommit(&x,&queue);
  assert(!x.customReturn.arrivalGoal&&!x.customReturn.arrivalTree&&!x.customReturn.selection);
  assert(!x.pathGraphReceipt&&!C1PFWord(path,0x380)&&C1PFShort(path,0x386)==lower);
  assert(c->force250&&ActorCustomGroundOwner(&x)&&x.turretMount.currentTop==1);
  assert(x.turretMount.currentStack[1]==10&&x.critical.stack[1]==10&&!x.critical.command_count);
  if(replace)assert(c->base_entered_ms==1600&&c->criticalEnteredMs==2500);
  c->currentSource=GSC_MAP_CUSTOM;c->nativeClass268=1;c->lastSelectionFrame=51;
  c->selectionSerial++;c->force250=0;
  assert(ActorCustomCurrent(&x));
  if(replace){
   /* The selected root moves out of range after ENTER 8. Range is
    * live state. The proof applies only to this path, goal and MAIN. */
   cod1ActorRecord_t moved=x;
   moved.turretMount.currentTop=moved.critical.top=2;
   moved.turretMount.currentStack[2]=moved.critical.stack[2]=COD1_CRITICAL_STATE;
   moved.mapPath.frame=moved.scriptedController.lastSelectionFrame=57;
   moved.scriptedController.criticalEnteredMs=2750;
   assert(ActorCustomCurrent(&moved));
#define NO_CROSS(edit) do{invalid=moved;edit;ActorCustomGoalRange(&invalid,57,0);assert(!invalid.mapPath.push.leftFrame);}while(0)
   NO_CROSS(invalid.rawGoalCell078f=0);NO_CROSS(invalid.mapPath.frame++);
   NO_CROSS(invalid.turretMount.currentTop=1);NO_CROSS(invalid.turretMount.currentStack[2]=9);
   NO_CROSS(invalid.critical.top=1);NO_CROSS(invalid.critical.stack[2]=9);
   NO_CROSS(invalid.scriptedController.criticalEnteredMs=c->base_entered_ms-1);
   NO_CROSS(invalid.mapPath.category=3);NO_CROSS(invalid.scriptedController.timer28=215);
   NO_CROSS(invalid.mapPath.directInit++);NO_CROSS(invalid.mapPath.directTree++);
   NO_CROSS(invalid.mapPath.push.selection=0);NO_CROSS(invalid.mapPath.goal++);
   NO_CROSS(invalid.scriptedController.lastSelectionFrame++);NO_CROSS(invalid.critical.command_count=2);
#undef NO_CROSS
   ActorCustomGoalRange(&moved,57,0);moved.rawGoalCell078f=0;
   assert(moved.mapPath.push.leftFrame==57&&ActorCustomCurrent(&moved));
   moved.mapPath.frame=moved.scriptedController.lastSelectionFrame=58;
   ActorCustomGoalRange(&moved,58,0);assert(moved.mapPath.push.leftFrame==57&&ActorCustomCurrent(&moved));
#define BAD_CROSS(edit) do{invalid=moved;edit;assert(!ActorCustomCurrent(&invalid));}while(0)
   BAD_CROSS(invalid.mapPath.push.leftFrame=0);BAD_CROSS(invalid.mapPath.push.leftFrame=50);
   BAD_CROSS(invalid.mapPath.push.leftFrame=59);BAD_CROSS(invalid.rawGoalCell078f=2);
   BAD_CROSS(invalid.mapPath.push.frame=58);BAD_CROSS(invalid.mapPath.push.tree++);
   BAD_CROSS(invalid.customReturn.selection++);BAD_CROSS(invalid.mapPath.directInit++);
   BAD_CROSS(invalid.initialGoalAssignment++);BAD_CROSS(invalid.positionAssignment++);
   BAD_CROSS(invalid.customReturn.leftFrame++);BAD_CROSS(invalid.mapPath.replacement++);
#undef BAD_CROSS
   invalid=moved;ActorCustomGoalRange(&invalid,58,1);invalid.rawGoalCell078f=1;
   assert(!invalid.mapPath.push.leftFrame&&ActorCustomCurrent(&invalid));
   invalid.rawGoalCell078f=0;assert(!ActorCustomCurrent(&invalid));
   /* POP 8 and restart of 10 continue on the same initial tree. */
   moved.turretMount.currentTop=moved.critical.top=1;
   moved.scriptedController.selectionSerial++;
   assert(ActorCustomCurrent(&moved)&&ActorCustomPop(&moved,2950));
   assert(!moved.mapPath.push.leftFrame&&moved.customReturn.leftFrame==57&&
      ActorCustomReturned(&moved,58)&&resumes==count+1);
   invalid=moved;invalid.customReturn.leftFrame=0;assert(!ActorCustomReturned(&invalid,58));
   invalid=moved;invalid.customReturn.leftFrame=59;assert(!ActorCustomReturned(&invalid,58));
   invalid=moved;invalid.customReturn.arrivalGoal++;assert(!ActorCustomReturned(&invalid,58));
   invalid=moved;invalid.customReturn.arrivalTree++;assert(!ActorCustomReturned(&invalid,58));
   moved.mapPath.source=moved.scriptedController.currentSource=gait;
   moved.mapPath.kind=moved.scriptedController.nativeClass268=0;
   moved.scriptedController.selectionSerial++;moved.scriptedController.resumed4=0;
   assert(ActorCustomResumeOwner(&moved));
   moved.mapPath.source=moved.scriptedController.currentSource=1;
   assert(ActorCustomResumeOwner(&moved)&&!ActorCustomArrivalEntry(&moved));
   ++moved.mapPath.frame;++moved.scriptedController.lastSelectionFrame;
   assert(!ActorCustomResumeOwner(&moved));resumes=count;
  }
  for(unsigned mode=0;mode<5;mode++){
   x.defaults.allocation.cell0134=mode;
   assert(ActorCustomGroundFacing(&x)==(mode==1||(replace&&mode==3)));
  }
  x.defaults.allocation.cell0120=5;x.defaults.allocation.cell0134=1;
  invalid=x;invalid.mapPath.directTree++;assert(!ActorCustomGroundFacing(&invalid));
  invalid=x;invalid.mapPath.push.frame++;assert(!ActorCustomGroundFacing(&invalid));
  invalid=x;invalid.rawGoalCell078f=0;assert(!ActorCustomGroundFacing(&invalid));
  invalid=x;invalid.scriptedController.timer28=215;assert(!ActorCustomGroundFacing(&invalid));
  assert(ActorCustomPop(&x,2600)&&resumes==count+1&&!ActorCustomGroundFacing(&x));
  assert(ActorCustomReturned(&x,51)&&!ActorCustomReturned(&x,32));resumes=count;
  cod1EntityLinks[1].parent=parent;
 }
 puts("PASS four custom transitions leaving the arrival radius, reentry, resume and stale ranges");
 puts("PASS direct node STOP PUSH10 and critical SET10, eight POP returns and stale owner refusals");
 puts("PASS ordinary and combat walk/run arrival PUSH10 path retirement, fixed angle, tree identity, POP10 mode 3 travel/STOP and stale markers");
 /* StopUseTurret followed by animcustom in the same VM wave. There
  * has never been a scripted clip. The actual base stays 3 to POP. */
 {
  const GscEntityRef parent=cod1EntityLinks[1].parent;
  cod1ActorRecord_t x=a;
  cod1ActorScriptedController_t*b=&x.scriptedController;
  cod1ActorActualState_t actual;
  cod1ActorStateCallbacks_t cb={&x,ActorCustomGroundTransition};
  cod1EntityLinks[1].parent=(GscEntityRef){0};
  x.scriptedAux.link=FRESH_LINK_UNATTACHED;
  x.turretMount.initialized=1;x.turretMount.serial=x.serial;
  x.turretMount.currentStack[0]=x.critical.stack[0]=3;
  x.turretMount.currentTop=x.turretMount.currentStack[1]=0;
  x.critical.command_count=1;x.critical.commands[0].operation=2;x.critical.commands[0].state=10;
  x.goalGraphReceipt=9;x.goal.assigned=1;x.initialGoalAssignment=x.goal.assignment;
  x.mapPath.releasedSerial=x.mapPath.releasedTree=x.mapPath.releasedSelection=0;
  x.mapPath.directInit=b->initTask=18;x.mapPath.directTree=op.treeOwnerIdentity;
  x.mapTurret.gun=(GscEntityRef){7,125,1};cod1GenericMapOwner.epoch=x.owner.epoch;
  x.mapTurret.program=x.custom244.program;
  x.mapTurret.source=b->currentSource=GSC_MAP_TURRET_FIRST;
  b->lastSelectionFrame=31;b->nativeClass268=0;
  x.mapPath.push.frame=32;x.mapPath.push.tree=op.treeOwnerIdentity;x.mapPath.push.selection=b->selectionSerial;
  assert(ActorCustomGunnerPush(&x)&&!ActorCustomGroundPush(&x)&&ActorCustomGunnerOwner(&x));
#define STALE_GUN(v) do{++(v);assert(!ActorCustomGunnerOwner(&x));--(v);}while(0)
  STALE_GUN(x.turretMount.mounted);STALE_GUN(x.turretMount.occupiedGun.epoch);
  STALE_GUN(x.turretMount.requestedGun.epoch);STALE_GUN(x.turretMount.pendingStateNotify);
  STALE_GUN(x.turretMount.pendingStand);STALE_GUN(x.turretMount.pendingOwnerNotify);
  STALE_GUN(x.mapTurret.program);STALE_GUN(x.mapTurret.gun.epoch);STALE_GUN(b->currentSource);
  STALE_GUN(x.critical.commands[0].operation);STALE_GUN(x.critical.commands[0].state);
  STALE_GUN(x.mapPath.push.selection);STALE_GUN(x.mapPath.push.frame);STALE_GUN(x.mapPath.push.lower);
  STALE_GUN(x.turretMount.serial);STALE_GUN(x.mapPath.releasedTree);STALE_GUN(x.mapPath.releasedSerial);
  STALE_GUN(x.mapPath.directInit);STALE_GUN(x.mapPath.directTree);STALE_GUN(b->initTask);
  STALE_GUN(x.mapPath.releasedSelection);STALE_GUN(x.initialGoalAssignment);STALE_GUN(x.positionAssignment);
  STALE_GUN(x.mapPath.contact.serial);STALE_GUN(x.turretMount.claimedNode40);STALE_GUN(x.combat.active);
#undef STALE_GUN
  ActorControllerActualRead(&x,&actual);
  assert(Cod1ActorStateConsume(&actual,&x.critical,1600,&cb)&&b->force250);
  ActorControllerActualCommit(&x,&actual);
  assert(ActorCustomGunnerOwner(&x)&&!ActorCustomCurrent(&x));
  b->force250=0;b->nativeClass268=1;b->currentSource=GSC_MAP_CUSTOM;b->lastSelectionFrame=32;b->selectionSerial++;
  assert(ActorCustomCurrent(&x)&&!ActorCustomLinked(&x));
  q->locomotion_source=1;
  assert(ActorCustomPop(&x,1650)&&ActorCustomReturned(&x,32)&&ActorCustomResumeSelection(&op,&x));
  assert(!x.mapPath.push.tree&&!x.mapPath.releasedTree&&!x.mapPath.releasedSerial&&!x.turretMount.currentTop);
  ++x.mapTurret.gun.generation;assert(!ActorCustomReturned(&x,32));--x.mapTurret.gun.generation;
  ++x.mapTurret.source;assert(!ActorCustomReturned(&x,32));--x.mapTurret.source;
  ++op.treeOwnerIdentity;assert(!ActorCustomResumeSelection(&op,&x));--op.treeOwnerIdentity;
  x.turretMount.currentStack[0]=x.critical.stack[0]=4;
  assert(!ActorCustomReturned(&x,32)&&ActorCustomResumeSelection(&op,&x));
  b->currentSource=1;b->resumed4=0;b->selectionSerial++;
  assert(ActorCustomResumeOwner(&x));
  memset(&x.mapTurret,0,sizeof(x.mapTurret));assert(!ActorCustomResumeOwner(&x));
  cod1EntityLinks[1].parent=parent;
 }
 {
  cod1ActorRecord_t q=a;
  q.turretMount.currentStack[0]=q.critical.stack[0]=2;
  assert(!ActorCustomCurrent(&q));
  q.combat.active=1;q.combat.receipt=q.goalGraphReceipt=5;
  q.positionAssignment=q.initialGoalAssignment=q.goal.assignment;
  q.mapPath.releasedFrame=21;q.mapPath.releasedSlot=12;q.mapPath.releasedLeaf=7;
  assert(ActorCustomCurrent(&q));
#define STALE_COMBAT(x) do{++(x);assert(!ActorCustomCurrent(&q));--(x);}while(0)
  STALE_COMBAT(q.critical.stack[0]);STALE_COMBAT(q.goalGraphReceipt);
  STALE_COMBAT(q.mapPath.push.frame);STALE_COMBAT(q.mapPath.push.selection);
  STALE_COMBAT(q.mapPath.push.registration);STALE_COMBAT(q.mapPath.push.tree);
  STALE_COMBAT(q.positionAssignment);STALE_COMBAT(q.initialGoalAssignment);
  STALE_COMBAT(q.combat.active);STALE_COMBAT(q.mapPath.push.lower);
#undef STALE_COMBAT
  /* The linked combat passenger receives animscripted while its custom
   * MAIN still owns 10. The reducer queues one SET 9 over the same base. */
  {
   cod1ActorRecord_t next=q,prior,bad;
   next.critical.native_cell02a4=1;
   assert(Cod1ActorScriptedQueuePush(&next.critical)==1);
   next.scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
   prior=next;
   assert(next.critical.command_count==1&&next.critical.commands[0].operation==1);
   assert(ActorCustomScriptQueue(&next)&&ActorCustomScriptOwner(&next,42));
   assert(!ActorCustomCurrent(&next)&&!ActorCustomScriptOwner(&next,43));
   assert(!ActorCustomPop(&next,1650)&&!memcmp(&prior,&next,sizeof(next)));
#define BAD_PASSENGER(edit) do{bad=next;edit;assert(!ActorCustomScriptOwner(&bad,42));}while(0)
   BAD_PASSENGER(bad.scriptedAux.link=FRESH_LINK_UNATTACHED);
   BAD_PASSENGER(bad.scriptedAux.actorSerial++);BAD_PASSENGER(bad.scriptedAux.record++);
   BAD_PASSENGER(bad.scriptedAux.prefix=FRESH_PREFIX_UNUSED);
   BAD_PASSENGER(bad.critical.commands[0].operation=2);BAD_PASSENGER(bad.critical.commands[0].state=10);
   BAD_PASSENGER(bad.critical.stack[0]=4);BAD_PASSENGER(bad.combat.receipt++);
   BAD_PASSENGER(bad.goal.assigned=1);BAD_PASSENGER(bad.initialGoalAssignment++);
   BAD_PASSENGER(bad.positionAssignment=bad.initialGoalAssignment=0);
   BAD_PASSENGER(bad.turretMount.claimedNode40=1);BAD_PASSENGER(bad.combat.coverRoot=1);
   BAD_PASSENGER(bad.mapPath.push.heldNode=1);BAD_PASSENGER(bad.mapPath.contact.serial=1);
   BAD_PASSENGER(bad.mapPath.releasedTree=0);BAD_PASSENGER(bad.mapPath.push.selection=1);
   BAD_PASSENGER(bad.mapPath.releasedSelection=bad.scriptedController.selectionSerial);
   BAD_PASSENGER(bad.mapPath.releasedFrame=bad.scriptedController.lastSelectionFrame);
   BAD_PASSENGER(bad.mapPath.goal++);BAD_PASSENGER(bad.mapPath.frame++);
   BAD_PASSENGER(bad.mapPath.source=4);BAD_PASSENGER(bad.mapPath.kind=0);
   /* A transition can still be active when the passenger changes clips.
    * The old critical clock cannot predate the selected combat base. */
   next=q;next.critical.native_cell02a4=1;
   next.turretMount.currentTop=next.critical.top=2;
   next.turretMount.currentStack[2]=next.critical.stack[2]=COD1_CRITICAL_STATE;
   assert(Cod1ActorScriptedQueuePush(&next.critical)==1);
   next.scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
   assert(next.critical.command_count==2&&next.critical.commands[0].operation==3&&
          !next.critical.commands[0].state&&next.critical.commands[1].operation==1&&
          next.critical.commands[1].state==9);
   assert(!ActorCustomScriptOwner(&next,42));
   next.scriptedController.criticalEnteredMs=250;
   prior=next;
   assert(ActorCustomScriptQueue(&next)&&ActorCustomScriptOwner(&next,42));
   assert(!ActorCustomCurrent(&next)&&!ActorCustomScriptOwner(&next,43));
   assert(!ActorCustomPop(&next,1650)&&!memcmp(&prior,&next,sizeof(next)));
   BAD_PASSENGER(bad.critical.commands[0].operation=2);BAD_PASSENGER(bad.critical.commands[0].state=8);
   BAD_PASSENGER(bad.critical.commands[1].operation=2);BAD_PASSENGER(bad.critical.commands[1].state=10);
   BAD_PASSENGER(bad.critical.command_count--);BAD_PASSENGER(bad.turretMount.currentStack[2]=7);
   BAD_PASSENGER(bad.scriptedController.criticalEnteredMs=bad.scriptedController.base_entered_ms-1);
   BAD_PASSENGER(bad.scriptedAux.link=FRESH_LINK_UNATTACHED);
   BAD_PASSENGER(bad.scriptedAux.prefix=FRESH_PREFIX_UNUSED);BAD_PASSENGER(bad.scriptedAux.record++);
   BAD_PASSENGER(bad.mapPath.releasedSerial=0);BAD_PASSENGER(bad.combat.receipt++);
   BAD_PASSENGER(bad.mapPath.frame++);BAD_PASSENGER(bad.mapPath.goal++);
   BAD_PASSENGER(bad.positionAssignment++);BAD_PASSENGER(bad.turretMount.claimedNode40=1);
#undef BAD_PASSENGER
   puts("PASS linked combat passenger SET9 and POP8 + SET9 replace custom 10 on base 2");
  }
  q.positionAssignment=q.initialGoalAssignment=0;
  assert(ActorCustomCurrent(&q));
  /* The first position can come directly from combat, without a
   * scripted setgoalpos. Only the original spawned passenger owns it. */
  {
   cod1ActorRecord_t next=q;
   next.spawnCompletion.serial=next.serial;next.spawnCompletion.operation=9;next.dynamicTargetApplied=1;
   next.critical.native_cell02a4=1;
   assert(Cod1ActorScriptedQueuePush(&next.critical)==1);
   next.scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
   assert(ActorCustomScriptOwner(&next,42));
#define BAD_FIRST(v) do{++(v);assert(!ActorCustomScriptOwner(&next,42));--(v);}while(0)
   BAD_FIRST(next.spawnCompletion.serial);BAD_FIRST(next.dynamicTargetApplied);
   BAD_FIRST(next.placedTargetApplied);BAD_FIRST(next.goal.assignment);BAD_FIRST(next.goal.assigned);
   BAD_FIRST(next.initialGoalAssignment);BAD_FIRST(next.mapPath.goal);BAD_FIRST(next.mapPath.frame);
#undef BAD_FIRST
   next.spawnCompletion.operation=0;assert(!ActorCustomScriptOwner(&next,42));
  }
  /* The node order lands after the previous linked custom visit. The
   * old selection can be read at entry only, even inside state 8. */
  for(int critical=0;critical<=1;critical++){
   cod1ActorRecord_t next=q,prior,bad;
   next.spawnCompletion.serial=next.serial;next.spawnCompletion.operation=9;next.dynamicTargetApplied=1;
   next.goal.changed=next.goal.assigned=1;
   next.mapPath.replacement=++next.goal.assignment;
   if(critical){
    next.turretMount.currentTop=next.critical.top=2;
    next.turretMount.currentStack[2]=next.critical.stack[2]=COD1_CRITICAL_STATE;
   }
   prior=next;
   assert(ActorCustomSelectionOwner(&next,1)&&!ActorCustomCurrent(&next));
   assert(!ActorCustomPop(&next,1650)&&!memcmp(&next,&prior,sizeof(prior)));
#define BAD_RETARGET(edit) do{bad=next;edit;assert(!ActorCustomSelectionOwner(&bad,1));}while(0)
   BAD_RETARGET(bad.spawnCompletion.operation=0);BAD_RETARGET(bad.spawnCompletion.serial++);
   BAD_RETARGET(bad.dynamicTargetApplied++);BAD_RETARGET(bad.placedTargetApplied=1);
   BAD_RETARGET(bad.goal.changed=0);BAD_RETARGET(bad.goal.assigned=0);
   BAD_RETARGET(bad.mapPath.goal=0);BAD_RETARGET(bad.mapPath.goal=bad.goal.assignment+1);
   BAD_RETARGET(bad.mapPath.replacement=0);BAD_RETARGET(bad.mapPath.replacement++);
   BAD_RETARGET(bad.positionAssignment++);BAD_RETARGET(bad.initialGoalAssignment++);
   BAD_RETARGET(bad.mapPath.frame++);BAD_RETARGET(bad.scriptedController.actorSerial++);
   BAD_RETARGET(bad.combat.receipt++);BAD_RETARGET(bad.combat.coverRoot=1);
   BAD_RETARGET(bad.turretMount.claimedNode40=1);BAD_RETARGET(bad.mapPath.push.heldNode=1);
   BAD_RETARGET(bad.mapPath.push.selection=1);BAD_RETARGET(bad.mapPath.contact.serial=1);
   BAD_RETARGET(bad.pathGraphReceipt=bad.goalGraphReceipt);BAD_RETARGET(bad.pathPlanning=1);
   BAD_RETARGET(bad.scriptedAux.link=FRESH_LINK_UNATTACHED);
   BAD_RETARGET(bad.turretMount.currentStack[0]=bad.critical.stack[0]=4);
   BAD_RETARGET(bad.mapPath.releasedSerial=0);BAD_RETARGET(bad.mapPath.releasedTree=0);
   BAD_RETARGET(bad.mapPath.releasedFrame=bad.scriptedController.lastSelectionFrame);
   BAD_RETARGET(bad.critical.stack[next.critical.top]=9);
#undef BAD_RETARGET
   next.mapPath.goal=next.goal.assignment;
   next.mapPath.frame=++next.scriptedController.lastSelectionFrame;
   assert(ActorCustomCurrent(&next));
   if(!critical){
    next.critical.native_cell02a4=1;
    assert(Cod1ActorScriptedQueuePush(&next.critical)==1);
    next.scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
    assert(ActorCustomScriptOwner(&next,42));
    next.mapPath.goal=prior.mapPath.goal;
    assert(!ActorCustomScriptOwner(&next,42));
   }
  }
  puts("PASS linked custom combat node handoff with and without critical state 8");
  q.mapPath.releasedFrame=32;assert(!ActorCustomCurrent(&q));q.mapPath.releasedFrame=21;
  before=q;
  q.scriptedController.currentSource=4;
  assert(!ActorCustomBase(&q));
  q.mapPath.push.selection=3;q.mapPath.push.frame=32;q.mapPath.push.tree=9;q.mapPath.push.registration=10;
  assert(ActorCustomBase(&q));
  ++q.mapPath.push.selection;assert(!ActorCustomBase(&q));--q.mapPath.push.selection;
  ++q.mapPath.push.frame;assert(!ActorCustomBase(&q));--q.mapPath.push.frame;
  q.mapPath.push.registration=0;assert(!ActorCustomBase(&q));
  q=before;
  assert(ActorCustomPop(&q,1550)&&!resumes&&ActorCustomReturned(&q,32));
  assert(q.combat.active&&q.combat.receipt==5&&q.turretMount.currentStack[0]==2&&
         !q.turretMount.currentTop&&q.critical.stack[0]==2&&!q.critical.top);
  ++q.combat.receipt;assert(!ActorCustomReturned(&q,32));
 }

 assert(Cod1ActorCriticalAppend(&a.critical,1,10));before=a;
 assert(!ActorCustomPop(&a,1550)&&!memcmp(&before,&a,sizeof(a))&&!resumes);
 a.critical.command_count=0;
 assert(ActorCustomPop(&a,1550)&&resumes==1&&ActorCustomReturned(&a,32));
 assert(!a.critical.top&&!a.turretMount.currentTop&&!a.critical.command_count);
 assert(m->resumed4==1&&m->revision==21&&m->base_entered_ms==50&&m->selectionSerial==4);
 before=a;assert(!ActorCustomPop(&a,1550)&&!memcmp(&before,&a,sizeof(a))&&resumes==1);
 assert(!ActorCustomReturned(&a,31)&&!ActorCustomReturned(&a,33));
 for(int i=0;i<96;i++){
  q->locomotion_source=i;
  assert(ActorCustomResumeSelection(&op,&a)==((i>=1&&i<=3)||(i>=5&&i<=16)));
 }
 q->locomotion_source=1;
#define STALE(x) do{++(x);assert(!ActorCustomResumeSelection(&op,&a));--(x);assert(ActorCustomResumeSelection(&op,&a));}while(0)
 STALE(q->frame_generation);STALE(q->custom.runtime);STALE(q->custom.program);
 STALE(q->custom.module);STALE(q->custom.function);STALE(q->runtime_identity);
 STALE(a.scriptedAux.revision);STALE(a.custom244.function);STALE(op.treeOwnerIdentity);
 STALE(m->selectionSerial);STALE(m->lastSelectionFrame);STALE(m->resumed4);
 STALE(cod1EntityLinks[1].parent.generation);STALE(a.serial);STALE(a.mapPath.frame);
#undef STALE
 a.mapPath.source=1;a.mapPath.kind=0;assert(ActorCustomResumeSelection(&op,&a));
 assert(!ActorCustomReturned(&a,32));
 m->nativeClass268=0;m->currentSource=1;m->selectionSerial++;m->resumed4=0;
 assert(!ActorCustomResumeSelection(&op,&a)&&ActorCustomLinked(&a));
 ++m->lastSelectionFrame;++a.mapPath.frame;assert(ActorCustomLinked(&a));
 ++a.scriptedAux.revision;assert(!ActorCustomLinked(&a));
 memset(&a.customReturn,0,sizeof(a.customReturn));
 a.mapPath.releasedParent=cod1EntityLinks[1].parent;
 a.mapPath.releasedFrame=33;a.mapPath.releasedLeaf=51;a.mapPath.releasedSlot=2;
 a.mapPath.releasedAux=a.scriptedAux.revision;
 assert(ActorLinkedBaseCurrent(&a)&&!ActorCustomLinked(&a));
 ++a.scriptedAux.revision;assert(!ActorLinkedBaseCurrent(&a));--a.scriptedAux.revision;
 ++cod1EntityLinks[1].parent.generation;assert(!ActorLinkedBaseCurrent(&a));--cod1EntityLinks[1].parent.generation;
 m->currentSource=4;m->resumed4=1;m->selectionSerial=a.mapPath.releasedSelection;
 assert(!ActorLinkedBaseCurrent(&a));m->lastSelectionFrame=32;
 assert(ActorLinkedBaseCurrent(&a));++m->selectionSerial;assert(!ActorLinkedBaseCurrent(&a));
 puts("PASS EXIT10 / RESUME4, linked POP, previous selection, parent and callback identity");
 return 0;
}
"""

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#define G_Printf(...) ((void)0)
enum { EVENT_LEVEL=0,EVENT_ENTITY=1 };
enum {TASK_READY, TASK_SLEEP, TASK_EVENT, TASK_DEAD};
enum {GSC_ENTITY_ENTRY_RETURNED=1,GSC_ENTITY_ENTRY_SLEEPING,GSC_ENTITY_ENTRY_WAITING,GSC_ENTITY_ENTRY_CANCELLED};
typedef struct {int currentSource;uint64_t lastSelectionFrame;} cod1ActorScriptedController_t;
enum {V_ENTITY=7,V_LEVEL=8,GSC_ACTOR_ANIMATION_EXIT_PRONE=5};
typedef struct { uint64_t epoch; unsigned slot,generation; } Ref;
typedef Ref GscEntityRef;
enum { MAX_FRAMES=8, GSC_SESSION_RUNNING=1 };
typedef struct { uint64_t allocation;int fn,pc;struct {int kind;Ref entity;}self; } Frame;
typedef struct { int type;char string[16]; } GscStringCastValue;
typedef struct {
 void*user;int(*write)(void*,const GscEntityRef*,const char*,const GscStringCastValue*,char*,size_t);
} GscEntityFieldHost;
typedef struct {
 uint64_t serial,map_path_main;
 int status,depth,context_retired,kill,endon_count,r237_enqueued,wake_ms;
 uint64_t r237_insertion,r243_time_root_incarnation;
 unsigned retained_owner_refs,host_entry_pins;
 struct {int kind; Ref entity;} initial_self;
 struct {int scope;Ref owner;char event[32];} endon[3];
 int event_scope;Ref event_owner;char event[32];
 struct {uint64_t serial;Ref owner;int(*current)(void);} certificate;
 struct {uint64_t serial;} returned_body;
 struct {uint64_t receipt;int(*current)(void);} map_certificate;
 Frame frames[MAX_FRAMES];
} Task;
typedef struct { uint64_t receipt; int(*current)(void); } GscMapExecutionCertificate;
typedef struct { uint64_t serial;Ref owner;int(*current)(void); } GscEntityExecutionCertificate;
typedef struct { uint64_t program,runtime;int module,function; } GscActorCallable;
typedef struct {
 GscActorCallable custom;
 int used,initial_stop,ordinary_source;
 Ref entity;uint64_t actor_serial,runtime,selection,receipt,task_serial,last_frame,resumed_generation,death_endon_receipt,sequence_end_receipt;
 Task*task;GscEntityExecutionCertificate certificate;GscMapExecutionCertificate map;
} R243ControllerMainOwner;
typedef struct {
 int task_count;Task *executing_task; unsigned r243_thread_start_depth; Task *actors[3];
 int map_actor_animations_enabled,r243_select_with_cleanup,entity_method_busy,entity_field_busy,r243_controller_enabled;
 int r243_controller_busy,entity_entry_depth,r243_actor_script_scope,r243_source_step_active;
 void *r243_controller_capture;
 int advancing,started,r237_frame_open,r237_frame_target_ms,now_ms,r243_previous_host_ms;
 int *execution_budget,r237_frame_budget,bucket;
 uint64_t r237_frame_generation,r237_frame_time_root,array_token;
 struct {uint64_t identity;} animation_namespace;
 int event_payloads_enabled,endon_enabled,r237_frame_buckets_enabled;
 char error[1];
 R243ControllerMainOwner r243_controller_main[32];
 GscEntityFieldHost entity_fields;
} GscRuntime;
typedef struct {
 Ref entity;int now_ms;uint64_t runtime_identity,catalog_identity;int method;uint32_t scalar_bits[3];
} GscActorAnimationRequest;
typedef struct {
 GscRuntime*runtime;int checking;Task*task;uint64_t serial;Ref entity;int faceStep,flagged_all;
} TestLease;
typedef struct {
 TestLease*lease;const GscActorAnimationRequest*request;int(*current)(void*);void*context;
 const Ref*borrowed;const GscActorAnimationRequest*expected;uint64_t program,serial;int depth,fn,pc;
} MapValidationInput;
static MapValidationInput*mapValidationInput;
static int actor_animation_current(void*p){return p&&p!=&mapValidationInput;}
static uint64_t gsc_runtime_program_identity(const GscRuntime*r){return r?71:0;}
static int actor_animation_scope(const TestLease*l){return l&&l->runtime!=NULL;}
static int function_identity_valid(const GscRuntime*r,const GscActorCallable*id){
 return id->runtime==r->array_token&&id->program==gsc_runtime_program_identity(r)&&
    id->module==5&&id->function==14;
}
static int r237_owner_current(GscRuntime*r,uint64_t stamp){return r&&stamp==5;}
static int r237_bucket(const GscRuntime*r){return r->bucket;}
static int lease_probe(void*p){return p!=NULL;}
static int valid(void){return 1;}
/* Keep a distinct target even with MSVC identical COMDAT folding. */
static int other(void){return 0;}
static int state_ref_equal(const Ref*a,const Ref*b){return !memcmp(a,b,sizeof(*b));}
#define entity_ref_equal state_ref_equal
static Task*task_at(const GscRuntime*r,int i){assert(i>=0&&i<3);return r->actors[i];}
static int task_member(const GscRuntime*r,const Task*t){
 return t==r->actors[0]||t==r->actors[1]||t==r->actors[2];
}
typedef struct {uint64_t runtime_identity,actor_serial;Ref entity;int locomotion_source;uint64_t frame_generation;GscActorCallable custom;} GscActorControllerRequest;
typedef struct { GscActorControllerRequest q; int now; GscMapExecutionCertificate map; GscRuntime*r; uint64_t time_root; } R243ControllerLease;
typedef struct {
 R243ControllerLease *lease;
 R243ControllerMainOwner *owner,owner_seal;
 struct {int source_changed;uint64_t selection_serial;GscEntityExecutionCertificate certificate;} selection;
 Task *pending,*claimed_task,*running;uint64_t runningSerial,claimed_serial,claimed_receipt;
 int armed,claimed,initial_stop,ordinary_source,runningFunction;uint32_t linkedMain;
} R243MainCapture;
static int r243_main_task_owned(const GscRuntime*r,const Task*t,uint64_t serial){
 return t&&task_member(r,t)&&serial&&serial==t->serial&&t->retained_owner_refs;
}
static int endon_matches_owner(const GscRuntime*r,const Task*t,const Ref*owner,const char*event,unsigned object){
 int i;
 if(!r||!t->endon_count||object||!state_ref_equal(owner,&t->initial_self.entity))return 0;
 if(!strcmp(event,"killanimscript"))return t->kill;
 if(!r->endon_enabled||t->status==TASK_DEAD)return 0;
 for(i=0;i<t->endon_count;i++)if(t->endon[i].scope==EVENT_ENTITY&&
   state_ref_equal(owner,&t->endon[i].owner)&&!strcmp(event,t->endon[i].event))return 1;
 return 0;
}
static unsigned endingFault,notified;
static int r243_controller_scope(R243ControllerLease*l){return l&&endingFault!=11;}
static int r243_main_owner_current(R243ControllerLease*l,const R243ControllerMainOwner*o){
 return l->r&&o->used&&endingFault!=12;
}
static int gsc_session_locomotion_map_matches(const GscRuntime*r,GscMapExecutionCertificate map){
 return r&&map.receipt==24&&endingFault!=13;
}
static int entity_notify_internal(GscRuntime*r,const Ref*entity,const char*name){
 R243ControllerMainOwner*o=r->r243_controller_main;
 Task*t=o->task;
 assert(!strcmp(name,"killanimscript")&&state_ref_equal(entity,&o->entity));
 assert(t->status==TASK_DEAD&&t->retained_owner_refs==1&&o->used&&!notified++);
 if(endingFault>=25){
  Task*child=r->actors[1];
  assert(child->map_path_main==t->serial&&child->kill&&child->status==TASK_EVENT);
  if(endingFault!=26){
   child->context_retired=1;child->status=TASK_DEAD;child->depth=child->endon_count=0;
  }
  switch(endingFault){
   case 27:child->serial++;break;
   case 28:child->context_retired=0;break;
   case 29:child->r237_insertion++;break;
   case 30:child->r243_time_root_incarnation++;break;
   case 31:child->r237_enqueued++;break;
   case 32:child->wake_ms++;break;
   case 33:child->host_entry_pins++;break;
   case 34:child->retained_owner_refs++;break;
   case 35:child->depth++;break;
   case 36:child->endon_count++;break;
   case 37:r->actors[1]=NULL;break;
   case 38:child->status=TASK_READY;break;
  }
  if(endingFault>=39){
   Task*sibling=r->actors[2];
   assert(sibling->map_path_main==t->serial&&sibling->serial>child->serial);
   if(sibling->kill){
    assert(sibling->status==TASK_SLEEP);
    sibling->context_retired=endingFault!=41;
    sibling->status=TASK_DEAD;sibling->depth=sibling->endon_count=0;
   }else if(!strcmp(sibling->event,name)){
    assert(sibling->status==TASK_EVENT&&state_ref_equal(&sibling->event_owner,entity));
    sibling->status=TASK_READY;sibling->r237_enqueued=1;sibling->wake_ms=r->bucket;
    return 1;
   }
  }
  return 0;
 }
 switch(endingFault){
 case 1:return -1;
 case 2:r->error[0]=1;break;
 case 3:++o->receipt;break;
 case 4:++t->serial;break;
 case 5:++t->r237_insertion;break;
 case 6:++t->r243_time_root_incarnation;break;
 case 7:++t->r237_enqueued;break;
 case 8:++t->wake_ms;break;
 case 9:r->bucket++;break;
 case 10:r->actors[1]->status=TASK_READY;break;
 case 19:r->actors[2]->endon_count=0;break;
 case 20:r->actors[1]->kill=1;break;
 case 21:r->actors[1]->certificate.current=other;break;
 case 22:t->initial_self.entity.generation++;break;
  case 23:o->death_endon_receipt=0;break;
   case 24:o->sequence_end_receipt=0;break;
 }
 return 0;
}
/* checks */
typedef struct {
 GscRuntime*runtime;
 int busy,abort_requested,actor_bootstrap_enabled,r243_controller_enabled,r237_frame_buckets_enabled;
 int actor_construct_complete,actor_cache_ready,script_roots_ready,actor_cache_program,script_roots_program;
 struct {int state;uint64_t session_id;int logical_ms;} view;
 struct {GscEntityFieldHost fields;GscMapExecutionCertificate map_certificate;} actor_bootstrap;
} GscSession;
static int session_actor_ready(GscSession*s){return s&&s->busy;}
static int session_reject(char*e,size_t size,const char*reason){return 0;}
/* field writers */
static int copied_session_write(void*user,const GscEntityRef*e,const char*n,const GscStringCastValue*v,char*err,size_t cap){
 GscEntityRef copy=*e;
 return session_actor_write(user,&copy,n,v,err,cap);
}
static int poseSource=2,poseRootOnly;
static uint64_t poseSelected=472;
static int pose_callback(void*ctx,const GscEntityRef*e,const char*n,const GscStringCastValue*v,char*err,size_t cap){
 GscSession*s=ctx;
 GscRuntime*r=s->runtime;
 Task*t=r->executing_task;
 GscStringCastValue alias=*v;
 GscEntityRef copy=*e;
#define STORE(a,b) MapSessionPoseWrite(s,27,23800,a,b,7,9,9,4,476,poseSource,poseSelected,poseRootOnly)
 if(!STORE(e,v))return 0;
 assert(!STORE(&copy,v)&&!STORE(e,&alias));
#define CHECK_SCOPE(x,y) do{unsigned char orig[sizeof(x)];memcpy(orig,&(x),sizeof(x)); \
  (x)=(y);assert(!STORE(e,v));memcpy(&(x),orig,sizeof(x));assert(STORE(e,v));}while(0)
 CHECK_SCOPE(t->serial,400);CHECK_SCOPE(t->depth,3);CHECK_SCOPE(t->frames[t->depth-1].allocation,7);
 CHECK_SCOPE(t->frames[t->depth-1].fn,7);CHECK_SCOPE(t->frames[t->depth-1].pc,7);
 CHECK_SCOPE(r->executing_task,r->actors[t==r->actors[0]?1:0]);CHECK_SCOPE(r->entity_method_busy,1);
 CHECK_SCOPE(s->view.session_id,34);CHECK_SCOPE(s->abort_requested,1);
 CHECK_SCOPE(s->view.logical_ms,23900);CHECK_SCOPE(s->actor_bootstrap.map_certificate.receipt,37);
#undef CHECK_SCOPE
#undef STORE
 return 1;
}
static int mutations;
static void resumed(Task parent,Task child){
 GscRuntime r={0};
 R243ControllerMainOwner*o=r.r243_controller_main+2;
 GscActorAnimationRequest q={child.initial_self.entity,23800,7,9},alias=q;
 TestLease l={&r,0};
 MapValidationInput m={&l,&q,lease_probe,&q};
 GscMapExecutionCertificate map;
 int before=mutations;
 r.actors[0]=&parent;r.actors[1]=r.executing_task=&child;
 r.map_actor_animations_enabled=r.r243_select_with_cleanup=r.entity_method_busy=r.r243_controller_enabled=1;
 r.advancing=r.started=r.r237_frame_open=1;r.r237_frame_generation=476;
 r.r237_frame_target_ms=r.now_ms=23800;r.r243_previous_host_ms=r.bucket=23750;
 r.r237_frame_time_root=5;r.execution_budget=&r.r237_frame_budget;r.array_token=7;
 r.animation_namespace.identity=9;
 parent.retained_owner_refs=1;parent.host_entry_pins=0;parent.status=TASK_SLEEP;
 child.host_entry_pins=0;
 o->used=1;o->ordinary_source=2;o->entity=q.entity;o->actor_serial=9;o->runtime=7;
 o->selection=4;o->receipt=44;o->task=&parent;o->task_serial=parent.serial;o->last_frame=472;
 memcpy(&o->certificate,&parent.certificate,sizeof(o->certificate));
 memcpy(&o->map,&parent.map_certificate,sizeof(o->map));map=o->map;
 mapValidationInput=&m;
#define CALL (R243MapPathResume(&r,&q,lease_probe,&q,9,4,476,2,472,map))
#define REJECT(x,val) do{ \
 unsigned char saved[sizeof(x)];memcpy(saved,&(x),sizeof(x));(x)=(val);++mutations; \
 assert(!CALL);memcpy(&(x),saved,sizeof(x));assert(CALL); \
}while(0)
 assert(CALL);
 for(int i=-2;i<=GSC_MAP_TRAVERSE_LIMIT;i++){
  o->ordinary_source=i;
  int wanted=(i==1||i==2||i==3||(i>=5&&i<=18));
  int turret=(i>=32&&i<64),traverse=(i>=64&&i<96);
  assert(GscMapTraverseSource(i)==traverse);
  assert(GscMapTraverseKey((unsigned long long)(i-63))==(traverse?i:0));
  int linked=turret||traverse||i==19;
  assert(GscMapLinkedSource(i)==linked&&GscMapTurretSource(i)==turret);
  assert(GscMapControllerSource(i)==(wanted||linked));
  assert(!!R243MapPathResume(&r,&q,lease_probe,&q,9,4,476,i,472,map)==(wanted||linked));
  assert(!!GscMapOrdinaryModule(i)==wanted);
 }
 assert(!strcmp(GscMapOrdinaryModule(5),"animscripts/combat"));
 assert(!strcmp(GscMapOrdinaryModule(6),"animscripts/reacquire"));
 assert(!strcmp(GscMapOrdinaryModule(7),"animscripts/concealment_crouch"));
 assert(!strcmp(GscMapOrdinaryModule(17),"animscripts/death"));
 assert(!strcmp(GscMapOrdinaryModule(18),"animscripts/pain"));
 assert(!strcmp(GscMapOrdinaryModule(16),"animscripts/cover_wide_right"));
 o->ordinary_source=2;
 REJECT(o->used,0);REJECT(o->initial_stop,1);REJECT(o->ordinary_source,1);
 REJECT(o->actor_serial,8);REJECT(o->runtime,6);REJECT(o->selection,5);
 REJECT(o->receipt,0);REJECT(o->task_serial,4);REJECT(o->last_frame,471);
 REJECT(parent.serial,12);REJECT(parent.retained_owner_refs,0);REJECT(parent.status,TASK_DEAD);
 REJECT(parent.context_retired,1);REJECT(child.context_retired,1);REJECT(child.status,TASK_EVENT);
 REJECT(child.retained_owner_refs,1);REJECT(child.map_path_main,0);REJECT(child.initial_self.entity.slot,14);
 REJECT(child.certificate.serial,13);REJECT(child.map_certificate.current,other);REJECT(map.receipt,7);
 REJECT(q.entity.generation,9);REJECT(q.now_ms,23750);REJECT(q.catalog_identity,10);REJECT(q.runtime_identity,0);
 REJECT(m.request,&alias);REJECT(m.context,&alias);REJECT(m.lease,NULL);REJECT(l.checking,1);
 REJECT(r.r237_frame_generation,477);REJECT(r.r237_frame_open,0);REJECT(r.bucket,23749);REJECT(r.bucket,23801);
 REJECT(r.execution_budget,NULL);REJECT(r.r243_controller_capture,&q);REJECT(r.r243_source_step_active,1);
 REJECT(r.actors[1],NULL);REJECT(r.actors[0],NULL);REJECT(r.r237_frame_time_root,6);
 r.r243_controller_main[4]=*o;assert(!CALL);
 r.r243_controller_main[4].used=0;
 /* A level thread changes its receiver inside a nested method call.
  * Only the live ExitProne invocation can use the actor's current gait. */
 {
  Task ext={0};
  GscActorAnimationRequest exit=q,expected;
  TestLease ex={&r,0};
  MapValidationInput pin={&ex,&exit,actor_animation_current,&ex};
  Frame*f=ext.frames+1;
  ext.serial=123;ext.status=TASK_READY;ext.depth=2;ext.initial_self.kind=V_LEVEL;
  memcpy(&ext.map_certificate,&map,sizeof(map));
  f->fn=19;f->pc=2;f->allocation=33;f->self.kind=V_ENTITY;f->self.entity=q.entity;
  ex.task=&ext;ex.serial=ext.serial;ex.entity=q.entity;
  exit.method=GSC_ACTOR_ANIMATION_EXIT_PRONE;exit.scalar_bits[0]=0x3f000000u;expected=exit;
  pin.expected=&expected;pin.borrowed=&exit.entity;pin.serial=9;pin.program=71;
  pin.depth=2;pin.fn=19;pin.pc=2;
  r.actors[2]=r.executing_task=&ext;r.task_count=3;mapValidationInput=&pin;o->last_frame=475;
#define LEVEL_EXIT R243MapPathResume(&r,&exit,actor_animation_current,&ex,9,4,476,o->ordinary_source,475,map)
#define STALE(x,bad) do{unsigned char copy[sizeof(x)];memcpy(copy,&(x),sizeof(x)); \
  (x)=(bad);assert(!LEVEL_EXIT);memcpy(&(x),copy,sizeof(x));assert(LEVEL_EXIT);}while(0)
  for(int i=-1;i<=96;i++){
   o->ordinary_source=i;assert(LEVEL_EXIT==(i>=1&&i<=3));
  }
  o->ordinary_source=2;
  assert(LEVEL_EXIT);
  STALE(pin.borrowed,&expected.entity);STALE(pin.expected,&exit);STALE(expected.scalar_bits[0],0);
  STALE(pin.program,70);STALE(pin.serial,8);STALE(pin.depth,1);STALE(pin.pc,3);STALE(pin.fn,18);
  STALE(ex.task,&child);STALE(ex.serial,124);STALE(ex.entity.slot,12);STALE(ex.faceStep,1);
  STALE(ex.flagged_all,1);STALE(ext.initial_self.kind,V_ENTITY);STALE(ext.map_certificate.receipt,6);
  STALE(ext.certificate.serial,9);STALE(ext.host_entry_pins,1);STALE(ext.r237_enqueued,1);
  STALE(ext.retained_owner_refs,1);STALE(ext.context_retired,1);STALE(ext.status,TASK_SLEEP);
  STALE(f->allocation,0);STALE(f->self.kind,V_LEVEL);STALE(f->self.entity.generation,4);
  STALE(o->last_frame,474);STALE(o->resumed_generation,1);STALE(o->sequence_end_receipt,1);
  STALE(o->death_endon_receipt,1);STALE(parent.initial_self.entity.epoch,9);
  STALE(parent.host_entry_pins,1);STALE(parent.status,TASK_DEAD);STALE(parent.depth,0);
  exit.method=expected.method=0;assert(!LEVEL_EXIT);
  exit.method=expected.method=GSC_ACTOR_ANIMATION_EXIT_PRONE;
  assert(!R243MapPathResume(&r,&exit,actor_animation_current,&ex,9,4,476,2,474,map));
  assert(!r243_map_path_resume_owner(&r,&exit.entity,23800,7,9,9,4,476,2,475,map,0,NULL));
  assert(!r243_map_path_resume_owner(&r,&q.entity,23800,7,9,9,4,476,2,475,map,0,&exit));
  parent.status=TASK_DEAD;parent.depth=0;assert(LEVEL_EXIT);STALE(child.context_retired,1);
  assert(!ext.map_path_main&&!ext.retained_owner_refs&&parent.retained_owner_refs==1);
  /* A spawner's thread can call ExitProne on another actor. Its
   * original self still owns the caller and the gait owns the target. */
  parent.status=TASK_SLEEP;parent.depth=1;
  ext.initial_self.kind=V_ENTITY;ext.initial_self.entity=(Ref){8,24,2};
  ext.certificate.owner=ext.initial_self.entity;ext.certificate.serial=45;ext.certificate.current=valid;
  ext.frames[0].self.kind=V_ENTITY;ext.frames[0].self.entity=ext.initial_self.entity;
  ext.frames[0].allocation=21;
  assert(LEVEL_EXIT);
  STALE(ext.certificate.current,NULL);STALE(ext.certificate.serial,0);
  STALE(ext.certificate.owner.generation,3);STALE(ext.certificate.owner.slot,11);
  STALE(ext.initial_self.entity.epoch,9);STALE(ext.initial_self.kind,V_LEVEL);
  STALE(ext.frames[0].self.kind,V_LEVEL);STALE(ext.frames[0].self.entity.slot,14);
  STALE(ext.frames[0].allocation,0);STALE(ext.returned_body.serial,45);
  STALE(ext.map_certificate.receipt,6);STALE(ext.map_path_main,child.serial);
  STALE(pin.serial,45);STALE(f->self.entity.slot,24);STALE(parent.initial_self.entity.slot,24);
  STALE(o->last_frame,474);STALE(o->selection,3);STALE(o->actor_serial,45);
  ext.frames[0].self.entity=ext.certificate.owner=ext.initial_self.entity=q.entity;
  assert(!LEVEL_EXIT);
  ext.frames[0].self.entity=ext.certificate.owner=ext.initial_self.entity=(Ref){7,24,2};
  assert(!LEVEL_EXIT);
  puts("PASS independent entity thread calling ExitProne on the selected movement actor");
  parent.status=TASK_SLEEP;parent.depth=1;o->last_frame=472;
  r.executing_task=&child;r.actors[2]=NULL;mapValidationInput=&m;assert(CALL);
#undef STALE
#undef LEVEL_EXIT
 }
 parent.status=TASK_DEAD;parent.depth=0;r.task_count=3;
 assert(CALL&&r243_map_returned_main(&r,&parent,5));
 /* A returned root and its executing child have distinct task receipts. */
 {
  GscStringCastValue v={1,"stand"};
  GscSession s={0};
  s.runtime=&r;s.busy=s.actor_bootstrap_enabled=s.r243_controller_enabled=s.r237_frame_buckets_enabled=1;
  s.actor_construct_complete=s.actor_cache_ready=s.script_roots_ready=s.actor_cache_program=s.script_roots_program=1;
  s.view.state=GSC_SESSION_RUNNING;s.view.session_id=27;s.view.logical_ms=23800;
  s.actor_bootstrap.fields=(GscEntityFieldHost){&s,pose_callback};s.actor_bootstrap.map_certificate=map;
  child.frames[0].allocation=5;child.frames[0].self.kind=V_ENTITY;child.frames[0].self.entity=q.entity;
  r.entity_fields=(GscEntityFieldHost){&s,copied_session_write};
#define POSE(n) r243_pose_field_call(&r,&q.entity,n,&v,NULL,0)
#define NO_POSE(x,y) do{unsigned char orig[sizeof(x)];memcpy(orig,&(x),sizeof(x)); \
  (x)=(y);assert(!POSE("anim_pose"));memcpy(&(x),orig,sizeof(x));assert(POSE("anim_pose"));}while(0)
  assert(!POSE("anim_pose"));r.entity_field_busy=1;assert(!POSE("anim_pose"));r.entity_method_busy=0;
  assert(POSE("anim_pose")&&!CALL);
  assert(!POSE("anim_movement")&&!POSE("anim_alertness")&&!POSE("not_pose"));
  assert(!r243PoseField&&!sessionActorFieldWrite&&!pose_callback(&s,&q.entity,"anim_pose",&v,NULL,0));
  assert(!session_actor_write(&s,&q.entity,"anim_pose",&v,NULL,0));
  NO_POSE(r.entity_field_busy,0);NO_POSE(r.executing_task,NULL);NO_POSE(r.actors[1],NULL);
  NO_POSE(parent.retained_owner_refs,0);NO_POSE(parent.serial,321);NO_POSE(parent.depth,1);
  NO_POSE(child.frames[0].self.kind,0);NO_POSE(child.frames[0].self.entity.generation,77);
  NO_POSE(child.frames[0].allocation,0);
  NO_POSE(child.map_path_main,0);NO_POSE(child.context_retired,1);NO_POSE(child.status,TASK_EVENT);
  NO_POSE(child.certificate.serial,0);NO_POSE(child.map_certificate.current,other);NO_POSE(child.depth,0);
  NO_POSE(q.entity.generation,5);NO_POSE(o->selection,7);NO_POSE(o->last_frame,473);
  NO_POSE(r.r237_frame_generation,475);NO_POSE(r.r243_controller_busy,1);NO_POSE(r.r243_actor_script_scope,1);
  NO_POSE(r.advancing,0);NO_POSE(r.r237_frame_open,0);
  {
   Task saved=parent;
   poseSource=o->ordinary_source=GSC_MAP_PAIN;
   poseSelected=o->last_frame=475;
   assert(POSE("anim_pose")); /* A family callback on a completed prefix. */
   poseRootOnly=1;assert(!POSE("anim_pose"));
   poseSource=o->ordinary_source=GSC_MAP_DEATH;
   assert(!POSE("anim_pose"));
   parent.status=TASK_READY;parent.depth=2;parent.frames[1]=child.frames[0];
   assert(!POSE("anim_pose"));
   r.executing_task=&parent;
   assert(POSE("anim_pose")&&!POSE("anim_movement"));
   NO_POSE(parent.retained_owner_refs,0);NO_POSE(parent.map_path_main,0);
   NO_POSE(o->task,&child);NO_POSE(o->task_serial,child.serial);
   NO_POSE(o->selection,7);NO_POSE(o->ordinary_source,2);
   NO_POSE(parent.frames[1].self.entity.generation,77);NO_POSE(parent.certificate.serial,0);
   NO_POSE(r.r237_frame_open,0);NO_POSE(r.r243_controller_busy,1);
   NO_POSE(parent.status,TASK_EVENT);NO_POSE(parent.context_retired,1);
   poseSelected=o->last_frame=474;assert(!POSE("anim_pose"));
   poseSelected=o->last_frame=476;assert(!POSE("anim_pose"));
   poseSelected=o->last_frame=475;
   NO_POSE(poseRootOnly,0);
   poseSource=o->ordinary_source=GSC_MAP_PAIN;
   assert(POSE("anim_pose")&&!POSE("anim_movement"));
   NO_POSE(poseRootOnly,2);NO_POSE(parent.retained_owner_refs,0);
   NO_POSE(parent.map_path_main,0);NO_POSE(o->task_serial,child.serial);
   NO_POSE(o->selection,7);NO_POSE(o->ordinary_source,GSC_MAP_DEATH);
   NO_POSE(parent.frames[1].self.entity.generation,77);NO_POSE(parent.certificate.serial,0);
   NO_POSE(r.r237_frame_open,0);NO_POSE(parent.context_retired,1);
   poseSelected=o->last_frame=474;assert(!POSE("anim_pose"));
   poseSelected=o->last_frame=476;assert(!POSE("anim_pose"));
   poseSelected=o->last_frame=475;
   for(int movement=1;movement<=3;movement++){
    poseSource=o->ordinary_source=movement;
    assert(POSE("anim_pose"));
    NO_POSE(parent.retained_owner_refs,0);NO_POSE(parent.frames[1].self.entity.generation,77);
    r.executing_task=&child;assert(!POSE("anim_pose"));r.executing_task=&parent;
   }
   poseSource=o->ordinary_source=GSC_MAP_COMBAT;
   assert(!POSE("anim_pose"));poseRootOnly=0;
   assert(POSE("anim_pose")&&!POSE("anim_movement"));
   NO_POSE(parent.retained_owner_refs,0);NO_POSE(o->task_serial,child.serial);
   NO_POSE(parent.frames[1].self.entity.generation,77);NO_POSE(o->ordinary_source,GSC_MAP_PAIN);
   NO_POSE(parent.context_retired,1);NO_POSE(o->selection,7);NO_POSE(poseRootOnly,2);
   r.executing_task=&child;assert(POSE("anim_pose")&&!POSE("anim_movement"));
   NO_POSE(child.map_path_main,0);NO_POSE(child.retained_owner_refs,1);NO_POSE(child.context_retired,1);
   NO_POSE(o->task_serial,child.serial);NO_POSE(parent.retained_owner_refs,0);
   r.executing_task=&parent;poseRootOnly=1;
   poseSource=o->ordinary_source=GSC_MAP_REACQUIRE;
   assert(POSE("anim_pose")&&!POSE("anim_movement"));
   NO_POSE(parent.retained_owner_refs,0);NO_POSE(o->task_serial,child.serial);
   NO_POSE(parent.frames[1].self.entity.generation,77);NO_POSE(o->ordinary_source,GSC_MAP_PAIN);
   NO_POSE(parent.context_retired,1);NO_POSE(o->selection,7);NO_POSE(poseRootOnly,2);
   r.executing_task=&child;assert(!POSE("anim_pose"));r.executing_task=&parent;
   poseRootOnly=0;
   poseSource=o->ordinary_source=2;poseSelected=o->last_frame=472;
   parent=saved;r.executing_task=&child;
   assert(POSE("anim_pose")&&!r243PoseField&&!sessionActorFieldWrite);
   puts("PASS retained death MAIN pose from the running root only");
  }
  r.entity_field_busy=0;r.entity_method_busy=1;assert(CALL&&!POSE("anim_pose"));
  assert(!r243PoseField&&!sessionActorFieldWrite);r.entity_fields=(GscEntityFieldHost){0};
#undef NO_POSE
#undef POSE
  puts("PASS pending pose provenance through original VM and Session callbacks, stale frames and foreign tasks");
 }
 assert(!r243_map_returned_main(&r,&parent,4));
 {
  Task waiter=child,otherChild=child;
  R243MapEndon endons[2];
  otherChild.serial=103;otherChild.status=TASK_SLEEP;
  r.actors[2]=&otherChild;
  child.endon_count=child.kill=1;
  child.r237_enqueued=1;child.r237_insertion=3;child.wake_ms=177;
  child.r243_time_root_incarnation=5;
  assert(r243_map_collect_endons(&r,&parent,&q.entity,NULL,0)==1);
  otherChild.endon_count=otherChild.kill=1;
  assert(!r243_map_collect_endons(&r,&parent,&q.entity,endons,1));
  otherChild.host_entry_pins=1;assert(!r243_map_collect_endons(&r,&parent,&q.entity,NULL,0));
  otherChild.host_entry_pins=0;otherChild.map_path_main++;
  assert(r243_map_collect_endons(&r,&parent,&q.entity,NULL,0)==1);
  otherChild.map_path_main--;otherChild.certificate.current=other;
  assert(!r243_map_collect_endons(&r,&parent,&q.entity,NULL,0));
  otherChild.certificate.current=child.certificate.current;
  assert(r243_map_collect_endons(&r,&parent,&q.entity,endons,2)==2);
  assert(!r243_map_endons_retired(&r,endons,2));
  child.status=otherChild.status=TASK_DEAD;
  child.context_retired=otherChild.context_retired=1;
  child.endon_count=otherChild.endon_count=child.depth=otherChild.depth=0;
  assert(r243_map_endons_retired(&r,endons,2));
  child.wake_ms++;assert(!r243_map_endons_retired(&r,endons,2));child.wake_ms--;
  otherChild.serial++;assert(!r243_map_endons_retired(&r,endons,2));
  r.actors[2]=NULL;child=waiter;
  puts("PASS returned MAIN children, shared kill, retained queue and reused slots");
 }
 REJECT(parent.depth,1);REJECT(parent.context_retired,1);REJECT(parent.host_entry_pins,1);
 REJECT(child.depth,0);REJECT(child.serial,parent.serial);REJECT(child.map_path_main,9);
 REJECT(child.context_retired,1);REJECT(child.map_certificate.receipt,17);
 REJECT(child.certificate.current,other);REJECT(child.initial_self.entity.epoch,9);
 child.status=TASK_SLEEP;assert(r243_map_returned_main(&r,&parent,5)&&!CALL);
 child.status=TASK_EVENT;assert(r243_map_returned_main(&r,&parent,5)&&!CALL);
 child.status=TASK_DEAD;assert(!r243_map_returned_main(&r,&parent,5)&&!CALL);
 {
  Task otherChild=child;otherChild.serial=105;otherChild.status=TASK_EVENT;
  otherChild.retained_owner_refs=1;r.actors[2]=&otherChild;
  assert(!r243_map_returned_main(&r,&parent,5));
  otherChild.retained_owner_refs=0;assert(r243_map_returned_main(&r,&parent,5));
  otherChild.context_retired=1;assert(!r243_map_returned_main(&r,&parent,5));
  r.actors[2]=NULL;
 }
 parent.depth=1;parent.status=TASK_READY;r.executing_task=&parent;assert(CALL);
 {
  R243ControllerLease l2={{7,9,q.entity,5},23800,map};
  R243MainCapture c={0};
  c.lease=&l2;c.owner=o;c.claimed_task=&parent;c.claimed_serial=parent.serial;
  c.claimed_receipt=o->receipt;c.armed=c.claimed=1;
  c.selection.selection_serial=o->selection;c.selection.source_changed=1;
  c.selection.certificate=o->certificate;
  c.ordinary_source=o->ordinary_source=5;o->last_frame=0;c.owner_seal=*o;
  r.r243_controller_capture=&c;r.r237_frame_open=0;
  r.executing_task=&child;child.status=TASK_READY;child.host_entry_pins=1;
  parent.depth=0;parent.status=TASK_DEAD;
#undef CALL
#define CALL (r243_map_drain_command(&r,&c))
  assert(CALL);
  REJECT(c.claimed,0);REJECT(c.armed,0);REJECT(c.pending,&parent);REJECT(c.running,&child);
  REJECT(c.runningSerial,12);REJECT(c.claimed_serial,17);REJECT(c.claimed_receipt,0);
  REJECT(c.owner_seal.receipt,1);REJECT(c.selection.source_changed,0);REJECT(c.selection.selection_serial,3);
  REJECT(c.selection.certificate.serial,12);REJECT(c.ordinary_source,1);
  REJECT(o->task_serial,0);REJECT(c.claimed_task,&child);REJECT(parent.retained_owner_refs,2);
  REJECT(parent.host_entry_pins,1);REJECT(child.map_path_main,0);REJECT(child.depth,0);
  REJECT(child.initial_self.entity.epoch,0);REJECT(child.status,TASK_EVENT);
  REJECT(r.entity_entry_depth,1);REJECT(r.bucket,23749);REJECT(r.bucket,23800);
  REJECT(r.advancing,0);REJECT(l2.q.actor_serial,2);REJECT(l2.q.entity.slot,14);
  REJECT(l2.map.receipt,0);REJECT(l2.q.runtime_identity,0);
  r.bucket=23799;assert(CALL);
  parent.depth=1;parent.status=TASK_READY;r.executing_task=&parent;assert(CALL);
  puts("PASS closed selection resumed before host time");
 }
 printf("PASS resumed child, root, duplicate owner and %d mutations\n",mutations-before);
 mapValidationInput=NULL;
#undef CALL
#undef REJECT
}
#define CHANGE(x,val) do{ \
 unsigned char saved[sizeof(x)];memcpy(saved,&(x),sizeof(x));(x)=(val);++mutations; \
 assert(!r243_map_path_executing(&r,&root));memcpy(&(x),saved,sizeof(x)); \
 assert(r243_map_path_executing(&r,&root)); \
}while(0)
static void scripted_death_test(void){
 R243ControllerMainOwner owner={0};
 int allowed=0;
 for(unsigned i=0;i<4096;i++){
  uint64_t frame=(i>>10)==0?0:(i>>10)==1?1:(i>>10)==2?123:UINT64_MAX;
  int owned=!!(i&1),mapped=!!(i&2),source=(i&4)?GSC_MAP_DEATH:GSC_MAP_COMBAT;
  owner.ordinary_source=(i&8)?GSC_MAP_COMBAT:0;
  owner.initial_stop=!!(i&16);owner.resumed_generation=(i&32)?frame:0;
  owner.selection=(i&64)?11:0;owner.receipt=(i&128)?7:0;
  owner.last_frame=frame-((i>>8)&3);
  /* Bits 0..2 require owned, map and death. The previous owner must
   * carry neither a movement source, initial stop nor resume grant.
   * Both handles must be present and the gap must be exactly one. */
  int expected=frame>1&&(i&7)==7&&!(i&56)&&(i&192)==192&&((i>>8)&3)==1;
  assert(locomotion_scripted_death(&owner,owned,mapped,source,frame)==expected);
  allowed+=expected;
 }
 assert(allowed==2);puts("PASS scripted death selection, 4096 previous frame and ownership cases");
}
static void custom_frame_test(void){
 cod1ActorScriptedController_t m={4,7};
 assert(GSC_MAP_CUSTOM==19&&ActorCustomPreviousFrame(&m,8)&&ActorCustomPreviousFrame(&m,27));
 assert(!ActorCustomPreviousFrame(&m,6)&&!ActorCustomPreviousFrame(&m,7));
 m.currentSource=GSC_MAP_CUSTOM;
 assert(ActorCustomPreviousFrame(&m,8)&&!ActorCustomPreviousFrame(&m,27));
 assert(!ActorCustomPreviousFrame(&m,7)&&!ActorCustomPreviousFrame(&m,0));
 m.lastSelectionFrame=UINT64_MAX;assert(!ActorCustomPreviousFrame(&m,0));
 m.lastSelectionFrame=0;assert(!ActorCustomPreviousFrame(&m,1));
 m.currentSource=4;assert(!ActorCustomPreviousFrame(&m,10));
 m.currentSource=GSC_MAP_PAIN;m.lastSelectionFrame=7;assert(!ActorCustomPreviousFrame(&m,8));
}
static void custom_status_test(Task root,Task child){
 GscRuntime r={0};
 R243ControllerMainOwner*o=r.r243_controller_main,copy;
 r.map_actor_animations_enabled=1;r.actors[0]=&root;r.actors[1]=&child;r.task_count=2;
 o->used=1;o->ordinary_source=GSC_MAP_CUSTOM;o->receipt=17;o->selection=3;
 o->entity=root.initial_self.entity;o->task=&root;o->task_serial=root.serial;
 memcpy(&o->certificate,&root.certificate,sizeof(o->certificate));
 memcpy(&o->map,&root.map_certificate,sizeof(o->map));
 root.host_entry_pins=0;root.retained_owner_refs=1;root.status=TASK_EVENT;
 child.host_entry_pins=0;child.status=TASK_SLEEP;
 copy=*o;
 /* A note during phase six can run a previous wait up to the next
  * suspension or to completion. The entry status no longer decides. */
#define STATUS() locomotion_custom_status(&r,o,copy.task_serial)
 assert(STATUS()==GSC_ENTITY_ENTRY_WAITING);
 root.status=TASK_SLEEP;assert(STATUS()==GSC_ENTITY_ENTRY_SLEEPING);
 root.status=TASK_READY;assert(!STATUS());
 root.status=TASK_DEAD;assert(!STATUS());root.depth=0;
 assert(STATUS()==GSC_ENTITY_ENTRY_RETURNED);
 child.endon_count=child.kill=1;assert(!STATUS());
 child.kill=0;child.host_entry_pins=1;assert(!STATUS());child.host_entry_pins=0;
 child.status=TASK_DEAD;assert(STATUS()==GSC_ENTITY_ENTRY_RETURNED);
 assert(!locomotion_custom_status(&r,o,copy.task_serial+1));
#define CUSTOM_BAD(x) do{++(x);assert(!STATUS());--(x);assert(STATUS()==GSC_ENTITY_ENTRY_RETURNED);}while(0)
 CUSTOM_BAD(root.serial);CUSTOM_BAD(root.map_path_main);CUSTOM_BAD(root.context_retired);
 CUSTOM_BAD(root.retained_owner_refs);CUSTOM_BAD(root.host_entry_pins);
 CUSTOM_BAD(root.initial_self.entity.generation);CUSTOM_BAD(root.map_certificate.receipt);
 CUSTOM_BAD(root.certificate.serial);CUSTOM_BAD(o->task_serial);CUSTOM_BAD(o->ordinary_source);
#undef CUSTOM_BAD
 r.actors[0]=NULL;assert(!STATUS());r.actors[0]=&root;
 assert(STATUS()==GSC_ENTITY_ENTRY_RETURNED&&!memcmp(&copy,o,sizeof(copy)));
#undef STATUS
}
static void pain_status_test(void){
 unsigned i;
 for(i=0;i<65536;i++){
  GscRuntime r={0};
  Task root={0},child={0};
  R243ControllerMainOwner*o=r.r243_controller_main,copy;
  r.actors[0]=&root;r.actors[1]=&child;r.task_count=2;
  r.map_actor_animations_enabled=!(i&2);
  o->task=&root;o->used=!(i&4);o->initial_stop=!!(i&8);
  o->selection=(i&16)?3:4;o->receipt=!(i&32);
  o->last_frame=(i&64)?8:9;o->ordinary_source=(i&128)?GSC_MAP_COMBAT:GSC_MAP_PAIN;
  o->task_serial=7;root.serial=(i&256)?8:7;root.map_path_main=(i&512)?9:7;
  root.status=TASK_DEAD;root.context_retired=!!(i&2048);
  root.depth=!!(i&4096);root.host_entry_pins=!!(i&8192);
  root.retained_owner_refs=(i&16384)?2:1;
  child.serial=9;child.map_path_main=7;child.status=(i&32768)?TASK_SLEEP:TASK_DEAD;
  copy=*o;
  assert(locomotion_retained_status(&r,o,GSC_MAP_PAIN,(i&1)?0:4,(i&1024)?1:10)==(!i?GSC_MAP_PAIN_ENDED:0));
  int key=GSC_MAP_TRAVERSE_FIRST+(i%32);
  assert(!locomotion_retained_status(&r,o,key,4,10));
  if(!(i&128))o->ordinary_source=key;
  assert(locomotion_retained_status(&r,o,key,(i&1)?0:4,(i&1024)?1:10)==(!i?GSC_MAP_OVERLAY_ENDED:0));
  assert(!locomotion_retained_status(&r,o,key+1,4,10));
  o->ordinary_source=copy.ordinary_source;
  assert(!memcmp(&copy,o,sizeof(copy)));
  if(!i){
   root.status=TASK_EVENT;assert(!locomotion_retained_status(&r,o,GSC_MAP_PAIN,4,10));
   root.depth=1;assert(locomotion_retained_status(&r,o,GSC_MAP_PAIN,4,10)==GSC_MAP_MAIN_RUNNING);
   root.status=TASK_SLEEP;assert(locomotion_retained_status(&r,o,GSC_MAP_PAIN,4,10)==GSC_MAP_MAIN_RUNNING);
   root.status=TASK_READY;assert(!locomotion_retained_status(&r,o,GSC_MAP_PAIN,4,10));
   assert(!r243_map_overlay_finished(&r,&root,GSC_MAP_DEATH));
  }
 }
 puts("PASS 65536 pain and 65536 traversal thread states, exact retained owner and read-only liveness");
}
static void finished_death_test(void){
 unsigned i;
 for(i=0;i<65536;i++){
  GscRuntime r={0};
  Task root={0},child={0};
  R243ControllerMainOwner*o=r.r243_controller_main;
  r.actors[0]=&root;r.actors[1]=&child;r.task_count=2;
  r.map_actor_animations_enabled=!(i&2);
  o->task=&root;o->used=!(i&4);o->initial_stop=!!(i&8);
  o->selection=!(i&16);o->receipt=!(i&32);
  o->last_frame=(i&64)?8:9;o->ordinary_source=(i&128)?GSC_MAP_COMBAT:GSC_MAP_DEATH;
  o->task_serial=7;root.serial=(i&256)?8:7;root.map_path_main=(i&512)?9:7;
  root.status=(i&1024)?TASK_EVENT:TASK_DEAD;root.context_retired=!!(i&2048);
  root.depth=!!(i&4096);root.host_entry_pins=!!(i&8192);
  root.retained_owner_refs=(i&16384)?2:1;
  child.serial=9;child.map_path_main=7;child.status=(i&32768)?TASK_SLEEP:TASK_DEAD;
  assert(locomotion_death_returned(&r,o,!(i&1),GSC_MAP_DEATH,10)==!i);
  assert(!locomotion_death_returned(&r,o,1,GSC_MAP_COMBAT,10));
  assert(!locomotion_death_returned(&r,o,1,GSC_MAP_DEATH,1));
 }
 for(endingFault=0;endingFault<=18;endingFault++){
  GscRuntime r={0};
  Task root={0},child={0};
  R243ControllerMainOwner*o=r.r243_controller_main,empty={0};
  R243ControllerLease lease={0};
  r.map_actor_animations_enabled=1;r.actors[0]=&root;r.actors[1]=&child;r.task_count=2;
  o->used=1;o->ordinary_source=GSC_MAP_DEATH;o->receipt=75;o->selection=84;
  o->last_frame=134;o->task=&root;o->entity=(Ref){3,216,2};
  root.status=child.status=TASK_DEAD;root.retained_owner_refs=1;child.serial=91;
  root.serial=o->task_serial=child.map_path_main=root.map_path_main=89;
  root.r237_insertion=169;root.wake_ms=2400;
  lease.now=r.bucket=6990;lease.r=&r;lease.q.entity=o->entity;
  lease.map.receipt=24;lease.q.frame_generation=135;lease.q.locomotion_source=GSC_MAP_DEATH;
  r.event_payloads_enabled=endingFault!=14;r.endon_enabled=endingFault!=15;
  r.r237_frame_buckets_enabled=endingFault!=16;r.r237_frame_open=endingFault==17;
  if(endingFault==18)r.executing_task=&child;
  notified=0;
  assert(locomotion_end_death(&lease,o)==!endingFault);
  assert(notified==(endingFault<14));
  assert(root.retained_owner_refs==!!endingFault);
  if(!endingFault){
   assert(!memcmp(o,&empty,sizeof(empty))&&root.r237_insertion==169&&root.wake_ms==2400);
   assert(!locomotion_death_returned(&r,o,1,GSC_MAP_DEATH,135));
  }else assert(o->used);
 }
 puts("PASS completed death MAIN, 65536 lifetime cases and 19 notification outcomes");
}
static void death_endon_test(Task root,Task child){
 unsigned i;
 for(i=0;i<23;i++){
  GscRuntime r={0};
  Task t=root,a=child,b=child,first,last;
  R243ControllerLease lease={0};
  R243ControllerMainOwner*o=r.r243_controller_main;
  t.host_entry_pins=t.depth=0;t.status=TASK_DEAD;t.retained_owner_refs=1;
  a.host_entry_pins=0;a.status=TASK_EVENT;a.event_scope=EVENT_ENTITY;
  a.endon_count=2;a.endon[1].scope=EVENT_ENTITY;
  a.endon[1].owner=a.event_owner=a.initial_self.entity;
  memcpy(a.event,"one",sizeof("one"));memcpy(a.endon[1].event,"death",sizeof("death"));
  b=a;b.serial++;memcpy(b.event,"two",sizeof("two"));
  r.task_count=3;r.actors[0]=&t;r.actors[1]=&a;r.actors[2]=&b;
  r.map_actor_animations_enabled=r.endon_enabled=r.event_payloads_enabled=r.r237_frame_buckets_enabled=1;
  r.bucket=23750;
  o->task=&t;o->task_serial=t.serial;o->used=1;o->ordinary_source=GSC_MAP_DEATH;
  o->entity=t.initial_self.entity;o->selection=3;o->receipt=71;o->last_frame=134;
  lease.r=&r;lease.now=r.bucket;lease.time_root=5;lease.q.entity=o->entity;
  lease.map.receipt=24;lease.q.frame_generation=135;lease.q.locomotion_source=GSC_MAP_DEATH;
  endingFault=notified=0;
  switch(i){
  case 0:break;
  case 1:b.status=TASK_SLEEP;break;
  case 2:b.status=TASK_READY;b.r237_enqueued=1;break;
  case 3:b.map_path_main++;b.endon_count=0;break;
  case 4:b.status=TASK_DEAD;b.endon_count=0;break;
  case 5:endingFault=19;break;
  case 6:b.endon_count=0;break;
  case 7:b.endon[1].owner.epoch++;break;
  case 8:b.endon[1].owner.generation++;break;
  case 9:b.endon[1].owner.slot++;break;
  case 10:b.endon[1].scope=0;break;
  case 11:memcpy(b.endon[1].event,"other",sizeof("other"));break;
  case 12:b.certificate.current=other;break;
  case 13:b.map_certificate.receipt++;break;
  case 14:b.initial_self.entity.generation++;break;
  case 15:b.host_entry_pins=1;break;
  case 16:b.retained_owner_refs=1;break;
  case 17:b.depth=0;break;
  case 18:b.serial=t.serial;break;
  case 19:b.context_retired=1;break;
  case 20:o->entity.slot++;break;
  case 21:r.endon_enabled=0;break;
  case 22:r.actors[2]=NULL;break;
  }
  first=a;last=b;
  assert(locomotion_death_returned(&r,o,1,GSC_MAP_DEATH,135)==(i<=5));
  assert(locomotion_end_death(&lease,o)==(i<5));
  assert(notified==(i<=5)&&t.retained_owner_refs==(i>=5)&&o->used==(i>=5));
  assert(!memcmp(&a,&first,sizeof(a))&&(i==5||!memcmp(&b,&last,sizeof(b))));
 }
 endingFault=notified=0;
 puts("PASS death subscribers before body transfer, unrelated tasks, stale endons and failed revalidation");
}
static int replacement_current(void*p){ return p!=NULL; }
static void custom_resume_test(Task root,Task child){
 /* The closed-frame grant survives phase 0, and is consumed together
  * with the old reference only by a successful phase 1. */
 for(unsigned i=0;i<18;i++){
  GscRuntime r={0};
  Task t=root,u=child;
  R243ControllerLease lease={0};
  R243ControllerMainOwner*o=r.r243_controller_main;
  R243MainReplacement x={0};
  endingFault=notified=0;
  t.status=TASK_DEAD;t.depth=t.host_entry_pins=0;t.retained_owner_refs=1;
  u.status=TASK_EVENT;u.host_entry_pins=0;u.endon_count=1;
  r.actors[0]=&t;r.actors[1]=&u;r.task_count=2;
  r.map_actor_animations_enabled=r.endon_enabled=r.event_payloads_enabled=r.r237_frame_buckets_enabled=1;
  r.bucket=1550;
  o->task=&t;o->task_serial=t.serial;o->used=1;o->ordinary_source=GSC_MAP_CUSTOM;
  o->entity=t.initial_self.entity;o->selection=3;o->receipt=71;
  memcpy(&o->certificate,&t.certificate,sizeof(o->certificate));
  memcpy(&o->map,&t.map_certificate,sizeof(o->map));
  lease.r=&r;lease.now=r.bucket;lease.time_root=5;lease.q.entity=o->entity;
  lease.q.frame_generation=o->resumed_generation=o->last_frame=32;
  lease.q.locomotion_source=1;
  switch(i){
  case 0:break;
  case 1:lease.q.locomotion_source=2;break;
  case 2:lease.q.locomotion_source=GSC_MAP_COMBAT;break;
  case 3:lease.q.frame_generation++;break;
  case 4:o->last_frame--;break;
  case 5:o->resumed_generation--;break;
  case 6:lease.q.locomotion_source=GSC_MAP_CUSTOM;break;
  case 7:lease.q.locomotion_source=GSC_MAP_PAIN;break;
  case 8:lease.q.locomotion_source=GSC_MAP_DEATH;break;
  case 9:lease.q.locomotion_source=GSC_MAP_TRAVERSE_FIRST;break;
  case 10:lease.q.locomotion_source=GSC_MAP_TURRET_FIRST;break;
  case 11:u.kill=1;break;
  case 12:t.retained_owner_refs=2;break;
  case 13:t.serial++;break;
  case 14:endingFault=1;break;
  case 15:endingFault=3;break;
  case 16:endingFault=5;break;
  case 17:endingFault=20;break;
  }
  int expected=i<3||i>=14;
  assert(locomotion_custom_resume(&r,o,lease.q.locomotion_source,lease.q.frame_generation)==expected);
  x.owner=o;x.lease=&lease;x.seal=*o;
  assert(r243_replace_main(&x,0,3,replacement_current,&r)==expected);
  assert(!notified&&o->used&&t.retained_owner_refs);
  if(expected){
   assert(r243_replace_main(&x,1,3,replacement_current,&r)==(i<3));
   assert(notified==1);
   if(i<3){
    assert(!o->used&&!t.retained_owner_refs&&x.next==2);
    assert(!locomotion_custom_resume(&r,o,lease.q.locomotion_source,lease.q.frame_generation));
    assert(!r243_replace_main(&x,1,3,replacement_current,&r)&&notified==1);
   }else assert(o->used&&t.retained_owner_refs==1);
  }
 }
 endingFault=notified=0;
 puts("PASS same-frame custom MAIN replacement, stale dispatch and post-notify changes");
}
static void overlay_replacement_test(Task root,Task child,int source){
 unsigned i;
 for(i=0;i<16;++i){
  GscRuntime r={0};
  Task t=root,later=child,copy;
  R243ControllerLease lease={0};
  R243ControllerMainOwner*o=r.r243_controller_main;
  R243MainReplacement x={0};
  endingFault=notified=0;
  t.status=TASK_DEAD;t.depth=t.host_entry_pins=0;t.retained_owner_refs=1;
  later.status=TASK_EVENT;later.host_entry_pins=0;later.endon_count=2;
  later.wake_ms=177;later.r237_insertion=3;later.r243_time_root_incarnation=5;
  r.actors[0]=&t;r.actors[1]=&later;r.task_count=2;
  r.map_actor_animations_enabled=r.endon_enabled=r.event_payloads_enabled=r.r237_frame_buckets_enabled=1;
  r.bucket=23750;
  o->task=&t;o->task_serial=t.serial;o->used=1;o->ordinary_source=source;
  o->entity=t.initial_self.entity;o->selection=3;o->receipt=71;
  lease.r=&r;lease.now=r.bucket;lease.time_root=5;lease.q.entity=o->entity;
  switch(i){
  case 0:later.status=TASK_DEAD;break;
  case 1:break;
  case 2:later.status=TASK_SLEEP;break;
  case 3:later.status=TASK_READY;break;
  case 4:later.host_entry_pins=1;break;
  case 5:later.certificate.current=other;break;
  case 6:later.initial_self.entity.generation++;break;
  case 7:later.retained_owner_refs=1;break;
  case 8:later.serial=t.serial;break;
  case 9:later.depth=0;break;
  case 10:later.context_retired=1;break;
  case 11:t.retained_owner_refs=2;break;
  case 12:o->ordinary_source=GSC_MAP_COMBAT;break;
  case 13:later.kill=1;break;
  case 14:endingFault=1;break;
  case 15:endingFault=5;break;
  }
  copy=later;
  x.owner=o;x.lease=&lease;x.seal=*o;
  assert(r243_replace_main(&x,0,3,replacement_current,&r)==(i<4||i>=13));
  if(!x.failed){
   assert(x.next==1&&!notified&&t.retained_owner_refs==1);
   assert(r243_replace_main(&x,1,3,replacement_current,&r)==(i<4));
   assert(notified==1);
   if(i<4)assert(x.next==2&&!o->used&&!t.retained_owner_refs);
   else assert(o->used&&t.retained_owner_refs);
  }else assert(o->used&&!notified&&t.retained_owner_refs);
  assert(!memcmp(&copy,&later,sizeof(copy)));
 }
 endingFault=notified=0;
 printf("PASS completed MAIN %d, independent waiters, endon retirement and stale task owners\n",source);
}
static void custom_endon_test(Task root,Task child){
 for(int direct=0;direct<2;++direct)for(int sleep=0;sleep<2;++sleep)for(int i=0;i<78;++i){
  GscRuntime r={0};Task t=root,later=child,sibling;
  R243ControllerLease lease={0};R243MainReplacement x={0};
  R243ControllerMainOwner*o=r.r243_controller_main;
  Ref source=t.initial_self.entity;
  endingFault=notified=0;
  r.actors[0]=&t;r.actors[1]=&later;r.task_count=2;r.array_token=63;
  r.r243_controller_enabled=r.map_actor_animations_enabled=r.endon_enabled=1;
  r.event_payloads_enabled=r.r237_frame_buckets_enabled=1;
  t.host_entry_pins=0;t.retained_owner_refs=1;t.status=TASK_EVENT;t.depth=3;
  t.frames[0].fn=14;t.event_scope=EVENT_ENTITY;t.event_owner=source;strcpy(t.event,"rechamberdone");
  later.status=TASK_EVENT;later.host_entry_pins=0;later.endon_count=1;
  o->task=&t;o->task_serial=t.serial;o->used=1;o->entity=source;
  o->ordinary_source=GSC_MAP_CUSTOM;o->custom=(GscActorCallable){71,63,5,14};
  o->selection=3;o->receipt=71;o->last_frame=238;o->runtime=63;
  memcpy(&o->certificate,&t.certificate,sizeof(o->certificate));
  memcpy(&o->map,&t.map_certificate,sizeof(o->map));
  lease.r=&r;lease.now=r.bucket=23750;lease.time_root=5;lease.q.entity=source;
  lease.map=o->map;lease.q.frame_generation=r.r237_frame_generation=239;lease.q.runtime_identity=63;
  lease.q.actor_serial=o->actor_serial=o->certificate.serial;lease.q.custom=o->custom;
  if(sleep){
   /* The same subscription may fire while the custom root is between
    * waits on a time bucket. No event owner is retained during sleep. */
   t.status=TASK_SLEEP;t.depth=2;t.event[0]=0;t.event_scope=EVENT_LEVEL;t.event_owner=(Ref){0};
   t.r237_enqueued=1;t.r237_insertion=3;t.wake_ms=r.bucket+50;
   t.r243_time_root_incarnation=r.r237_frame_time_root=5;
   if(!i){
    for(int bad=0;bad<10;bad++){
     Task saved=t;
     switch(bad){
      case 0:t.r237_enqueued=0;break;
      case 1:t.r237_insertion=0;break;
      case 2:t.wake_ms=r.bucket-1;break;
      case 3:t.wake_ms=0x1000000;break;
      case 4:t.r243_time_root_incarnation++;break;
      case 5:t.r243_time_root_incarnation=r.r237_frame_time_root=6;break;
      case 6:t.event_owner.epoch=1;break;
      case 7:t.event_owner.generation=1;break;
      case 8:t.status=TASK_READY;break;
      case 9:r.r237_frame_buckets_enabled=0;break;
     }
     endon_map_scripted_sequence(&r,&t,&source,"end_sequence");
     assert(!o->sequence_end_receipt);
     t=saved;r.r237_frame_time_root=5;r.r237_frame_buckets_enabled=1;
    }
   }
  }
  switch(i){
   case 1:source.generation++;break;
   case 2:t.event_owner.slot++;break;
   case 3:t.event_scope=sleep?EVENT_ENTITY:EVENT_LEVEL;break;
   case 4:t.event[0]=sleep?'x':0;break;
   case 5:--t.map_path_main;break;
   case 6:t.status=sleep?TASK_EVENT:TASK_SLEEP;break;
   case 7:t.context_retired=1;break;
   case 8:t.host_entry_pins=1;break;
   case 9:t.retained_owner_refs=2;break;
   case 10:o->ordinary_source=GSC_MAP_PAIN;break;
   case 11:o->custom.program++;break;
   case 12:o->custom.module++;break;
   case 13:o->custom.runtime++;break;
   case 14:t.frames[0].fn++;break;
   case 15:o->resumed_generation=238;break;
   case 16:o->task_serial++;break;
   case 17:o->death_endon_receipt=71;break;
   case 18:t.map_path_main=0;strcpy(t.event,"killanimscript");break;
  }
  endon_map_scripted_sequence(&r,&t,&source,i==19?"killanimscript":"end_sequence");
  assert(o->sequence_end_receipt==((i==0||i>19)?71:0));
  if(i>=1&&i<=19)continue;
  assert(!locomotion_custom_status(&r,o,t.serial));
  t.status=TASK_DEAD;t.context_retired=1;t.depth=t.endon_count=0;
  t.event[0]=0;t.event_scope=EVENT_LEVEL;t.event_owner=(Ref){0};
  assert(!r243_map_overlay_finished(&r,&t,GSC_MAP_CUSTOM));
  assert(!r243_scripted_sequence_ended(&lease,o,0));
  switch(i){
   case 20:t.depth++;break;
   case 21:t.serial++;break;
   case 22:t.endon_count++;break;
   case 23:t.map_certificate.receipt++;break;
   case 24:t.certificate.owner.slot++;break;
   case 25:t.initial_self.entity.generation++;break;
   case 26:o->last_frame--;break;
   case 27:o->sequence_end_receipt++;break;
   case 28:o->death_endon_receipt=71;break;
   case 29:o->custom.function++;break;
   case 30:later.context_retired=1;break;
   case 31:later.certificate.current=other;break;
   case 32:r.actors[0]=NULL;break;
   case 33:t.context_retired=0;break;
   case 34:r.endon_enabled=0;break;
   case 35:o->sequence_end_receipt=0;break;
   case 36:t.event[0]='x';break;
   case 37:t.event_scope=EVENT_ENTITY;break;
   case 38:r.r237_frame_generation++;break;
   case 39:later.host_entry_pins++;break;
   case 40:t.map_path_main=0;break;
  }
  if(i>=60){
   later.kill=1;endingFault=i-35;later.event_owner=source;later.event_scope=EVENT_ENTITY;
   strcpy(later.event,"rechamberanim");
  }
  if(i>=74){
   sibling=later;sibling.serial++;
   sibling.kill=i==75||i==76;
   if(sibling.kill){sibling.status=TASK_SLEEP;sibling.event[0]=0;sibling.event_scope=EVENT_LEVEL;}
   else strcpy(sibling.event,i==74?"killanimscript":"stop EyesAtEnemy");
   r.actors[2]=&sibling;r.task_count=3;
  }
  assert(locomotion_custom_status(&r,o,t.serial)==((i==0||i>40)?GSC_ENTITY_ENTRY_RETURNED:0));
  if(i>=20&&i<=40){
   lease.q.custom=(GscActorCallable){0};
   assert(!r243_sequence_release(&lease,o,NULL));
   continue;
  }
  assert(!locomotion_custom_resume(&r,o,1,239)&&!r243_sequence_release(&lease,o,NULL));
  if(direct){
   /* Scripted entry has no ordinary source, resumed frame or callable. */
   lease.q.custom=(GscActorCallable){0};
   assert(r243_sequence_release(&lease,o,NULL));
  }else{
   o->resumed_generation=o->last_frame=239;lease.q.locomotion_source=1;
   assert(locomotion_custom_resume(&r,o,1,239));
   assert(!r243_custom_sequence_ended(&r,o,239,0,NULL));
  }
  switch(i){
   case 41:lease.q.locomotion_source=GSC_MAP_DEATH;break;
   case 42:o->resumed_generation=238;break;
   case 43:lease.q.locomotion_source=GSC_MAP_PAIN;break;
   case 44:lease.q.frame_generation++;break;
   case 45:lease.q.runtime_identity++;break;
   case 46:lease.q.actor_serial++;break;
   case 47:lease.q.entity.epoch++;break;
   case 48:lease.q.custom.function++;break;
   case 49:lease.map.receipt++;break;
   case 50:t.retained_owner_refs++;break;
   case 51:t.host_entry_pins++;break;
   case 52:lease.q.locomotion_source=GSC_MAP_CUSTOM;break;
   case 53:endingFault=24;break;
   case 54:endingFault=4;break;
   case 55:endingFault=5;break;
   case 56:endingFault=22;break;
   case 57:endingFault=20;break;
   case 58:endingFault=21;break;
   case 59:endingFault=1;break;
  }
  x.lease=&lease;x.owner=o;x.seal=*o;
  assert(r243_replace_main(&x,0,3,replacement_current,&r)==(i==0||i>=53));
  assert(!notified&&o->used&&t.retained_owner_refs==(i==50?2:1));
  if(i==0||i>=53){
   const int ok=i==0||i==60||i==74||i==75||i==77;
   assert(r243_replace_main(&x,1,3,replacement_current,&r)==ok);
   assert(notified==1&&o->used==!ok&&t.retained_owner_refs==!ok);
   assert(t.context_retired==1&&t.status==TASK_DEAD);
   if(i<60)assert(later.status==TASK_EVENT);
   if(i==60||i>=74)assert(later.status==TASK_DEAD&&later.context_retired&&!later.endon_count);
   if(i==74)assert(sibling.status==TASK_READY&&sibling.r237_enqueued&&sibling.wake_ms==r.bucket);
   if(i==75)assert(sibling.status==TASK_DEAD&&sibling.context_retired&&!sibling.endon_count);
   if(i==77)assert(sibling.status==TASK_EVENT&&!sibling.context_retired);
   assert(!r243_replace_main(&x,1,3,replacement_current,&r));
  }
 }
 endingFault=notified=0;
 puts("PASS custom cancellation: 78 event, 78 timed and 10 stale cases for resumed and direct scripted selection");
}
static void scripted_endon_test(Task root){
 for(int direct=0;direct<=1;direct++)
 for(int i=0;i<42;++i){
  GscRuntime r={0};Task t=root;R243ControllerLease lease={0};R243MainReplacement x={0};
  R243ControllerMainOwner*o=r.r243_controller_main;
  Ref source=t.initial_self.entity;
  endingFault=notified=0;
  r.actors[0]=&t;r.task_count=1;r.array_token=63;
  r.r243_controller_enabled=r.map_actor_animations_enabled=r.endon_enabled=1;
  r.event_payloads_enabled=r.r237_frame_buckets_enabled=1;
  t.map_path_main=t.host_entry_pins=0;t.retained_owner_refs=1;t.status=TASK_EVENT;
  t.event_scope=EVENT_ENTITY;t.event_owner=source;strcpy(t.event,"killanimscript");
  o->task=&t;o->task_serial=t.serial;o->used=1;o->entity=source;
  o->selection=3;o->receipt=71;o->last_frame=238;o->runtime=63;
  memcpy(&o->certificate,&t.certificate,sizeof(o->certificate));
  memcpy(&o->map,&t.map_certificate,sizeof(o->map));
  lease.r=&r;lease.now=r.bucket=23750;lease.time_root=5;lease.q.entity=source;
  lease.map=o->map;lease.q.frame_generation=239;lease.q.runtime_identity=63;
  lease.q.actor_serial=o->actor_serial=o->certificate.serial;
  switch(i){
   case 1:source.generation++;break;
   case 2:t.event_owner.slot++;break;
   case 3:t.event_scope=0;break;
   case 4:t.event[0]='x';break;
   case 5:t.map_path_main=t.serial;break;
   case 6:t.status=TASK_SLEEP;break;
   case 7:t.context_retired=1;break;
   case 8:t.host_entry_pins=1;break;
   case 9:t.retained_owner_refs=2;break;
   case 10:o->ordinary_source=2;break;
   case 11:o->initial_stop=1;break;
   case 12:o->task_serial++;break;
   case 13:o->receipt=0;break;
   case 14:o->entity.epoch++;break;
   case 15:o->resumed_generation=238;break;
   case 16:r.array_token++;break;
   case 17:r.map_actor_animations_enabled=0;break;
  }
  endon_map_scripted_sequence(&r,&t,&source,i==18?"death":"end_sequence");
  assert(o->sequence_end_receipt==((i==0||i>18)?71:0));
  if(i>=1&&i<=18)continue;
  assert(!r243_scripted_sequence_ended(&lease,o,0));
  t.status=TASK_DEAD;t.context_retired=1;t.depth=0;t.event[0]=0;
  switch(i){
   case 19:t.depth++;break;
   case 20:t.serial++;break;
   case 21:t.endon_count++;break;
   case 22:t.map_certificate.receipt++;break;
   case 23:t.certificate.owner.slot++;break;
   case 24:t.initial_self.entity.generation++;break;
   case 25:o->last_frame--;break;
   case 26:o->sequence_end_receipt++;break;
   case 27:o->death_endon_receipt=71;break;
   case 28:lease.q.actor_serial++;break;
   case 29:lease.q.runtime_identity++;break;
   case 30:lease.q.entity.epoch++;break;
   case 31:r.actors[0]=NULL;break;
   case 32:t.context_retired=0;break;
   case 33:r.endon_enabled=0;break;
  }
  assert(r243_scripted_sequence_ended(&lease,o,0)==(i==0||i>=34));
  if(direct){
   /* end_sequence cancels the waiter before a SET 10 in the same
    * wave. The outgoing script never returned through POP 9. */
   r.r237_frame_generation=239;lease.q.locomotion_source=GSC_MAP_CUSTOM;
   lease.q.custom=(GscActorCallable){71,63,5,14};
   assert(r243_sequence_release(&lease,o,NULL)==(i==0||i>=34));
   if(i>=19&&i<=33)continue;
   assert(!r243_scripted_sequence_ended(&lease,o,0));
   switch(i){
    case 34:lease.q.locomotion_source=1;break;
    case 35:o->resumed_generation=239;break;
    case 36:lease.q.custom.function++;break;
    case 37:r.r237_frame_generation++;break;
    case 38:endingFault=24;break;
    case 39:endingFault=4;break;
    case 40:endingFault=5;break;
    case 41:endingFault=22;break;
   }
  }else{
   if(i>=19&&i<=33)continue;
   assert(!r243_scripted_sequence_ended(&lease,o,1));
   o->resumed_generation=o->last_frame=239;lease.q.locomotion_source=1;
   switch(i){
    case 34:lease.q.locomotion_source=GSC_MAP_DEATH;break;
    case 35:o->resumed_generation--;break;
    case 36:lease.q.locomotion_source=GSC_MAP_PAIN;break;
    case 37:lease.q.frame_generation++;break;
    case 38:endingFault=24;break;
    case 39:endingFault=4;break;
    case 40:endingFault=5;break;
    case 41:endingFault=22;break;
   }
  }
  x.lease=&lease;x.owner=o;x.seal=*o;
  assert(!r243_scripted_sequence_ended(&lease,o,0));
  assert(r243_replace_main(&x,0,3,replacement_current,&r)==(i==0||i>=38));
  assert(!notified&&o->used&&t.retained_owner_refs==1);
  if(i==0||i>=38){
   assert(r243_replace_main(&x,1,3,replacement_current,&r)==(i==0));
   assert(notified==1&&o->used==(i!=0)&&t.retained_owner_refs==(i!=0));
  }
 }
 endingFault=notified=0;
 puts("PASS 84 scripted sequence cancellations, stale owners, POP and direct SET 10 release cases");
}
static void death_replacement_test(Task root,Task child){
 for(unsigned scenario=0;scenario<65;scenario++){
  const unsigned i=scenario==63?0:scenario==64?42:scenario;
  GscRuntime r={0};Task t=root,later=child,copy;
  R243ControllerLease lease={0};
  R243ControllerMainOwner*o=r.r243_controller_main;
  R243MainReplacement x={0};
  endingFault=notified=0;
  t.status=TASK_DEAD;t.depth=t.host_entry_pins=0;t.retained_owner_refs=1;
  later.status=TASK_EVENT;later.host_entry_pins=0;later.endon_count=1;
  r.actors[0]=&t;r.actors[1]=&later;r.task_count=2;
  r.map_actor_animations_enabled=r.endon_enabled=r.event_payloads_enabled=r.r237_frame_buckets_enabled=1;
  r.bucket=23750;
  o->task=&t;o->task_serial=t.serial;o->used=1;o->ordinary_source=GscMapCoverSource(3);
  o->entity=t.initial_self.entity;o->selection=3;o->receipt=71;o->last_frame=238;
  memcpy(&o->certificate,&t.certificate,sizeof(o->certificate));
  memcpy(&o->map,&t.map_certificate,sizeof(o->map));
  lease.r=&r;lease.now=r.bucket;lease.time_root=5;lease.q.entity=o->entity;
  lease.map=o->map;lease.q.frame_generation=239;lease.q.locomotion_source=GSC_MAP_DEATH;
  lease.q.actor_serial=o->actor_serial=o->certificate.serial;
  lease.q.runtime_identity=o->runtime=63;
  if(i>=42){
   GscEntityRef source=o->entity;
   t.status=TASK_EVENT;t.depth=5;t.context_retired=0;
   o->ordinary_source=GSC_MAP_COMBAT;r.r243_controller_enabled=1;r.array_token=o->runtime;
   switch(i){
    case 44:source.generation++;break;
    case 45:source.slot++;break;
    case 46:t.map_path_main++;break;
    case 47:t.retained_owner_refs=2;break;
    case 48:t.host_entry_pins=1;break;
    case 49:t.status=TASK_DEAD;break;
    case 50:t.depth=0;break;
    case 51:t.context_retired=1;break;
    case 52:r.array_token++;break;
    case 53:o->task_serial++;break;
    case 54:o->initial_stop=1;break;
    case 55:o->selection=0;break;
    case 56:o->entity.epoch++;break;
    case 57:r.r243_controller_enabled=0;break;
   }
   endon_map_main_death(&r,&t,&source,i==43?"killanimscript":"death");
   assert(o->death_endon_receipt==((i==42||i>=58)?71:0));
   t.status=TASK_DEAD;t.depth=0;t.context_retired=1;t.endon_count=0;
   if(i==58)o->death_endon_receipt++;
   if(i==59)t.endon_count=1;
   if(i==60)t.context_retired=0;
   if(i==61)endingFault=23;
   if(i==62)endingFault=22;
  }
  switch(i){
   case 0:later.status=TASK_DEAD;break;
   case 1:break;
   case 2:later.status=TASK_SLEEP;break;
   case 3:later.status=TASK_READY;break;
   case 4:later.map_path_main++;break;
   case 5:o->ordinary_source=GSC_MAP_COMBAT;break;
   case 6:r.task_count=1;break;
   case 7:later.host_entry_pins=1;break;
   case 8:later.certificate.current=other;break;
   case 9:later.initial_self.entity.generation++;break;
   case 10:later.retained_owner_refs=1;break;
   case 11:later.serial=t.serial;break;
   case 12:later.depth=0;break;
   case 13:later.context_retired=1;break;
   case 14:t.retained_owner_refs=2;break;
   case 15:lease.q.locomotion_source=GSC_MAP_COMBAT;break;
   case 16:o->ordinary_source=GSC_MAP_DEATH;break;
   case 17:o->last_frame--;break;
   case 18:o->last_frame++;break;
   case 19:t.context_retired=1;break;
   case 20:t.host_entry_pins=1;break;
   case 21:t.depth=1;break;
   case 22:t.map_path_main++;break;
   case 23:t.map_certificate.receipt++;break;
   case 24:t.certificate.owner.generation++;break;
   case 25:t.initial_self.entity.slot++;break;
   case 26:lease.q.runtime_identity++;break;
   case 27:lease.q.actor_serial++;break;
   case 28:lease.map.receipt++;break;
   case 29:o->resumed_generation++;break;
   case 30:lease.q.entity.generation++;break;
   case 31:r.actors[1]=NULL;break;
   case 32:r.map_actor_animations_enabled=0;break;
   case 33:o->ordinary_source=4;break;
   case 34:endingFault=1;break;
   case 35:endingFault=5;break;
   case 36:endingFault=20;break;
   case 37:endingFault=21;break;
   case 38:endingFault=22;break;
   case 39:endingFault=3;break;
   case 40:endingFault=4;break;
   case 41:later.kill=1;break;
  }
  if(scenario>=63){
   /* Same replacement phases for an actual return and a death endon.
    * A suspended root can reach them only through its kill subscription. */
   o->ordinary_source=GSC_MAP_CUSTOM;
   r.r237_frame_generation=lease.q.frame_generation;
   r.array_token=o->runtime;
   o->custom=lease.q.custom=(GscActorCallable){71,63,5,14};
#define DEATH_OWNER() locomotion_custom_death(&lease,o,1,0)
   assert(DEATH_OWNER()&&!locomotion_custom_resume(&r,o,GSC_MAP_DEATH,239));
   assert(!locomotion_custom_death(&lease,o,0,0)&&!locomotion_custom_death(&lease,o,1,1));
#define NO_CUSTOM_DEATH(v) do{++(v);assert(!DEATH_OWNER());--(v);}while(0)
   NO_CUSTOM_DEATH(o->custom.module);NO_CUSTOM_DEATH(o->custom.function);
   NO_CUSTOM_DEATH(o->custom.program);NO_CUSTOM_DEATH(o->custom.runtime);
   NO_CUSTOM_DEATH(o->last_frame);NO_CUSTOM_DEATH(o->resumed_generation);
   NO_CUSTOM_DEATH(o->sequence_end_receipt);NO_CUSTOM_DEATH(o->task_serial);
   NO_CUSTOM_DEATH(o->entity.generation);NO_CUSTOM_DEATH(o->actor_serial);
   NO_CUSTOM_DEATH(lease.q.frame_generation);NO_CUSTOM_DEATH(lease.q.locomotion_source);
   NO_CUSTOM_DEATH(lease.map.receipt);NO_CUSTOM_DEATH(t.retained_owner_refs);
   NO_CUSTOM_DEATH(t.host_entry_pins);NO_CUSTOM_DEATH(r.r237_frame_generation);
   if(i==42){NO_CUSTOM_DEATH(o->death_endon_receipt);}
   else{
    Task prior=t;
    t.depth=2;t.status=TASK_SLEEP;assert(DEATH_OWNER());
    t.status=TASK_EVENT;assert(DEATH_OWNER());
    NO_CUSTOM_DEATH(o->death_endon_receipt);NO_CUSTOM_DEATH(t.context_retired);
    t.status=TASK_READY;assert(!DEATH_OWNER());t=prior;
   }
   assert(DEATH_OWNER());
#undef NO_CUSTOM_DEATH
#undef DEATH_OWNER
  }
  x.lease=&lease;x.owner=o;x.seal=*o;copy=later;
  const int accepted=i<=6||i==42;
  const int admitted=accepted||(i>=34&&i<=41)||i>=61;
  assert(r243_map_death_replaces_returned(&lease,o)==(admitted&&i!=41));
  assert(r243_replace_main(&x,0,3,replacement_current,&r)==admitted);
  if(admitted){
   assert(!notified&&x.next==1&&o->used&&t.retained_owner_refs==1);
   assert(r243_replace_main(&x,1,3,replacement_current,&r)==accepted);
   assert(notified==1);
  }else assert(!notified);
  assert(accepted?(!o->used&&!o->death_endon_receipt&&!t.retained_owner_refs):(o->used&&t.retained_owner_refs));
  if(i!=36&&i!=37)assert(!memcmp(&copy,&later,sizeof(copy)));
 }
 endingFault=notified=0;
 puts("PASS 65 MAIN replacements after return or death endon, custom interruption, identity checks and post-notify changes");
}
int main(void){
 scripted_death_test();
 pain_status_test();finished_death_test();
 Task root={0},child,descendant,sibling;
 GscRuntime r={0};
 root.serial=root.map_path_main=3;root.depth=root.host_entry_pins=1;
 root.initial_self.kind=V_ENTITY;
 root.initial_self.entity.epoch=8;root.initial_self.entity.slot=11;root.initial_self.entity.generation=3;
 root.certificate.serial=9;root.certificate.owner=root.initial_self.entity;
 root.certificate.current=valid;root.map_certificate.receipt=5;root.map_certificate.current=valid;
 r.actors[0]=r.executing_task=&root;
 assert(r243_map_path_executing(&r,&root));
 CHANGE(root.host_entry_pins,0);CHANGE(root.retained_owner_refs,1);CHANGE(root.map_path_main,2);
 CHANGE(r.r243_thread_start_depth,1);
 child=root;child.serial=4;child.map_path_main=0;
 child.map_path_main=r243_map_path_child(&root,&child);
 assert(child.map_path_main==root.serial);
 r.r243_thread_start_depth=1;root.host_entry_pins=2;
 r.actors[1]=r.executing_task=&child;
 assert(r243_map_path_executing(&r,&root));
 resumed(root,child);
 death_endon_test(root,child);
 custom_frame_test();custom_status_test(root,child);custom_resume_test(root,child);
 overlay_replacement_test(root,child,GSC_MAP_PAIN);
 overlay_replacement_test(root,child,GSC_MAP_CUSTOM);
 death_replacement_test(root,child);
 scripted_endon_test(root);custom_endon_test(root,child);
 CHANGE(root.host_entry_pins,1);CHANGE(root.status,TASK_SLEEP);CHANGE(root.status,TASK_DEAD);
 CHANGE(root.context_retired,1);CHANGE(root.initial_self.kind,1);CHANGE(root.map_path_main,4);
 CHANGE(root.map_certificate.receipt,0);CHANGE(root.map_certificate.current,other);
 CHANGE(root.certificate.current,NULL);CHANGE(root.certificate.serial,0);
 CHANGE(root.certificate.owner.slot,7);CHANGE(root.serial,5);CHANGE(r.r243_thread_start_depth,0);
 CHANGE(child.host_entry_pins,0);CHANGE(child.retained_owner_refs,1);CHANGE(child.context_retired,1);
 CHANGE(child.status,TASK_SLEEP);CHANGE(child.status,TASK_EVENT);CHANGE(child.depth,0);
 CHANGE(child.map_path_main,0);CHANGE(child.map_path_main,4);CHANGE(child.initial_self.kind,0);
 CHANGE(child.initial_self.entity.generation,5);CHANGE(child.initial_self.entity.epoch,9);
 CHANGE(child.certificate.serial,18);CHANGE(child.certificate.current,other);
 CHANGE(child.map_certificate.receipt,6);CHANGE(child.serial,0);CHANGE(child.serial,2);
 CHANGE(r.actors[1],NULL);CHANGE(r.executing_task,NULL);
 sibling=child;sibling.map_path_main=0;sibling.serial=7;
 r.actors[2]=r.executing_task=&sibling;
 assert(!r243_map_path_executing(&r,&root));
 descendant=sibling;descendant.serial=8;
 assert(!r243_map_path_child(&sibling,&descendant));
 descendant.map_path_main=r243_map_path_child(&child,&descendant);
 assert(descendant.map_path_main==root.serial);
 child.host_entry_pins=2;r.r243_thread_start_depth=2;r.actors[2]=r.executing_task=&descendant;
 assert(r243_map_path_executing(&r,&root));
 root.serial=root.map_path_main=12;
 assert(!r243_map_path_executing(&r,&root));
 printf("PASS root/child/grandchild, unrelated and reused tasks, mutations=%d\n",mutations);
 return 0;
}
"""

NODE = r"""
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
#include "gsc_node_script_types.h"
#include "gsc_map_ordinary_source.h"
typedef struct { uint64_t program,runtime;int module,function; } FunctionIdentity;
typedef struct {int linked,module_count,func_count;uint64_t function_program_token;
 struct {int module;} funcs[49];} Program;
typedef struct { Program *program; int error[1],r243_time_root_teardown;
 uint64_t array_token,node_script_cache;unsigned node_script_count;
 struct {char name[64];FunctionIdentity identity;} node_scripts[32];
} GscRuntime;
static int find_module(const Program*p,const char*name){
 for(int i=0;i<32;i++){
  char expected[128];snprintf(expected,sizeof(expected),"animscripts/traverse/move_%d",i);
  if(!strcmp(name,expected))return 31-i;
 }
 return -1;
}
static int find_func(const Program*p,int module,const char*fn){
 return module>=0&&module<32&&!strcmp(fn,"main")?47-module:-1;
}
/* imported */
int main(void){
 int count=0;
 for(unsigned i=0;i<32;i++)for(unsigned j=0;j<23;j++){
  Program p={1,32,49,443};
  GscRuntime r={0};
  int key=GSC_MAP_TRAVERSE_FIRST+i;
  FunctionIdentity *id=&r.node_scripts[i].identity;
  GscNodeScriptRef ref={29,i+1};
  r.program=&p;r.array_token=17;r.node_script_cache=29;r.node_script_count=32;
  id->program=443;id->runtime=17;id->module=31-i;id->function=16+i;
  p.funcs[16+i].module=31-i;
  snprintf(r.node_scripts[i].name,64,"move_%u",i);
  switch(j){
   case 1:r.node_script_cache++;break;
   case 2:r.array_token++;break;
   case 3:p.function_program_token++;break;
   case 4:p.linked=0;break;
   case 5:ref.entry=0;break;
   case 6:r.node_script_count=i;break;
   case 7:r.node_script_count=33;break;
   case 8:key=GSC_MAP_TURRET_FIRST+i;break;
   case 9:key++;break;
   case 10:ref.entry=UINT64_MAX;break;
   case 11:id->module=-1;break;
   case 12:p.funcs[16+i].module++;break;
   case 13:id->function=49;break;
   case 14:p.funcs[0].module=id->module;id->function=0;break;
   case 15:r.error[0]=1;break;
   case 16:r.r243_time_root_teardown=1;break;
   case 17:memset(r.node_scripts[i].name,'a',64);break;
   case 18:snprintf(r.node_scripts[i].name,64,"move_%u",(i+1)%32);break;
   case 19:ref.cache=0;break;
   case 20:r.program=NULL;break;
   case 21:key=0;ref.entry=0;break;
   case 22:r.node_scripts[i].name[0]='/';break;
  }
  assert(locomotion_traverse_main(&r,key,ref)==(j?0u:17+i));
  assert(!locomotion_first_source(GSC_MAP_TRAVERSE_FIRST+(int)i,1,1,0));
  ++count;
 }
 assert(count==736);
 puts("PASS 32 linked traversal MAIN entries and 704 rejected script changes");
}
"""


def read_function(path, name):
    text = path.read_text(encoding="utf-8")
    start = text.rindex(name)
    return text[start:text.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    binding = read_function(CAMPAIGN / "gsc_vm_r243_thread_start.inc", "static uint64_t r243_map_path_child(")
    running = read_function(ROOT / "src/game/cod1_gsc/gsc_vm_map_main.inc", "static int r243_map_path_executing(")
    resumed = read_function(ROOT / "src/game/cod1_gsc/gsc_vm_map_main.inc", "int R243MapPathResume(")
    source = (ROOT / "src/game/cod1_gsc/gsc_map_ordinary_source.h").read_text(encoding="utf-8")
    path = ROOT / "src/game/cod1_gsc/gsc_vm_map_main.inc"
    resume_owner = (read_function(path, "static int r243_map_nested_exit(") + "\n" +
                    read_function(path, "static int r243_map_path_resume_owner("))
    pose = read_function(path, "int R243MapPoseWrite(")
    field = (CAMPAIGN / "gsc_vm_entity_fields.inc").read_text(encoding="utf-8")
    first = field.rindex("typedef struct {", 0, field.index("} R243PoseField;"))
    pose_call = field[first:field.index("static int entity_field_write(", first)]
    host = CAMPAIGN / "gsc_session_actor_bootstrap.inc"
    body = host.read_text(encoding="utf-8")
    first = body.rindex("typedef struct {", 0, body.index("} SessionActorFieldWrite;"))
    writers = "\n".join((read_function(host, "static int session_actor_name("),
                         read_function(host, "static int session_actor_ref_same("),
                         body[first:body.index('#include "gsc_session_map_attachment.inc"', first)]))
    family = read_function(path, "static int r243_map_family_member(")
    returned = read_function(path, "static int r243_map_returned_main(")
    finished_pain = read_function(path, "static int r243_map_overlay_finished(")
    pain_status = read_function(CAMPAIGN / "gsc_vm_locomotion_main.inc", "static int locomotion_retained_status(")
    transfer = read_function(path.with_name("gsc_vm_map_step.inc"), "static int r243_map_transferred_main(")
    drain = read_function(path, "static int r243_map_drain_command(")
    controller = (CAMPAIGN / "gsc_vm_r243_controller_driver.inc").read_text(encoding="utf-8")
    start = controller.index("/* One select call owns the old reference")
    kill = controller[start:controller.index("int gsc_runtime_r243_controller_prefix(", start)]
    kill += "\n" + read_function(CAMPAIGN / "gsc_vm_endon.inc", "static void endon_map_main_death(")
    kill += "\n" + read_function(CAMPAIGN / "gsc_vm_endon.inc", "static void endon_map_scripted_sequence(")
    death = read_function(CAMPAIGN / "gsc_vm_locomotion_main.inc", "static int locomotion_scripted_death(")
    returned_death = read_function(CAMPAIGN / "gsc_vm_locomotion_main.inc", "static int locomotion_death_returned(")
    end_death = read_function(CAMPAIGN / "gsc_vm_locomotion_main.inc", "static int locomotion_end_death(")
    custom_status = read_function(CAMPAIGN / "gsc_vm_locomotion_main.inc", "static int locomotion_custom_status(")
    custom_resume = read_function(CAMPAIGN / "gsc_vm_locomotion_main.inc", "static int locomotion_custom_resume(")
    custom_resume += "\n" + read_function(CAMPAIGN / "gsc_vm_locomotion_main.inc", "static int locomotion_custom_death(")
    custom_frame = read_function(ROOT / "src/game/gsc_host/g_cod1_actor_custom_select.inc",
                                 "static int ActorCustomPreviousFrame(")
    fixture = FIXTURE.replace("/* checks */", "\n".join((source, death, binding, running, family, returned_death, end_death, returned, finished_pain, pain_status, kill, custom_status, custom_resume, custom_frame, transfer, drain, resume_owner, pose_call, pose, resumed)))
    fixture = fixture.replace("/* field writers */", writers)
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        game = ROOT / "src/game"
        actor = game / "gsc_host"
        overlay = CAMPAIGN.parent / "gsc_host"
        registry = overlay / "g_cod1_actor_registry.inc"
        controller = overlay / "g_cod1_actor_scripted_controller.inc"
        select = actor / "g_cod1_actor_custom_select.inc"
        visit = actor / "g_cod1_actor_custom_visit.inc"
        imported = [read_function(registry, "static cod1ActorCriticalState_t ActorStateQueueKernel("),
                    read_function(registry, "static void ActorStateQueueCommit("),
                    read_function(registry, "static void ActorSelectCategory("),
                    read_function(registry, "static void ActorFinishCategory("),
                    read_function(controller, "static void ActorControllerActualRead("),
                    read_function(controller, "static void ActorControllerActualCommit("),
                    read_function(controller, "static int ActorMapScriptedPush("),
                    read_function(controller, "static int ActorControllerUnrouted("),
                    read_function(controller, "static int ActorCustomGroundPush("),
                    read_function(select, "static int ActorCustomArrival("),
                    read_function(select, "static int ActorCustomArrivalEntry("),
                    read_function(select, "static int ActorCustomArrivalPath("),
                    read_function(select, "static int ActorCustomLaterNode("),
                    read_function(select, "static int ActorCustomScriptedNode("),
                    read_function(select, "static int ActorCustomLoopNode("),
                    read_function(select, "static int ActorCustomStoppedNode("),
                    read_function(select, "static int ActorCustomNodeSelected("),
                    read_function(select, "static int ActorCustomInitialPosition("),
                    read_function(select, "static int ActorCustomPositionStop("),
                    read_function(select, "static int ActorCustomPositionPath("),
                    read_function(select, "static int ActorCustomDirectPath("),
                    read_function(actor / "g_cod1_actor_map_pain.inc", "static int ActorMapRetirePath("),
                    read_function(actor / "g_cod1_actor_map_pain.inc", "static void ActorMapRetireCommit("),
                    read_function(actor / "g_cod1_actor_map_pain.inc", "static int ActorMapClearPath("),
                    read_function(select, "static int ActorCustomGunnerBase("),
                    read_function(select, "static int ActorCustomGunnerPush("),
                    read_function(controller, "static void ActorControllerRouteEmptyEnter("),
                    read_function(select, "static int ActorCustomGroundTransition(")]
        imported += [read_function(select, "static int " + name + "(") for name in
                     ("ActorCustomSet", "ActorCustomStack", "ActorCustomShape", "ActorCustomPassengerNode", "ActorCustomBase", "ActorCustomScriptQueue", "ActorCustomGroundLoop", "ActorCustomGroundDomain", "ActorCustomScriptOwner", "ActorCustomGroundOwner", "ActorCustomGunnerOwner", "ActorCustomBody", "ActorCustomSelectionOwner", "ActorCustomCurrent", "ActorCustomPositionWait", "ActorCustomGroundFacing",
                      "ActorCustomResumeNode", "ActorCustomResumeOwner", "ActorCustomArrivalMotion", "ActorCustomLinked", "ActorLinkedBaseCurrent", "ActorCustomReturned", "ActorCustomResumeSelection")]
        imported.append(read_function(actor / "g_cod1_actor_path_step.inc", "static void ActorCustomGoalRange("))
        imported += [read_function(visit, "static int " + name + "(") for name in
                     ("ActorCustomPopState", "ActorCustomPop")]
        (path / "pop.c").write_text(POP.replace("/* imported POP */", "\n".join(imported)), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/I" + str(game),
                        *flags, "pop.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "pop.exe"], cwd=path, check=True)
        base = ROOT / "src/game/cod1_gsc"
        current = read_function(base / "gsc_vm_node_scripts.inc", "int gsc_runtime_node_script_current(")
        traverse = read_function(CAMPAIGN / "gsc_vm_locomotion_main.inc", "static uint32_t locomotion_traverse_main(")
        initial = read_function(CAMPAIGN / "gsc_vm_locomotion_main.inc", "static int locomotion_first_source(")
        (path / "linked.c").write_text(NODE.replace("/* imported */", "\n".join((current, traverse, initial))), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/I" + str(base),
                        *flags, "linked.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "linked.exe"], cwd=path, check=True)
        (path / "thread.c").write_text(fixture, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3",
                        *flags, "thread.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "thread.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
