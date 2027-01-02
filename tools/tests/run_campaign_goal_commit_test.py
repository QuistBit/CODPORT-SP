"""Exercise GAME setgoalnode from the Session request through the Sentient commit."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include "cod1_gsc/gsc_fixture.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
#include "g_cod1_actor_postinit_target.h"
#include "g_cod1_actor_critical_core.h"
typedef struct {GscEntityRef entity;unsigned actorIndex,sentientIndex;uint64_t serial;} cod1ActorLease_t;
typedef struct {int assigned;GscNodeRef node;float position[3];uint64_t assignment;int changed;} cod1ActorGoalSnapshot_t;
typedef struct {float position[3],yaw;int status;} cod1PlacedGoal_t;
typedef struct {uint64_t receipt;int status;float position[3],yaw;} cod1NodeGoalSource_t;
typedef struct {struct {float origin[3];} entity;} cod1ActorNativeData_t;
typedef struct {float cell0020,goalradius;int team;} cod1SentientDefaults_t;
typedef struct {int active,model,busy,arrived;uint64_t assignment,notified;} cod1ActorMotion_t;
typedef struct {
 int timer28,currentSource,entered,invalid,force250,nativeClass268,lastCategory258,requestedCategory260,criticalEnteredMs;
 uint64_t selectionSerial,lastSelectionFrame,actorSerial;
} cod1ActorScriptedController_t;
typedef struct {
 cod1ActorNativeData_t nativeData;
 int alive,nativeMode264;
 struct {uint64_t serial,operation;} spawnCompletion;
 uint64_t serial;
 struct {int active,coverRoot;uint64_t receipt;GscEntityRef enemy;} combat;
 struct {int currentStack[4],currentTop,mounted,claimedNode40;} turretMount;
 struct {struct {uint64_t serial;} contact;uint64_t goal,replacement,frame,deathSelection,deathGoal,nodeStop;int deathFrom,category,kind,source,timeout,singleWait;} mapPath;
 cod1ActorScriptedController_t scriptedController;
 struct {GscEntityRef owner;int pair;} avoidance778,avoidance77c;
 cod1ActorGoalSnapshot_t goal;
 cod1ActorMotion_t motion;
 struct {uint32_t pathWords[246],cell0774;struct {int cell0120,cell025c;} allocation;} defaults;
 uint32_t rawGoalCell07e4;unsigned char rawGoalCell078f;
 uint64_t goalGraphReceipt,initialGoalAssignment,firstScriptedNodeSelection,pathGraphReceipt,positionAssignment,positionRunSelection;
 int positionPostinit,targetAttempted,placedTargetApplied,dynamicTargetApplied,pathPlanning;
 int stationaryGoal,stationaryGoalTick,towerGoalTick;
 struct {int linked;} spatial;
 cod1ActorCriticalState_t critical;
} cod1ActorRecord_t;
typedef struct {
 int enemyKnown;GscEntityRef enemy;
 unsigned followDirect,followPending,node0044;
 uint64_t followSerial,chainGraph,claimGraph;
 int followTime,anchorTime;
 struct {GscEntityRef entityGoal;unsigned node004c,node0040;float position[3];} rawGoal;
 cod1SentientDefaults_t defaults;
} cod1SentientRecord_t;
typedef struct {uint64_t tree,revision;} C1MapGoalOwner;
static cod1ActorRecord_t cod1Actors[1];
static cod1SentientRecord_t cod1Sentients[1];
typedef struct {struct {float currentOrigin[3];int linked;} r;char*targetname;} gentity_t;
static gentity_t g_entities[32];
static struct {int integer;} g_debugMove;
static struct {int time,spawning,restarted,previousTime,framenum;} level;
static int cod1ActorGoalBusy,cod1ActorGoalCancelled,cod1EntityReady=1;
static int fault,mode,currentCalls,readCount,nodeCount;
static GscActorGoalRequest request;
static cod1ActorLease_t lease={{71,21,3},0,0,45};
static int ActorCoverBinding(const cod1ActorRecord_t*a){return a->combat.active;}
#define ActorMapYieldState(a) ((a)->avoidance77c.pair)
static int customCurrent;
#define ActorCustomCurrent(a) (customCurrent)
static int C1PFShort(const unsigned char*p,unsigned off){int16_t n;memcpy(&n,p+off,2);return n;}
static uint32_t C1PFWord(const unsigned char*p,unsigned off){uint32_t n;memcpy(&n,p+off,4);return n;}
typedef struct {unsigned index;} C1AC14Node;
static int released;
static int ActorClaimRead(const cod1ActorLease_t*l,int now,C1AC14Node*n){
 assert(l->serial==lease.serial&&now==level.time);
 n->index=cod1Sentients->rawGoal.node0040-1;
 return fault!=28;
}
static int ActorClaimChange(const cod1ActorLease_t*l,int now,const C1AC14Node*n){
 assert(!n&&l->serial==lease.serial&&now==level.time);
 if(fault==29)return 0;
 released++;cod1Sentients->rawGoal.node0040=0;cod1Sentients->claimGraph=0;
 return 1;
}
static cod1SentientRecord_t leader;
static cod1SentientRecord_t* ActorFollowTarget(const cod1SentientRecord_t*s){
 return s->followSerial==13?&leader:NULL;
}
static int ActorMapContactHeld(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return 0;}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){return 0;}
static int ActorGoalBuffers(const void*p,size_t n,void*out,size_t bytes,char*error,size_t size){return p==&request&&n==sizeof(request);}
static int ActorMapAvailable(void){return 1;}
static int ActorClockLease(const GscEntityRef*r,cod1ActorLease_t*l){
 if(memcmp(&lease.entity,r,sizeof(*r)))return 0;
 *l=lease;
 if(cod1ActorGoalBusy&&fault==5)++l->serial;
 return 1;
}
static int ActorGoalLease(const GscEntityRef*r,cod1ActorLease_t*l){
 return ActorClockLease(r,l)&&cod1Actors->alive;
}
static cod1PlacedGoal_t G_Cod1TrainingPlacedGoal(const GscEntityRef*r,uint64_t serial,const GscNodeRef*n){
 cod1PlacedGoal_t p={0};
 if(cod1ActorGoalBusy&&fault==6)p.status=1;
 return p;
}
#define ActorMapNodeGoalCapture ActorMapGoalCapture
#define ActorMapPositionCapture ActorMapGoalCapture
#define ActorMapFollowCapture ActorMapGoalCapture
static int ActorMapGoalCapture(const cod1ActorLease_t*l,C1MapGoalOwner*o){
 memset(o,0,sizeof(*o));o->tree=1;o->revision=26;
 if(cod1ActorGoalBusy&&fault==7)++o->tree;
 if(cod1ActorGoalBusy&&fault==8)return -1;
 if(mode==4&&cod1Actors->goal.assignment)return -1;
 return mode;
}
static cod1NodeGoalSource_t source;
uint64_t G_Cod1PositionGoalGraph(uint64_t epoch){
 return epoch==71?source.receipt+(cod1ActorGoalBusy&&fault==23):0;
}
typedef struct {int type;float origin[3];} Cod1NodeRecord;
static Cod1NodeRecord cod1Nodes[732];
static int Cod1NodeAvailable(void){return 1;}
static unsigned repeatNode=731;
static int Cod1NodeRefCurrent(const GscNodeRef*n){
 return n&&n->epoch==770&&n->index==repeatNode&&n->generation==6;
}
static cod1NodeGoalSource_t Cod1PublishedNode(unsigned index){
 cod1NodeGoalSource_t v=source;
 assert(index==repeatNode);
 ++nodeCount;
 if(cod1ActorGoalBusy&&fault==9)v.receipt++;
 if(cod1ActorGoalBusy&&fault==10)v.yaw++;
 return v;
}
@NODE@
static int validate(void*u,const GscNodeRef*n,int now,int*alive,char*e,size_t size,int(*current)(void*),void*c){
 assert(cod1ActorGoalBusy&&now==level.time&&n->index==repeatNode);
 if(fault==1&&e&&size)snprintf(e,size,"retired node");
 *alive=fault!=2;
 return fault!=1&&current(c);
}
static int read_origin(void*u,const GscNodeRef*n,const char*field,int now,GscNodeFieldValue*v,char*e,size_t size,int(*current)(void*),void*c){
 assert(cod1ActorGoalBusy&&now==level.time&&!strcmp(field,"origin"));
 ++readCount;
 v->kind=fault==11?0:GSC_NODE_VALUE_VECTOR;
 memcpy(v->vector,source.position,12);
 if(fault==3)v->vector[2]++;
 if(fault==4)cod1ActorGoalCancelled=1;
 if(fault==12)v->vector[1]=NAN;
 if(fault==13)request.entity.generation++;
 if(fault==14)cod1Sentients->rawGoal.position[1]++;
 if(fault==15)cod1Actors->defaults.cell0774++;
 if(fault==16)cod1Sentients->defaults.cell0020++;
 if(fault==17)cod1Actors->nativeData.entity.origin[2]++;
 if(fault==20)cod1Actors->stationaryGoalTick++;
 if(fault==21)cod1Actors->stationaryGoal=0;
 if(fault==30)++cod1Sentients->node0044;
 if(fault==32)cod1Actors->critical.stack[0]=1;
 if(fault==31)++leader.node0044;
 return fault!=18&&current(c);
}
static const GscNodeQueryHost *G_Cod1NodeQueryHost(void){
 static const GscNodeQueryHost nodes={NULL,NULL,validate,read_origin};return &nodes;
}
static int current(void*u){
  if(fault==22)cod1ActorGoalCancelled=1;
  if(fault==24)++leader.anchorTime;
  if(fault==25)++cod1Sentients->followTime;
  if(fault==26)++cod1Actors->defaults.cell0774;
  if(fault==27)++request.entity.generation;
  if(fault==32)g_entities[lease.entity.slot].r.linked=0;
  if(fault==33)cod1Actors->spatial.linked=0;
  return ++currentCalls&&!(fault==19&&currentCalls==4);
}
#define G_Printf(...) ((void)0)
static int ActorSameSenseOwner(const cod1ActorLease_t*a,const cod1ActorLease_t*b){
 return !memcmp(&a->entity,&b->entity,sizeof(a->entity))&&a->serial==b->serial&&
  a->actorIndex==b->actorIndex&&a->sentientIndex==b->sentientIndex;
}
#define ActorSetEntityGoal(...) 0
/* The paired follow fixture binds this branch to the real graph. */
typedef struct {int same;} C1MapLeaderOrder;
#define ActorMapLeaderBind(...) 0
#define ActorMapLeaderPlan(...) 0
#define ActorMapLeaderCurrent(...) 0
#define ActorMapLeaderCommit(...) assert(0)
#define G_Cod1RunnerStep(...) 0
#define TrainingJumperExitNode(...) 0
#define ActorMotionAdoptGoal(...) assert(0)
typedef struct {int tick,gameFrame,done,open,count,nextNote,suppressed;uint64_t identity,frame;} C1FaceFrame;
static C1FaceFrame cod1FaceFrames[1];
static int cod1NormalRecords[1];
static struct {struct {struct {uint64_t selection;} queued;} projection[1];} cod1MapTrees;
static struct {uint64_t epoch;} cod1GenericMapOwner={71};
static uint64_t cod1ActorEngineSceneBusyEpoch;
#define ActorGenericMapMatches(x) ((x)->epoch==lease.entity.epoch)
#define ActorMapFaceBound(i) ((i)==0)
#define G_Cod1GscMapPathPartial(l,id,frame) 0
#define G_Cod1GscMapPathStepped(l,id,frame) 0
#define ActorMapRunningGoalSnapshot ActorMapGoalCapture
static int ActorMapDeathSource(const cod1ActorRecord_t*a){
 return !a->alive&&a->turretMount.currentStack[0]==6&&a->critical.stack[0]==6&&
    !a->critical.command_count&&a->mapPath.source==GSC_MAP_DEATH&&a->mapPath.goal==a->goal.assignment;
}
static int ActorMapStoredGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return a->goalGraphReceipt==G_Cod1PositionGoalGraph(l->entity.epoch)&&
    !memcmp(a->goal.position,cod1Sentients->rawGoal.position,12);
}
@METHODS@
static void reset(int n){
 memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));
 memset(&request,0,sizeof(request));
 cod1Actors->alive=1;
 source=(cod1NodeGoalSource_t){UINT64_C(0x100000055),1,{51,23,2},127};
 source.position[1]+=n;
 cod1Actors->defaults.cell0774=49;cod1Actors->rawGoalCell07e4=98;
 cod1Sentients->enemyKnown=1;cod1Sentients->defaults.goalradius=12;
 cod1Sentients->defaults.cell0020=-1.0f;
 request.entity=lease.entity;request.node=(GscNodeRef){770,731,6};
 request.now_ms=level.time=3700+n*50;currentCalls=readCount=nodeCount=fault=0;
}
static int invoke(void){
 char why[120]={0};
 int ok=ActorGoalInvoke(NULL,&request,why,sizeof(why),current,NULL);
 assert(!cod1ActorGoalBusy&&!cod1ActorGoalCancelled);
 if(ok)assert(!why[0]);
 else if(fault==1)assert(!strcmp(why,"retired node"));
 else{
  assert(strstr(why,"actor 21/3 node 731: ")==why);
  if(fault==5||fault==13||fault==19)assert(strstr(why,"actor or request changed"));
  if(fault==7||fault==8)assert(strstr(why,"animation owner changed"));
  if(fault==9||fault==10)assert(strstr(why,"path node changed"));
 }
 return ok;
}
static void preset(int turn,int state,int anchor,int claim){
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 reset(3);mode=turn;a->critical.stack[0]=4;
 a->positionPostinit=a->targetAttempted=a->placedTargetApplied=1;
 a->goal.assignment=7;a->goalGraphReceipt=source.receipt;
 s->rawGoal.position[0]=a->goal.position[0]=14;
 s->defaults.cell0020=40;s->followTime=3700;
 if(state){
  s->rawGoal.entityGoal=(GscEntityRef){71,23,1};s->chainGraph=source.receipt;
  s->followPending=state==1;s->rawGoal.node004c=state==2?31:0;s->followSerial=13;
  leader.node0044=33;leader.anchorTime=3740;
  if(anchor)s->node0044=8;
 }
 if(claim){a->combat.active=1;s->rawGoal.node0040=11;s->claimGraph=source.receipt;}
 if(turn==2){
  a->defaults.pathWords[0x380/4]=3|(5<<16);a->pathGraphReceipt=source.receipt;
  a->defaults.pathWords[0x384/4]=2<<16;
 }
 request.positional=1;request.position[0]=14;request.position[1]=-0.f;
}
static int vectorInvoke(void){
 char why[144]={0};
 int ok=ActorGoalInvoke(NULL,&request,why,sizeof(why),current,NULL);
 assert(!cod1ActorGoalBusy&&!cod1ActorGoalCancelled);
 if(!ok)assert(strstr(why,"actor 21/3: ")==why);
 return ok;
}
static void firstTravelNode(void){
 cod1ActorRecord_t*a=cod1Actors;
 C1PostinitPosition prior;
 cod1ActorLease_t enemy;
 cod1ActorGoalSnapshot_t next;
 const int faults[]={0,1,2,3,4,7,8,9,10,11,12,13,14,15,16,17,18,19,30};
 for(unsigned k=0;k<sizeof(faults)/sizeof(*faults);++k){
  preset(2,0,0,0);
  request.positional=0;request.node=(GscNodeRef){770,731,6};
  a->mapPath.goal=a->goal.assignment=1;
  memcpy(a->goal.position,source.position,12);
  memcpy(cod1Sentients->rawGoal.position,source.position,12);
  a->mapPath.source=a->scriptedController.currentSource=2;
  a->mapPath.frame=a->scriptedController.lastSelectionFrame=27;
  a->scriptedController.selectionSerial=1;
  a->mapPath.category=1;a->turretMount.currentStack[0]=4;
  assert(Cod1ActorCriticalBegin(&a->critical,0)==COD1_CRITICAL_READ_LABEL);
  assert(ActorGoalReadPosition(&lease,&prior,&enemy,0));
  next=a->goal;next.node=request.node;next.assigned=next.changed=1;++next.assignment;
  assert(ActorMapRepeatTravelNode(a,&next,&prior,source.receipt));
#define NO_FIRST(change) do{cod1ActorRecord_t b=*a;cod1ActorGoalSnapshot_t n=next; \
 C1PostinitPosition p=prior;change;assert(!ActorMapRepeatTravelNode(&b,&n,&p,source.receipt));}while(0)
  NO_FIRST(b.goal.assigned=1);NO_FIRST(b.goal.node.index=1);NO_FIRST(b.positionAssignment=1);
  NO_FIRST(++b.goal.assignment);NO_FIRST(b.initialGoalAssignment=1);
  NO_FIRST(n.assigned=0);NO_FIRST(n.changed=0);NO_FIRST(n.position[0]++);
  NO_FIRST(p.goal[0]++);NO_FIRST(b.goal.position[0]++);NO_FIRST(++n.assignment);
  NO_FIRST(++b.goalGraphReceipt);NO_FIRST(++b.pathGraphReceipt);NO_FIRST(b.pathPlanning=1);
  NO_FIRST(b.alive=0);NO_FIRST(b.combat.active=1);NO_FIRST(p.node8=1);NO_FIRST(p.node40=1);
  NO_FIRST(b.turretMount.mounted=1);NO_FIRST(b.mapPath.contact.serial=1);
  NO_FIRST(b.mapPath.timeout=3);NO_FIRST(b.mapPath.singleWait=1);NO_FIRST(b.avoidance77c.pair=1);
  NO_FIRST(b.mapPath.category=7);NO_FIRST(b.mapPath.kind=1);NO_FIRST(b.mapPath.source=1);
  NO_FIRST(++b.mapPath.frame);NO_FIRST(++b.scriptedController.selectionSerial);
  NO_FIRST(b.critical.commands[0].operation=3);NO_FIRST(b.critical.commands[0].state=7);
  NO_FIRST(b.critical.top=0);NO_FIRST(b.turretMount.currentTop=1);
#undef NO_FIRST
  fault=faults[k];
  if(fault){
   assert(!invoke()&&a->mapPath.goal==1&&a->goal.assignment==1&&!a->goal.assigned);
   continue;
  }
  assert(invoke()&&a->mapPath.goal==2&&a->goal.assignment==2&&a->goal.assigned&&a->goal.changed);
  assert(!memcmp(&request.node,&a->goal.node,sizeof(request.node))&&
         cod1Sentients->defaults.cell0020==source.yaw&&a->pathGraphReceipt==source.receipt&&
         a->defaults.pathWords[0x380/4]==prior.path6f4&&a->defaults.pathWords[0x384/4]==2u<<16&&
         a->critical.command_count==1&&!a->turretMount.currentTop);
 }
 puts("PASS first node keeps an identical spawn path through a queued critical push");
}
static void repeatedCustom(void){
 cod1ActorRecord_t*a=cod1Actors;
 C1PostinitPosition prior;
 cod1ActorLease_t enemy;
 cod1ActorGoalSnapshot_t next;
 const int faults[]={0,1,2,3,4,7,8,9,10,11,12,13,14,15,16,17,18,19,30};
 for(unsigned k=0;k<sizeof(faults)/sizeof(*faults);++k){
  preset(2,0,0,0);
  request.positional=0;request.node=(GscNodeRef){770,731,6};
  a->goal.assigned=a->rawGoalCell078f=1;a->goal.node=request.node;
  memcpy(a->goal.position,source.position,12);
  memcpy(cod1Sentients->rawGoal.position,source.position,12);
  a->mapPath.kind=1;a->mapPath.nodeStop=40;a->mapPath.goal=a->goal.assignment;
  a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_CUSTOM;
  a->mapPath.frame=a->scriptedController.lastSelectionFrame=27;
  a->scriptedController.selectionSerial=42;
  a->pathGraphReceipt=0;a->defaults.pathWords[0x380/4]=a->defaults.pathWords[0x384/4]=0;
  a->turretMount.currentStack[0]=4;
  a->turretMount.currentTop=a->critical.top=1;
  a->turretMount.currentStack[1]=a->critical.stack[1]=10;
  assert(ActorGoalReadPosition(&lease,&prior,&enemy,0));
  next=a->goal;++next.assignment;
  assert(!ActorMapRepeatCustomNode(a,&next,&prior,source.receipt));
  customCurrent=1;
  assert(ActorMapRepeatCustomNode(a,&next,&prior,source.receipt));
  assert(!ActorMapSameTravelNode(a,&next,&prior,source.receipt));
#define NO_CUSTOM(change) do{cod1ActorRecord_t b=*a;cod1ActorGoalSnapshot_t n=next; \
 C1PostinitPosition p=prior;change;assert(!ActorMapRepeatCustomNode(&b,&n,&p,source.receipt));}while(0)
  NO_CUSTOM(b.mapPath.kind=0);NO_CUSTOM(b.mapPath.nodeStop=0);NO_CUSTOM(b.mapPath.goal--);
  NO_CUSTOM(b.mapPath.replacement++);NO_CUSTOM(b.initialGoalAssignment++);NO_CUSTOM(b.pathGraphReceipt++);
  NO_CUSTOM(b.mapPath.timeout++);NO_CUSTOM(b.mapPath.singleWait=1);NO_CUSTOM(b.avoidance77c.pair=1);
  NO_CUSTOM(b.mapPath.contact.serial++);NO_CUSTOM(p.node40++);NO_CUSTOM(p.path6f4++);
  NO_CUSTOM(p.node8++);NO_CUSTOM(p.node4c++);NO_CUSTOM(b.positionAssignment++);
  NO_CUSTOM(n.node.index++);NO_CUSTOM(n.node.generation++);NO_CUSTOM(n.node.epoch++);
  NO_CUSTOM(n.position[0]++);NO_CUSTOM(p.goal[0]++);NO_CUSTOM(n.assignment++);NO_CUSTOM(n.changed++);
  NO_CUSTOM(b.goalGraphReceipt++);NO_CUSTOM(b.goal.assigned=0);
#undef NO_CUSTOM
  fault=faults[k];
  if(fault){
   assert(!invoke()&&a->mapPath.goal==7&&a->goal.assignment==7);
  }else{
   assert(invoke()&&a->mapPath.goal==8&&a->goal.assignment==8&&!a->goal.changed);
   assert(a->mapPath.nodeStop==40&&a->scriptedController.selectionSerial==42&&
      a->mapPath.frame==27&&!a->mapPath.replacement&&!a->pathGraphReceipt);
  }
  customCurrent=0;
 }
 puts("PASS repeated stopped node in a custom MAIN, retained selection and failed-write rollback");
}
static void repeatedTravel(void){
 cod1ActorRecord_t*a=cod1Actors;
 const int faults[]={1,2,3,4,7,8,9,10,11,12,13,14,15,16,17,18,19,30};
 for(int active=0;active<=5;active++)for(int gait=2;gait<=3;gait++)
 for(int direct=0;direct<(active==5?2:1);direct++)
 for(unsigned k=0;k<=sizeof(faults)/sizeof(*faults);k++){
  cod1ActorGoalSnapshot_t next;
  C1PostinitPosition prior;
  cod1ActorLease_t enemy;
  preset(2,0,0,0);
  request.positional=0;request.node=(GscNodeRef){770,731,6};
  source.yaw=-96;cod1Sentients->defaults.cell0020=source.yaw;
  a->goal.assigned=1;a->goal.node=request.node;
  a->rawGoalCell078f=1;memcpy(a->nativeData.entity.origin,source.position,12);
  memcpy(g_entities[lease.entity.slot].r.currentOrigin,source.position,12);
  memcpy(a->goal.position,source.position,12);
  memcpy(cod1Sentients->rawGoal.position,source.position,12);
  a->mapPath.goal=a->goal.assignment;
  a->mapPath.category=1;a->mapPath.source=gait;
  a->turretMount.currentStack[0]=4;
  if(active!=3&&active!=5)assert(Cod1ActorCriticalBegin(&a->critical,0)==COD1_CRITICAL_READ_LABEL);
  if(active==3){
   a->alive=1;a->mapPath.category=7;a->mapPath.source=1;a->mapPath.frame=29;
   a->mapPath.timeout=level.time+250;
   a->mapPath.singleWait=gait==2;a->avoidance77c.pair=gait==3;
   a->avoidance77c.owner.slot=24;
   a->defaults.pathWords[0x388/4]=(gait==2?2047u:24u)<<16;
  }else if(active&&active!=5){
   a->turretMount.currentTop=1;a->turretMount.currentStack[1]=COD1_CRITICAL_STATE;
   a->critical.command_count=0;
  }
  if(active==2||active==4||active==5){
   a->combat.active=1;a->combat.receipt=source.receipt;
   a->turretMount.currentStack[0]=a->critical.stack[0]=2;
   a->defaults.allocation.cell0120=4;a->mapPath.frame=29;
   a->scriptedController.timer28=gait==2?215:211;
  }
  if(active==5){
   /* In state 2 the actor may be the driver or inherit the wait.
    * The route tail names the peer or the driver, respectively. */
   a->alive=a->scriptedController.entered=1;
   a->serial=a->scriptedController.actorSerial=lease.serial;
   a->mapPath.category=a->defaults.allocation.cell025c=7;
   a->mapPath.source=a->scriptedController.currentSource=1;
   a->scriptedController.selectionSerial=13;
   a->scriptedController.lastSelectionFrame=a->mapPath.frame;
   a->mapPath.timeout=level.time+(direct?450:400);
   a->avoidance77c.pair=direct?1:2;a->avoidance77c.owner.slot=24;
   a->avoidance778.owner.slot=direct?lease.entity.slot:25;
   a->defaults.pathWords[0x388/4]=(direct?24u:25u)<<16;
   if(direct){
    a->defaults.pathWords[0x380/4]=2|(2u<<16);
    a->defaults.pathWords[0x384/4]=1u<<16;
   }
   assert(ActorMapCombatStopped(a));
  }
  if(active==4){
   /* EXIT8 has not run yet. The STOP selection retains a two-point
    * route and the original pair 300 ms beyond the yield deadline. */
   a->alive=1;a->mapPath.category=a->defaults.allocation.cell025c=7;
   a->mapPath.source=a->scriptedController.currentSource=gait==2?1:3;
   a->scriptedController.selectionSerial=13;
   a->scriptedController.lastSelectionFrame=a->mapPath.frame;
   a->mapPath.timeout=level.time-300;
   a->avoidance77c.pair=1;a->avoidance77c.owner.slot=24;
   a->defaults.pathWords[0x380/4]=2|(2u<<16);
   a->defaults.pathWords[0x384/4]=1u<<16;
   a->defaults.pathWords[0x388/4]=24u<<16;
   assert(ActorMapCombatStopped(a));
  }
  if(k){
   fault=faults[k-1];
   assert(!invoke()&&a->goal.assignment==7&&a->mapPath.goal==7);
   continue;
  }
  next=a->goal;++next.assignment;
  assert(ActorGoalReadPosition(&lease,&prior,&enemy,0));
  assert(ActorMapRepeatTravelNode(a,&next,&prior,source.receipt));
#define NO_REPEAT(change) do{cod1ActorRecord_t bad=*a;cod1ActorGoalSnapshot_t n=next; \
 C1PostinitPosition p=prior;change;assert(!ActorMapRepeatTravelNode(&bad,&n,&p,source.receipt));}while(0)
  NO_REPEAT(++n.node.epoch);NO_REPEAT(++n.node.generation);NO_REPEAT(++n.node.index);
  NO_REPEAT(n.position[0]++);NO_REPEAT(p.goal[0]++);NO_REPEAT(n.changed=1);
  NO_REPEAT(bad.goal.assigned=0);NO_REPEAT(n.assigned=0);NO_REPEAT(bad.goal.assignment=0);
  NO_REPEAT(++n.assignment);NO_REPEAT(--bad.mapPath.goal);NO_REPEAT(bad.positionAssignment=7);
  NO_REPEAT(++bad.goalGraphReceipt);NO_REPEAT(++bad.pathGraphReceipt);NO_REPEAT(bad.combat.active=!a->combat.active);
  NO_REPEAT(p.node8=1);NO_REPEAT(p.node4c=1);NO_REPEAT(p.node40=1);
  NO_REPEAT(bad.defaults.pathWords[0x380/4]=0);NO_REPEAT(p.path6f4=bad.defaults.pathWords[0x380/4]=0);
  NO_REPEAT(bad.mapPath.category=active>=4?4:active==3?1:7);
  NO_REPEAT(bad.mapPath.source=active>=3?2:1);NO_REPEAT(bad.mapPath.kind=1);
  NO_REPEAT(++bad.critical.stack[0]);NO_REPEAT(++bad.turretMount.currentStack[0]);
  if(active==2||active==4){
   NO_REPEAT(++bad.combat.receipt);NO_REPEAT(bad.combat.coverRoot=7);
   NO_REPEAT(bad.turretMount.claimedNode40=1);NO_REPEAT(bad.turretMount.currentTop=0);
   NO_REPEAT(bad.defaults.allocation.cell0120=3);NO_REPEAT(bad.scriptedController.timer28=200);
   NO_REPEAT(bad.mapPath.frame=0);
  }
  if(active==4){
   NO_REPEAT(bad.alive=0);NO_REPEAT(bad.pathPlanning=1);NO_REPEAT(bad.turretMount.mounted=1);
   NO_REPEAT(bad.scriptedController.selectionSerial=0);NO_REPEAT(bad.scriptedController.currentSource=2);
   NO_REPEAT(bad.mapPath.frame+=2);NO_REPEAT(bad.mapPath.singleWait=1);
   NO_REPEAT(bad.avoidance77c.pair=-1);NO_REPEAT(++bad.avoidance77c.owner.slot);
   NO_REPEAT(p.path6f4=bad.defaults.pathWords[0x380/4]=3|(2u<<16));
  }
  if(active==5){
   NO_REPEAT(bad.alive=0);NO_REPEAT(++bad.combat.receipt);NO_REPEAT(bad.combat.coverRoot=7);
   NO_REPEAT(bad.critical.top=1);NO_REPEAT(bad.turretMount.currentTop=1);
   NO_REPEAT(bad.turretMount.mounted=1);NO_REPEAT(bad.turretMount.claimedNode40=1);
   NO_REPEAT(bad.mapPath.frame++);NO_REPEAT(bad.mapPath.contact.serial=1);NO_REPEAT(bad.pathPlanning=1);
   NO_REPEAT(bad.scriptedController.timer28=200);NO_REPEAT(bad.defaults.allocation.cell0120=3);
   NO_REPEAT(bad.scriptedController.selectionSerial=0);NO_REPEAT(bad.scriptedController.currentSource=2);
   NO_REPEAT(++bad.scriptedController.actorSerial);NO_REPEAT(bad.mapPath.singleWait=1);
   NO_REPEAT(bad.mapPath.timeout=level.time);NO_REPEAT(bad.mapPath.timeout=level.time+501);
   NO_REPEAT(bad.avoidance77c.pair=-1);NO_REPEAT(bad.avoidance77c.pair=0);
   NO_REPEAT(bad.avoidance77c.pair=direct?2:1);
   if(direct)NO_REPEAT(++bad.avoidance77c.owner.slot);
   else NO_REPEAT(++bad.avoidance778.owner.slot);
   NO_REPEAT(bad.defaults.pathWords[0x388/4]=(direct?lease.entity.slot:24u)<<16);
   NO_REPEAT(bad.defaults.pathWords[0x388/4]=2047u<<16);
   NO_REPEAT(p.path6f4=bad.defaults.pathWords[0x380/4]=3|(2u<<16));
  }else if(active==3){
   NO_REPEAT(bad.alive=0);NO_REPEAT(bad.mapPath.timeout=level.time);
   NO_REPEAT(bad.mapPath.timeout=level.time+501);NO_REPEAT(bad.pathPlanning=1);
   NO_REPEAT(bad.turretMount.claimedNode40=1);NO_REPEAT(bad.turretMount.mounted=1);
   NO_REPEAT(bad.critical.top=1);NO_REPEAT(bad.turretMount.currentTop=1);
   NO_REPEAT(bad.avoidance77c.pair=-1);NO_REPEAT(bad.mapPath.singleWait=!a->mapPath.singleWait);
   if(gait==3)NO_REPEAT(++bad.avoidance77c.owner.slot);
  }else{
   NO_REPEAT(bad.critical.top=0);NO_REPEAT(bad.critical.stack[1]=7);
   if(active)NO_REPEAT(bad.turretMount.currentStack[1]=7);
  }
  NO_REPEAT(bad.critical.command_count=2);
  if(active){NO_REPEAT(bad.critical.command_count=1);}
  else{NO_REPEAT(bad.critical.commands[0].operation=1);NO_REPEAT(bad.critical.commands[0].state=7);}
#undef NO_REPEAT
  for(unsigned serial=8;serial<=9;serial++){
   assert(invoke()&&a->goal.assignment==serial&&a->mapPath.goal==serial&&!a->goal.changed);
   assert(cod1Sentients->defaults.cell0020==-96&&a->pathGraphReceipt==source.receipt);
   assert(a->defaults.pathWords[0x380/4]==prior.path6f4&&a->defaults.cell0774==49&&a->rawGoalCell07e4==98&&a->rawGoalCell078f);
   assert(a->defaults.pathWords[0x384/4]==((active==4||direct?1u:2u)<<16));
   if(active==3)assert(a->mapPath.timeout==level.time+250&&ActorMapTravelStop(a,level.time));
   if(active==5)assert(a->mapPath.timeout==level.time+(direct?450:400)&&ActorMapCombatStopped(a)&&
      a->avoidance77c.pair==(direct?1:2)&&a->avoidance77c.owner.slot==24&&
      a->avoidance778.owner.slot==(direct?lease.entity.slot:25)&&
      a->defaults.pathWords[0x388/4]==((direct?24u:25u)<<16));
   if(active==4)assert(a->mapPath.timeout==level.time-300&&ActorMapCombatStopped(a)&&
      a->avoidance77c.pair==1&&a->avoidance77c.owner.slot==24&&a->defaults.pathWords[0x388/4]==(24u<<16));
  }
  request.node.index=repeatNode=730;cod1Nodes[730].type=1;source.position[0]+=64;
  assert(invoke()&&a->mapPath.goal==9&&a->goal.assignment==10&&a->goal.changed);
  assert(!a->pathGraphReceipt&&!a->defaults.pathWords[0x380/4]);
  repeatNode=731;
 }
 memset(g_entities[lease.entity.slot].r.currentOrigin,0,12);
 puts("PASS repeated orders in state 8, travel and direct and inherited combat stops, 252 changed callbacks");
}
/* A fatal hit replaces 8 with SET 6. Only the matching node revision
 * passes to the pending death pose. The cover claim stays with EXIT1. */
static void lethalTravel(const cod1ActorRecord_t*owner){
 cod1ActorRecord_t a=*owner,before;
 a.mapPath.category=a.defaults.allocation.cell025c=7;
 assert(ActorMapChangedCombatTravelGoal(&a));
#define NO_DEATH_CARRY(change) do{cod1ActorRecord_t bad=a;change;before=bad; \
 ActorDamageExitTravel(&bad);assert(!memcmp(&before,&bad,sizeof(bad)));}while(0)
 NO_DEATH_CARRY(bad.goal.changed=0);NO_DEATH_CARRY(++bad.mapPath.replacement);
 NO_DEATH_CARRY(++bad.mapPath.frame);NO_DEATH_CARRY(bad.pathGraphReceipt=bad.goalGraphReceipt);
 NO_DEATH_CARRY(bad.defaults.pathWords[0x380/4]=1|(1u<<16));
 NO_DEATH_CARRY(++bad.combat.receipt);NO_DEATH_CARRY(++bad.scriptedController.actorSerial);
 NO_DEATH_CARRY(bad.turretMount.currentTop=0);NO_DEATH_CARRY(bad.critical.stack[1]=7);
 NO_DEATH_CARRY(bad.alive=0);NO_DEATH_CARRY(bad.goal.assigned=0);
#undef NO_DEATH_CARRY
 before=a;before.mapPath.goal=a.goal.assignment;before.mapPath.replacement=0;
 ActorDamageExitTravel(&a);
 assert(!memcmp(&before,&a,sizeof(a))&&!ActorMapChangedCombatTravelGoal(&a));
}
/* Two setgoalnode calls can run in one wake before EXIT8. A cover
 * claim and the selected gait survive both writes, but the path does not. */
static void repeatedCover(void){
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 for(int gait=2;gait<=3;gait++){
  C1PostinitPosition prior;
  cod1ActorLease_t enemy;
  cod1ActorGoalSnapshot_t next;
  preset(2,0,0,1);request.positional=0;released=0;
  a->alive=a->scriptedController.entered=1;
  a->serial=a->scriptedController.actorSerial=lease.serial;
  a->scriptedController.selectionSerial=13;a->scriptedController.timer28=100;
  a->scriptedController.lastSelectionFrame=a->mapPath.frame=29;
  a->scriptedController.currentSource=a->mapPath.source=gait;
  a->mapPath.goal=a->goal.assignment;
  a->defaults.allocation.cell025c=a->mapPath.category=1;
  a->defaults.allocation.cell0120=4;
  a->combat.receipt=source.receipt;a->combat.coverRoot=8;
  a->turretMount.claimedNode40=a->turretMount.currentTop=1;
  a->turretMount.currentStack[0]=a->critical.stack[0]=1;
  a->turretMount.currentStack[1]=COD1_CRITICAL_STATE;
  assert(Cod1ActorCriticalBegin(&a->critical,0)==COD1_CRITICAL_READ_LABEL);
  a->critical.command_count=0;
  /* The same order can also arrive before the approach is retired.
   * Keep the live route and cover claim, including the path cursor. */
  {
   const cod1ActorRecord_t actor=*a;
   const cod1SentientRecord_t sentient=*s;
   a->goal.assigned=1;a->goal.node=request.node;
   memcpy(a->goal.position,source.position,12);
   memcpy(s->rawGoal.position,source.position,12);
   a->defaults.pathWords[0x380/4]=2|(2u<<16);
   a->defaults.pathWords[0x384/4]=1u<<16;
   a->defaults.pathWords[0x388/4]=148u<<16;
   a->defaults.cell0774=level.time+800;
   assert(ActorGoalReadPosition(&lease,&prior,&enemy,0));
   next=a->goal;++next.assignment;
   assert(ActorMapRepeatTravelNode(a,&next,&prior,source.receipt));
#define NO_LIVE_COVER(change) do{cod1ActorRecord_t bad=*a;cod1ActorGoalSnapshot_t n=next; \
 C1PostinitPosition p=prior;change;assert(!ActorMapRepeatTravelNode(&bad,&n,&p,source.receipt));}while(0)
   NO_LIVE_COVER(p.node40=0);NO_LIVE_COVER(p.plannedBase=2);
   NO_LIVE_COVER(++n.node.generation);NO_LIVE_COVER(++n.node.index);
   NO_LIVE_COVER(++n.assignment);NO_LIVE_COVER(n.changed=1);NO_LIVE_COVER(++p.goal[0]);
   NO_LIVE_COVER(++bad.combat.receipt);NO_LIVE_COVER(bad.combat.coverRoot=0);
   NO_LIVE_COVER(bad.scriptedController.timer28=215);NO_LIVE_COVER(bad.critical.command_count=1);
   NO_LIVE_COVER(bad.turretMount.claimedNode40=0);NO_LIVE_COVER(bad.turretMount.mounted=1);
   NO_LIVE_COVER(bad.pathPlanning=1);NO_LIVE_COVER(bad.pathGraphReceipt=0);
   NO_LIVE_COVER(++bad.scriptedController.lastSelectionFrame);NO_LIVE_COVER(bad.mapPath.contact.serial=1);
   NO_LIVE_COVER(bad.mapPath.replacement=bad.goal.assignment);NO_LIVE_COVER(++p.path6f4);
   NO_LIVE_COVER(bad.mapPath.timeout=level.time+1);NO_LIVE_COVER(bad.avoidance77c.pair=1);
#undef NO_LIVE_COVER
   assert(invoke()&&a->goal.assignment==8&&!a->goal.changed&&a->mapPath.goal==8);
   assert(a->pathGraphReceipt==source.receipt&&ActorMapCombatMoving(a)&&!a->mapPath.replacement);
   assert(a->defaults.pathWords[0x380/4]==(2|(2u<<16))&&a->defaults.pathWords[0x384/4]==1u<<16);
   assert(a->defaults.pathWords[0x388/4]==148u<<16&&a->defaults.cell0774==level.time+800);
   assert(!released&&s->rawGoal.node0040==11&&s->claimGraph==source.receipt);
   *a=actor;*s=sentient;
  }
  assert(ActorMapCombatMoving(a)&&invoke());
  assert(a->mapPath.goal==7&&a->goal.assignment==8&&a->mapPath.replacement==8);
  lethalTravel(a);
  assert(a->goal.changed&&ActorMapChangedCombatTravelGoal(a)&&!ActorMapCombatMoving(a));
  assert(ActorGoalReadPosition(&lease,&prior,&enemy,0));
  next=a->goal;next.changed=0;++next.assignment;
  assert(ActorMapRepeatCoverGoal(a,&next,&prior,source.receipt));
  assert(!ActorMapRepeatTravelNode(a,&next,&prior,source.receipt));
#define NO_CARRY(change) do{cod1ActorRecord_t bad=*a;cod1ActorGoalSnapshot_t n=next; \
 C1PostinitPosition p=prior;change;assert(!ActorMapRepeatCoverGoal(&bad,&n,&p,source.receipt));}while(0)
  NO_CARRY(++n.node.generation);NO_CARRY(--n.node.index);NO_CARRY(++n.assignment);
  NO_CARRY(bad.mapPath.replacement=0);NO_CARRY(bad.goal.changed=0);
  NO_CARRY(p.node40=0);NO_CARRY(p.plannedBase=2);NO_CARRY(++p.goal[0]);
  NO_CARRY(++bad.goalGraphReceipt);NO_CARRY(++bad.combat.receipt);
  NO_CARRY(bad.critical.command_count=1);NO_CARRY(bad.scriptedController.timer28=215);
  NO_CARRY(bad.pathGraphReceipt=source.receipt);NO_CARRY(p.path6f4=1);
#undef NO_CARRY
  fault=28;assert(!invoke()&&a->goal.assignment==8&&a->mapPath.replacement==8);fault=0;
  assert(invoke()&&a->goal.assignment==9&&a->mapPath.replacement==9&&a->mapPath.goal==7);
  lethalTravel(a);
  assert(a->goal.changed&&ActorMapChangedCombatTravelGoal(a)&&!ActorMapCombatMoving(a));
  assert(!a->pathGraphReceipt&&!a->defaults.pathWords[0x380/4]&&a->defaults.pathWords[0x384/4]==(2u<<16));
  assert(!released&&s->rawGoal.node0040==11&&s->claimGraph==source.receipt&&s->defaults.cell0020==source.yaw);
 }
 puts("PASS repeated cover orders preserve the claim and hand off retired nodes on lethal EXIT8");
}
static void repeatedCoverStop(void){
 cod1ActorRecord_t*a=cod1Actors;
 for(int pair=0;pair<=1;pair++)for(int remaining=1;remaining<=500;remaining++){
  C1PostinitPosition prior;
  cod1ActorLease_t enemy;
  cod1ActorGoalSnapshot_t next;
  preset(2,0,0,1);request.positional=0;released=0;
  a->alive=a->scriptedController.entered=1;
  a->serial=a->scriptedController.actorSerial=lease.serial;
  a->scriptedController.selectionSerial=13;a->scriptedController.timer28=100;
  a->scriptedController.lastSelectionFrame=a->mapPath.frame=29;
  a->scriptedController.currentSource=a->mapPath.source=1;
  a->mapPath.goal=a->goal.assignment;
  a->defaults.allocation.cell025c=a->mapPath.category=7;
  a->defaults.allocation.cell0120=4;
  a->combat.receipt=source.receipt;a->combat.coverRoot=8;
  a->turretMount.claimedNode40=1;
  a->turretMount.currentStack[0]=a->critical.stack[0]=1;
  a->mapPath.timeout=level.time+remaining;
  a->mapPath.singleWait=!pair;a->avoidance77c.pair=pair;a->avoidance77c.owner.slot=pair?24:0;
  a->defaults.pathWords[0x388/4]=2047u<<16;
  assert(ActorMapCombatStopped(a)&&invoke());
  assert(a->mapPath.goal==7&&a->goal.assignment==8&&a->mapPath.replacement==8);
  assert(ActorMapGoalReplaced(a)&&ActorMapCombatStopped(a));
  assert(ActorGoalReadPosition(&lease,&prior,&enemy,0));
  next=a->goal;next.changed=0;++next.assignment;
  assert(ActorMapRepeatCoverGoal(a,&next,&prior,source.receipt));
  assert(!ActorMapRepeatTravelNode(a,&next,&prior,source.receipt));
#define NO_STOP_CARRY(change) do{cod1ActorRecord_t bad=*a;cod1ActorGoalSnapshot_t n=next; \
 C1PostinitPosition p=prior;change;assert(!ActorMapRepeatCoverGoal(&bad,&n,&p,source.receipt));}while(0)
  NO_STOP_CARRY(++n.node.generation);NO_STOP_CARRY(--n.node.index);NO_STOP_CARRY(++n.assignment);
  NO_STOP_CARRY(bad.mapPath.replacement=0);NO_STOP_CARRY(bad.goal.changed=0);
  NO_STOP_CARRY(p.node40=0);NO_STOP_CARRY(p.plannedBase=2);NO_STOP_CARRY(++p.goal[0]);
  NO_STOP_CARRY(++bad.goalGraphReceipt);NO_STOP_CARRY(++bad.combat.receipt);
  NO_STOP_CARRY(bad.critical.command_count=1);NO_STOP_CARRY(bad.scriptedController.timer28=215);
  NO_STOP_CARRY(bad.critical.top=1);NO_STOP_CARRY(bad.turretMount.currentTop=1);
  NO_STOP_CARRY(bad.pathGraphReceipt=source.receipt);NO_STOP_CARRY(p.path6f4=1);
  NO_STOP_CARRY(++bad.mapPath.frame);NO_STOP_CARRY(++bad.scriptedController.actorSerial);
  NO_STOP_CARRY(bad.mapPath.timeout=level.time);NO_STOP_CARRY(bad.mapPath.timeout=level.time+501);
  NO_STOP_CARRY(bad.avoidance77c.pair=-1);NO_STOP_CARRY(bad.avoidance77c.pair=!pair);
  NO_STOP_CARRY(bad.avoidance77c.pair=2);NO_STOP_CARRY(bad.mapPath.singleWait=2);
  NO_STOP_CARRY(bad.mapPath.singleWait=pair);NO_STOP_CARRY(bad.mapPath.contact.serial=1);
  NO_STOP_CARRY(bad.defaults.cell0774=1);NO_STOP_CARRY(bad.mapPath.source=3);
  NO_STOP_CARRY(bad.scriptedController.currentSource=3);NO_STOP_CARRY(bad.mapPath.goal=8);
#undef NO_STOP_CARRY
  for(int order=9;order<=11;order++){
   assert(invoke()&&a->goal.assignment==order&&a->mapPath.replacement==order);
   assert(a->mapPath.goal==7&&ActorMapGoalReplaced(a)&&ActorMapCombatStopped(a));
   assert(!a->pathGraphReceipt&&!a->defaults.pathWords[0x380/4]);
   assert(a->mapPath.timeout==level.time+remaining&&a->avoidance77c.pair==pair&&a->mapPath.singleWait==!pair);
   assert(!released&&cod1Sentients->rawGoal.node0040==11&&cod1Sentients->claimGraph==source.receipt);
  }
 }
 puts("PASS 1000 direct and released cover STOP deadlines, repeated node orders and stale owners");
}
static void pushedGoals(void){
 cod1ActorRecord_t*a=cod1Actors;
 cod1Nodes[731].type=1;
 for(unsigned cursor=1;cursor<=32;cursor++)for(int target=0;target<2;target++)
 for(int turn=1;turn<=3;turn+=2)for(int moving=0;moving<2;moving++){
  preset(turn,0,0,0);
  a->defaults.pathWords[0x384/4]=cursor<<16;
  if(moving)a->defaults.pathWords[0x380/4]=32|(32<<16);
  request.positional=target;request.position[0]=33;
  int ok=target?vectorInvoke():invoke();
  assert(ok==(turn==1&&!moving&&cursor<32));
  assert(a->defaults.pathWords[0x384/4]==cursor<<16);
  assert(a->goal.assignment==(ok?8:7)&&!a->pathGraphReceipt);
  if(ok)assert(a->goal.assigned==!target&&a->positionAssignment==(target?8:0));
 }
 puts("PASS 256 scripted and initial goal edits with retained cursor, stale count and bounds");
}
static void retargetRun(void){
 cod1ActorRecord_t*a=cod1Actors;
 for(int stale=0;stale<=10;stale++){
  preset(2,0,0,0);
  a->mapPath.goal=7;a->mapPath.category=1;
  a->mapPath.source=a->scriptedController.currentSource=2;
  a->mapPath.frame=a->scriptedController.lastSelectionFrame=27;
  a->scriptedController.selectionSerial=6;
  a->scriptedController.entered=1;
  a->scriptedController.actorSerial=a->serial=21;
  a->positionRunSelection=3;
  request.position[0]=5;
  switch(stale){
   case 1:a->scriptedController.lastSelectionFrame--;break;
   case 2:a->scriptedController.actorSerial++;break;
   case 3:a->scriptedController.currentSource=3;break;
   case 4:a->mapPath.source=1;break;
   case 5:a->mapPath.category=7;break;
   case 6:a->scriptedController.selectionSerial=UINT64_MAX;break;
   case 7:a->mapPath.goal--;break;
   case 8:a->scriptedController.entered=0;break;
   case 9:a->scriptedController.invalid=1;break;
   case 10:request.position[0]=14;break;
  }
  assert(vectorInvoke()&&a->goal.assignment==8&&a->positionAssignment==8);
  assert(a->positionRunSelection==(stale?0:6));
  if(!stale){
   request.positional=0;request.now_ms=level.time+=50;
   assert(invoke()&&a->goal.assigned&&!a->positionRunSelection&&!a->positionAssignment);
  }
 }
}
static void vectorGoals(void){
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 int good=0,bad=0;
 for(int turn=1;turn<=3;turn++)for(int state=0;state<3;state++)
 for(int anchor=0;anchor<=(state!=0);anchor++)for(int claim=0;claim<=(turn==2);claim++){
  preset(turn,state,anchor,claim);
  assert(vectorInvoke()&&!a->goal.assigned&&a->positionAssignment==8&&a->goal.assignment==8);
  assert(!a->goal.changed&&s->defaults.cell0020==-1&&!signbit(s->rawGoal.position[1]));
  assert(s->followPending==(state==1)&&!!s->rawGoal.node004c==(state==2)&&!!s->followSerial==!!state);
  assert((turn==2)==!!a->pathGraphReceipt&&a->defaults.cell0774==49&&a->rawGoalCell07e4==98);
  request.position[0]=5;request.now_ms=level.time+=50;
  assert(vectorInvoke()&&!a->goal.assigned&&a->positionAssignment==9&&a->goal.assignment==9);
  assert(a->goal.changed&&a->goalGraphReceipt==source.receipt&&a->initialGoalAssignment==(turn==3?9:0));
  assert(!a->pathGraphReceipt&&!a->defaults.pathWords[0x380/4]&&!a->defaults.cell0774&&!a->rawGoalCell07e4);
  assert(a->defaults.pathWords[0x384/4]==(turn==2?2<<16:0)&&a->rawGoalCell078f==1);
  assert(!memcmp(s->rawGoal.position,a->goal.position,12)&&!memcmp(s->rawGoal.position,request.position,12));
  assert(!s->followSerial&&!s->followPending&&!s->rawGoal.entityGoal.epoch&&!s->rawGoal.node004c);
  assert(!!s->chainGraph==anchor&&!!s->node0044==anchor&&s->followTime==3700);
  assert((s->rawGoal.node0040==11)==claim&&!!s->claimGraph==claim);
  good+=2;
  if(claim)continue;
  request.positional=0;request.now_ms=level.time+=50;
  assert(invoke()&&a->goal.assigned&&a->goal.assignment==10&&!a->positionAssignment);
  good++;
 }
 preset(2,2,1,1);
 s->rawGoal.node0040=31;
 assert(vectorInvoke()&&!released&&s->rawGoal.node0040==31);
 request.position[0]=5;assert(vectorInvoke()&&released==1&&!s->claimGraph&&!s->rawGoal.node0040);
 assert(s->node0044==8&&s->chainGraph==source.receipt&&!s->followSerial&&!s->rawGoal.node004c);
 good+=2;
 for(int n=0;n<23;n++){
  preset(2,2,1,1);
  request.position[0]=5;
  switch(n){
  case 0: request.now_ms++;break;
  case 1: a->goal.assignment=UINT64_MAX;break;
  case 2: s->followSerial++;break;
  case 3: s->chainGraph++;break;
  case 4: s->claimGraph++;break;
  case 5: fault=5;break;
  case 6: fault=7;break;
  case 7: fault=8;break;
  case 8: fault=22;break;
  case 9: fault=23;break;
  case 10: fault=24;break;
  case 11: fault=25;break;
  case 12: fault=26;break;
  case 13: fault=27;break;
  case 14: s->followPending=1;break;
  case 15: a->defaults.pathWords[0x384/4]=5<<16;break;
  case 16: a->pathPlanning=1;break;
  case 17: request.position[2]=NAN;break;
  case 18: a->motion.busy=1;break;
  case 19: a->goalGraphReceipt++;break;
  case 20: a->positionPostinit=0;break;
  case 21: fault=28;break;
  case 22: s->rawGoal.node0040=31;fault=29;break;
  }
  assert(!vectorInvoke()&&!a->positionAssignment&&a->pathGraphReceipt==source.receipt);
  assert(released==1&&s->claimGraph==source.receipt+(n==4)&&s->rawGoal.node0040==(fault==29?31:11));
  assert(a->goal.position[0]==14&&s->rawGoal.position[0]==14&&s->rawGoal.node004c==31);
  assert(s->defaults.cell0020==40&&a->defaults.pathWords[0x380/4]==(3|(5<<16)));
  bad++;
 }
 printf("PASS %d script position, retained path and node transitions, %d invalid snapshots\n",good,bad);
}
static void nodeFromFollow(void){
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 int count=0;
 for(int phase=1;phase<=3;phase++)for(int state=0;state<3;state++)
 for(int claim=0;claim<=(phase==2?2:0);claim++)for(int same=0;same<2;same++){
  preset(phase,state,1,claim);
  released=0;request.positional=0;
  if(claim==2)s->rawGoal.node0040=31;
  if(same)memcpy(source.position,s->rawGoal.position,12);
  assert(invoke()&&a->goal.assignment==8&&a->goalGraphReceipt==source.receipt);
  assert(a->initialGoalAssignment==(phase==3?8:0));
  assert(s->defaults.cell0020==127&&!memcmp(s->rawGoal.position,source.position,12));
  assert(a->goal.assigned==!(state&&same)&&a->positionAssignment==(state&&same?8:0));
  assert(!memcmp(a->goal.position,s->rawGoal.position,12));
  assert(!!s->followSerial==(state&&same)&&!!s->rawGoal.entityGoal.epoch==(state&&same));
  assert(!!s->rawGoal.node004c==(state==2&&same)&&s->followPending==(state==1&&same));
  assert(!state||s->node0044==8&&s->chainGraph==source.receipt&&s->followTime==3700);
  assert(released==(claim==2&&state==2&&!same));
  assert(!!s->rawGoal.node0040==(claim&&!released)&&!!s->claimGraph==!!s->rawGoal.node0040);
  assert(!!a->pathGraphReceipt==(phase==2&&same)&&!!a->defaults.cell0774==same);
  count++;
 }
 for(int base=1;base<=11;base++)for(int top=0;top<=1;top++)for(int same=0;same<=1;same++){
  preset(2,2,1,1);request.positional=0;released=0;s->rawGoal.node0040=31;
  a->critical.stack[0]=base;a->critical.stack[1]=8;a->critical.top=top;
  if(same)memcpy(source.position,s->rawGoal.position,12);
  assert(invoke()&&released==(!same&&base!=1&&base!=5));
  assert(s->rawGoal.node0040==(released?0:31)&&!!s->claimGraph==!released);
  assert(!!s->rawGoal.node004c==same&&!!s->followSerial==same);
  count++;
 }
 for(int n=0;n<12;n++){
  static const int errors[]={7,8,9,10,14,24,25,28,29,30,31,32};
  preset(2,2,1,1);request.positional=0;released=0;
  s->rawGoal.node0040=31;fault=errors[n];
  assert(!invoke()&&!released&&s->rawGoal.node0040==31&&s->rawGoal.node004c==31);
  assert(a->goal.assignment==7&&a->pathGraphReceipt==source.receipt&&s->followSerial==13);
  assert(s->defaults.cell0020==40&&a->defaults.pathWords[0x380/4]==(3|(5<<16)));
 }
 printf("PASS %d node, claim and follow transitions with 12 invalid reads\n",count);
}
static void currentPosition(void){
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 const int rejected[]={5,7,8,22,23,26,27,32,33};
 for(int placed=0;placed<=1;placed++)for(int same=0;same<=1;same++){
  for(unsigned k=0;k<=sizeof(rejected)/sizeof(*rejected);k++){
   reset(k);mode=3;request.positional=1;
   a->positionPostinit=a->targetAttempted=1;
   a->placedTargetApplied=placed;a->dynamicTargetApplied=!placed;
   a->spatial.linked=g_entities[lease.entity.slot].r.linked=1;
   a->rawGoalCell078f=1;s->defaults.cell0020=180;
   request.position[0]=47;request.position[1]=-16958;request.position[2]=40.125f;
   memcpy(a->nativeData.entity.origin,request.position,12);
   memcpy(g_entities[lease.entity.slot].r.currentOrigin,request.position,12);
   if(same)memcpy(s->rawGoal.position,request.position,12);
   if(k){
    fault=rejected[k-1];
    assert(!vectorInvoke()&&!a->stationaryGoal&&!a->goal.assignment&&!a->goalGraphReceipt);
    assert(!a->initialGoalAssignment&&!a->positionAssignment&&s->defaults.cell0020==180);
   }else{
    assert(vectorInvoke()&&!a->stationaryGoal&&!a->goal.assigned&&a->goal.assignment==1);
    assert(a->initialGoalAssignment==1&&a->positionAssignment==1&&a->goalGraphReceipt==source.receipt);
    assert(!memcmp(a->goal.position,request.position,12)&&!memcmp(s->rawGoal.position,request.position,12));
    assert(s->defaults.cell0020==-1&&a->rawGoalCell078f&&a->goal.changed==!same);
    assert(a->defaults.cell0774==(same?49:0)&&a->rawGoalCell07e4==(same?98:0));
    assert(vectorInvoke()&&a->initialGoalAssignment==2&&a->positionAssignment==2&&!a->goal.changed);
   }
  }
 }
 reset(0);mode=0;request.positional=1;
 a->spatial.linked=g_entities[lease.entity.slot].r.linked=1;
 memset(g_entities[lease.entity.slot].r.currentOrigin,0,12);
 assert(vectorInvoke()&&a->stationaryGoal&&a->stationaryGoalTick==level.time);
 assert(!a->initialGoalAssignment&&!a->positionAssignment&&!a->goalGraphReceipt);
 puts("PASS 4 placed and dynamic self.origin cases, repeat, 36 changed owners and legacy stationary dispatch");
}
static void deathNode(void){
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 C1FaceFrame*f=cod1FaceFrames;
 mode=2;
 for(int scripted=0;scripted<2;scripted++)for(int i=1;i<=2;++i)for(int tick=0;tick<2;tick++){
  reset(5);level.previousTime=level.time-50;
  a->alive=0;a->spatial.linked=1;s->defaults.team=i;
  a->goal.assignment=a->mapPath.goal=1;a->goalGraphReceipt=source.receipt;
  a->turretMount.currentStack[0]=a->critical.stack[0]=6;
  a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_DEATH;
  a->scriptedController.timer28=400;a->scriptedController.entered=1;
  a->scriptedController.selectionSerial=1;a->scriptedController.actorSerial=lease.serial;
  if(scripted){
   /* The first position was written between two scripted clips.
    * A group order arrives after the death MAIN replaced the last clip. */
   a->spawnCompletion.operation=20;a->spawnCompletion.serial=lease.serial;
   a->positionAssignment=1;a->goal.changed=1;
   a->positionPostinit=a->targetAttempted=a->dynamicTargetApplied=1;
   a->mapPath.deathSelection=4;a->mapPath.deathFrom=4;a->mapPath.deathGoal=1;
   a->scriptedController.selectionSerial=5;
  }
  *f=(C1FaceFrame){0};f->identity=8;f->done=1;f->tick=tick?level.time:level.previousTime;
  f->frame=a->mapPath.frame=a->scriptedController.lastSelectionFrame=202;
  cod1ActorRecord_t before=*a,expected=*a;
  cod1SentientRecord_t prior=*s;
  memcpy(expected.goal.position,source.position,12);
  expected.defaults.cell0774=expected.rawGoalCell07e4=0;
  assert(invoke()&&nodeCount==2&&readCount==1&&currentCalls==4);
  assert(!memcmp(a,&expected,sizeof(*a))&&!memcmp(s->rawGoal.position,source.position,12));
  assert(s->defaults.cell0020==source.yaw&&ActorMapDeathSource(a)&&ActorMapUnroutedDeath(a)==!scripted);
  assert(invoke()&&!memcmp(a,&expected,sizeof(*a)));
  request.positional=1;assert(!vectorInvoke());request.positional=0;
  *a=before;*s=prior;
#define BAD_DEATH(expr) do{expr;assert(!invoke()&&!a->goal.assigned&&a->goal.assignment==1);*a=before;*s=prior;}while(0)
  BAD_DEATH(a->scriptedController.timer28=401);BAD_DEATH(a->scriptedController.actorSerial++);
  BAD_DEATH(a->scriptedController.selectionSerial++);BAD_DEATH(a->scriptedController.lastSelectionFrame++);
  BAD_DEATH(a->mapPath.deathSelection++);BAD_DEATH(a->mapPath.contact.serial++);
  BAD_DEATH(a->mapPath.goal++);BAD_DEATH(a->critical.command_count++);
  BAD_DEATH(a->combat.active=1);BAD_DEATH(a->motion.active=1);
  BAD_DEATH(a->spatial.linked=0);BAD_DEATH(a->turretMount.mounted=1);
  BAD_DEATH(a->goalGraphReceipt++);BAD_DEATH(a->pathGraphReceipt++);
  BAD_DEATH(a->defaults.pathWords[0x380/4]=0x10000);BAD_DEATH(a->positionAssignment++);
  BAD_DEATH(a->initialGoalAssignment++);BAD_DEATH(a->mapPath.deathGoal++);
  BAD_DEATH(a->mapPath.deathFrom=3);BAD_DEATH(a->pathPlanning=1);
  BAD_DEATH(a->combat.receipt=1);BAD_DEATH(a->turretMount.claimedNode40=1);
  BAD_DEATH(a->combat.enemy.epoch=71);
  if(scripted){
   BAD_DEATH(a->spawnCompletion.operation=0);BAD_DEATH(a->spawnCompletion.serial++);
   BAD_DEATH(a->placedTargetApplied=1);BAD_DEATH(a->dynamicTargetApplied=0);
   BAD_DEATH(a->mapPath.deathSelection=UINT64_MAX);BAD_DEATH(a->positionAssignment=0);
  }
  BAD_DEATH(s->defaults.team=4);BAD_DEATH(s->rawGoal.node0040=1);
  BAD_DEATH(s->followSerial=13);BAD_DEATH(s->rawGoal.entityGoal.epoch=71);
  BAD_DEATH(f->suppressed=1);f->suppressed=0;
  BAD_DEATH(f->tick--);f->tick++;
  BAD_DEATH(cod1MapTrees.projection[0].queued.selection=1);cod1MapTrees.projection[0].queued.selection=0;
  for(int bad=1;bad<=12;bad++){fault=bad;BAD_DEATH((void)0);}
#undef BAD_DEATH
 }
 puts("PASS delayed node orders keep the first death MAIN after INIT and scripted playback");
}
int main(void){
 cod1Nodes[731].type=1;
 deathNode();
 firstTravelNode();repeatedCustom();repeatedTravel();repeatedCover();repeatedCoverStop();pushedGoals();
 retargetRun();vectorGoals();nodeFromFollow();currentPosition();
 int count=0,rejected=0;
 {
  char tiny[4]={0,0,0,42};
  reset(0);
  assert(!ActorGoalFailure(&request,NULL,123,"test")&&!ActorGoalFailure(&request,tiny,0,"test"));
  assert(!tiny[0]&&!ActorGoalFailure(&request,tiny,3,"test")&&!strcmp(tiny,"ac")&&tiny[3]==42);
 }
 for(int n=0;n<64;n++)for(mode=1;mode<=3;mode++)for(int kind=1;kind<=17;kind++){
  cod1Nodes[731].type=kind;
  reset(n);
  cod1Actors->scriptedController.currentSource=4;
  cod1Actors->scriptedController.selectionSerial=13;
  assert(invoke()&&nodeCount==2&&readCount==1&&currentCalls==4);
  assert(cod1Actors->firstScriptedNodeSelection==(mode==1?13:0));
  assert(cod1Actors->goal.assigned&&cod1Actors->goal.assignment==1&&cod1Actors->goal.changed);
  assert(!memcmp(&request.node,&cod1Actors->goal.node,sizeof(request.node)));
  assert(!memcmp(source.position,cod1Actors->goal.position,12)&&!memcmp(source.position,cod1Sentients->rawGoal.position,12));
  assert(cod1Actors->initialGoalAssignment==(mode==3?1:0)&&cod1Actors->goalGraphReceipt==source.receipt);
  assert(cod1Sentients->defaults.cell0020==127&&!cod1Sentients->rawGoal.node0040);
  assert(!cod1Actors->defaults.cell0774&&!cod1Actors->rawGoalCell07e4);
  source.yaw=-96;cod1Actors->defaults.cell0774=65;currentCalls=0;
  assert(invoke()&&cod1Actors->goal.assignment==2&&!cod1Actors->goal.changed);
  assert(!cod1Actors->firstScriptedNodeSelection);
  assert(cod1Sentients->defaults.cell0020==-96&&cod1Actors->defaults.cell0774==65);
  assert(cod1Actors->initialGoalAssignment==(mode==3?2:0));
  source.receipt++;assert(!invoke()&&cod1Actors->goal.assignment==2);count+=2;
  if(mode==3){
   cod1Actors->spatial.linked=g_entities[lease.entity.slot].r.linked=1;
   request.positional=1;
   cod1Actors->positionPostinit=cod1Actors->targetAttempted=cod1Actors->placedTargetApplied=1;
   assert(!vectorInvoke()&&cod1Actors->goal.assignment==2&&cod1Actors->goal.assigned);
   source.receipt--;
   assert(vectorInvoke()&&!cod1Actors->stationaryGoal&&cod1Actors->initialGoalAssignment==3);
   assert(cod1Actors->goal.assignment==3&&!cod1Actors->goal.assigned&&cod1Actors->positionAssignment==3);
   assert(cod1Actors->goalGraphReceipt==source.receipt&&!memcmp(request.position,cod1Sentients->rawGoal.position,12));
   request.positional=0;request.now_ms=level.time+=50;
   assert(invoke()&&!cod1Actors->stationaryGoal&&cod1Actors->initialGoalAssignment==4);
   assert(cod1Actors->goal.assignment==4&&cod1Actors->goalGraphReceipt==source.receipt);
   assert(!memcmp(source.position,cod1Sentients->rawGoal.position,12));
  }
  for(int bad=1;bad<=21;bad++){
   reset(n);fault=bad;
   if(bad==21)cod1Actors->stationaryGoal=1;
   assert(!invoke()&&!cod1Actors->goal.assigned&&!cod1Actors->goal.assignment);
   assert(!cod1Actors->initialGoalAssignment&&!cod1Actors->goalGraphReceipt);
   assert(cod1Sentients->rawGoal.position[0]==0&&cod1Actors->rawGoalCell07e4==98);
   rejected++;
  }
 }
 /* After a passenger unlinks from a pending replacement, only the first
  * node is an initial goal. Other commands need a new controller owner. */
 mode=4;
 for(int kind=1;kind<=17;kind++){
  cod1Nodes[731].type=kind;reset(1);
  assert(invoke()&&cod1Actors->goal.assigned&&cod1Actors->initialGoalAssignment==1);
  assert(cod1Actors->goalGraphReceipt==source.receipt&&!invoke()&&cod1Actors->goal.assignment==1);
  reset(1);fault=7;
  assert(!invoke()&&!cod1Actors->goal.assignment&&!cod1Actors->initialGoalAssignment);
  reset(1);request.positional=1;assert(!vectorInvoke()&&!cod1Actors->goal.assignment);
 }
 puts("PASS 17 detached node orders, expired receipts, duplicate assignments and vector exclusions");
 /* Even a repeated explicit order needs a live publication. Invalid
  * authored classes cannot replace the Actor or Sentient destination. */
 for(mode=1;mode<=3;mode++)for(int kind=0;kind<=18;kind++){
  reset(1);cod1Nodes[731].type=1;
  assert(invoke());
  const cod1ActorRecord_t saved=*cod1Actors;
  const cod1SentientRecord_t owner=*cod1Sentients;
  cod1Nodes[731].type=kind;
  if(kind>0&&kind<=17)source.receipt=0;
  source.position[1]+=10;
  assert(!invoke()&&!memcmp(&saved,cod1Actors,sizeof(saved))&&!memcmp(&owner,cod1Sentients,sizeof(owner)));
 }
 printf("PASS 57 missing receipts and invalid authored classes leave both owners unchanged\n");
 printf("PASS 1088 setgoalnode to self.origin and back, retaining graph and assignment order\n");
 printf("PASS %d GAME node commits and repeat positions, %d failed or changed callbacks rejected\n",count,rejected);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    base = ROOT / "src/game"
    overlay = ROOT / "tools/source-revisions/campaign/src/game"
    rel = "gsc_host/g_cod1_actor_goal.inc"
    goal = ((overlay / rel) if (overlay / rel).is_file() else (base / rel)).read_text(encoding="utf-8")
    locomotion = (overlay / "gsc_host/g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    step = (base / "gsc_host/g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
    ready = (base / "gsc_host/g_cod1_actor_map_ready.inc").read_text(encoding="utf-8")
    damage = (base / "gsc_host/g_cod1_actor_damage_finish.inc").read_text(encoding="utf-8")
    def get(source, name):
        start = source.index(("static void " if name in ("ActorGoalPublishPosition", "ActorGoalReleasePoint", "ActorDamageExitTravel") else "static int ") + name + "(")
        return source[start:source.index("\n}", start) + 2]
    methods = "\n".join(get(locomotion, name) for name in (
        "ActorMapCriticalStopOwner", "ActorMapStopGait", "ActorMapStopShape",
        "ActorMapCoverTravel", "ActorMapCombatTravel", "ActorMapRetainedStop", "ActorMapCombatStopped", "ActorMapCombatGaitSelection",
        "ActorMapCombatMoving", "ActorMapGoalReplaced", "ActorMapChangedTravelOwner",
        "ActorMapChangedCombatTravelOwner", "ActorMapChangedCombatTravelGoal"))
    methods += "\n" + get(step, "ActorMapTravelStop")
    methods += "\n" + get(locomotion, "ActorMapUnroutedDeath")
    methods += "\n" + get(ready, "ActorMapDeathBlendLease") + "\n" + get(ready, "ActorMapDeathNodeCapture")
    methods += "\n" + get(damage, "ActorDamageExitTravel")
    methods += "\n" + "\n".join(get(goal, name) for name in (
        "ActorGoalReadPosition", "ActorGoalPositionBound", "ActorGoalPosition", "ActorGoalSetStationary", "ActorGoalFailure", "ActorGoalPublishPosition", "ActorGoalReleasePoint", "ActorMapSetDestination",
        "ActorMapSameNode", "ActorMapSameTravelNode", "ActorMapRepeatCustomNode", "ActorMapRepeatCoverGoal", "ActorMapRepeatTravelNode", "ActorGoalInvoke"))
    graph = (overlay / "g_cod1_node_registry.inc").read_text(encoding="utf-8")
    start = graph.index("cod1NodeGoalSource_t G_Cod1NodeActorGoalSource(")
    types = graph[graph.index("static const char *const cod1NodeClasses"):graph.index("static const char *const cod1NodeTypes")]
    node = types + graph[start:graph.index("\n}", start) + 2]
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        (Path(work) / "goal.c").write_text(FIXTURE.replace("@NODE@", node).replace("@METHODS@", methods), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise", *flags,
                        "/I" + str(overlay), "/I" + str(base), "/I" + str(base / "cod1_gsc"), "goal.c", "/Fe:goal.exe"], cwd=work, check=True)
        subprocess.run([str(Path(work) / "goal.exe")], cwd=work, check=True)


if __name__ == "__main__":
    main()
