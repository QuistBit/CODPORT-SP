"""Verify INIT and state-9 gaze through the real GAME review and XAnim journal.

External Session, entity allocation, link and clip lookups are controlled peers.
Use the real scripted stack, live and replaced records, tracks and trigger proof.
"""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
BASE = ROOT / "src/game"

CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "cod1_gsc/gsc_fixture.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
#include "cod1_xanim_commands.h"
#include "cod1_actor_scripted_record14.h"
#include "g_cod1_actor_scripted_prefix.h"
#include "bg_cod1_actor_look14.h"
#define G_Printf(...) ((void)0)
enum { COD1_ACTOR_CAPACITY=1,C1GA_COUNT=14,BODY=13,FACE=12,NATIVE_TRIGGERS=4 };
#define COD1_SENTIENT_CAPACITY 1
static c1agt14Definition_t cod1GenericDefinitions[C1GA_COUNT]={
 {0,5,0},{0,0,0},{0,2,0},{0,2,0},{0,3,0},{2,0,0},{2,0,0},
 {3,0,0},{3,0,0},{4,0,0},{4,0,0},{4,1,0},{11,0,0},{0,0,0}
};
static struct {char name[48];}cod1GenericNames[C1GA_COUNT];
static c1agf14Topology_t topology;
static c1anm14Metadata_t metadata;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex;} cod1ActorLease_t;
typedef struct {uint64_t ownerIdentity,serial,pending[C1GA_COUNT],generation[C1GA_COUNT];
 int pendingTick[C1GA_COUNT];unsigned nameCount;c1afl14State_t flags[C1GA_COUNT];} Notes;
typedef struct {unsigned ordinal;char text[64];} Name;
typedef struct {cod1ActorLease_t lease;int tick,used,detachedMG;uint64_t revision,runtime,catalog;
 Notes*notify;c1atl14Node_t*nodes;Name*names;unsigned lookCells[16];} C1GARecord;
#include "gsc_host/g_cod1_actor_pose_read.h"
typedef struct {int selected,done,open,count,nextNote,poisoned,scripted,tick,gameFrame,suppressed;
 uint64_t frame,identity,runtime,catalog;cod1ActorLease_t lease;} C1FaceFrame;
@owners@
typedef struct {int top,stack[2],command_count;struct {int operation,state;}commands[1];}cod1ActorQueuedState_t;
typedef struct {
 int alive,initialized,nativeDataInitialized,dataInitialized,modelBusy,modelMethodBusy,scriptStateBusy;
 struct{int busy;}spatial;
 struct{int busy,present;}dobj;
 GscEntityRef owner;uint64_t serial;unsigned sentientIndex;
 struct{int mounted,currentStack[2],currentTop,claimedNode40,claimedNode40Known;}turretMount;
 cod1ActorQueuedState_t critical;
 struct{int active,coverRoot;uint64_t receipt;GscEntityRef enemy;}combat;
 struct{int assigned,changed;uint64_t assignment;}goal;
 uint64_t goalGraphReceipt,positionAssignment,initialGoalAssignment,pathGraphReceipt;
 int pathPlanning;
 struct{struct{int cell0120;}allocation;unsigned pathWords[246];}defaults;
 struct{uint64_t frame,goal,directInit,directTree,releasedSerial,releasedTree;int source,category,kind;struct{uint64_t selection,frame,tree,registration;unsigned heldNode;}push;}mapPath;
 struct{uint64_t operation,serial;}spawnCompletion;
 int dynamicTargetApplied,placedTargetApplied;
 cod1ActorScriptedController_t scriptedController;
 cod1ActorScriptedAux_t scriptedAux;
} cod1ActorRecord_t;
typedef struct {struct{unsigned node0040;}rawGoal;int claimGraph,enemyKnown;GscEntityRef enemy,owner;uint64_t serial;}cod1SentientRecord_t;
static cod1SentientRecord_t cod1Sentients[1];
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static uint64_t linkedSerial;
static int EntityLinkScripted(const cod1ActorRecord_t*a){
 return linkedSerial?(a->scriptedAux.link==FRESH_LINK_ATTACHED&&a->scriptedAux.actorSerial==linkedSerial):
     a->scriptedAux.link==FRESH_LINK_UNATTACHED;
}
static struct {int busy;}cod1ControllerOperation,cod1NormalOperation,cod1NormalUpdate,actorStop;
static struct {uint64_t revision;}cod1ScriptedResources={41};
static struct {unsigned order[C1GA_COUNT];}cod1GenericSourceOrder;
static C1NormalRecord body,other,*cod1NormalRecords[1];
typedef struct {uint64_t identity;c1XAnimTree_t tree;} C1ActorXAnim;
typedef struct {unsigned frames,notes,frequencyBits,flags,serial;} C1MapClipRead;
typedef struct {cod1ActorLease_t lease;const C1ActorPoseRead*triggerPose;
 const GscActorAnimationRequest*q;const GscActorLookRequest*lookNodes;
 int(*current)(void*);void*ctx;int now;
 struct{uint64_t epoch,program;}bank;
 struct{uint64_t instance,space;}view;C1MapClipRead clips[6];} C1ActorMapCommand;
typedef struct {uint64_t epoch,lease;int tick;} C1ActorLookClock;
static C1ActorLookClock cod1ActorLookClocks[1];
static cod1ActorRecord_t cod1Actors[1];
static C1GARecord cod1GenericActors[1];
static C1ActorXAnim cod1ActorXAnim[1];
static C1FaceFrame cod1FaceFrames[1];
static struct {uint64_t epoch,revision;int busy;const c1anm14Metadata_t*metadata[C1GA_COUNT];}cod1LocoResources={5,11};
static struct {int time,framenum,previousTime;}level={750,11,700};
static struct {struct {uint64_t record,tree;C1MapQueued queued;}projection[1];}cod1MapTrees;
static struct {uint64_t id,program;}cod1GenericMapOwner={82,31};
static struct {int busy;}cod1ActorLookOperation;
static struct {int integer;}g_debugMove;
static struct {C1GARecord*record;C1ActorXAnim*owner;uint64_t frame;}cod1ActorReserve;
static struct {const void*session;uint64_t generation,id,epoch;int now;}bucket,*gscMapTriggerBucket;
static cod1ActorReadPhase_t phase;
static int settled,invalid,inside,callCount,fault,cod1LocoStage;
static uint64_t cod1EntityEpoch=5;
static C1MapClipRead clips[C1GA_COUNT];
static Notes notes;
static Name names[C1GA_COUNT];
static c1atl14Node_t nodes[C1GA_COUNT];
static const cod1ActorLease_t lease={{5,192,1},19,0};
static int ActorLeaseValid(const cod1ActorLease_t*l){return !memcmp(l,&lease,sizeof(lease));}
static int ActorGoalLease(const GscEntityRef*e,cod1ActorLease_t*l){
 *l=lease;return cod1Actors->alive&&!memcmp(e,&lease.entity,sizeof(*e));}
static int G_Cod1ActorReserveSettled(void){return settled;}
int G_Cod1GscActorReadPhase(cod1ActorReadPhase_t*p){*p=phase;return 1;}
static int ActorMapOutsideClock(void){return !inside;}
static int ActorMapClipRead(unsigned n,uint64_t epoch,C1MapClipRead*out){
 if(!n||n>=C1GA_COUNT||epoch!=5||cod1GenericDefinitions[n].children)return 0;
 *out=clips[n];return out->frames!=0;
}
@names@
static int ActorGenericBinding(const GscAnimationLengthRequest*q,uint64_t rt){
 return q->runtime_identity==rt&&rt==51&&q->ordinal&&q->ordinal<C1GA_COUNT;
}
static GscActorAnimationRequest issued,expected;
static C1ActorMapCommand command;
static int current(void*);
static int ActorMapCommandCurrent(C1ActorMapCommand*m,const GscActorAnimationRequest*q,
 const cod1ActorLease_t*l,int(*cb)(void*),void*ctx){
 return !invalid&&m==&command&&q==&issued&&!memcmp(q,&expected,sizeof(*q))&&
        cb==current&&ctx==&command&&ActorLeaseValid(l)&&m->now==level.time;
}
static uint64_t sideSerial;
uint64_t MapSessionSideTask(const GscActorAnimationRequest*q,int(*cb)(void*),void*ctx,uint64_t serial,int take){
 assert(take==0||take==1);
 return q==&issued&&cb==current&&ctx==&command&&serial==lease.serial?sideSerial:0;
}
static int ActorLocomotionControllerCurrent(const cod1ActorRecord_t*a,uint64_t serial){
 return a->scriptedController.actorSerial==serial&&!cod1NormalRecords[0]&&
  a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.link==FRESH_LINK_UNATTACHED&&
   (!a->combat.active||!a->critical.command_count)&&
   !a->turretMount.currentTop&&a->turretMount.currentStack[0]==(a->combat.active?(a->combat.coverRoot?1:2):4);
}
/* The route controller has its own travel tests. Keep the actual pending
 * movement gate and scripted base here, with a controlled route peer. */
static int ActorMapScriptedBase(const cod1ActorLease_t*,const cod1ActorRecord_t*);
/* This fixture supplies only PUSH 9. PUSH 10 and its actual route
 * owner are exercised together in run_campaign_position_goal_test. */
