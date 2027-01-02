"""Pin a position retained after scripted movement without creating a node goal."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "cod1_gsc/gsc_map_ordinary_source.h"
#include "g_cod1_actor_scripted_queue_core.h"
#include "g_cod1_actor_state_consumer_core.h"
typedef struct {uint64_t epoch;unsigned index,generation;} GscNodeRef;
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
enum {COD1_ACTOR_LEASE_ACTOR=1,COD1_ACTOR_LEASE_PLAYER=2,ENTITYNUM_WORLD=2046};
typedef struct {GscEntityRef entity;unsigned actorIndex,sentientIndex;uint64_t serial;unsigned kind;} cod1ActorLease_t;
typedef struct {GscEntityRef ref;uint64_t actorSerial;} C1ContactOwner;
static int ActorContactCurrent(unsigned hit,const C1ContactOwner*c){
 return hit==2046?(!c->ref.epoch&&!c->ref.slot&&!c->ref.generation&&!c->actorSerial):
     hit==37&&c->ref.slot==37&&c->ref.epoch==8&&c->ref.generation==4;
}
typedef struct {int assigned;GscNodeRef node;float position[3];uint64_t assignment;int changed;} cod1ActorGoalSnapshot_t;
typedef struct {
 int mounted,claimedNode40,currentStack[4],currentTop,initialized,pendingOwnerNotify,pendingStateNotify,pendingStand;
 uint64_t serial;
 GscEntityRef occupiedGun,requestedGun;
} cod1ActorTurretMount_t;
typedef struct {int nativeClass268,initialized,initTask,entered,resumed4,invalid,force250,currentSource,timer28,criticalEnteredMs,base_entered_ms,lastCategory258,requestedCategory260,painHeldNode;uint64_t selectionSerial,actorSerial,lastSelectionFrame,runtime,catalog;} cod1ActorScriptedController_t;
typedef struct {
 struct {GscEntityRef entityGoal;unsigned node0040,node004c;float position[3];} rawGoal;
 uint64_t claimGraph,chainGraph,followSerial;unsigned followPending,followDirect;int followTime;
 int enemyKnown;GscEntityRef enemy;
 struct {int team;float cell0020,goalradius;} defaults;
} cod1SentientRecord_t;
enum {COD1_DOBJ_MODELS_MAX=8};
typedef struct {char model[32],tag[32];} cod1DObjModel_t;
typedef struct {int descriptorCount;cod1DObjModel_t descriptors[COD1_DOBJ_MODELS_MAX];} cod1ActorModelComposition_t;
typedef struct {
 int modelBusy,modelMethodBusy;
 struct {int present,busy;struct {int skippedCount,modelCount;} summary;} dobj;
 cod1ActorModelComposition_t modelComposition;
 int positionPostinit,targetAttempted,placedTargetApplied,dynamicTargetApplied,stationaryGoal,stationaryGoalTick,alive,pathPlanning;
 struct {int linked,busy;} spatial;
 struct {struct {float origin[3],angles[3];}entity;} nativeData;
 unsigned suppressionPlanes[4];
 uint64_t goalGraphReceipt,pathGraphReceipt,serial,initialGoalAssignment,firstScriptedNodeSelection,positionAssignment,positionRunSelection;
 struct {uint64_t operation,program,runtime,catalog,serial;} spawnCompletion;
 struct {int top,command_count,stack[4];cod1ActorStateCommand_t commands[2];} critical;
 cod1ActorScriptedController_t scriptedController;
 cod1ActorGoalSnapshot_t goal;
 unsigned char rawGoalCell078f;
 struct {int busy,model,active;} motion;
 struct {int active,coverRoot,attempt;uint64_t receipt;GscEntityRef enemy;} combat;
 cod1ActorTurretMount_t turretMount;
 GscEntityRef owner;
 struct {GscEntityRef gun;uint64_t program;int source;} mapTurret;
 struct {uint64_t serial;} mapTraverse;
 struct {C1ContactOwner hit;} contacts;
 struct {GscEntityRef owner;} avoidance77c;
 struct {uint32_t pathWords[246],lifeWords[68],cell0774;struct {int cell0120,cell025c;} allocation;} defaults;
 int nativeMode264;
 struct {uint64_t runtime,program;int module,function;} custom244;
 char customLabel248[9];
 struct {uint64_t actorSerial,revision;int record,link,prefix,admitted;} scriptedAux;
 struct {GscEntityRef releasedParent;uint64_t releasedAux,releasedQueueFrame,deathGoal,deathSelection,directInit,directTree,releasedFrame,releasedSelection,releasedLeaf,releasedSerial,releasedSlot,releasedTree,frame,goal,replacement,source;int category,kind,deathFrom,singleWait,timeout;cod1ActorLease_t contact;struct {uint64_t selection,frame,tree,registration;unsigned lower,heldNode;} push;} mapPath;
} cod1ActorRecord_t;
typedef struct {uint64_t selection_serial,actor_serial,task_serial,main_receipt;GscEntityRef entity;
 int frontier,record_present;} GscActorControllerPrefixRun;
enum {GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD=7};
typedef struct {const GscActorControllerPrefixRun*returned;GscActorControllerPrefixRun completion;
 cod1ActorRecord_t actor;cod1SentientRecord_t sentient;
 struct {struct {uint64_t generation;int now;}request;}frame;} C1MapPathOperation;
#define ActorMapCoverReceipt(...) 0
#define ActorCoverBinding(a) ((a)->turretMount.claimedNode40==1)
static int yieldState;
#define ActorMapYieldState(...) yieldState
typedef struct {uint64_t receipt;int status;float position[3],yaw;} cod1NodeGoalSource_t;
static int valid=1,bound=1,unrouted=1,ordinary=1,cod1ActorGoalBusy,cod1NormalRecords[1];
typedef struct {uint64_t selection,aux;} C1MapQueued;
static struct {struct {C1MapQueued queued;} projection[1];} cod1MapTrees;
typedef struct {uint64_t identity;int count,nextNote,tick;uint64_t frame;int done,open,suppressed;} C1FaceFrame;
static C1FaceFrame cod1FaceFrames[1];
static cod1SentientRecord_t cod1Sentients[1];
enum { FRESH_AUX_EMPTY=0,FRESH_AUX_OWNED=1,FRESH_LINK_UNATTACHED=0,FRESH_LINK_ATTACHED=2,FRESH_PREFIX_UNUSED=0,FRESH_PREFIX_QUEUE_COMMITTED=1,COD1_ACTOR_CAPACITY=1 };
#include "bg_cod1_path_follow.h"
static int ActorDeathLifetime(const cod1ActorRecord_t*a){return !a->alive;}
#define ActorCustomDeathPath(a) (assert(0),0)
static int currentPeer,linkedAimStarts,linkedStopStarts,linkedSearchStarts,detachedPassengers;
static int ActorLeaseValid(const cod1ActorLease_t*l){
 if(l->actorIndex)return valid&&currentPeer&&l->actorIndex==1&&l->sentientIndex==3&&
    l->entity.slot==228&&l->entity.generation==22&&l->serial==80;
 return valid;
}
static int ActorMapFaceBound(unsigned i){return bound;}
static int ActorControllerMobileBase(const cod1ActorRecord_t*a){return unrouted;}
@UNROUTED@
static int ActorMapPainStack(const cod1ActorRecord_t*a){return 0;}
static int ActorMapTraverseOwned(const cod1ActorRecord_t*a){return 0;}
static int ActorMapTraverseActive(const cod1ActorRecord_t*a){return 0;}
static int ActorMapTraverseStack(const cod1ActorRecord_t*a){return 0;}
static int ActorMapTraverseSource(const cod1ActorRecord_t*a){return 0;}
static int ActorMapOrdinaryStack(const cod1ActorRecord_t*a){return ordinary;}

static int ActorMapRawGoalCurrent(const cod1ActorLease_t*l,const float*goal){
 return valid&&!memcmp(goal,cod1Sentients[l->sentientIndex].rawGoal.position,12);
}
static cod1SentientRecord_t followLeader;
static cod1SentientRecord_t* ActorFollowTarget(const cod1SentientRecord_t*s){
 return (s->followDirect?(!s->rawGoal.node004c&&s->followPending):s->rawGoal.node004c==3)&&
   s->rawGoal.entityGoal.epoch==64&&s->rawGoal.entityGoal.generation==4?&followLeader:NULL;
}
static unsigned nodeReads;
typedef struct {int type;float origin[3];} Cod1NodeRecord;
static Cod1NodeRecord cod1Nodes[3];
static int Cod1NodeRefCurrent(const GscNodeRef*n){
 return n&&n->epoch==91&&n->index==2&&n->generation==1;
}
static cod1NodeGoalSource_t publication={5,1,{1,2,3},90};
static int cod1GraphBusy;
static cod1NodeGoalSource_t Cod1PublishedNode(unsigned i){
 cod1NodeGoalSource_t value=publication;
 nodeReads++;
 if(cod1GraphBusy)value.status=-1;
 return value;
}
typedef struct {int records;unsigned count;uint64_t registryEpoch;} Graph;
static Graph graph={1,71,91},prepared={1,71,91},*cod1GraphStaged=&graph,*cod1GraphPrepared=&prepared;
static uint64_t cod1NodeEpoch=91,cod1NodeOwnerEpoch=64,cod1GraphReceipt=5,cod1NodePublication=5;
static int cod1NodeCount=71,cod1GraphPublished=1,cod1GraphCancelled,cod1GraphWorld;
static int cod1ChainRetiring,cod1GraphTopologyRevision=1,available=1,placed=1;
static int Cod1NodeAvailable(void){return available;}
static int Cod1PlacedGraphCurrent(void){return placed;}
static int ActorRefEqual(const GscEntityRef*,const GscEntityRef*);
static int placementOwner=1;
static int FreshBootstrapTarget(const cod1ActorLease_t*l){return placementOwner&&l->entity.slot==18;}
@ACTUAL@
/* A real publication read is forbidden inside the planner. Supply
 * the same position, endpoint, team and plane checks as the wall retry. */
typedef struct {struct {struct {cod1ActorLease_t lease;}owner;} clock;} TestFrame;
typedef struct {TestFrame*owner;uint64_t graph,pathGraph;} C1MapMovement;
typedef struct {uint64_t graph;unsigned slot;unsigned char valid,fallback;float origin[3];} C1SentientPosition;
typedef struct {C1MapMovement*move;unsigned planes[4],team;C1SentientPosition nearest;} C1MapReplan;
static cod1ActorRecord_t cod1Actors[1];
static int parented;
static int ActorRouteParent(const GscEntityRef*e,GscEntityRef*p){
 memset(p,0,sizeof(*p));p->epoch=parented;return e->epoch!=0;
}
static int ActorEnemyEndpoint(const cod1ActorLease_t*l,C1SentientPosition*p){
 p->slot=l->entity.slot;return 1;
}
static int ActorMapMovementCheck(const C1MapMovement*m,uint64_t graph){
 const cod1ActorLease_t*l=&m->owner->clock.owner.lease;
 const cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 return graph?ActorMapPositionOnGraph(l,a,graph):ActorMapStoredGoal(l,a);
}
@RETRY@
typedef struct {
 int present,created,updated,endOrdinal;
 uint64_t revision,mapSlot,mapRegistration,mapSelection,mapIdentity,resources,runtime,catalog,endFrame;
 cod1ActorLease_t lease;
 struct {int clip,firstUpdate;} value;
 GscEntityRef parent;
 float bindInverse[12];
} C1NormalRecord;
typedef struct {
 C1NormalRecord *recordPointer,record;
 cod1ActorRecord_t actor;
 int committed,present;
} C1ControllerExpected;
typedef struct {int locomotion_source;uint64_t frame_generation;
 struct {uint64_t runtime,program;int module,function;}custom;} GscActorControllerRequest;
typedef struct {
 struct {GscActorControllerRequest step;} q;
 struct {struct {uint64_t program,epoch;} bank;struct {uint64_t selection;} queued;} map;
 int kind,replacing9,now,busy;
 uint64_t resourceRevision,epoch;
 C1NormalRecord recordBefore,*recordPointerBefore;
 C1ControllerExpected *expected;
 cod1ActorRecord_t*stage;
 uint64_t treeOwnerIdentity;
 cod1ActorLease_t lease;
 cod1ActorRecord_t*before;
} C1ControllerOperation;
enum {C1CTRL_SELECT=1,C1CTRL_UPDATE=2};
typedef struct {uint64_t ownerIdentity,serial;unsigned nameCount;} Notify;
typedef struct {
 Notify*notify;cod1ActorLease_t lease;uint64_t runtime,catalog,revision;
 void *nodes,*names;
 uint64_t face;
} C1GARecord;
/* The actual face leaf, flags and pending event checks are exercised
 * by record_tracks. Supply their verdict to the real entry predicate. */
static int ActorMapFaceTrack(const C1GARecord*r,unsigned main,uint64_t registration){
 return !main&&!registration&&r->face&&r->face==r->notify->serial;
}
typedef struct {
 const void*record;
 uint64_t program,bank,early,peer,resources,revision,tree,slot,registration,aux;
 cod1ActorScriptedController_t controller;
} C1MapGoalOwner;
static cod1ActorRecord_t cod1Actors[1];
static C1GARecord cod1GenericActors[1];
static struct {struct {uint64_t revision;}tree;uint64_t identity;} cod1ActorXAnim[1];
static struct {uint64_t revision,epoch;int busy;} cod1LocoResources={39};
static int cod1ActorGoalCancelled;
static uint64_t cod1GenericMapPeer=4;
static struct {int time,previousTime,spawning,restarted;}level={1200,1150};
static int ActorMapGoalCapture(const cod1ActorLease_t*l,C1MapGoalOwner*out){return 0;}
#define G_Cod1GscMapPathPartial(l,t,f) 0
static struct {struct {int linked;float currentOrigin[3];}r;} g_entities[32];
static int ActorGenericMapMatches(const void*p){return p&&bound;}
static struct {uint64_t program,epoch,id,early;} cod1GenericMapOwner={701,64,87,27};
static int factory=1;
static int ActorFactoryCompletedTarget(const cod1ActorLease_t*l,uint64_t runtime,uint64_t catalog){
 return factory&&valid&&runtime&&catalog;
}

@PAIN_SOURCE@
typedef struct {cod1ActorLease_t lease;} C1MCPrepared;
static int ActorMapGunnerDeath(const cod1ActorRecord_t*a){return 0;}
static int ActorMapDeathSource(const cod1ActorRecord_t*a){return 0;}

static int ActorMapCoverQueued(const cod1ActorRecord_t*a){return 0;}
static int ActorMapCoverOverlay(const cod1ActorRecord_t*a,int overlay){return 0;}
static int ActorMapRetainedStop(const cod1ActorRecord_t*);
static int ActorMapCombatMoving(const cod1ActorRecord_t*);
static int ActorMapCombatShape(const cod1ActorRecord_t*a){
 if(a->mapPath.category==1&&(a->scriptedController.timer28==211||a->scriptedController.timer28==215))
  return ActorMapCombatMoving(a);
 return a->combat.active&&a->combat.receipt==a->goalGraphReceipt;
}
static int physical;
static int ActorMapMountedPhysical(const cod1ActorLease_t*l){return physical&&l->entity.slot==18;}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){
 return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;
}
#define ActorCustomGroundDomain(a,p) (assert(0),0)
#define ActorCustomBase(a) (assert(0),0)
#define ActorCustomCurrent(a) (assert(0),0)
#define ActorCustomResumeOwner(a) 0
#define ActorCustomReturned(a,f) 0
#define ActorLinkedBaseCurrent(a) 0
#define ActorCustomResumeSelection(o,a) 0
#define ActorCustomDomain(o,a) (assert(0),0)
static int currentLink;
static int ActorMapContactPeer(const cod1ActorLease_t*,const cod1ActorLease_t*);
static int ActorMapContactHeld(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return currentPeer&&a==cod1Actors+l->actorIndex&&l->serial==a->serial&&
     (a->turretMount.currentStack[0]==4?ActorMapContactPeer(l,&a->mapPath.contact):a->mapPath.contact.serial==8);
}
static int EntityLinkScripted(const cod1ActorRecord_t*a){
 return a->scriptedAux.link==FRESH_LINK_UNATTACHED||(a->scriptedAux.link==FRESH_LINK_ATTACHED&&currentLink);
}
@CUSTOM_SCRIPT_OWNER@
@FIRST@
static int TrainingJumperLanding(C1ControllerOperation*o,cod1ActorRecord_t*a){return 0;}
static int FoleyArrivedSelect(C1ControllerOperation*o,cod1ActorRecord_t*a){return 0;}
static int FoleyArrivedBody(C1ControllerOperation*o,cod1ActorRecord_t*a){return 0;}
static int ActorControllerExitNine(C1ControllerOperation*o){return !o->recordPointerBefore&&!cod1NormalRecords[0];}
typedef struct {uint64_t identity;C1MapQueued queued;} C1MapStartSeal;
static int ActorMapQueuedTree(const C1MapQueued*q,const cod1ActorLease_t*l,
 const C1GARecord*r,uint64_t id,uint64_t frame){return 0;}
/* Issued replacement and EXIT9 ownership have a dedicated fixture in position_restart. */
static int ActorMapQueuedSelection(const C1ControllerOperation*o,const C1GARecord*r){return 0;}
static int pendingCombat;
#define ActorMapPendingGunner(...) 0
#define ActorMapPendingCommand(...) pendingCombat
@SCRIPTED@
/* VM instruction and face-clock leases are tested separately. With an
 * ordinary stack already rejected, only the queued predecessor may pass
 * the real path guard and reach the session's two-sided consumption. */
enum {GSC_ACTOR_ANIMATION_KNOB_ALL=7,GSC_ACTOR_ANIMATION_PRONE_NODES=3,GSC_ACTOR_ANIMATION_ENTER_PRONE=4};
typedef struct {int method;struct {unsigned ordinal;}animation[2];} TestCommand;
typedef struct {cod1ActorLease_t lease;struct {uint64_t epoch,program;} bank;
 const TestCommand*q;int lookNodes;uint64_t frame,rootTask,rootStep,rootGoal;int rootSource;
 const void*triggerPose;} C1ActorMapCommand;
#define ActorMapTriggerPathEdit(...) (abort(),0)
#define ActorMapCombatRoot(...) (abort(),0)
#define ActorGenericBinding(...) (abort(),0)
#define MapSessionSideTask(...) (abort(),0)
static uint64_t cod1EntityEpoch;
static int sessionReads,sessionAccept;
enum {GSC_ACTOR_INTERRUPT_POINT=99};
#define ActorMapPathDispatch(m) ((m)->frame)
#define ActorLocomotionControllerCurrent(...) 0
#define ActorMapPendingAim(...) 0
#define GscMapControllerSource(n) ((unsigned)((n)-1)<3||(n)==GSC_MAP_COVER_FIRST||(n)==GSC_MAP_COMBAT||(n)==GSC_MAP_REACQUIRE)
#define ActorMapTriggerAim(m) (!(m)->q&&(m)->lookNodes==10)
static const TestCommand aimRequest={10};
#define MapSessionPathAim(q,fn,ctx,...) ((q)==10&&test_path_session(&aimRequest,__VA_ARGS__))
static int test_path_session(const TestCommand*q,uint64_t serial,uint64_t selection,
 uint64_t frame,int source,int take,uint64_t selected){
 const cod1ActorScriptedController_t*c=&cod1Actors->scriptedController;
 assert(q&&serial==c->actorSerial&&selection==c->selectionSerial&&source==c->currentSource&&
        frame==71&&selected==70&&(take==0||take==1));
 sessionReads+=1+take;return sessionAccept;
}
#define MapSessionPathCommand(q,fn,ctx,...) test_path_session(q,__VA_ARGS__)
static const char*rejectedClaim;
#define G_Printf(format,id,time,reason,...) ((void)(rejectedClaim=(reason)))
@COMMAND@
#undef ActorMapTriggerPathEdit
#undef ActorMapCombatRoot
#undef G_Printf
static int cod1EntityActive=1,cod1EntityReady=1,lookValid=1;
static int ActorGoalLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 *l=cod1GenericActors->lease;
 return ActorRefEqual(ref,&l->entity);
}
static int ActorMapLookModel(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return lookValid&&l->serial==a->serial;
}
#define Q_stricmp _stricmp
@DISARM@
static int handoffs;
static void check_disarmed_run(const C1ControllerOperation*o){
 cod1ActorRecord_t*a=cod1Actors,saved=*a;
 const cod1ActorScriptedController_t*m=&a->scriptedController;
 uint64_t selection=m->selectionSerial,frame=o->q.step.frame_generation;
 uint64_t identity=cod1ActorXAnim->identity;
 const cod1ActorLease_t*l=&o->lease;
 if(m->currentSource!=2)return;
 a->rawGoalCell078f=1;cod1ActorXAnim->identity=o->treeOwnerIdentity;
 a->dobj.present=1;a->dobj.summary.modelCount=a->modelComposition.descriptorCount=2;
 strcpy(a->modelComposition.descriptors[0].model,"body");
 strcpy(a->modelComposition.descriptors[1].model,"head");
#define CHECK_HELD() G_Cod1MapDisarmedRun(&l->entity,l->serial,m->runtime,m->catalog,selection,frame,level.time)
#define BAD_HELD(x) do{++(x);assert(!CHECK_HELD());--(x);}while(0)
 assert(CHECK_HELD());handoffs++;
 BAD_HELD(selection);BAD_HELD(frame);BAD_HELD(a->rawGoalCell078f);BAD_HELD(a->scriptedAux.link);
 BAD_HELD(a->critical.commands[0].operation);BAD_HELD(a->critical.commands[0].state);
 BAD_HELD(a->critical.command_count);BAD_HELD(a->turretMount.currentTop);BAD_HELD(a->mapPath.frame);
 BAD_HELD(a->scriptedController.currentSource);BAD_HELD(a->modelBusy);BAD_HELD(a->spatial.busy);
 BAD_HELD(a->dobj.summary.skippedCount);BAD_HELD(a->modelComposition.descriptorCount);
 BAD_HELD(a->scriptedAux.admitted);BAD_HELD(cod1ActorXAnim->identity);
 currentLink=0;assert(!CHECK_HELD());currentLink=1;
 lookValid=0;assert(!CHECK_HELD());lookValid=1;
 a->rawGoalCell078f=0;assert(!CHECK_HELD());a->rawGoalCell078f=1;
 strcpy(a->modelComposition.descriptors[1].tag,"tag_weapon_left");assert(!CHECK_HELD());
 strcpy(a->modelComposition.descriptors[1].tag,"TAG_WEAPON_RIGHT");assert(!CHECK_HELD());
 *a=saved;cod1ActorXAnim->identity=identity;
#undef CHECK_HELD
#undef BAD_HELD
}
static void moving_commands(const C1ControllerOperation*o,const cod1ActorRecord_t*owner){
 cod1ActorRecord_t saved=*cod1Actors,*a=cod1Actors;
 C1FaceFrame f=cod1FaceFrames[0];
 C1ActorMapCommand cmd={0};
 TestCommand q={1};
 *a=*owner;cmd.lease=o->lease;cmd.bank.epoch=cod1EntityEpoch=cod1LocoResources.epoch=o->epoch;
 cmd.frame=o->q.step.frame_generation;cmd.q=&q;cmd.bank.program=o->map.bank.program;
 cod1FaceFrames->identity=o->treeOwnerIdentity;
 sessionReads=0;sessionAccept=1;
 for(q.method=1;q.method<8;q.method++){
  assert(ActorMapPathCommandCurrent(&cmd,0));
  assert(ActorMapPathCommandCurrent(&cmd,1));
 }
 assert(sessionReads==21);
 cmd.frame=0;assert(!ActorMapPathCommandCurrent(&cmd,0)&&!strcmp(rejectedClaim,"clock"));cmd.frame=71;
 q.method=GSC_ACTOR_INTERRUPT_POINT;assert(!ActorMapPathCommandCurrent(&cmd,0));q.method=1;
 assert(!strcmp(rejectedClaim,"controller"));
 cmd.frame=70;assert(!ActorMapPathCommandCurrent(&cmd,0));cmd.frame=71;
 cmd.bank.program=0;assert(!ActorMapPathCommandCurrent(&cmd,0));cmd.bank.program=o->map.bank.program;
 cmd.q=NULL;assert(!ActorMapPathCommandCurrent(&cmd,0));cmd.q=&q;
#define BAD_PREDECESSOR(x) do { ++(x);assert(!ActorMapPathCommandCurrent(&cmd,1));--(x); }while(0)
 BAD_PREDECESSOR(cmd.bank.epoch);BAD_PREDECESSOR(cmd.frame);BAD_PREDECESSOR(cmd.lookNodes);
 BAD_PREDECESSOR(cmd.lease.serial);BAD_PREDECESSOR(cmd.lease.entity.generation);
 BAD_PREDECESSOR(cod1FaceFrames->identity);BAD_PREDECESSOR(cod1NormalRecords[0]);
 assert(!strcmp(rejectedClaim,"selection"));
 BAD_PREDECESSOR(cod1LocoResources.busy);BAD_PREDECESSOR(cod1LocoResources.epoch);
 assert(!strcmp(rejectedClaim,"resources"));
 BAD_PREDECESSOR(a->scriptedAux.link);BAD_PREDECESSOR(a->scriptedAux.admitted);
 BAD_PREDECESSOR(a->scriptedAux.prefix);BAD_PREDECESSOR(a->scriptedAux.record);
 BAD_PREDECESSOR(a->critical.commands[0].state);BAD_PREDECESSOR(a->critical.commands[0].operation);
 BAD_PREDECESSOR(a->critical.command_count);BAD_PREDECESSOR(a->critical.stack[1]);
 BAD_PREDECESSOR(a->turretMount.currentTop);BAD_PREDECESSOR(a->mapPath.push.selection);
 BAD_PREDECESSOR(a->mapPath.goal);BAD_PREDECESSOR(a->mapPath.frame);BAD_PREDECESSOR(a->mapPath.source);
 BAD_PREDECESSOR(a->mapPath.kind);BAD_PREDECESSOR(a->mapPath.contact.serial);
 BAD_PREDECESSOR(a->scriptedController.lastSelectionFrame);BAD_PREDECESSOR(a->scriptedController.invalid);
 BAD_PREDECESSOR(a->scriptedController.force250);BAD_PREDECESSOR(a->scriptedController.actorSerial);
 BAD_PREDECESSOR(a->combat.enemy.generation);BAD_PREDECESSOR(a->combat.receipt);
#undef BAD_PREDECESSOR
 assert(sessionReads==21);
 sessionAccept=0;assert(!ActorMapPathCommandCurrent(&cmd,1));assert(sessionReads==23);
 assert(!strcmp(rejectedClaim,"session"));
 sessionAccept=1;
 a->scriptedAux.link=FRESH_LINK_ATTACHED;currentLink=1;
 check_disarmed_run(o);
 assert(ActorMapPathCommandCurrent(&cmd,0)&&ActorMapPathCommandCurrent(&cmd,1));
 currentLink=0;assert(!ActorMapPathCommandCurrent(&cmd,1));
 a->scriptedAux.link=FRESH_LINK_UNATTACHED;
 assert(!memcmp(a,owner,sizeof(*a)));cod1FaceFrames[0]=f;*a=saved;
}
static int pushNodeCount;
static void push_node(const cod1ActorLease_t*l,const cod1ActorRecord_t*selected,
                      C1ControllerOperation op,cod1ActorActualState_t actual,cod1ActorCriticalState_t queue,
                      int arrived){
 cod1ActorRecord_t*a=cod1Actors,saved=*a,before;
 C1MapGoalOwner first={0},current={0};
 C1FaceFrame*f=cod1FaceFrames,previous=*f;
 cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 unsigned char*path=(unsigned char*)a->defaults.pathWords;
 *a=*selected;op.before=&before;op.stage=a;
 a->goal.assignment=a->mapPath.goal=27;a->initialGoalAssignment=0;
 a->rawGoalCell078f=arrived;a->defaults.allocation.cell025c=1;
 *f=(C1FaceFrame){op.treeOwnerIdentity,0,0,level.previousTime,70,1,0};
 assert(ActorMapNodeGoalCapture(l,&first)==2&&first.tree==f->identity);
#define BAD_NODE(x) do{++(x);assert(ActorMapNodeGoalCapture(l,&current)<0);--(x);}while(0)
 a->rawGoalCell078f=2;assert(ActorMapNodeGoalCapture(l,&current)<0);a->rawGoalCell078f=arrived;
 BAD_NODE(a->critical.commands[0].operation);BAD_NODE(a->mapPath.singleWait);
 BAD_NODE(a->mapPath.timeout);BAD_NODE(a->nativeMode264);BAD_NODE(a->defaults.allocation.cell025c);
 BAD_NODE(a->mapPath.source);BAD_NODE(a->goal.node.generation);BAD_NODE(a->turretMount.currentTop);
 BAD_NODE(a->combat.coverRoot);BAD_NODE(a->pathGraphReceipt);BAD_NODE(a->scriptedAux.link);
 BAD_NODE(f->frame);BAD_NODE(f->tick);BAD_NODE(f->count);BAD_NODE(f->identity);
 BAD_NODE(cod1MapTrees.projection[0].queued.selection);
 cod1ActorGoalBusy=1;BAD_NODE(cod1ActorGoalCancelled);BAD_NODE(a->mapPath.frame);
 assert(ActorMapNodeGoalCapture(l,&current)==2&&!memcmp(&current,&first,sizeof(first)));
 ++a->scriptedAux.revision;
 assert(ActorMapNodeGoalCapture(l,&current)==2&&memcmp(&current,&first,sizeof(first)));
 --a->scriptedAux.revision;cod1ActorGoalBusy=0;
#undef BAD_NODE
 {
  const cod1ActorRecord_t traveller=*a;
  cod1ActorGoalSnapshot_t node=a->goal;
  const int wasLinked=currentLink;
  memset(&a->combat,0,sizeof(a->combat));
  memset(a->defaults.pathWords,0,sizeof(a->defaults.pathWords));
  a->mapPath.goal=1;a->pathGraphReceipt=0;a->rawGoalCell078f=0;
  a->scriptedController.currentSource=a->mapPath.source=GSC_MAP_CUSTOM;
  a->scriptedController.nativeClass268=a->mapPath.kind=1;
  a->mapPath.category=a->defaults.allocation.cell025c=4;
  a->scriptedController.timer28=500;
  a->custom244.program=op.map.bank.program;a->custom244.runtime=a->scriptedController.runtime;
  memcpy(a->customLabel248,"<custom>",sizeof("<custom>"));
  a->turretMount.currentTop=2;a->turretMount.currentStack[0]=a->critical.stack[0]=4;
  a->turretMount.currentStack[1]=10;a->turretMount.currentStack[2]=COD1_CRITICAL_STATE;
  a->critical.command_count=2;
  a->critical.commands[0].operation=3;a->critical.commands[0].state=0;
  a->critical.commands[1].operation=1;a->critical.commands[1].state=9;
  a->goal.assigned=a->goal.changed=a->positionAssignment=0;
  memset(&a->goal.node,0,sizeof(a->goal.node));a->goal.assignment=1;
  a->targetAttempted=a->positionPostinit=a->dynamicTargetApplied=1;a->placedTargetApplied=0;
  a->spawnCompletion.serial=a->serial;a->spawnCompletion.operation=42;
  a->scriptedAux.link=FRESH_LINK_ATTACHED;currentLink=1;
  assert(ActorMapNodeGoalCapture(l,&first)==2);
  cod1ActorGoalBusy=1;
  assert(ActorMapNodeGoalCapture(l,&current)==2&&!memcmp(&current,&first,sizeof(first)));
#define BAD_CREW(field) do{++(field);assert(ActorMapNodeGoalCapture(l,&current)<0);--(field);}while(0)
  BAD_CREW(a->spawnCompletion.serial);BAD_CREW(a->initialGoalAssignment);BAD_CREW(a->mapPath.push.selection);
  BAD_CREW(a->mapPath.goal);BAD_CREW(a->mapPath.replacement);BAD_CREW(a->scriptedAux.link);
  BAD_CREW(a->critical.commands[0].state);BAD_CREW(a->critical.commands[1].operation);
  BAD_CREW(a->mapPath.contact.serial);BAD_CREW(a->pathGraphReceipt);BAD_CREW(a->custom244.program);
  BAD_CREW(a->turretMount.claimedNode40);BAD_CREW(a->mapPath.timeout);BAD_CREW(cod1ActorGoalCancelled);
#undef BAD_CREW
  cod1ActorGoalBusy=0;currentLink=0;assert(ActorMapNodeGoalCapture(l,&current)<0);currentLink=1;
  a->goal=node;a->goal.assignment=a->mapPath.replacement=2;a->goal.changed=1;
  assert(ActorMapNodeGoalCapture(l,&current)<0);
  assert(ActorMapMovementBeforePush(l,a,71,f->identity,op.map.bank.program));
  --a->mapPath.replacement;assert(!ActorMapMovementBeforePush(l,a,71,f->identity,op.map.bank.program));
  *a=traveller;currentLink=wasLinked;
 }
 /* Model the successful node write and retirement of the old route. */
 a->goal.assignment=a->mapPath.replacement=28;a->goal.changed=1;a->rawGoalCell078f=0;
 a->goal.position[0]=s->rawGoal.position[0]=++publication.position[0];
 C1PFSetWord(path,0x380,0);a->pathGraphReceipt=0;before=*a;
 assert(ActorMapNodeGoalCapture(l,&current)<0);
 assert(ActorMapMovementBeforePush(l,a,71,f->identity,op.map.bank.program));
 assert(ActorControllerRecordDomain(&op,a));
#define BAD_RETIRED(x) do{++(x);assert(!ActorControllerRecordDomain(&op,a));--(x);}while(0)
 BAD_RETIRED(a->mapPath.replacement);BAD_RETIRED(a->mapPath.category);BAD_RETIRED(a->pathGraphReceipt);
 BAD_RETIRED(a->mapPath.goal);BAD_RETIRED(a->mapPath.frame);BAD_RETIRED(a->defaults.allocation.cell0120);
 BAD_RETIRED(a->goal.node.generation);BAD_RETIRED(a->critical.commands[0].operation);
 BAD_RETIRED(a->combat.receipt);BAD_RETIRED(a->mapPath.contact.serial);
 BAD_RETIRED(op.q.step.frame_generation);BAD_RETIRED(cod1ActorGoalBusy);
 C1PFSetWord(path,0x380,1);assert(!ActorControllerRecordDomain(&op,a));C1PFSetWord(path,0x380,0);
#undef BAD_RETIRED
 assert(ActorControllerScriptStart(&op,&actual,&queue)&&actual.top==1&&actual.stack[1]==9);
 assert(!a->mapPath.goal&&!a->mapPath.replacement&&a->mapPath.push.frame==71);
 assert(a->goal.assignment==28&&a->goal.position[0]==publication.position[0]);
 s->rawGoal.position[0]=--publication.position[0];*f=previous;*a=saved;++pushNodeCount;
}
static unsigned painReplacements[5],stopReplacements;
static void moving_push(const cod1ActorLease_t*l,const cod1ActorRecord_t*owner,int source,int direct,int base,int arrived){
 cod1ActorRecord_t a=*owner,before;
 C1ControllerOperation op={0};
 cod1ActorScriptedController_t*m=&a.scriptedController;
 cod1ActorActualState_t actual={{4},0,1400};
 cod1ActorCriticalState_t queue={0};
 cod1ActorStateCallbacks_t callbacks={&op,ActorControllerStateCallback};
 C1GARecord*r=cod1GenericActors;
 C1MapStartSeal seal={r->notify->ownerIdentity};
 cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex,saved=*s;
 queue.native_cell02a4=1;queue.stack[0]=base;
 assert(Cod1ActorScriptedQueuePush(&queue)==1&&queue.top==1&&queue.stack[1]==9);
 assert(queue.command_count==1&&queue.commands[0].operation==2&&queue.commands[0].state==9);
 actual.stack[0]=a.turretMount.currentStack[0]=a.critical.stack[0]=base;
 if(base==2||base==1){
  m->timer28=215;a.defaults.allocation.cell0120=4;
  a.combat.active=1;a.combat.receipt=a.goalGraphReceipt;
  s->enemyKnown=1;s->enemy=a.combat.enemy=(GscEntityRef){64,19,3};
 }
 C1FaceFrame f={0};
 unsigned char*path=(unsigned char*)a.defaults.pathWords;
 op.map.bank.epoch=op.epoch=l->entity.epoch;op.map.bank.program=701;op.lease=*l;
 op.before=&before;op.stage=&a;op.kind=C1CTRL_SELECT;op.busy=1;op.now=4900;
 op.q.step.frame_generation=f.frame=71;op.treeOwnerIdentity=seal.identity;
 r->notify->serial=7;
 a.scriptedAux.admitted=1;a.scriptedAux.actorSerial=l->serial;
 a.scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
 a.critical.top=1;a.critical.stack[1]=9;a.critical.command_count=1;
 a.critical.commands[0].operation=2;a.critical.commands[0].state=9;
 m->currentSource=a.mapPath.source=source;m->selectionSerial=direct?1:3;
 m->lastSelectionFrame=a.mapPath.frame=70;a.mapPath.goal=a.goal.assignment;
 const int search=source==GSC_MAP_REACQUIRE,aim=source==GSC_MAP_COMBAT;
 const int pain=source==GSC_MAP_PAIN,pathMove=source!=1&&!search&&!aim&&!pain;
 a.mapPath.category=search?2:source==1?7:1;
 if(search)m->timer28=direct?210:208;
 if(aim){m->timer28=200;a.defaults.allocation.cell0120=3;a.mapPath.category=4;}
 if(direct){a.mapPath.directInit=m->initTask;a.mapPath.directTree=seal.identity;}
 else{
  a.mapPath.releasedFrame=60;a.mapPath.releasedTree=seal.identity;a.mapPath.releasedSerial=6;
  a.mapPath.releasedLeaf=25;a.mapPath.releasedSlot=30;a.mapPath.releasedSelection=2;
 }
 if(pathMove){
  a.pathGraphReceipt=a.goalGraphReceipt;
  C1PFSetShort(path,0x380,4);C1PFSetShort(path,0x382,4);C1PFSetShort(path,0x386,1);
  C1PFSetFloat(path,2*28,2);C1PFSetFloat(path,2*28+16,1);C1PFSetFloat(path,2*28+20,6);
  C1PFSetFloat(path,0x3c4,1);C1PFSetFloat(path,0x3b0,3);
  assert(C1PFData(path,g_entities[l->entity.slot].r.currentOrigin));
 }
 if(base==4&&direct&&source==1&&!arrived){
  const cod1ActorRecord_t stopped=a;
  a.rawGoalCell078f=1;a.goal.changed=1;
  a.scriptedAux.prefix=FRESH_PREFIX_UNUSED;a.scriptedAux.admitted=0;
  a.turretMount.currentTop=1;a.turretMount.currentStack[1]=COD1_CRITICAL_STATE;
  a.critical.stack[1]=a.critical.commands[0].state=10;a.critical.commands[0].operation=1;
  m->base_entered_ms=1400;m->criticalEnteredMs=4850;m->timer28=500;
  a.defaults.allocation.cell0120=4;a.defaults.allocation.cell025c=7;
  a.custom244.program=op.map.bank.program;a.custom244.runtime=m->runtime;
  memcpy(a.customLabel248,"<custom>",sizeof(a.customLabel248));
#define STOPPED_CUSTOM() ActorMapRouteScriptOwner(l,&a,NULL,f.frame,op.treeOwnerIdentity,op.map.bank.program,0)
  assert(ActorCustomGroundPush(&a)&&STOPPED_CUSTOM());
#define REFUSE_STOP(field) do{++(field);assert(!STOPPED_CUSTOM());--(field);}while(0)
  REFUSE_STOP(a.turretMount.currentTop);REFUSE_STOP(a.turretMount.currentStack[1]);
  REFUSE_STOP(a.critical.commands[0].operation);REFUSE_STOP(a.critical.commands[0].state);
  REFUSE_STOP(a.mapPath.category);REFUSE_STOP(a.mapPath.directTree);REFUSE_STOP(a.mapPath.directInit);
  REFUSE_STOP(a.mapPath.contact.serial);REFUSE_STOP(a.mapPath.frame);REFUSE_STOP(a.pathGraphReceipt);
  REFUSE_STOP(a.defaults.allocation.cell0120);REFUSE_STOP(a.defaults.allocation.cell025c);
  REFUSE_STOP(a.rawGoalCell078f);REFUSE_STOP(a.positionAssignment);REFUSE_STOP(a.initialGoalAssignment);
  REFUSE_STOP(a.defaults.pathWords[(0x6f4-0x374)/4]);REFUSE_STOP(m->timer28);REFUSE_STOP(f.frame);
  assert(STOPPED_CUSTOM());a=stopped;
#undef REFUSE_STOP
#undef STOPPED_CUSTOM
 }
 /* A live enemy may be acquired during the initial run. On arrival
  * PUSH 10 borrows that same moving MAIN without a preceding state 9. */
 if(base==2&&direct&&pathMove){
  const cod1ActorRecord_t moving=a;
  a.rawGoalCell078f=1;a.goal.changed=1;
  a.scriptedAux.prefix=FRESH_PREFIX_UNUSED;a.scriptedAux.admitted=0;
  a.critical.stack[1]=a.critical.commands[0].state=10;
  a.custom244.program=op.map.bank.program;a.custom244.runtime=m->runtime;
  memcpy(a.customLabel248,"<custom>",sizeof(a.customLabel248));
#define COMBAT_CUSTOM() ActorMapRouteScriptOwner(l,&a,NULL,f.frame,op.treeOwnerIdentity,op.map.bank.program,0)
  assert(ActorCustomGroundPush(&a)&&COMBAT_CUSTOM());
#define REFUSE_ARRIVAL(field) do{++(field);assert(!COMBAT_CUSTOM());--(field);}while(0)
  REFUSE_ARRIVAL(a.combat.receipt);REFUSE_ARRIVAL(a.combat.enemy.generation);
  REFUSE_ARRIVAL(a.combat.coverRoot);REFUSE_ARRIVAL(s->enemy.slot);
  REFUSE_ARRIVAL(a.rawGoalCell078f);REFUSE_ARRIVAL(a.positionAssignment);
  REFUSE_ARRIVAL(a.initialGoalAssignment);REFUSE_ARRIVAL(a.pathGraphReceipt);
  REFUSE_ARRIVAL(a.mapPath.directTree);REFUSE_ARRIVAL(a.mapPath.directInit);
  REFUSE_ARRIVAL(a.critical.commands[0].state);REFUSE_ARRIVAL(a.critical.commands[0].operation);
  REFUSE_ARRIVAL(a.scriptedAux.link);REFUSE_ARRIVAL(a.mapPath.contact.serial);
  REFUSE_ARRIVAL(a.defaults.allocation.cell0120);REFUSE_ARRIVAL(a.turretMount.claimedNode40);
  REFUSE_ARRIVAL(m->timer28);REFUSE_ARRIVAL(a.custom244.runtime);REFUSE_ARRIVAL(f.frame);
  assert(COMBAT_CUSTOM());
  /* A search after the initial arrival keeps no path. The outgoing
   * animation may query its pose while the same PUSH is pending. */
  m->currentSource=a.mapPath.source=GSC_MAP_REACQUIRE;m->timer28=210;a.mapPath.category=2;
  assert(!ActorCustomGroundPush(&a)&&!COMBAT_CUSTOM());
  a.pathGraphReceipt=0;C1PFSetShort(path,0x380,0);C1PFSetShort(path,0x382,0);
  assert(ActorCustomGroundPush(&a)&&COMBAT_CUSTOM());
  assert(ActorMapMovementBeforePush(l,&a,f.frame,op.treeOwnerIdentity,op.map.bank.program));
  REFUSE_ARRIVAL(a.combat.receipt);REFUSE_ARRIVAL(a.combat.enemy.generation);
  REFUSE_ARRIVAL(a.mapPath.category);REFUSE_ARRIVAL(a.pathGraphReceipt);
  REFUSE_ARRIVAL(a.mapPath.directTree);REFUSE_ARRIVAL(a.mapPath.directInit);
  REFUSE_ARRIVAL(a.rawGoalCell078f);REFUSE_ARRIVAL(a.initialGoalAssignment);
  REFUSE_ARRIVAL(a.mapPath.timeout);REFUSE_ARRIVAL(a.mapPath.singleWait);
  REFUSE_ARRIVAL(m->timer28);REFUSE_ARRIVAL(f.frame);
  assert(COMBAT_CUSTOM());a=moving;
#undef REFUSE_ARRIVAL
#undef COMBAT_CUSTOM
 }
 if(base==1){
  const int replace=source==3;
  s->rawGoal.node0040=155;s->claimGraph=a.goalGraphReceipt;
  a.turretMount.claimedNode40=1;a.combat.coverRoot=2;
  if(replace){
   a.turretMount.currentTop=actual.top=1;
   a.turretMount.currentStack[1]=actual.stack[1]=COD1_CRITICAL_STATE;
   a.critical.commands[0].operation=queue.commands[0].operation=1;
   m->timer28=100;
  }else{
   m->timer28=101;a.defaults.allocation.cell0120=1;
   m->currentSource=a.mapPath.source=GSC_MAP_COVER_FIRST;
   m->nativeClass268=a.mapPath.kind=1;a.mapPath.category=3;
    cod1ActorRecord_t cover=a;
    a.scriptedAux.prefix=FRESH_PREFIX_UNUSED;a.scriptedAux.admitted=0;
    a.critical.stack[1]=a.critical.commands[0].state=10;
    a.custom244.program=op.map.bank.program;a.custom244.runtime=m->runtime;
    memcpy(a.customLabel248,"<custom>",sizeof(a.customLabel248));
#define PENDING_CUSTOM() ActorMapMovementBeforePush(l,&a,f.frame,op.treeOwnerIdentity,op.map.bank.program)
    assert(PENDING_CUSTOM()&&!ActorControllerRecordDomain(&op,&a));
    {
     cod1ActorRecord_t savedActor=*cod1Actors;
     C1FaceFrame savedFace=*cod1FaceFrames;
     C1ActorMapCommand aim={0};
     *cod1Actors=a;cod1FaceFrames->identity=op.treeOwnerIdentity;
     aim.lease=*l;aim.lookNodes=10;aim.frame=f.frame;aim.bank.program=op.map.bank.program;
     aim.bank.epoch=cod1EntityEpoch=cod1LocoResources.epoch=op.epoch;
     sessionReads=0;sessionAccept=1;
     assert(ActorMapPathCommandCurrent(&aim,0)&&ActorMapPathCommandCurrent(&aim,1)&&sessionReads==3);
     aim.lookNodes=1;assert(!ActorMapPathCommandCurrent(&aim,0)&&sessionReads==3);
     aim.lookNodes=10;aim.q=&aimRequest;assert(!ActorMapPathCommandCurrent(&aim,0)&&sessionReads==3);
     aim.q=NULL;cod1Actors->custom244.program++;
     assert(!ActorMapPathCommandCurrent(&aim,0)&&sessionReads==3);
     *cod1Actors=savedActor;*cod1FaceFrames=savedFace;
    }
#define REFUSE_CUSTOM(field) do{++(field);assert(!PENDING_CUSTOM());--(field);}while(0)
    REFUSE_CUSTOM(a.custom244.program);REFUSE_CUSTOM(a.custom244.runtime);REFUSE_CUSTOM(a.customLabel248[0]);
    REFUSE_CUSTOM(a.critical.command_count);REFUSE_CUSTOM(a.critical.commands[0].operation);
    REFUSE_CUSTOM(a.critical.commands[0].state);REFUSE_CUSTOM(a.critical.stack[1]);
    REFUSE_CUSTOM(a.turretMount.currentTop);REFUSE_CUSTOM(a.scriptedAux.record);
    REFUSE_CUSTOM(a.scriptedAux.link);REFUSE_CUSTOM(m->timer28);REFUSE_CUSTOM(f.frame);
    REFUSE_CUSTOM(a.combat.receipt);REFUSE_CUSTOM(op.treeOwnerIdentity);
    REFUSE_CUSTOM(a.mapPath.releasedTree);REFUSE_CUSTOM(a.mapPath.push.selection);
    assert(PENDING_CUSTOM());a=cover;
#undef REFUSE_CUSTOM
#undef PENDING_CUSTOM
  }
  before=a;assert(ActorControllerRecordDomain(&op,&a));
  ++s->claimGraph;assert(!ActorControllerRecordDomain(&op,&a));--s->claimGraph;
  a.turretMount.claimedNode40=0;assert(!ActorControllerRecordDomain(&op,&a));a.turretMount.claimedNode40=1;
  ++a.critical.commands[0].operation;assert(!ActorControllerRecordDomain(&op,&a));--a.critical.commands[0].operation;
  assert(ActorControllerScriptStart(&op,&actual,&queue));
  assert(actual.top==1&&actual.stack[1]==9&&actual.stack[0]==1&&m->force250&&!queue.command_count);
  assert(!a.mapPath.frame&&!a.pathGraphReceipt&&!C1PFWord(path,0x380));
  assert(a.mapPath.push.heldNode==(replace?155:0)&&a.turretMount.claimedNode40==replace);
  assert(s->rawGoal.node0040==155&&s->claimGraph==a.goalGraphReceipt);
  if(!replace)s->rawGoal.node0040=s->claimGraph=0;
  a.turretMount.currentTop=1;a.turretMount.currentStack[1]=9;a.critical.command_count=0;
  m->force250=0;m->currentSource=4;++m->selectionSerial;m->lastSelectionFrame=71;
  assert(ActorMapScriptedStack(l,&a,seal.identity,8));
  ++s->rawGoal.node0040;assert(!ActorMapScriptedStack(l,&a,seal.identity,8));--s->rawGoal.node0040;
  ++a.mapPath.push.heldNode;assert(!ActorMapScriptedStack(l,&a,seal.identity,8));--a.mapPath.push.heldNode;
  assert(ActorMapScriptedStack(l,&a,seal.identity,8));*s=saved;
  return;
 }
 if(pain){
  /* ENTER 7 clears the path but keeps the interrupted base action. */
  m->timer28=base==2?(direct?215:200):500;
  a.defaults.allocation.cell0120=1;a.mapPath.category=4;
  a.turretMount.currentTop=actual.top=1;
  a.turretMount.currentStack[1]=actual.stack[1]=7;
  a.critical.commands[0].operation=queue.commands[0].operation=1;
 }
 if(arrived){
  assert((base==4&&source>=1&&source<=3)||(base==2&&aim));
  a.turretMount.currentTop=actual.top=1;
  a.turretMount.currentStack[1]=actual.stack[1]=COD1_CRITICAL_STATE;
  a.critical.commands[0].operation=queue.commands[0].operation=1;
  if(source==1){
   /* The goal thread starts its clip after STOP has entered state 8. */
   m->timer28=500;a.defaults.allocation.cell0120=4;a.defaults.allocation.cell025c=7;
  }
  if(!aim){
   before=a;assert(!ActorControllerScriptStart(&op,&actual,&queue));
   a.rawGoalCell078f=1;
  }
 }
 before=a;
 assert(ActorControllerRecordDomain(&op,&a));
 if(base==2&&!search&&!aim&&!pain)moving_commands(&op,&a);
 if(base==2&&pathMove&&!direct&&a.goal.assigned){
  push_node(l,&a,op,actual,queue,0);
  push_node(l,&a,op,actual,queue,1);
 }
 if(aim||search){
  /* The outgoing stationary combat or search thread sets its aim nodes and
   * AimAtPos in the trigger wave before 9 takes over. Check both
   * instruction receipts for a PUSH and for replacement of state 8. */
  cod1ActorRecord_t savedActor=*cod1Actors;
  C1FaceFrame savedFace=*cod1FaceFrames;
  C1ActorMapCommand cmd={0};
  assert(ActorMapMovementBeforePush(l,&a,f.frame,op.treeOwnerIdentity,op.map.bank.program));
  *cod1Actors=a;cod1FaceFrames->identity=op.treeOwnerIdentity;
  cmd.lease=*l;cmd.lookNodes=10;cmd.frame=f.frame;cmd.bank.program=op.map.bank.program;
  cmd.bank.epoch=cod1EntityEpoch=cod1LocoResources.epoch=op.epoch;
  {
   /* The volley ends in the trigger wave which also queued PUSH 9.
    * Read the actual base callback, then skip the prospective cover
    * search. Neither the selected animation nor the queue is consumed. */
   const TestCommand interrupt={GSC_ACTOR_INTERRUPT_POINT};
   int savedOrdinary=ordinary;
   ordinary=0;cmd.q=&interrupt;cmd.lookNodes=0;
   sessionReads=0;sessionAccept=1;
   if(aim&&!arrived){
    assert(ActorMapInterruptRow(cod1Actors)==2);
    assert(ActorMapPathCommandCurrent(&cmd,0)&&ActorMapPathCommandCurrent(&cmd,1));
    assert(sessionReads==3&&ActorInterruptAction(1,cod1Actors->critical.top,0,0,4900,0,1,0)==C1CI_SKIP);
    assert(!memcmp(cod1Actors,&a,sizeof(a)));
#define BAD_INTERRUPT(x) do{++(x);assert(!ActorMapPathCommandCurrent(&cmd,1));--(x);}while(0)
    BAD_INTERRUPT(cmd.frame);BAD_INTERRUPT(cmd.bank.epoch);BAD_INTERRUPT(cmd.lease.serial);
    BAD_INTERRUPT(cmd.lookNodes);BAD_INTERRUPT(cod1FaceFrames->identity);
    BAD_INTERRUPT(cod1Actors->turretMount.currentTop);BAD_INTERRUPT(cod1Actors->critical.top);
    BAD_INTERRUPT(cod1Actors->critical.stack[0]);BAD_INTERRUPT(cod1Actors->critical.stack[1]);
    BAD_INTERRUPT(cod1Actors->critical.command_count);BAD_INTERRUPT(cod1Actors->critical.commands[0].operation);
    BAD_INTERRUPT(cod1Actors->critical.commands[0].state);BAD_INTERRUPT(cod1Actors->scriptedAux.prefix);
    BAD_INTERRUPT(cod1Actors->scriptedAux.admitted);BAD_INTERRUPT(cod1Actors->scriptedController.timer28);
    BAD_INTERRUPT(cod1Actors->mapPath.goal);BAD_INTERRUPT(cod1Actors->pathGraphReceipt);
    BAD_INTERRUPT(cod1Actors->combat.receipt);BAD_INTERRUPT(cod1Actors->defaults.pathWords[0x380/4]);
#undef BAD_INTERRUPT
    assert(sessionReads==3);sessionAccept=0;
    assert(!ActorMapPathCommandCurrent(&cmd,1)&&!strcmp(rejectedClaim,"session")&&sessionReads==5);
   }else{
    assert(!ActorMapInterruptRow(cod1Actors)&&!ActorMapPathCommandCurrent(&cmd,0)&&!sessionReads);
   }
   ordinary=savedOrdinary;cmd.q=NULL;cmd.lookNodes=10;
  }
  sessionReads=0;sessionAccept=1;
  assert(ActorMapPathCommandCurrent(&cmd,0)&&ActorMapPathCommandCurrent(&cmd,1)&&sessionReads==3);
  cmd.lookNodes=1;assert(!ActorMapPathCommandCurrent(&cmd,0));cmd.lookNodes=10;
  cmd.q=&aimRequest;assert(!ActorMapPathCommandCurrent(&cmd,0));cmd.q=NULL;
#define BAD_AIM(x) do{++(x);assert(!ActorMapPathCommandCurrent(&cmd,1));--(x);}while(0)
  BAD_AIM(cmd.frame);BAD_AIM(cmd.bank.epoch);BAD_AIM(cmd.lease.serial);BAD_AIM(cod1FaceFrames->identity);
  BAD_AIM(cod1Actors->critical.commands[0].operation);BAD_AIM(cod1Actors->critical.commands[0].state);
  BAD_AIM(cod1Actors->scriptedController.timer28);BAD_AIM(cod1Actors->mapPath.category);
  BAD_AIM(cod1Actors->scriptedAux.prefix);BAD_AIM(cod1Actors->combat.receipt);
  if(search){
   cod1ActorRecord_t rider=a;
   rider.scriptedController.currentSource=rider.mapPath.source=GSC_MAP_CUSTOM;
   rider.scriptedController.timer28=210;rider.mapPath.category=4;
   rider.scriptedAux.link=FRESH_LINK_ATTACHED;rider.turretMount.currentTop=1;
   rider.turretMount.currentStack[1]=10;rider.critical.commands[0].operation=1;
   assert(ActorMapClosingAim(&rider));
#define BAD_RIDER(v) do{++(v);assert(!ActorMapClosingAim(&rider));--(v);}while(0)
   BAD_RIDER(rider.scriptedController.timer28);
   BAD_RIDER(rider.mapPath.category);
   BAD_RIDER(rider.turretMount.currentTop);
   BAD_RIDER(rider.turretMount.currentStack[0]);
   BAD_RIDER(rider.turretMount.currentStack[1]);
   BAD_RIDER(rider.scriptedAux.link);
   BAD_RIDER(rider.critical.command_count);
   BAD_RIDER(rider.critical.commands[0].operation);
   BAD_RIDER(rider.critical.commands[0].state);
   BAD_RIDER(rider.mapPath.goal);
   BAD_RIDER(rider.pathGraphReceipt);
   BAD_RIDER(rider.defaults.pathWords[0x380/4]);
#undef BAD_RIDER
   BAD_AIM(cod1Actors->mapPath.goal);BAD_AIM(cod1Actors->pathGraphReceipt);
   BAD_AIM(cod1Actors->defaults.pathWords[0x380/4]);BAD_AIM(cod1Actors->turretMount.currentTop);
   BAD_AIM(cod1Actors->defaults.allocation.cell0120);BAD_AIM(cod1Actors->combat.enemy.generation);
  }
#undef BAD_AIM
  assert(sessionReads==3);sessionAccept=0;
  assert(!ActorMapPathCommandCurrent(&cmd,1)&&!strcmp(rejectedClaim,"session")&&sessionReads==5);
  sessionAccept=1;*cod1Actors=savedActor;*cod1FaceFrames=savedFace;
 }
#define BAD_PUSH(x) do{ ++x;assert(!ActorControllerRecordDomain(&op,&a));--x; }while(0)
 if(base==4&&source==2&&arrived&&!direct){
  cod1ActorRecord_t saved=a;
  cod1ActorActualState_t entered=actual;
  cod1ActorCriticalState_t pending=queue;
  /* A fresh vector order interrupted by the next scripted action
   * during a critical run, before the actual goal notification. */
  a.alive=a.dynamicTargetApplied=1;a.placedTargetApplied=0;
  a.spawnCompletion.operation=3;a.spawnCompletion.serial=l->serial;
  a.goal.assigned=0;memset(&a.goal.node,0,sizeof(a.goal.node));a.goal.changed=1;
  a.rawGoalCell078f=0;a.goal.assignment=a.positionAssignment=a.mapPath.goal=7;
  a.initialGoalAssignment=a.mapPath.replacement=0;
  a.defaults.allocation.cell025c=1;a.defaults.allocation.cell0120=2;m->timer28=500;
  before=a;
  assert(ActorControllerRecordDomain(&op,&a));
  BAD_PUSH(a.spawnCompletion.serial);BAD_PUSH(a.positionAssignment);BAD_PUSH(a.placedTargetApplied);
  BAD_PUSH(a.mapPath.replacement);BAD_PUSH(a.mapPath.singleWait);BAD_PUSH(yieldState);
  a.mapPath.timeout=-1;assert(!ActorControllerRecordDomain(&op,&a));
  a.mapPath.timeout=level.time;before=a;assert(ActorControllerRecordDomain(&op,&a));
  BAD_PUSH(a.mapPath.timeout);a.mapPath.timeout=level.time-1;before=a;
  assert(ActorControllerRecordDomain(&op,&a));
  BAD_PUSH(a.mapPath.category);BAD_PUSH(a.mapPath.contact.serial);BAD_PUSH(m->timer28);
  BAD_PUSH(a.defaults.allocation.cell025c);BAD_PUSH(a.defaults.allocation.cell0120);
  BAD_PUSH(a.critical.commands[0].operation);BAD_PUSH(a.turretMount.currentStack[1]);
  BAD_PUSH(a.pathGraphReceipt);BAD_PUSH(m->lastSelectionFrame);BAD_PUSH(a.mapPath.releasedTree);
  a.rawGoalCell078f=2;assert(!ActorControllerRecordDomain(&op,&a));a.rawGoalCell078f=0;
  a.alive=0;assert(!ActorControllerRecordDomain(&op,&a));a.alive=1;
  a.mapPath.releasedFrame=0;assert(!ActorControllerRecordDomain(&op,&a));a.mapPath.releasedFrame=60;
  assert(ActorControllerScriptStart(&op,&entered,&pending)&&entered.top==1&&entered.stack[1]==9);
  assert(!a.rawGoalCell078f&&!a.pathGraphReceipt&&!a.mapPath.frame&&!a.mapPath.goal&&
         !C1PFWord(path,0x380)&&a.positionAssignment==7&&!memcmp(&a.goal,&before.goal,sizeof(a.goal)));
  before=a=saved;
 }
 if(search&&a.goal.assigned){
  cod1ActorRecord_t saved=a;
  cod1ActorActualState_t entered=actual;
  cod1ActorCriticalState_t pending=queue;
  a.mapPath.category=7;m->timer28=202;
  ++a.goal.assignment;a.goal.changed=0;a.initialGoalAssignment=0;
  assert(!ActorControllerRecordDomain(&op,&a));
  before=a;
  assert(ActorControllerRecordDomain(&op,&a));
  assert(ActorMapMovementBeforePush(l,&a,f.frame,op.treeOwnerIdentity,op.map.bank.program));
  BAD_PUSH(a.pathGraphReceipt);BAD_PUSH(a.mapPath.replacement);BAD_PUSH(m->timer28);
  BAD_PUSH(a.mapPath.category);BAD_PUSH(a.defaults.pathWords[0x380/4]);
  BAD_PUSH(a.turretMount.currentTop);BAD_PUSH(a.mapPath.frame);BAD_PUSH(a.positionAssignment);
  a.goal.changed=1;before=a;assert(!ActorControllerRecordDomain(&op,&a));
  a.goal.changed=0;++a.goal.assignment;before=a;assert(!ActorControllerRecordDomain(&op,&a));
  --a.goal.assignment;before=a;
  assert(ActorControllerScriptStart(&op,&entered,&pending)&&entered.top==1&&entered.stack[1]==9);
  assert(a.goal.assignment==before.goal.assignment&&!a.mapPath.frame&&!a.mapPath.goal);
  before=a=saved;
 }
 if(aim&&!arrived&&a.goal.assigned){
  cod1ActorRecord_t savedAim=a;
  cod1ActorActualState_t entered=actual;
  cod1ActorCriticalState_t pending=queue;
  a.goal.assigned=0;memset(&a.goal.node,0,sizeof(a.goal.node));a.goal.changed=1;
  a.positionAssignment=++a.goal.assignment;a.initialGoalAssignment=0;
  assert(!ActorControllerRecordDomain(&op,&a));before=a;
  assert(ActorControllerRecordDomain(&op,&a));
  assert(ActorMapMovementBeforePush(l,&a,f.frame,op.treeOwnerIdentity,op.map.bank.program));
  BAD_PUSH(a.positionAssignment);BAD_PUSH(a.mapPath.replacement);BAD_PUSH(a.pathGraphReceipt);
  BAD_PUSH(a.defaults.pathWords[0x380/4]);BAD_PUSH(m->timer28);BAD_PUSH(a.mapPath.category);
  BAD_PUSH(a.turretMount.currentTop);BAD_PUSH(a.mapPath.frame);
  a.goal.changed=0;before=a;assert(!ActorControllerRecordDomain(&op,&a));
  a.goal.changed=1;++a.goal.assignment;++a.positionAssignment;before=a;
  assert(!ActorControllerRecordDomain(&op,&a));
  --a.goal.assignment;--a.positionAssignment;before=a;
  assert(ActorControllerScriptStart(&op,&entered,&pending)&&entered.top==1&&entered.stack[1]==9);
  assert(a.positionAssignment==a.goal.assignment&&!a.mapPath.frame&&!a.mapPath.goal);
  before=a=savedAim;
 }
 BAD_PUSH(a.goal.assignment);BAD_PUSH(a.initialGoalAssignment);BAD_PUSH(a.goalGraphReceipt);
 BAD_PUSH(a.mapPath.frame);BAD_PUSH(a.mapPath.source);BAD_PUSH(a.mapPath.goal);
 BAD_PUSH(a.scriptedAux.admitted);BAD_PUSH(a.scriptedAux.prefix);BAD_PUSH(a.critical.command_count);
 BAD_PUSH(a.critical.commands[0].operation);BAD_PUSH(a.critical.commands[0].state);
 BAD_PUSH(op.treeOwnerIdentity);BAD_PUSH(op.map.queued.selection);BAD_PUSH(a.turretMount.currentTop);
 BAD_PUSH(a.scriptedController.force250);BAD_PUSH(a.scriptedController.actorSerial);
 BAD_PUSH(a.combat.active);BAD_PUSH(a.pathPlanning);BAD_PUSH(a.mapPath.contact.serial);
 BAD_PUSH(a.critical.stack[0]);BAD_PUSH(a.turretMount.currentStack[0]);
 if(pain){
  const int action=m->timer28;
  m->timer28=base==2?500:200;assert(!ActorControllerRecordDomain(&op,&a));m->timer28=action;
  if(base==2){
   BAD_PUSH(a.combat.coverRoot);BAD_PUSH(a.scriptedAux.link);
   m->timer28=211;assert(ActorControllerRecordDomain(&op,&a));
   m->timer28=210;assert(!ActorControllerRecordDomain(&op,&a));m->timer28=action;
   actual.stack[0]=4;assert(!ActorControllerScriptStart(&op,&actual,&queue));actual.stack[0]=base;
  }
  BAD_PUSH(m->timer28);
  BAD_PUSH(a.mapPath.category);BAD_PUSH(m->painHeldNode);BAD_PUSH(op.q.step.frame_generation);
  BAD_PUSH(a.turretMount.currentStack[1]);BAD_PUSH(a.turretMount.claimedNode40);
  BAD_PUSH(a.defaults.allocation.cell0120);BAD_PUSH(a.pathGraphReceipt);BAD_PUSH(a.mapPath.kind);
  C1PFSetWord(path,0x380,1);assert(!ActorControllerRecordDomain(&op,&a));C1PFSetWord(path,0x380,0);
  ++queue.commands[0].operation;assert(!ActorControllerScriptStart(&op,&actual,&queue));
  --queue.commands[0].operation;
 }
 if(arrived){
  if(!aim)BAD_PUSH(a.rawGoalCell078f);
  if(source==1){
   BAD_PUSH(m->timer28);BAD_PUSH(a.defaults.allocation.cell0120);BAD_PUSH(a.defaults.allocation.cell025c);
   BAD_PUSH(a.pathGraphReceipt);BAD_PUSH(a.mapPath.replacement);BAD_PUSH(a.mapPath.kind);
   BAD_PUSH(a.defaults.pathWords[0x380/4]);BAD_PUSH(a.scriptedAux.link);
   if(a.mapPath.replacement){
    a.goal.changed=0;before=a;assert(!ActorControllerRecordDomain(&op,&a));
    a.goal.changed=1;before=a;
    --a.mapPath.replacement;assert(!ActorControllerRecordDomain(&op,&a));++a.mapPath.replacement;
   }
   a.mapPath.source=m->currentSource=3;assert(!ActorControllerRecordDomain(&op,&a));
   a.mapPath.source=m->currentSource=1;
  }
  BAD_PUSH(a.mapPath.category);BAD_PUSH(op.q.step.frame_generation);
  BAD_PUSH(a.turretMount.currentStack[1]);BAD_PUSH(a.turretMount.claimedNode40);
  ++queue.commands[0].operation;assert(!ActorControllerScriptStart(&op,&actual,&queue));
  --queue.commands[0].operation;
 }
 if(base==2){
  BAD_PUSH(m->timer28);BAD_PUSH(a.defaults.allocation.cell0120);BAD_PUSH(a.mapPath.category);
  BAD_PUSH(a.combat.receipt);BAD_PUSH(a.combat.enemy.generation);BAD_PUSH(s->enemy.slot);
  BAD_PUSH(a.turretMount.claimedNode40);BAD_PUSH(s->rawGoal.node0040);BAD_PUSH(s->claimGraph);
  s->enemyKnown=0;assert(!ActorControllerRecordDomain(&op,&a));s->enemyKnown=1;
  a.turretMount.currentStack[0]=a.critical.stack[0]=1;
  assert(!ActorControllerRecordDomain(&op,&a));
  a.turretMount.currentStack[0]=a.critical.stack[0]=base;
 }
 if(direct){BAD_PUSH(a.mapPath.directInit);BAD_PUSH(a.mapPath.directTree);}
 else {BAD_PUSH(a.mapPath.releasedSelection);BAD_PUSH(a.mapPath.releasedTree);}
 if(pathMove){
  BAD_PUSH(a.pathGraphReceipt);C1PFSetShort(path,0x382,3);
  assert(!ActorControllerRecordDomain(&op,&a));C1PFSetShort(path,0x382,4);
 }
 /* Aim, a pathless search and a stop can all retain a live peer at
  * PUSH. The consumed stack can retain an inactive 8. */
 if((aim||search||(source==1&&base==4))&&!arrived&&!direct&&a.goal.assigned)
 for(int variant=0;variant<(search?6:aim?1:2);variant++){
  static const int actions[]={204,203,205,206,208,210};
  const int spawned=search||variant;
  const cod1ActorRecord_t saved=*cod1Actors,moving=a;
  const uint64_t identity=cod1FaceFrames->identity;
  cod1ActorActualState_t entered=actual;
  cod1ActorCriticalState_t pending=queue;
  const int linked=currentLink;
  cod1FaceFrames->identity=seal.identity;
  a.scriptedAux.link=FRESH_LINK_ATTACHED;a.defaults.allocation.cell025c=4;
  a.turretMount.currentStack[1]=entered.stack[1]=COD1_CRITICAL_STATE;
  a.mapPath.contact=(cod1ActorLease_t){{l->entity.epoch,228,22},1,3,80,COD1_ACTOR_LEASE_ACTOR};
  if(spawned){
   a.placedTargetApplied=0;a.dynamicTargetApplied=1;
   a.spawnCompletion.operation=77;a.spawnCompletion.serial=l->serial;
   a.spawnCompletion.program=op.map.bank.program;
   a.spawnCompletion.runtime=m->runtime;a.spawnCompletion.catalog=m->catalog;
   a.goal.assignment=a.mapPath.goal=a.initialGoalAssignment=1;
  }
  if(search){
   a.defaults.allocation.cell025c=2;m->timer28=actions[variant];
   assert(ActorMapCombatSearching(&a));
  }
  if(base==4){
   a.defaults.allocation.cell025c=7;a.defaults.allocation.cell0120=2;m->timer28=500;
   currentLink=1;before=*cod1Actors=a;
   assert(!ActorControllerRecordDomain(&op,&a));
   currentPeer=1;assert(ActorControllerRecordDomain(&op,&a));
   currentLink=0;assert(!ActorControllerRecordDomain(&op,&a));currentLink=1;
   BAD_PUSH(before.mapPath.contact.serial);BAD_PUSH(a.mapPath.contact.serial);
   BAD_PUSH(cod1Actors->mapPath.contact.serial);BAD_PUSH(cod1Actors->mapPath.category);
   BAD_PUSH(cod1Actors->pathGraphReceipt);BAD_PUSH(cod1Actors->scriptedController.selectionSerial);
   BAD_PUSH(cod1Actors->mapPath.frame);BAD_PUSH(op.q.step.frame_generation);
   assert(ActorControllerScriptStart(&op,&entered,&pending)&&entered.top==1&&entered.stack[1]==9);
   assert(!a.mapPath.source&&!a.mapPath.frame&&a.mapPath.contact.serial==80);
   a.turretMount.currentTop=1;a.turretMount.currentStack[1]=9;a.critical.command_count=0;
   m->force250=0;
   assert(!ActorControllerRecordDomain(&op,&a));
   before=*cod1Actors=a;
   assert(ActorControllerRecordDomain(&op,&a));
   BAD_PUSH(cod1Actors->mapPath.frame);BAD_PUSH(cod1Actors->mapPath.source);
   BAD_PUSH(cod1Actors->mapPath.push.selection);BAD_PUSH(cod1Actors->mapPath.push.registration);
   BAD_PUSH(a.mapPath.contact.serial);BAD_PUSH(cod1Actors->mapPath.contact.serial);
   a.mapPath.contact.serial=0;assert(!ActorControllerRecordDomain(&op,&a));
   a=before;a.defaults.allocation.cell025c=4;
  }else for(int retired=0;retired<=1;retired++){
   /* The new scripted category is staged before the MAIN cleanup. */
   if(retired&&search)a.defaults.allocation.cell025c=4;
   before=*cod1Actors=a;
   currentPeer=0;currentLink=1;assert(!ActorControllerRecordDomain(&op,&a));
   currentPeer=1;currentLink=0;assert(!ActorControllerRecordDomain(&op,&a));
   currentLink=1;assert(ActorControllerRecordDomain(&op,&a));
   assert(!ActorMapMovementBeforePush(l,&a,f.frame,op.treeOwnerIdentity,op.map.bank.program));
   BAD_PUSH(before.mapPath.contact.serial);BAD_PUSH(before.defaults.pathWords[0x380/4]);
   BAD_PUSH(before.mapPath.frame);BAD_PUSH(a.mapPath.contact.entity.generation);
   BAD_PUSH(cod1Actors->mapPath.contact.serial);BAD_PUSH(cod1Actors->mapPath.category);
   BAD_PUSH(cod1Actors->pathGraphReceipt);BAD_PUSH(cod1Actors->scriptedController.selectionSerial);
   BAD_PUSH(cod1Actors->defaults.pathWords[0x380/4]);BAD_PUSH(op.q.step.frame_generation);
   before.mapPath.contact.serial=a.mapPath.contact.serial=0;
   assert(!ActorControllerRecordDomain(&op,&a));before=a=*cod1Actors;
#define BAD_LINKED(change) do{const cod1ActorRecord_t intact=a;change;before=*cod1Actors=a; \
   assert(!ActorControllerRecordDomain(&op,&a));before=*cod1Actors=a=intact;}while(0)
   BAD_LINKED(a.mapPath.contact.kind=COD1_ACTOR_LEASE_PLAYER);
   BAD_LINKED(a.mapPath.contact.actorIndex=l->actorIndex);
   BAD_LINKED(a.mapPath.contact.sentientIndex=l->sentientIndex);
   BAD_LINKED(++a.mapPath.contact.serial);BAD_LINKED(++a.mapPath.contact.entity.generation);
   BAD_LINKED(++a.mapPath.contact.entity.epoch);BAD_LINKED(a.scriptedAux.link=FRESH_LINK_UNATTACHED);
   BAD_LINKED(++a.defaults.allocation.cell0120);BAD_LINKED(++a.defaults.allocation.cell025c);
   if(search){
    BAD_LINKED(m->timer28=200);BAD_LINKED(m->timer28=202);
    BAD_LINKED(m->timer28=207);BAD_LINKED(m->timer28=209);BAD_LINKED(m->timer28=211);
    BAD_LINKED(m->currentSource=GSC_MAP_COMBAT);
    BAD_LINKED(a.initialGoalAssignment=0);BAD_LINKED(++a.turretMount.claimedNode40);
    BAD_LINKED(a.defaults.allocation.cell025c=retired?2:4);
   }else BAD_LINKED(++m->timer28);
   BAD_LINKED(++a.mapPath.category);BAD_LINKED(++a.pathGraphReceipt);
   BAD_LINKED(++a.combat.coverRoot);BAD_LINKED(++a.combat.receipt);BAD_LINKED(++a.positionAssignment);
   BAD_LINKED(++a.mapPath.frame);BAD_LINKED(++a.mapPath.goal);BAD_LINKED(++a.mapPath.source);
   BAD_LINKED(++a.defaults.pathWords[0x380/4]);BAD_LINKED(++a.turretMount.currentTop);
   if(retired){
    BAD_LINKED(++a.mapPath.push.frame);BAD_LINKED(++a.mapPath.push.registration);
    BAD_LINKED(++a.mapPath.push.tree);BAD_LINKED(++a.mapPath.push.selection);
    BAD_LINKED(++a.critical.command_count);
   }else{
    BAD_LINKED(a.critical.commands[0].operation=1);BAD_LINKED(++a.critical.commands[0].state);
    assert(ActorControllerScriptStart(&op,&entered,&pending)&&entered.top==1&&entered.stack[1]==9);
    assert(!a.mapPath.frame&&!a.pathGraphReceipt&&!C1PFWord(path,0x380)&&a.mapPath.contact.serial==80);
    a.turretMount.currentTop=1;a.turretMount.currentStack[1]=9;a.critical.command_count=0;m->force250=0;
    assert(!ActorControllerRecordDomain(&op,&a));
   }
#undef BAD_LINKED
  }
  m->currentSource=4;++m->selectionSerial;m->lastSelectionFrame=f.frame;*cod1Actors=a;
  assert(!ActorMapScriptedStartDomain(l,&a,NULL)&&ActorMapScriptedStartDomain(l,cod1Actors,NULL));
  assert(ActorMapStartPredecessor(&seal,l,cod1Actors,r,&f));
  currentPeer=0;assert(!ActorMapScriptedStartDomain(l,cod1Actors,NULL));currentPeer=1;
  if(!aim){
#define BAD_PASSENGER(change) do{change;assert(!ActorMapScriptedStartDomain(l,cod1Actors,NULL));*cod1Actors=a;}while(0)
   BAD_PASSENGER(cod1Actors->scriptedAux.link=FRESH_LINK_UNATTACHED);
   BAD_PASSENGER(cod1Actors->mapPath.contact.kind=COD1_ACTOR_LEASE_PLAYER);
   BAD_PASSENGER(++cod1Actors->mapPath.contact.entity.generation);
   BAD_PASSENGER(cod1Actors->initialGoalAssignment=0);
   if(spawned)BAD_PASSENGER(++cod1Actors->spawnCompletion.serial);
   else BAD_PASSENGER(cod1Actors->placedTargetApplied=0);
   BAD_PASSENGER(++cod1Actors->defaults.allocation.cell0120);
   BAD_PASSENGER(++cod1Actors->defaults.allocation.cell025c);
   BAD_PASSENGER(++cod1Actors->mapPath.push.frame);
   BAD_PASSENGER(++cod1Actors->mapPath.push.tree);
   BAD_PASSENGER(++cod1Actors->mapPath.push.selection);
   BAD_PASSENGER(++cod1Actors->mapPath.push.heldNode);
   BAD_PASSENGER(++cod1Actors->combat.active);
   BAD_PASSENGER(++cod1Actors->mapPath.category);
   BAD_PASSENGER(++cod1Actors->critical.command_count);
   BAD_PASSENGER(++cod1Actors->pathGraphReceipt);
#undef BAD_PASSENGER
  }
  ++r->notify->serial;assert(!ActorMapStartPredecessor(&seal,l,cod1Actors,r,&f));--r->notify->serial;
  {
   C1NormalRecord n={0};
   n.present=1;n.revision=2;n.mapSlot=46;n.mapRegistration=8;n.mapSelection=m->selectionSerial;
   n.mapIdentity=op.treeOwnerIdentity;n.lease=*l;
   assert(!ActorMapScriptedStartDomain(l,cod1Actors,&n));
   cod1Actors->scriptedAux.prefix=FRESH_PREFIX_UNUSED;cod1Actors->scriptedAux.record=FRESH_AUX_OWNED;
   assert(ActorMapScriptedStartDomain(l,cod1Actors,&n)&&!ActorMapScriptedStartDomain(l,cod1Actors,NULL));
#define BAD_REGISTERED(x) do{++(x);assert(!ActorMapScriptedStartDomain(l,cod1Actors,&n));--(x);}while(0)
   BAD_REGISTERED(n.mapIdentity);BAD_REGISTERED(n.mapSelection);BAD_REGISTERED(n.lease.serial);
   BAD_REGISTERED(cod1Actors->mapPath.contact.entity.generation);BAD_REGISTERED(cod1Actors->mapPath.contact.serial);
   if(search){
    cod1Actors->scriptedController.timer28=207;assert(!ActorMapScriptedStartDomain(l,cod1Actors,&n));
    cod1Actors->scriptedController.timer28=actions[variant];
   }else BAD_REGISTERED(cod1Actors->scriptedController.timer28);
   BAD_REGISTERED(cod1Actors->mapPath.push.registration);
   BAD_REGISTERED(cod1Actors->mapPath.push.frame);BAD_REGISTERED(cod1Actors->mapPath.push.selection);
#undef BAD_REGISTERED
   currentPeer=0;assert(!ActorMapScriptedStartDomain(l,cod1Actors,&n));
   currentPeer=1;currentLink=0;assert(!ActorMapScriptedStartDomain(l,cod1Actors,&n));
   currentLink=1;
   const cod1ActorRecord_t registered=*cod1Actors;
   for(int detached=0;detached<=(!aim&&spawned);++detached){
   *cod1Actors=registered;currentLink=1;
   C1ControllerOperation update=op;
   C1NormalRecord*p=&update.recordBefore;
   update.kind=C1CTRL_UPDATE;update.recordPointerBefore=p;cod1NormalRecords[0]=1;
   *p=n;p->resources=op.resourceRevision;p->runtime=m->runtime;p->catalog=m->catalog;
   p->created=op.now;p->updated=-1;p->value.clip=873;
   before=a=*cod1Actors;
   assert(a.initialGoalAssignment==a.goal.assignment&&ActorControllerRecordDomain(&update,&a));
   assert(ActorControllerRecordDomain(&update,cod1Actors));
   /* Parent motion has already updated the published transform when
    * the normal record returns. Only its precomputed result may differ. */
   {
    C1ControllerExpected e={0};
    update.expected=&e;update.busy=1;e.actor=before;e.present=e.committed=1;
    e.recordPointer=p;e.record=*p;e.record.updated=update.now;
    e.actor.nativeData.entity.origin[1]+=3.125f;e.actor.nativeData.entity.angles[0]+=0.875f;
    *cod1Actors=e.actor;
    assert(ActorControllerRecordDomain(&update,cod1Actors));
    assert(!ActorControllerRecordDomain(&update,&a));
#define BAD_RETURN(change) do{C1ControllerExpected saved=e;cod1ActorRecord_t original=*cod1Actors; \
 change;assert(!ActorControllerRecordDomain(&update,cod1Actors));e=saved;*cod1Actors=original;}while(0)
    BAD_RETURN(e.present=0);BAD_RETURN(e.committed=0);BAD_RETURN(e.recordPointer=NULL);
    BAD_RETURN(--e.record.updated);BAD_RETURN(++cod1Actors->nativeData.entity.angles[0]);
    BAD_RETURN(++cod1Actors->nativeData.entity.origin[1]);BAD_RETURN(++cod1Actors->scriptedAux.revision);
    BAD_RETURN(++cod1Actors->mapPath.contact.entity.generation);
    BAD_RETURN(++e.actor.mapPath.contact.serial;*cod1Actors=e.actor);
    BAD_RETURN(++e.actor.mapPath.push.frame;*cod1Actors=e.actor);
    update.busy=0;assert(!ActorControllerRecordDomain(&update,cod1Actors));update.busy=1;
    update.expected=NULL;assert(!ActorControllerRecordDomain(&update,cod1Actors));
    *cod1Actors=before;
#undef BAD_RETURN
   }
#define BAD_UPDATE(v) do{++(v);assert(!ActorControllerRecordDomain(&update,&a));--(v);}while(0)
   BAD_UPDATE(before.mapPath.contact.serial);BAD_UPDATE(cod1Actors->mapPath.contact.serial);
   a.mapPath.contact.serial=0;assert(!ActorControllerRecordDomain(&update,&a));a=before;
   BAD_UPDATE(a.mapPath.contact.entity.generation);BAD_UPDATE(p->mapIdentity);
   BAD_UPDATE(p->mapSelection);--p->mapRegistration;assert(!ActorControllerRecordDomain(&update,&a));++p->mapRegistration;
   BAD_UPDATE(p->lease.serial);BAD_UPDATE(a.goalGraphReceipt);BAD_UPDATE(a.initialGoalAssignment);
   BAD_UPDATE(cod1FaceFrames->identity);BAD_UPDATE(a.mapPath.push.frame);
   currentPeer=0;assert(!ActorControllerRecordDomain(&update,&a));currentPeer=1;
   currentLink=0;assert(!ActorControllerRecordDomain(&update,&a));currentLink=1;
   p->value.firstUpdate=1;p->updated=update.now;
   assert(ActorControllerRecordDomain(&update,&a));
   ++update.q.step.frame_generation;update.now+=50;
   assert(ActorControllerRecordDomain(&update,&a));
   /* UNLINK converts the running record to world space. The contact
    * predates the clip and must outlive the parent through SELECT,
    * the remaining updates and release on the next frame. */
   if(detached){
    a.scriptedAux.link=FRESH_LINK_UNATTACHED;++a.scriptedAux.revision;
    before=*cod1Actors=a;currentLink=0;
    update.kind=C1CTRL_SELECT;
    assert(ActorControllerRecordDomain(&update,&a));
    assert(!ActorMapScriptedStartDomain(l,cod1Actors,p));
    BAD_UPDATE(p->parent.epoch);BAD_UPDATE(p->parent.generation);BAD_UPDATE(p->parent.slot);
    BAD_UPDATE(p->bindInverse[0]);BAD_UPDATE(p->bindInverse[11]);
    --p->revision;assert(!ActorControllerRecordDomain(&update,&a));++p->revision;
    BAD_UPDATE(p->mapSelection);BAD_UPDATE(p->mapIdentity);
    BAD_UPDATE(before.mapPath.contact.serial);BAD_UPDATE(cod1Actors->mapPath.contact.entity.generation);
    p->value.firstUpdate=0;assert(!ActorControllerRecordDomain(&update,&a));p->value.firstUpdate=1;
    p->updated=p->created-1;assert(!ActorControllerRecordDomain(&update,&a));p->updated=p->created;
    currentPeer=0;assert(!ActorControllerRecordDomain(&update,&a));currentPeer=1;
    update.kind=C1CTRL_UPDATE;assert(ActorControllerRecordDomain(&update,cod1Actors));
    ++detachedPassengers;
   }
   p->endFrame=update.q.step.frame_generation;p->endOrdinal=p->value.clip;p->value.clip=0;
   ++update.q.step.frame_generation;update.now+=50;
   {
    C1ControllerExpected e={0};
    update.expected=&e;update.busy=1;e.actor=before;e.record=*p;
    ++e.actor.scriptedAux.revision;e.actor.scriptedAux.record=FRESH_AUX_EMPTY;
    *cod1Actors=e.actor;cod1NormalRecords[0]=0;
    assert(ActorControllerRecordDomain(&update,cod1Actors));
    ++p->endFrame;assert(!ActorControllerRecordDomain(&update,cod1Actors));--p->endFrame;
    ++e.actor.scriptedAux.revision;assert(!ActorControllerRecordDomain(&update,cod1Actors));
    --e.actor.scriptedAux.revision;
    e.recordPointer=p;assert(!ActorControllerRecordDomain(&update,cod1Actors));e.recordPointer=NULL;
    cod1NormalRecords[0]=1;assert(!ActorControllerRecordDomain(&update,cod1Actors));
    update.expected=NULL;*cod1Actors=before;
   }
   a.scriptedAux.record=FRESH_AUX_EMPTY;update.recordPointerBefore=NULL;cod1NormalRecords[0]=0;
   before=*cod1Actors=a;
   assert(ActorControllerRecordDomain(&update,&a));
   BAD_UPDATE(p->endFrame);BAD_UPDATE(update.q.step.frame_generation);BAD_UPDATE(cod1NormalRecords[0]);
   BAD_UPDATE(cod1Actors->mapPath.contact.serial);BAD_UPDATE(before.mapPath.contact.serial);
   BAD_UPDATE(cod1FaceFrames->identity);BAD_UPDATE(a.scriptedAux.prefix);
   currentPeer=0;assert(!ActorControllerRecordDomain(&update,&a));currentPeer=1;
#undef BAD_UPDATE
   /* The first position read after POP precedes RESUME. The suspended
    * search and its separation peer still belong to this exact actor. */
   if(detached&&search){
    const C1FaceFrame savedFrame=*cod1FaceFrames;
    const int tick=level.time;
    level.time=cod1FaceFrames->tick=update.now;
    cod1FaceFrames->frame=a.mapPath.releasedFrame=update.q.step.frame_generation;
    a.mapPath.releasedSelection=m->selectionSerial;a.mapPath.releasedTree=p->mapIdentity;
    a.mapPath.releasedSerial=p->mapRegistration;a.mapPath.releasedSlot=p->mapSlot;
    a.mapPath.releasedLeaf=p->endOrdinal;
    a.turretMount.currentTop=a.critical.top=0;m->resumed4=1;a.combat.attempt=op.now;
    *cod1Actors=a;
    assert(ActorMapReleasedFrame(l,cod1Actors,cod1FaceFrames->frame));
    assert(ActorMapResumingContact(l,cod1Actors));
#define BAD_POP(change) do{change;assert(!ActorMapResumingContact(l,cod1Actors));*cod1Actors=a;}while(0)
    BAD_POP(++cod1Actors->mapPath.contact.entity.generation);
    BAD_POP(cod1Actors->mapPath.contact.kind=COD1_ACTOR_LEASE_PLAYER);
    BAD_POP(++cod1Actors->mapPath.releasedFrame);BAD_POP(++cod1Actors->mapPath.releasedTree);
    BAD_POP(++cod1Actors->mapPath.releasedSelection);BAD_POP(++cod1Actors->mapPath.push.registration);
    BAD_POP(++cod1Actors->critical.command_count);BAD_POP(++cod1Actors->turretMount.currentTop);
    BAD_POP(++cod1Actors->scriptedAux.link);BAD_POP(++cod1Actors->scriptedAux.record);
    BAD_POP(++cod1Actors->scriptedAux.prefix);BAD_POP(++cod1Actors->initialGoalAssignment);
    BAD_POP(++cod1Actors->spawnCompletion.serial);BAD_POP(cod1Actors->dynamicTargetApplied=0);
    BAD_POP(++cod1Actors->placedTargetApplied);BAD_POP(++cod1Actors->positionAssignment);
    BAD_POP(++cod1Actors->mapPath.replacement);BAD_POP(++cod1Actors->mapPath.kind);
    BAD_POP(++cod1Actors->defaults.allocation.cell0120);BAD_POP(++cod1Actors->defaults.allocation.cell025c);
    BAD_POP(++cod1Actors->mapPath.category);BAD_POP(++cod1Actors->mapPath.push.heldNode);
    BAD_POP(++cod1Actors->combat.coverRoot);BAD_POP(cod1Actors->combat.attempt=level.time);
    BAD_POP(cod1Actors->scriptedController.timer28=207);BAD_POP(cod1Actors->scriptedController.timer28=209);
    BAD_POP(cod1Actors->scriptedController.timer28=211);BAD_POP(cod1Actors->scriptedController.timer28=202);
    currentPeer=0;assert(!ActorMapResumingContact(l,cod1Actors));currentPeer=1;
    assert(ActorMapResumingContact(l,cod1Actors));
#undef BAD_POP
    level.time=tick;*cod1FaceFrames=savedFrame;
   }
   }
  }
  if(aim)++linkedAimStarts;else if(search)++linkedSearchStarts;else ++linkedStopStarts;
  currentLink=linked;currentPeer=0;cod1FaceFrames->identity=identity;
  *cod1Actors=saved;before=a=moving;
 }
 /* The combat walk still owns its separation peer at SET(8,9).
  * Validate both SELECT images and the initial registration. */
 if(source==3&&base==2&&!arrived){
  const cod1ActorRecord_t saved=*cod1Actors,moving=a;
  const uint64_t identity=cod1FaceFrames->identity;
  cod1ActorActualState_t entered=actual;
  cod1ActorCriticalState_t pending=queue;
  cod1FaceFrames->identity=seal.identity;
  a.goal.assigned=0;memset(&a.goal.node,0,sizeof(a.goal.node));a.goal.changed=1;
  a.mapPath.goal=a.positionAssignment=++a.goal.assignment;a.initialGoalAssignment=0;
  a.turretMount.currentTop=entered.top=1;a.turretMount.currentStack[1]=entered.stack[1]=COD1_CRITICAL_STATE;
  a.critical.commands[0].operation=pending.commands[0].operation=1;
  a.mapPath.category=a.defaults.allocation.cell025c=7;
  a.mapPath.contact.serial=8;
  before=*cod1Actors=a;
  assert(ActorMapRetainedStop(&a)&&ActorMapCombatStopped(&a));
  assert(!ActorControllerRecordDomain(&op,&a));
  currentPeer=1;assert(ActorControllerRecordDomain(&op,&a));
  BAD_PUSH(before.mapPath.contact.serial);BAD_PUSH(a.mapPath.contact.serial);
  BAD_PUSH(cod1Actors->mapPath.contact.serial);BAD_PUSH(cod1Actors->mapPath.category);
  BAD_PUSH(cod1Actors->pathGraphReceipt);BAD_PUSH(cod1Actors->scriptedController.selectionSerial);
  BAD_PUSH(cod1Actors->defaults.pathWords[0x380/4]);BAD_PUSH(op.q.step.frame_generation);
  BAD_PUSH(a.scriptedAux.link);BAD_PUSH(a.critical.commands[0].operation);
  BAD_PUSH(a.turretMount.currentStack[1]);BAD_PUSH(a.scriptedController.timer28);
  BAD_PUSH(a.mapPath.frame);BAD_PUSH(a.positionAssignment);BAD_PUSH(a.combat.receipt);
  BAD_PUSH(a.combat.coverRoot);BAD_PUSH(a.goal.assignment);BAD_PUSH(a.defaults.allocation.cell0120);
  assert(ActorControllerScriptStart(&op,&entered,&pending)&&entered.top==1&&entered.stack[1]==9);
  assert(!a.mapPath.frame&&!a.pathGraphReceipt&&!C1PFWord(path,0x380)&&a.mapPath.contact.serial==8);
  a.turretMount.currentStack[1]=9;a.critical.command_count=0;m->force250=0;
  assert(!ActorControllerRecordDomain(&op,&a));
  before=*cod1Actors=a;
  assert(ActorControllerRecordDomain(&op,&a));
  BAD_PUSH(a.mapPath.contact.serial);BAD_PUSH(cod1Actors->mapPath.contact.serial);
  BAD_PUSH(a.mapPath.push.frame);BAD_PUSH(a.mapPath.push.registration);BAD_PUSH(a.mapPath.push.tree);
  m->currentSource=4;++m->selectionSerial;m->lastSelectionFrame=f.frame;*cod1Actors=a;
  assert(!ActorMapScriptedStartDomain(l,&a,NULL)&&ActorMapScriptedStartDomain(l,cod1Actors,NULL));
  assert(ActorMapStartPredecessor(&seal,l,cod1Actors,r,&f));
  currentPeer=0;assert(!ActorMapScriptedStartDomain(l,cod1Actors,NULL));
  currentPeer=1;cod1FaceFrames->identity++;assert(!ActorMapScriptedStartDomain(l,cod1Actors,NULL));
  cod1FaceFrames->identity--;
  {
   C1NormalRecord n={0};
   n.present=1;n.revision=2;n.mapSlot=46;n.mapRegistration=8;n.mapSelection=m->selectionSerial;
   n.mapIdentity=op.treeOwnerIdentity;n.lease=*l;
   assert(!ActorMapScriptedStartDomain(l,cod1Actors,&n));
   cod1Actors->scriptedAux.prefix=FRESH_PREFIX_UNUSED;cod1Actors->scriptedAux.record=FRESH_AUX_OWNED;
   assert(ActorMapScriptedStartDomain(l,cod1Actors,&n)&&!ActorMapScriptedStartDomain(l,cod1Actors,NULL));
   n.mapRegistration--;assert(!ActorMapScriptedStartDomain(l,cod1Actors,&n));n.mapRegistration++;
   n.lease.serial++;assert(!ActorMapScriptedStartDomain(l,cod1Actors,&n));n.lease.serial--;
   currentPeer=0;assert(!ActorMapScriptedStartDomain(l,cod1Actors,&n));
  }
  currentPeer=0;cod1FaceFrames->identity=identity;*cod1Actors=saved;before=a=moving;
 }
 assert(!memcmp(&before,&a,sizeof(a)));
 assert(ActorControllerScriptStart(&op,&actual,&queue));
 assert(actual.top==1&&actual.stack[1]==9&&m->force250&&!queue.command_count);
 assert(actual.stack[0]==base&&queue.stack[0]==base&&actual.base_entered_ms==1400);
 if(pain)++painReplacements[base];
 if(source==1&&arrived){assert(!a.mapPath.replacement);++stopReplacements;}
 assert(a.mapPath.push.selection==m->selectionSerial&&a.mapPath.push.registration==7&&
        !a.mapPath.directInit&&!a.mapPath.releasedTree&&!a.mapPath.frame&&!a.pathGraphReceipt);
 assert(!C1PFWord(path,0x380)&&C1PFShort(path,0x386)==pathMove);
 if(pathMove)assert(C1PFFloat(path,0x3b0)==13);
 a.turretMount.currentTop=1;a.turretMount.currentStack[1]=9;a.critical.command_count=0;
 m->force250=0;before=a;
 assert(ActorControllerRecordDomain(&op,&a));
 assert(!ActorMapMovementBeforePush(l,&a,f.frame,op.treeOwnerIdentity,op.map.bank.program));
 BAD_PUSH(a.mapPath.push.selection);BAD_PUSH(a.mapPath.push.frame);BAD_PUSH(a.mapPath.push.lower);
 BAD_PUSH(a.mapPath.push.registration);BAD_PUSH(a.mapPath.push.tree);BAD_PUSH(a.critical.command_count);
#undef BAD_PUSH
 m->currentSource=4;m->selectionSerial++;m->lastSelectionFrame=f.frame;
 assert(ActorMapScriptedStartDomain(l,&a,NULL)&&!memcmp(&owner->goal,&a.goal,sizeof(a.goal)));
 assert(ActorMapStartPredecessor(&seal,l,&a,r,&f));
 assert(ActorMapScriptedGoalPath(&a,seal.identity,8));
 if(pathMove){
  assert(!ActorMapScriptedGoalPath(&a,seal.identity+1,8));
  assert(!ActorMapScriptedGoalPath(&a,seal.identity,7));
#define BAD_GOAL_ROUTE(x) do{++(x);assert(!ActorMapScriptedGoalPath(&a,seal.identity,8));--(x);}while(0)
  BAD_GOAL_ROUTE(a.mapPath.push.selection);BAD_GOAL_ROUTE(a.mapPath.push.frame);
  BAD_GOAL_ROUTE(a.mapPath.push.tree);BAD_GOAL_ROUTE(a.mapPath.push.lower);
  BAD_GOAL_ROUTE(a.mapPath.push.registration);BAD_GOAL_ROUTE(a.pathGraphReceipt);
  BAD_GOAL_ROUTE(m->currentSource);BAD_GOAL_ROUTE(m->lastSelectionFrame);
  BAD_GOAL_ROUTE(a.pathPlanning);BAD_GOAL_ROUTE(a.mapPath.frame);BAD_GOAL_ROUTE(a.mapPath.goal);
  BAD_GOAL_ROUTE(a.mapPath.source);BAD_GOAL_ROUTE(m->selectionSerial);
#undef BAD_GOAL_ROUTE
  for(unsigned lower=1;lower<=32;++lower){
   C1PFSetShort(path,0x386,(short)lower);a.mapPath.push.lower=lower;
   assert(ActorMapScriptedGoalPath(&a,seal.identity,8)==(lower<32));
   C1PFSetShort(path,0x382,1);assert(!ActorMapScriptedGoalPath(&a,seal.identity,8));
   C1PFSetShort(path,0x382,0);
  }
  C1PFSetShort(path,0x386,1);a.mapPath.push.lower=1;
 }
 m->selectionSerial++;assert(!ActorMapStartPredecessor(&seal,l,&a,r,&f));m->selectionSerial--;
 f.frame++;assert(!ActorMapStartPredecessor(&seal,l,&a,r,&f));f.frame--;
 r->notify->serial++;assert(!ActorMapStartPredecessor(&seal,l,&a,r,&f));r->notify->serial=0;
 if(base==2){
  C1NormalRecord*n=&op.recordBefore;
  a.scriptedAux.prefix=FRESH_PREFIX_UNUSED;a.scriptedAux.record=1;
  op.kind=C1CTRL_UPDATE;op.recordPointerBefore=n;cod1NormalRecords[0]=1;
  n->present=1;n->revision=2;n->mapSlot=46;n->mapRegistration=8;n->mapSelection=m->selectionSerial;
  n->mapIdentity=op.treeOwnerIdentity;n->lease=*l;n->resources=op.resourceRevision;
  n->runtime=m->runtime;n->catalog=m->catalog;n->created=op.now;n->updated=-1;n->value.clip=873;
  before=a;
  assert(ActorControllerRecordDomain(&op,&a));
  uint64_t savedTree=cod1FaceFrames->identity;
  cod1FaceFrames->identity=n->mapIdentity;
  assert(ActorMapScriptedClockOwner(l,&a,n)&&!ActorMapScriptedClockOwner(l,&a,NULL));
#define BAD_CLOCK(x) do{++(x);assert(!ActorMapScriptedClockOwner(l,&a,n));--(x);}while(0)
  BAD_CLOCK(n->mapSelection);BAD_CLOCK(n->lease.serial);BAD_CLOCK(n->mapIdentity);BAD_CLOCK(a.scriptedAux.prefix);
  BAD_CLOCK(a.scriptedAux.record);BAD_CLOCK(cod1FaceFrames->identity);BAD_CLOCK(cod1GenericMapOwner.epoch);
  BAD_CLOCK(a.mapPath.push.registration);BAD_CLOCK(a.turretMount.currentTop);
  cod1FaceFrames->identity=savedTree;
#undef BAD_CLOCK
  ++a.combat.receipt;assert(!ActorControllerRecordDomain(&op,&a));--a.combat.receipt;
  ++a.mapPath.push.tree;assert(!ActorControllerRecordDomain(&op,&a));--a.mapPath.push.tree;
  ++a.critical.stack[0];assert(!ActorControllerRecordDomain(&op,&a));--a.critical.stack[0];
  /* A marker replaces the destination during the active record. */
  a.goal.assigned=0;memset(&a.goal.node,0,sizeof(a.goal.node));a.goal.changed=1;
  a.positionAssignment=++a.goal.assignment;a.initialGoalAssignment=0;
  s->rawGoal.entityGoal=(GscEntityRef){64,0,4};s->rawGoal.node004c=3;s->chainGraph=a.goalGraphReceipt;
  n->value.firstUpdate=1;n->updated=op.now;
  assert(!ActorControllerRecordDomain(&op,&a));before=a;
  assert(ActorControllerRecordDomain(&op,&a));
  cod1GraphBusy=1;assert(ActorMapRecordGoal(&op,&a,a.goalGraphReceipt));cod1GraphBusy=0;
  n->endFrame=op.q.step.frame_generation;n->endOrdinal=n->value.clip;n->value.clip=0;
  ++op.q.step.frame_generation;op.now+=50;
  a.scriptedAux.record=FRESH_AUX_EMPTY;op.recordPointerBefore=NULL;cod1NormalRecords[0]=0;
  assert(ActorControllerRecordDomain(&op,&a));
  assert(Cod1ActorScriptedQueuePop(&queue)==1&&!queue.top&&queue.stack[0]==base);
  assert(Cod1ActorStateConsume(&actual,&queue,op.now,&callbacks));
  assert(!actual.top&&actual.stack[0]==base&&!queue.command_count&&queue.stack[0]==base);
  assert(actual.base_entered_ms==1400&&a.combat.active&&a.combat.receipt==a.goalGraphReceipt);
  assert(a.positionAssignment==a.goal.assignment&&ActorRefEqual(&s->enemy,&a.combat.enemy));
  GscActorControllerPrefixRun run={m->selectionSerial,l->serial,12,16,l->entity,GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD,0};
  uint64_t frame=op.q.step.frame_generation,identity=cod1FaceFrames->identity;
  a.turretMount.currentTop=actual.top;a.critical.top=queue.top;m->resumed4=1;
  a.mapPath.releasedFrame=frame;a.mapPath.releasedSelection=m->selectionSerial;
  a.mapPath.releasedTree=cod1FaceFrames->identity=n->mapIdentity;
  a.mapPath.releasedSerial=n->mapRegistration;a.mapPath.releasedSlot=n->mapSlot;a.mapPath.releasedLeaf=n->endOrdinal;
  assert(ActorMapScriptedResumeOwner(l,&a,&run,frame)&&!ActorMapResumedOwner(l,&a,&run,frame));
#define BAD_RESUME(x) do{++(x);assert(!ActorMapScriptedResumeOwner(l,&a,&run,frame));--(x);}while(0)
  BAD_RESUME(run.actor_serial);BAD_RESUME(run.selection_serial);BAD_RESUME(run.entity.generation);
  BAD_RESUME(run.record_present);BAD_RESUME(run.frontier);BAD_RESUME(cod1NormalRecords[0]);
  BAD_RESUME(a.turretMount.currentTop);BAD_RESUME(a.critical.top);BAD_RESUME(a.critical.command_count);
  BAD_RESUME(a.mapPath.push.selection);BAD_RESUME(a.mapPath.push.tree);BAD_RESUME(a.mapPath.push.registration);
  BAD_RESUME(a.mapPath.releasedFrame);BAD_RESUME(a.mapPath.releasedTree);BAD_RESUME(a.mapPath.releasedSelection);
  BAD_RESUME(a.combat.receipt);BAD_RESUME(s->enemy.generation);BAD_RESUME(a.pathGraphReceipt);
  assert(!ActorMapScriptedResumeOwner(l,&a,&run,frame+1));
  assert(ActorMapScriptedResumeOwner(l,&a,&run,frame));
  /* Open combat has replaced the suspended walk with 200 or 202.
   * No ordinary selection owns the remaining contact yet. */
  {
   const cod1ActorRecord_t saved=a;
   const C1FaceFrame savedFrame=*cod1FaceFrames;
   cod1FaceFrames->tick=a.combat.attempt=level.time;cod1FaceFrames->frame=frame;
   a.mapPath.contact.serial=8;
   for(int action=200;action<=202;action+=2){
    m->timer28=action;assert(ActorMapResumingContact(l,&a));
#define BAD_CONTACT(x) do{++(x);assert(!ActorMapResumingContact(l,&a));--(x);}while(0)
    BAD_CONTACT(m->timer28);BAD_CONTACT(m->currentSource);BAD_CONTACT(m->selectionSerial);
    BAD_CONTACT(a.combat.attempt);BAD_CONTACT(a.combat.receipt);BAD_CONTACT(a.turretMount.currentTop);
    BAD_CONTACT(a.critical.command_count);BAD_CONTACT(a.scriptedAux.link);BAD_CONTACT(a.scriptedAux.record);
    BAD_CONTACT(a.scriptedAux.prefix);BAD_CONTACT(a.mapPath.push.selection);BAD_CONTACT(a.mapPath.push.tree);
    BAD_CONTACT(a.mapPath.push.registration);BAD_CONTACT(a.mapPath.releasedFrame);BAD_CONTACT(a.mapPath.releasedTree);
    BAD_CONTACT(a.mapPath.releasedSelection);BAD_CONTACT(a.pathGraphReceipt);BAD_CONTACT(a.mapPath.source);
    BAD_CONTACT(s->enemy.generation);BAD_CONTACT(cod1FaceFrames->frame);BAD_CONTACT(cod1FaceFrames->tick);
    BAD_CONTACT(cod1NormalRecords[0]);BAD_CONTACT(cod1MapTrees.projection[0].queued.selection);
#undef BAD_CONTACT
   }
   a.mapPath.contact.serial=0;assert(!ActorMapResumingContact(l,&a));
   a=saved;*cod1FaceFrames=savedFrame;
  }
  cod1FaceFrames->identity=identity;
#undef BAD_RESUME
 }
 *s=saved;
 m->resumed4=1;
 assert(ActorControllerUnrouted(&a));
 C1PFSetShort(path,0x386,2);assert(!ActorControllerUnrouted(&a));
}
static void scripted_goal(const cod1ActorLease_t *l,const cod1ActorRecord_t*owner){
 cod1ActorRecord_t a=*owner,before;
 C1ControllerOperation op={0};
 cod1ActorScriptedController_t*m=&a.scriptedController;
 C1NormalRecord*r=&op.recordBefore;
 cod1ActorActualState_t actual={{4},0,1400};
 cod1ActorCriticalState_t queue={0};
 cod1ActorStateCallbacks_t callbacks={&op,ActorControllerStateCallback};
 op.map.bank.epoch=op.epoch=l->entity.epoch;op.map.bank.program=701;op.lease=*l;
 op.before=&before;op.stage=&a;op.kind=C1CTRL_SELECT;op.busy=1;op.now=4900;
 op.q.step.frame_generation=71;op.treeOwnerIdentity=310;op.resourceRevision=43;
 a.scriptedAux.admitted=1;a.scriptedAux.actorSerial=l->serial;
 a.scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
 a.critical.top=1;a.critical.stack[1]=9;a.critical.command_count=1;
 a.critical.commands[0].operation=2;a.critical.commands[0].state=9;
 before=a;
 assert(!ActorControllerFreshDomain(&a)&&ActorControllerRecordDomain(&op,&a));
 assert(!memcmp(&before,&a,sizeof(a)));
#define REFUSE(field) do{ ++field;assert(!ActorControllerRecordDomain(&op,&a));--field; }while(0)
 REFUSE(op.kind);REFUSE(op.epoch);REFUSE(op.lease.serial);REFUSE(op.q.step.locomotion_source);
 REFUSE(op.map.queued.selection);REFUSE(op.replacing9);REFUSE(op.lease.entity.generation);
 REFUSE(a.goal.node.index);REFUSE(a.goal.changed);REFUSE(a.goalGraphReceipt);REFUSE(a.owner.slot);
 REFUSE(a.goal.assignment);REFUSE(a.initialGoalAssignment);REFUSE(a.pathGraphReceipt);REFUSE(a.pathPlanning);
 REFUSE(a.mapPath.goal);REFUSE(a.mapPath.contact.serial);REFUSE(a.combat.active);REFUSE(a.motion.busy);
 REFUSE(a.critical.command_count);REFUSE(a.critical.commands[0].operation);REFUSE(a.critical.commands[0].state);
 REFUSE(a.critical.stack[1]);REFUSE(a.turretMount.currentTop);REFUSE(a.scriptedAux.link);
 REFUSE(a.scriptedAux.admitted);REFUSE(a.scriptedAux.prefix);REFUSE(a.scriptedAux.record);
 REFUSE(m->actorSerial);REFUSE(m->currentSource);REFUSE(m->selectionSerial);REFUSE(m->force250);
 REFUSE(cod1ActorGoalBusy);REFUSE(cod1NormalRecords[0]);REFUSE(cod1Sentients->rawGoal.position[2]);
 REFUSE(publication.receipt);REFUSE(publication.yaw);
 queue.commands[0].operation=2;queue.commands[0].state=9;queue.command_count=1;
 assert(Cod1ActorStateConsume(&actual,&queue,op.now,&callbacks));
 assert(actual.top==1&&actual.stack[0]==4&&actual.stack[1]==9&&m->force250&&!queue.command_count);
 a.turretMount.currentTop=1;a.turretMount.currentStack[1]=9;a.critical.command_count=0;
 m->force250=0;m->currentSource=4;m->selectionSerial=1;m->lastSelectionFrame=71;
 assert(ActorMapScriptedStartDomain(l,&a,NULL)&&!memcmp(&owner->goal,&a.goal,sizeof(a.goal)));
 a.scriptedAux.prefix=FRESH_PREFIX_UNUSED;a.scriptedAux.record=1;
 op.kind=C1CTRL_UPDATE;op.recordPointerBefore=r;cod1NormalRecords[0]=1;
 r->present=1;r->revision=2;r->mapSlot=46;r->mapRegistration=5;r->mapSelection=1;
 r->mapIdentity=op.treeOwnerIdentity;r->lease=*l;r->resources=op.resourceRevision;
 r->runtime=m->runtime;r->catalog=m->catalog;r->created=op.now;r->updated=-1;r->value.clip=873;
 before=a;
 assert(ActorControllerRecordDomain(&op,&a));
 {
  const cod1ActorRecord_t saved=a;
  /* During the clip a vector can replace its node, retaining the
   * animation record. It cannot inherit the old graph revision. */
  a.goal.assigned=0;memset(&a.goal.node,0,sizeof(a.goal.node));a.goal.changed=1;
  a.positionAssignment=++a.goal.assignment;a.initialGoalAssignment=0;
  assert(!ActorControllerRecordDomain(&op,&a));
  before=a;
  assert(!ActorControllerFreshDomain(&a)&&ActorControllerRecordDomain(&op,&a));
  REFUSE(a.positionAssignment);REFUSE(before.positionAssignment);REFUSE(a.goalGraphReceipt);
  REFUSE(cod1Sentients->rawGoal.position[1]);REFUSE(r->mapIdentity);REFUSE(r->mapSelection);
  /* A follow order lands in the last frame of the scripted clip.
   * The public position query cannot reacquire the in-use graph. */
  {
   cod1SentientRecord_t*s=cod1Sentients,old=*s;
   const uint64_t graph=a.goalGraphReceipt;
   s->rawGoal.entityGoal=(GscEntityRef){64,0,4};s->rawGoal.node004c=3;s->chainGraph=graph;
   r->value.firstUpdate=1;r->updated=op.now;
   assert(graph&&ActorControllerRecordDomain(&op,&a));
   cod1GraphBusy=1;
   assert(!ActorControllerRecordDomain(&op,&a)&&ActorMapRecordGoal(&op,&a,graph));
   assert(!ActorMapRecordGoal(&op,&a,graph+1));
#define REFUSE_PIN(field) do{++(field);assert(!ActorMapRecordGoal(&op,&a,graph));--(field);}while(0)
   REFUSE_PIN(s->rawGoal.entityGoal.generation);REFUSE_PIN(s->chainGraph);REFUSE_PIN(s->rawGoal.node004c);
   REFUSE_PIN(before.goalGraphReceipt);REFUSE_PIN(s->rawGoal.position[0]);REFUSE_PIN(a.goal.assignment);
   REFUSE_PIN(r->updated);REFUSE_PIN(r->mapIdentity);REFUSE_PIN(r->mapSelection);REFUSE_PIN(r->lease.serial);
#undef REFUSE_PIN
   cod1GraphBusy=0;
   assert(ActorControllerRecordDomain(&op,&a));
   *s=old;r->value.firstUpdate=0;r->updated=-1;
  }
  a=before=saved;
 }
 REFUSE(r->mapSelection);REFUSE(r->mapIdentity);REFUSE(r->created);
 REFUSE(r->updated);REFUSE(r->lease.serial);REFUSE(r->resources);REFUSE(r->value.firstUpdate);
 op.kind=C1CTRL_SELECT;assert(!ActorControllerRecordDomain(&op,&a));op.kind=C1CTRL_UPDATE;
 r->value.firstUpdate=1;r->updated=op.now;
 assert(ActorControllerRecordDomain(&op,&a));
 cod1GraphBusy=1;
 assert(!ActorControllerRecordDomain(&op,&a)&&ActorMapRecordGoal(&op,&a,a.goalGraphReceipt));
 cod1GraphBusy=0;
 REFUSE(r->updated);REFUSE(m->lastSelectionFrame);
 op.q.step.frame_generation++;op.now+=50;op.kind=C1CTRL_SELECT;
 assert(ActorControllerRecordDomain(&op,&a));
 r->endFrame=op.q.step.frame_generation;r->endOrdinal=r->value.clip;r->value.clip=0;
 op.q.step.frame_generation++;op.now+=50;op.kind=C1CTRL_UPDATE;
 a.scriptedAux.record=FRESH_AUX_EMPTY;op.recordPointerBefore=NULL;cod1NormalRecords[0]=0;
 assert(ActorControllerRecordDomain(&op,&a));REFUSE(r->endFrame);REFUSE(r->value.clip);
 queue.commands[0].operation=3;queue.commands[0].state=4;queue.command_count=1;
 assert(Cod1ActorStateConsume(&actual,&queue,op.now,&callbacks));
 assert(!actual.top&&actual.stack[0]==4&&!queue.command_count);
 assert(ActorMapStoredGoal(l,&a)&&!memcmp(&owner->goal,&a.goal,sizeof(a.goal)));
 assert(a.initialGoalAssignment==owner->initialGoalAssignment&&a.goalGraphReceipt==owner->goalGraphReceipt);
#undef REFUSE
}
static void first_visit(void){
 int n,source,refused=0,accepted=0,tracked=0;
 for(n=0;n<128;n++){
  cod1ActorLease_t l={{64,18,4},0,0,20+n,COD1_ACTOR_LEASE_ACTOR};
  cod1ActorRecord_t original={0},a={0},before;
  cod1ActorScriptedController_t*m=&original.scriptedController;
  cod1SentientRecord_t*s=cod1Sentients;
  C1ControllerOperation o={0};
  memset(s,0,sizeof(*s));s->defaults.cell0020=90;s->defaults.goalradius=12;
  s->rawGoal.position[0]=(float)(-1300+n);s->rawGoal.position[1]=8175;s->rawGoal.position[2]=172.125f;
  original.serial=l.serial;
  original.alive=original.dynamicTargetApplied=original.positionPostinit=original.targetAttempted=1;
  original.spawnCompletion.operation=3;original.spawnCompletion.program=701;
  original.spawnCompletion.serial=m->actorSerial=l.serial;
  original.spawnCompletion.runtime=m->runtime=4;original.spawnCompletion.catalog=m->catalog=7;
  m->initialized=m->entered=1;m->initTask=101+n;
  o.map.bank.epoch=l.entity.epoch;o.map.bank.program=701;
  o.lease=l;o.kind=C1CTRL_SELECT;o.q.step.frame_generation=300+n;o.before=&before;
#define REJECT(change) do { a=original;change;before=a; \
 assert(!ActorMapFirstGoal(&l,&a)&&!memcmp(&a,&before,sizeof(a)));refused++; }while(0)
  REJECT(a.spawnCompletion.serial++);REJECT(a.spawnCompletion.program++);
  REJECT(a.spawnCompletion.runtime++);REJECT(a.spawnCompletion.catalog++);
  REJECT(a.spawnCompletion.operation=0);REJECT(a.placedTargetApplied=1);
  REJECT(a.dynamicTargetApplied=0);REJECT(a.scriptedController.selectionSerial=1);
  REJECT(a.scriptedController.lastSelectionFrame=2);REJECT(a.scriptedController.currentSource=4);
  REJECT(a.scriptedController.invalid=1);REJECT(a.scriptedController.initTask=0);
  REJECT(a.scriptedController.actorSerial++);REJECT(a.mapPath.releasedFrame=21);
  REJECT(a.scriptedAux.prefix++);REJECT(a.scriptedAux.record++);REJECT(a.scriptedAux.link++);
  REJECT(a.turretMount.mounted=1);REJECT(a.critical.command_count=1);REJECT(a.mapPath.contact.serial=3);
  REJECT(a.motion.active=1);REJECT(a.pathPlanning=1);REJECT(a.combat.active=1);
  REJECT(cod1MapTrees.projection[0].queued.selection=1);cod1MapTrees.projection[0].queued.selection=0;
  REJECT(cod1NormalRecords[0]=1);cod1NormalRecords[0]=0;
  REJECT(cod1ActorGoalBusy=1);cod1ActorGoalBusy=0;
  REJECT(s->rawGoal.node0040=2);s->rawGoal.node0040=0;
  REJECT(factory=0);factory=1;
  REJECT(bound=0);bound=1;
  REJECT(unrouted=0);unrouted=1;
  REJECT(ordinary=0);ordinary=1;
  REJECT(cod1NodePublication++);cod1NodePublication--;
#undef REJECT
  {
   const C1MCPrepared row={l};
   cod1ActorRecord_t *p=cod1Actors;
   *p=original;p->alive=0;p->turretMount.currentStack[0]=4;p->critical.stack[0]=6;
   p->scriptedAux.actorSerial=l.serial;p->scriptedAux.revision=1;
   assert(ActorMapInitDeath(&l,p)&&ActorMapDeathReady(&row,4)&&!ActorMapDeathReady(&row,0));
   ++p->scriptedController.selectionSerial;assert(!ActorMapDeathReady(&row,4));--p->scriptedController.selectionSerial;
   ++p->mapPath.releasedFrame;assert(!ActorMapDeathReady(&row,4));--p->mapPath.releasedFrame;
   ++p->spawnCompletion.serial;assert(!ActorMapDeathReady(&row,4));--p->spawnCompletion.serial;
   ++p->mapPath.directInit;assert(!ActorMapDeathReady(&row,4));--p->mapPath.directInit;
   ++p->goal.assignment;assert(!ActorMapDeathReady(&row,4));--p->goal.assignment;
   assert(ActorMapDeathReady(&row,4)&&!ActorMapFirstVisit(&l,p));
   s->rawGoal.entityGoal=(GscEntityRef){64,0,4};s->rawGoal.node004c=3;
   s->chainGraph=G_Cod1PositionGoalGraph(l.entity.epoch);
   assert(ActorMapInitDeath(&l,p)&&ActorMapDeathReady(&row,4));
   ++s->chainGraph;assert(!ActorMapDeathReady(&row,4));--s->chainGraph;
   ++s->rawGoal.entityGoal.generation;assert(!ActorMapDeathReady(&row,4));
   s->rawGoal.entityGoal=(GscEntityRef){0};s->rawGoal.node004c=0;s->chainGraph=0;
  }
  {
   C1MapGoalOwner first={0},current={0};
   Notify notify={183,0,0};
   C1GARecord *record=cod1GenericActors;
   *record=(C1GARecord){&notify,l,m->runtime,m->catalog,123,record,record};
   *cod1Actors=original;
   cod1FaceFrames[0]=(C1FaceFrame){183,0,0,1200};
   cod1ActorXAnim[0].tree.revision=25;
   assert(ActorMapInitialGoalOwner(&l,&first)==3);
   assert(first.controller.initTask==m->initTask&&first.slot==25&&first.revision==123&&first.tree==183);
   cod1ActorGoalBusy=1;
   assert(ActorMapInitialGoalOwner(&l,&current)==3&&!memcmp(&current,&first,sizeof(first)));
   record->revision++;assert(ActorMapInitialGoalOwner(&l,&current)==3&&memcmp(&current,&first,sizeof(first)));record->revision--;
#define FAIL(field) do{ ++field;assert(ActorMapInitialGoalOwner(&l,&current)==-1);--field; }while(0)
   FAIL(record->lease.serial);FAIL(record->catalog);FAIL(record->runtime);
   FAIL(cod1GenericMapOwner.epoch);FAIL(notify.serial);FAIL(notify.nameCount);
   FAIL(cod1ActorGoalCancelled);FAIL(cod1FaceFrames[0].count);
   FAIL(cod1FaceFrames[0].nextNote);FAIL(cod1FaceFrames[0].tick);
   FAIL(cod1Actors->goalGraphReceipt);FAIL(cod1Actors->goal.assigned);
   FAIL(cod1Actors->scriptedController.selectionSerial);FAIL(cod1Actors->mapPath.frame);
   FAIL(cod1Actors->spawnCompletion.serial);
   {
    cod1ActorRecord_t *p=cod1Actors;
    p->turretMount.currentStack[0]=p->critical.stack[0]=4;
    p->critical.top=1;p->critical.stack[1]=9;p->critical.command_count=1;
    p->critical.commands[0].operation=2;p->critical.commands[0].state=9;
    p->scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;p->scriptedAux.actorSerial=l.serial;p->scriptedAux.admitted=1;
    assert(ActorMapInitialGoalOwner(&l,&current)==3&&current.record!=first.record);
    assert(!ActorMapFirstVisit(&l,p));
    FAIL(p->critical.commands[0].operation);FAIL(p->critical.commands[0].state);
    FAIL(p->critical.stack[1]);FAIL(p->scriptedAux.admitted);FAIL(p->scriptedAux.actorSerial);
    FAIL(p->mapPath.frame);FAIL(p->motion.busy);FAIL(p->spawnCompletion.serial);
     p->scriptedAux.link=FRESH_LINK_ATTACHED;
     assert(ActorMapInitialGoalOwner(&l,&current)==-1);
     currentLink=1;
     assert(ActorMapInitialGoalOwner(&l,&current)==3&&current.record!=first.record);
     FAIL(p->scriptedAux.link);FAIL(p->scriptedAux.record);FAIL(p->scriptedAux.actorSerial);
     FAIL(p->critical.command_count);FAIL(p->critical.commands[0].state);FAIL(p->mapPath.frame);
     currentLink=0;
     assert(ActorMapInitialGoalOwner(&l,&current)==-1);
    *p=original;
   }
   {
    cod1ActorRecord_t *p=cod1Actors;
    memset(&p->spawnCompletion,0,sizeof(p->spawnCompletion));
    p->owner=l.entity;p->dynamicTargetApplied=0;p->placedTargetApplied=1;
    p->turretMount.currentStack[0]=p->critical.stack[0]=4;
    assert(ActorMapInitialGoalOwner(&l,&current)==3);
    assert(!ActorMapFirstVisit(&l,p)&&!ActorMapFirstDispatch(&l,p));
    /* PostInit has published a Sentient follow order, no script goal.
     * The same ally may have a formation point or a direct order. */
    for(int direct=0;direct<2;direct++){
     const cod1ActorRecord_t saved=*p;
     const cod1SentientRecord_t seen=*s;
     C1ControllerOperation move=o;
     Notify tracks={81+n,0,0};
     C1GARecord registered={&tracks};registered.nodes=registered.names=&tracks;
     move.treeOwnerIdentity=tracks.ownerIdentity;
     cod1ActorGoalBusy=0;factory=0;
     s->defaults.team=followLeader.defaults.team=2;
     s->rawGoal.entityGoal=(GscEntityRef){64,0,4};s->rawGoal.node004c=direct?0:3;
     s->followPending=s->followDirect=direct;
     s->chainGraph=G_Cod1PositionGoalGraph(l.entity.epoch);
     assert(ActorMapFirstDispatch(&l,p)==3);
#define BAD_FOLLOW(field) do{ ++field;assert(!ActorMapFirstVisit(&l,p));--field; }while(0)
     BAD_FOLLOW(s->defaults.team);BAD_FOLLOW(followLeader.defaults.team);BAD_FOLLOW(s->chainGraph);
     BAD_FOLLOW(s->rawGoal.entityGoal.generation);BAD_FOLLOW(s->rawGoal.entityGoal.slot);
     BAD_FOLLOW(s->rawGoal.entityGoal.epoch);BAD_FOLLOW(s->rawGoal.node004c);
     BAD_FOLLOW(s->rawGoal.node0040);BAD_FOLLOW(s->claimGraph);BAD_FOLLOW(p->positionAssignment);
     BAD_FOLLOW(p->goalGraphReceipt);BAD_FOLLOW(p->goal.changed);BAD_FOLLOW(p->goal.assignment);
     BAD_FOLLOW(p->stationaryGoal);BAD_FOLLOW(p->scriptedController.selectionSerial);
     s->defaults.team=1;assert(!ActorMapFirstDispatch(&l,p));s->defaults.team=2;
     valid=0;assert(!ActorMapFirstDispatch(&l,p));valid=1;
     assert(ActorMapFirstGoal(&l,p)&&p->goal.assignment==1&&p->goalGraphReceipt==s->chainGraph);
     assert(!p->goal.assigned&&!p->initialGoalAssignment&&!p->positionAssignment);
     assert(ActorMapFirstVisit(&l,p)&&ActorMapStoredGoal(&l,p));
     BAD_FOLLOW(p->goal.position[1]);BAD_FOLLOW(p->goalGraphReceipt);BAD_FOLLOW(p->goal.assignment);
     BAD_FOLLOW(s->rawGoal.entityGoal.generation);BAD_FOLLOW(s->chainGraph);
#undef BAD_FOLLOW
     p->mapPath.goal=p->goal.assignment;p->mapPath.frame=move.q.step.frame_generation;
     p->mapPath.source=move.q.step.locomotion_source=2;p->mapPath.category=1;
     p->pathGraphReceipt=p->goalGraphReceipt;p->defaults.pathWords[0x380/4]=1;
     before=*p;
     assert(ActorMapOrdinaryRegistration(&move,p,&registered));
     s->rawGoal.entityGoal.generation++;
     assert(!ActorMapOrdinaryRegistration(&move,p,&registered));
     *p=saved;*s=seen;factory=1;cod1ActorGoalBusy=1;
    }
    {
     C1MapGoalOwner speaking,second;
     notify.serial=record->face=19;notify.nameCount=1;
     assert(ActorMapInitialGoalOwner(&l,&speaking)==3&&speaking.registration==19);
     assert(ActorMapInitialGoalOwner(&l,&second)==3&&!memcmp(&speaking,&second,sizeof(second)));
     FAIL(notify.serial);FAIL(notify.nameCount);FAIL(record->face);
     FAIL(cod1FaceFrames[0].count);FAIL(cod1FaceFrames[0].nextNote);
     notify.serial=record->face=20;
     assert(ActorMapInitialGoalOwner(&l,&second)==3&&memcmp(&speaking,&second,sizeof(second)));
     notify.serial=record->face=0;notify.nameCount=0;
    }
    FAIL(p->owner.generation);FAIL(p->serial);FAIL(p->dynamicTargetApplied);
    FAIL(p->mapPath.directInit);FAIL(p->mapPath.releasedSerial);FAIL(p->mapPath.goal);
    FAIL(p->pathPlanning);FAIL(p->mapPath.contact.serial);FAIL(p->motion.busy);
    FAIL(p->critical.command_count);FAIL(p->turretMount.currentStack[0]);FAIL(p->critical.stack[0]);
    FAIL(p->scriptedAux.record);FAIL(p->scriptedAux.prefix);FAIL(p->scriptedController.currentSource);
    FAIL(p->spawnCompletion.operation);FAIL(p->scriptedController.force250);FAIL(cod1NormalRecords[0]);
    /* An explicit node replaces the stationary command, even when a
     * previous setgoalpos consumed an older node assignment. */
    p->stationaryGoal=p->spatial.linked=g_entities[l.entity.slot].r.linked=1;
    p->stationaryGoalTick=level.time;
    memcpy(p->nativeData.entity.origin,s->rawGoal.position,12);
    assert(ActorMapInitialGoalOwner(&l,&current)==3);
    p->goal.assignment=7;
    assert(ActorMapInitialGoalOwner(&l,&current)==3);
    FAIL(p->stationaryGoal);FAIL(p->stationaryGoalTick);FAIL(p->nativeData.entity.origin[1]);
    FAIL(p->initialGoalAssignment);FAIL(p->goalGraphReceipt);FAIL(p->goal.assigned);
    g_entities[l.entity.slot].r.linked=0;assert(ActorMapInitialGoalOwner(&l,&current)==-1);
    p->stationaryGoal=p->stationaryGoalTick=p->spatial.linked=0;
    p->goal.assignment=0;
    FAIL(cod1MapTrees.projection[0].queued.selection);FAIL(p->pathGraphReceipt);
    placementOwner=0;assert(ActorMapInitialGoalOwner(&l,&current)==-1);placementOwner=1;
    p->goal.assigned=1;p->goal.assignment=p->initialGoalAssignment=2;
    p->goal.node=(GscNodeRef){91,2,1};p->goalGraphReceipt=publication.receipt;
    memcpy(p->goal.position,publication.position,12);
    memcpy(s->rawGoal.position,publication.position,12);
    for(int type=0;type<=18;type++){
     cod1Nodes[2].type=type;
     assert(ActorMapInitialGoalOwner(&l,&current)==(type>=1&&type<=17?3:-1));
     assert((G_Cod1NodePathGoalSource(&p->goal.node).status==1)==(type==1));
    }
    cod1Nodes[2].type=5;
    FAIL(p->goal.node.generation);FAIL(p->initialGoalAssignment);FAIL(p->goalGraphReceipt);
    FAIL(s->rawGoal.position[1]);FAIL(s->defaults.cell0020);
    FAIL(publication.position[2]);FAIL(publication.yaw);FAIL(publication.receipt);
    p->placedTargetApplied=0;assert(!ActorMapStoredGoal(&l,p));p->placedTargetApplied=1;
    placementOwner=0;assert(!ActorMapStoredGoal(&l,p));placementOwner=1;
    assert(ActorMapStoredGoal(&l,p)&&!s->rawGoal.node0040&&!s->claimGraph);
    cod1ActorGoalBusy=0;
    /* Same postinit owner, two legitimate choices. A queued PUSH wins
     * scheduling. With no queue, use a real path and keep the same node. */
    {
     const cod1ActorRecord_t saved=*p;
     C1ControllerOperation move=o;
     Notify tracks={81+n,0,0};
     C1GARecord registered={&tracks};registered.nodes=registered.names=&tracks;
     move.treeOwnerIdentity=tracks.ownerIdentity;
     factory=0;
     for(int type=1;type<=17;type++){
      cod1Nodes[2].type=type;
      assert(ActorMapFirstDispatch(&l,p)==3&&ActorMapFirstGoal(&l,p)&&!memcmp(p,&saved,sizeof(saved)));
     }
     cod1Nodes[2].type=5;
#define BAD_FIRST(field) do{ ++field;assert(ActorMapFirstDispatch(&l,p)<0);--field; }while(0)
     BAD_FIRST(p->spawnCompletion.program);BAD_FIRST(p->spawnCompletion.serial);
     BAD_FIRST(p->spawnCompletion.runtime);BAD_FIRST(p->spawnCompletion.catalog);
     BAD_FIRST(p->initialGoalAssignment);BAD_FIRST(p->goal.assignment);BAD_FIRST(p->owner.generation);
     BAD_FIRST(p->stationaryGoal);BAD_FIRST(p->pathPlanning);BAD_FIRST(p->scriptedAux.record);
     BAD_FIRST(p->scriptedAux.prefix);BAD_FIRST(p->critical.command_count);
     BAD_FIRST(p->scriptedController.currentSource);BAD_FIRST(p->mapPath.frame);
     BAD_FIRST(p->dynamicTargetApplied);BAD_FIRST(p->mapPath.directInit);
     BAD_FIRST(p->mapPath.releasedSerial);BAD_FIRST(p->mapPath.releasedTree);
#undef BAD_FIRST
     /* A script may supply a vector after INIT. It cannot inherit a node. */
     p->goal.assigned=0;memset(&p->goal.node,0,sizeof(p->goal.node));
     p->positionAssignment=p->goal.assignment;
     assert(ActorMapFirstDispatch(&l,p)==3&&ActorMapFirstGoal(&l,p)&&ActorMapStoredGoal(&l,p));
     p->positionAssignment++;assert(!ActorMapStoredGoal(&l,p)&&ActorMapFirstDispatch(&l,p)<0);
     *p=saved;p->positionAssignment=p->goal.assignment;
     assert(!ActorMapStoredGoal(&l,p));*p=saved;
     placementOwner=0;assert(ActorMapFirstDispatch(&l,p)<0);placementOwner=1;
     p->mapPath.goal=p->goal.assignment;p->mapPath.frame=move.q.step.frame_generation;
     p->mapPath.source=move.q.step.locomotion_source=2;p->mapPath.category=1;
     p->pathGraphReceipt=p->goalGraphReceipt;p->defaults.pathWords[0x380/4]=1;
     before=*p;
     assert(ActorMapOrdinaryRegistration(&move,p,&registered));
     p->mapPath.directTree=tracks.ownerIdentity;p->mapPath.directInit=p->scriptedController.initTask;
     p->scriptedController.selectionSerial=1;p->scriptedController.lastSelectionFrame=p->mapPath.frame;
     p->scriptedController.currentSource=p->mapPath.source;
     p->mapPath.frame=++move.q.step.frame_generation;
     before=*p;
     assert(!ActorMapFirstDispatch(&l,p)&&ActorMapOrdinaryRegistration(&move,p,&registered));
     placementOwner=0;assert(!ActorMapOrdinaryRegistration(&move,p,&registered));placementOwner=1;
     move.map.bank.program++;assert(!ActorMapOrdinaryRegistration(&move,p,&registered));move.map.bank.program--;
     p->mapPath.directInit++;assert(!ActorMapOrdinaryRegistration(&move,p,&registered));
     *p=saved;factory=1;
    }
    moving_push(&l,p,GSC_MAP_PAIN,0,4,0);
    moving_push(&l,p,GSC_MAP_PAIN,0,2,0);
    moving_push(&l,p,GSC_MAP_PAIN,1,2,0);
    {
     cod1ActorRecord_t rebound=*p;
     rebound.initialGoalAssignment=0;rebound.goal.changed=1;
     rebound.mapPath.replacement=rebound.goal.assignment;
     moving_push(&l,&rebound,1,0,4,1);
    }
    for(int source=1;source<=3;source++)for(int direct=0;direct<=1;direct++)
    {
     moving_push(&l,p,source,direct,4,0);
     moving_push(&l,p,source,direct,4,1);
     moving_push(&l,p,source,direct,2,0);
     if(!direct&&(source==1||source==3))moving_push(&l,p,source,direct,1,0);
    }
    {
     cod1ActorRecord_t seeking=*p;
     seeking.positionAssignment=seeking.initialGoalAssignment=0;
     seeking.goal.assignment=1;seeking.goal.assigned=seeking.goal.changed=0;
     memset(&seeking.goal.node,0,sizeof(seeking.goal.node));
     moving_push(&l,&seeking,GSC_MAP_REACQUIRE,1,2,0);
     moving_push(&l,p,GSC_MAP_REACQUIRE,0,2,0);
     moving_push(&l,&seeking,GSC_MAP_COMBAT,1,2,0);
     moving_push(&l,&seeking,GSC_MAP_COMBAT,0,2,1);
     moving_push(&l,p,GSC_MAP_COMBAT,1,2,0);
     moving_push(&l,p,GSC_MAP_COMBAT,0,2,0);
    }
    scripted_goal(&l,p);
    *p=original;cod1Nodes[2].type=1;
    s->rawGoal.position[0]=(float)(-1300+n);s->rawGoal.position[1]=8175;s->rawGoal.position[2]=172.125f;
   }
#undef FAIL
   cod1ActorGoalBusy=0;
   assert(!memcmp(cod1Actors,&original,sizeof(original)));
  }
  {
   int key=GSC_MAP_TURRET_FIRST+n%(GSC_MAP_TURRET_LIMIT-GSC_MAP_TURRET_FIRST);
   a=original;
   assert(ActorMapFirstGoal(&l,&a));a.owner=l.entity;
   a.mapPath.goal=a.goal.assignment;a.mapPath.frame=o.q.step.frame_generation;
   a.mapPath.category=7;a.mapPath.source=o.q.step.locomotion_source=a.mapTurret.source=key;
   a.turretMount.initialized=a.turretMount.mounted=physical=1;
   a.turretMount.serial=l.serial;a.turretMount.currentStack[0]=a.critical.stack[0]=3;
   a.mapTurret.program=701;a.mapTurret.gun=(GscEntityRef){64,34,8};
   a.turretMount.occupiedGun=a.turretMount.requestedGun=a.mapTurret.gun;
   before=a;
   assert(ActorMapRouteDomain(&o,&a));
#define MISS(field) a=before;++a.field;assert(!ActorMapRouteDomain(&o,&a))
   MISS(mapTurret.program);MISS(mapTurret.gun.generation);MISS(mapTurret.gun.epoch);MISS(mapTurret.source);
   MISS(turretMount.occupiedGun.slot);MISS(turretMount.requestedGun.generation);MISS(turretMount.pendingStand);
   MISS(turretMount.serial);MISS(turretMount.currentTop);MISS(turretMount.currentStack[0]);MISS(critical.top);
   MISS(critical.stack[0]);MISS(critical.command_count);MISS(mapPath.kind);MISS(mapPath.category);MISS(pathGraphReceipt);
#undef MISS
   a=before;physical=0;assert(!ActorMapRouteDomain(&o,&a));
   physical=1;
   a.scriptedController.selectionSerial=1;a.scriptedController.currentSource=key;
   a.scriptedController.lastSelectionFrame=a.mapPath.frame-1;
   before=a;
   assert(ActorMapRouteDomain(&o,&a));
   a.critical.top=a.critical.command_count=1;a.critical.stack[1]=7;
   a.critical.commands[0].operation=2;a.critical.commands[0].state=7;
   assert(ActorMapTurretStack(&a)&&!ActorMapRouteDomain(&o,&a));
   a=before;
   a.turretMount.mounted=0;
   assert(!ActorMapTurretStack(&a));
   memset(&a.turretMount.occupiedGun,0,sizeof(GscEntityRef));
   memset(&a.turretMount.requestedGun,0,sizeof(GscEntityRef));
   assert(ActorMapTurretStack(&a)&&!ActorMapRouteDomain(&o,&a));
   physical=0;
  }
  for(source=-1;source<=GSC_MAP_PAIN+1;source++){
   int admit=(source>=1&&source<=3)||(source>=GSC_MAP_COMBAT&&source<=GSC_MAP_COVER_LAST);
   assert(locomotion_first_source(source,1,1,0)==(admit||source==GSC_MAP_DEATH));
   assert(!locomotion_first_source(source,1,0,0)&&!locomotion_first_source(source,1,1,1));
   assert(locomotion_first_source(source,0,0,0)==(source==1||source==2));
   if(!admit)continue;
   a=original;
   assert(ActorMapFirstGoal(&l,&a)&&ActorMapStoredGoal(&l,&a)&&!a.goal.assigned&&
          a.goal.assignment==1&&a.goalGraphReceipt==5&&!memcmp(a.goal.position,s->rawGoal.position,12));
   a.mapPath.goal=a.goal.assignment;a.mapPath.frame=o.q.step.frame_generation;
   a.mapPath.source=o.q.step.locomotion_source=source;a.mapPath.category=source==1?7:1;
   if(source==2||source==3){
    a.pathGraphReceipt=a.goalGraphReceipt;
    a.defaults.pathWords[0x380/4]=1;
   }else if(source>=GSC_MAP_COMBAT){
    a.combat.active=1;a.combat.receipt=a.goalGraphReceipt;
   }
   before=a;
   assert(ActorMapRouteDomain(&o,&a));accepted++;
   {
    Notify notify={81+n,0,0};
    C1GARecord r={&notify};r.nodes=r.names=&notify;
    o.treeOwnerIdentity=notify.ownerIdentity;
    cod1ActorRecord_t saved=a;
    assert(ActorMapOrdinaryRegistration(&o,&a,&r));
    notify.serial++;assert(!ActorMapOrdinaryRegistration(&o,&a,&r));notify.serial--;
    notify.nameCount++;assert(!ActorMapOrdinaryRegistration(&o,&a,&r));notify.nameCount--;
    notify.ownerIdentity++;assert(!ActorMapOrdinaryRegistration(&o,&a,&r));notify.ownerIdentity--;
    notify.serial=r.face=3;notify.nameCount=1;
    assert(ActorMapOrdinaryRegistration(&o,&a,&r));
    r.face++;assert(!ActorMapOrdinaryRegistration(&o,&a,&r));r.face--;
    notify.nameCount++;assert(!ActorMapOrdinaryRegistration(&o,&a,&r));notify.nameCount--;
    notify.serial=r.face=0;notify.nameCount=0;
    a.mapPath.directTree=81+n;assert(!ActorMapOrdinaryRegistration(&o,&a,&r));
    a.mapPath.directInit=a.scriptedController.initTask;
    a.scriptedController.selectionSerial=1;a.scriptedController.lastSelectionFrame=a.mapPath.frame;
    a.scriptedController.currentSource=source;
    before=a;assert(!ActorMapOrdinaryRegistration(&o,&a,&r));
    a.mapPath.frame=++o.q.step.frame_generation;
    before=a;
    assert(ActorMapOrdinaryRegistration(&o,&a,&r));
    notify.serial=5;notify.nameCount=2;
    assert(ActorMapOrdinaryRegistration(&o,&a,&r));tracked++;
#define STALE(field) do{ ++field;assert(!ActorMapOrdinaryRegistration(&o,&a,&r));--field; }while(0)
    STALE(a.mapPath.directTree);STALE(a.mapPath.directInit);
    STALE(before.mapPath.directTree);STALE(before.mapPath.directInit);
    STALE(a.scriptedController.initTask);STALE(a.scriptedController.selectionSerial);
    STALE(a.spawnCompletion.serial);STALE(a.spawnCompletion.program);
    STALE(a.spawnCompletion.runtime);STALE(a.spawnCompletion.catalog);
    STALE(a.mapPath.releasedSerial);STALE(a.mapPath.releasedSlot);
    STALE(a.mapPath.releasedTree);STALE(a.mapPath.releasedLeaf);
    STALE(a.mapPath.releasedFrame);STALE(a.mapPath.releasedSelection);
    STALE(o.treeOwnerIdentity);STALE(notify.ownerIdentity);
#undef STALE
    /* An existing scripted route keeps its actual registration floor. */
    a.mapPath.directTree=a.mapPath.directInit=0;
    assert(!ActorMapOrdinaryRegistration(&o,&a,&r));
    a.mapPath.releasedTree=notify.ownerIdentity;a.mapPath.releasedSerial=notify.serial;
    before=a;assert(ActorMapOrdinaryRegistration(&o,&a,&r));
    notify.serial--;assert(!ActorMapOrdinaryRegistration(&o,&a,&r));
    o.q.step.frame_generation--;a=before=saved;
   }
   before.scriptedController.initTask++;assert(!ActorMapRouteDomain(&o,&a));before=a;
   a.scriptedController.currentSource=source;assert(!ActorMapRouteDomain(&o,&a));
   a.scriptedController.selectionSerial=1;assert(!ActorMapRouteDomain(&o,&a));
   a=before;a.mapPath.frame--;assert(!ActorMapRouteDomain(&o,&a));
   a=before;a.goalGraphReceipt++;assert(!ActorMapRouteDomain(&o,&a));
  }
  /* An already assigned node belongs to the script. Neither entry nor
   * a failed lookup may replace it with a synthetic position or revision. */
  a=original;a.goal.assigned=1;a.goal.changed=n&1;a.goal.assignment=1+(n&1);
  a.goal.node=(GscNodeRef){91,2,1};a.goalGraphReceipt=5;cod1Nodes[2].type=1;
  a.goal.position[0]=1;a.goal.position[1]=2;a.goal.position[2]=3;
  memcpy(s->rawGoal.position,a.goal.position,12);before=a;nodeReads=0;
  assert(ActorMapFirstGoal(&l,&a)&&nodeReads==1&&!memcmp(&before,&a,sizeof(a)));
   if(a.goal.changed)for(int gait=2;gait<=3;gait++)for(int visit=0;visit<=1;visit++){
    C1ControllerOperation step=o;
    cod1ActorRecord_t held=a,captured;
    step.before=&captured;
    held.mapPath.source=held.scriptedController.currentSource=step.q.step.locomotion_source=gait;
    held.scriptedController.selectionSerial=3;
    held.mapPath.frame=step.q.step.frame_generation;
    held.scriptedController.lastSelectionFrame=held.mapPath.frame-1;
    held.mapPath.goal=held.goal.assignment-1;
    held.mapPath.category=7;
    held.defaults.allocation.cell025c=visit?7:1;
    held.defaults.allocation.cell0120=4;
    held.turretMount.currentStack[0]=held.critical.stack[0]=4;
    held.turretMount.currentTop=held.critical.top=1;
    held.turretMount.currentStack[1]=held.critical.stack[1]=COD1_CRITICAL_STATE;
    captured=held;
    assert(!ActorMapSelectedPath(&held)&&ActorMapHeldTravelGoal(&held)&&ActorMapControllerPath(&held));
    assert(ActorMapRouteDomain(&step,&held));
#define HELD_LOST(change) do{change;assert(!ActorMapRouteDomain(&step,&held));held=captured;}while(0)
    HELD_LOST(++held.goal.node.generation);HELD_LOST(++held.goalGraphReceipt);
    HELD_LOST(held.mapPath.goal=0);HELD_LOST(--held.scriptedController.lastSelectionFrame);
    HELD_LOST(++held.mapPath.frame);HELD_LOST(++held.serial);HELD_LOST(++held.mapPath.kind);
    HELD_LOST(held.turretMount.currentTop=0);HELD_LOST(held.critical.stack[1]=7);
    HELD_LOST(held.defaults.pathWords[0x380/4]=1);HELD_LOST(held.pathGraphReceipt=5);
    HELD_LOST(held.defaults.allocation.cell025c=4);
#undef HELD_LOST
    ++captured.goal.assignment;assert(!ActorMapRouteDomain(&step,&held));--captured.goal.assignment;
    assert(ActorMapRouteDomain(&step,&held)&&!memcmp(&held,&captured,sizeof(held)));
   }
  {
   int type;
   for(type=2;type<=17;type++){
    cod1Nodes[2].type=type;
    assert(ActorMapFirstGoal(&l,&a));
    assert(!s->rawGoal.node0040&&!s->claimGraph);
    a.initialGoalAssignment=a.goal.assignment;
    assert(ActorMapFirstGoal(&l,&a));
    a.initialGoalAssignment++;
    assert(!ActorMapFirstGoal(&l,&a));
    a.initialGoalAssignment=0;
   }
   cod1Nodes[2].type=5;a.initialGoalAssignment=a.goal.assignment;
   a.spawnCompletion.serial++;assert(!ActorMapStoredGoal(&l,&a));a.spawnCompletion.serial--;
   a.dynamicTargetApplied=0;assert(!ActorMapStoredGoal(&l,&a));a.dynamicTargetApplied=1;
   publication.status=-1;assert(!ActorMapStoredGoal(&l,&a));publication.status=1;
   publication.receipt=0;assert(!ActorMapStoredGoal(&l,&a));publication.receipt=5;
   a.goal.node.generation++;assert(!ActorMapStoredGoal(&l,&a));a.goal.node.generation--;
   publication.yaw=270;assert(!ActorMapStoredGoal(&l,&a));s->defaults.cell0020=270;
   assert(ActorMapFirstGoal(&l,&a));
   publication.yaw=s->defaults.cell0020=90;cod1Nodes[2].type=1;a.initialGoalAssignment=0;
   assert(!memcmp(&before,&a,sizeof(a)));
  }
  s->defaults.cell0020=89;
  assert(!ActorMapFirstGoal(&l,&a)&&!memcmp(&before,&a,sizeof(a)));
  s->defaults.cell0020=90;a.goalGraphReceipt++;before=a;
  assert(!ActorMapFirstGoal(&l,&a)&&!memcmp(&before,&a,sizeof(a)));
  a.goalGraphReceipt--;before=a;s->rawGoal.position[1]+=1;
  assert(!ActorMapFirstGoal(&l,&a)&&!memcmp(&before,&a,sizeof(a)));
 }
 assert(tracked==accepted);
 puts("PASS 256 first and repeated held SELECT owners with an outgoing assignment");
 assert(pushNodeCount==512&&handoffs>0);
 assert(painReplacements[4]==128&&painReplacements[2]==256);
 assert(stopReplacements==384);
 assert(linkedAimStarts==128&&linkedStopStarts==256&&linkedSearchStarts==768);
 assert(detachedPassengers==896);
 puts("PASS 896 spawned passengers with a retained peer through unlink, selection, update and release");
 puts("PASS 128 linked gunners, 768 pathless searches and 256 stopped passengers with a peer at PUSH, ENTER, registration, UPDATE and release");
 puts("PASS 128 goal and 256 combat injury replacements preserving the base action and ownership");
 puts("PASS 512 moving and arrived combat routes reassigned between a scripted PUSH and ENTER 9");
 printf("PASS direct tree binds, revisits and scripted comparisons across %d selections\n",tracked);
 printf("PASS 768 goal and 768 combat PUSH transitions, 512 gait and %u STOP arrival replacements, area carry, record retargeting and POP to the same base\n",stopReplacements);
 printf("PASS 2176 placed node dispatches, 128 first and retained run selections, stale identities\n");
 printf("PASS 128 placed cover targets through scripted PUSH, first update, rebase and POP\n");
 printf("PASS 128 placed and 128 spawned INIT owners, all 17 node classes, narrow path-node requests and invalid classes\n");
 printf("PASS 128 mounted owners and detached tails, 128 script node goals, %d first route selections across sources, %d discarded stale or busy owners\n",accepted,refused);
}
int main(void){
 first_visit();
 int i,checks=0;
 for(i=0;i<128;i++){
  const uint64_t frame=300+i;
  cod1ActorLease_t lease={{64,18,4},0,0,20+i,COD1_ACTOR_LEASE_ACTOR};
  GscActorControllerPrefixRun run={47+i};
  cod1ActorRecord_t a={0};
  cod1SentientRecord_t *s=cod1Sentients;
  cod1ActorScriptedController_t *m=&a.scriptedController;
  s->rawGoal.position[0]=(float)(-995+i);s->rawGoal.position[1]=4950;s->rawGoal.position[2]=-23.875;
  s->defaults.goalradius=512;s->defaults.cell0020=0;
  a.positionPostinit=a.targetAttempted=a.alive=1;
  a.placedTargetApplied=i%2;a.dynamicTargetApplied=1-i%2;
  m->entered=m->resumed4=1;m->currentSource=4;
  m->actorSerial=lease.serial;m->lastSelectionFrame=frame-1;m->selectionSerial=run.selection_serial;
  a.mapPath.releasedFrame=frame;a.mapPath.releasedSelection=run.selection_serial;
  a.mapPath.releasedLeaf=915;a.mapPath.releasedSerial=170;
  a.mapPath.releasedSlot=115;a.mapPath.releasedTree=cod1FaceFrames[0].identity=46;
#define BAD(field,value) do{unsigned char stash[sizeof(field)];cod1ActorRecord_t before;\
 memcpy(stash,&(field),sizeof(field));field=value;memcpy(&before,&a,sizeof(a));\
 assert(!ActorMapBindPosition(&lease,&a,&run,frame));assert(!memcmp(&before,&a,sizeof(a)));\
 memcpy(&(field),stash,sizeof(field));checks++;}while(0)
  BAD(valid,0);BAD(bound,0);BAD(unrouted,0);BAD(ordinary,0);BAD(a.alive,0);
  BAD(m->resumed4,0);BAD(m->force250,1);BAD(m->currentSource,2);BAD(m->actorSerial,21+i);
  BAD(m->lastSelectionFrame,frame);BAD(run.selection_serial,1);
  BAD(cod1NormalRecords[0],1);BAD(cod1MapTrees.projection[0].queued.selection,1);
  BAD(a.mapPath.releasedFrame,frame-1);BAD(a.mapPath.releasedSelection,2);
  BAD(a.mapPath.releasedLeaf,0);BAD(a.mapPath.releasedSerial,0);
  BAD(a.mapPath.releasedSlot,0);BAD(a.mapPath.releasedTree,45);
  BAD(a.mapPath.frame,1);BAD(a.mapPath.goal,1);BAD(a.pathGraphReceipt,1);BAD(a.pathPlanning,1);
  BAD(a.combat.active,1);BAD(a.goal.assignment,1);BAD(a.goal.assigned,1);BAD(a.goal.changed,1);
  BAD(a.goal.node.index,4);BAD(a.goal.node.epoch,12);BAD(a.goal.node.generation,2);
  BAD(a.targetAttempted,0);BAD(a.positionPostinit,0);BAD(a.stationaryGoal,1);
  BAD(a.placedTargetApplied,a.dynamicTargetApplied);BAD(cod1ActorGoalBusy,1);
  BAD(s->rawGoal.entityGoal.slot,31);BAD(s->rawGoal.entityGoal.epoch,64);
  BAD(s->rawGoal.node004c,1);BAD(s->rawGoal.position[2],NAN);BAD(s->defaults.goalradius,-1);
  BAD(s->defaults.cell0020,NAN);BAD(lease.entity.epoch,63);BAD(cod1NodePublication,4);
  BAD(cod1GraphPublished,0);BAD(cod1GraphBusy,1);BAD(cod1GraphCancelled,1);
  BAD(cod1GraphWorld,1);BAD(cod1ChainRetiring,1);BAD(cod1GraphTopologyRevision,0);
  BAD(cod1GraphStaged,NULL);BAD(graph.records,0);BAD(prepared.count,9);
  BAD(prepared.registryEpoch,7);BAD(available,0);BAD(placed,-1);
  {
   cod1ActorRecord_t f=a;
   s->rawGoal.entityGoal=(GscEntityRef){64,0,4};s->rawGoal.node004c=3;s->chainGraph=5;
   BAD(s->rawGoal.entityGoal.generation,3);BAD(s->chainGraph,6);BAD(s->rawGoal.node004c,2);
   assert(ActorMapBindPosition(&lease,&f,&run,frame)&&ActorMapStoredGoal(&lease,&f));
   s->chainGraph=6;assert(!ActorMapStoredGoal(&lease,&f));
   s->chainGraph=5;s->rawGoal.entityGoal.generation=7;assert(!ActorMapStoredGoal(&lease,&f));
   s->rawGoal.entityGoal=(GscEntityRef){0};s->rawGoal.node004c=0;s->chainGraph=0;
  }
  {
   cod1ActorRecord_t d=a;uint64_t receipt=0;
   d.alive=d.scriptedController.resumed4=0;
   d.turretMount.currentStack[0]=4;d.mapPath.releasedFrame=frame-1-(i%47);
   d.scriptedController.lastSelectionFrame=d.mapPath.releasedFrame;
   d.scriptedController.initTask=d.scriptedController.initialized=1;
   d.scriptedAux.actorSerial=lease.serial;d.scriptedAux.revision=2;
   assert(ActorMapScriptedDeathPose(&lease,&d));
   assert(!ActorMapScriptedDeathReady(&lease,&d,d.mapPath.releasedFrame));
   assert(ActorMapScriptedDeathReady(&lease,&d,frame));
   assert(ActorMapDeathPosition(&lease,&d,&receipt)&&receipt==5);
#define DEAD(field,value) do{unsigned char stash[sizeof(field)];memcpy(stash,&(field),sizeof(field));field=value;\
 assert(!ActorMapScriptedDeathPose(&lease,&d)&&!ActorMapScriptedDeathReady(&lease,&d,frame));memcpy(&(field),stash,sizeof(field));++checks;}while(0)
   DEAD(d.alive,1);DEAD(d.turretMount.currentStack[0],2);DEAD(d.scriptedController.resumed4,1);
   DEAD(d.scriptedController.lastSelectionFrame,frame);DEAD(d.scriptedController.force250,1);
   DEAD(d.scriptedController.currentSource,3);DEAD(d.scriptedController.actorSerial,9);
   DEAD(d.mapPath.releasedFrame,frame);DEAD(d.mapPath.releasedFrame,frame-48);DEAD(d.mapPath.releasedFrame,0);
   DEAD(d.mapPath.releasedSerial,0);DEAD(d.mapPath.releasedTree,32);
   DEAD(d.mapPath.releasedSlot,0);DEAD(d.mapPath.releasedSelection,3);
   DEAD(d.mapPath.releasedLeaf,0);DEAD(d.scriptedAux.actorSerial,0);
   DEAD(d.scriptedAux.record,1);DEAD(d.scriptedAux.link,1);DEAD(d.scriptedAux.prefix,1);
   DEAD(cod1NormalRecords[0],1);DEAD(cod1MapTrees.projection[0].queued.selection,1);
   DEAD(valid,0);DEAD(bound,0);DEAD(s->rawGoal.node0040,2);DEAD(s->claimGraph,6);
   DEAD(cod1NodePublication,4);DEAD(cod1ActorGoalBusy,1);DEAD(d.motion.active,1);
   DEAD(d.goal.assignment,1);DEAD(d.goalGraphReceipt,1);DEAD(d.mapPath.source,3);
   DEAD(d.combat.active,1);DEAD(d.turretMount.mounted,1);DEAD(s->rawGoal.position[1],NAN);
#undef DEAD
  }
  nodeReads=0;assert(ActorMapBindPosition(&lease,&a,&run,frame));
  assert(!a.goal.assigned&&!a.goal.node.epoch&&a.goal.assignment==1&&a.goalGraphReceipt==5);
  assert(ActorMapStoredGoal(&lease,&a)&&!nodeReads);
  {
   cod1ActorRecord_t b=a,before;
   b.turretMount.currentStack[0]=b.critical.stack[0]=4;before=b;
   assert(ActorMapRestOwner(&lease,&b,&run,frame,NULL)&&!memcmp(&b,&before,sizeof(b)));
   {
    GscActorControllerPrefixRun r=run;
    C1MapPathOperation c={0};
    r.entity=lease.entity;r.actor_serial=lease.serial;r.main_receipt=400;r.task_serial=449;
    r.frontier=GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD;
    c.completion=r;c.returned=&r;c.frame.request.generation=frame;
    assert(ActorMapCombatReturnSame(&c,&lease,&b,0));
    assert(!ActorMapCombatReturnSame(&c,&lease,&b,5));
    ++c.completion.main_receipt;assert(!ActorMapCombatReturnSame(&c,&lease,&b,0));c.completion=r;
    ++b.mapPath.releasedFrame;assert(!ActorMapCombatReturnSame(&c,&lease,&b,0));b=before;
    ++b.mapPath.releasedTree;assert(!ActorMapCombatReturnSame(&c,&lease,&b,0));b=before;
    ++b.mapPath.releasedSelection;assert(!ActorMapCombatReturnSame(&c,&lease,&b,0));b=before;
    b.turretMount.currentTop=1;assert(!ActorMapCombatReturnSame(&c,&lease,&b,0));b=before;
    b.mapPath.frame=frame;assert(!ActorMapCombatReturnSame(&c,&lease,&b,0));b=before;
    assert(ActorMapCombatReturnSame(&c,&lease,&b,0)&&!memcmp(&b,&before,sizeof(b)));
   }
   ++b.goal.position[0];assert(!ActorMapRestOwner(&lease,&b,&run,frame,NULL));
  }
  /* Refreshing a direct leader keeps its assignment even when the new
   * route query succeeds with no points. Only this query owns the STOP. */
  {
   const int oldTime=level.time;
   cod1SentientRecord_t saved=*s;
   cod1ActorRecord_t b=a,before;
   C1MapPathOperation c={0};
   unsigned char*p=(unsigned char*)c.actor.defaults.pathWords;
   const float*origin=g_entities[lease.entity.slot].r.currentOrigin;
   level.time=134850;
   s->rawGoal.entityGoal=(GscEntityRef){64,0,4};s->followDirect=s->followPending=1;
   s->followSerial=11;s->followTime=level.time;s->chainGraph=5;s->defaults.cell0020=-1.0f;
   b.serial=lease.serial;b.scriptedController.resumed4=0;
   b.scriptedController.currentSource=b.mapPath.source=(i&1)?2:3;
   b.mapPath.category=b.defaults.allocation.cell025c=1;b.defaults.allocation.cell0120=2;
   b.scriptedController.timer28=500;b.positionAssignment=b.mapPath.goal=b.goal.assignment=8;
   b.turretMount.currentStack[0]=b.critical.stack[0]=4;b.mapPath.frame=frame-1;
   b.defaults.lifeWords[(0x35c-0x26c)/4]=2047;b.scriptedAux.link=FRESH_LINK_UNATTACHED;
   b.mapPath.timeout=level.time-1;
   c.frame.request.now=level.time;c.frame.request.generation=frame;
   c.actor=b;c.actor.pathPlanning=1;c.actor.pathGraphReceipt=b.goalGraphReceipt;c.sentient=*s;
   C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x386,0);
   C1PFSetFloat(p,28,2);C1PFSetFloat(p,28+16,1);C1PFSetFloat(p,28+20,6);
   C1PFSetFloat(p,0x3c4,1);C1PFSetFloat(p,0x3b0,3);
   assert(C1PFData(p,origin));
   assert(C1PFRetire((unsigned char*)b.defaults.pathWords,p,origin));
   C1PFSetWord((unsigned char*)b.defaults.pathWords,0x380,0);
   before=b;
   assert(ActorMapRouteGoal(&lease,&b)&&!ActorMapRestOwner(&lease,&b,NULL,frame,NULL));
   assert(ActorMapRestOwner(&lease,&b,NULL,frame,&c)&&!memcmp(&b,&before,sizeof(b)));
#define LOST_FOLLOW(field,value) do{unsigned char stash[sizeof(field)];memcpy(stash,&(field),sizeof(field));field=value;\
 assert(!ActorMapRestOwner(&lease,&b,NULL,frame,&c));memcpy(&(field),stash,sizeof(field));++checks;}while(0)
   LOST_FOLLOW(c.frame.request.generation,frame-1);LOST_FOLLOW(c.frame.request.now,level.time-1);
   LOST_FOLLOW(c.actor.pathPlanning,0);LOST_FOLLOW(c.actor.pathGraphReceipt,6);
   LOST_FOLLOW(c.actor.goal.assignment,7);LOST_FOLLOW(c.actor.mapPath.frame,frame);
   LOST_FOLLOW(c.actor.scriptedController.selectionSerial,0);LOST_FOLLOW(c.actor.defaults.pathWords[0x380/4],0);
   LOST_FOLLOW(c.actor.defaults.pathWords[0],42);LOST_FOLLOW(b.defaults.pathWords[4],1);
   LOST_FOLLOW(s->followTime,level.time-1);LOST_FOLLOW(s->followDirect,0);LOST_FOLLOW(s->followPending,0);
   LOST_FOLLOW(s->chainGraph,6);LOST_FOLLOW(s->rawGoal.entityGoal.generation,3);LOST_FOLLOW(s->followSerial,12);
   LOST_FOLLOW(c.sentient.rawGoal.entityGoal.slot,3);LOST_FOLLOW(c.sentient.followSerial,9);
   LOST_FOLLOW(b.turretMount.claimedNode40,1);LOST_FOLLOW(b.motion.busy,1);LOST_FOLLOW(b.serial,0);
   LOST_FOLLOW(b.defaults.allocation.cell025c,7);LOST_FOLLOW(b.defaults.allocation.cell0120,4);
   LOST_FOLLOW(b.positionAssignment,7);LOST_FOLLOW(s->rawGoal.node0040,9);
   LOST_FOLLOW(b.mapPath.contact.serial,1);LOST_FOLLOW(b.mapPath.timeout,level.time+1);
#undef LOST_FOLLOW
   assert(!memcmp(&b,&before,sizeof(b))&&ActorMapRestOwner(&lease,&b,NULL,frame,&c));
   *s=saved;level.time=oldTime;
  }
  {
   cod1ActorRecord_t b=a;
   b.positionAssignment=b.goal.assignment=27;b.goal.changed=1;
   assert(ActorMapStoredGoal(&lease,&b)&&!ActorControllerFreshDomain(&b));
   b.goal.assignment++;assert(!ActorMapStoredGoal(&lease,&b));b.goal.assignment--;
   b.initialGoalAssignment=26;assert(!ActorMapStoredGoal(&lease,&b));b.initialGoalAssignment=0;
   b.goal.node.index=3;assert(!ActorMapStoredGoal(&lease,&b));b.goal.node.index=0;
   b.positionAssignment=0;assert(!ActorMapStoredGoal(&lease,&b));b.positionAssignment=27;
   b.mapPath.goal=23;b.mapPath.frame=20;b.alive=1;
   assert(ActorMapGoalReplaced(&b));b.pathGraphReceipt=5;assert(!ActorMapGoalReplaced(&b));
   b.pathGraphReceipt=0;b.positionAssignment++;assert(!ActorMapGoalReplaced(&b));
  }
  /* An interest trace already owns the graph. The public reader stays
   * closed while the callback validates the exact same actor position. */
  cod1GraphBusy=1;
  assert(!ActorMapStoredGoal(&lease,&a)&&ActorMapPositionOnGraph(&lease,&a,5));
  assert(!ActorMapPositionOnGraph(&lease,&a,0)&&!ActorMapPositionOnGraph(&lease,&a,6));
  a.goal.assignment++;assert(!ActorMapPositionOnGraph(&lease,&a,5));a.goal.assignment--;
  s->rawGoal.position[0]+=1;assert(!ActorMapPositionOnGraph(&lease,&a,5));s->rawGoal.position[0]-=1;
  {
   TestFrame f={0};C1MapMovement move={&f,5,5};C1MapReplan c={0};
   f.clock.owner.lease=lease;cod1Actors[0]=a;
   c.move=&move;c.nearest.slot=lease.entity.slot;
   assert(!ActorMapReplanCurrent(&c)&&ActorMapReplanPinned(&c));
   move.pathGraph=7;assert(!ActorMapReplanPinned(&c));move.pathGraph=5;
   move.graph=move.pathGraph=0;assert(!ActorMapReplanPinned(&c));
   move.graph=move.pathGraph=6;assert(!ActorMapReplanPinned(&c));
   move.graph=move.pathGraph=5;c.team=1;assert(!ActorMapReplanPinned(&c));c.team=0;
   c.planes[1]=7;assert(!ActorMapReplanPinned(&c));c.planes[1]=0;
   ++c.nearest.slot;assert(!ActorMapReplanPinned(&c));--c.nearest.slot;
   parented=1;assert(!ActorMapReplanPinned(&c));parented=0;
   s->rawGoal.position[1]+=1;assert(!ActorMapReplanPinned(&c));s->rawGoal.position[1]-=1;
   cod1GraphBusy=0;assert(ActorMapReplanCurrent(&c));
   cod1NodePublication=6;assert(!ActorMapReplanCurrent(&c));cod1NodePublication=5;
  }
  cod1GraphBusy=0;
  assert(ActorMapStoredGoal(&lease,&a));
  assert(!ActorMapBindPosition(&lease,&a,&run,frame));
  s->rawGoal.position[0]+=1;assert(!ActorMapStoredGoal(&lease,&a));
  s->rawGoal.position[0]-=1;cod1NodePublication=7;assert(!ActorMapStoredGoal(&lease,&a));
  cod1NodePublication=5;assert(ActorMapStoredGoal(&lease,&a)&&!nodeReads);
  a.goal.assigned=1;a.goal.assignment++;a.goal.node.epoch=91;a.goal.node.index=2;
  a.goal.node.generation=1;s->defaults.cell0020=90;
  a.goal.position[0]=1;a.goal.position[1]=2;a.goal.position[2]=3;
  memcpy(s->rawGoal.position,a.goal.position,12);
  a.goal.node=(GscNodeRef){91,2,1};cod1Nodes[2].type=1;
  assert(ActorMapStoredGoal(&lease,&a)&&nodeReads==1);
  {
   const C1MCPrepared row={lease};
   cod1ActorRecord_t*d=cod1Actors;
   *d=a;d->alive=d->scriptedController.resumed4=0;
   d->serial=d->scriptedAux.actorSerial=lease.serial;d->scriptedAux.revision=2;
   d->turretMount.currentStack[0]=4;d->mapPath.releasedFrame=frame-1;
   d->scriptedController.initTask=d->scriptedController.initialized=1;
   assert(ActorMapDeathReady(&row,frame));
   ++d->goal.node.generation;assert(!ActorMapDeathReady(&row,frame));--d->goal.node.generation;
   ++d->mapPath.releasedTree;assert(!ActorMapDeathReady(&row,frame));--d->mapPath.releasedTree;
   /* A rocket interrupts PUSH 9 over active combat. Subsequent rays need
    * the released pose immediately, but the next MAIN still waits. */
   for(int base=1;base<=2;base++){
    d->turretMount.currentStack[0]=base;
    assert(!ActorMapScriptedDeathPose(&lease,d));
    d->combat.active=1;d->combat.receipt=d->goalGraphReceipt;
    d->combat.enemy.epoch=lease.entity.epoch;
    assert(ActorMapScriptedDeathPose(&lease,d));
    assert(!ActorMapDeathReady(&row,d->mapPath.releasedFrame)&&ActorMapDeathReady(&row,frame));
    ++d->combat.receipt;assert(!ActorMapScriptedDeathPose(&lease,d));--d->combat.receipt;
    ++d->mapPath.releasedTree;assert(!ActorMapDeathReady(&row,frame));--d->mapPath.releasedTree;
    ++d->mapPath.releasedSelection;assert(!ActorMapDeathReady(&row,frame));--d->mapPath.releasedSelection;
    d->turretMount.currentStack[0]=4;assert(!ActorMapScriptedDeathPose(&lease,d));
    d->combat.active=0;d->combat.receipt=0;d->combat.enemy.epoch=0;
   }
   d->mapPath.frame=frame-1;d->mapPath.goal=d->goal.assignment;
   d->mapPath.source=d->scriptedController.currentSource=2;
   d->mapPath.category=1;d->pathGraphReceipt=d->goalGraphReceipt;
   C1PFSetWord((unsigned char*)d->defaults.pathWords,0x380,0x00040002);
   assert(ActorMapDeathReady(&row,frame));
   ++d->pathGraphReceipt;assert(!ActorMapDeathReady(&row,frame));--d->pathGraphReceipt;
   ++d->goal.node.generation;assert(!ActorMapDeathReady(&row,frame));--d->goal.node.generation;
   ++d->mapPath.goal;assert(!ActorMapDeathReady(&row,frame));--d->mapPath.goal;
   ++d->mapPath.frame;assert(!ActorMapDeathReady(&row,frame));--d->mapPath.frame;
   ++d->goal.position[0];assert(!ActorMapDeathReady(&row,frame));--d->goal.position[0];
   assert(ActorMapDeathReady(&row,frame));
   {
    C1MapGoalOwner follow,check;
    C1FaceFrame saved=*cod1FaceFrames;
    Notify notify={47,12},*previous=cod1GenericActors->notify;
    uint64_t epoch=cod1GenericMapOwner.epoch;
    cod1GenericMapOwner.epoch=lease.entity.epoch;
    cod1GenericActors->notify=&notify;
    *cod1FaceFrames=(C1FaceFrame){47,0,0,level.previousTime,frame-1,1,0};
    d->turretMount.currentStack[0]=1;d->critical.stack[0]=6;
    d->critical.command_count=1;d->critical.commands[0].operation=1;d->critical.commands[0].state=6;
    d->pathGraphReceipt=0;C1PFSetWord((unsigned char*)d->defaults.pathWords,0x380,0);
    assert(ActorMapFollowCapture(&lease,&follow)==-1);
    pendingCombat=1;
    assert(ActorMapFollowCapture(&lease,&follow)==2);
    cod1ActorGoalBusy=1;
    assert(ActorMapFollowCapture(&lease,&check)==2&&!memcmp(&follow,&check,sizeof(check)));
#define BAD_FOLLOW(x) do{++(x);assert(ActorMapFollowCapture(&lease,&check)==-1);--(x);}while(0)
    BAD_FOLLOW(cod1ActorGoalCancelled);BAD_FOLLOW(cod1NormalRecords[0]);
    BAD_FOLLOW(cod1FaceFrames->frame);BAD_FOLLOW(cod1FaceFrames->open);BAD_FOLLOW(cod1FaceFrames->tick);
    BAD_FOLLOW(cod1FaceFrames->count);BAD_FOLLOW(cod1FaceFrames->nextNote);
    BAD_FOLLOW(cod1GenericMapOwner.epoch);BAD_FOLLOW(cod1MapTrees.projection[0].queued.selection);
    BAD_FOLLOW(d->goal.node.generation);BAD_FOLLOW(d->pathGraphReceipt);BAD_FOLLOW(d->scriptedAux.link);
    BAD_FOLLOW(d->scriptedAux.record);BAD_FOLLOW(d->scriptedController.actorSerial);
    BAD_FOLLOW(d->scriptedController.resumed4);BAD_FOLLOW(d->scriptedController.force250);
    BAD_FOLLOW(d->stationaryGoal);BAD_FOLLOW(d->turretMount.mounted);
#undef BAD_FOLLOW
    cod1FaceFrames->frame=frame;cod1FaceFrames->tick=level.time;
    assert(ActorMapFollowCapture(&lease,&check)==2);
    d->turretMount.currentStack[0]=6;assert(ActorMapFollowCapture(&lease,&check)==-1);
    d->critical.command_count=0;assert(!ActorMapFollowCapture(&lease,&check));
    cod1ActorGoalBusy=pendingCombat=0;*cod1FaceFrames=saved;cod1GenericActors->notify=previous;
    cod1GenericMapOwner.epoch=epoch;
   }
  }
  {
   cod1ActorRecord_t b=a,before;
   b.turretMount.currentStack[0]=b.critical.stack[0]=4;
   b.serial=lease.serial;
   before=b;
   assert(ActorMapRestOwner(&lease,&b,&run,frame,NULL)&&!memcmp(&b,&before,sizeof(b)));
   assert(!ActorMapRestOwner(&lease,&b,NULL,frame,NULL));
#define STOP_LOST(field) do{ ++field;before=b;assert(!ActorMapRestOwner(&lease,&b,&run,frame,NULL));\
 assert(!memcmp(&b,&before,sizeof(b)));--field;checks++; }while(0)
   STOP_LOST(b.mapPath.releasedSelection);STOP_LOST(b.mapPath.releasedFrame);
   STOP_LOST(b.mapPath.releasedTree);STOP_LOST(b.critical.command_count);
   STOP_LOST(b.mapPath.frame);STOP_LOST(b.mapPath.source);STOP_LOST(b.mapPath.goal);
   STOP_LOST(b.motion.active);STOP_LOST(b.goal.node.generation);STOP_LOST(b.goalGraphReceipt);
   STOP_LOST(b.pathGraphReceipt);STOP_LOST(b.combat.active);STOP_LOST(b.turretMount.currentStack[0]);
   STOP_LOST(b.critical.stack[0]);STOP_LOST(b.defaults.pathWords[0x380/4]);
   STOP_LOST(cod1NormalRecords[0]);STOP_LOST(cod1ActorGoalBusy);STOP_LOST(run.selection_serial);
#undef STOP_LOST
   b.scriptedController.resumed4=0;b.mapPath.frame=b.scriptedController.lastSelectionFrame;
   for(int from=1;from<=3;from++){
    b.scriptedController.currentSource=b.mapPath.source=from;
    b.mapPath.category=from==1?7:1;b.mapPath.goal=b.goal.assignment-1;b.goal.changed=1;
    before=b;
    assert(ActorMapRestOwner(&lease,&b,NULL,frame,NULL)&&!memcmp(&b,&before,sizeof(b)));
    assert(!ActorMapRestOwner(&lease,&b,&run,frame,NULL));
    b.goal.changed=0;assert(ActorMapRestOwner(&lease,&b,NULL,frame,NULL)==(from==1));
    ++b.goal.node.generation;assert(!ActorMapRestOwner(&lease,&b,NULL,frame,NULL));--b.goal.node.generation;
    b.mapPath.goal=b.goal.assignment;assert(ActorMapRestOwner(&lease,&b,NULL,frame,NULL)==(from==1));
    if(from==2||from==3){
     cod1ActorRecord_t q=b,bad;
     q.defaults.allocation.cell025c=1;q.defaults.allocation.cell0120=4;
     q.defaults.lifeWords[(0x35c-0x26c)/4]=37;
     q.contacts.hit.ref.epoch=8;q.contacts.hit.ref.slot=37;q.contacts.hit.ref.generation=4;
     before=q;
     assert(ActorMapWallRetired(&q)&&!ActorMapSelectedPath(&q)&&!ActorMapControllerPath(&q));
     assert(ActorMapRestOwner(&lease,&q,NULL,frame,NULL)&&!memcmp(&q,&before,sizeof(q)));
     assert(!ActorMapRestOwner(&lease,&q,NULL,q.mapPath.frame,NULL));
#define WALL_LOST(change) do{ bad=q;change;before=bad;assert(!ActorMapWallRetired(&bad)); \
 assert(!ActorMapRestOwner(&lease,&bad,NULL,frame,NULL)&&!memcmp(&bad,&before,sizeof(bad)));checks++; }while(0)
     WALL_LOST(++bad.contacts.hit.ref.generation);WALL_LOST(++bad.contacts.hit.actorSerial);
     WALL_LOST(bad.defaults.lifeWords[(0x35c-0x26c)/4]=0);
     WALL_LOST(bad.defaults.lifeWords[(0x35c-0x26c)/4]=2047);
     WALL_LOST(++bad.pathGraphReceipt);WALL_LOST(bad.goalGraphReceipt=0);
     WALL_LOST(++bad.defaults.cell0774);WALL_LOST(++bad.mapPath.contact.serial);
     WALL_LOST(++bad.mapPath.singleWait);WALL_LOST(bad.mapPath.timeout=level.time+1);
     WALL_LOST(bad.mapPath.timeout=-1);
     WALL_LOST(++bad.defaults.pathWords[0x380/4]);WALL_LOST(bad.defaults.pathWords[0x380/4]=65536);
     WALL_LOST(++bad.combat.active);WALL_LOST(++bad.critical.command_count);
     WALL_LOST(++bad.mapPath.frame);WALL_LOST(++bad.mapPath.goal);
     WALL_LOST(++bad.scriptedController.actorSerial);WALL_LOST(++bad.scriptedController.nativeClass268);
     WALL_LOST(++bad.mapPath.category);WALL_LOST(++bad.defaults.allocation.cell025c);
     WALL_LOST(++bad.defaults.allocation.cell0120);
#undef WALL_LOST
     {
      cod1ActorRecord_t fight=q;
      fight.combat.active=1;fight.combat.receipt=fight.goalGraphReceipt;
      fight.turretMount.currentStack[0]=fight.critical.stack[0]=2;
      fight.scriptedController.timer28=215;fight.mapPath.timeout=level.time-1;
      before=fight;
      assert(ActorMapWallRetired(&fight)&&!ActorMapControllerPath(&fight));
      assert(!ActorMapCombatMoving(&fight)&&!ActorMapSelectedPath(&fight));
      assert(!ActorMapRestOwner(&lease,&fight,NULL,frame,NULL)&&!memcmp(&fight,&before,sizeof(fight)));
#define LOST_APPROACH(change) do{ bad=fight;change;before=bad;assert(!ActorMapWallRetired(&bad)); \
 assert(!memcmp(&bad,&before,sizeof(bad)));checks++; }while(0)
      LOST_APPROACH(bad.scriptedController.timer28=211);LOST_APPROACH(bad.scriptedController.timer28=214);
      LOST_APPROACH(++bad.combat.receipt);LOST_APPROACH(++bad.combat.coverRoot);
      LOST_APPROACH(++bad.turretMount.claimedNode40);LOST_APPROACH(bad.defaults.allocation.cell0120=2);
      LOST_APPROACH(bad.critical.stack[0]=4);LOST_APPROACH(bad.turretMount.currentStack[0]=4);
      LOST_APPROACH(++bad.contacts.hit.ref.generation);LOST_APPROACH(++bad.mapPath.goal);
      /* With no observation point claimed, the wall replanner can retire
       * 211 against world geometry after the run has already started. */
      fight.scriptedController.timer28=211;
      fight.defaults.lifeWords[(0x35c-0x26c)/4]=2046;
      fight.contacts.hit=(C1ContactOwner){0};before=fight;
      assert(ActorMapWallRetired(&fight)&&!ActorMapControllerPath(&fight));
      assert(!ActorMapCombatMoving(&fight)&&!ActorMapSelectedPath(&fight));
      assert(!ActorMapRestOwner(&lease,&fight,NULL,frame,NULL)&&!memcmp(&fight,&before,sizeof(fight)));
      LOST_APPROACH(++bad.contacts.hit.actorSerial);LOST_APPROACH(++bad.contacts.hit.ref.generation);
      LOST_APPROACH(bad.defaults.lifeWords[(0x35c-0x26c)/4]=2047);
      LOST_APPROACH(++bad.turretMount.claimedNode40);LOST_APPROACH(++bad.combat.coverRoot);
      LOST_APPROACH(++bad.combat.receipt);LOST_APPROACH(++bad.mapPath.goal);
      LOST_APPROACH(++bad.mapPath.frame);LOST_APPROACH(++bad.pathGraphReceipt);
      LOST_APPROACH(++bad.defaults.pathWords[0x380/4]);LOST_APPROACH(++bad.critical.command_count);
      LOST_APPROACH(bad.defaults.allocation.cell0120=3);LOST_APPROACH(++bad.mapPath.singleWait);
      LOST_APPROACH(bad.scriptedController.timer28=210);
#undef LOST_APPROACH
     }
     ++q.goal.node.generation;assert(!ActorMapRestOwner(&lease,&q,NULL,frame,NULL));--q.goal.node.generation;
     q.defaults.lifeWords[(0x35c-0x26c)/4]=2046;q.contacts.hit=(C1ContactOwner){0};
     assert(ActorMapRestOwner(&lease,&q,NULL,frame,NULL));
    }
    ++b.mapPath.goal;assert(!ActorMapRestOwner(&lease,&b,NULL,frame,NULL));
   }
  }
  s->defaults.cell0020=0;assert(!ActorMapStoredGoal(&lease,&a));
 }
 printf("PASS queued pre-SELECT movement commands, 128 wall retries, 128 normal and 128 scripted death positions, 256 assigned death entries, 256 resumed and 384 reassigned stops and %d refused stale inputs\n",checks);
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
        start = re.search(r"^(?:static )?(?:int|void|uint64_t|cod1NodeGoalSource_t) " + name + r"\([^;]*\)\s*\{", text, re.M).start()
        return text[start:text.index("\n}", start) + 2]

    route = (ROOT / "src/game/gsc_host/g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    graph = (ROOT / "tools/source-revisions/campaign/src/game/g_cod1_node_registry.inc").read_text(encoding="utf-8")
    selection = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    ready = (ROOT / "src/game/gsc_host/g_cod1_actor_map_ready.inc").read_text(encoding="utf-8")
    actual = [function(graph, "G_Cod1PositionGoalGraph"), function(selection, "ActorMapUnroutedDeath"),
              graph[graph.index("static const char *const cod1NodeClasses"):graph.index("static const char *const cod1NodeTypes")],
              function(graph, "G_Cod1NodeActorGoalSource"), function(graph, "G_Cod1NodePathGoalSource")]
    actual.extend(function(route, name) for name in (
        "ActorMapPositionFields", "ActorMapDeathPosition", "ActorMapPositionOnGraph", "ActorMapPositionBound", "ActorMapReleasedFrame", "ActorMapReleasedOwner", "ActorMapResumedOwner", "ActorMapBindPosition", "ActorMapStoredGoal"))
    actual.extend([function(selection, "ActorMapGoalDeath"), function(selection, "ActorMapBaseDeath"),
                   function(route, "ActorMapRouteGoal"), function(route, "ActorMapSightGoal"), function(ready, "ActorMapScriptedDeathPose"), function(ready, "ActorMapScriptedDeathReady")])
    perception = (ROOT / "src/game/gsc_host/g_cod1_actor_map_perception.inc").read_text(encoding="utf-8")
    actual.append(function(perception, "ActorMapCombatReturnSame"))
    code = FIXTURE.replace("@ACTUAL@", "\n".join(actual))
    code = code.replace("@PAIN_SOURCE@", function(selection, "ActorMapPainCurrent") + "\n" +
                        function(selection, "ActorMapPainSource"))
    step = (ROOT / "src/game/gsc_host/g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
    assert "ActorRouteTrace,ActorMapReplanPinned,c" in function(step, "ActorMapWallPlan")
    endpoint = (ROOT / "src/game/gsc_host/g_cod1_actor_route.inc").read_text(encoding="utf-8")
    code = code.replace("@RETRY@", function(endpoint, "ActorSameEndpoint") + "\n" + "\n".join(function(step, name) for name in (
        "ActorMapReplanCheck", "ActorMapReplanCurrent", "ActorMapReplanPinned")))
    vm = (ROOT / "tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_locomotion_main.inc").read_text(encoding="utf-8")
    initial = [function(selection, "ActorMapDirectInitOwner"), function(ready, "ActorMapInitDeath"),
               function(ready, "ActorMapCustomDeathPose"), function(ready, "ActorMapDeathReady"),
               function(selection, "ActorMapTurretStack"), function(selection, "ActorMapControllerStack"),
               function(selection, "ActorMapPlacedFollow"), function(selection, "ActorMapNewController"),
               function(ready, "ActorMapFirstVisit"), function(ready, "ActorMapFirstDispatch"),
               function(route, "ActorMapFirstGoal")]
    initial.extend(function(selection, name) for name in (
        "ActorMapCriticalStopOwner", "ActorMapStopGait", "ActorMapStopShape", "ActorMapStopped", "ActorMapRetainedStop",
        "ActorMapCombatStationary", "ActorMapCoverTravel", "ActorMapCoverOwner", "ActorMapCoverFiring", "ActorMapCombatTravel", "ActorMapCombatGaitSelection", "ActorMapCombatMoving", "ActorMapCombatStopped", "ActorMapGoalReplaced", "ActorMapSearchStop", "ActorMapRetainedSidestep", "ActorMapCombatSearching",
        "ActorMapChangedTravelOwner", "ActorMapChangedTravelShape", "ActorMapChangedTravelSelection",
        "ActorMapChangedCombatTravelOwner", "ActorMapChangedCombatTravelGoal",
        "ActorMapChangedTravelGoal", "ActorMapHeldTravelGoal", "ActorMapSelectedPath", "ActorMapControllerPath", "ActorMapRouteDomain"))
    update = (ROOT / "src/game/gsc_host/g_cod1_actor_map_update.inc").read_text(encoding="utf-8")
    initial.append(function(ready, "ActorMapWallRetired"))
    initial.append(function(route, "ActorMapRetiredFollowOwner"))
    initial.append(function(route, "ActorMapRestOwner"))
    initial.append(function(update, "ActorMapBeforeBody"))
    initial.append(function(update, "ActorMapOrdinaryRegistration"))
    initial.append(function(ready, "ActorMapPlacedGoalReady"))
    initial.append(function(ready, "ActorMapQueuedInitGoal"))
    initial.append(function(ready, "ActorMapInitialGoalOwner"))
    initial.append(function(vm, "locomotion_first_source"))
    custom = (ROOT / "src/game/gsc_host/g_cod1_actor_custom_select.inc").read_text(encoding="utf-8")
    code = code.replace("@CUSTOM_SCRIPT_OWNER@", function(custom, "ActorCustomScriptQueue") + "\n" +
                        function(custom, "ActorCustomScriptOwner"))
    code = code.replace("@FIRST@", "\n".join(initial))
    controller = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_scripted_controller.inc").read_text(encoding="utf-8")
    pain = (ROOT / "src/game/gsc_host/g_cod1_actor_map_pain.inc").read_text(encoding="utf-8")
    record = (ROOT / "src/game/gsc_host/g_cod1_actor_map_record.inc").read_text(encoding="utf-8")
    code = code.replace("@UNROUTED@", function(controller, "ActorControllerUnrouted") + "\n" +
                        function(controller, "ActorMapScriptedPush") + "\n" +
                        function(controller, "ActorMapScriptedGoalPath"))
    clear = [function(pain, name) for name in ("ActorMapRetirePath", "ActorMapRetireCommit", "ActorMapClearPath")]
    clear.append(function(record, "ActorMapStartPredecessor"))
    path_step = (ROOT / "src/game/gsc_host/g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
    clear.append(function(path_step, "ActorMapContactPeer"))
    code = code.replace("@SCRIPTED@", "\n".join(clear) + "\n" + "\n".join(function(controller, name) for name in (
        "ActorMapScriptedBase", "ActorMapScriptedStack", "ActorMapSpawnGoalCurrent", "ActorMapUnlinkedPassenger", "ActorMapScriptedClockOwner",
        "ActorControllerFreshDomain", "ActorMapRevisedCrewNode", "ActorMapScriptedGoal", "ActorMapSearchPeerState", "ActorMapScriptPeer", "ActorMapScriptedStartDomain",
        "ActorMapFirstRecordGoal", "ActorMapInitialRecordGoal", "ActorMapRecordGoal", "ActorCustomGroundPush", "ActorCustomCoverPush", "ActorMapTravelPushNode", "ActorMapRouteScriptOwner", "ActorMapMovementBeforePush", "ActorMapRouteScript",
        "ActorMapRouteEnter", "ActorMapStoppedScriptGoal", "ActorMapRestartPosition", "ActorMapRestartSelection", "ActorMapScriptedPredecessor", "ActorControllerRecordDomain",
        "ActorControllerRouteEmptyEnter", "ActorControllerStateCallback", "ActorControllerScriptStart")) + "\n" +
        function(ready, "ActorMapRunningGoalSnapshot") + "\n" + function(ready, "ActorMapNodeGoalCapture") + "\n" +
        function(ready, "ActorMapFollowCapture") + "\n" +
        function(route, "ActorMapScriptedResumeOwner") + "\n" + function(route, "ActorMapResumingContact"))
    eyes = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_look_host.inc").read_text(encoding="utf-8")
    code = code.replace("@DISARM@", function(eyes, "ActorMapEmptyHands") + "\n" + function(eyes, "G_Cod1MapDisarmedRun"))
    interrupt = route.index("enum { C1CI_SKIP")
    code = code.replace("@COMMAND@", "\n".join((
        function(controller, "ActorMapClosingAim"), function(selection, "ActorMapClosingInterrupt"),
        function(selection, "ActorMapInterruptRow"), function(route, "ActorMapPathCommandCurrent"),
        route[interrupt:route.index("/* 52940", interrupt)])))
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
