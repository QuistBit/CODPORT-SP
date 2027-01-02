"""Verify retained INIT position across an issued state-9 replacement and exact EXIT ownership."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

FIXTURE = r"""
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "g_cod1_actor_state_consumer_core.h"
#include "g_cod1_actor_scripted_queue_core.h"
enum { COD1_ACTOR_CAPACITY=1,C1GA_COUNT=4,COD1_ACTOR_LEASE_ACTOR=1,C1CTRL_SELECT=1,C1CTRL_UPDATE=2,
 FRESH_LINK_UNATTACHED=1,FRESH_LINK_ATTACHED=2,FRESH_PREFIX_UNUSED=0,FRESH_PREFIX_QUEUE_COMMITTED=1,FRESH_AUX_EMPTY=1,FRESH_AUX_OWNED=2,C1XANIM_SET=1 };
typedef uint64_t U;
typedef struct {U epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {U epoch;unsigned index,generation;} GscNodeRef;
typedef struct {GscEntityRef entity;unsigned actorIndex,sentientIndex;U serial;int kind;} cod1ActorLease_t;
typedef struct {int record,admitted,link,prefix;U actorSerial,revision;} cod1ActorScriptedAux_t;
typedef struct {int initialized,entered,invalid,resumed4,force250,currentSource,timer28;
 U actorSerial,runtime,catalog,initTask,selectionSerial,lastSelectionFrame,revision;int base_entered_ms;} cod1ActorScriptedController_t;
typedef struct {int assigned,changed;U assignment;GscNodeRef node;float position[3];} cod1ActorGoalSnapshot_t;
typedef struct {
 struct {GscEntityRef entityGoal;unsigned node0040,node004c;float position[3];} rawGoal;
 U claimGraph,chainGraph,serial,followSerial;unsigned followPending,followDirect,node0044;
 int followTime,enemyKnown;GscEntityRef enemy;
 struct {float cell0020,goalradius;} defaults;
} cod1SentientRecord_t;
typedef struct {
 U serial,positionAssignment,initialGoalAssignment,firstScriptedNodeSelection,goalGraphReceipt,pathGraphReceipt;
 int positionPostinit,targetAttempted,placedTargetApplied,dynamicTargetApplied,stationaryGoal,pathPlanning,scriptStateBusy,alive;
 struct {int busy,model,active;} motion;
 struct {int present;} dobj;struct {U operation,serial;} spawnCompletion;
 struct {struct {unsigned nativeEntityFlags;float origin[3];} entity;} nativeData;
 struct {int currentTop,currentStack[COD1_CRITICAL_STACK_CAPACITY],claimedNode40;} turretMount;
 struct {int active,coverRoot;U receipt;GscEntityRef enemy;} combat;
 struct {unsigned pathWords[246],cell0774;struct {int cell0120;} allocation;} defaults;
 struct {U frame,goal,source,directInit,directTree;struct {U serial;} contact;
  U releasedFrame,releasedTree,releasedSlot,releasedSerial,releasedSelection,releasedAux;
  unsigned releasedLeaf;GscEntityRef releasedParent;
  struct {U selection,frame,tree,registration;unsigned lower,heldNode;} push;} mapPath;
 GscEntityRef owner;cod1ActorGoalSnapshot_t goal;
 cod1ActorCriticalState_t critical;
 cod1ActorScriptedController_t scriptedController;cod1ActorScriptedAux_t scriptedAux;
} cod1ActorRecord_t;
typedef struct {unsigned token;int cursor,descendant;} Flag;
typedef struct {float goalWeight,currentWeight,rate,phase,oldPhase;int cycle,oldCycle;} Clock;
typedef struct {U generation,registrationGeneration;unsigned ordinal,slot;Flag flag;Clock server,client;} c1XAnimRow_t;
typedef struct {U revision;unsigned live,capacity,count;c1XAnimRow_t rows[C1GA_COUNT];} c1XAnimTree_t;
typedef struct {int importChecked,importedRevision,commandBaseValid,closureBaseValid;c1XAnimTree_t tree;} C1ActorXAnim;
typedef struct {U serial,ownerIdentity,generation[C1GA_COUNT],pending[C1GA_COUNT];
 int pendingTick[C1GA_COUNT];unsigned nameCount;Flag flags[C1GA_COUNT];} Notify;
typedef struct {U runtime,catalog,revision;int tick,used;Notify*notify;Clock*nodes;char (*names)[64];} C1GARecord;
#include "../qcommon/cod1_actor_scripted_record14.h"
typedef c1asr14Record_t Record;
typedef struct {int present,created,updated;U revision,mapSlot,mapRegistration,mapSelection,mapIdentity,resources,runtime,catalog;
 U endOrdinal,endFrame,endSlot,endSelection,endTree,endRegistration,clockSelection;
 unsigned clipNative;Record value;cod1ActorLease_t lease;GscEntityRef parent;float bindInverse[12];} C1NormalRecord;
typedef struct {U identity,frame,runtime,catalog;int selected,scripted,poisoned,count,nextNote,tick,gameFrame,open,done;cod1ActorLease_t lease;} C1FaceFrame;
typedef struct {int now,previousTime,gameFrame;U epoch,session,generation;} cod1ActorReadPhase_t;
typedef struct {U lease,identity,frame,selection,registration,slot,record,aux;unsigned ordinal,detached;} C1MapQueued;
typedef struct {U identity;C1MapQueued queued;} C1MapStartSeal;
typedef struct {cod1ActorLease_t lease;const C1NormalRecord*previousRecord;U previousRevision,scriptedRevision,treeIdentity;unsigned previousClip;} FreshPrefixCall;
typedef struct {unsigned ordinal;int present,created;c1XAnimRow_t row;} c1XAnimChange_t;
typedef struct {int type;unsigned ordinal,root,token;float weight,blend,rate;int restart;} c1XAnimCommand_t;
typedef struct {c1XAnimTree_t*tree;U revision;unsigned count;int failed;c1XAnimChange_t changes[1];} c1XAnimTxn_t;
typedef struct {C1NormalRecord record;C1FaceFrame frame;c1XAnimRow_t row;C1MapQueued queued;U dispatch;struct {c1XAnimTxn_t tx;} review;} C1MapPrevious;
typedef struct {
 struct {struct {U frame_generation,runtime_identity,catalog_identity,ended_selection;int locomotion_source;}step;} q;
 struct {struct {U epoch,program;} bank;C1MapQueued queued;int exited9;} map;
 int kind,replacing9,now;U epoch,resourceRevision,treeOwnerIdentity;
 cod1ActorLease_t lease;C1NormalRecord recordBefore,*recordPointerBefore;cod1ActorRecord_t *stage,*before;
} C1ControllerOperation;
static struct {int time,previousTime,framenum;} level={7000,6950,136};
static struct {int busy;} actorStop,cod1ControllerOperation;
static struct {U id,epoch,program,early;} cod1GenericMapOwner;
static U cod1GenericMapPeer;
static struct {U revision;} cod1ScriptedResources;
static struct {GscEntityRef parent;} cod1EntityLinks[631];
static struct {struct {C1MapQueued queued;U tree,record;} projection[1];} cod1MapTrees;
static struct {int children;} cod1GenericDefinitions[C1GA_COUNT];
static struct {unsigned order[C1GA_COUNT];} cod1GenericSourceOrder;
static struct {int metadata;} cod1LocoResources;
static cod1ActorRecord_t cod1Actors[1];
enum { COD1_SENTIENT_CAPACITY=2 };
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static unsigned cod1SentientByEntity[1]={2};
static C1NormalRecord *cod1NormalRecords[1];
static C1FaceFrame cod1FaceFrames[1];
static C1ActorXAnim cod1ActorXAnim[1];
static C1GARecord cod1GenericActors[1];
static int cod1ActorGoalBusy,cod1ActorCriticalBusy,invalidLease,expiredLink,releases,negative;
static U graph=1;
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;}
static int ActorLeaseValid(const cod1ActorLease_t*l){return !invalidLease&&l->kind==1&&!l->sentientIndex&&!l->actorIndex;}
static int ActorControllerMobileBase(const cod1ActorRecord_t*a){return !a->motion.active;}
static int EntityLinkScripted(const cod1ActorRecord_t*a){return !expiredLink&&(a->scriptedAux.link==FRESH_LINK_UNATTACHED||a->scriptedAux.link==FRESH_LINK_ATTACHED);}
static U G_Cod1PositionGoalGraph(U epoch){return epoch==1?graph:0;}
static int C1MMP14_Vec(const float*v){return isfinite(v[0])&&isfinite(v[1])&&isfinite(v[2]);}
static const cod1ActorLease_t leader={{1,0,9},0,1,6,0};
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return ActorRefEqual(r,&leader.entity);}
static int ActorPerceptionMemberLease(const cod1SentientRecord_t*s,cod1ActorLease_t*l){
 *l=leader;return s==cod1Sentients+1&&s->serial==l->serial;
}
typedef struct {int status;U receipt;float position[3],yaw;} cod1NodeGoalSource_t;
static int expectNode;
static cod1NodeGoalSource_t G_Cod1NodeActorGoalSource(const GscNodeRef*n){
 cod1NodeGoalSource_t node={1,graph,{-23.3f,-19468.8f,-1.2f},0};
 assert(expectNode);
 if(n->epoch!=1||n->index!=7||n->generation!=1)node.status=0;
 return node;
}
#define FreshBootstrapTarget(...) expectNode
static int ActorMapStoredGoal(const cod1ActorLease_t*,const cod1ActorRecord_t*);
static int ActorMapQueuedSelection(const C1ControllerOperation*,const C1GARecord*);
#define GSC_MAP_COMBAT 5
#define GSC_MAP_REACQUIRE 6
#define GSC_MAP_COVER_FIRST 7
#define GSC_MAP_COVER_LAST 16
#define GSC_MAP_PAIN 18
#define GSC_MAP_CUSTOM 19
#define ActorMapRouteScript(...) 0
#define ActorMapRouteEnter(...) 0
#define ActorMapRecordGoal(...) 0
#define ActorMapFirstRecordGoal(...) 0
#define TrainingJumperLanding(...) 0
#define FoleyArrivedSelect(...) 0
#define FoleyArrivedBody(...) 0
#define ActorMapBeforeBody(...) 0
#define ActorMapFaceTrack(...) 0
#define ActorMapOutsideClock() 1
#define ActorControllerAnimationMutationAllowed() 1
#define ActorControllerForeignMutationAllowed() 1
#define G_Cod1GscActorReadPhase(...) 0
#define G_Cod1GscMapTriggerPhase(...) 0
#define ActorCriticalReady(l) ActorLeaseValid(l)
static const c1XAnimRow_t*C1XAnimGet(const c1XAnimTree_t*t,unsigned n){return n<C1GA_COUNT?t->rows+n:NULL;}
static const char*ActorGenericName(const C1GARecord*r,unsigned n){return r->names[n];}
/* Isolate the native queue, ownership and state consumer from the animation allocator. */
static cod1ActorCriticalState_t ActorStateQueueKernel(const cod1ActorRecord_t*a){return a->critical;}
static void ActorStateQueueCommit(cod1ActorRecord_t*a,const cod1ActorCriticalState_t*s){a->critical=*s;}
static int sequenceCalls,sequenceRefusal;
static int ActorControllerCurrent(const C1ControllerOperation*o){
 return ++sequenceCalls!=sequenceRefusal&&o->recordPointerBefore==cod1NormalRecords[0]&&
     !memcmp(o->before,cod1Actors,sizeof(*o->before))&&!memcmp(&o->recordBefore,o->recordPointerBefore,sizeof(o->recordBefore));
}
static int C1XAnimStart(c1XAnimTxn_t*t,c1XAnimTree_t*tree){t->tree=tree;t->revision=tree->revision;return 1;}
static void C1XAnimDiscard(c1XAnimTxn_t*t){memset(t,0,sizeof(*t));}
static int C1XAnimCommandStage(c1XAnimTxn_t*t,const c1XAnimCommand_t*c,int unused){
 c1XAnimChange_t*e=t->changes;
 assert(c->type==C1XANIM_SET&&!c->token&&c->weight==1&&c->rate==1&&c->blend==.2f&&!c->restart);
 e->ordinal=c->ordinal;e->present=1;e->row=*C1XAnimGet(t->tree,c->ordinal);
 e->row.flag=(Flag){0,-1,0};t->count=1;return 1;
}
static c1XAnimRow_t*C1XAnimEdit(c1XAnimTxn_t*t,unsigned n){return t->changes->ordinal==n?&t->changes->row:NULL;}
static int C1XAnimValidClock(const Clock*c){return c->goalWeight==1&&c->rate==1;}
static int C1XAnimApply(c1XAnimTxn_t*t){t->tree->rows[t->changes->ordinal]=t->changes->row;++t->tree->revision;return 1;}
static void ActorXAnimFrameMirror(C1GARecord*r,c1XAnimTxn_t*t,int unused){r->notify->flags[t->changes->ordinal]=t->changes->row.flag;}
static void ActorGenericNamedCancelCell(C1GARecord*r,unsigned n){r->notify->generation[n]=0;r->names[n][0]=0;--r->notify->nameCount;}
static int ActorControllerScope(const C1ControllerOperation*);
static void ActorNormalReleaseOwned(unsigned i,cod1ActorScriptedAux_t*aux){
 assert(i==0&&cod1NormalRecords[i]&&aux->record==FRESH_AUX_OWNED);
 ++releases;cod1NormalRecords[i]=NULL;aux->record=FRESH_AUX_EMPTY;++aux->revision;
}
typedef struct {const C1NormalRecord*record;U tree,revision,aux,program,bank,early,peer,resources,slot,registration;
 cod1ActorScriptedController_t controller;} C1MapGoalOwner;