#define ActorCustomCoverPush(a) 0
#define ActorCustomGroundPush(a) 0
static int ActorMapRouteScriptOwner(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const cod1ActorRecord_t*before,uint64_t frame,uint64_t tree,uint64_t program,int writing){
 return !before&&!writing&&frame==11&&tree==notes.ownerIdentity&&program==cod1GenericMapOwner.program&&
   ActorMapScriptedBase(l,a)&&!cod1NormalRecords[0]&&a->scriptedAux.actorSerial==l->serial&&
   a->scriptedAux.record==FRESH_AUX_EMPTY&&a->scriptedAux.admitted==1&&
   a->critical.top==1&&a->critical.stack[1]==9&&a->critical.command_count==1&&
   a->critical.commands[0].operation==2&&a->critical.commands[0].state==9;
}
static int ActorMapCoverFiring(const cod1ActorRecord_t*a);
static int ActorMapCombatRoot(const cod1ActorRecord_t*a){
 return a->combat.active&&a->combat.receipt==a->goalGraphReceipt&&a->goalGraphReceipt&&
   a->mapPath.goal==a->goal.assignment&&!a->critical.command_count&&
   (a->critical.stack[0]==2||(a->critical.stack[0]==1&&ActorMapCoverFiring(a)));
}
static int ActorMapControllerStack(const cod1ActorRecord_t*a){
 return a->critical.command_count==1&&a->critical.top==1&&a->critical.stack[1]==8;
}
static unsigned C1PFWord(const unsigned char*p,unsigned offset){
 unsigned v;memcpy(&v,p+offset,4);return v;
}
static int ActorMapOrdinaryStack(const cod1ActorRecord_t*a){
 return !a->turretMount.currentTop&&!a->critical.top&&!a->critical.command_count&&
   a->critical.stack[0]==2&&a->turretMount.currentStack[0]==2;
}
static int ActorMapRouteGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return ActorLeaseValid(l)&&a->goal.assignment&&a->goalGraphReceipt;
}
#define ActorDeathLifetime(a) 0
#define ActorMapMountedPhysical(l) 0
#define ActorMapRestartSample(...) (abort(),0)
#define ActorMapRestartChildren(...) (abort(),0)
#define ActorMapTreeForLease(l) (ActorLeaseValid(l)?&cod1ActorXAnim->tree:NULL)
#define ActorReserveProjection(r) 1
static int partial,faceStepped;
static int G_Cod1GscMapPathStepped(const cod1ActorLease_t*l,uint64_t id,uint64_t frame){
 return faceStepped&&!partial&&ActorLeaseValid(l)&&id==cod1ActorXAnim->identity&&frame==11;
}
static int G_Cod1GscMapPathPartial(const cod1ActorLease_t*l,uint64_t id,uint64_t frame){
 return partial&&ActorLeaseValid(l)&&id==cod1ActorXAnim->identity&&frame==11;
}
#define ActorMapTriggerFaceEdit(...) (abort(),0)
#define ActorMapTriggerPathEdit(...) (abort(),0)
#define ActorMapPathReview(...) (abort(),0)
#define ActorMapFacialCurrent(...) (abort(),0)
#define ActorMapPathCommandCurrent(...) (abort(),0)
#define ActorMapPredictionEdit(...) (abort(),0)
#define ActorReserveExchange(...) (abort(),0)
#define ActorLocomotionReady(...) (abort(),0)
#define ActorScriptedClockSelected(i) (cod1FaceFrames[i].selected&&cod1FaceFrames[i].scripted)
#define ActorGenericNamedPending(r) 0
#define ActorXAnimStageCommand(...) (abort(),0)
#define C1AGFL14_Select(...) (abort(),0)
#define C1AGFL14_Set(...) (abort(),0)
#define ActorGenericClearUnnamed(...) (abort(),0)
#define ActorLocomotionClosure(...) (abort(),0)
@production@
static int current(void*ctx){
 C1MapLookBlend nested={0};
 cod1ActorScriptedController_t*c=&cod1Actors->scriptedController;
 assert(ctx==&command&&cod1MapReview&&cod1GenericOperation.busy&&cod1GenericOperation.commandGuard);
 assert(!ActorMapBlendCommand(&command,0,&nested));
 ++callCount;
 switch(fault){
 case 0:break;
 case 1:return 0;
 case 2:++c->revision;break;
 case 3:++c->initTask;break;
 case 4:++phase.generation;++bucket.generation;break;
 case 5:phase.nativeStage=0;break;
 case 6:gscMapTriggerBucket=NULL;break;
 case 7:++cod1ActorLookClocks->tick;break;
 case 8:++cod1FaceFrames->frame;break;
 case 9:++cod1FaceFrames->nextNote;break;
 case 10:++cod1Actors->mapPath.frame;break;
 case 11:++notes.serial;break;
 case 12:++notes.pending[issued.animation[0].ordinal];break;
 case 13:++cod1GenericActors->lookCells[1];break;
 case 14:++cod1GenericActors->revision;ActorMapFaceProject(0);break;
 case 15:++cod1ActorXAnim->tree.revision;ActorMapFaceProject(0);break;
 case 16:++clips[1].serial;break;
 case 17:settled=0;break;
 case 18:invalid=1;break;
 case 19:++issued.scalar_bits[0];break;
 case 20:++cod1LocoResources.revision;break;
 case 21:++cod1MapTrees.projection[0].record;break;
 case 22:++cod1MapTrees.projection[0].tree;break;
 case 23:++cod1GenericActors->lease.entity.generation;break;
 case 24:++cod1Actors->turretMount.mounted;break;
 case 25:++c->selectionSerial;break;
 case 26:++c->currentSource;break;
 case 27:++cod1ActorLookOperation.busy;break;
 case 28:++inside;break;
 case 29:++cod1FaceFrames->suppressed;break;
 case 30:++cod1GenericActors->notify->ownerIdentity;break;
 case 31:++clips[issued.animation[0].ordinal].serial;break;
 case 32:++body.revision;break;
 case 33:other=body;cod1NormalRecords[0]=&other;break;
 case 34:++cod1Actors->scriptedAux.revision;break;
 case 35:++body.mapSelection;++c->selectionSerial;break;
 case 36:++c->lastSelectionFrame;break;
 case 37:++body.updated;break;
 case 38:++body.mapRegistration;break;
 case 39:++body.mapSlot;break;
 case 40:++body.mapIdentity;break;
 case 41:++cod1MapTrees.projection[0].queued.selection;break;
 case 42:++cod1Actors->critical.command_count;break;
 case 43:++actorStop.busy;break;
 case 44:++cod1NormalUpdate.busy;break;
 case 45:++cod1NormalOperation.busy;break;
 case 46:++cod1ControllerOperation.busy;break;
 case 47:++body.value.origin[0];break;
 case 48:++notes.pending[BODY];break;
 case 49:++notes.pending[FACE];break;
 case 50:++body.endFrame;break;
 case 51:C1XAnimEdit(&cod1GenericOperation.commandGuard->tx,BODY)->server.goalWeight=.25f;break;
 case 52:C1XAnimEdit(&cod1GenericOperation.commandGuard->tx,FACE)->flag.cursor=0;break;
 case 53:C1XAnimEdit(&cod1GenericOperation.commandGuard->tx,0)->client.rate=2;break;
 case 54:++c->resumed4;break;
 case 55:++body.lease.serial;break;
 case 56:++c->force250;break;
 case 57:++cod1ActorXAnim->identity;break;
 case 58:++c->actorSerial;break;
 case 59:++cod1FaceFrames->lease.entity.generation;break;
 case 60:++issued.notify[0];break;
 case 61:++sideSerial;break;
 case 62:++cod1Actors->goalGraphReceipt;break;
 case 63:++cod1Actors->goal.assignment;break;
 case 64:--cod1Actors->mapPath.goal;break;
 case 65:++cod1Actors->mapPath.source;break;
 case 66:++cod1Actors->combat.enemy.generation;break;
 case 67:++cod1Actors->combat.receipt;break;
  case 68:++cod1Actors->combat.enemy.slot;break;
  case 69:partial=0;break;
  case 70:cod1FaceFrames->open=0;cod1FaceFrames->done=1;break;
  case 71:++cod1Actors->critical.commands[0].operation;break;
  case 72:++cod1Sentients->enemy.generation;break;
  case 73:++command.bank.epoch;break;
  case 74:++command.bank.program;break;
  case 75:++cod1Actors->combat.enemy.slot;++cod1Sentients->enemy.slot;break;
  case 76:cod1Actors->critical.command_count=cod1Actors->critical.top=0;break;
  case 77:++cod1MapTrees.projection[0].queued.detached;break;
  case 78:++cod1MapTrees.projection[0].queued.frame;break;
  case 79:C1XAnimEdit(&cod1GenericOperation.commandGuard->tx,BODY)->client.rate=2;break;
  case 80:C1XAnimEdit(&cod1GenericOperation.commandGuard->tx,BODY)->registrationGeneration=body.mapRegistration;break;
  case 81:C1XAnimEdit(&cod1GenericOperation.commandGuard->tx,BODY)->flag.cursor=0;break;
  case 82:++linkedSerial;break;
  case 83:faceStepped=0;break;
  case 84:cod1FaceFrames->open=1;cod1FaceFrames->done=0;break;
  case 85:++cod1Sentients->rawGoal.node0040;break;
  case 86:++cod1Sentients->claimGraph;break;
  case 87:++cod1Actors->combat.coverRoot;break;
  case 88:cod1Actors->turretMount.claimedNode40=0;break;
  case 89:++cod1Sentients->serial;break;
  case 90:++cod1Sentients->owner.generation;break;
  case 91:cod1Actors->scriptedController.timer28=100;break;
 default:abort();
 }
 return 1;
}
static void setup(void){
 C1GARecord*r=cod1GenericActors;
 C1FaceFrame*f=cod1FaceFrames;
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*c=&a->scriptedController;
 c1XAnimTree_t*t=&cod1ActorXAnim->tree;
 c1XAnimTxn_t tx={0};
 c1al14State_t look={0};
 c1al14Result_t state;
 uint32_t ids[]={1,2,3};
 unsigned i;
 C1XAnimDestroy(t);
 memset(r,0,sizeof(*r));memset(f,0,sizeof(*f));memset(a,0,sizeof(*a));
 memset(&notes,0,sizeof(notes));memset(nodes,0,sizeof(nodes));
 partial=faceStepped=sideSerial=linkedSerial=0;invalid=callCount=fault=inside=cod1ActorLookOperation.busy=0;settled=1;
 cod1LocoResources.revision=11;level.previousTime=700;level.time=750;
 memset(names,0,sizeof(names));memset(&body,0,sizeof(body));cod1NormalRecords[0]=NULL;
 cod1ControllerOperation.busy=cod1NormalOperation.busy=cod1NormalUpdate.busy=actorStop.busy=0;
 memset(&cod1MapTrees.projection[0].queued,0,sizeof(C1MapQueued));level.framenum=11;
 *cod1ActorLookClocks=(C1ActorLookClock){5,19,700};
 r->lease=f->lease=lease;
 r->used=f->selected=f->scripted=a->alive=a->nativeDataInitialized=a->dataInitialized=c->initialized=c->entered=1;
 f->gameFrame=10;c->entered_ms=r->tick=f->tick=700;
 r->revision=97;f->identity=cod1ActorXAnim->identity=notes.ownerIdentity=8;
 c->actorSerial=19;c->revision=22;c->initTask=18;
 r->runtime=c->runtime=f->runtime=51;r->catalog=c->catalog=f->catalog=71;
 assert(C1AL14_Nodes(&look,ids,700,&state));state.state.active=1;
 memcpy(r->lookCells,&state.state,sizeof(state.state));
 r->notify=&notes;r->nodes=nodes;r->names=names;
 assert(C1XAnimInit(t,cod1GenericDefinitions,&topology)&&C1XAnimStart(&tx,t));
 assert(C1XAnimEnsure(&tx,1,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
 assert(C1XAnimEnsure(&tx,6,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
 for(i=0;i<tx.count;i++){
  c1XAnimRow_t*row=&tx.changes[i].row;
  unsigned n=row->ordinal;
  row->server.rate=1;row->server.goalWeight=row->server.currentWeight=n==2?0.f:1.f;
  row->flag.cursor=-1;nodes[n]=row->server;notes.flags[n]=row->flag;
 }
 assert(C1XAnimCommit(&tx));
 ActorMapFaceProject(0);
 for(i=0;i<C1GA_COUNT;i++)clips[i]=(C1MapClipRead){1,0,0,0,17+i};
 bucket.session=phase.instance=&bucket;bucket.epoch=phase.epoch=5;bucket.id=phase.session=82;
 bucket.generation=phase.generation=1;bucket.now=phase.now=750;
 phase.gameFrame=11;phase.previousTime=700;phase.nativeStage=NATIVE_TRIGGERS;
 gscMapTriggerBucket=&bucket;
 assert(ActorMapFaceBound(0));
}
static void request(unsigned target,unsigned root,float weight){
 const float scalar[]={weight,root?1.f:.1f,1.f};
 memset(&command,0,sizeof(command));memset(&issued,0,sizeof(issued));
 issued.entity=lease.entity;issued.precision_bits=53;issued.now_ms=level.time;
 issued.method=root?GSC_ACTOR_ANIMATION_KNOB_ALL:GSC_ACTOR_ANIMATION_SET;
 issued.runtime_identity=51;issued.catalog_identity=71;
 issued.animation[0].ordinal=target;issued.animation[0].runtime_identity=51;
 if(root){issued.animation[1].ordinal=root;issued.animation[1].runtime_identity=51;}
 memcpy(issued.scalar_bits,scalar,sizeof(scalar));
 command.q=&issued;command.now=level.time;command.current=current;command.ctx=&command;
 command.lease=lease;command.view.instance=51;command.view.space=71;
 command.bank.epoch=lease.entity.epoch;command.bank.program=cod1GenericMapOwner.program;
 command.clips[0]=clips[target];
}
static void register_leaf(c1XAnimTxn_t*tx,unsigned n,const char*name){
 c1XAnimRow_t*row=C1XAnimEnsure(tx,n,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
 assert(row&&ActorGenericNameSet(cod1GenericActors,n,name,strlen(name)));
 row->server.rate=row->server.goalWeight=row->server.currentWeight=1;
 row->server.phase=.375f;row->server.oldPhase=.25f;
 row->client=row->server;
 row->flag.token=n+1;row->flag.cursor=-1;
 row->registrationGeneration=++notes.serial;
 notes.generation[n]=notes.serial;
}
/* Real trigger phase eleven, selection one, closed animation frame ten.
 * SCRIPTED UPDATE owns the normal record. A separate face can have a
 * later registration on the same actor tree. */
static void scripted(unsigned main,int speech){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*c=&a->scriptedController;
 C1FaceFrame*f=cod1FaceFrames;
 c1XAnimTree_t*t=&cod1ActorXAnim->tree;
 c1XAnimTxn_t tx={0};
 setup();
 level.time=bucket.now=phase.now=1250;level.framenum=phase.gameFrame=21;
 level.previousTime=phase.previousTime=cod1ActorLookClocks->tick=cod1GenericActors->tick=f->tick=1200;
 f->gameFrame=20;f->done=1;f->frame=10;phase.generation=bucket.generation=11;
 c->currentSource=4;c->lastSelectionFrame=c->selectionSerial=1;
 a->dobj.present=1;a->turretMount.currentTop=a->critical.top=1;
 a->turretMount.currentStack[0]=a->critical.stack[0]=4;
 a->turretMount.currentStack[1]=a->critical.stack[1]=9;
 a->scriptedAux.actorSerial=lease.serial;a->scriptedAux.revision=33;
 a->scriptedAux.record=FRESH_AUX_OWNED;a->scriptedAux.link=FRESH_LINK_UNATTACHED;
 a->scriptedAux.prefix=FRESH_PREFIX_UNUSED;
 cod1GenericSourceOrder.order[main]=main+50;
 assert(C1XAnimStart(&tx,t));
 register_leaf(&tx,main,"body");
 /* An active body must also weight its ancestors. In the overlap case,
  * setup() left the look group idle, so disarming the leaf alone would
  * change the parent weight before the look review could run. */
 for(unsigned p=cod1GenericDefinitions[main].parent;p;p=cod1GenericDefinitions[p].parent){
  c1XAnimRow_t*group=C1XAnimEdit(&tx,p);
  assert(group);
  group->server.currentWeight=group->server.goalWeight=1;
 }
 if(speech)register_leaf(&tx,FACE,"animscript faceanim");
 for(unsigned i=0;i<tx.count;i++){
  const c1XAnimRow_t*v=&tx.changes[i].row;
  nodes[v->ordinal]=v->server;notes.flags[v->ordinal]=v->flag;
 }
 assert(C1XAnimCommit(&tx));
 body.lease=lease;body.runtime=c->runtime;body.catalog=c->catalog;body.resources=cod1ScriptedResources.revision;
 body.present=1;body.created=750;body.updated=1200;body.revision=27;
 body.value.firstUpdate=1;body.value.clip=main;body.clipNative=cod1GenericSourceOrder.order[main];
 body.mapSelection=c->selectionSerial;body.mapIdentity=f->identity;
 body.mapSlot=C1XAnimGet(t,main)->generation;body.mapRegistration=notes.generation[main];
 cod1NormalRecords[0]=&body;
 cod1GenericActors->revision=111;ActorMapFaceProject(0);
 assert(ActorMapFaceBound(0)&&ActorMapLiveRecord(cod1GenericActors,t,&body));
 request(5,2,1);assert(ActorMapUnroutedLook(&command));
}
/* A trigger has admitted REPLACE 9 but SELECT has not consumed it.
 * The old body still owns the closed pose. Disarm its completion with
 * the same transaction used by ActorMapPreviousCommit. */
static void replacing(unsigned leaf,int speech){
 cod1ActorRecord_t*a=cod1Actors;
 C1GARecord*r=cod1GenericActors;
 c1XAnimTree_t*t=&cod1ActorXAnim->tree;
 c1XAnimTxn_t tx={0};
 C1MapQueued*q=&cod1MapTrees.projection[0].queued;
 scripted(leaf,speech);
 assert(C1XAnimStart(&tx,t)&&C1XAC_Active(&tx,leaf));
 assert(ActorMapStageDisarm(&tx,t,leaf,body.mapSlot,body.mapRegistration));
 assert(C1XAnimApply(&tx));
 ActorXAnimFrameMirror(r,&tx,0);
 ActorGenericNamedCancelCell(r,leaf);
 C1XAnimDiscard(&tx);
 ++r->revision;ActorMapFaceProject(0);
 a->critical.command_count=1;
 a->critical.commands[0].operation=1;a->critical.commands[0].state=9;
 a->scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;a->scriptedAux.admitted=1;
 q->lease=lease.serial;q->identity=body.mapIdentity;q->frame=phase.generation;
 q->selection=body.mapSelection;q->registration=body.mapRegistration;q->slot=body.mapSlot;
 q->record=body.revision;q->aux=++a->scriptedAux.revision;q->ordinal=leaf;
 assert(ActorMapFaceBound(0)&&!ActorMapLiveRecord(r,t,&body));
 assert(ActorMapQueuedRebind(&lease,a,r,&body)&&ActorMapUnroutedLook(&command));
}
/* A note on a linked actor queues the next body and wakes a side task
 * while the face frame is still open. No trigger scope is active. */
static void replacingStep(unsigned leaf,int speech){
 replacing(leaf,speech);
 gscMapTriggerBucket=NULL;
 linkedSerial=lease.serial;cod1Actors->scriptedAux.link=FRESH_LINK_ATTACHED;
 sideSerial=132;
 cod1FaceFrames->frame=11;cod1FaceFrames->gameFrame=level.framenum;
 cod1FaceFrames->tick=cod1GenericActors->tick=level.time;
 cod1FaceFrames->done=0;cod1FaceFrames->open=partial=1;
 assert(ActorMapQueuedRebind(&lease,cod1Actors,cod1GenericActors,&body));
}
/* A side task in a later bucket sees the same disarmed REPLACE 9,
 * now after its own face pass and before the next UPDATE. */
static void replacingClosed(unsigned leaf,int speech,int linked){
 replacingStep(leaf,speech);
 if(!linked){linkedSerial=0;cod1Actors->scriptedAux.link=FRESH_LINK_UNATTACHED;}
 cod1FaceFrames->open=partial=0;cod1FaceFrames->done=faceStepped=1;
 assert(ActorMapQueuedRebind(&lease,cod1Actors,cod1GenericActors,&body));
}
/* Same committed body and speech slots with a movement owner. */
static void moving(unsigned leaf,int speech,int source){
 cod1ActorRecord_t*a=cod1Actors;
 scripted(leaf,speech);
 cod1NormalRecords[0]=NULL;
 a->scriptedAux.record=FRESH_AUX_EMPTY;
 a->turretMount.currentTop=a->critical.top=0;
 a->mapPath.source=a->scriptedController.currentSource=source;
 a->mapPath.frame=a->scriptedController.lastSelectionFrame=10;
 a->goalGraphReceipt=55;a->mapPath.goal=a->goal.assignment=8;
 sideSerial=131;
 assert(!ActorMapUnroutedLook(&command)&&ActorMapPathSideTask(&command)==sideSerial);
}
static void fighting(int source){
 moving(BODY,1,source);
 cod1Actors->combat.active=1;cod1Actors->combat.receipt=cod1Actors->goalGraphReceipt;
 cod1Actors->combat.enemy=lease.entity;cod1Actors->combat.enemy.slot++;
 cod1Actors->turretMount.currentStack[0]=cod1Actors->critical.stack[0]=2;
}
static void coverLook(int root){
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 fighting(GscMapCoverSource(root));
 a->owner=s->owner=lease.entity;a->serial=s->serial=lease.serial;
 a->combat.coverRoot=root;a->turretMount.currentStack[0]=a->critical.stack[0]=1;
 a->turretMount.claimedNode40=a->turretMount.claimedNode40Known=1;
 a->scriptedController.timer28=101;a->mapPath.category=3;a->mapPath.kind=1;
 a->defaults.allocation.cell0120=1;
 s->claimGraph=a->goalGraphReceipt;s->rawGoal.node0040=267;
 s->enemyKnown=1;s->enemy=a->combat.enemy;
 assert(ActorMapCoverFiring(a)&&ActorMapCombatRoot(a));
}
static void newSearchGoal(void){
 cod1ActorRecord_t*a=cod1Actors;
 fighting(GSC_MAP_REACQUIRE);
 a->mapPath.category=2;a->scriptedController.timer28=206;
 a->defaults.allocation.cell0120=4;
 a->goal.changed=a->goal.assigned=1;
 a->goal.assignment++;
 assert(!ActorMapCombatRoot(a)&&ActorMapDisplacedSearch(a));
}
static void searchPush(void){
 cod1ActorRecord_t*a=cod1Actors;
 fighting(GSC_MAP_REACQUIRE);
 a->goal.assigned=1;
 cod1Sentients->enemyKnown=1;cod1Sentients->enemy=a->combat.enemy;
 a->critical.command_count=a->critical.top=1;a->critical.stack[1]=9;
 a->critical.commands[0].operation=2;a->critical.commands[0].state=9;
 a->scriptedAux.admitted=1;a->scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
 assert(!ActorMapControllerStack(a)&&!ActorLocomotionControllerCurrent(a,lease.serial)&&!ActorMapCombatRoot(a));
}
static void stepped(int source){
 moving(BODY,1,source);
 cod1FaceFrames->frame=11;cod1FaceFrames->tick=cod1GenericActors->tick=1250;
 cod1FaceFrames->gameFrame=level.framenum;
 assert(ActorMapPathSideTask(&command)==sideSerial);
}
static void scriptedStep(int speech){
 scripted(BODY,speech);
 cod1FaceFrames->frame=11;cod1FaceFrames->tick=cod1GenericActors->tick=level.time;
 cod1FaceFrames->gameFrame=level.framenum;
 sideSerial=132;
 assert(ActorMapUnroutedLook(&command)&&!ActorMapPathSideTask(&command));
}
static void check(int facial,int success,int reached){
 C1MapLookBlend eye={0};
 c1XAnimTree_t*t=&cod1ActorXAnim->tree;
 uint64_t tree=t->revision,record=cod1GenericActors->revision;
 unsigned n=issued.animation[0].ordinal;
 int calls=callCount;
 c1atl14Node_t before[C1GA_COUNT];
 memcpy(before,nodes,sizeof(nodes));expected=issued;
 eye.sideTask=ActorMapPathSideTask(&command);
 int applied=ActorMapBlendCommand(&command,facial,&eye);
 if(applied!=success)fprintf(stderr,"look edit fault=%d frame=%llu tick=%d partial=%d applied=%d calls=%d\n",
    fault,cod1FaceFrames->frame,cod1FaceFrames->tick,partial,applied,callCount-calls);
 assert(applied==success);
 assert(callCount==calls+reached&&!command.triggerPose&&!cod1MapReview&&!cod1GenericOperation.busy&&!cod1GenericOperation.commandGuard);
 assert(t->revision==tree+(success||fault==15));
 assert(cod1GenericActors->revision==record+(success||fault==14));
 if(!success){
  assert(!memcmp(before,nodes,sizeof(nodes))&&!C1XAnimGet(t,n));
  return;
 }
 if(eye.eye.frame){
  const int now=eye.eye.frame==11;
  assert((now||eye.eye.frame==10)&&eye.eye.tick==(now?1250:1200)&&!eye.eye.initTask);
   if(now)assert(eye.sideTask||eye.source==&body);
  if(eye.sideTask){
   assert(!eye.source&&!cod1NormalRecords[0]&&eye.sideTask==sideSerial&&
     cod1Actors->scriptedController.lastSelectionFrame==10&&cod1Actors->mapPath.frame==10);
  }else{
   assert(eye.source==&body&&!cod1Actors->mapPath.frame);
   assert(!memcmp(&eye.record,&body,sizeof(body)));
   if(cod1MapTrees.projection[0].queued.selection){
    if(now)assert((partial||faceStepped)&&eye.eye.partial==partial&&
        eye.scriptedTask==sideSerial&&eye.replacement.frame==eye.eye.frame);
    assert(!memcmp(&eye.replacement,&cod1MapTrees.projection[0].queued,sizeof(eye.replacement)));
    assert(ActorMapQueuedRebind(&lease,cod1Actors,cod1GenericActors,&body));
    assert(!ActorMapLiveRecord(cod1GenericActors,t,&body));
   }else assert(ActorMapLiveRecord(cod1GenericActors,t,&body));
   assert(cod1Actors->scriptedController.lastSelectionFrame==1);
  }
  assert(cod1Actors->scriptedController.revision==22);
  assert(cod1FaceFrames->frame==eye.eye.frame&&cod1FaceFrames->done==!partial&&cod1FaceFrames->open==partial&&
         cod1FaceFrames->tick==eye.eye.tick&&cod1GenericActors->tick==eye.eye.tick&&
         cod1ActorLookClocks->tick==(now?eye.idleClock.tick:1200));
  assert(!memcmp(nodes+BODY,before+BODY,sizeof(nodes[BODY]))&&
         !memcmp(nodes+FACE,before+FACE,sizeof(nodes[FACE]))&&
         !memcmp(nodes,before,sizeof(nodes[0]))&&ActorMapFaceBound(0));
 }else if(eye.eye.tick==level.time){
  assert(eye.eye.initTask==18&&eye.eye.initRevision==22&&!eye.eye.initGeneration&&!eye.eye.initInstance);
  assert(ActorMapFaceBound(0)&&cod1GenericActors->tick==level.time&&cod1FaceFrames->tick==level.time&&
         !cod1FaceFrames->frame&&!cod1FaceFrames->done&&!cod1FaceFrames->open&&
         cod1ActorLookClocks->tick==level.time&&!cod1Actors->mapPath.frame);
 }else{
  assert(eye.eye.initTask==18&&eye.eye.initRevision==22&&eye.eye.initGeneration==1);
  assert(ActorMapFaceBound(0)&&cod1GenericActors->tick==700&&cod1FaceFrames->tick==700&&
         !cod1FaceFrames->frame&&!cod1FaceFrames->done&&!cod1FaceFrames->open&&
         cod1ActorLookClocks->tick==700&&!cod1Actors->mapPath.frame);
 }
 assert(C1XAnimGet(t,n)&&!memcmp(&C1XAnimGet(t,n)->server,nodes+n,sizeof(nodes[n])));
}
static void replacement_cases(void){
 cod1ActorRecord_t*a=cod1Actors;
 C1MapQueued*q=&cod1MapTrees.projection[0].queued;
 const int faults[]={1,4,32,33,34,41,42,47,48,50,51,53,71,77,78,79,80,81};
 for(int step=0;step<4;++step)for(int speech=0;speech<2;++speech){
  if(step>=2)replacingClosed(BODY,speech,step==3);
  else if(step)replacingStep(BODY,speech);
  else replacing(BODY,speech);
  C1MapQueued pending=*q;
  cod1ActorQueuedState_t queue=a->critical;
  c1XAnimRow_t before=*C1XAnimGet(&cod1ActorXAnim->tree,BODY);
  uint64_t serial=notes.serial;
  check(0,1,1);
  request(7,3,1);check(0,1,1);
  const c1XAnimRow_t*after=C1XAnimGet(&cod1ActorXAnim->tree,BODY);
  assert(nodes[5].goalWeight==1&&nodes[7].goalWeight==1);
  assert(!memcmp(q,&pending,sizeof(pending))&&!memcmp(&a->critical,&queue,sizeof(queue)));
  assert(after&&after->generation==before.generation&&after->slot==before.slot&&
         !after->registrationGeneration&&!memcmp(&before.flag,&after->flag,sizeof(before.flag))&&
         !memcmp(&before.server,&after->server,sizeof(before.server))&&
         !memcmp(&before.client,&after->client,sizeof(before.client)));
  assert(notes.serial==serial&&notes.nameCount==(unsigned)speech&&!notes.generation[BODY]&&
         !ActorGenericName(cod1GenericActors,BODY)[0]);
  if(speech)assert(!strcmp(ActorGenericName(cod1GenericActors,FACE),"animscript faceanim"));
 }
 /* No named tracks can protect the disarmed body or its ancestors here. */
 for(unsigned i=0;i<sizeof(faults)/sizeof(*faults);++i){
  replacing(BODY,0);fault=faults[i];check(0,0,1);
 }
 replacing(BODY,1);fault=52;check(0,0,1);
 replacing(6,0);check(0,0,0); /* Body overlaps the requested knob group. */
 /* A closed face alone is insufficient without the completed row. */
 replacing(BODY,0);sideSerial=132;
 cod1FaceFrames->frame=q->frame;cod1FaceFrames->gameFrame=level.framenum;
 cod1FaceFrames->tick=cod1GenericActors->tick=level.time;
 assert(ActorMapQueuedRebind(&lease,a,cod1GenericActors,&body));
 check(0,0,0);
 const int stepFaults[]={1,8,32,33,34,41,42,51,52,53,61,69,70,71,77,78,79,80,81,82};
 for(unsigned i=0;i<sizeof(stepFaults)/sizeof(*stepFaults);++i){
  replacingStep(BODY,1);fault=stepFaults[i];check(0,0,1);
  replacingClosed(BODY,1,1);
  fault=stepFaults[i]==69?83:stepFaults[i]==70?84:stepFaults[i];check(0,0,1);
 }
 replacingStep(BODY,0);partial=0;check(0,0,0);
 replacingStep(BODY,0);sideSerial=0;check(0,0,0);
 replacingStep(BODY,0);q->frame--;check(0,0,0);
 replacingStep(BODY,0);q->detached=1;check(0,0,0);
 replacingStep(BODY,0);cod1FaceFrames->done=1;cod1FaceFrames->open=partial=0;check(0,0,0);
 replacingStep(6,0);check(0,0,0);
 replacingClosed(BODY,0,0);sideSerial=0;check(0,0,0);
 replacingClosed(BODY,0,0);faceStepped=0;check(0,0,0);
 replacingClosed(BODY,0,0);q->frame--;check(0,0,0);
 replacingClosed(BODY,0,0);q->detached=1;check(0,0,0);
 replacingClosed(BODY,0,0);body.updated=level.time;check(0,0,0);
 replacingClosed(6,0,0);check(0,0,0);
#define BAD_REPLACE(expr) do{replacing(BODY,1);expr;check(0,0,0);}while(0)
 BAD_REPLACE(q->selection=0);BAD_REPLACE(q->selection++);BAD_REPLACE(q->detached=1);
 BAD_REPLACE(q->lease++);BAD_REPLACE(q->identity++);BAD_REPLACE(q->frame--);
 BAD_REPLACE(q->slot++);BAD_REPLACE(q->registration++);BAD_REPLACE(q->ordinal=FACE);
 BAD_REPLACE(q->aux++);BAD_REPLACE(q->record++);BAD_REPLACE(body.clipNative++);
 BAD_REPLACE(a->critical.command_count=0);BAD_REPLACE(a->critical.commands[0].operation=2);
 BAD_REPLACE(a->critical.commands[0].state=8);BAD_REPLACE(a->scriptedAux.admitted=0);
 BAD_REPLACE(a->scriptedAux.prefix=FRESH_PREFIX_UNUSED);BAD_REPLACE(a->mapPath.push.selection=1);
 BAD_REPLACE(a->turretMount.currentStack[0]=a->critical.stack[0]=2);
 BAD_REPLACE(a->combat.active=1);BAD_REPLACE(body.endFrame=10);
 BAD_REPLACE(notes.pending[BODY]=1);BAD_REPLACE(notes.generation[BODY]=body.mapRegistration);
#undef BAD_REPLACE
 puts("PASS trigger gaze before REPLACE 9, preserved disarmed body and dialogue, rollback");
 puts("PASS open and completed STEP gaze before REPLACE 9, retained body, link, side task and queue");
}
static void initial_face_request(void){
 setup();
 clips[FACE]=(C1MapClipRead){92,1,0x3f800000u,0,81};
 request(FACE,0,1);
 issued.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;
 strcpy(issued.notify,"animscript faceanim");
 assert(ActorMapInitFaceRestart(&command)&&!ActorMapUnroutedLook(&command));
}
/* A spawn callback can queue a body, then start a named face on the
 * committed INIT tree in the same game tick. There is no STEP to borrow. */
static void birth_face_request(int push){
 cod1ActorRecord_t*a=cod1Actors;
 initial_face_request();
 cod1FaceFrames->gameFrame=level.framenum;
 cod1FaceFrames->tick=cod1GenericActors->tick=cod1ActorLookClocks->tick=a->scriptedController.entered_ms=level.time;
 a->dobj.present=1;
 a->turretMount.currentStack[0]=a->critical.stack[0]=4;
 a->scriptedAux.actorSerial=lease.serial;
 a->scriptedAux.link=FRESH_LINK_UNATTACHED;
 a->scriptedAux.record=FRESH_AUX_EMPTY;
 a->scriptedAux.prefix=push?FRESH_PREFIX_QUEUE_COMMITTED:FRESH_PREFIX_UNUSED;
 a->scriptedAux.revision=50;
 if(push){
  a->scriptedAux.admitted=1;
  a->critical.command_count=a->critical.top=1;a->critical.stack[1]=9;
  a->critical.commands[0].operation=2;a->critical.commands[0].state=9;
 }
 ActorMapFaceProject(0);
 assert(ActorMapInitFaceRestart(&command)&&!ActorMapUnroutedLook(&command));
}
static void birth_face_cases(void){
 const int faults[]={1,2,3,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,
   26,27,28,29,30,31,34,36,41,42,43,44,45,46,54,56,57,58,59,60,71,76};
 cod1ActorRecord_t*a=cod1Actors;
 for(int push=0;push<=1;push++){
  birth_face_request(push);
  const cod1ActorQueuedState_t queue=a->critical;
  const cod1ActorScriptedAux_t aux=a->scriptedAux;
  const C1FaceFrame frame=*cod1FaceFrames;
  const C1ActorLookClock clock=*cod1ActorLookClocks;
  const cod1ActorScriptedController_t controller=a->scriptedController;
  assert(ActorMapBeforeBody(cod1GenericActors));
  for(unsigned n=1;n<=2;n++){
   check(1,1,1);
   const c1XAnimRow_t*row=C1XAnimGet(&cod1ActorXAnim->tree,FACE);
   assert(row&&row->flag.token==FACE+1&&row->registrationGeneration==n);
   assert(notes.nameCount==1&&notes.serial==n&&notes.generation[FACE]==n);
   assert(!notes.pending[FACE]&&!notes.pendingTick[FACE]);
   assert(!strcmp(ActorGenericName(cod1GenericActors,FACE),GSC_MAP_FACE_NOTIFY));
   assert(ActorMapBeforeBody(cod1GenericActors)&&!cod1NormalRecords[0]);
   assert(!memcmp(&queue,&a->critical,sizeof(queue))&&!memcmp(&aux,&a->scriptedAux,sizeof(aux)));
   assert(!memcmp(&frame,cod1FaceFrames,sizeof(frame))&&!memcmp(&clock,cod1ActorLookClocks,sizeof(clock)));
   assert(!memcmp(&controller,&a->scriptedController,sizeof(controller)));
  }
 }
 for(unsigned i=0;i<sizeof(faults)/sizeof(faults[0]);i++){
  birth_face_request(1);fault=faults[i];check(1,0,1);
 }
#define DENY_BIRTH(expr) do{birth_face_request(1);expr;check(1,0,0);}while(0)
 DENY_BIRTH(a->critical.commands[0].operation=1);
 DENY_BIRTH(a->critical.commands[0].state=10);
 DENY_BIRTH(a->critical.stack[1]=8);
 DENY_BIRTH(a->critical.stack[0]=2);
 DENY_BIRTH(a->turretMount.currentTop=1);
 DENY_BIRTH(a->scriptedAux.admitted=0);
 DENY_BIRTH(a->scriptedAux.actorSerial++);
 DENY_BIRTH(a->scriptedAux.prefix=FRESH_PREFIX_UNUSED);
 DENY_BIRTH(a->scriptedAux.record=FRESH_AUX_OWNED);
 DENY_BIRTH(a->scriptedAux.link=FRESH_LINK_ATTACHED);
 DENY_BIRTH(a->combat.active=1);
 DENY_BIRTH(a->scriptedController.entered_ms--);
 DENY_BIRTH(a->scriptedController.initTask=0);
 DENY_BIRTH(cod1FaceFrames->gameFrame--);
 DENY_BIRTH(cod1FaceFrames->open=1);
 DENY_BIRTH(cod1FaceFrames->done=1);
 DENY_BIRTH(cod1GenericActors->tick++);
 DENY_BIRTH(cod1ActorLookClocks->tick--);
 DENY_BIRTH(cod1ActorLookClocks->lease++);
 DENY_BIRTH(issued.notify[0]='X');
 DENY_BIRTH(issued.animation[0].ordinal=BODY);
 DENY_BIRTH(issued.animation[1].ordinal=BODY);
 DENY_BIRTH(issued.method=GSC_ACTOR_ANIMATION_SET;issued.notify[0]=0);
 DENY_BIRTH(notes.pending[FACE]=1);
 DENY_BIRTH(notes.serial=1);
 DENY_BIRTH(clips[FACE].frequencyBits=0);
#undef DENY_BIRTH
 puts("PASS same-tick INIT facial restart, idle and PUSH9, unchanged body and clocks, stale callbacks and queues");
}
static void initial_face_cases(void){
 const c1XAnimRow_t*row;
 initial_face_request();
 check(1,1,1);
 row=C1XAnimGet(&cod1ActorXAnim->tree,FACE);
 assert(row&&row->flag.token==FACE+1&&row->registrationGeneration==notes.generation[FACE]);
 assert(notes.nameCount==1&&notes.serial==1&&notes.generation[FACE]==1);
 assert(!notes.pending[FACE]&&!notes.pendingTick[FACE]);
 assert(!strcmp(ActorGenericName(cod1GenericActors,FACE),"animscript faceanim"));
 assert(!cod1FaceFrames->frame&&!cod1FaceFrames->done&&cod1GenericActors->tick==700);
 /* A second request in the same wave cannot steal another registration.
  * The same registered notification can restart with a fresh generation. */
 {
  C1MapLookBlend retry={0};
  uint64_t revision=cod1ActorXAnim->tree.revision;
  int calls=callCount;
  issued.notify[0]='X';expected=issued;
  assert(!ActorMapBlendCommand(&command,1,&retry));
  assert(callCount==calls&&cod1ActorXAnim->tree.revision==revision&&notes.serial==1);
  assert(!strcmp(ActorGenericName(cod1GenericActors,FACE),"animscript faceanim"));
  issued.notify[0]='a';check(1,1,1);
  row=C1XAnimGet(&cod1ActorXAnim->tree,FACE);
  assert(row&&row->registrationGeneration==2&&notes.nameCount==1&&notes.serial==2);
 }
 /* Reject an unowned/changed command on either side of current().
  * No artificial STEP, registration or weight edit can escape. */
 for(unsigned i=1;i<=31;i++){initial_face_request();fault=i;check(1,0,1);}
 for(unsigned i=57;i<=60;i++){initial_face_request();fault=i;check(1,0,1);}
 initial_face_request();fault=36;check(1,0,1);
#define DENY_INIT_FACE(expr) do{initial_face_request();expr;check(1,0,0);}while(0)
 DENY_INIT_FACE(issued.notify[0]=0);
 DENY_INIT_FACE(memset(issued.notify,'x',sizeof(issued.notify)));
 DENY_INIT_FACE(issued.animation[1].ordinal=3);
 DENY_INIT_FACE(issued.method=GSC_ACTOR_ANIMATION_FLAGGED_KNOB);
 DENY_INIT_FACE(issued.scalar_bits[0]=0);
 DENY_INIT_FACE(notes.pending[FACE]=1);
 DENY_INIT_FACE(notes.pendingTick[FACE]=700);
 DENY_INIT_FACE(clips[FACE].frequencyBits=0);
 DENY_INIT_FACE(cod1ActorXAnim->identity++);
 DENY_INIT_FACE(cod1GenericActors->lease.entity.generation++);
 DENY_INIT_FACE(cod1FaceFrames->identity++);
 DENY_INIT_FACE(cod1Actors->scriptedController.actorSerial++);
 DENY_INIT_FACE(cod1Actors->scriptedController.initTask=0);
 DENY_INIT_FACE(cod1Actors->scriptedController.selectionSerial++);
 DENY_INIT_FACE(cod1Actors->scriptedController.lastSelectionFrame++);
 DENY_INIT_FACE(cod1Actors->scriptedController.entered_ms=750);
 DENY_INIT_FACE(cod1Actors->mapPath.frame++);
 DENY_INIT_FACE(cod1FaceFrames->frame++);
 DENY_INIT_FACE(cod1FaceFrames->done++);
 DENY_INIT_FACE(cod1FaceFrames->open++);
 DENY_INIT_FACE(cod1ActorLookClocks->lease++);
 DENY_INIT_FACE(gscMapTriggerBucket=NULL);
 DENY_INIT_FACE(phase.nativeStage=0);
 DENY_INIT_FACE(settled=0);
#undef DENY_INIT_FACE
 initial_face_request();cod1GenericActors->tick=level.time;
 assert(!ActorMapInitFaceRestart(&command));
 initial_face_request();issued.animation[0].ordinal=BODY;
 assert(!ActorMapInitFaceRestart(&command));
 initial_face_request();cod1FaceFrames->frame=1;
 assert(!ActorMapInitFaceRestart(&command));
 initial_face_request();cod1Actors->mapPath.frame=1;
 assert(!ActorMapInitFaceRestart(&command));
 puts("INIT named facial restart, 36 callback faults and 24 preflight refusals verified");
}
int main(void){
 unsigned i,order[C1GA_COUNT];
 for(i=0;i<C1GA_COUNT;i++){
  order[i]=i;
  if(!cod1GenericDefinitions[i].children)cod1LocoResources.metadata[i]=&metadata;
 }
 strcpy(cod1GenericNames[4].name,"facial");strcpy(cod1GenericNames[11].name,"eyes_straight");
 metadata.magic=C1ANM14_MAGIC;metadata.count=1;metadata.notes[0].token=1;
 metadata.notes[0].phase=1;strcpy(metadata.payload[0],"end");
 assert(C1AGM14_Valid(&metadata)&&C1AGF14_Build(cod1GenericDefinitions,C1GA_COUNT,order,&topology));
 initial_face_cases();
 birth_face_cases();
 setup();
 ++cod1ActorLookClocks->lease;ActorMapIdleLookClock(&lease,750);assert(cod1ActorLookClocks->tick==700);
 --cod1ActorLookClocks->lease;cod1Actors->scriptedController.selectionSerial=1;
 ActorMapIdleLookClock(&lease,750);assert(cod1ActorLookClocks->tick==700);
 cod1Actors->scriptedController.selectionSerial=0;
 ActorMapIdleLookClock(&lease,750);assert(cod1ActorLookClocks->tick==750);
 level.time=850;level.previousTime=800;
 ActorMapIdleLookClock(&lease,850);assert(cod1ActorLookClocks->tick==750);
 /* An idle base can resume the side task after the face step but
  * before the first body selection. A previous tick has no wider scope. */
 for(unsigned k=0;k<=8;k++){
  C1MapLookBlend eye={0};
  setup();
  cod1FaceFrames->frame=1;cod1FaceFrames->done=1;cod1FaceFrames->gameFrame=level.framenum;
  cod1FaceFrames->tick=cod1GenericActors->tick=level.time;
  cod1Actors->dobj.present=1;
  cod1Actors->turretMount.currentStack[0]=cod1Actors->critical.stack[0]=4;
  cod1Actors->scriptedAux.actorSerial=lease.serial;
  cod1Actors->scriptedAux.prefix=FRESH_PREFIX_UNUSED;
  cod1Actors->scriptedAux.link=FRESH_LINK_UNATTACHED;
  cod1Actors->scriptedAux.record=FRESH_AUX_EMPTY;
  if(k==1)cod1Actors->critical.command_count=1;
  if(k==2)cod1Actors->turretMount.currentTop=1;
  if(k==3)cod1Actors->critical.stack[0]=2;
  if(k==4)cod1Actors->combat.active=1;
  if(k==5)cod1Actors->scriptedAux.actorSerial++;
  if(k==6)cod1Actors->scriptedAux.record=FRESH_AUX_OWNED;
  if(k==7)cod1ActorLookClocks->tick-=50;
  if(k==8)fault=25;
  ActorMapFaceProject(0);request(5,2,1);expected=issued;
  assert(ActorMapBlendCommand(&command,0,&eye)==!k);
  assert(!command.triggerPose&&(!k==!!C1XAnimGet(&cod1ActorXAnim->tree,5)));
  if(!k)assert(cod1ActorLookClocks->tick==700&&cod1FaceFrames->tick==level.time);
 }
 /* A spawned Actor can install both look weights in the frame that
  * created its INIT tree. Neither write is a STEP. */
 for(unsigned facial=0;facial<=1;facial++)for(unsigned k=0;k<=15;k++){
  C1MapLookBlend eye={0};
  setup();
  cod1ActorRecord_t*a=cod1Actors;
  cod1FaceFrames->gameFrame=level.framenum;
  cod1FaceFrames->tick=cod1GenericActors->tick=cod1ActorLookClocks->tick=a->scriptedController.entered_ms=level.time;
  a->dobj.present=1;
  a->turretMount.currentStack[0]=a->critical.stack[0]=4;
  a->scriptedAux.actorSerial=lease.serial;
  a->scriptedAux.prefix=FRESH_PREFIX_UNUSED;
  a->scriptedAux.link=FRESH_LINK_UNATTACHED;
  a->scriptedAux.record=FRESH_AUX_EMPTY;
  if(k==1)a->critical.command_count=1;
  if(k==2)cod1ActorLookClocks->tick-=50;
  if(k==3)cod1FaceFrames->done=1;
  if(k==4)a->scriptedController.entered_ms-=50;
  if(k==5)cod1FaceFrames->gameFrame--;
  if(k==6)a->scriptedAux.actorSerial++;
  if(k==7)a->scriptedController.initTask=0;
  if(k==8)cod1ActorLookClocks->lease++;
  if(k==9)a->combat.active=1;
  if(k==10)a->turretMount.currentTop=1;
  if(k==11)fault=2;
  if(k==12)fault=8;
  if(k==13)fault=25;
  ActorMapFaceProject(0);request(facial?9:5,facial?0:2,1);expected=issued;
  if(k==14)notes.pending[issued.animation[0].ordinal]=77;
  if(k==15){
   clips[issued.animation[0].ordinal].frames=2;
   command.clips[0].frames=2;
  }
  assert(ActorMapUnroutedLook(&command));
  assert(ActorMapBlendCommand(&command,facial,&eye)==!k);
  assert(callCount==(k==0||(k>=11&&k<=13))&&!command.triggerPose);
  assert(!k==!!C1XAnimGet(&cod1ActorXAnim->tree,issued.animation[0].ordinal));
  if(!k){
   C1MapLookBlend other={0};
   assert(eye.eye.initTask==18&&!eye.eye.frame&&!eye.eye.initInstance);
   request(facial?10:7,facial?0:3,1);expected=issued;
   assert(ActorMapBlendCommand(&command,facial,&other)&&callCount==2);
   assert(nodes[facial?9:5].goalWeight==1&&nodes[facial?10:7].goalWeight==1);
   assert(cod1ActorLookClocks->tick==level.time&&!cod1FaceFrames->frame&&!cod1FaceFrames->done);
  }
 }
 /* Active face clock with no body selection yet. A same-frame edit
  * must still bind the idle controller across the VM callback. */
 for(unsigned k=0;k<4;k++){
  C1MapLookBlend eye={0};
  setup();
  cod1FaceFrames->frame=1;cod1FaceFrames->done=1;cod1FaceFrames->gameFrame=level.framenum;
  cod1FaceFrames->tick=cod1GenericActors->tick=cod1ActorLookClocks->tick=level.time;
  cod1Actors->dobj.present=1;
  ActorMapFaceProject(0);request(5,2,1);expected=issued;
  if(!k){
   cod1ActorLookClocks->tick=700;
   assert(!ActorMapBlendCommand(&command,0,&eye)&&!callCount);
   cod1ActorLookClocks->tick=level.time;
  }
  fault=k==1?2:k==2?25:k==3?8:0;
  assert(ActorMapUnroutedLook(&command));
  assert(ActorMapBlendCommand(&command,0,&eye)==!k);
  assert(callCount==1&&!command.triggerPose&&(!k==!!C1XAnimGet(&cod1ActorXAnim->tree,5)));
 }
 setup();request(5,2,1);check(0,1,1);
 assert(nodes[5].goalWeight==1&&!nodes[6].goalWeight&&!nodes[2].goalWeight);
 request(7,3,1);check(0,1,1);assert(nodes[7].goalWeight==1&&nodes[5].goalWeight==1);
 request(9,0,.5f);check(1,1,1);request(10,0,.25f);check(1,1,1);request(11,0,1);check(1,1,1);
 assert(nodes[9].goalWeight==.5f&&nodes[10].goalWeight==.25f&&nodes[11].goalWeight==1);
 for(i=1;i<=30;i++){setup();request(5,2,1);fault=i;check(0,0,1);}
 setup();request(9,0,.5f);fault=31;check(1,0,1);
#define DENY(expr) do{setup();request(5,2,1);expr;check(0,0,0);}while(0)
 DENY(issued.method=GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART);
 DENY(issued.method=GSC_ACTOR_ANIMATION_SET);
 DENY(issued.animation[1].ordinal=3);DENY(issued.animation[1].ordinal=4);
 DENY(issued.animation[2].ordinal=5);DENY(issued.notify[0]='x');
 DENY(issued.scalar_bits[1]=0x7fc00000);DENY(issued.precision_bits=24);
 DENY(notes.pendingTick[2]=700);DENY(notes.pending[5]=77);
 DENY(command.clips[0].frames=3);DENY(command.clips[0].notes=1);
 DENY(cod1GenericActors->lookCells[7]=0);DENY(cod1GenericActors->lookCells[11]=4);
 DENY(phase.nativeStage=0);DENY(gscMapTriggerBucket=NULL);
 DENY(cod1FaceFrames->open=1);DENY(cod1FaceFrames->done=1);
 DENY(cod1FaceFrames->poisoned=1);DENY(cod1FaceFrames->frame=1);
 DENY(cod1Actors->alive=0);DENY(cod1Actors->initialized=1);
 DENY(cod1Actors->scriptedController.lastSelectionFrame=1);
 DENY(cod1Actors->scriptedController.entered_ms=750);DENY(settled=0);
 DENY(level.time=phase.now=bucket.now=command.now=issued.now_ms=800);
 setup();request(5,0,.5f);check(1,0,0);
 setup();request(9,0,.5f);issued.method=GSC_ACTOR_ANIMATION_FLAGGED_RESTART;check(1,0,0);
 setup();request(9,0,.5f);clips[9].frames=2;check(1,0,0);
 for(i=0;i<2;i++){
  scripted(BODY,i);
  uint64_t serial=notes.serial;
  check(0,1,1);assert(nodes[5].goalWeight==1&&!nodes[6].goalWeight);
  request(7,3,1);assert(ActorMapUnroutedLook(&command));check(0,1,1);
  assert(nodes[7].goalWeight==1&&nodes[5].goalWeight==1&&notes.serial==serial&&notes.nameCount==1+i);
  assert(!strcmp(ActorGenericName(cod1GenericActors,BODY),"body"));
  if(i)assert(!strcmp(ActorGenericName(cod1GenericActors,FACE),"animscript faceanim"));
 }
 for(i=1;i<=56;i++)if(i!=31){scripted(BODY,1);fault=i;check(0,0,1);}
 replacement_cases();
 /* Between the face step and the next scripted body update, both look
  * groups belong to a separate live task. No movement MAIN is present. */
 for(i=0;i<2;i++){
  scriptedStep(i);uint64_t serial=notes.serial;
  if(i)cod1ActorLookClocks->tick=level.time;
  check(0,1,1);request(7,3,1);check(0,1,1);
  assert(nodes[5].goalWeight==1&&nodes[7].goalWeight==1&&notes.serial==serial);
  assert(body.updated==level.previousTime&&notes.nameCount==1+i);
 }
 for(i=0;i<4;i++){
  scriptedStep(1);partial=i!=1;cod1FaceFrames->done=0;cod1FaceFrames->open=1;
  fault=i<2?0:i+67;check(0,i==0,i!=1);
 }
 for(i=1;i<=61;i++){
  if((i>=4&&i<=6)||i==31)continue;
  scriptedStep(1);fault=i;check(0,0,1);
 }
#define BAD_STEP(expr) do{scriptedStep(1);expr;check(0,0,0);}while(0)
 BAD_STEP(sideSerial=0);BAD_STEP(body.updated--);BAD_STEP(body.updated=level.time);
 BAD_STEP(cod1FaceFrames->tick--);BAD_STEP(cod1FaceFrames->gameFrame--);
 BAD_STEP(cod1FaceFrames->open=1);BAD_STEP(cod1FaceFrames->done=0);
 BAD_STEP(cod1FaceFrames->open=-1);BAD_STEP(cod1FaceFrames->done=2);
 BAD_STEP(cod1FaceFrames->suppressed=1);BAD_STEP(cod1FaceFrames->count=1);
 BAD_STEP(cod1ActorLookClocks->tick--);BAD_STEP(cod1ActorLookClocks->lease++);
 BAD_STEP(cod1ActorLookClocks->epoch++);BAD_STEP(cod1Actors->scriptedController.lastSelectionFrame=11);
 BAD_STEP(cod1Actors->critical.command_count=1);BAD_STEP(cod1Actors->mapPath.source=1);
 BAD_STEP(cod1NormalRecords[0]=NULL);BAD_STEP(body.clockSelection=1);
 BAD_STEP(body.mapSlot++);BAD_STEP(issued.animation[1].ordinal=BODY);
#undef BAD_STEP
 stepped(1);fault=13;check(0,0,1);
 scripted(6,0);check(0,0,0); /* Scripted leaf lies in the requested knob group. */
 scripted(BODY,1);request(9,0,.5f);assert(!ActorMapUnroutedLook(&command));check(1,0,0);
 scripted(BODY,0);cod1Actors->mapPath.frame=3;assert(!ActorMapUnroutedLook(&command));
 scripted(BODY,0);cod1GenericActors->tick=1250;assert(!ActorMapUnroutedLook(&command));
 scripted(BODY,0);issued.method=GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART;assert(!ActorMapUnroutedLook(&command));
 scripted(BODY,0);cod1Actors->scriptedController.currentSource=2;assert(!ActorMapUnroutedLook(&command));
#define REJECT(expr) do{scripted(BODY,1);expr;check(0,0,0);}while(0)
 REJECT(cod1NormalRecords[0]=NULL);REJECT(body.value.firstUpdate=0);
 REJECT(body.updated=1150);REJECT(body.created=1250);REJECT(body.clockSelection=1);
 REJECT(body.endOrdinal=BODY);REJECT(body.value.clip=0);REJECT(body.value.mode=1);
 REJECT(body.mapRegistration=notes.serial);REJECT(body.mapSlot++);
 REJECT(body.mapIdentity++);REJECT(body.mapSelection++);REJECT(body.resources++);
 REJECT(cod1Actors->scriptedAux.link=FRESH_LINK_UNKNOWN);
 REJECT(cod1Actors->scriptedAux.record=FRESH_AUX_EMPTY);
 REJECT(cod1Actors->scriptedController.lastSelectionFrame=11);
 REJECT(cod1Actors->scriptedController.lastSelectionFrame=0);
 REJECT(cod1Actors->scriptedController.currentSource=3);
 REJECT(cod1Actors->turretMount.currentStack[1]=4);REJECT(cod1Actors->critical.top=0);
 REJECT(cod1Actors->mapPath.source=1);REJECT(cod1Actors->scriptStateBusy=1);
 REJECT(cod1FaceFrames->done=0);REJECT(cod1FaceFrames->open=1);REJECT(cod1FaceFrames->count=1);
 REJECT(cod1FaceFrames->gameFrame=19);REJECT(cod1ActorLookClocks->tick=1150);
 REJECT(phase.nativeStage=0);REJECT(gscMapTriggerBucket=NULL);REJECT(phase.generation=bucket.generation=12);
 REJECT(issued.animation[1].ordinal=3);REJECT(issued.notify[0]='x');
 REJECT(command.clips[0].frequencyBits=1);REJECT(notes.pendingTick[2]=1200);
 REJECT(notes.pending[BODY]=7);REJECT(notes.pending[FACE]=3);
 REJECT(cod1Actors->turretMount.mounted=1);REJECT(settled=0);
#undef REJECT
 for(i=1;i<=3;i++){
  moving(BODY,i!=1,i);
  uint64_t serial=notes.serial;
  check(0,1,1);
  request(7,3,1);check(0,1,1);
  assert(nodes[5].goalWeight==1&&nodes[7].goalWeight==1&&notes.serial==serial);
  assert(!strcmp(ActorGenericName(cod1GenericActors,BODY),"body"));
  if(i!=1)assert(!strcmp(ActorGenericName(cod1GenericActors,FACE),"animscript faceanim"));
 }
 for(unsigned mode=0;mode<2;mode++){
  moving(BODY,1,1);
  cod1Actors->critical.command_count=cod1Actors->critical.top=1;
  cod1Actors->critical.stack[1]=9;cod1Actors->critical.commands[0].operation=2;
  cod1Actors->critical.commands[0].state=9;
  cod1Actors->scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
  cod1Actors->scriptedAux.actorSerial=lease.serial;cod1Actors->scriptedAux.admitted=1;
  if(mode)cod1Actors->critical.commands[0].operation=1;
  check(0,!mode,!mode);
 }
 moving(BODY,1,1);cod1Actors->critical.command_count=cod1Actors->critical.top=1;
 cod1Actors->critical.stack[1]=8;check(0,1,1);
 assert(cod1Actors->critical.command_count==1&&cod1Actors->critical.stack[1]==8);
 moving(BODY,1,1);cod1Actors->critical.command_count=cod1Actors->critical.top=1;
 cod1Actors->critical.stack[1]=8;fault=42;check(0,0,1);
 moving(6,1,1);check(0,0,0);
 for(i=1;i<=65;++i){
  if(i==31||i==32||i==37||i==38||i==39||i==40||i==47||i==50||i==55)continue;
  moving(BODY,1,2);fault=i;check(0,0,1);
 }
#define REJECT_PATH(expr) do{moving(BODY,1,1);expr;check(0,0,0);}while(0)
 REJECT_PATH(sideSerial=0);REJECT_PATH(cod1Actors->mapPath.frame--);
 REJECT_PATH(cod1Actors->scriptedController.lastSelectionFrame--);
 REJECT_PATH(cod1Actors->mapPath.source=2);REJECT_PATH(cod1Actors->mapPath.goal++);
 REJECT_PATH(cod1Actors->goalGraphReceipt=0);REJECT_PATH(cod1Actors->alive=0);
 REJECT_PATH(cod1Actors->scriptedAux.record=FRESH_AUX_OWNED);
 REJECT_PATH(cod1Actors->scriptedAux.link=FRESH_LINK_UNKNOWN);
 REJECT_PATH(cod1NormalRecords[0]=&body);REJECT_PATH(issued.animation[1].ordinal=3);
 REJECT_PATH(issued.notify[0]='x');REJECT_PATH(notes.pendingTick[2]=1200);
 REJECT_PATH(command.clips[0].frequencyBits=1);REJECT_PATH(phase.nativeStage=0);
 REJECT_PATH(cod1FaceFrames->done=0);REJECT_PATH(cod1FaceFrames->open=1);
 REJECT_PATH(cod1Actors->turretMount.mounted=1);REJECT_PATH(settled=0);
#undef REJECT_PATH
 /* A look side task can run during an open STEP before movement or
  * combat selects a new body. It cannot consume that body's command. */
 for(int source=1;source<=GSC_MAP_REACQUIRE;source++){
  if(source==4)continue;
  for(i=0;i<10;i++){
   if(source>=GSC_MAP_COMBAT)fighting(source);else moving(BODY,1,source);
   cod1FaceFrames->frame=11;cod1FaceFrames->tick=cod1GenericActors->tick=level.time;
   cod1FaceFrames->gameFrame=level.framenum;
   cod1FaceFrames->done=0;cod1FaceFrames->open=1;partial=1;
   if(i==1)partial=0;
   if(i==2)cod1FaceFrames->count=1;
   if(i==3)cod1FaceFrames->open=2;
   if(i==4)cod1FaceFrames->gameFrame--;
   if(i==5)cod1FaceFrames->suppressed=1;
   if(i==6)cod1Actors->mapPath.frame--;
   if(i==7)fault=69;
   if(i==8)fault=70;
   if(i==9)fault=61;
   check(0,!i,!i||i>=7);
  }
 }
 for(int source=GSC_MAP_COMBAT;source<=GSC_MAP_REACQUIRE;source++){
  fighting(source);check(0,1,1);
  fighting(source);cod1Actors->combat.enemy.epoch=0;check(0,0,0);
  fighting(source);cod1Actors->combat.enemy.generation=0;check(0,0,0);
  fighting(source);cod1Actors->combat.receipt++;check(0,0,0);
  fighting(source);cod1Actors->goal.assignment++;check(0,0,0);
  moving(BODY,1,source);check(0,0,0);
  for(i=61;i<=68;i++){fighting(source);fault=i;check(0,0,1);}
 }
 fighting(GSC_MAP_PAIN);check(0,0,0);
 fighting(GSC_MAP_COVER_FIRST);check(0,0,0);
 for(int root=2;root<=11;++root){
  coverLook(root);
  const cod1ActorRecord_t before=*cod1Actors;
  const cod1SentientRecord_t member=*cod1Sentients;
  check(0,1,1);request(7,3,1);check(0,1,1);
  assert(!memcmp(cod1Actors,&before,sizeof(before))&&!memcmp(cod1Sentients,&member,sizeof(member)));
#define BAD_COVER(expr) do{coverLook(root);expr;check(0,0,0);}while(0)
  BAD_COVER(cod1Sentients->rawGoal.node0040=0);BAD_COVER(cod1Sentients->rawGoal.node0040=2049);
  BAD_COVER(++cod1Sentients->serial);BAD_COVER(++cod1Sentients->claimGraph);
  BAD_COVER(cod1Actors->turretMount.claimedNode40Known=0);BAD_COVER(cod1Actors->turretMount.claimedNode40=0);
  BAD_COVER(++cod1Actors->combat.coverRoot);BAD_COVER(cod1Actors->scriptedController.timer28=100);
  BAD_COVER(cod1Actors->mapPath.kind=0);BAD_COVER(cod1Actors->defaults.allocation.cell0120=4);
  BAD_COVER(++cod1Actors->goal.assignment);BAD_COVER(++cod1Actors->combat.receipt);
  BAD_COVER(cod1Actors->critical.top=1);BAD_COVER(cod1Actors->turretMount.currentTop=1);
  BAD_COVER(cod1Sentients->enemyKnown=0);BAD_COVER(++cod1Sentients->enemy.generation);
  BAD_COVER(cod1FaceFrames->frame=11;cod1FaceFrames->gameFrame=level.framenum;
            cod1FaceFrames->tick=cod1GenericActors->tick=level.time);
#undef BAD_COVER
  for(i=61;i<=68;++i){coverLook(root);fault=i;check(0,0,1);}
  for(i=85;i<=91;++i){coverLook(root);fault=i;check(0,0,1);}
  coverLook(root);fault=72;check(0,0,1);
  coverLook(root);fault=75;check(0,0,1);
 }
 memset(cod1Sentients,0,sizeof(cod1Sentients));
 puts("PASS 20 side look edits on closed cover poses, 170 stale inputs and 170 cancelled transactions");
 /* The trigger assigned a fresh goal after the previous search. Neither
  * of the two Look weights should consume it or advance that search. */
 newSearchGoal();check(0,1,1);
 request(7,3,1);check(0,1,1);
 assert(cod1Actors->mapPath.goal==8&&cod1Actors->goal.assignment==9&&cod1Actors->goal.changed);
 newSearchGoal();cod1Actors->scriptedController.timer28=205;check(0,1,1);
#define REJECT_NEW_GOAL(expr) do{newSearchGoal();expr;check(0,0,0);}while(0)
 REJECT_NEW_GOAL(cod1Actors->goal.assignment++);
 REJECT_NEW_GOAL(cod1Actors->goal.changed=0);
 REJECT_NEW_GOAL(cod1Actors->goal.assigned=0);
 REJECT_NEW_GOAL(cod1Actors->pathPlanning=1);
 REJECT_NEW_GOAL(cod1Actors->pathGraphReceipt=55);
 REJECT_NEW_GOAL(cod1Actors->defaults.pathWords[0x380/4]=1);
 REJECT_NEW_GOAL(cod1Actors->combat.receipt++);
 REJECT_NEW_GOAL(cod1Actors->turretMount.claimedNode40=1);
 REJECT_NEW_GOAL(cod1Actors->scriptedController.timer28=211);
 REJECT_NEW_GOAL(cod1Actors->mapPath.source=cod1Actors->scriptedController.currentSource=GSC_MAP_COMBAT);
 REJECT_NEW_GOAL(cod1Actors->mapPath.kind=1);
 REJECT_NEW_GOAL(cod1Actors->combat.enemy.generation=0);
#undef REJECT_NEW_GOAL
 for(i=61;i<=68;i++){newSearchGoal();fault=i;check(0,0,1);}
 /* A trigger wakes the independent gaze after PUSH 9 but before ENTER.
  * Both groups edit the previous body without consuming the queue. */
 searchPush();check(0,1,1);
 request(7,3,1);check(0,1,1);
 assert(cod1Actors->critical.command_count==1&&cod1Actors->critical.commands[0].state==9&&
    !cod1Actors->turretMount.currentTop&&cod1Actors->turretMount.currentStack[0]==2);
#define REJECT_SEARCH(expr) do{searchPush();expr;check(0,0,0);}while(0)
 REJECT_SEARCH(cod1Actors->critical.commands[0].operation=1);
 REJECT_SEARCH(cod1Actors->critical.commands[0].state=8);
 REJECT_SEARCH(cod1Actors->critical.stack[1]=8);REJECT_SEARCH(cod1Actors->critical.command_count=2);
 REJECT_SEARCH(cod1Actors->turretMount.currentTop=1);
 REJECT_SEARCH(cod1Actors->scriptedAux.prefix=FRESH_PREFIX_UNUSED);
 REJECT_SEARCH(cod1Actors->scriptedAux.link=FRESH_LINK_ATTACHED);
 REJECT_SEARCH(cod1Actors->scriptedAux.admitted=0);
 REJECT_SEARCH(cod1Actors->goal.assignment++);REJECT_SEARCH(cod1Actors->mapPath.goal--);
 REJECT_SEARCH(cod1Actors->combat.receipt++);REJECT_SEARCH(cod1Sentients->enemy.generation++);
 REJECT_SEARCH(cod1Actors->mapPath.source=cod1Actors->scriptedController.currentSource=GSC_MAP_COMBAT);
 REJECT_SEARCH(cod1NormalRecords[0]=&body);REJECT_SEARCH(phase.generation=bucket.generation=12);
 REJECT_SEARCH(cod1FaceFrames->frame=11;cod1FaceFrames->gameFrame=level.framenum;
               cod1FaceFrames->tick=cod1GenericActors->tick=level.time);
#undef REJECT_SEARCH
 for(i=71;i<=76;i++){searchPush();fault=i;check(0,0,1);}
 for(i=61;i<=68;i++){searchPush();fault=i;check(0,0,1);}
 searchPush();fault=34;check(0,0,1);
 moving(BODY,1,1);issued.method=GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART;
 assert(!ActorMapPathSideTask(&command));
 moving(BODY,1,1);issued.animation[1].ordinal=9;assert(!ActorMapPathSideTask(&command));
 moving(BODY,1,1);cod1GenericActors->tick=1250;assert(!ActorMapPathSideTask(&command));
 for(int source=1;source<=3;++source){
  stepped(source);check(0,1,1);
  stepped(source);cod1ActorLookClocks->tick=1250;check(0,1,1);
  stepped(source);fault=61;check(0,0,1);
  stepped(source);fault=36;check(0,0,1);
 }
#define REJECT_STEP(expr) do{stepped(3);expr;check(0,0,0);}while(0)
 REJECT_STEP(cod1FaceFrames->gameFrame--);REJECT_STEP(cod1FaceFrames->frame++);
 REJECT_STEP(cod1FaceFrames->open=1);REJECT_STEP(cod1FaceFrames->suppressed=1);
 REJECT_STEP(cod1FaceFrames->done=0);REJECT_STEP(cod1ActorLookClocks->tick--);
 REJECT_STEP(cod1ActorLookClocks->epoch++);REJECT_STEP(cod1ActorLookClocks->lease++);
 REJECT_STEP(cod1Actors->mapPath.frame--);REJECT_STEP(cod1Actors->scriptedController.lastSelectionFrame++);
 REJECT_STEP(sideSerial=0);REJECT_STEP(cod1Actors->goalGraphReceipt=0);
#undef REJECT_STEP
 puts("PASS independent Look tasks on stop/walk/run with rollback");
 C1XAnimDestroy(&cod1ActorXAnim->tree);
 puts("PASS same-frame INIT, trigger and scripted gaze, independent body and face, clock, selection and rollback");
 return 0;
}
"""


def production():
    def read(rel):
        return rel.read_text(encoding="utf-8")

    def part(text, name):
        m = re.search(r"^(?:static )?(?:int|void|uint64_t) " + name + r"\([^;]*\)\s*\{", text, re.M)
        assert m, name
        return text[m.start():text.index("\n}", m.start()) + 2]

    def section(text, start, end):
        pos = text.index(start)
        return text[pos:text.index(end, pos)]

    def actor(name):
        return read(GAME / "gsc_host" / f"g_cod1_actor_{name}.inc")

    placed = actor("placed_init")
    route = read(BASE / "gsc_host/g_cod1_actor_map_route.inc")
    mount = read(BASE / "gsc_host/g_cod1_actor_map_mounted_pose.inc")
    look = actor("look_host")
    update = read(BASE / "gsc_host/g_cod1_actor_map_update.inc")
    previous = read(BASE / "gsc_host/g_cod1_actor_map_previous.inc")
    queued = read(BASE / "gsc_host/g_cod1_actor_map_queued.inc")
    controller = actor("scripted_controller")
    owners = section(read(GAME / "g_cod1_actor_scripted_controller.h"), "typedef struct {", "enum {C1CP_NONE")
    owners += section(actor("scripted_record"), "typedef struct {", "/* 13590,")
    owners += section(actor("generic_host"), "/* Only a committed state-9 request", "static struct {")
    names = section(read(BASE / "gsc_host/g_cod1_actor_notify_names.inc"),
                    "static const char actorGenericEmptyName", "static int ActorGenericNamesEqual(")
    xanim = actor("xanim")
    code = "\n".join((
        part(actor("generic_host"), "ActorGenericReadOwnerCurrent"),
        part(read(BASE / "gsc_host/g_cod1_actor_map_ready.inc"), "ActorMapIdleLookClock"),
        read(BASE / "gsc_host/g_cod1_actor_pose_read.inc"),
        part(read(GAME / "gsc_host/g_cod1_native_thread_frame.inc"), "G_Cod1GscMapTriggerPhase"),
        section(xanim, "typedef struct C1ActorXAnimCommand {", "/* The command object owns"),
        "static struct {int busy;C1ActorXAnimCommand*command,*commandGuard;}cod1GenericOperation;",
        section(placed, "/* Ordinary map SetAnim.", "static int ActorMapOneReviewPrivate("),
        part(placed, "ActorMapReviewRecord"),
        part(placed, "ActorMapReviewRow"),
        part(placed, "ActorMapReviewRows"),
        part(xanim, "ActorXAnimCommandNamesCurrent"),
        part(placed, "ActorMapFaceBound"),
        part(placed, "ActorMapFaceProject"),
        section(look, "/* The map owns a separate sparse graph.", "typedef struct {GscEntityRef entity;cod1ActorLease_t lease;"),
        section(route, "static int ActorMapFacialGroup(", "static int ActorMapFacialCurrent("),
        part(xanim, "ActorXAnimStageJournal"),
        part(xanim, "ActorXAnimCommandHasRegistration"),
        part(xanim, "ActorXAnimCommandGenerations"),
        part(xanim, "ActorXAnimPublishRows"),
        part(actor("locomotion_resources"), "ActorLocomotionStage"),
        section(controller, "static int ActorMapScriptedBase(", "/* A script notification can replace"),
        part(controller, "ActorMapMovementBeforePush"),
        part(update, "ActorMapFaceRegistration"),
        part(update, "ActorMapFaceTrack"),
        part(update, "ActorMapBeforeBody"),
        part(update, "ActorMapRecordTracks"),
        part(update, "ActorMapRegisteredLeaf"),
        part(update, "ActorMapLiveRecord"),
        part(previous, "ActorMapStageDisarm"),
        part(actor("face_frame"), "ActorXAnimFrameMirror"),
        part(read(BASE / "gsc_host/g_cod1_actor_named_notify.inc"), "ActorGenericNamedCancelCell"),
        part(previous, "ActorMapPrefixFrame"),
        part(queued, "ActorMapDisarmedLeaf"),
        part(queued, "ActorMapQueuedTree"),
        part(queued, "ActorMapReplacementLeaf"),
        part(read(BASE / "gsc_host/g_cod1_actor_map_record.inc"), "ActorMapQueuedRebind"),
        part(actor("locomotion_select"), "ActorMapGoalReplaced"),
        part(actor("locomotion_select"), "ActorMapSearchStop"),
        part(actor("locomotion_select"), "ActorMapDisplacedSearch"),
        next(line for line in read(BASE / "bg_cod1_path_follow.h").splitlines() if line.startswith("static int C1PFShort(")),
        part(actor("registry"), "ActorCoverBinding"),
        part(actor("locomotion_select"), "ActorMapCoverOwner"),
        part(actor("locomotion_select"), "ActorMapCoverFiring"),
        section(actor("immediate_host"), "static int ActorMapUnroutedLook(", "/* Pin the previous pose"),
        part(route, "ActorMapPathApply"),
        section(mount, "typedef struct {", "static int ActorMapRestartSample("),
        part(mount, "ActorMapRestartCurrent"),
        part(route, "ActorMapBlendCommand"),
    ))
    return CHECK.replace("@owners@", owners).replace("@names@", names).replace("@production@", code)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    code = production()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    includes = ["/I" + str(k) for k in (GAME, BASE, GAME / "cod1_gsc", BASE / "cod1_gsc", ROOT / "src/qcommon")]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "init_gaze.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *includes,
                        *flags, "init_gaze.c", "/link", "/incremental:no", "/STACK:8388608"], check=True, cwd=path)
        subprocess.run([path / "init_gaze.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
