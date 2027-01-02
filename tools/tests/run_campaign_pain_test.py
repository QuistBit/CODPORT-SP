"""Run pain and traversal on the controller queue with counted script, route and sight services."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
HOST = ROOT / "src/game/gsc_host"
CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "bg_cod1_actor_stop14.h"
#include "cod1_actor_perception14.h"
typedef struct {unsigned next;float direction[10][2];} C1PathHeading;
#include "g_cod1_actor_critical_core.h"
#include "g_cod1_actor_state_consumer_core.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
enum { COD1_ACTOR_CAPACITY=1, COD1_SENTIENT_CAPACITY=1 };
typedef struct {uint64_t cache,entry;} GscNodeScriptRef;
typedef struct {uint64_t receipt,sessionId;GscNodeScriptRef script;unsigned beginPhysical,endPhysical;} cod1NegotiationPair_t;
static struct {uint64_t id;} cod1GenericMapOwner={3};
typedef struct { unsigned slot; uint64_t epoch; } GscEntityRef;
typedef struct { unsigned actorIndex,sentientIndex; uint64_t serial; GscEntityRef entity; } cod1ActorLease_t;
typedef struct {
 int timer28,timer2c,timer34,base_entered_ms,painEnteredMs,criticalEnteredMs;
 uint16_t painHeldNode;
 int lastCategory258,requestedCategory260,requestedClass269,force250,currentSource,resumed4;
 uint64_t selectionSerial,revision,lastSelectionFrame,actorSerial;
 int entered,invalid,nativeClass268;
} cod1ActorScriptedController_t;
typedef struct {
 struct {int currentTop,currentStack[COD1_CRITICAL_STACK_CAPACITY],claimedNode40,mounted;}turretMount;
 cod1ActorCriticalState_t critical;
 struct {struct {int defaultsightlatency,cell0120,cell024c,cell025c,cell0134;}allocation;unsigned char pathWords[C1PF_BYTES];int cell0774;}defaults;
 struct {int active,coverRoot,attempt;uint64_t receipt;GscEntityRef enemy;}combat;
 struct {cod1ActorLease_t contact;uint64_t frame,goal,replacement;int kind,category,source,timeout,singleWait;
  struct {uint64_t selection,frame;unsigned mode;int source;}motionReturn;
 }mapPath;
 struct {int assigned,changed;uint64_t assignment;}goal;
 int pathPlanning,alive,pair,nativeMode264;unsigned sentientIndex;
 struct {int busy;}grenadePreparation;
 uint64_t serial;
 struct {cod1NegotiationPair_t edge;uint64_t serial,goal,frame,ending;int replacedCritical;}mapTraverse;
 struct {struct {float origin[3];unsigned nativeEntityFlags;} entity;
  struct {float lookPitch,lookYaw,pitch,yaw,yawCopy;} orientation;struct {unsigned zeroCells[6];}actor;} nativeData;
 struct {int active;struct {int turnNext,turnCount;float turnDirections[10][2];}route;}motion;
 unsigned orientWord130,orientAngles138[3];
 uint64_t pathGraphReceipt,goalGraphReceipt,positionAssignment,positionRunSelection,damageWorldEpoch,damageReportedEpoch;
 struct {uint64_t serial;GscEntityRef owner;}damageAttacker,avoidance77c;
 cod1ActorScriptedController_t scriptedController;
}cod1ActorRecord_t;
typedef struct {int enemyKnown;GscEntityRef enemy;struct {unsigned node0040;}rawGoal;uint64_t claimGraph;}cod1SentientRecord_t;
typedef struct {int now;uint64_t generation;} C1MCRequest;
typedef struct {cod1ActorLease_t lease;} C1MCPrepared;
typedef struct {struct {C1MCPrepared owner;const C1MCRequest*q;}clock;C1MCRequest request;C1MCPrepared*borrowed;} C1MapPoseCall;
typedef struct {uint64_t selection_serial,task_serial,main_receipt;} GscActorControllerPrefixRun;
typedef struct {C1MapPoseCall frame;cod1ActorRecord_t actor;cod1SentientRecord_t sentient;
 uint64_t traverseSelection;int traverseSource;
 uint64_t customSelection;
 const GscActorControllerPrefixRun*returned;GscActorControllerPrefixRun completion;
} C1MapPathOperation;
typedef struct {int state;}GscSession;
typedef struct {int ok;char error[80];}GscLocomotionMainResult;
typedef struct {GscEntityRef owner;uint64_t serial;void(*current)(void);}GscEntityExecutionCertificate;
typedef struct {int kind;float position[3],yaw;}C1AC14Node;
static int C1AC14Valid(const C1AC14Node*n){return n->kind==1;}
static int ActorQuantizeAngle(float angle,float*out){*out=angle;return 1;}
typedef struct {unsigned count;}C1ImpactNotice;
static cod1ActorRecord_t cod1Actors[1];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static struct {struct {float currentOrigin[3];int linked;}r;}g_entities[2];
static struct {int time;}level;
static struct {int integer;}g_debugMove;
static GscSession scene;
static C1MapPathOperation operation;
static int query,notice,pain,sight,claim,attempt,live,fail,visible;
#define G_Printf printf
#define Q_strncpyz(a,b,n) snprintf(a,n,"%s",b)
static void ActorInheritedCertificate(void){}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return a->epoch==b->epoch&&a->slot==b->slot;}
static int ActorLeaseValid(const cod1ActorLease_t*l){return l&&l->serial==43&&!l->actorIndex;}
static int ActorMapPathOwner(C1MapPathOperation*p){return p==&operation&&p->frame.request.now==level.time;}
static int ActorCoverBinding(const cod1ActorRecord_t*a){
 return !a->sentientIndex&&a->turretMount.claimedNode40&&cod1Sentients->rawGoal.node0040!=0&&
        cod1Sentients->claimGraph==a->goalGraphReceipt;
}
static int ActorImpactAudience(const cod1ActorLease_t*l,int n,int value,C1ImpactNotice*p){
 assert(ActorLeaseValid(l)&&value==1&&n==level.time);
 p->count=1;return fail!=2;
}
static void ActorImpactRelay(const C1ImpactNotice*p){assert(p->count==1);++notice;}
static int ActorClaimRead(const cod1ActorLease_t*l,int n,C1AC14Node*out){
 assert(ActorLeaseValid(l)&&cod1Sentients->rawGoal.node0040==142&&n==level.time);
 memset(out,0,sizeof(*out));out->kind=1;out->yaw=90;return fail!=5;
}
static int ActorClaimChange(const cod1ActorLease_t*l,int n,const C1AC14Node*node){
 assert(node==NULL&&cod1Sentients->rawGoal.node0040==142);
 if(fail==4)return 0;
 ++claim;cod1Sentients->rawGoal.node0040=0;cod1Sentients->claimGraph=0;
 cod1Actors->turretMount.claimedNode40=0;return 1;
}
static int ActorMapOrdinaryStack(const cod1ActorRecord_t*);
static int ActorMapControllerStack(const cod1ActorRecord_t*);
static int dispatches,stale;
static int ActorMapContactDispatch(const cod1ActorLease_t*l,cod1ActorRecord_t*a,int now){
 assert(ActorLeaseValid(l)&&a==cod1Actors&&now==level.time);
 assert(a->turretMount.currentTop==1&&(a->turretMount.currentStack[1]==7||a->turretMount.currentStack[1]==11)&&!a->critical.command_count);
 ++dispatches;return !stale;
}
static int ActorMapPathObserve(C1MapPathOperation*p,char*err,size_t cap){
 assert(ActorMapPathOwner(p)&&ActorMapControllerStack(cod1Actors));++sight;return fail!=3;
}
static cod1ActorCriticalState_t ActorStateQueueKernel(const cod1ActorRecord_t*a){return a->critical;}
static void ActorStateQueueCommit(cod1ActorRecord_t*a,const cod1ActorCriticalState_t*q){a->critical=*q;}
@ENGAGEMENT@
static int SentientLeaseForEntity(const GscEntityRef*ref,cod1ActorLease_t*l){
 assert(ref->epoch==5&&ref->slot==1);memset(l,0,sizeof(*l));l->serial=46;l->sentientIndex=1;l->entity=*ref;return 1;
}
static int ActorMapCoverAttempt(C1MapEngagement*c,const cod1ActorLease_t*l,int search){
 assert(search&&l->sentientIndex==1);++attempt;return 1;
}
static int ActorMapCombatTarget(C1MapEngagement*c,int latency,cod1ActorLease_t*l,float*f){
 const cod1ActorRecord_t*a=c->actor;
 assert(latency==125&&c->operation==&operation&&c->now==level.time);
 assert(!memcmp(a,&operation.actor,sizeof(*a))&&!memcmp(c->member,&operation.sentient,sizeof(*c->member)));
 assert(!a->turretMount.currentTop&&a->turretMount.currentStack[0]==2&&a->critical.stack[0]==2);
 assert(!a->critical.command_count&&!a->critical.top&&!a->turretMount.claimedNode40);
 *f=(float)visible;return SentientLeaseForEntity(&c->member->enemy,l);
}
static int ActorMapTakeCover(C1MapEngagement*c,int change){assert(0);return 0;}
static int coverResult;
static int ActorMapCoverReplace(void*c,int p,int s,int r,int*out){
 assert(p==COD1_ACTOR_STATE_ENTER&&r==1);
 if(s==4||s==2){assert(s==coverResult&&attempt==1);*out=0;return 1;}
 assert(s==1);++attempt;
 if(coverResult){*out=coverResult;return 1;}
 *out=0;cod1Actors->turretMount.claimedNode40=1;cod1Sentients->rawGoal.node0040=190;
 cod1Sentients->claimGraph=50;
 return 1;
}
int G_Cod1GscMapActorPain(const C1MCRequest*q,const C1MCPrepared*row){
 assert(q==&operation.frame.request&&row==&operation.frame.clock.owner);++pain;return fail!=1;
}
GscLocomotionMainResult gsc_session_owned_pain_status(GscSession*s,uint64_t id,GscEntityExecutionCertificate cert,uint64_t sel){
 GscLocomotionMainResult v={0};
 assert(s==&scene&&id==3&&sel==42&&cert.owner.epoch==5&&cert.serial==43&&cert.current==ActorInheritedCertificate);
 ++query;v.ok=live;return v;
}
/* Pain tests do not provide a retained travel wait. */
static int ActorMapYieldState(const cod1ActorRecord_t*a){return a->pair;}
static int ActorMapTravelStop(const cod1ActorRecord_t*a,int now){(void)a;(void)now;return 0;}
@OWNER@
#define ActorCustomCurrent(a) (assert(0),0)
#define ActorCustomReturned(a,f) (assert(0),0)
#define ActorCustomResumeOwner(a) 0
#define ActorLinkedBaseCurrent(a) 0
static int ActorMapTurretStack(const cod1ActorRecord_t*a){assert(0);return 0;}
@STACK@
static int ActorMapRouteGoal(const cod1ActorLease_t*,const cod1ActorRecord_t*);
static int ActorMapPathPlanning(void*);
@CODE@
static int ActorMapTurretPain(C1MapOverlay*p,int phase,int state,int related,int*out){assert(0);return 0;}
static int ActorMapTurretResume(C1MapOverlay*p){assert(0);return 0;}
static void setup(int base,int push){
 cod1ActorRecord_t*a=cod1Actors;
 const GscEntityRef player={1,5};
 cod1SentientRecord_t*t=cod1Sentients;
 memset(a,0,sizeof(*a));memset(t,0,sizeof(*t));memset(&operation,0,sizeof(operation));
 operation.frame.clock.q=&operation.frame.request;
 operation.frame.borrowed=&operation.frame.clock.owner;
 operation.frame.borrowed->lease.entity.epoch=5;operation.frame.borrowed->lease.serial=43;
 a->alive=1;a->goalGraphReceipt=50;a->mapPath.goal=a->goal.assignment=1;a->mapPath.frame=20;
 a->turretMount.currentStack[0]=a->critical.stack[0]=base;a->critical.native_cell02a4=1;
 a->scriptedController.criticalEnteredMs=880;a->scriptedController.base_entered_ms=420;
 a->scriptedController.selectionSerial=41;a->scriptedController.timer28=200;
 a->defaults.allocation.defaultsightlatency=125;
 a->damageAttacker.serial=76;
 t->enemyKnown=1;
 if(base==4){
  a->mapPath.source=1;a->mapPath.category=7;
 }else{
  a->combat.active=1;a->combat.receipt=50;a->combat.enemy=t->enemy=player;
  a->mapPath.source=GSC_MAP_COMBAT;a->mapPath.category=4;a->defaults.allocation.cell0120=3;
  if(base==1){
   t->claimGraph=50;t->rawGoal.node0040=142;a->turretMount.claimedNode40=1;
   a->combat.coverRoot=3;a->mapPath.source=GscMapCoverSource(3);a->mapPath.kind=1;
   a->scriptedController.timer28=101;a->defaults.allocation.cell0120=1;
  }
 }
 a->scriptedController.currentSource=a->mapPath.source;
 assert(ActorMapOrdinaryStack(a));
 if(push)assert(Cod1ActorPlanPush(&a->critical,7)==1&&ActorMapOrdinaryStack(a));
 live=GSC_MAP_MAIN_RUNNING;query=notice=pain=sight=claim=attempt=fail=visible=0;
}
static void start(int base){setup(base,1);}
static void lost(int base,int fault){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1SentientRecord_t*t=cod1Sentients;
 setup(base,0);
 const int now=196550;
 operation.frame.request.now=level.time=now;
 C1MapEngagement c={&operation.frame.clock.owner.lease,a,t,now,&operation,&scene,3};
 m->revision=84;
 a->defaults.cell0774=112;
 a->mapPath.timeout=now+50;a->mapPath.singleWait=1;
 a->goal.changed=a->goal.assigned=1;
 a->defaults.allocation.cell0134=3; /* The previous MAIN requested face enemy. */
 a->combat.enemy=t->enemy=(GscEntityRef){0};
 switch(fault){
 case 1:t->enemy.epoch=5;break;
 case 2:a->combat.enemy.slot=1;break;
 case 3:t->enemyKnown=0;break;
 case 4:++a->combat.receipt;break;
 case 5:++a->critical.top;break;
 case 6:++a->turretMount.currentTop;break;
 case 7:a->critical.command_count=1;break;
 case 8:m->revision=UINT64_MAX;break;
 case 9:a->alive=0;break;
 case 10:++operation.frame.borrowed->lease.serial;break;
 case 11:++operation.frame.request.now;break;
 case 12:a->critical.stack[0]=4;break;
 case 13:if(base==1)fail=4;else t->claimGraph=71;break;
 case 14:c.now=level.time=operation.frame.request.now=INT_MAX-1999;break;
 case 15:m->revision=0;break;
 }
 cod1ActorRecord_t before=*a;
 cod1SentientRecord_t member=*t;
 assert(ActorMapEndCombat(&c)==!fault);
 if(fault){
  assert(!claim&&!memcmp(&before,a,sizeof(before))&&!memcmp(&member,t,sizeof(member)));
  return;
 }
 assert(claim==(base==1)&&!t->rawGoal.node0040&&!t->claimGraph&&!a->turretMount.claimedNode40);
 assert(!a->combat.active&&!a->combat.receipt&&!a->combat.enemy.epoch&&!a->pathGraphReceipt&&!a->defaults.cell0774);
 assert(a->turretMount.currentStack[0]==4&&a->critical.stack[0]==4&&!a->critical.command_count);
 assert(m->timer28==500&&m->timer2c==now+50&&m->timer34==now+2000&&m->revision==85);
 assert(!memcmp(&before.goal,&a->goal,sizeof(a->goal))&&!memcmp(&before.mapPath,&a->mapPath,sizeof(a->mapPath)));
 assert(a->goalGraphReceipt==50&&m->selectionSerial==41&&m->base_entered_ms==now);
 assert(a->defaults.allocation.cell0134==3&&m->currentSource==before.scriptedController.currentSource);
 assert(!ActorMapEndCombat(&c)&&claim==(base==1)&&m->revision==85);
}
static int step(int now){
 int selected=-1;
 operation.frame.request.now=level.time=now;
 operation.frame.request.generation=21+(unsigned)(now-17000)/50;
 if(!ActorMapPainStep(&scene,3,&operation,&selected,NULL,0))return -1;
 if(selected){
  cod1ActorScriptedController_t*m=&cod1Actors->scriptedController;
  assert(ActorMapPainSource(cod1Actors)&&cod1Actors->mapPath.goal==1);
  m->currentSource=GSC_MAP_PAIN;m->selectionSerial=42;m->force250=0;
 }
 return selected;
}
static unsigned routes,checks,queries;
static int edgeFailure,probeFailure,routeFailure,produceRoute;
static int G_Cod1NodeGraphNegotiationCurrent(const cod1NegotiationPair_t*edge){
 ++checks;
 return (!edgeFailure||checks!=edgeFailure)&&edge->receipt==50&&edge->sessionId==3&&
        edge->script.cache==64&&edge->script.entry==3&&edge->beginPhysical==14&&edge->endPhysical==15;
}
static int ActorMapRouteGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return ActorLeaseValid(l)&&a->goal.assignment&&a==cod1Actors;
}
GscLocomotionMainResult gsc_session_owned_traverse_main(GscSession*s,uint64_t id,
 GscEntityExecutionCertificate cert,GscNodeScriptRef ref,uint64_t selection){
 GscLocomotionMainResult v={0};
 assert(s==&scene&&id==3&&ref.cache==64&&ref.entry==3&&cert.owner.epoch==5&&
  cert.serial==43&&cert.current==ActorInheritedCertificate&&selection==42);
 assert(ActorMapTraverseActive(cod1Actors)&&!cod1Actors->mapTraverse.ending);
 ++queries;v.ok=live;
 if(probeFailure==1)++cod1Actors->scriptedController.selectionSerial;
 if(probeFailure==2)++cod1Actors->mapTraverse.edge.script.entry;
 if(probeFailure==3)++cod1Actors->mapTraverse.serial;
 return v;
}
typedef struct {GscEntityRef actor;float goal[3],moveAllowanceSquared;int time,allowTraverse;unsigned nodeSlot;} cod1ActorRouteRequest_t;
typedef struct {int unused;} C1PNActorRouteResult;
static int ActorMapPathPlanning(void*ctx){
 C1MapPathOperation*op=ctx;
 return ActorMapPathOwner(op)&&!memcmp(cod1Actors,&op->actor,sizeof(*cod1Actors))&&
        !memcmp(cod1Sentients,&op->sentient,sizeof(*cod1Sentients));
}
static int G_Cod1ActorRoutePublish(GscSession*s,uint64_t id,const cod1ActorRouteRequest_t*q,
 int(*current)(void*),void*ctx,C1PNActorRouteResult*out){
 cod1ActorRecord_t*a=cod1Actors;
 unsigned char*p=a->defaults.pathWords;
 assert(s==&scene&&id==3&&q->actor.epoch==5&&q->time==level.time&&q->allowTraverse==1);
 assert(!q->nodeSlot&&!q->moveAllowanceSquared&&q->goal[0]==10&&q->goal[1]==20&&q->goal[2]==30);
 assert(a->mapTraverse.ending==42&&a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==11);
 assert(!a->pathGraphReceipt&&!C1PFWord(p,0x380)&&!a->defaults.cell0774&&!a->pathPlanning);
 a->pathPlanning=1;assert(current(ctx));a->pathPlanning=0;++routes;
 if(routeFailure)return 0;
 if(produceRoute){
  a->pathGraphReceipt=50;C1PFSetWord(p,0x380,2+2*65536);
  C1PFSetShort(p,0x386,0);C1PFSetWord(p,24,1);
 }
 return 1;
}
@TRAVERSE@
/* The movement fence runs at reservation, root collection and each
 * trace, not just once on entry to the route dispatcher. Exercise the
 * real readback with no combat-facing target during traversal. */
typedef struct {int state;}C1ActorReserveFields;
typedef struct {cod1ActorLease_t lease;uint64_t runtime,catalog;}C1GARecord;
typedef struct {uint64_t runtime,catalog;unsigned cell0138,cell013c,cell0140;}C1AIRecord;
static C1AIRecord cod1ActorImmediate[1];
static C1GARecord cod1GenericActors[1];
static int cod1ActorGoalBusy;
static struct {float value;}g_gravity={800};
@MOVE_TYPES@
static int ActorMapDeathSource(const cod1ActorRecord_t*a){return 0;}
static int ActorMapSelectedPath(const cod1ActorRecord_t*a){return !a->turretMount.currentTop;}
static int ActorMapPublishCurrent(const C1MapPoseCall*c){return c==&operation.frame;}
static int ActorMapPositionOnGraph(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,uint64_t graph){return 0;}
static int ActorMapContactHeld(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return 0;}
static int ActorSameSenseOwner(const cod1ActorLease_t*l,const cod1ActorLease_t*k){return 0;}
static int ActorMapNoticeRead(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,int now,C1MapNotice*o){return 0;}
static int ActorMapHeadingSight(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 const cod1ActorLease_t*t,int now,C1MapHeadingSight*out){
 assert(!"pain has no combat-facing target");return 0;
}
static void ActorReserveTransfer(C1ActorReserveFields*f,const C1GARecord*r,int write){
 assert(r==cod1GenericActors&&!write);f->state=77;
}
@MOVE@
static void heldTravelMovement(void){
 cod1ActorRecord_t*a=cod1Actors,original;
 for(int gait=2;gait<=3;gait++)for(int pop=0;pop<=1;pop++){
  C1MapMovement m={0};
  setup(4,0);
  a->goal.changed=a->goal.assigned=1;
  ++a->goal.assignment;
  a->serial=a->scriptedController.actorSerial=43;a->scriptedController.entered=1;
  a->mapPath.source=a->scriptedController.currentSource=gait;
  a->scriptedController.lastSelectionFrame=a->mapPath.frame;
  a->scriptedController.timer28=500;
  a->defaults.allocation.cell0120=4;
  a->defaults.allocation.cell025c=7;
  a->turretMount.currentTop=a->critical.top=1;
  a->turretMount.currentStack[1]=a->critical.stack[1]=COD1_CRITICAL_STATE;
  if(pop)assert(Cod1ActorCriticalEnd(&a->critical,0)==COD1_CRITICAL_LEFT);
  original=*a;
  m.owner=&operation.frame;m.selection=a->scriptedController.selectionSerial;
  m.graph=a->goalGraphReceipt;m.goal=a->goal.assignment;m.gravity=g_gravity.value;
  memcpy(m.path,a->defaults.pathWords,sizeof(m.path));
  cod1GenericActors->lease=operation.frame.clock.owner.lease;
  g_entities[0].r.linked=1;
  ActorReserveTransfer(&m.fields,cod1GenericActors,0);
  assert(!ActorMapSelectedPath(a)&&ActorMapHeldTravelGoal(a)&&ActorMapControllerPath(a));
  assert(ActorMapMovementCurrent(&m)&&ActorMapMovementCheck(&m,m.graph));
  assert(!ActorMapMovementCheck(&m,m.graph+1));
#define EXPIRED(change) do{change;assert(!ActorMapMovementCurrent(&m));*a=original;}while(0)
  EXPIRED(a->mapPath.goal=0);EXPIRED(++a->goal.assignment);EXPIRED(a->goal.changed=0);
  EXPIRED(++a->mapPath.frame);EXPIRED(++a->scriptedController.actorSerial);
  EXPIRED(++a->scriptedController.currentSource);EXPIRED(a->turretMount.currentTop=0);
  EXPIRED(a->turretMount.currentStack[1]=7);EXPIRED(++a->goalGraphReceipt);
  /* A graph receipt and identical counts cannot certify the remaining
   * route. Flip every byte in each copy independently, including cursor,
   * obstacle/arrival fields and the unused tail. */
  assert(sizeof(m.path)==C1PF_BYTES&&sizeof(a->defaults.pathWords)==sizeof(m.path));
  for(size_t byte=0;byte<sizeof(m.path);++byte){
   EXPIRED(a->defaults.pathWords[byte]^=0x40);
   m.path[byte]^=0x40;
   assert(!ActorMapMovementCurrent(&m));
   m.path[byte]^=0x40;
  }
  EXPIRED(++a->pathGraphReceipt);EXPIRED(++a->motion.route.turnCount);
  EXPIRED(++a->motion.route.turnNext);EXPIRED(a->motion.route.turnDirections[9][1]=42.f);
  ++m.pathGraph;assert(!ActorMapMovementCurrent(&m));--m.pathGraph;
  EXPIRED(a->critical.command_count=2);EXPIRED(a->defaults.allocation.cell025c=1);
#undef EXPIRED
  ++m.goal;assert(!ActorMapMovementCurrent(&m));--m.goal;
  ++m.selection;assert(!ActorMapMovementCurrent(&m));--m.selection;
  ++m.fields.state;assert(!ActorMapMovementCurrent(&m));--m.fields.state;
  assert(ActorMapMovementCurrent(&m)&&!memcmp(a,&original,sizeof(original)));
 }
 puts("PASS active and leaving state-8 movement readback across both outgoing travel sources");
}
static void checkMotion(cod1ActorRecord_t*a){
 C1MapMovement m={0};
 cod1ActorRecord_t prior=*a;
 m.owner=&operation.frame;m.selection=a->scriptedController.selectionSerial;
 m.graph=a->goalGraphReceipt;m.pathGraph=a->pathGraphReceipt;m.goal=a->goal.assignment;
 m.gravity=g_gravity.value;
 memcpy(m.path,a->defaults.pathWords,sizeof(m.path));
 cod1GenericActors->lease=operation.frame.clock.owner.lease;
 g_entities[0].r.linked=1;
 ActorReserveTransfer(&m.fields,cod1GenericActors,0);
 assert(ActorMapMovementCurrent(&m));
 ++m.selection;assert(!ActorMapMovementCurrent(&m));--m.selection;
 ++m.fields.state;assert(!ActorMapMovementCurrent(&m));--m.fields.state;
 ++m.path[0];assert(!ActorMapMovementCurrent(&m));--m.path[0];
 ++m.goal;assert(!ActorMapMovementCurrent(&m));--m.goal;
 ++a->mapTraverse.serial;assert(!ActorMapMovementCurrent(&m));*a=prior;
 ++a->mapTraverse.edge.receipt;assert(!ActorMapMovementCurrent(&m));*a=prior;
 a->mapTraverse.ending=m.selection;assert(!ActorMapMovementCurrent(&m));*a=prior;
 a->turretMount.currentTop=0;assert(!ActorMapMovementCurrent(&m));*a=prior;
 ++a->scriptedController.currentSource;assert(!ActorMapMovementCurrent(&m));*a=prior;
 if(a->combat.active){
  /* The suspended enemy is not the facing target of this motion.
   * In regular combat the exact, live target remains mandatory. */
  assert(SentientLeaseForEntity(&cod1Sentients->enemy,&m.target));
  assert(!ActorMapMovementCurrent(&m));
  memset(&a->mapTraverse,0,sizeof(a->mapTraverse));
  a->turretMount.currentTop=a->critical.top=0;
  a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_COMBAT;
  assert(ActorMapMovementCurrent(&m));
  ++m.target.serial;assert(!ActorMapMovementCurrent(&m));--m.target.serial;
  ++m.offset130;assert(!ActorMapMovementCurrent(&m));--m.offset130;
  memset(&m.target,0,sizeof(m.target));assert(!ActorMapMovementCurrent(&m));
  *a=prior;
 }
 assert(ActorMapMovementCurrent(&m)&&!memcmp(a,&prior,sizeof(prior)));
}
static void startTraverse(int base,int upper){
 cod1ActorRecord_t*a=cod1Actors;
 unsigned char*p=a->defaults.pathWords;
 setup(base,0);
 a->serial=a->mapTraverse.serial=43;a->mapTraverse.goal=1;a->mapTraverse.frame=20;
 a->mapTraverse.edge=(cod1NegotiationPair_t){50,3,{64,3},14,15};
 a->mapPath.kind=0;a->mapPath.source=a->scriptedController.currentSource=2;
 a->scriptedController.lastSelectionFrame=20;a->scriptedController.revision=19;
 a->mapPath.category=1;a->defaults.allocation.cell0120=1;
 a->pathGraphReceipt=50;C1PFSetWord(p,0x380,6+6*65536);
 C1PFSetShort(p,0x386,5);C1PFSetWord(p,28*5+24,14);C1PFSetWord(p,28*4+24,15);
 C1PFSetFloat(p,0x38c,10);C1PFSetFloat(p,0x390,20);C1PFSetFloat(p,0x394,30);
 a->defaults.cell0774=11;
 if(upper){
  a->turretMount.currentTop=a->critical.top=a->mapTraverse.replacedCritical=1;
  a->turretMount.currentStack[1]=a->critical.stack[1]=8;
 }
 assert(Cod1ActorPlanPush(&a->critical,11)==1&&ActorMapTraverseStack(a));
 routes=checks=queries=edgeFailure=probeFailure=routeFailure=dispatches=stale=coverResult=0;
}
static int traverseVisit(int frame){
 int selected;
 level.time=operation.frame.request.now=1000+frame*50;
 operation.frame.request.generation=frame;
 if(!ActorMapTraverseStep(&scene,3,&operation,&selected,NULL,0))return -1;
 if(selected){
  cod1ActorRecord_t*a=cod1Actors;
  assert(ActorMapTraverseSource(a)&&a->mapPath.frame==frame&&a->mapPath.source==66);
  a->scriptedController.currentSource=66;a->scriptedController.lastSelectionFrame=frame;
  a->scriptedController.selectionSerial=42;a->defaults.allocation.cell025c=a->mapPath.category;
 }
 return selected;
}
static void traverseTest(void){
 int n=0;
 cod1ActorRecord_t*a=cod1Actors;
 for(int base=1;base<=4;base*=2)for(int upper=0;upper<2;upper++)
 for(int mode=1;mode<=3;mode++)for(int change=0;change<=1;change++)
 for(int lost=0;lost<=1;lost++)for(produceRoute=0;produceRoute<=1;produceRoute++){
  startTraverse(base,upper);
  assert(traverseVisit(21)==1&&!queries&&!routes&&dispatches==1&&sight==1);
  assert(a->mapPath.category==6&&a->defaults.allocation.cell024c==2&&!notice&&!pain&&!query);
  assert(claim==(base==1&&!upper));
  a->defaults.allocation.cell024c=mode;
  checkMotion(a);
  if(change){
   C1PFSetWord(a->defaults.pathWords,0x380,0);
   a->pathGraphReceipt=0;++a->goal.assignment;
  }
  assert(traverseVisit(22)==1&&queries==1&&!routes&&dispatches==2);
  assert(a->mapPath.category==(mode==1?4:mode==2?6:5)&&a->mapPath.goal==1+change);
  checkMotion(a);
  if(lost)memset(&cod1Sentients->enemy,0,sizeof(cod1Sentients->enemy));
  a->nativeMode264=mode==1?4:mode==2?6:0;
  live=GSC_MAP_OVERLAY_ENDED;
  assert(traverseVisit(23)==0&&queries==2&&routes==1&&dispatches==2);
  assert(a->mapPath.motionReturn.frame==23&&a->mapPath.motionReturn.selection==42&&
     a->mapPath.motionReturn.mode==a->nativeMode264&&a->mapPath.motionReturn.source==66);
  assert(!ActorMapTraverseOwned(a)&&!a->critical.command_count&&!a->turretMount.currentTop&&!a->critical.top);
  assert(a->critical.stack[0]==(lost?4:base)&&a->turretMount.currentStack[0]==(lost?4:base));
  assert(claim==(base==1)&&a->mapPath.frame==22&&a->goal.assignment==1+change);
  assert(a->scriptedController.selectionSerial==42&&ActorMapTraversalSight(&operation,a));
  operation.traverseSelection++;assert(!ActorMapTraversalSight(&operation,a));
  assert(!pain&&!query&&!notice);++n;
 }
 for(int i=1;i<=9;i++){
  startTraverse(4,0);assert(traverseVisit(21)==1);
  checks=0;live=GSC_MAP_OVERLAY_ENDED;
  if(i<=3)probeFailure=i;
  if(i==4)edgeFailure=1;
  if(i==5)edgeFailure=2;
  if(i==6)live=0;
  if(i==7)routeFailure=1;
  if(i==8)++a->mapTraverse.edge.beginPhysical;
  if(i==9)++a->mapPath.source;
  assert(traverseVisit(22)==-1&&routes==(i==7)&&a->turretMount.currentTop==1);
 }
 printf("PASS %d traversal entries, two movement checks each, live mode updates and replans before POP, 9 stale owners\n",n);
}
static void queuedCoverPain(void){
 cod1ActorRecord_t*a=cod1Actors,bad,before;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 float*origin=g_entities[0].r.currentOrigin;
 unsigned char*p=(unsigned char*)a->defaults.pathWords;
 for(int action=200;action<=202;action+=2){
  setup(2,0);memset(origin,0,12);
  m->actorSerial=a->serial=43;m->entered=1;m->lastSelectionFrame=a->mapPath.frame;
  m->timer28=action;a->defaults.allocation.cell025c=4;
  a->turretMount.claimedNode40=1;cod1Sentients->rawGoal.node0040=142;
  cod1Sentients->claimGraph=a->goalGraphReceipt;a->combat.coverRoot=3;
  assert(Cod1ActorCriticalAppend(&a->critical,1,1));a->critical.stack[0]=1;
  assert(ActorMapCoverClaimQueued(a)&&Cod1ActorPlanPush(&a->critical,7)==1);
  assert(!ActorMapCoverQueued(a)&&!ActorMapCoverCritical(a)&&ActorMapCoverOverlay(a,7));
  assert(ActorMapCombatStationary(a)&&ActorMapOrdinaryStack(a));
#define BAD_PUSH(change) do{bad=*a;change;assert(!ActorMapOrdinaryStack(&bad));}while(0)
  BAD_PUSH(bad.turretMount.claimedNode40=0);BAD_PUSH(bad.combat.receipt++);
  BAD_PUSH(bad.critical.commands[0].operation=2);BAD_PUSH(bad.critical.commands[0].state=2);
  BAD_PUSH(bad.critical.commands[1].operation=1);BAD_PUSH(bad.critical.commands[1].state=8);
  BAD_PUSH(bad.critical.stack[1]=8);BAD_PUSH(bad.critical.command_count=1);
  BAD_PUSH(bad.scriptedController.lastSelectionFrame--);BAD_PUSH(bad.scriptedController.actorSerial++);
  BAD_PUSH(bad.scriptedController.timer28=201);BAD_PUSH(bad.goal.assignment++);
  BAD_PUSH(bad.scriptedController.painHeldNode=142);BAD_PUSH(bad.turretMount.currentTop=1);
  BAD_PUSH(bad.pathGraphReceipt=50);BAD_PUSH(bad.defaults.cell0774=1);
#undef BAD_PUSH
  before=*a;origin[2]=3;
  assert(step(17000)==-1&&!claim&&!memcmp(a,&before,sizeof(before)));origin[2]=0;
  a->pathGraphReceipt=a->goalGraphReceipt;C1PFSetShort(p,0x380,2);C1PFSetShort(p,0x382,2);
  C1PFSetFloat(p,0x38c,1);bad=*a;
  assert(ActorMapCombatStationary(a)&&step(17000)==-1&&!claim&&!memcmp(a,&bad,sizeof(bad)));
  *a=before;fail=5;assert(step(17000)==-1&&!claim&&!memcmp(a,&before,sizeof(before)));fail=0;
  assert(step(17000)==1&&claim==1&&!cod1Sentients->claimGraph&&!a->turretMount.claimedNode40);
  assert(a->turretMount.currentTop==1&&a->turretMount.currentStack[0]==1&&a->turretMount.currentStack[1]==7);
  assert(!a->critical.command_count&&!m->painHeldNode&&m->timer28==101&&a->nativeData.orientation.yaw==90);
  assert(step(17050)==1&&claim==1);
 }
 puts("PASS injury after queued cover SET, validated claim and endpoint, single release on SUSPEND");
}
static void redirectedCoverPain(void){
 cod1ActorRecord_t*a=cod1Actors,bad;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 int selected=-1;
 setup(1,0);level.time=operation.frame.request.now=17000;operation.frame.request.generation=21;
 a->mapPath.source=m->currentSource=2;a->mapPath.kind=0;
 m->actorSerial=a->serial=43;m->entered=1;m->lastSelectionFrame=a->mapPath.frame;
 m->timer28=100;a->defaults.allocation.cell0120=4;
 a->mapPath.category=a->defaults.allocation.cell025c=1;
 a->goal.assigned=1;
 assert(Cod1ActorPlanPush(&a->critical,7)==1);
 a->goal.changed=1;a->mapPath.replacement=++a->goal.assignment;
 assert(ActorMapGoalReplaced(a)&&ActorMapCoverTravel(a));
 assert(ActorMapChangedTravelOwner(a));
 assert(ActorMapPainStack(a));
 assert(ActorMapOrdinaryStack(a));
 assert(!ActorMapCombatMoving(a)&&!a->pathGraphReceipt&&a->mapPath.goal!=a->goal.assignment);
#define BAD_REDIRECT(change) do{bad=*a;change;assert(!ActorMapOrdinaryStack(&bad));}while(0)
 BAD_REDIRECT(bad.mapPath.replacement=0);BAD_REDIRECT(bad.goal.changed=0);
 BAD_REDIRECT(bad.goal.assigned=0;bad.positionAssignment=bad.goal.assignment);
 BAD_REDIRECT(bad.turretMount.claimedNode40=0);BAD_REDIRECT(bad.combat.coverRoot=0);
 BAD_REDIRECT(bad.combat.receipt++);BAD_REDIRECT(bad.pathGraphReceipt=bad.goalGraphReceipt);
 BAD_REDIRECT(bad.scriptedController.timer28=101);BAD_REDIRECT(bad.scriptedController.lastSelectionFrame--);
 BAD_REDIRECT(bad.mapPath.source=bad.scriptedController.currentSource=3);
 BAD_REDIRECT(bad.mapPath.contact.serial=1);BAD_REDIRECT(bad.mapPath.timeout=16900);
 BAD_REDIRECT(bad.mapPath.singleWait=1);BAD_REDIRECT(bad.pair=1);BAD_REDIRECT(bad.pair=-1);
 BAD_REDIRECT(bad.critical.commands[0].operation=1);BAD_REDIRECT(bad.critical.command_count=0);
 BAD_REDIRECT(bad.alive=0);BAD_REDIRECT(bad.defaults.cell0774=1);
#undef BAD_REDIRECT
 assert(ActorMapPainStep(&scene,3,&operation,&selected,NULL,0)&&selected==1);
 assert(ActorMapPainSource(a)&&a->mapPath.goal==2&&claim==1&&!a->turretMount.claimedNode40);
 assert(!a->pathGraphReceipt&&!m->painHeldNode&&!cod1Sentients->rawGoal.node0040);
 assert(!a->critical.command_count&&a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==7);
 puts("PASS cover RUN redirected before PUSH 7, single release and no stale path");
}
static void replaceCritical(void){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1SentientRecord_t*t=cod1Sentients;
 int i;
 for(i=0;i<32;i++){
  int now=17000;
  setup(1,0);coverResult=0;
  a->turretMount.currentTop=a->critical.top=1;
  a->turretMount.currentStack[1]=a->critical.stack[1]=8;
  assert(ActorMapOrdinaryStack(a)&&Cod1ActorPlanPush(&a->critical,7)==1);
  assert(a->critical.command_count==1&&a->critical.commands[0].operation==1);
  if(i==0){fail=5;assert(step(now)==-1&&!claim&&!m->painHeldNode&&!pain&&!sight);continue;}
  assert(step(now)==1&&m->painHeldNode==142&&!claim&&t->rawGoal.node0040==142);
  ++t->rawGoal.node0040;assert(!ActorMapOrdinaryStack(a));--t->rawGoal.node0040;
  ++t->claimGraph;assert(!ActorMapOrdinaryStack(a));--t->claimGraph;
  a->turretMount.claimedNode40=0;assert(!ActorMapOrdinaryStack(a));a->turretMount.claimedNode40=1;
  ++m->painHeldNode;assert(!ActorMapOrdinaryStack(a));--m->painHeldNode;
  assert(ActorMapOrdinaryStack(a));
  for(int j=0;j<i%5;j++){
   now+=50;assert(Cod1ActorPlanPush(&a->critical,7)==1&&step(now)==1&&!claim);
   assert(m->painHeldNode==142&&t->rawGoal.node0040==142);
  }
  now+=50;assert(step(now)==1&&!claim);
  live=GSC_MAP_PAIN_ENDED;
  if(i==1){fail=4;assert(step(now+50)==-1&&!claim&&m->painHeldNode==142&&!attempt);continue;}
  if(i&1)coverResult=2;
  assert(step(now+50)==0&&claim==1&&attempt==1&&!m->painHeldNode);
  assert(t->rawGoal.node0040==((i&1)?0:190)&&!a->turretMount.currentTop);
 }
 puts("PASS 32 REPLACE(8,7) cases, repeated injury, node identity and one release before re-entry");
}
static void nestedCritical(void){
 cod1ActorRecord_t*a=cod1Actors,bad;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 cod1SentientRecord_t*t=cod1Sentients;
 for(int base=1;base<=2;base++)for(int fresh=0;fresh<base;fresh++)for(int release=0;release<3;release++){
  const int timeout=release==1,again=release==2;
  const int source=base==1?1:GSC_MAP_COMBAT;
  const unsigned held=base==1?142:0;
  setup(base,0);
  if(base==1){
   /* Pegasus Day, 120650. The arriving STOP still owns the
    * CrouchToStand transition when the head hit queues pain. */
   m->currentSource=a->mapPath.source=1;m->timer28=100;
   a->mapPath.category=7;a->mapPath.kind=0;a->defaults.allocation.cell0120=4;
  }
  a->serial=m->actorSerial=43;m->entered=1;m->lastSelectionFrame=a->mapPath.frame;
  /* The hit can precede the first stance command. The first PUSH
   * then suspends combat directly without an EXIT of state 8. */
  if(!fresh){
   a->turretMount.currentTop=a->critical.top=1;
   a->turretMount.currentStack[1]=a->critical.stack[1]=8;
  }
  assert(Cod1ActorPlanPush(&a->critical,7)==1);
  assert(Cod1ActorCriticalBegin(&a->critical,0)==COD1_CRITICAL_READ_LABEL);
  assert(a->critical.commands[0].operation==(fresh?2:1));
  assert(!ActorDamagePainExitReady(a));
  assert(ActorMapPainCritical(a)&&ActorMapControllerStack(a));
#define BAD_OVERLAP(op) do{bad=*a;op;assert(!ActorMapOrdinaryStack(&bad));}while(0)
  BAD_OVERLAP(bad.critical.commands[0].operation=fresh?1:2);BAD_OVERLAP(bad.critical.commands[0].state=8);
  BAD_OVERLAP(bad.critical.commands[1].operation=1);BAD_OVERLAP(bad.critical.commands[1].state=9);
  BAD_OVERLAP(bad.critical.command_count=1);BAD_OVERLAP(bad.critical.stack[1]=8);
  if(fresh){
   BAD_OVERLAP(bad.turretMount.currentTop=1);
   BAD_OVERLAP(bad.critical.stack[2]=9);BAD_OVERLAP(bad.scriptedController.timer28=202);
   BAD_OVERLAP(bad.scriptedController.currentSource=1);
   BAD_OVERLAP(bad.pathPlanning=1);
  }else BAD_OVERLAP(bad.turretMount.currentStack[1]=7);
  BAD_OVERLAP(bad.combat.receipt++);
  BAD_OVERLAP(bad.scriptedController.force250=1);BAD_OVERLAP(bad.mapPath.goal++);
  BAD_OVERLAP(bad.turretMount.claimedNode40^=1);BAD_OVERLAP(bad.pathGraphReceipt=50);
  BAD_OVERLAP(bad.scriptedController.painHeldNode=142);
  if(held){
   assert(!ActorMapPainCriticalShape(a,1));
   ++t->claimGraph;assert(!ActorMapControllerStack(a));--t->claimGraph;
  }
  assert(step(17000)==0&&m->criticalEnteredMs==17000&&!m->force250&&!pain&&!query);
  assert(a->turretMount.currentTop==2&&a->turretMount.currentStack[1]==7&&a->turretMount.currentStack[2]==8);
  assert(m->currentSource==source&&m->selectionSerial==41&&ActorMapPainCritical(a));
  bad=*a;
  assert(ActorDamagePainExitReady(a)&&!memcmp(a,&bad,sizeof(bad))&&!notice);
#define BAD_EXIT(op) do{bad=*a;op;assert(!ActorDamagePainExitReady(&bad));}while(0)
  BAD_EXIT(bad.turretMount.currentTop=1);BAD_EXIT(bad.turretMount.currentStack[2]=9);
  BAD_EXIT(bad.turretMount.currentStack[1]=8);BAD_EXIT(bad.critical.stack[1]=8);
  BAD_EXIT(bad.critical.stack[2]=9);BAD_EXIT(bad.critical.command_count=1);
  BAD_EXIT(bad.scriptedController.currentSource=GSC_MAP_PAIN);
  BAD_EXIT(bad.scriptedController.invalid=1);BAD_EXIT(bad.scriptedController.force250=1);
  BAD_EXIT(++bad.scriptedController.actorSerial);BAD_EXIT(bad.scriptedController.selectionSerial=0);
  BAD_EXIT(++bad.scriptedController.lastSelectionFrame);BAD_EXIT(bad.scriptedController.entered=0);
  BAD_EXIT(--bad.scriptedController.criticalEnteredMs);BAD_EXIT(--bad.scriptedController.painEnteredMs);
  BAD_EXIT(bad.grenadePreparation.busy=1);BAD_EXIT(bad.alive=0);
  BAD_EXIT(++bad.combat.receipt);BAD_EXIT(++bad.mapPath.goal);
#undef BAD_EXIT
  assert(!claim&&!attempt&&m->painHeldNode==held&&t->rawGoal.node0040==held);
  BAD_OVERLAP(++bad.scriptedController.painHeldNode);
  if(held){
   BAD_OVERLAP(bad.scriptedController.painHeldNode=0);
   ++t->rawGoal.node0040;assert(!ActorMapControllerStack(a));--t->rawGoal.node0040;
   ++t->claimGraph;assert(!ActorMapControllerStack(a));--t->claimGraph;
  }
  BAD_OVERLAP(bad.critical.stack[2]=9);BAD_OVERLAP(bad.turretMount.currentStack[2]=11);
  BAD_OVERLAP(bad.critical.command_count=1);
  if(timeout)assert(step(27000)==0&&ActorMapPainCritical(a)&&!pain&&!query);
  else{
   assert(step(17050)==0&&!query&&!pain&&!notice);
   if(again){
    assert(Cod1ActorPlanPush(&a->critical,7)==1&&a->critical.command_count==2);
    BAD_OVERLAP(bad.critical.commands[1].state=8);BAD_OVERLAP(bad.critical.commands[1].operation=2);
   }else assert(Cod1ActorCriticalEnd(&a->critical,0)==COD1_CRITICAL_LEFT);
   assert(ActorMapPainCritical(a));
   BAD_OVERLAP(bad.critical.commands[0].state=7);BAD_OVERLAP(bad.critical.commands[0].operation=2);
  }
  const int now=timeout?27050:17100;
  assert(!claim&&!attempt&&m->painHeldNode==held&&t->rawGoal.node0040==held);
  assert(step(now)==1&&a->turretMount.currentTop==1&&ActorMapPainCurrent(a));
  assert(pain==1&&!query&&notice==again&&m->painEnteredMs==now&&m->currentSource==GSC_MAP_PAIN);
  assert(ActorDamagePainExitReady(a));
  assert(!claim&&!attempt&&m->painHeldNode==held&&t->rawGoal.node0040==held);
  live=GSC_MAP_PAIN_ENDED;
  assert(step(now+50)==0&&query==1&&notice==1&&!a->turretMount.currentTop&&m->base_entered_ms==420);
  assert(claim==(base==1)&&attempt==1&&!m->painHeldNode&&t->rawGoal.node0040==(base==1?190:0));
#undef BAD_OVERLAP
 }
 puts("PASS PUSH or REPLACE pain before stance, explicit release, timeout, second hit, held node and single release");
}
int main(void){
 queuedCoverPain();redirectedCoverPain();
 nestedCritical();
 heldTravelMovement();traverseTest();replaceCritical();
 coverResult=dispatches=0;
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 for(int base=1;base<=2;base++)for(int fault=0;fault<=15;fault++)lost(base,fault);
 puts("PASS loss of target from cover or combat, 30 refused transitions, retained goal and timers");
 start(2);stale=1;assert(step(17000)==-1&&dispatches==1&&!pain&&!sight);
 stale=dispatches=0;
 start(2);assert(step(17000)==1&&m->painEnteredMs==17000&&m->criticalEnteredMs==880);
 assert(step(17000)==1&&!query&&pain==2&&sight==2);
 assert(step(17050)==1&&step(17450)==1&&!notice&&query==2);
 assert(step(17500)==1&&notice==1&&!a->damageAttacker.serial&&a->damageReportedEpoch==5);
 assert(step(17550)==1&&notice==1&&query==4&&pain==6&&sight==6);
 live=GSC_MAP_PAIN_ENDED;
 assert(step(17600)==0&&notice==1&&query==5&&pain==6&&attempt==1&&dispatches==6);
 assert(!a->turretMount.currentTop&&m->timer28==202&&m->base_entered_ms==420&&!a->critical.command_count);
 start(2);assert(step(17000)==1);visible=1;live=GSC_MAP_PAIN_ENDED;
 assert(step(17050)==0&&notice==1&&m->timer28==200&&attempt==1);
 start(2);assert(step(17000)==1);memset(&cod1Sentients->enemy,0,sizeof(GscEntityRef));
 live=GSC_MAP_PAIN_ENDED;assert(step(17050)==0&&notice==1&&sight==2);
 assert(!a->combat.active&&!a->combat.receipt&&a->turretMount.currentStack[0]==4&&m->timer28==500&&m->timer34==19050);
 start(4);assert(step(17000)==1);live=GSC_MAP_PAIN_ENDED;
 assert(step(17050)==0&&notice==1&&sight==1&&m->base_entered_ms==420);
 m->lastSelectionFrame=a->mapPath.frame;
 assert(ActorMapPainRest(a,22)&&!ActorMapPainRest(a,21));
 a->serial=m->actorSerial=43;m->entered=1;
 a->mapPath.timeout=17450;a->mapPath.singleWait=1;
 assert(ActorMapPainWait(a,17050,22)&&ActorMapPainWait(a,16950,22));
 assert(!ActorMapPainWait(a,16949,22)&&!ActorMapPainWait(a,17450,22)&&!ActorMapPainWait(a,17050,21));
 a->pair=1;assert(!ActorMapPainWait(a,17050,22));a->mapPath.singleWait=0;
 assert(ActorMapPainWait(a,17050,22));a->pair=-1;assert(!ActorMapPainWait(a,17050,22));
 a->pair=0;a->mapPath.singleWait=1;
 ++m->actorSerial;assert(!ActorMapPainWait(a,17050,22));--m->actorSerial;
 m->invalid=1;assert(!ActorMapPainWait(a,17050,22));m->invalid=0;
 a->pathPlanning=1;assert(!ActorMapPainWait(a,17050,22));a->pathPlanning=0;
 a->defaults.pathWords[0x380]=1;assert(!ActorMapPainWait(a,17050,22));a->defaults.pathWords[0x380]=0;
 a->pathGraphReceipt=50;assert(!ActorMapPainWait(a,17050,22));a->pathGraphReceipt=0;
 a->combat.active=1;assert(!ActorMapPainWait(a,17050,22));a->combat.active=0;
 assert(ActorMapPainWait(a,17050,22));
 ++a->critical.command_count;assert(!ActorMapPainRest(a,22));--a->critical.command_count;
 ++a->mapPath.goal;assert(!ActorMapPainRest(a,22));--a->mapPath.goal;
 ++m->force250;assert(!ActorMapPainRest(a,22));--m->force250;
 start(1);assert(step(17000)==1&&claim==1&&!a->turretMount.claimedNode40);
 live=GSC_MAP_PAIN_ENDED;assert(step(17050)==0&&notice==1&&attempt==1&&a->turretMount.claimedNode40);
 start(1);assert(step(17000)==1&&claim==1);coverResult=4;
 live=GSC_MAP_PAIN_ENDED;
 assert(step(17050)==0&&notice==1&&attempt==1&&claim==1);
 assert(!a->combat.active&&a->turretMount.currentStack[0]==4&&a->critical.stack[0]==4);
 assert(!a->critical.command_count&&a->goal.assignment==1&&cod1Sentients->enemy.slot==1);
 assert(m->timer28==500&&m->timer2c==17100&&m->timer34==19050);
 puts("PASS exhausted cover on pain POP, retained opponent and script goal");
 for(int i=0;i<64;i++){
  const int now=17050+50*i;
  start(1);assert(step(17000)==1&&claim==1);coverResult=2;visible=i&1;
  live=GSC_MAP_PAIN_ENDED;
  assert(step(now)==0&&notice==1&&attempt==1&&claim==1);
  assert(a->combat.active&&a->turretMount.currentStack[0]==2&&a->critical.stack[0]==2);
  assert(!a->critical.command_count&&a->goal.assignment==1&&a->combat.enemy.slot==1);
  assert(m->timer28==(visible?200:202)&&m->timer2c==now+50&&m->timer34==now+550);
  assert(a->combat.attempt==now&&m->base_entered_ms==now);
 }
 puts("PASS 64 pain returns from cover to open combat with a committed sight owner");
 coverResult=0;
 start(2);assert(step(17000)==1&&Cod1ActorPlanPush(&a->critical,7)==1);
 assert(step(17050)==1&&notice==1&&m->painEnteredMs==17050&&!query);
 start(2);fail=1;assert(step(17000)==-1&&!sight&&!notice);
 start(2);assert(step(17000)==1);live=0;assert(step(17050)==-1&&query==1&&pain==1);
 start(2);assert(step(17000)==1);fail=2;assert(step(17500)==-1&&!notice&&a->damageAttacker.serial);
 start(2);fail=3;assert(step(17000)==-1&&pain==1&&sight==1);
 puts("PASS state 7, timed notice, actual queue, replacement, early return, cover, combat and base 4");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    controller = (GAME / "gsc_host/g_cod1_actor_scripted_controller.inc").read_text(encoding="utf-8")
    selector = (GAME / "gsc_host/g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    combat = (GAME / "gsc_host/g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    death = (HOST / "g_cod1_actor_map_death.inc").read_text(encoding="utf-8")
    pain = (HOST / "g_cod1_actor_map_pain.inc").read_text(encoding="utf-8")
    def function(text, name):
        import re
        start = re.search(r"^static (?:void|int) " + name + r"\([^;{}]*\)\s*\{", text, re.M).start()
        return text[start:text.index("\n}", start)+2]
    actual = "\n".join((function(controller, "ActorControllerActualRead"),
                       function(controller, "ActorControllerActualCommit"),
                       function(combat, "ActorMapCombatTimer"), function(combat, "ActorMapOpenCombat"),
                       function(combat, "ActorMapAtCover"), function(combat, "ActorMapCoverPath"),
                       function(combat, "ActorMapCoverArrive"), function(combat, "ActorMapCoverEnter"),
                       function(death, "ActorPainRelay"),
                       selector[selector.index("static int ActorMapCriticalStopOwner("):selector.index("static int ActorMapSelectedPath(const cod1ActorRecord_t*a){")],
                       function((HOST / "g_cod1_actor_damage_finish.inc").read_text(encoding="utf-8"),
                                "ActorDamagePainExitReady"), pain))
    code = CHECK.replace("@CODE@", actual).replace("@ENGAGEMENT@", combat[combat.index("typedef struct {"):combat.index("} C1MapEngagement;")+len("} C1MapEngagement;")])
    visit = (HOST / "g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    begin = visit.index("/* State 11. Selection and completion")
    start = selector.index("static int ActorMapTraverseOwned(")
    code = code.replace("@OWNER@", selector[start:selector.index('#include "g_cod1_actor_custom_select.inc"', start)])
    code = code.replace("@STACK@", function(selector, "ActorMapControllerStack"))
    code = code.replace("@TRAVERSE@", visit[begin:visit.index("static int ActorMapRetiredFollowOwner(", begin)])
    step = (HOST / "g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
    fields = step[step.index("typedef struct C1MapNotice {"):step.index("static int ActorMapSightFraction(")]
    lo = step.index("typedef struct {\n C1MapPoseCall*owner;")
    fields += step[lo:step.index("} C1MapMovement;", lo)+len("} C1MapMovement;")]
    code = code.replace("@MOVE_TYPES@", fields)
    code = code.replace("@MOVE@", "\n".join((function(selector, "ActorMapControllerPath"),
                                              function(step, "ActorMapMovementState"),
                                              function(selector, "ActorMapCombatRoot"),
                                              function(step, "ActorMapReleasedFacing"),
                                              function(step, "ActorMapReleasedGait"),
                                              function(step, "ActorMapMovementCheck"),
                                              function(step, "ActorMapMovementCurrent"))))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "pain.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(ROOT / "src/game/cod1_gsc"),
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "pain.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "pain.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