#define ActorGenericMapMatches(p) ((p)==&cod1GenericMapOwner)
#define ActorMapInitialGoalOwner(...) (assert(0),-1)
#define ActorMapRunningGoalOwner(...) (assert(0),-1)
#define GscMapControllerSource(source) ((source)!=4)
typedef struct {int now;} PoseTick;
typedef struct {struct {struct {cod1ActorLease_t lease;} owner;PoseTick*q;} clock;} C1MapPoseCall;
static struct {struct {float currentOrigin[3];} r;} g_entities[631];
static int failedPublish,captureState=1,delivered,retire;
static int ActorMapPublishCurrent(C1MapPoseCall*c){return !failedPublish;}
static int ActorMapGoalCapture(const cod1ActorLease_t*l,C1MapGoalOwner*out){
 const C1NormalRecord*n=cod1NormalRecords[l->actorIndex];
 memset(out,0,sizeof(*out));out->record=n;out->tree=n->mapIdentity;out->revision=n->revision;
 return captureState;
}
static int ActorMapDeliverGoal(C1MapPoseCall*c){
 ++delivered;
 if(retire==1)++cod1NormalRecords[0]->revision;
 if(retire==2)++cod1Actors[0].critical.command_count;
 return retire!=3;
}
@BODY@
static int ActorControllerScope(const C1ControllerOperation*o){
 return !memcmp(o->before,cod1Actors,sizeof(*o->before))&&ActorControllerRecordDomain(o,cod1Actors);
}

#define DENY(expr,x) do{++(x);assert(!(expr));--(x);++negative;}while(0)
int main(int argc,char**argv){
 const int stopPosition=argc==2&&!strcmp(argv[1],"stopped-position");
 const int seated=argc==2&&!strcmp(argv[1],"placed-position");
 const int chain=argc==2&&!strcmp(argv[1],"cover-chain");
 const int follow=chain||(argc==2&&!strcmp(argv[1],"cover-follow"));
 const int stopped=stopPosition||(argc==2&&!strcmp(argv[1],"stopped-passenger"));
 const int crew=argc==2&&!strcmp(argv[1],"crew-node");
 const int ended=argc==2&&!strcmp(argv[1],"walk-end-position");
 const int retarget=ended||(argc==2&&!strcmp(argv[1],"walk-later-position"));
 const int later=retarget||(argc==2&&!strcmp(argv[1],"walk-later-node"));
 const int walked=later||(argc==2&&!strcmp(argv[1],"walk-node"));
 const int spawned=walked||crew||stopped||(argc==2&&!strcmp(argv[1],"spawn-node"));
 const int passenger=argc==2&&!strcmp(argv[1],"passenger-node");
 const U initial=argc==2&&!strcmp(argv[1],"combat-initial")?1:
     argc==2&&!strcmp(argv[1],"combat-initial-revised")?2:0;
 const int vector=follow||seated||initial||(argc==2&&!strcmp(argv[1],"combat-position"));
 const U position=follow?8:initial?initial:vector?2:0;
 const int moving=vector||passenger||(argc==2&&!strcmp(argv[1],"combat-node"));
 cod1ActorRecord_t initialSpawn={0};
 assert(argc==1||spawned||moving);
 const unsigned n=2; /* Stand-in for a named leaf, independent of any particular catalog size. */
 cod1ActorRecord_t*a=cod1Actors,stage={0},before={0};
 cod1SentientRecord_t*s=cod1Sentients;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1ActorScriptedAux_t*aux=&a->scriptedAux;
 cod1ActorLease_t lease={{1,630,1},0,0,1,COD1_ACTOR_LEASE_ACTOR};
 C1NormalRecord rec={0};
 C1FaceFrame*f=cod1FaceFrames;
 C1GARecord*r=cod1GenericActors;
 C1ActorXAnim*x=cod1ActorXAnim;
 c1XAnimRow_t*row=x->tree.rows+n;
 Notify notes={0};Clock nodes[C1GA_COUNT]={0};char names[C1GA_COUNT][64]={0};
 FreshPrefixCall c={0};C1MapPrevious old={0};C1ControllerOperation o={0};
 C1MapQueued*q=&o.map.queued;C1MapStartSeal seal={0};
 cod1ActorActualState_t actual={{4,9},1,1400};
 cod1ActorCriticalState_t queue;
 cod1ActorStateCallbacks_t callbacks={&o,ActorControllerStateCallback};
 int admitted=0;
 c.lease=lease;c.scriptedRevision=12;c.treeIdentity=1;
 a->owner=lease.entity;a->serial=lease.serial;
 a->positionPostinit=a->targetAttempted=a->placedTargetApplied=1;
 a->goal.changed=a->goal.assignment=a->initialGoalAssignment=a->positionAssignment=a->goalGraphReceipt=1;
 s->rawGoal.position[0]=a->goal.position[0]=-23.3f;
 s->rawGoal.position[1]=a->goal.position[1]=-19468.8f;
 s->rawGoal.position[2]=a->goal.position[2]=-1.2f;
 a->nativeData.entity.nativeEntityFlags=0x28000;a->dobj.present=1;
 a->critical.native_cell02a4=1;a->critical.top=a->turretMount.currentTop=1;
 a->critical.stack[0]=a->turretMount.currentStack[0]=4;
 a->critical.stack[1]=a->turretMount.currentStack[1]=9;
 aux->actorSerial=1;aux->link=FRESH_LINK_UNATTACHED;aux->revision=3;aux->record=FRESH_AUX_OWNED;
 m->initialized=m->entered=m->actorSerial=m->initTask=m->selectionSerial=m->lastSelectionFrame=1;
 m->currentSource=4;
 m->runtime=f->runtime=rec.runtime=r->runtime=14;m->catalog=f->catalog=rec.catalog=r->catalog=15;
 f->selected=f->scripted=f->open=1;f->tick=r->tick=level.time;f->gameFrame=level.framenum;
 f->frame=113;f->identity=1;f->lease=lease;
 cod1NormalRecords[0]=&rec;rec.lease=lease;rec.present=1;rec.revision=113;
 rec.mapIdentity=rec.mapSelection=rec.mapRegistration=1;rec.mapSlot=6;rec.created=1400;rec.updated=6950;
 rec.resources=c.scriptedRevision;rec.value.firstUpdate=1;rec.value.clip=n;rec.clipNative=cod1GenericSourceOrder.order[n]=73;
 r->nodes=nodes;r->names=names;r->notify=&notes;r->revision=1;
 notes.ownerIdentity=notes.serial=notes.generation[n]=notes.nameCount=1;
 strcpy(names[n],"done");notes.flags[n].token=n+1;
 nodes[n].currentWeight=nodes[n].goalWeight=nodes[n].rate=nodes[n].phase=1;
 x->tree.live=x->tree.capacity=x->tree.count=C1GA_COUNT;x->tree.revision=1;
 row->ordinal=n;row->generation=6;row->registrationGeneration=1;row->server=nodes[n];row->flag=notes.flags[n];
 /* A cancelled waiter resumes its own base with the partially played
  * pose intact. An invalid release must leave the tree and record untouched. */
 {
  const cod1ActorRecord_t saved=*a;
  const c1XAnimTree_t tree=x->tree;
  const Notify notify=notes;
  const C1GARecord generic=*r;
  const C1NormalRecord initial=rec;
  const cod1SentientRecord_t observer=*s;
  cod1GenericMapOwner.program=1;cod1GenericMapOwner.epoch=lease.entity.epoch;
  for(int mode=0;mode<4;mode++)for(int bad=0;bad<=(mode==3?43:mode?29:22);++bad){
   const int base=mode==1?2:mode==2?1:4;
   cod1ActorActualState_t state=actual;
   C1ControllerOperation stop={0};
   a->alive=1;m->revision=31;
   if(mode){
    a->critical.stack[0]=a->turretMount.currentStack[0]=state.stack[0]=base;
    if(mode==3){
     /* The last note of a stopped action cancels the waiter and
      * changes the destination to a different authored node. */
     expectNode=1;a->goal.assigned=1;a->positionAssignment=0;
     a->initialGoalAssignment=0;a->goal.assignment=4;
     a->goal.node.epoch=1;a->goal.node.index=7;a->goal.node.generation=1;
    }else{
     a->combat.active=1;a->combat.receipt=a->goalGraphReceipt;
     s->enemyKnown=1;s->enemy=a->combat.enemy=lease.entity;
    }
    a->mapPath.push.selection=m->selectionSerial;a->mapPath.push.frame=m->lastSelectionFrame;
    a->mapPath.push.tree=rec.mapIdentity;rec.mapSelection=++m->selectionSerial;
   }
   nodes[n].phase=row->server.phase=.375f;
   stage=before=*a;stop.stage=&stage;stop.before=&before;
   stop.kind=C1CTRL_UPDATE;stop.lease=lease;stop.now=level.time;
   stop.recordPointerBefore=&rec;stop.recordBefore=rec;
   stop.map.bank.program=1;stop.treeOwnerIdentity=1;
   stop.q.step.frame_generation=113;stop.q.step.ended_selection=m->selectionSerial;
   sequenceCalls=sequenceRefusal=0;
   switch(bad){
    case 1:stop.q.step.ended_selection++;break;
    case 2:stop.map.queued.selection=1;break;
    case 3:stop.recordBefore.updated--;break;
    case 4:stop.recordBefore.mapIdentity++;break;
    case 5:stop.recordBefore.mapRegistration++;break;
    case 6:stage.scriptedAux.link=FRESH_LINK_ATTACHED;break;
    case 7:stage.combat.active^=1;break;
    case 8:stage.mapPath.push.selection++;break;
    case 9:stage.mapPath.releasedFrame=1;break;
    case 10:stage.scriptedAux.revision=UINT64_MAX;break;
    case 11:row->generation++;break;
    case 12:notes.pending[n]=1;break;
    case 13:sequenceRefusal=1;break;
    case 14:sequenceRefusal=2;break;
    case 15:state.stack[0]=base==4?2:4;break;
    case 16:state.top=0;break;
    case 17:stage.critical.command_count=1;break;
    case 18:stage.alive=0;break;
    case 19:stop.kind=C1CTRL_SELECT;break;
    case 20:stage.scriptedController.lastSelectionFrame=113;break;
    case 21:stage.critical.stack[0]++;break;
    case 22:stop.lease.serial++;break;
    case 23:stage.mapPath.push.registration=rec.mapRegistration;break;
    case 24:stage.mapPath.push.frame++;break;
    case 25:stage.mapPath.push.tree++;break;
    case 26:stage.combat.enemy.generation++;break;
    case 27:stage.combat.receipt++;break;
    case 28:stage.scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;break;
    case 29:stage.mapPath.push.heldNode=3;break;
    case 30:stage.goal.node.generation++;break;
    case 31:stage.goalGraphReceipt++;break;
    case 32:stage.positionAssignment=stage.goal.assignment;break;
    case 33:stage.initialGoalAssignment=stage.goal.assignment;break;
    case 34:stage.goal.assignment=1;break;
    case 35:stage.goal.position[2]++;break;
    case 36:stage.turretMount.claimedNode40=1;break;
    case 37:s->rawGoal.node0040=1;break;
    case 38:s->claimGraph=1;break;
    case 39:stage.mapPath.contact.serial=9;break;
    case 40:stage.mapPath.frame=88;break;
    case 41:stage.pathGraphReceipt=1;break;
    case 42:stage.mapPath.push.lower=1;break;
    case 43:stage.scriptedController.currentSource=2;break;
   }
   if(ActorMapSequencePop(&stop,&state)!=!bad){
    fprintf(stderr,"unexpected sequence release mode %d case %d\n",mode,bad);abort();
   }
   if(bad){
    assert(!releases&&cod1NormalRecords[0]==&rec&&notes.nameCount==1&&
      x->tree.revision==tree.revision&&r->revision==generic.revision&&!m->resumed4);
   }else{
    assert(sequenceCalls==2&&releases==1&&!cod1NormalRecords[0]&&m->resumed4&&m->revision==32);
    assert(!state.top&&!a->critical.top&&!a->turretMount.currentTop&&a->turretMount.currentStack[0]==base);
    assert(a->critical.stack[0]==base&&state.stack[0]==base&&a->combat.active==(mode==1||mode==2));
    if(mode==3)assert(ActorMapStoredGoal(&lease,a)&&a->goal.assignment==4&&!a->initialGoalAssignment);
    if(mode)assert(ActorMapScriptedPush(a,a->mapPath.releasedTree,a->mapPath.releasedSerial));
    assert(a->mapPath.releasedLeaf==n&&a->mapPath.releasedFrame==113&&a->mapPath.releasedSlot==6&&
      a->mapPath.releasedSerial==1&&a->mapPath.releasedSelection==rec.mapSelection&&a->mapPath.releasedTree==1);
    assert(ActorMapDisarmedLeaf(r,&x->tree,n,6,1)&&row->server.phase==.375f&&!rec.endFrame);
   }
   expectNode=0;*a=saved;x->tree=tree;notes=notify;*r=generic;nodes[n]=row->server;strcpy(names[n],"done");
   rec=initial;*s=observer;
   cod1NormalRecords[0]=&rec;releases=0;memset(&cod1MapTrees,0,sizeof(cod1MapTrees));
  }
  cod1GenericMapOwner.program=cod1GenericMapOwner.epoch=0;
  puts("PASS cancelled state 9, RESUME 4/2/1, changed node, preserved phase and 123 refused releases");
 }
 assert(!ActorControllerFreshDomain(a)&&ActorMapRestartPosition(&lease,a));
#define BAD_POS(x) DENY(ActorMapRestartPosition(&lease,a),x)
 BAD_POS(a->goal.assigned);BAD_POS(a->goal.assignment);BAD_POS(a->goalGraphReceipt);
 BAD_POS(a->positionAssignment);BAD_POS(a->initialGoalAssignment);BAD_POS(a->goal.position[0]);
 BAD_POS(a->spawnCompletion.operation);BAD_POS(a->dynamicTargetApplied);BAD_POS(a->scriptedAux.link);
 BAD_POS(a->mapPath.push.selection);BAD_POS(a->mapPath.push.frame);BAD_POS(a->mapPath.push.tree);
 BAD_POS(a->mapPath.push.registration);BAD_POS(a->mapPath.push.lower);BAD_POS(a->pathGraphReceipt);
 BAD_POS(a->mapPath.contact.serial);BAD_POS(a->mapPath.goal);BAD_POS(a->mapPath.source);BAD_POS(a->mapPath.frame);
 BAD_POS(a->critical.stack[0]);BAD_POS(a->turretMount.currentStack[0]);BAD_POS(a->motion.active);
 BAD_POS(a->motion.busy);BAD_POS(a->motion.model);BAD_POS(a->combat.active);BAD_POS(a->stationaryGoal);
 BAD_POS(a->pathPlanning);BAD_POS(a->goal.node.generation);BAD_POS(a->owner.generation);BAD_POS(a->serial);
 BAD_POS(s->rawGoal.node0040);BAD_POS(s->rawGoal.node004c);BAD_POS(s->claimGraph);BAD_POS(s->followPending);
 BAD_POS(s->rawGoal.position[1]);BAD_POS(s->rawGoal.entityGoal.slot);BAD_POS(invalidLease);BAD_POS(graph);
 BAD_POS(cod1ActorGoalBusy);BAD_POS(a->defaults.pathWords[(0x6f4-0x374)/4]);
 s->rawGoal.entityGoal.epoch=s->chainGraph=1;assert(!ActorMapRestartPosition(&lease,a));
 s->rawGoal.entityGoal.epoch=s->chainGraph=0;
 {
  cod1ActorRecord_t placed=*a;
  expectNode=1;a->goal.assigned=1;a->positionAssignment=0;
  a->goal.node.epoch=1;a->goal.node.index=7;a->goal.node.generation=1;
  assert(ActorMapRestartPosition(&lease,a));
  BAD_POS(a->goal.node.generation);BAD_POS(a->goalGraphReceipt);
  BAD_POS(a->goal.position[1]);BAD_POS(a->initialGoalAssignment);
  BAD_POS(a->positionAssignment);BAD_POS(a->spawnCompletion.operation);
  a->placedTargetApplied=0;a->dynamicTargetApplied=1;
  a->spawnCompletion.operation=4;a->spawnCompletion.serial=lease.serial;
  {
   FreshPrefixCall first=c;C1MapPrevious previous={0};
   assert(ActorMapRestartPosition(&lease,a)&&ActorMapPreviousOwner(&first,&previous,0));
   assert(first.previousRecord==&rec&&previous.dispatch==113);
   initialSpawn=*a;
   BAD_POS(expiredLink);BAD_POS(a->goal.assigned);BAD_POS(a->positionAssignment);
   BAD_POS(a->spawnCompletion.serial);BAD_POS(a->goal.node.generation);BAD_POS(a->placedTargetApplied);
   BAD_POS(a->goalGraphReceipt);BAD_POS(a->goal.position[1]);BAD_POS(a->initialGoalAssignment);
   BAD_POS(a->mapPath.push.selection);BAD_POS(a->mapPath.push.heldNode);BAD_POS(a->mapPath.push.tree);
   BAD_POS(a->mapPath.push.frame);BAD_POS(a->mapPath.push.registration);BAD_POS(a->mapPath.push.lower);
   BAD_POS(a->combat.active);BAD_POS(a->combat.receipt);BAD_POS(s->claimGraph);BAD_POS(s->followPending);
   BAD_POS(a->mapPath.frame);BAD_POS(a->pathGraphReceipt);BAD_POS(a->pathPlanning);
   DENY(ActorMapPreviousOwner(&first,&previous,1),rec.revision);
   DENY(ActorMapPreviousOwner(&first,&previous,1),a->goal.node.generation);
   a->dynamicTargetApplied=0;assert(!ActorMapRestartPosition(&lease,a));a->dynamicTargetApplied=1;
  }
  a->scriptedAux.link=FRESH_LINK_ATTACHED;
  /* The first group node can precede the passenger's unlink. The old
   * clip and its parent stay live across both node callback reads. */
  {
   const cod1ActorRecord_t saved=*a;
   const C1FaceFrame clock=*f;
   C1MapGoalOwner first,check;
   GscEntityRef*parent=&cod1EntityLinks[lease.entity.slot].parent;
   *parent=rec.parent=(GscEntityRef){lease.entity.epoch,540,3};
   cod1GenericMapOwner.program=19;cod1GenericMapOwner.epoch=lease.entity.epoch;
   cod1ScriptedResources.revision=rec.resources;r->used=1;
   a->alive=1;memset(&a->goal,0,sizeof(a->goal));a->initialGoalAssignment=a->goalGraphReceipt=0;
   f->tick=level.previousTime;f->done=1;f->open=0;
   const cod1ActorRecord_t idle=*a;
   assert(ActorMapCaptureGoalOwner(&lease,&first,0)==4&&first.record==&rec&&first.tree==f->identity);
   assert(ActorMapCaptureGoalOwner(&lease,&check,1)<0);
   cod1ActorGoalBusy=1;
   assert(ActorMapCaptureGoalOwner(&lease,&check,0)==4&&!memcmp(&first,&check,sizeof(first)));
   ++rec.revision;
   assert(ActorMapCaptureGoalOwner(&lease,&check,0)==4&&memcmp(&first,&check,sizeof(first)));
   --rec.revision;cod1ActorGoalBusy=0;
#define REJECT_PASSENGER(field) DENY(ActorMapCaptureGoalOwner(&lease,&check,0)==4,field)
   REJECT_PASSENGER(parent->generation);REJECT_PASSENGER(rec.parent.epoch);REJECT_PASSENGER(rec.parent.slot);
   REJECT_PASSENGER(expiredLink);REJECT_PASSENGER(rec.updated);REJECT_PASSENGER(rec.endOrdinal);
   REJECT_PASSENGER(rec.mapSlot);REJECT_PASSENGER(rec.mapRegistration);REJECT_PASSENGER(rec.mapSelection);
   REJECT_PASSENGER(f->tick);REJECT_PASSENGER(f->count);REJECT_PASSENGER(f->open);REJECT_PASSENGER(f->identity);
   REJECT_PASSENGER(a->critical.command_count);REJECT_PASSENGER(a->critical.stack[0]);
   REJECT_PASSENGER(a->scriptedAux.prefix);REJECT_PASSENGER(cod1MapTrees.projection[0].queued.selection);
   REJECT_PASSENGER(a->spawnCompletion.serial);REJECT_PASSENGER(a->placedTargetApplied);
   REJECT_PASSENGER(a->goal.assignment);REJECT_PASSENGER(a->initialGoalAssignment);
   REJECT_PASSENGER(a->positionAssignment);REJECT_PASSENGER(a->goalGraphReceipt);
   REJECT_PASSENGER(a->pathGraphReceipt);REJECT_PASSENGER(a->mapPath.push.selection);
   REJECT_PASSENGER(a->mapPath.contact.serial);REJECT_PASSENGER(a->mapPath.frame);
   REJECT_PASSENGER(s->claimGraph);REJECT_PASSENGER(s->followPending);REJECT_PASSENGER(s->rawGoal.entityGoal.slot);
#undef REJECT_PASSENGER
   rec.value.firstUpdate=0;assert(ActorMapCaptureGoalOwner(&lease,&check,0)<0);rec.value.firstUpdate=1;
   assert(!memcmp(&idle,a,sizeof(idle))&&ActorMapCaptureGoalOwner(&lease,&check,0)==4);
   a->goal=saved.goal;a->initialGoalAssignment=a->goal.assignment;a->goalGraphReceipt=saved.goalGraphReceipt;
   assert(ActorMapCaptureGoalOwner(&lease,&check,0)<0&&ActorMapRestartPosition(&lease,a));
   *a=saved;*f=clock;*parent=rec.parent=(GscEntityRef){0};r->used=0;
   puts("PASS linked spawned passenger first node, live clip, parent and restart");
  }
  assert(ActorMapRestartPosition(&lease,a));
  BAD_POS(expiredLink);BAD_POS(a->goal.assigned);BAD_POS(a->positionAssignment);
  BAD_POS(a->spawnCompletion.serial);BAD_POS(a->goal.node.generation);
  BAD_POS(a->goalGraphReceipt);BAD_POS(a->goal.position[1]);BAD_POS(a->initialGoalAssignment);
  BAD_POS(a->mapPath.push.selection);BAD_POS(a->mapPath.push.heldNode);
  BAD_POS(a->mapPath.push.frame);BAD_POS(a->mapPath.push.registration);
  BAD_POS(a->combat.active);BAD_POS(a->combat.receipt);BAD_POS(s->claimGraph);
  BAD_POS(a->mapPath.frame);BAD_POS(a->pathGraphReceipt);BAD_POS(a->pathPlanning);
  expectNode=0;*a=placed;
  a->placedTargetApplied=0;a->dynamicTargetApplied=1;
  a->spawnCompletion.operation=4;a->spawnCompletion.serial=lease.serial;
  a->initialGoalAssignment=0;a->goal.assignment=a->positionAssignment=2;
  assert(ActorMapRestartPosition(&lease,a));
  {
   const cod1ActorRecord_t saved=*a;
   PoseTick tick={rec.updated};
   C1MapPoseCall pose={0};
   C1MapGoalOwner owner;
   pose.clock.owner.lease=lease;pose.clock.q=&tick;a->alive=1;
#define OWNED ActorMapScriptedPositionOwner(&lease,tick.now,&owner)
   assert(OWNED==1&&owner.record==&rec&&owner.tree==f->identity);
   assert(ActorMapScriptedPositionFrame(&pose)&&delivered==1);
   assert(ActorMapScriptedPositionFrame(&pose)&&delivered==2);
#define BYPASS(x) do{++(x);assert(OWNED==0&&ActorMapScriptedPositionFrame(&pose)&&delivered==2);--(x);}while(0)
   BYPASS(a->critical.command_count);BYPASS(a->initialGoalAssignment);BYPASS(a->goal.assigned);
   BYPASS(a->combat.active);BYPASS(a->combat.receipt);BYPASS(a->mapPath.push.selection);
   BYPASS(a->mapPath.frame);BYPASS(a->scriptedAux.link);BYPASS(rec.parent.epoch);
   BYPASS(rec.endOrdinal);BYPASS(cod1MapTrees.projection[0].queued.selection);
   BYPASS(m->currentSource);BYPASS(a->turretMount.currentStack[0]);
   rec.value.clip=0;assert(OWNED==0);rec.value.clip=n;
   rec.value.firstUpdate=0;assert(OWNED==0);rec.value.firstUpdate=1;
   a->alive=0;assert(OWNED==0);a->alive=1;
#define INVALID(x) do{++(x);assert(OWNED==-1&&!ActorMapScriptedPositionFrame(&pose)&&delivered==2);--(x);}while(0)
   INVALID(rec.updated);INVALID(a->spawnCompletion.serial);INVALID(a->positionAssignment);
   INVALID(a->goalGraphReceipt);INVALID(a->mapPath.push.heldNode);INVALID(s->rawGoal.node004c);
   INVALID(s->rawGoal.node0040);INVALID(s->claimGraph);INVALID(s->followPending);
   INVALID(f->identity);INVALID(captureState);INVALID(rec.clipNative);INVALID(rec.mapRegistration);
   DENY(ActorMapScriptedPositionFrame(&pose),invalidLease);
   DENY(ActorMapScriptedPositionFrame(&pose),failedPublish);
   DENY(ActorMapScriptedPositionFrame(&pose),g_entities[630].r.currentOrigin[1]);
   assert(delivered==2);
   retire=1;assert(!ActorMapScriptedPositionFrame(&pose)&&delivered==3);--rec.revision;
   retire=2;assert(!ActorMapScriptedPositionFrame(&pose)&&delivered==4);--a->critical.command_count;
   retire=3;assert(!ActorMapScriptedPositionFrame(&pose)&&delivered==5);retire=0;
   assert(OWNED==1);*a=saved;
#undef INVALID
#undef BYPASS
#undef OWNED
   puts("PASS post-INIT position on a live scripted leaf, repeat and owner retirement");
  }
  BAD_POS(a->spawnCompletion.serial);BAD_POS(a->goal.assignment);
  BAD_POS(a->initialGoalAssignment);BAD_POS(a->mapPath.frame);
  BAD_POS(a->goalGraphReceipt);BAD_POS(s->followPending);
  a->scriptedAux.link=FRESH_LINK_ATTACHED;
  assert(!ActorMapRestartPosition(&lease,a));
  a->initialGoalAssignment=2;
  assert(ActorMapRestartPosition(&lease,a));
  m->selectionSerial=2;a->mapPath.push.selection=1;
  a->mapPath.push.tree=1;a->mapPath.push.frame=m->lastSelectionFrame;
  assert(ActorMapRestartPosition(&lease,a));
  a->scriptedAux.link=FRESH_LINK_UNATTACHED;
  assert(ActorMapRestartPosition(&lease,a));
  BAD_POS(expiredLink);BAD_POS(a->spawnCompletion.serial);BAD_POS(a->mapPath.push.selection);
  BAD_POS(a->mapPath.push.frame);BAD_POS(a->mapPath.push.tree);BAD_POS(a->mapPath.push.heldNode);
  BAD_POS(a->mapPath.push.lower);BAD_POS(a->initialGoalAssignment);BAD_POS(a->positionAssignment);
  BAD_POS(a->pathGraphReceipt);BAD_POS(s->claimGraph);BAD_POS(a->goal.assigned);
  {
   C1MapPrevious previous={0};FreshPrefixCall prefix=c;
   rec.mapSelection=m->selectionSerial;
   assert(ActorMapPreviousOwner(&prefix,&previous,0));
   DENY(ActorMapPreviousOwner(&prefix,&previous,1),a->mapPath.push.registration);
   assert(ActorMapPreviousOwner(&prefix,&previous,1));
   rec.mapSelection=1;
  }
  a->scriptedAux.link=FRESH_LINK_ATTACHED;
  BAD_POS(expiredLink);BAD_POS(a->mapPath.push.selection);BAD_POS(a->mapPath.push.frame);
  BAD_POS(a->mapPath.push.lower);BAD_POS(a->spawnCompletion.serial);
  BAD_POS(a->initialGoalAssignment);BAD_POS(a->goal.assignment);BAD_POS(a->positionAssignment);
  a->turretMount.currentStack[0]=a->critical.stack[0]=2;
  a->combat.active=1;a->combat.receipt=a->goalGraphReceipt;
  s->enemyKnown=1;s->enemy=a->combat.enemy=lease.entity;
  assert(!ActorMapRestartPosition(&lease,a));
  a->mapPath.push.registration=17;
  assert(ActorMapRestartPosition(&lease,a)&&ActorMapScriptedPush(a,1,18));
  BAD_POS(a->combat.receipt);BAD_POS(a->combat.enemy.generation);BAD_POS(a->critical.stack[0]);
  assert(!ActorMapScriptedPush(a,1,17)&&!ActorMapScriptedPush(a,2,18));
   {
    cod1ActorRecord_t saved=*a;
    a->placedTargetApplied=1;a->dynamicTargetApplied=0;
    a->spawnCompletion.operation=a->spawnCompletion.serial=0;
    a->goal.assigned=expectNode=1;a->goal.assignment=3;
    a->goal.node.epoch=1;a->goal.node.index=7;a->goal.node.generation=1;
    a->initialGoalAssignment=a->positionAssignment=0;
    assert(ActorMapRestartPosition(&lease,a)&&ActorMapScriptedPush(a,1,18));
    BAD_POS(a->goal.node.generation);BAD_POS(a->goalGraphReceipt);BAD_POS(a->goal.position[1]);
    BAD_POS(a->spawnCompletion.operation);BAD_POS(a->spawnCompletion.serial);
    BAD_POS(a->dynamicTargetApplied);BAD_POS(a->positionAssignment);BAD_POS(a->initialGoalAssignment);
    BAD_POS(a->mapPath.push.tree);BAD_POS(a->mapPath.push.frame);BAD_POS(a->mapPath.push.selection);
    BAD_POS(a->mapPath.push.heldNode);BAD_POS(a->mapPath.push.lower);BAD_POS(a->mapPath.frame);
    BAD_POS(a->combat.receipt);BAD_POS(a->combat.enemy.generation);BAD_POS(expiredLink);
    a->mapPath.push.registration=0;assert(!ActorMapRestartPosition(&lease,a));
    *a=saved;expectNode=0;
   }
  a->goal.assignment=1;a->goal.changed=a->initialGoalAssignment=a->positionAssignment=0;
  assert(ActorMapRestartPosition(&lease,a)&&ActorMapScriptedPush(a,1,18));
  BAD_POS(a->goal.assignment);BAD_POS(a->goal.changed);BAD_POS(a->initialGoalAssignment);BAD_POS(a->positionAssignment);
  BAD_POS(a->combat.enemy.generation);BAD_POS(a->mapPath.push.frame);BAD_POS(expiredLink);
  a->mapPath.push.registration=0;assert(!ActorMapRestartPosition(&lease,a));
  s->enemyKnown=0;memset(&s->enemy,0,sizeof(s->enemy));
  *a=placed;
 }
 a->positionAssignment=a->initialGoalAssignment=0;assert(ActorControllerFreshDomain(a));
 a->positionAssignment=a->initialGoalAssignment=1;
 if(spawned){*a=initialSpawn;expectNode=1;}
 if(walked){
  /* The first walk reached the authored INIT node. PUSH 9 suspended
   * base 4 and still owns the selected tree on the second loop. */
  a->alive=1;a->initialGoalAssignment=a->goal.assignment=2;
  if(later){
   /* A new node after INIT was reached on foot, then the script
    * pushed a clip over the ordinary stop and replaced that clip. */
   a->initialGoalAssignment=0;a->goal.assignment=3;m->timer28=500;
   if(retarget){
    /* A live setgoalpos between clips supersedes the walked node. */
    a->goal.assigned=expectNode=0;memset(&a->goal.node,0,sizeof(a->goal.node));
    a->positionAssignment=a->goal.assignment;
   }
  }
  a->mapPath.push.tree=f->identity;a->mapPath.push.frame=m->lastSelectionFrame;
  a->mapPath.push.selection=1;rec.mapSelection=m->selectionSerial=2;
  a->mapPath.push.registration=17;
  rec.mapRegistration=notes.serial=notes.generation[n]=row->registrationGeneration=18;
  assert(ActorMapRestartPosition(&lease,a)&&ActorMapScriptedPush(a,1,18));
  BAD_POS(a->goal.node.generation);BAD_POS(a->goalGraphReceipt);BAD_POS(a->goal.position[1]);
  BAD_POS(a->goal.assigned);BAD_POS(a->positionAssignment);
  if(later){
   BAD_POS(m->timer28);BAD_POS(a->critical.top);BAD_POS(a->turretMount.currentTop);
   a->mapPath.push.registration=0;assert(!ActorMapRestartPosition(&lease,a));a->mapPath.push.registration=17;
   a->goal.assignment=1;assert(!ActorMapRestartPosition(&lease,a));a->goal.assignment=3;
   a->alive=0;assert(!ActorMapRestartPosition(&lease,a));a->alive=1;
  }else BAD_POS(a->goal.assignment);
  BAD_POS(a->initialGoalAssignment);BAD_POS(a->placedTargetApplied);BAD_POS(a->dynamicTargetApplied);
  BAD_POS(a->spawnCompletion.serial);BAD_POS(a->mapPath.push.selection);BAD_POS(a->mapPath.push.frame);
  BAD_POS(a->mapPath.push.tree);BAD_POS(a->mapPath.push.lower);BAD_POS(a->mapPath.push.heldNode);
  BAD_POS(a->combat.active);BAD_POS(a->combat.receipt);BAD_POS(a->turretMount.claimedNode40);
  BAD_POS(a->mapPath.frame);BAD_POS(a->pathGraphReceipt);BAD_POS(a->pathPlanning);BAD_POS(expiredLink);
  BAD_POS(s->rawGoal.node0040);BAD_POS(s->rawGoal.node004c);BAD_POS(s->claimGraph);BAD_POS(s->followPending);
  if(!later){
   a->scriptedAux.link=FRESH_LINK_ATTACHED;assert(!ActorMapRestartPosition(&lease,a));
   a->scriptedAux.link=FRESH_LINK_UNATTACHED;
   a->initialGoalAssignment=0;assert(!ActorMapRestartPosition(&lease,a));a->initialGoalAssignment=2;
  }
 }
 if(crew){
  /* The crew received setgoalpos during the first clip and a node
   * while a later clip was still running. Neither order owns a route. */
  a->alive=1;a->initialGoalAssignment=0;a->goal.assignment=2;
  assert(ActorMapRestartPosition(&lease,a));
  BAD_POS(a->goal.assigned);BAD_POS(a->goal.node.generation);BAD_POS(a->goalGraphReceipt);
  BAD_POS(a->goal.position[1]);BAD_POS(a->positionAssignment);BAD_POS(a->initialGoalAssignment);
  BAD_POS(a->spawnCompletion.serial);BAD_POS(a->placedTargetApplied);BAD_POS(a->dynamicTargetApplied);
  BAD_POS(a->mapPath.push.selection);BAD_POS(a->mapPath.push.heldNode);BAD_POS(a->mapPath.push.tree);
  BAD_POS(a->mapPath.push.frame);BAD_POS(a->mapPath.push.registration);BAD_POS(a->mapPath.push.lower);
  BAD_POS(a->combat.active);BAD_POS(a->combat.receipt);BAD_POS(a->turretMount.claimedNode40);
  BAD_POS(a->mapPath.frame);BAD_POS(a->pathGraphReceipt);BAD_POS(a->pathPlanning);BAD_POS(expiredLink);
  BAD_POS(a->critical.top);BAD_POS(a->turretMount.currentTop);BAD_POS(a->turretMount.currentStack[1]);
  BAD_POS(s->rawGoal.node0040);BAD_POS(s->rawGoal.node004c);BAD_POS(s->claimGraph);BAD_POS(s->followPending);
  a->scriptedAux.link=FRESH_LINK_ATTACHED;assert(!ActorMapRestartPosition(&lease,a));
  a->scriptedAux.link=FRESH_LINK_UNATTACHED;
  a->goal.assignment=1;assert(!ActorMapRestartPosition(&lease,a));
  a->firstScriptedNodeSelection=m->selectionSerial;assert(ActorMapRestartPosition(&lease,a));
  BAD_POS(a->firstScriptedNodeSelection);BAD_POS(a->goal.changed);BAD_POS(a->goal.node.generation);
  BAD_POS(a->mapPath.push.frame);BAD_POS(a->turretMount.claimedNode40);BAD_POS(a->spawnCompletion.serial);
  a->goal.changed=0;assert(!ActorMapRestartPosition(&lease,a));a->goal.changed=1;
  a->firstScriptedNodeSelection=0;a->goal.assignment=2;
  a->alive=0;assert(!ActorMapRestartPosition(&lease,a));a->alive=1;
 }
 if(stopped){
  /* A spawned ally reached a later node and was linked during STOP.
   * Keep the node, tree and exact live parent for the next idle. */
  a->alive=r->used=1;a->scriptedAux.link=FRESH_LINK_ATTACHED;
  cod1EntityLinks[lease.entity.slot].parent=rec.parent=(GscEntityRef){lease.entity.epoch,42,3};
  a->initialGoalAssignment=0;a->goal.assignment=3;
  if(stopPosition){
   a->goal.assigned=expectNode=0;memset(&a->goal.node,0,sizeof(a->goal.node));
   a->positionAssignment=a->goal.assignment;
  }
  a->mapPath.push.tree=f->identity;a->mapPath.push.frame=m->lastSelectionFrame;
  a->mapPath.push.selection=179;rec.mapSelection=m->selectionSerial=180;
  a->mapPath.push.registration=17;
  rec.mapRegistration=notes.serial=notes.generation[n]=row->registrationGeneration=18;
  assert(ActorMapRestartPosition(&lease,a)&&ActorMapScriptedPush(a,1,18));
  BAD_POS(a->goal.node.generation);BAD_POS(a->goalGraphReceipt);BAD_POS(a->goal.position[1]);
  BAD_POS(a->initialGoalAssignment);BAD_POS(a->positionAssignment);BAD_POS(a->goal.assigned);
  BAD_POS(a->spawnCompletion.serial);BAD_POS(a->dynamicTargetApplied);BAD_POS(a->placedTargetApplied);
  BAD_POS(a->combat.active);BAD_POS(a->combat.receipt);BAD_POS(a->turretMount.claimedNode40);
  BAD_POS(a->mapPath.push.frame);BAD_POS(a->mapPath.push.tree);BAD_POS(a->mapPath.push.selection);
  BAD_POS(a->mapPath.push.heldNode);BAD_POS(a->mapPath.push.lower);BAD_POS(expiredLink);
  BAD_POS(a->mapPath.frame);BAD_POS(a->pathGraphReceipt);BAD_POS(a->pathPlanning);
  BAD_POS(s->followPending);BAD_POS(s->claimGraph);BAD_POS(s->rawGoal.node0040);
  a->scriptedAux.link=FRESH_LINK_UNATTACHED;assert(!ActorMapRestartPosition(&lease,a));
  a->scriptedAux.link=FRESH_LINK_ATTACHED;a->goal.assignment=1;assert(!ActorMapRestartPosition(&lease,a));
  a->goal.assignment=3;a->mapPath.push.registration=0;assert(!ActorMapRestartPosition(&lease,a));
  a->mapPath.push.registration=17;
 }
 if(moving){
  /* The next clip retains the suspended combat base and its current
   * assignment, on foot or aboard a vehicle. */
  actual.stack[0]=a->turretMount.currentStack[0]=a->critical.stack[0]=follow?1:2;
  a->combat.active=1;a->combat.receipt=a->goalGraphReceipt;
  s->enemyKnown=1;s->enemy=a->combat.enemy=lease.entity;
  a->initialGoalAssignment=a->positionAssignment=0;
  if(follow){
   /* PUSH 9 left base 1 and released the physical node. The same
    * pending leader and position must survive the next REPLACE 9. */
   a->alive=r->used=1;a->positionAssignment=a->goal.assignment=position;
   s->rawGoal.entityGoal=leader.entity;s->followTime=level.previousTime;
   s->followPending=1;s->followDirect=!chain;s->chainGraph=a->goalGraphReceipt;
   s->followSerial=cod1Sentients[1].serial=leader.serial;
   if(chain){cod1Sentients[1].chainGraph=s->chainGraph;cod1Sentients[1].node0044=41;}
   assert(ActorFollowTarget(s)==cod1Sentients+1);
  }else if(seated){
   a->alive=r->used=1;a->scriptedAux.link=FRESH_LINK_ATTACHED;
   cod1EntityLinks[lease.entity.slot].parent=rec.parent=(GscEntityRef){lease.entity.epoch,42,3};
   a->positionAssignment=a->goal.assignment=position;
  }else if(vector||passenger){
   a->dynamicTargetApplied=1;a->placedTargetApplied=0;
   a->spawnCompletion.operation=95;a->spawnCompletion.serial=lease.serial;
   a->initialGoalAssignment=passenger?1:initial;
   a->positionAssignment=a->goal.assignment=passenger?1:position;
  }else{
   a->goal.assigned=expectNode=1;a->goal.assignment=30;
   a->goal.node.epoch=1;a->goal.node.index=7;a->goal.node.generation=1;
  }
  a->mapPath.push.tree=f->identity;a->mapPath.push.frame=m->lastSelectionFrame;
  a->mapPath.push.selection=179;rec.mapSelection=m->selectionSerial=180;
  a->mapPath.push.registration=17;
  rec.mapRegistration=notes.serial=notes.generation[n]=row->registrationGeneration=18;
  if(passenger){
   const C1FaceFrame clock=*f;
   C1MapGoalOwner first,check;
   GscEntityRef*parent=&cod1EntityLinks[lease.entity.slot].parent;
   *parent=rec.parent=(GscEntityRef){lease.entity.epoch,42,3};
   a->alive=r->used=1;a->scriptedAux.link=FRESH_LINK_ATTACHED;
   f->tick=level.previousTime;f->done=1;f->open=0;
   assert(ActorMapRestartPosition(&lease,a)&&ActorMapCaptureGoalOwner(&lease,&first,0)==5);
   assert(ActorMapCaptureGoalOwner(&lease,&check,1)<0);
   cod1ActorGoalBusy=1;
   assert(ActorMapCaptureGoalOwner(&lease,&check,0)==5&&!memcmp(&first,&check,sizeof(first)));
   cod1ActorGoalBusy=0;
#define BAD_ORDER(field) DENY(ActorMapCaptureGoalOwner(&lease,&check,0)>0,field)
   BAD_ORDER(a->mapPath.push.registration);BAD_ORDER(a->mapPath.push.tree);
   BAD_ORDER(a->mapPath.push.frame);BAD_ORDER(a->mapPath.push.selection);
   BAD_ORDER(a->mapPath.push.heldNode);BAD_ORDER(a->mapPath.push.lower);
   BAD_ORDER(a->combat.receipt);BAD_ORDER(a->combat.enemy.generation);
   BAD_ORDER(a->goalGraphReceipt);BAD_ORDER(a->positionAssignment);BAD_ORDER(a->initialGoalAssignment);
   BAD_ORDER(a->goal.position[1]);BAD_ORDER(a->spawnCompletion.serial);BAD_ORDER(rec.parent.generation);
   BAD_ORDER(a->critical.command_count);BAD_ORDER(a->mapPath.contact.serial);BAD_ORDER(s->followPending);
   BAD_ORDER(a->scriptedAux.prefix);BAD_ORDER(cod1MapTrees.projection[0].queued.selection);
   a->mapPath.push.registration=0;assert(ActorMapCaptureGoalOwner(&lease,&check,0)<0);
   a->mapPath.push.registration=17;
   /* Combat can also own the first position without a setgoalpos. */
   a->goal.changed=a->positionAssignment=a->initialGoalAssignment=0;
   assert(ActorMapCaptureGoalOwner(&lease,&check,0)==5);
   BAD_ORDER(a->goal.assignment);BAD_ORDER(a->goal.changed);
   /* A subsequent node supersedes that position, preserving the PUSH. */
   a->goal.changed=a->goal.assigned=expectNode=1;++a->goal.assignment;
   a->goal.node.epoch=1;a->goal.node.index=7;a->goal.node.generation=1;
   assert(ActorMapCaptureGoalOwner(&lease,&check,0)==5);
   BAD_ORDER(a->goal.node.generation);BAD_ORDER(a->initialGoalAssignment);BAD_ORDER(a->positionAssignment);
#undef BAD_ORDER
   a->scriptedAux.link=FRESH_LINK_UNATTACHED;assert(!ActorMapRestartPosition(&lease,a));
   a->scriptedAux.link=FRESH_LINK_ATTACHED;*f=clock;
  }
  assert(ActorMapRestartPosition(&lease,a)&&ActorMapScriptedPush(a,1,18));
  BAD_POS(a->goal.node.generation);BAD_POS(a->goalGraphReceipt);BAD_POS(a->goal.position[1]);
  if(vector){
   if(follow){
    BAD_POS(a->spawnCompletion.operation);BAD_POS(a->combat.coverRoot);
    BAD_POS(a->mapPath.contact.serial);BAD_POS(a->pathGraphReceipt);BAD_POS(a->pathPlanning);
    BAD_POS(a->turretMount.claimedNode40);BAD_POS(a->turretMount.currentTop);
    BAD_POS(a->critical.top);BAD_POS(a->critical.stack[1]);BAD_POS(a->turretMount.currentStack[1]);
    BAD_POS(a->scriptedAux.link);BAD_POS(s->followPending);BAD_POS(s->claimGraph);
    BAD_POS(s->rawGoal.node0040);BAD_POS(s->rawGoal.node004c);BAD_POS(s->chainGraph);
    BAD_POS(s->followSerial);BAD_POS(cod1Sentients[1].serial);
    BAD_POS(s->rawGoal.entityGoal.epoch);BAD_POS(s->rawGoal.entityGoal.generation);
    BAD_POS(s->rawGoal.entityGoal.slot);BAD_POS(cod1SentientByEntity[0]);
    BAD_POS(a->defaults.pathWords[(0x6f4-0x374)/4]);
    s->followTime=level.time+1;assert(!ActorMapRestartPosition(&lease,a));s->followTime=level.previousTime;
    s->followPending=0;s->rawGoal.entityGoal=(GscEntityRef){0};
    assert(!ActorMapRestartPosition(&lease,a));s->followPending=1;s->rawGoal.entityGoal=leader.entity;
    a->alive=0;assert(!ActorMapRestartPosition(&lease,a));a->alive=1;
    if(chain){
     BAD_POS(cod1Sentients[1].chainGraph);
     cod1Sentients[1].node0044=0;assert(!ActorMapRestartPosition(&lease,a));cod1Sentients[1].node0044=41;
    }
   }else if(seated){
    BAD_POS(a->spawnCompletion.operation);
    a->scriptedAux.link=FRESH_LINK_UNATTACHED;assert(!ActorMapRestartPosition(&lease,a));
    a->scriptedAux.link=FRESH_LINK_ATTACHED;
   }else{
    a->spawnCompletion.operation=0;assert(!ActorMapRestartPosition(&lease,a));a->spawnCompletion.operation=95;
   }
   /* Reusing the previous INIT revision loses the exact assignment.
    * A first position with no INIT revision also lacks an issuer. */
   a->positionAssignment=a->goal.assignment=position==1?2:1;
   assert(!ActorMapRestartPosition(&lease,a));
   a->positionAssignment=a->goal.assignment=position;
   if(initial){
    --a->initialGoalAssignment;assert(!ActorMapRestartPosition(&lease,a));++a->initialGoalAssignment;
    BAD_POS(s->followPending);BAD_POS(s->claimGraph);BAD_POS(s->rawGoal.node0040);
    BAD_POS(a->pathGraphReceipt);BAD_POS(a->pathPlanning);BAD_POS(a->turretMount.claimedNode40);
    BAD_POS(a->mapPath.contact.serial);BAD_POS(a->mapPath.goal);BAD_POS(a->mapPath.source);
    BAD_POS(a->defaults.pathWords[(0x6f4-0x374)/4]);
   }
   BAD_POS(a->goal.assigned);BAD_POS(a->goal.assignment);
  }else if(passenger){
   a->spawnCompletion.operation=0;assert(!ActorMapRestartPosition(&lease,a));a->spawnCompletion.operation=95;
  }else BAD_POS(a->spawnCompletion.operation);
  BAD_POS(a->spawnCompletion.serial);
  BAD_POS(a->placedTargetApplied);BAD_POS(a->dynamicTargetApplied);
  BAD_POS(a->positionAssignment);BAD_POS(a->initialGoalAssignment);
  BAD_POS(a->mapPath.push.tree);BAD_POS(a->mapPath.push.frame);BAD_POS(a->mapPath.push.selection);
  BAD_POS(a->mapPath.push.heldNode);BAD_POS(a->mapPath.push.lower);BAD_POS(a->mapPath.frame);
  BAD_POS(a->combat.receipt);BAD_POS(a->combat.enemy.generation);BAD_POS(expiredLink);
  a->mapPath.push.registration=0;assert(!ActorMapRestartPosition(&lease,a));
  a->mapPath.push.registration=17;
 }
 if(ended){
  /* The final update retired the token but EXIT9 has not run yet. */
  rec.value.clip=0;rec.endOrdinal=n;rec.endFrame=f->frame-1;rec.endTree=rec.mapIdentity;
  rec.endSelection=rec.mapSelection;rec.endRegistration=rec.mapRegistration;rec.endSlot=rec.mapSlot;
  notes.nameCount=notes.generation[n]=row->registrationGeneration=0;names[n][0]=0;
  notes.flags[n].token=0;notes.flags[n].cursor=-1;row->flag=notes.flags[n];
#define BAD_END(x) DENY(ActorMapPreviousOwner(&c,&old,0),x)
  BAD_END(rec.endOrdinal);BAD_END(rec.endSlot);BAD_END(rec.endRegistration);BAD_END(rec.endFrame);
  BAD_END(rec.endTree);BAD_END(rec.endSelection);BAD_END(rec.value.clip);BAD_END(rec.value.mode);
  BAD_END(notes.flags[n].token);BAD_END(notes.pending[n]);BAD_END(row->registrationGeneration);
  BAD_END(notes.nameCount);BAD_END(rec.clipNative);BAD_END(row->server.rate);
  rec.endFrame--;assert(!ActorMapPreviousOwner(&c,&old,0));rec.endFrame++;
  rec.revision=2;assert(!ActorMapPreviousOwner(&c,&old,0));rec.revision=113;
#undef BAD_END
 }
 assert(ActorMapPreviousOwner(&c,&old,0)&&c.previousRecord==&rec&&old.dispatch==113);
#define BAD_PRE(x) DENY(ActorMapPreviousOwner(&c,&old,1),x)
 if(moving){BAD_PRE(a->mapPath.push.registration);BAD_PRE(a->combat.enemy.generation);}
 if(follow){BAD_PRE(s->followSerial);BAD_PRE(s->rawGoal.entityGoal.generation);BAD_PRE(s->chainGraph);}
 if(walked){BAD_PRE(a->mapPath.push.registration);BAD_PRE(a->mapPath.push.frame);}
 if(stopped||seated){
  BAD_PRE(a->mapPath.push.registration);BAD_PRE(rec.parent.generation);
  BAD_PRE(cod1EntityLinks[lease.entity.slot].parent.generation);
 }
 BAD_PRE(graph);BAD_PRE(a->initialGoalAssignment);BAD_PRE(a->critical.command_count);
 BAD_PRE(rec.updated);BAD_PRE(rec.revision);BAD_PRE(rec.endOrdinal);BAD_PRE(rec.lease.entity.generation);
 BAD_PRE(rec.mapSlot);BAD_PRE(rec.mapSelection);BAD_PRE(rec.mapRegistration);BAD_PRE(rec.resources);
 BAD_PRE(notes.pending[n]);BAD_PRE(notes.pendingTick[n]);BAD_PRE(notes.generation[n]);BAD_PRE(notes.flags[n].token);
 BAD_PRE(f->count);BAD_PRE(f->nextNote);BAD_PRE(f->identity);BAD_PRE(row->generation);
 BAD_PRE(row->registrationGeneration);BAD_PRE(cod1MapTrees.projection[0].queued.selection);
 cod1NormalRecords[0]=NULL;assert(!ActorMapPreviousOwner(&c,&old,1));cod1NormalRecords[0]=&rec;
 assert(ActorMapPreviousOwner(&c,&old,1));
 old.review.tx.tree=&x->tree;old.review.tx.revision=x->tree.revision;
 if(ended){
  DENY(ActorMapPreviousCommit(&c,&old,&admitted),rec.endRegistration);
  DENY(ActorMapPreviousCommit(&c,&old,&admitted),old.review.tx.count);
  DENY(ActorMapPreviousCommit(&c,&old,&admitted),old.review.tx.revision);
  DENY(ActorMapPreviousCommit(&c,&old,&admitted),old.dispatch);
  assert(!admitted&&!a->critical.command_count);
 }
 assert(ActorMapPreviousCommit(&c,&old,&admitted)&&admitted==1);
 if(ended)assert(x->tree.revision==1&&r->revision==1&&!rec.value.clip&&
    cod1MapTrees.projection[0].queued.registration==rec.endRegistration);
 assert(!ActorMapPreviousOwner(&c,&old,1)&&cod1NormalRecords[0]==&rec);
 assert(a->critical.command_count==1&&a->critical.commands[0].operation==1&&a->critical.commands[0].state==9);
 assert(!notes.nameCount&&!notes.generation[n]&&!row->registrationGeneration&&row->server.phase==1);
 aux->prefix=FRESH_PREFIX_QUEUE_COMMITTED;aux->admitted=1;++aux->revision;
 {
  U tree=x->tree.revision,revision=r->revision,serial=notes.serial;
  C1MapQueued*pending=&cod1MapTrees.projection[0].queued;
  FreshPrefixCall again={0};
  C1MapPrevious replay={0};
  again.lease=lease;again.scriptedRevision=12;again.treeIdentity=1;
  assert(ActorMapPreviousOwner(&again,&replay,0)&&replay.queued.selection==m->selectionSerial);
  replay.review.tx.tree=&x->tree;replay.review.tx.revision=tree;admitted=0;
  DENY(ActorMapPreviousOwner(&again,&replay,1),pending->aux);
  DENY(ActorMapPreviousOwner(&again,&replay,1),pending->slot);
  DENY(ActorMapPreviousOwner(&again,&replay,1),pending->registration);
  DENY(ActorMapPreviousOwner(&again,&replay,1),f->frame);
  DENY(ActorMapPreviousOwner(&again,&replay,1),row->registrationGeneration);
  DENY(ActorMapPreviousOwner(&again,&replay,1),a->critical.command_count);
  DENY(ActorMapPreviousOwner(&again,&replay,1),aux->admitted);
  DENY(ActorMapPreviousCommit(&again,&replay,&admitted),pending->record);
  DENY(ActorMapPreviousCommit(&again,&replay,&admitted),replay.review.tx.count);
  assert(!admitted&&pending->aux==4&&ActorMapPreviousOwner(&again,&replay,1));
  assert(ActorMapPreviousCommit(&again,&replay,&admitted)&&admitted==1);
  ++aux->revision;
  assert(pending->aux==aux->revision&&a->critical.command_count==1&&!notes.generation[n]);
  assert(x->tree.revision==tree&&r->revision==revision&&notes.serial==serial);
  assert(!ActorMapPreviousCommit(&again,&replay,&admitted));
 }
 f->open=0;f->done=1;
 o.lease=lease;o.epoch=o.map.bank.epoch=1;o.map.bank.program=19;o.kind=C1CTRL_SELECT;o.now=level.time;
 o.q.step.frame_generation=f->frame;o.q.step.runtime_identity=r->runtime;o.q.step.catalog_identity=r->catalog;
 o.resourceRevision=rec.resources;o.treeOwnerIdentity=1;o.recordPointerBefore=&rec;o.recordBefore=rec;
 o.before=&before;o.stage=&stage;stage=before=*a;*q=cod1MapTrees.projection[0].queued;
 assert(q->selection==m->selectionSerial&&q->ordinal==n&&q->aux==5&&q->record==113);
 assert(ActorMapQueuedRebind(&lease,a,r,&rec));
 DENY(ActorMapQueuedRebind(&lease,a,r,&rec),rec.mapRegistration);
 DENY(ActorMapQueuedRebind(&lease,a,r,&rec),rec.revision);
 DENY(ActorMapQueuedRebind(&lease,a,r,&rec),aux->revision);
 DENY(ActorMapQueuedRebind(&lease,a,r,&rec),a->critical.commands[0].operation);
 DENY(ActorMapQueuedRebind(&lease,a,r,&rec),f->frame);
 if(!spawned&&!moving){
  cod1ActorRecord_t detached=*a;
  C1MapQueued*pending=&cod1MapTrees.projection[0].queued;
  detached.goal.assignment=detached.initialGoalAssignment=detached.positionAssignment=detached.goalGraphReceipt=0;
#define NODE() ActorMapDetachedNode(&lease,&detached,r,&rec)
  assert(!NODE());pending->detached=1;assert(NODE());
  DENY(NODE(),pending->detached);DENY(NODE(),pending->record);DENY(NODE(),pending->aux);
  DENY(NODE(),rec.parent.slot);DENY(NODE(),rec.parent.generation);DENY(NODE(),rec.parent.epoch);
  DENY(NODE(),detached.goal.assigned);DENY(NODE(),detached.positionAssignment);
  DENY(NODE(),detached.spawnCompletion.operation);DENY(NODE(),detached.goalGraphReceipt);
  DENY(NODE(),detached.scriptedAux.link);DENY(NODE(),detached.mapPath.push.selection);
  DENY(NODE(),detached.combat.active);DENY(NODE(),detached.critical.commands[0].state);
  DENY(NODE(),expiredLink);DENY(NODE(),rec.revision);DENY(NODE(),f->frame);
  assert(NODE());pending->detached=0;assert(!NODE());
#undef NODE
  /* The same command can replace a spawned idle without an unlink.
   * Only a first position may attach to that outgoing record. */
  detached.alive=1;detached.goal.changed=0;
  detached.placedTargetApplied=0;detached.dynamicTargetApplied=1;
  detached.spawnCompletion.operation=84;detached.spawnCompletion.serial=lease.serial;
#define POSITION() ActorMapQueuedPosition(&lease,&detached,r,&rec)
  assert(POSITION()&&!ActorMapDetachedNode(&lease,&detached,r,&rec));
  DENY(POSITION(),pending->detached);DENY(POSITION(),pending->record);DENY(POSITION(),pending->aux);
  DENY(POSITION(),rec.parent.slot);DENY(POSITION(),rec.parent.generation);DENY(POSITION(),rec.parent.epoch);
  DENY(POSITION(),rec.updated);DENY(POSITION(),rec.mapRegistration);DENY(POSITION(),rec.value.clip);
  DENY(POSITION(),detached.goal.assigned);DENY(POSITION(),detached.goal.assignment);
  DENY(POSITION(),detached.initialGoalAssignment);DENY(POSITION(),detached.positionAssignment);
  DENY(POSITION(),detached.placedTargetApplied);DENY(POSITION(),detached.spawnCompletion.serial);
  DENY(POSITION(),detached.goalGraphReceipt);DENY(POSITION(),detached.pathGraphReceipt);
  DENY(POSITION(),detached.scriptedAux.link);DENY(POSITION(),detached.mapPath.push.selection);
  DENY(POSITION(),detached.mapPath.push.lower);DENY(POSITION(),detached.mapPath.push.heldNode);
  DENY(POSITION(),detached.mapPath.contact.serial);DENY(POSITION(),detached.mapPath.frame);
  DENY(POSITION(),s->rawGoal.node0040);DENY(POSITION(),s->rawGoal.node004c);
  DENY(POSITION(),s->rawGoal.entityGoal.slot);DENY(POSITION(),s->followPending);DENY(POSITION(),s->claimGraph);
  DENY(POSITION(),detached.combat.active);DENY(POSITION(),detached.critical.commands[0].state);
  DENY(POSITION(),expiredLink);DENY(POSITION(),f->frame);
  detached.spawnCompletion.operation=0;assert(!POSITION());detached.spawnCompletion.operation=84;
  detached.alive=0;assert(!POSITION());detached.alive=1;
  assert(POSITION());
  /* The first vector may precede the vehicle's unlink. The linked
   * REPLACE keeps the same disarmed record on both position reads. */
  {
   const cod1ActorRecord_t saved=*a;
   C1MapGoalOwner first,check;
   GscEntityRef*parent=&cod1EntityLinks[lease.entity.slot].parent;
   *a=detached;a->scriptedAux.link=FRESH_LINK_ATTACHED;
   *parent=rec.parent=(GscEntityRef){lease.entity.epoch,241,7};
   cod1GenericMapOwner.program=19;cod1GenericMapOwner.epoch=lease.entity.epoch;
   cod1ScriptedResources.revision=rec.resources;r->used=1;
   assert(ActorMapCaptureGoalOwner(&lease,&first,1)==1&&first.record==&rec);
   assert(ActorMapCaptureGoalOwner(&lease,&check,0)==4&&!memcmp(&first,&check,sizeof(first)));
   cod1ActorGoalBusy=1;
#define READ_NODE() (ActorMapCaptureGoalOwner(&lease,&check,0)==4)
   assert(READ_NODE()&&!memcmp(&first,&check,sizeof(first)));
   DENY(READ_NODE(),parent->generation);DENY(READ_NODE(),rec.parent.slot);
   DENY(READ_NODE(),rec.parent.epoch);DENY(READ_NODE(),expiredLink);
   DENY(READ_NODE(),pending->detached);DENY(READ_NODE(),pending->record);
   DENY(READ_NODE(),pending->aux);DENY(READ_NODE(),a->critical.commands[0].state);
   DENY(READ_NODE(),a->initialGoalAssignment);DENY(READ_NODE(),a->positionAssignment);
   DENY(READ_NODE(),a->goal.assignment);DENY(READ_NODE(),a->pathGraphReceipt);
   DENY(READ_NODE(),a->mapPath.push.selection);DENY(READ_NODE(),a->combat.active);
   DENY(READ_NODE(),s->rawGoal.node0040);DENY(READ_NODE(),rec.updated);
   assert(READ_NODE()&&!memcmp(&first,&check,sizeof(first)));
#undef READ_NODE
#define READ_VECTOR() (ActorMapCaptureGoalOwner(&lease,&check,1)==1)
   assert(READ_VECTOR()&&!memcmp(&first,&check,sizeof(first)));
   DENY(READ_VECTOR(),parent->generation);DENY(READ_VECTOR(),rec.parent.slot);
   DENY(READ_VECTOR(),rec.parent.epoch);DENY(READ_VECTOR(),expiredLink);
   DENY(READ_VECTOR(),pending->detached);DENY(READ_VECTOR(),pending->record);
   DENY(READ_VECTOR(),pending->aux);DENY(READ_VECTOR(),a->critical.commands[0].operation);
   DENY(READ_VECTOR(),a->goal.assignment);DENY(READ_VECTOR(),a->initialGoalAssignment);
   DENY(READ_VECTOR(),a->positionAssignment);DENY(READ_VECTOR(),a->pathGraphReceipt);
   DENY(READ_VECTOR(),a->combat.active);DENY(READ_VECTOR(),s->rawGoal.node0040);
   DENY(READ_VECTOR(),a->mapPath.push.selection);DENY(READ_VECTOR(),rec.updated);
   assert(READ_VECTOR()&&!memcmp(&first,&check,sizeof(first)));cod1ActorGoalBusy=0;
   a->goal.changed=a->goal.assignment=a->positionAssignment=a->goalGraphReceipt=1;
   assert(!READ_VECTOR()&&!a->initialGoalAssignment&&ActorMapRestartPosition(&lease,a));
   before=stage=*a;o.recordBefore=rec;
   assert(ActorControllerRecordDomain(&o,a)&&ActorMapReplaceRow(&o,&stage));
   DENY(ActorControllerRecordDomain(&o,a),before.positionAssignment);
   DENY(ActorControllerRecordDomain(&o,a),before.initialGoalAssignment);
   DENY(ActorMapRestartPosition(&lease,a),a->mapPath.push.heldNode);
   DENY(ActorMapRestartPosition(&lease,a),a->turretMount.claimedNode40);
   a->goal.assignment=a->positionAssignment=2;
   assert(!ActorMapRestartPosition(&lease,a));
   *a=before=stage=saved;*parent=rec.parent=(GscEntityRef){0};o.recordBefore=rec;r->used=0;
#undef READ_VECTOR
   puts("PASS first passenger node or vector during queued replacement, unchanged parent and restart");
  }
  detached.goal.assignment=detached.positionAssignment=detached.goalGraphReceipt=1;
  assert(!POSITION()&&ActorMapRestartPosition(&lease,&detached));
#undef POSITION
 }
 if(!spawned&&!moving){cod1ActorRecord_t fresh=*a;
  fresh.positionAssignment=0;
  assert(ActorControllerFreshDomain(&fresh)&&ActorControllerRecordDomain(&o,&fresh));
  o.map.bank.program=0;o.before=NULL;
  assert(ActorControllerRecordDomain(&o,&fresh)&&!ActorControllerRecordDomain(&o,a));
  o.before=&before;o.map.bank.program=19;
 }
 assert(ActorControllerRecordDomain(&o,a)&&ActorControllerRecordDomain(&o,&stage)&&ActorMapReplaceRow(&o,&stage));
#define BAD_Q(x) DENY(ActorControllerRecordDomain(&o,a),x)
 if(ended){
  BAD_Q(rec.endSlot);BAD_Q(rec.endRegistration);BAD_Q(rec.endTree);BAD_Q(rec.endSelection);
  BAD_Q(rec.value.clip);BAD_Q(rec.endOrdinal);BAD_Q(rec.value.mode);
  puts("PASS completed clip, intact tree and registration through a new queue and SELECT");
 }
 BAD_Q(o.kind);BAD_Q(o.q.step.locomotion_source);BAD_Q(o.map.bank.epoch);BAD_Q(o.q.step.frame_generation);
 BAD_Q(o.lease.entity.generation);BAD_Q(o.lease.serial);BAD_Q(o.treeOwnerIdentity);BAD_Q(o.resourceRevision);
 BAD_Q(o.map.exited9);BAD_Q(before.goal.assignment);BAD_Q(before.initialGoalAssignment);
 BAD_Q(before.positionAssignment);BAD_Q(before.goalGraphReceipt);BAD_Q(before.goal.position[2]);
 if(spawned){BAD_Q(before.goal.node.generation);BAD_Q(a->spawnCompletion.serial);BAD_Q(a->placedTargetApplied);}
 if(stopped||seated){
  BAD_Q(a->mapPath.push.registration);BAD_Q(rec.parent.generation);
  BAD_Q(cod1EntityLinks[lease.entity.slot].parent.generation);
 }
 if(moving){BAD_Q(before.goal.node.generation);BAD_Q(a->mapPath.push.registration);
  BAD_Q(a->combat.enemy.generation);BAD_Q(a->placedTargetApplied);}
 if(follow){BAD_Q(s->followSerial);BAD_Q(s->rawGoal.entityGoal.generation);BAD_Q(cod1Sentients[1].serial);}
 BAD_Q(q->ordinal);BAD_Q(q->record);BAD_Q(q->frame);BAD_Q(q->registration);BAD_Q(q->slot);BAD_Q(q->aux);
 /* Keep the queue and its projection in agreement while invalidating a single issuer field. */
#define BAD_ISSUE(x) do{++q->x;++cod1MapTrees.projection[0].queued.x;assert(!ActorControllerRecordDomain(&o,a)); \
 --q->x;--cod1MapTrees.projection[0].queued.x;++negative;}while(0)
 BAD_ISSUE(lease);BAD_ISSUE(identity);BAD_ISSUE(frame);BAD_ISSUE(selection);BAD_ISSUE(registration);
 BAD_ISSUE(slot);BAD_ISSUE(record);BAD_ISSUE(aux);BAD_ISSUE(ordinal);
 BAD_Q(aux->revision);BAD_Q(aux->record);BAD_Q(expiredLink);BAD_Q(m->selectionSerial);BAD_Q(m->force250);
 BAD_Q(a->critical.command_count);BAD_Q(a->critical.commands[0].operation);BAD_Q(a->critical.commands[0].state);
 BAD_Q(notes.generation[n]);BAD_Q(notes.pending[n]);BAD_Q(row->generation);BAD_Q(row->registrationGeneration);
 BAD_Q(rec.lease.entity.generation);BAD_Q(rec.revision);BAD_Q(rec.updated);BAD_Q(rec.endFrame);BAD_Q(graph);
 DENY(ActorControllerRecordDomain(&o,&stage),stage.goal.assignment);
 cod1NormalRecords[0]=NULL;assert(!ActorControllerRecordDomain(&o,a));cod1NormalRecords[0]=&rec;
 o.recordPointerBefore=NULL;assert(!ActorControllerRecordDomain(&o,a));o.recordPointerBefore=&rec;
 queue=a->critical;o.replacing9=1;
 assert(Cod1ActorStateConsume(&actual,&queue,o.now,&callbacks));
 assert(releases==1&&o.map.exited9&&!o.replacing9&&!cod1NormalRecords[0]&&!o.recordPointerBefore);
 assert(actual.top==1&&actual.stack[0]==(follow?1:moving?2:4)&&actual.stack[1]==9&&!queue.command_count);
 assert(stage.scriptedController.force250&&stage.scriptedAux.record==FRESH_AUX_EMPTY&&stage.scriptedAux.revision==6);
 stage.critical=queue;*a=before=stage;
 assert(ActorControllerRecordDomain(&o,a)&&!ActorMapReplaceRow(&o,&stage));
 {int out=0;o.replacing9=1;
  assert(!ActorControllerStateCallback(&o,COD1_ACTOR_STATE_EXIT,9,9,&out)&&releases==1);
  o.replacing9=0;
 }
 BAD_Q(a->critical.command_count);BAD_Q(aux->record);BAD_Q(aux->revision);BAD_Q(notes.pending[n]);
 BAD_Q(o.lease.entity.generation);BAD_Q(graph);BAD_Q(expiredLink);BAD_Q(before.goal.position[0]);
 if(follow){BAD_Q(s->followPending);BAD_Q(s->chainGraph);BAD_Q(s->rawGoal.node0040);}
 cod1NormalRecords[0]=&rec;assert(!ActorControllerRecordDomain(&o,a));cod1NormalRecords[0]=NULL;
 o.recordPointerBefore=&rec;assert(!ActorControllerRecordDomain(&o,a));o.recordPointerBefore=NULL;
 o.map.exited9=0;assert(!ActorControllerRecordDomain(&o,a));o.map.exited9=1;
 m->force250=0;before=stage=*a;assert(ActorControllerRecordDomain(&o,a));
 seal.identity=o.treeOwnerIdentity;seal.queued=*q;
 assert(!ActorMapStartPredecessor(&seal,&lease,a,r,f));
 if(a->mapPath.push.selection)
  ActorMapRenewPush(a,actual.stack[0],m->selectionSerial,f->frame,q->registration);
 ++m->selectionSerial;m->lastSelectionFrame=f->frame;
 assert(!ActorControllerRecordDomain(&o,a)&&ActorMapStartPredecessor(&seal,&lease,a,r,f));
 if(moving||stopped){
  assert(ActorMapRestartPosition(&lease,a)&&a->goal.assignment==(stopped?3:vector?position:passenger?2:30));
  assert(a->initialGoalAssignment==initial&&a->positionAssignment==(stopPosition?3:position)&&
         a->goal.assigned==(!vector&&!stopPosition));
  assert(ActorMapScriptedPush(a,1,19)&&!ActorMapScriptedPush(a,1,18));
  if(follow)assert(ActorFollowTarget(s)==cod1Sentients+1&&s->followPending&&
      !s->claimGraph&&!s->rawGoal.node0040&&!a->mapPath.push.heldNode&&!a->turretMount.claimedNode40);
 }else if(walked){
  assert(ActorMapRestartPosition(&lease,a)&&a->goal.assignment==(later?3:2)&&a->initialGoalAssignment==(later?0:2));
  assert(a->goal.assigned==!retarget&&a->positionAssignment==(retarget?3:0));
  assert(ActorMapScriptedPush(a,1,19)&&!ActorMapScriptedPush(a,1,18));
 }else if(crew){
  assert(ActorMapRestartPosition(&lease,a)&&a->goal.assignment==2&&!a->initialGoalAssignment);
  assert(a->goal.assigned&&!a->positionAssignment&&!a->mapPath.push.selection);
 }else assert(ActorMapRestartPosition(&lease,a)&&a->goal.assignment==1&&a->initialGoalAssignment==1);
 DENY(ActorMapStartPredecessor(&seal,&lease,a,r,f),seal.queued.selection);
 DENY(ActorMapStartPredecessor(&seal,&lease,a,r,f),aux->revision);
 DENY(ActorMapStartPredecessor(&seal,&lease,a,r,f),row->generation);
 cod1MapTrees.projection[0].queued=(C1MapQueued){0};
 assert(!ActorMapStartPredecessor(&seal,&lease,a,r,f)&&releases==1);
 printf("PASS retained %s, queued 9 -> EXIT9 -> ENTER9 -> next MAIN, %d rejected mutations\n",
         chain?"suspended cover and pending chain":follow?"suspended cover and direct follow":
         stopPosition?"stopped passenger position":seated?"placed passenger position":
         initial==2?"spawn combat revised INIT":initial?"spawn combat INIT":vector?"spawn combat position":
         stopped?"linked stopped passenger node":passenger?"linked combat passenger node":moving?"placed combat node":
         retarget?"revised walked position":later?"walked later node":walked?"walked INIT node":crew?"revised crew node":spawned?"spawn node":"INIT position",negative);
 return 0;
}
"""

def source():
    def function(text, name):
        start = re.search(r"^static (?:(?:int|void|uint64_t) |cod1SentientRecord_t \*)" + name + r"\([^;]*\)\s*\{", text, re.M).start()
        return text[start:text.index("\n}", start) + 2]

    def read(name):
        rel = Path("src/game/gsc_host") / ("g_cod1_actor_" + name + ".inc")
        path = ROOT / "tools/source-revisions/campaign" / rel
        return (path if path.exists() else ROOT / rel).read_text(encoding="utf-8")

    parts = []
    for name, functions in (
        ("entity_goal", "ActorFollowTarget"),
        ("scripted_controller", "ActorControllerUnrouted ActorMapScriptedBase ActorMapScriptedPush ActorMapRawGoalCurrent ActorControllerFreshDomain ActorMapRevisedCrewNode ActorMapScriptedGoal ActorMapStoppedScriptGoal ActorMapRenewPush ActorMapRestartPosition ActorMapRestartSelection ActorMapScriptedPredecessor ActorControllerRecordDomain"),
        ("map_route", "ActorMapPositionFields ActorMapPositionOnGraph ActorMapPositionBound ActorMapStoredGoal"),
        ("map_update", "ActorMapRecordTracks ActorMapRegisteredLeaf ActorMapLiveRecord"),
        ("path_step", "ActorMapScriptedPositionOwner ActorMapScriptedPositionFrame"),
        ("map_previous", "ActorMapPrefixFrame"),
        ("map_queued", "ActorMapDisarmedLeaf ActorMapQueuedTree ActorMapReplacementLeaf ActorMapQueuedSelection ActorMapReplaceRow"),
        ("map_record", "ActorMapQueuedRebind ActorMapDetachedNode ActorMapQueuedPosition ActorMapLinkedNode"),
        ("scripted_controller", "ActorMapScriptedStack ActorMapSpawnGoalCurrent ActorMapUnlinkedPassenger ActorMapScriptedClockOwner ActorMapScriptedGoalPath ActorMapCaptureGoalOwner"),
        ("map_previous", "ActorMapPreviousOwner ActorMapStageDisarm ActorMapPreviousCommit"),
        ("scripted_controller", "ActorControllerActualCommit"),
        ("map_previous", "ActorMapSequenceExit ActorMapSequenceOwner ActorMapSequencePop"),
        ("scripted_controller", "ActorControllerRouteEmptyEnter ActorControllerExitNine ActorControllerStateCallback"),
        ("map_record", "ActorMapStartPredecessor"),
    ):
        text = read(name)
        parts.extend(function(text, item) for item in functions.split())
    return FIXTURE.replace("@BODY@", "\n".join(parts))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "src/game"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)
        for mode in ("spawn-node", "crew-node", "walk-node", "walk-later-node", "walk-later-position", "walk-end-position", "combat-node", "combat-position", "combat-initial", "combat-initial-revised", "passenger-node", "stopped-passenger", "stopped-position", "placed-position", "cover-follow", "cover-chain"):
            subprocess.run([path / "work.exe", mode], cwd=path, check=True)

if __name__ == "__main__":
    main()
