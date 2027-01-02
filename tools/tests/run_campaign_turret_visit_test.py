"""State 3 on real Actor queues, links and dispatch, with counted Session and sight calls."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "src/game"
OVERLAY = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "bg_cod1_actor_stop14.h"
#include "g_cod1_actor_critical_core.h"
#include "gsc_host/g_cod1_script_damage_plan.h"
#include "g_cod1_actor_state_consumer_core.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
#include "bg_cod1_turret_bipod.h"
#include "bg_cod1_turret_pose.h"
#include "bg_cod1_turret_target.h"
#include "../qcommon/cod1_native_start_origin.h"
enum { C1PER14_SLOTS=2, COD1_ACTOR_CAPACITY=2, GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD=130 };
typedef struct { uint64_t epoch; unsigned slot,generation; } GscEntityRef;
typedef struct { GscEntityRef entity; unsigned actorIndex,sentientIndex; uint64_t serial; } cod1ActorLease_t;
typedef struct { int currentSource,resumed4,base_entered_ms,force250,timer28,timer2c,timer34,painEnteredMs,requestedCategory260,requestedClass269;
 int criticalEnteredMs;
 uint16_t painHeldNode;
 uint64_t revision,selectionSerial,lastSelectionFrame,initTask; } cod1ActorScriptedController_t;
@MOUNT@
typedef struct {
 cod1ActorTurretMount_t turretMount;
 cod1ActorCriticalState_t critical;
 struct { unsigned char pathWords[C1PF_BYTES]; int cell0774; struct {int defaultsightlatency,cell0120;} allocation; } defaults;
 struct { int active,attempt,coverRoot; GscEntityRef enemy; uint64_t receipt; } combat;
 struct { uint64_t frame,goal,replacement; int kind,category,source,timeout; } mapPath;
 struct { uint64_t assignment; float destination[3]; int assigned; } goal;
 uint64_t positionAssignment;
 struct { GscEntityRef gun; uint64_t program; int source; } mapTurret;
 GscEntityRef owner,grenade1164,favoriteEnemy10f8;
 int pathPlanning,alive,criticalBusy,nativeDataInitialized;
 uint64_t goalGraphReceipt,pathGraphReceipt,serial,turretAnimRuntime,turretAnimCatalog;
 unsigned turretAnim11B4;
 cod1ActorScriptedController_t scriptedController;
} cod1ActorRecord_t;
typedef struct { struct { unsigned team; } defaults; struct { unsigned node0040; } rawGoal; uint64_t claimGraph;
 int enemyKnown;GscEntityRef enemy; } cod1SentientRecord_t;
enum {C1T_CAPACITY=1,GSC_TURRET_USE=1,GSC_TURRET_STOP_USE=10,GSC_TURRET_GET=2};
enum {GSC_TURRET_RESULT_VOID=0,GSC_TURRET_RESULT_BOOL,GSC_TURRET_RESULT_ENTITY,
 GSC_TURRET_RESULT_UNDEFINED,GSC_TURRET_RESULT_OWNER_RELEASED};
typedef struct {int kind,boolean;GscEntityRef entity;}GscTurretReply;
typedef struct {int kind,now_ms;GscEntityRef entity,argument;char mode[32];}GscTurretRequest;
typedef struct { int state; } GscSession;
typedef struct { GscEntityRef entity; uint64_t selection_serial,actor_serial,task_serial,main_receipt;
 int frontier,record_present; } GscActorControllerPrefixRun;
typedef struct { cod1ActorLease_t lease; } C1MCPrepared;
typedef struct { int now; uint64_t generation; struct { struct {uint64_t id,program;} bank; } binding; } C1MCRequest;
typedef struct {
 struct { struct { C1MCPrepared owner; } clock; C1MCRequest request; } frame;
 uint64_t firstInit,releasedTurret,customSelection;
 struct {uint64_t selection;int key,previous;} mount;
 const GscActorControllerPrefixRun*returned;
 GscActorControllerPrefixRun completion;
 cod1ActorRecord_t actor;cod1SentientRecord_t sentient;
} C1MapPathOperation;
typedef struct { int kind; } C1AC14Node;
@ENGAGEMENT@
typedef struct { GscEntityRef owner,actor; int used,pendingStateNotify,modelIndex; c1ttConfig_t config;
 struct {uint64_t serial;GscEntityRef owner;} attacker58;
 c1ttState_t tracking; C1TRPlaced placed; float arc[4]; } C1TRecord;
enum {ET_GENERAL=0,ET_MISSILE=1};
typedef struct { struct {float currentOrigin[3],currentAngles[3];int bmodel;}r;
 struct {int modelindex,eType;}s;const char *classname;int client,physicsObject,neverFree; } gentity_t;
typedef struct {int used;uint64_t runtime,catalog;cod1ActorLease_t lease;} C1GARecord;
typedef struct {int used;uint64_t runtime,catalog;cod1ActorLease_t lease;GscEntityRef actor,gun;} C1TARecord;
static C1GARecord cod1GenericActors[2];
static C1TARecord cod1TurretAnimations[1];
static uint64_t cod1GenericMapPeer,cod1GenericReceipt,cod1TurretAnimationReceipt;
static struct {int busy;} cod1TurretAnimationOperation;
static cod1ActorRecord_t cod1Actors[2];
static cod1SentientRecord_t cod1Sentients[2];
static cod1ActorLease_t actors[2];
static struct { int time,spawning,restarted; } level;
static struct { uint64_t epoch,program; } cod1GenericMapOwner;
static int cod1EntityReady=1;
static uint64_t cod1TurretMountBusyEpoch;
static gentity_t g_entities[5];
static struct {GscEntityRef parent;} cod1EntityLinks[5];
static GscEntityRef grenadeAllocation,grenadeFrame;
static C1TRecord gun;
static C1TRecord *const cod1Turrets=&gun;
static C1MapPathOperation operation;
static GscSession scene;
static GscActorControllerPrefixRun resume;
static int active,fail,claim,notices[8],signals,sights,resets,favorite,source,exitKind,drop,retired,relay;
static struct {int integer;}g_debugMove;
#define G_Printf printf
static int ActorMapCoverReplace(void*c,int p,int s,int r,int*out){assert(0);return 0;}
static int ActorMapCombatShape(const cod1ActorRecord_t*a){assert(0);return 0;}
static int ActorMapCriticalRoute(const cod1ActorRecord_t*a){assert(0);return 0;}
static int ActorMapYieldState(const cod1ActorRecord_t*a){assert(0);return 0;}
static int ActorMapCoverTravel(const cod1ActorRecord_t*a){assert(0);return 0;}
static int ActorMapChangedTravelOwner(const cod1ActorRecord_t*a){assert(0);return 0;}
static int ActorPainRelay(const cod1ActorLease_t*l,int n){assert(l==actors&&n==level.time);++relay;return 1;}
#define VectorCopy(a,b) memcpy(b,a,12)
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*b));}
static int G_Cod1EntitySameAllocation(const GscEntityRef*a){
 return ActorRefEqual(a,&gun.owner)||ActorRefEqual(a,&actors[0].entity)||ActorRefEqual(a,&actors[1].entity)||
        ActorRefEqual(a,&grenadeAllocation);
}
static int G_Cod1NativeGrenadeFrameRef(const gentity_t*e,GscEntityRef*out){
 if(e!=g_entities+4||e->s.eType!=ET_MISSILE||!grenadeFrame.epoch)return 0;
 *out=grenadeFrame;return 1;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){return l&&l->actorIndex<2&&!memcmp(l,actors+l->actorIndex,sizeof(*l));}
static int ActorGoalLease(const GscEntityRef*e,cod1ActorLease_t*l){
 for(unsigned i=0;i<2;i++)if(ActorRefEqual(e,&actors[i].entity)){*l=actors[i];return 1;}
 return 0;
}
static int ActorClockLease(const GscEntityRef*r,cod1ActorLease_t*l){return ActorGoalLease(r,l);}
static int ActorDeathLifetime(const cod1ActorRecord_t*a){
 return !a->alive&&a->critical.stack[0]==6&&a->critical.command_count==1&&
   a->critical.commands[0].operation==1&&a->critical.commands[0].state==6;
}
static C1TRecord*TurretFind(const GscEntityRef*g){return g&&ActorRefEqual(g,&gun.owner)?&gun:NULL;}
static int TurretMapGunSelected(void){return active;}
static int ActorLocomotionReady(uint64_t epoch){return !active&&epoch==72;}
static int TurretAnimationMapCurrent(uint64_t receipt){return receipt==91;}
static int TurretBodyClass(const C1TRecord*r,const char*name){return r==&gun&&name&&!strcmp(name,"misc_turret");}
static int ActorOwnerAllowed(const GscEntityRef*r,int mode){return !mode&&ActorRefEqual(r,&gun.owner);}
static int firing;
static int G_Cod1MapPlacedGunFiring(const GscEntityRef*r){return firing&&ActorRefEqual(r,&gun.owner);}
static int ActorMapTreeForLease(const cod1ActorLease_t*l){return ActorLeaseValid(l);}
static int ActorMapPathOwner(C1MapPathOperation*p){
 return p==&operation&&p->frame.request.now==level.time&&p->frame.request.binding.bank.program==777;
}
static int ActorMapPathPlanning(C1MapPathOperation*p){
 unsigned i=p->frame.clock.owner.lease.actorIndex;
 return ActorMapPathOwner(p)&&!memcmp(cod1Actors+i,&p->actor,sizeof(p->actor))&&
        !memcmp(cod1Sentients+i,&p->sentient,sizeof(p->sentient));
}
static int ActorMapRouteGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return ActorLeaseValid(l)&&a==cod1Actors+l->actorIndex&&a->goal.assignment==58;
}
static int ActorMapSightGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,uint64_t graph){
 return (!graph||graph==a->goalGraphReceipt)&&ActorMapRouteGoal(l,a);
}
static int ActorMapNewController(const cod1ActorRecord_t*a,const cod1ActorLease_t*l,uint64_t program){
 return ActorMapRouteGoal(l,a)&&!a->scriptedController.selectionSerial&&program==777;
}
static int ActorMapPainCritical(const cod1ActorRecord_t*a){
 assert(a->turretMount.currentStack[0]!=2);return 0;
}
static int ActorMapPainCriticalShape(const cod1ActorRecord_t*a,int entered){
 assert(entered);return ActorMapPainCritical(a);
}
static int ActorMapOrdinaryStack(const cod1ActorRecord_t*a){
 int state=a->turretMount.currentStack[0];
 return a->critical.stack[0]==state&&(state==4?!a->combat.active:(state==1||state==2)&&a->combat.active);
}
static int ActorClaimRead(const cod1ActorLease_t*l,int n,C1AC14Node*out){
 return n==level.time&&ActorLeaseValid(l)&&out&&fail!=1&&cod1Sentients[l->sentientIndex].claimGraph==17;
}
static int ActorClaimChange(const cod1ActorLease_t*l,int n,const C1AC14Node*choice){
 cod1SentientRecord_t*s=cod1Sentients+l->sentientIndex;
 assert(n==level.time&&ActorLeaseValid(l)&&s->rawGoal.node0040==142&&!choice);
 ++claim;s->rawGoal.node0040=0;s->claimGraph=0;cod1Actors[l->actorIndex].turretMount.claimedNode40=0;return 1;
}
static int ActorMapTurretOrders(const cod1ActorLease_t*l,uint64_t*mask){
 assert(ActorLeaseValid(l)&&mask);*mask=UINT64_C(1)<<35;return fail!=2;
}
static void ActorMapTurretResetOrders(const cod1ActorLease_t*l,uint64_t mask){
 assert(ActorLeaseValid(l)&&mask==(UINT64_C(1)<<35));++resets;
}
static int SentientLeaseForEntity(const GscEntityRef*e,cod1ActorLease_t*l){return ActorGoalLease(e,l);}
static int ActorVisibilityBinding(const cod1ActorRecord_t*a,const cod1ActorLease_t*t){
 return a==cod1Actors&&ActorLeaseValid(t)&&t->actorIndex==1;
}
static int ActorObservationWriteBody(const cod1ActorLease_t*l,const cod1SentientRecord_t*s,const cod1ActorLease_t*t){
 assert(ActorLeaseValid(l)&&ActorLeaseValid(t)&&s==cod1Sentients+1&&resets);++favorite;return 1;
}
static int gsc_session_map_turret_source(const GscSession*s,uint64_t id,uint64_t epoch,const char*module){
 assert(s==&scene&&id==901&&epoch==72&&module);
 assert(!strcmp(module,gun.placed.index==2?"animscripts/mg42/prone":"animscripts/mg42/stand"));
 return source;
}
static int gsc_session_notify_entity(GscSession*s,uint64_t id,const GscEntityRef*entity,
    const char*name,int*n,char*error,size_t cap){
 int which=!strcmp(name,"turretownerchange")?1:!strcmp(name,"turretstatechange")?2:0;
 assert(which&&n&&cap&&error&&s==&scene&&id==901&&ActorRefEqual(entity,&gun.owner));
 if(drop){
  assert(which==1&&!gun.actor.epoch&&!cod1Actors->turretMount.mounted&&retired==4);
  ++signals;return 1;
 }
 assert(!cod1Actors->turretMount.pendingOwnerNotify&&(which==1||!cod1Actors->turretMount.pendingStateNotify));
 assert(ActorRefEqual(&gun.actor,&actors->entity)&&!gun.tracking.trackingState&&resets&&!sights);
 assert(signals<8);notices[signals++]=which;*n=which;
 if(fail==3)++gun.config.minYaw;
 if(fail==4)++cod1Actors->goal.assignment;
 return fail!=5;
}
static int ActorMapPathObserve(C1MapPathOperation*,char*,size_t);
static cod1ActorCriticalState_t ActorStateQueueKernel(const cod1ActorRecord_t*a){return a->critical;}
static void ActorStateQueueCommit(cod1ActorRecord_t*a,const cod1ActorCriticalState_t*q){a->critical=*q;}
static int ActorMapPreviousTurret(const C1MapPathOperation*,const cod1ActorRecord_t*);
static int ActorMapMountedPhysical(const cod1ActorLease_t*);
static int ActorDismountTransfer(const cod1ActorLease_t*l,C1TRecord*r,int now){
 return ActorMapMountedPhysical(l)&&r==&gun&&now==level.time;
}
static void retire(const GscEntityRef*r){assert(ActorRefEqual(r,&actors->entity));++retired;}
#define TurretActorPublisherRetire retire
#define TurretMountedRetire retire
#define TurretFitRetire retire
#define TurretAnimationRetire retire
static int ActorMapCombatOrder(const cod1ActorRecord_t*a,const cod1SentientRecord_t*s){
 return a==cod1Actors&&s==cod1Sentients&&s->enemyKnown&&s->enemy.epoch;
}
static int ActorCustomReturned(const cod1ActorRecord_t*a,uint64_t frame){
 return a==cod1Actors&&a->scriptedController.currentSource==GSC_MAP_CUSTOM&&
         a->scriptedController.lastSelectionFrame==frame&&(frame==68||frame==69);
}
static int ActorCustomResumeOwner(const cod1ActorRecord_t*a){return ActorCustomReturned(a,69);}
static int ActorMapCombatTarget(C1MapEngagement*c,int latency,cod1ActorLease_t*enemy,float*value){
 assert(ActorMapPathPlanning(c->operation));
 if(c->operation->returned)assert(c->operation->returned==&resume&&c->actor->scriptedController.resumed4);
 else if(c->operation->customSelection)assert(ActorCustomReturned(c->actor,c->operation->frame.request.generation));
 else assert(ActorMapPreviousTurret(c->operation,c->actor));
 assert(ActorRefEqual(&c->member->enemy,&actors[1].entity));
 *enemy=actors[1];*value=exitKind==2?0.0f:1.0f;return 1;
}
static int ActorMapCoverAttempt(C1MapEngagement*c,cod1ActorLease_t*enemy,int search){
 assert(ActorLeaseValid(enemy)&&enemy->actorIndex==1&&search);
 c->choice.kind=exitKind==3;return 1;
}
static int ActorMapTakeCover(C1MapEngagement*c,int replace){
 assert(c->choice.kind&&!replace);cod1Sentients->rawGoal.node0040=165;
 cod1Actors->turretMount.claimedNode40=1;return 1;
}
static int ActorMapCoverEnter(void*ctx,int phase,int state,int related,int*out){
 C1MapEngagement*c=ctx;
 if(phase==COD1_ACTOR_STATE_EXIT){
  assert(state==2&&related==1&&exitKind==3&&
         (c->operation->customSelection?ActorCustomReturned(c->actor,68):c->operation->returned==&resume));
 }else assert(phase==COD1_ACTOR_STATE_ENTER&&state==1&&related==2&&exitKind==3);
 assert(c->member->rawGoal.node0040==165&&c->actor->turretMount.claimedNode40);
 *out=0;return 1;
}
static int pendingStop,stopCalls;
static int ActorMapPendingCommand(const cod1ActorRecord_t*a,const void*q){
 return !q&&a==cod1Actors&&pendingStop&&!a->alive&&a->mapPath.frame==a->scriptedController.lastSelectionFrame;
}
static int ActorGoalBuffers(const void*i,size_t a,void*o,size_t b,char*e,size_t c){
 return i&&o&&a==sizeof(GscTurretRequest)&&b==sizeof(GscTurretReply)&&!e&&!c;
}
#define G_Cod1TurretMountRequest(a,b,c,d,e,f) 0
#define G_Cod1TurretMountRead(a,b) 0
@CODE@
static int ActorMapPathObserve(C1MapPathOperation*p,char*err,size_t cap){
 const cod1ActorLease_t*l=&p->frame.clock.owner.lease;
 cod1ActorRecord_t*a=cod1Actors+l->actorIndex;
 if((p->returned||p->customSelection)&&!p->mount.key&&a->turretMount.currentStack[0]==2){
  assert(err&&cap&&ActorMapPathPlanning(p)&&
         (p->customSelection?ActorCustomReturned(a,68):p->returned==&resume));
  assert(a->scriptedController.resumed4&&!cod1Sentients->enemy.epoch);
  if(exitKind==4)cod1Sentients->enemy=actors[1].entity;
  p->sentient=*cod1Sentients;++sights;return fail!=6;
 }
 assert(err&&cap&&ActorMapPathOwner(p)&&ActorMapTurretSightSame(p,l,a,0));
 assert(ActorMapTurretSightSame(p,l,a,17)&&!ActorMapTurretSightSame(p,l,a,18));
 assert(ActorMapMountedPhysical(l)&&ActorMapTurretStack(a)&&!a->pathGraphReceipt);
 ++p->mount.previous;assert(!ActorMapTurretSightSame(p,l,a,0)&&!ActorMapTurretSightSame(p,l,a,17));--p->mount.previous;
 ++p->mount.key;assert(!ActorMapTurretSightSame(p,l,a,0)&&!ActorMapTurretSightSame(p,l,a,17));--p->mount.key;
 ++p->mount.selection;assert(!ActorMapTurretSightSame(p,l,a,0)&&!ActorMapTurretSightSame(p,l,a,17));--p->mount.selection;
 p->actor=*a;p->sentient=cod1Sentients[l->sentientIndex];++sights;return fail!=6;
}
static void start(int state,int weapon,int tracking,int mode){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 memset(&operation,0,sizeof(operation));memset(&gun,0,sizeof(gun));
 memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));
 memset(g_entities,0,sizeof(g_entities));memset(&resume,0,sizeof(resume));
 memset(cod1EntityLinks,0,sizeof(cod1EntityLinks));
 grenadeFrame=grenadeAllocation=(GscEntityRef){72,4,1};g_entities[4].s.eType=ET_MISSILE;
 fail=claim=signals=sights=resets=favorite=exitKind=drop=retired=0;active=1;
 level.time=1100;cod1GenericMapOwner.epoch=72;cod1GenericMapOwner.program=777;
 gun.used=1;gun.owner=(GscEntityRef){72,3,7};gun.placed.index=weapon;gun.placed.rifle=9;
 gun.placed.stance=c1trBipod[weapon].stanceId;
 strcpy(gun.placed.weapon.script,c1trBipod[weapon].script);
 gun.tracking.trackingState=tracking;gun.tracking.flags=0x5fa;
 gun.arc[1]=80;gun.arc[0]=49;g_entities[3].r.currentOrigin[0]=50;
 for(unsigned i=0;i<2;i++){
  cod1ActorRecord_t*b=cod1Actors+i;
  actors[i]=(cod1ActorLease_t){{72,i+1,19},i,i,5+i};
  b->alive=b->nativeDataInitialized=1;b->owner=actors[i].entity;
  b->serial=b->turretMount.serial=actors[i].serial;
  b->turretMount.initialized=b->turretMount.claimedNode40Known=b->turretMount.blocker1164Known=1;
  b->turretMount.requestedGun=gun.owner;
  b->turretMount.currentStack[0]=b->critical.stack[0]=i?4:state;
  b->goalGraphReceipt=17;b->goal.assignment=58;b->goal.destination[0]=45;
  g_entities[i+1].r.currentOrigin[0]=35;
 }
 if(state==1){
  cod1Sentients->rawGoal.node0040=142;cod1Sentients->claimGraph=17;
  a->turretMount.claimedNode40=1;
 }
 if(state!=4){a->combat.active=1;a->combat.enemy=actors[1].entity;}
 a->favoriteEnemy10f8=actors[1].entity;
 a->defaults.cell0774=112;a->pathGraphReceipt=17;
 C1PFSetWord(a->defaults.pathWords,0x380,1);
 a->turretAnim11B4=58;a->turretAnimRuntime=54;a->turretAnimCatalog=67;
 m->initTask=50;m->revision=2;
 operation.frame.request.binding.bank.id=901;operation.frame.request.binding.bank.program=777;
 operation.frame.request.now=level.time;operation.frame.request.generation=68;
 if(mode==1)operation.firstInit=m->initTask;
 else{
  m->selectionSerial=20;m->lastSelectionFrame=67;
  if(mode==2){
   m->currentSource=4;m->resumed4=1;resume.entity=actors->entity;resume.actor_serial=actors->serial;
   resume.selection_serial=20;resume.task_serial=35;resume.main_receipt=82;
   resume.frontier=GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD;
  }else{
   a->mapPath.frame=67;a->mapPath.goal=58;
   m->currentSource=a->mapPath.source=state==1?7:state==2?5:1;
  }
 }
}
static int visit(unsigned i,const GscActorControllerPrefixRun*run){
 char error[128]={0};
 int selected=-1;
 C1MapEngagement input={actors+i,cod1Actors+i,cod1Sentients+i,level.time,&operation,&scene,901};
 operation.frame.clock.owner.lease=actors[i];
 return ActorMapTurretVisit(&input,run,&selected,error,sizeof(error))?selected:-1;
}
static void check(int state,int weapon,int tracking,int mode){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 start(state,weapon,tracking,mode);
 gun.attacker58.owner=actors[1].entity;gun.attacker58.serial=actors[1].serial;
 assert(visit(0,mode==2?&resume:NULL)==1&&claim==(state==1)&&resets==1&&sights==1&&favorite==1);
 assert(!gun.attacker58.serial&&!gun.attacker58.owner.epoch);
 assert(signals==1+!!tracking&&notices[0]==1&&(!tracking||notices[1]==2));
 assert(a->turretMount.relativeOrigin[0]==-15&&ActorMapMountedPhysical(actors));
 assert(!a->combat.active&&!a->combat.enemy.epoch&&!a->turretMount.claimedNode40);
 assert(!a->critical.command_count&&!a->defaults.cell0774&&!C1PFWord(a->defaults.pathWords,0x380));
 assert(a->mapPath.source==source&&a->mapPath.goal==58&&a->mapPath.frame==68&&!a->mapPath.kind);
 assert(a->mapPath.category==7&&a->goal.destination[0]==45&&m->revision==3&&m->base_entered_ms==1100);
 assert(gun.config.minYaw==-80&&gun.config.maxYaw==49&&gun.tracking.flags==0x502);
 assert(!a->turretAnim11B4&&!a->turretAnimRuntime&&!a->turretAnimCatalog);
 assert(visit(1,NULL)==0&&!cod1Actors[1].turretMount.requestedGun.epoch&&ActorMapMountedPhysical(actors));
 m->currentSource=source;m->selectionSerial++;m->lastSelectionFrame=68;m->resumed4=0;
 memset(&operation.mount,0,sizeof(operation.mount));operation.firstInit=0;operation.returned=NULL;
 level.time=operation.frame.request.now=1150;operation.frame.request.generation++;
 gun.tracking.trackingState=2;
 assert(visit(0,NULL)==1&&signals==1+!!tracking&&sights==2&&favorite==2&&resets==1);
 assert(gun.tracking.trackingState==2&&a->mapPath.frame==69&&m->base_entered_ms==1100);
}
static void leave(int kind,int mode){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 GscTurretReply reply={0};
 int next=!kind?4:kind==3?1:2;
 start(4,kind%3,0,0);
 assert(visit(0,NULL)==1&&signals==1);
 exitKind=kind;
 m->currentSource=source;m->selectionSerial++;m->lastSelectionFrame=68;
 memset(&operation.mount,0,sizeof(operation.mount));
 level.time=operation.frame.request.now=1150;operation.frame.request.generation++;
 gun.tracking.flags|=0x200;
 if(mode==2){drop=1;gun.tracking.flags|=0x80;}
 else{
  assert(TurretActorStop(actors,level.time,&reply)&&reply.kind==GSC_TURRET_RESULT_OWNER_RELEASED);
  assert(ActorRefEqual(&reply.entity,&gun.owner)&&!gun.actor.epoch&&ActorMapTurretStack(a));
  assert(TurretActorStop(actors,level.time,&reply)&&reply.kind==GSC_TURRET_RESULT_VOID);
  if(mode==1){
   gun.actor=actors[1].entity;
   a->turretMount.requestedGun=gun.owner;
  }
  if(mode==3){
   m->currentSource=a->mapPath.source=GSC_MAP_CUSTOM;
   m->lastSelectionFrame=a->mapPath.frame=operation.frame.request.generation;
   m->resumed4=1;operation.customSelection=++m->selectionSerial;
   assert(!ActorMapTurretStack(a));
  }
 }
 cod1Sentients->enemyKnown=1;
 if(kind)cod1Sentients->enemy=actors[1].entity;
 assert(visit(0,NULL)==0&&signals==1+drop&&retired==4&&sights==1&&!(gun.tracking.flags&0x200));
 assert(ActorMapPreviousTurret(&operation,a)&&!a->turretMount.mounted&&!a->turretMount.requestedGun.epoch);
 assert(a->turretMount.currentStack[0]==next&&a->critical.stack[0]==next&&!a->critical.command_count);
 assert(m->base_entered_ms==1150&&m->revision==4&&a->goal.assignment==58&&a->goal.destination[0]==45);
 if(mode==1)assert(ActorRefEqual(&gun.actor,&actors[1].entity));else assert(!gun.actor.epoch);
 if(kind)assert(a->combat.active&&ActorRefEqual(&a->combat.enemy,&actors[1].entity));
 if(kind==3)assert(cod1Sentients->rawGoal.node0040==165);
 else{
  assert(m->timer28==(kind==1?200:kind==2?202:500)&&m->timer2c==1200);
  assert(m->timer34==(kind?1700:3150));
 }
 ++m->selectionSerial;assert(!ActorMapPreviousTurret(&operation,a));--m->selectionSerial;
 ++a->mapTurret.program;assert(!ActorMapPreviousTurret(&operation,a));--a->mapTurret.program;
 ++m->lastSelectionFrame;assert(!ActorMapPreviousTurret(&operation,a));--m->lastSelectionFrame;
}
static void lethal(int early){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorLease_t shot;
 GscTurretReply reply={0};
 char error[128]={0};
 C1MapEngagement c={actors,a,cod1Sentients,1150,&operation,&scene,901};
 start(4,1,1,0);assert(visit(0,NULL)==1&&signals==2);
 assert(TurretMountedShotLease(&gun,level.time,&shot)&&shot.serial==actors->serial);
 a->scriptedController.currentSource=source;a->scriptedController.lastSelectionFrame=68;
 ++a->scriptedController.selectionSerial;
 if(early){
  assert(TurretActorStop(actors,1100,&reply));
  gun.actor=actors[1].entity;
 }
 a->alive=0;assert(Cod1ActorCriticalAppend(&a->critical,1,6));a->critical.stack[0]=6;
 assert(ActorMapGunnerDeath(a)&&ActorMapMountedPhysical(actors)==!early);
 assert(!TurretMountLease(&a->owner,&operation.frame.clock.owner.lease));
 assert(!TurretMountedShotLease(&gun,level.time,&shot));
 firing=1;
 assert(TurretMountedShotLease(&gun,level.time,&shot)==!early);
 assert(!TurretMountedShotLease(&gun,level.time+1,&shot));
 if(!early){
  ++gun.actor.generation;assert(!TurretMountedShotLease(&gun,level.time,&shot));--gun.actor.generation;
  active=0;assert(!TurretMountedShotLease(&gun,level.time,&shot));active=1;
  a->critical.commands[0].state=7;assert(!TurretMountedShotLease(&gun,level.time,&shot));a->critical.commands[0].state=6;
  assert(TurretMountedShotLease(&gun,level.time,&shot)&&shot.serial==actors->serial);
 }
 firing=0;
 level.time=operation.frame.request.now=1150;operation.frame.request.generation++;
 drop=1;
 ++a->mapTurret.program;assert(!ActorMapTurretDeathExit(&c,error,sizeof(error)));--a->mapTurret.program;
 if(!early){
  ++gun.actor.generation;assert(!ActorMapTurretDeathExit(&c,error,sizeof(error)));--gun.actor.generation;
  g_entities[3].r.currentAngles[0]+=1;
  assert(!ActorMapTurretDeathExit(&c,error,sizeof(error)));g_entities[3].r.currentAngles[0]-=1;
 }
 assert(signals==2&&ActorMapTurretDeathExit(&c,error,sizeof(error))&&retired==4);
 assert(!a->turretMount.mounted&&ActorMapGunnerDeath(a)&&!ActorMapMountedPhysical(actors));
 assert(ActorMapTurretDeathExit(&c,error,sizeof(error))&&signals==3-early&&retired==4);
 if(early)assert(ActorRefEqual(&gun.actor,&actors[1].entity));else assert(!gun.actor.epoch);
}
static void gunHits(void){
 static const unsigned enemy[]={0,2,1,0,0};
 for(unsigned team=0;team<5;++team)for(unsigned from=0;from<5;++from){
  C1GunPain hit={0},again={0};
  cod1ActorRecord_t*a=cod1Actors;
  cod1ActorLease_t stale;
  start(4,1,0,0);
  assert(visit(0,NULL)==1&&signals==1);
  a->scriptedController.currentSource=source;a->scriptedController.selectionSerial++;
  cod1Sentients[0].defaults.team=team;cod1Sentients[1].defaults.team=from;
  C1TRecord before=gun;
  stale=actors[1];stale.serial++;
  assert(!ActorGunnerHitPlan(actors,&stale,&hit));
  gun.actor.generation++;assert(!ActorGunnerHitPlan(actors,actors+1,&hit));gun.actor.generation--;
  cod1TurretMountBusyEpoch=72;assert(!ActorGunnerHitPlan(actors,actors+1,&hit));cod1TurretMountBusyEpoch=0;
  assert(ActorGunnerHitPlan(actors,actors+1,&hit)&&!hit.stop&&!memcmp(&before,&gun,sizeof(before)));
  if(from!=enemy[team]){assert(!hit.gun.epoch);continue;}
  assert(ActorRefEqual(&hit.gun,&gun.owner));
  assert(ActorGunnerHitCommit(actors,actors+1,&hit)&&a->turretMount.mounted);
  assert(!ActorGunnerHitCommit(actors,actors+1,&hit)&&!retired);
  assert(Cod1ActorPlanPush(&a->critical,7)==1);
  assert(ActorGunnerHitPlan(actors,actors+1,&again)&&again.stop&&ActorRefEqual(&again.gun,&gun.owner));
  again.gun.generation++;assert(!ActorGunnerHitCommit(actors,actors+1,&again));again.gun.generation--;
  assert(ActorGunnerHitCommit(actors,actors+1,&again)&&!a->turretMount.mounted&&retired==4);
  assert(!gun.actor.epoch&&!a->turretMount.requestedGun.epoch&&ActorMapTurretStack(a));
  assert(!ActorGunnerHitCommit(actors,actors+1,&again)&&retired==4);
  memset(&again,0,sizeof(again));
  assert(ActorGunnerHitPlan(actors,actors+1,&again)&&!again.gun.epoch);
 }
}
static void trainingMount(void){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorTurretMount_t*m=&a->turretMount;
 start(4,1,0,1);
 active=0;level.time=15000;
 cod1GenericMapOwner.epoch=cod1GenericMapOwner.program=cod1GenericMapPeer=0;
 cod1GenericReceipt=cod1TurretAnimationReceipt=91;cod1TurretAnimationOperation.busy=0;
 gun.actor=actors->entity;gun.modelIndex=g_entities[3].s.modelindex=17;
 g_entities[3].classname="misc_turret";gun.tracking.flags=0x100;
 m->currentStack[0]=a->critical.stack[0]=3;m->mounted=1;m->occupiedGun=gun.owner;
 assert(TurretMountRelative(m,&actors->entity,&gun.owner));
 *cod1GenericActors=(C1GARecord){1,30,7,*actors};
 *cod1TurretAnimations=(C1TARecord){1,30,7,*actors,actors->entity,gun.owner};
 cod1Sentients[0].defaults.team=cod1Sentients[1].defaults.team=2;
}
static void trainingHits(void){
 cod1ActorRecord_t*a=cod1Actors;
 C1GunPain hit={0};
 C1ScriptDamage damage;
 cod1ActorCriticalState_t pending;
 const float direction[]={1,0,0};
 trainingMount();
 C1TRecord before=gun;
 /* A friendly hit still goes through damage and PUSH 7 without changing gun ownership. */
 assert(!ActorMapMountedPhysical(actors)&&!ActorMapTurretStack(a));
 assert(SDAreaPlan(178,direction,1,350,1,&a->critical,&damage)&&damage.take==178&&damage.after==172);
 assert(ActorGunnerHitPlan(actors,actors+1,&hit)&&!hit.gun.epoch&&!hit.stop);
 assert(SDQueuePlan(&a->critical,damage.after<=0,3,0,&pending)==SD_PENDING);
 ActorStateQueueCommit(a,&pending);
 assert(ActorGunnerHitPlan(actors,actors+1,&hit)&&!memcmp(&before,&gun,sizeof(gun)));
 a->critical.commands[0].state=8;assert(!ActorGunnerHitPlan(actors,actors+1,&hit));
#define STALE(x) do{trainingMount();x;assert(!ActorGunnerHitPlan(actors,actors+1,&hit));}while(0)
 STALE(cod1GenericMapOwner.program=777);STALE(cod1GenericMapPeer=77);
 STALE(a->mapTurret.program=777);STALE(a->mapTurret.gun=gun.owner);
 STALE(a->mapTurret.source=32);STALE(a->scriptedController.selectionSerial=92);
 STALE(cod1GenericReceipt++);STALE(cod1TurretAnimationOperation.busy=1);
 STALE(cod1GenericActors->lease.serial++);STALE(cod1GenericActors->runtime++);
 STALE(cod1TurretAnimations->catalog++);STALE(cod1TurretAnimations->used=0);
 STALE(cod1TurretAnimations->lease.entity.generation++);STALE(cod1TurretAnimations->gun.generation++);
 STALE(gun.actor.generation++);STALE(g_entities[3].r.currentAngles[0]++);
 STALE(g_entities[1].r.currentOrigin[1]++);STALE(a->turretMount.requestedGun.generation++);
 STALE(a->turretMount.pendingStand=1);STALE(a->critical.stack[0]=4);
#undef STALE
 trainingMount();cod1Sentients[1].defaults.team=1;
 assert(ActorGunnerHitPlan(actors,actors+1,&hit)&&!hit.stop&&ActorRefEqual(&hit.gun,&gun.owner));
 assert(ActorGunnerHitCommit(actors,actors+1,&hit)&&gun.attacker58.serial==actors[1].serial);
 assert(ActorGunnerHitPlan(actors,actors+1,&hit)&&hit.stop);
 puts("PASS Training gunner ownership, friendly and enemy hits, pending pain and stale mounts");
}
static void injury(int mode){
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 char error[128]={0};
 C1MapOverlay p={{actors,a,cod1Sentients,1150,&operation,&scene,901},error,sizeof(error)};
 GscTurretReply reply={0};
 start(4,mode%3,0,0);relay=0;
 assert(visit(0,NULL)==1&&signals==1);
 m->currentSource=source;m->selectionSerial++;m->lastSelectionFrame=68;
 memset(&operation.mount,0,sizeof(operation.mount));
 level.time=operation.frame.request.now=1150;operation.frame.request.generation++;
 C1GunPain hit={0};
 cod1Sentients[0].defaults.team=1;cod1Sentients[1].defaults.team=2;
 assert(ActorGunnerHitPlan(actors,actors+1,&hit)&&!hit.stop&&ActorRefEqual(&hit.gun,&gun.owner));
 assert(ActorGunnerHitCommit(actors,actors+1,&hit)&&gun.attacker58.serial==actors[1].serial);
 assert((gun.tracking.flags&0x10)&&ActorRefEqual(&gun.attacker58.owner,&actors[1].entity));
 assert(Cod1ActorPlanPush(&a->critical,7)==1&&ActorMapTurretStack(a));
 a->critical.commands[0].state=8;assert(!ActorMapTurretStack(a));a->critical.commands[0].state=7;
 a->critical.commands[0].operation=1;assert(!ActorMapTurretStack(a));a->critical.commands[0].operation=2;
 drop=1;sights=0;
 assert(ActorPainConsume(&p,0)&&ActorMapPainCurrent(a)&&ActorMapTurretStack(a));
 assert(ActorRefEqual(&a->turretMount.requestedGun,&gun.owner)&&!a->turretMount.mounted);
 assert(m->force250&&signals==2&&retired==4&&!gun.actor.epoch&&!relay);
 m->currentSource=a->mapPath.source=GSC_MAP_PAIN;m->force250=0;m->selectionSerial++;
 a->mapPath.frame=m->lastSelectionFrame=69;a->mapPath.category=4;a->defaults.allocation.cell0120=1;
 assert(ActorMapTurretStack(a)&&ActorMapPainSource(a));
 level.time=operation.frame.request.now=p.combat.now=1200;operation.frame.request.generation++;
 cod1Sentients->enemyKnown=1;
 if(mode==1){
  assert(TurretActorStop(actors,level.time,&reply)&&reply.kind==GSC_TURRET_RESULT_VOID);
 }else if(mode==2||mode==3){
  cod1ActorTurretMount_t*other=&cod1Actors[1].turretMount;
  gun.actor=actors[1].entity;other->mounted=1;other->currentStack[0]=3;
  other->occupiedGun=other->requestedGun;
  assert(TurretMountRelative(other,&actors[1].entity,&gun.owner));
  if(mode==3)cod1Sentients->enemy=actors[1].entity;
 }
 drop=0;
 assert(ActorPainConsume(&p,1)&&relay==1&&!a->turretMount.currentTop&&!a->critical.top);
 assert(a->goal.assignment==58&&a->goal.destination[0]==45);
 if(mode==0){
  assert(ActorMapTurretStack(a)&&ActorMapMountedPhysical(actors));
  assert(signals==3&&resets==2&&(gun.tracking.flags&0x10));
  assert(ActorRefEqual(&gun.attacker58.owner,&actors[1].entity)&&gun.attacker58.serial==actors[1].serial);
  assert(visit(0,NULL)==1&&signals==3&&sights==1&&a->mapPath.frame==70);
 }else{
  assert(signals==2&&resets==1&&!a->turretMount.mounted&&!a->turretMount.requestedGun.epoch);
  assert(ActorMapPreviousTurret(&operation,a)&&a->turretMount.currentStack[0]==(mode==3?2:4));
  if(mode>1)assert(ActorRefEqual(&gun.actor,&actors[1].entity));
 }
}
static void refused(void){
 cod1ActorRecord_t a=*cod1Actors;
 cod1SentientRecord_t s=*cod1Sentients;
 C1TRecord r=gun;
 assert(visit(0,NULL)==-1&&!signals&&!claim&&!sights&&!resets);
 assert(!memcmp(&a,cod1Actors,sizeof(a))&&!memcmp(&s,cod1Sentients,sizeof(s))&&!memcmp(&gun,&r,sizeof(r)));
}
/* Red Square: a gunner already on the MG observes a nearby grenade between visits. */
static void observedStart(void){
 cod1ActorRecord_t*a=cod1Actors;
 start(4,1,0,0);
 assert(visit(0,NULL)==1&&signals==1&&notices[0]==1&&sights==1);
 a->scriptedController.currentSource=source;
 a->scriptedController.selectionSerial++;a->scriptedController.lastSelectionFrame=68;
 memset(&operation.mount,0,sizeof(operation.mount));
 level.time=operation.frame.request.now=11600;operation.frame.request.generation++;
 a->grenade1164=grenadeFrame;
}
static void observedRefused(void){
 cod1ActorRecord_t a=*cod1Actors;
 cod1SentientRecord_t s=*cod1Sentients;
 C1TRecord r=gun;
 assert(visit(0,NULL)==-1&&signals==1&&sights==1&&favorite==1&&resets==1&&!retired);
 assert(!memcmp(&a,cod1Actors,sizeof(a))&&!memcmp(&s,cod1Sentients,sizeof(s))&&!memcmp(&gun,&r,sizeof(r)));
}
static int observedGrenade(void){
 cod1ActorRecord_t*a=cod1Actors;
 start(4,1,0,0);a->grenade1164=grenadeFrame;refused();
 observedStart();
 C1TRecord r=gun;
 cod1ActorTurretMount_t mount=a->turretMount;
 if(visit(0,NULL)!=1)return 0;
 assert(ActorMapMountedPhysical(actors)&&ActorMapTurretStack(a)&&ActorRefEqual(&gun.actor,&actors->entity));
 assert(!memcmp(&r,&gun,sizeof(r))&&!memcmp(&mount,&a->turretMount,sizeof(mount)));
 assert(ActorRefEqual(&a->grenade1164,&grenadeFrame)&&a->mapPath.frame==69);
 assert(signals==1&&sights==2&&favorite==2&&resets==1&&!retired);
#define REJECT_OBS(x) do{observedStart();x;observedRefused();}while(0)
 REJECT_OBS(++grenadeAllocation.generation);
 REJECT_OBS(++grenadeFrame.generation);
 REJECT_OBS(grenadeFrame.epoch=0);
 REJECT_OBS(g_entities[4].s.eType=ET_GENERAL);
 REJECT_OBS(cod1EntityLinks[4].parent=actors[1].entity);
 REJECT_OBS(a->grenade1164=actors[1].entity);
 REJECT_OBS(++a->grenade1164.epoch);
 REJECT_OBS(a->grenade1164=(GscEntityRef){.slot=4});
 REJECT_OBS(a->grenade1164=(GscEntityRef){.generation=1});
 REJECT_OBS(a->turretMount.blocker1164=1);
 REJECT_OBS(a->turretMount.blocker1164Known=0);
 REJECT_OBS(gun.actor=(GscEntityRef){0});
 REJECT_OBS(gun.actor=actors[1].entity);
 REJECT_OBS(++a->turretMount.occupiedGun.generation);
 REJECT_OBS(++a->turretMount.requestedGun.generation);
 REJECT_OBS(++a->mapTurret.gun.generation);
 REJECT_OBS(++a->mapTurret.program);
 REJECT_OBS(++a->mapTurret.source);
#undef REJECT_OBS
 return 1;
}
static void scripted_resume(int kind,int custom){
 char error[128]={0};
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorScriptedController_t*m=&a->scriptedController;
 C1MapOverlay p={{actors,a,cod1Sentients,1100,&operation,&scene,901},error,sizeof(error)};
 start(2,0,0,2);
 exitKind=kind;
 operation.frame.clock.owner.lease=actors[0];
 operation.returned=&resume;operation.completion=resume;
 memset(&a->turretMount.requestedGun,0,sizeof(a->turretMount.requestedGun));
 assert(ActorMapClearPath(a,g_entities[1].r.currentOrigin));
 m->timer28=215;m->base_entered_ms=600;
 a->combat.receipt=a->goalGraphReceipt;cod1Sentients->enemyKnown=1;
 if(kind&&kind!=4)cod1Sentients->enemy=actors[1].entity;
 a->combat.enemy=cod1Sentients->enemy;
 operation.actor=*a;operation.sentient=*cod1Sentients;
 operation.returned=NULL;assert(!ActorMapResumeScriptedCombat(&p));operation.returned=&resume;
 ++resume.task_serial;assert(!ActorMapResumeScriptedCombat(&p));--resume.task_serial;
 ++operation.actor.goal.assignment;assert(!ActorMapResumeScriptedCombat(&p));--operation.actor.goal.assignment;
 ++operation.sentient.enemy.generation;assert(!ActorMapResumeScriptedCombat(&p));--operation.sentient.enemy.generation;
 ++a->critical.command_count;++operation.actor.critical.command_count;
 assert(!ActorMapResumeScriptedCombat(&p));--a->critical.command_count;--operation.actor.critical.command_count;
 if(custom){
  operation.customSelection=m->selectionSerial;
  assert(!ActorMapResumeScriptedCombat(&p));operation.returned=NULL;
  assert(!ActorMapResumeScriptedCombat(&p));
  m->currentSource=GSC_MAP_CUSTOM;m->lastSelectionFrame=operation.frame.request.generation;
  operation.actor=*a;
  ++operation.customSelection;assert(!ActorMapResumeScriptedCombat(&p));--operation.customSelection;
  ++operation.frame.request.generation;assert(!ActorMapResumeScriptedCombat(&p));--operation.frame.request.generation;
  operation.returned=&resume;assert(!ActorMapResumeScriptedCombat(&p));operation.returned=NULL;
 }
 assert(!sights&&!signals&&m->revision==2);
 assert(ActorMapResumeScriptedCombat(&p));
 int next=!kind?4:kind==3?1:2;
 assert(a->turretMount.currentStack[0]==next&&a->critical.stack[0]==next);
 assert(!a->turretMount.currentTop&&!a->critical.top&&!a->critical.command_count);
 assert(m->base_entered_ms==(next==2?600:1100)&&m->revision==3&&m->resumed4);
 assert(a->goal.assignment==58&&a->goalGraphReceipt==17&&m->selectionSerial==20);
 assert(sights==(!kind||kind==4)&&!signals&&!resets);
 assert(ActorRefEqual(&a->combat.enemy,&cod1Sentients->enemy));
 if(next==4)assert(!a->combat.active&&!a->combat.receipt&&m->timer28==500);
 else if(next==1)assert(a->combat.active&&a->turretMount.claimedNode40&&cod1Sentients->rawGoal.node0040==165);
 else assert(a->combat.active&&a->combat.receipt==17&&m->timer28==(kind==2?202:200));
}
static int stop_current(void*context){
 int k=*(int*)context;
 ++stopCalls;
 if(k==16)cod1Actors->turretMount.requestedGun=gun.owner;
 if(k==17)++cod1Actors->scriptedController.selectionSerial;
 if(k==18)cod1Actors->alive=1;
 if(k==19)gun.actor=actors->entity;
 if(k==20)pendingStop=0;
 if(k==21)++cod1Actors->turretMount.serial;
 return k!=15;
}
static void pending_stop(void){
 for(int k=0;k<=21;k++){
  GscTurretRequest q={0};
  GscTurretReply out={0},before;
  cod1ActorRecord_t*a=cod1Actors;
  cod1ActorTurretMount_t*t=&a->turretMount;
  cod1ActorRecord_t saved;
  C1TRecord snapshot;
  start(2,2,0,0);a->alive=0;pendingStop=1;stopCalls=0;
  memset(&t->requestedGun,0,sizeof(t->requestedGun));
  q.entity=actors->entity;q.kind=GSC_TURRET_STOP_USE;q.now_ms=level.time;
  out.kind=-1;before=out;
  switch(k){
   case 1:gun.actor=actors[1].entity;break;
   case 2:t->requestedGun=gun.owner;break;
   case 3:t->occupiedGun=gun.owner;break;
   case 4:t->mounted=1;break;
   case 5:gun.actor=actors->entity;break;
   case 6:pendingStop=0;break;
   case 7:t->serial++;break;
   case 8:t->pendingOwnerNotify=1;break;
   case 9:q.kind=GSC_TURRET_GET;break;
   case 10:q.kind=GSC_TURRET_USE;break;
   case 11:q.entity.generation++;break;
   case 12:q.now_ms++;break;
   case 13:cod1TurretMountBusyEpoch=72;break;
   case 14:t->requestedGun.slot=1;break;
  }
  saved=*a;snapshot=gun;
  assert(TurretActorControl(&q,&out,NULL,0,stop_current,&k)==(k<2));
  if(k<2)assert(out.kind==GSC_TURRET_RESULT_VOID&&stopCalls==1);
  else assert(!memcmp(&out,&before,sizeof(out)));
  if(k>=15)assert(stopCalls==1);
  if(k<16)assert(!memcmp(a,&saved,sizeof(saved))&&!memcmp(&gun,&snapshot,sizeof(gun)));
  cod1TurretMountBusyEpoch=0;
 }
}
int main(void){
 pending_stop();
 trainingHits();
 int count=0;
 for(int k=0;k<5;k++){scripted_resume(k,0);scripted_resume(k,1);}
 puts("PASS scripted combat resumes for lost, visible, hidden, covered and reacquired targets");
 for(source=GSC_MAP_TURRET_FIRST;source<GSC_MAP_TURRET_LIMIT;source++)
  for(int weapon=0;weapon<3;weapon++)for(int tracking=0;tracking<3;tracking++){
   check(1,weapon,tracking,0);check(2,weapon,tracking,0);
   for(int mode=0;mode<3;mode++)check(4,weapon,tracking,mode);
   count+=5;
  }
 for(source=GSC_MAP_TURRET_FIRST;source<GSC_MAP_TURRET_LIMIT;source++)
  {
   if(!observedGrenade()){fputs("FAIL mounted gunner observing a live grenade\n",stderr);return 1;}
   for(int mode=0;mode<3;mode++)for(int kind=0;kind<4;kind++)leave(kind,mode);
   for(int kind=0;kind<3;kind++)leave(kind,3);
   gunHits();lethal(0);lethal(1);for(int mode=0;mode<4;mode++)injury(mode);
  }
 puts("PASS mounted grenade observations, unchanged gun ownership and rejected stale or inconsistent visits");
 start(1,0,1,0);refused();source=31;refused();source=32;
#define BAD(x) do{start(1,0,1,0);x;refused();}while(0)
 BAD(active=0);BAD(fail=1);BAD(fail=2);BAD(gun.placed.stance=2);
 BAD(cod1Actors->turretMount.requestedGun.generation++);BAD(cod1Actors->turretMount.pendingStand=1);
 BAD(cod1Actors->turretMount.blocker1164=1);BAD(cod1Actors->grenade1164=actors[1].entity);
 BAD(cod1Actors->critical.command_count=1);BAD(cod1Actors->critical.stack[0]=2);
 BAD(gun.tracking.trackingState=3);BAD(gun.arc[0]=181);BAD(g_entities[1].r.currentAngles[0]=4600);
 BAD(cod1Actors->scriptedController.revision=UINT64_MAX);BAD(gun.pendingStateNotify=1);
 BAD(operation.frame.request.binding.bank.id++);BAD(cod1Actors->turretMount.claimedNode40Known=0);
 start(1,3,0,0);refused();
 for(int i=3;i<=6;i++){
  start(1,2,2,0);fail=i;assert(visit(0,NULL)==-1&&claim==1&&signals==(i==6?2:1));
  assert(cod1Actors->turretMount.pendingOwnerNotify==(i==5)&&sights==(i==6));
 }
 printf("PASS %d state-3 entries, 800 gun hit team pairs, 160 second hits, 64 lethal releases, 128 injuries, 384 ordinary and 96 custom returns, 32 MAIN keys, 3 stances, competing requests, retained visits, preflight and callback refusals\n",count);
 return 0;
}
"""


def production():
    def read(name):
        p = Path("gsc_host") / f"g_cod1_{name}.inc"
        return next((root / p).read_text(encoding="utf-8") for root in (OVERLAY, GAME) if (root / p).is_file())

    def function(text, name):
        start = re.search(r"^static (?:void|int) " + name + r"\([^;{]+\)\s*\{", text, re.M).start()
        return text[start:text.index("\n}", start)+2]

    controller = read("actor_scripted_controller")
    mount = read("turret_mount_host")
    pain = read("actor_map_pain")
    combat = read("actor_map_combat")
    visit = read("actor_map_turret")
    header = (OVERLAY / "g_cod1_actor.h").read_text(encoding="utf-8")
    end = header.index("} cod1ActorTurretMount_t;") + len("} cod1ActorTurretMount_t;")
    member = header[header.rindex("typedef struct {", 0, end):end]
    engagement = combat[combat.index("typedef struct {"):combat.index("} C1MapEngagement;")+len("} C1MapEngagement;")]
    finish = read("actor_damage_finish")
    gun = finish[finish.index("typedef struct { GscEntityRef gun; int stop;"):finish.index("static int ActorDamageProjection(")]
    turret = read("turret_host")
    calls = turret[turret.index("typedef struct {const GscTurretRequest *input;"):
                   turret.index("/* 68AC0")]
    stop = turret[turret.index("static int TurretActorStop("):turret.index('#include "../cod1_gsc/gsc_session.h"', turret.index("static int TurretActorStop("))]
    code = [function(controller, "ActorControllerActualRead"), function(controller, "ActorControllerActualCommit"),
            function(read("turret_host"), "TurretRecordModule"), function(mount, "TurretMountLease"),
            function(read("actor_locomotion_select"), "ActorMapGunnerDeath"),
            function(mount, "TurretMountRelative"), function(mount, "TurretMountOccupantLease"),
            function(mount, "TurretMountOwnerCurrent"),
            function(read("turret_animation_host"), "TurretAnimationLive"),
            function(read("turret_shot_host"), "TurretMountedShotLease"),
            function(read("actor_generic_host"), "ActorMapMountedPhysical"),
            function(read("actor_locomotion_select"), "ActorMapPainCurrent"),
            function(read("actor_locomotion_select"), "ActorMapPainSource"),
            function(read("actor_locomotion_select"), "ActorMapPainStack"),
            function(read("actor_locomotion_select"), "ActorMapTurretStack"),
            function(pain, "ActorMapRetirePath"), function(pain, "ActorMapRetireCommit"),
            function(pain, "ActorMapReleaseClaim"), function(pain, "ActorMapClearPath"),
            function(combat, "ActorMapCombatTimer"), function(combat, "ActorMapOpenCombat"),
            function(pain, "ActorMapResumeGoal"),
        function(combat, "ActorMapEnterCombat"),
            calls, stop, gun,
            pain[pain.index("typedef struct {"):pain.index("static int ActorMapReleaseClaim")],
            function(pain, "ActorMapOverlayTransition"), function(pain, "ActorPainConsume"),
            function(pain, "ActorMapResumeScriptedCombat"),
            visit[visit.index("static int ActorMapTurretEnter("):]]
    return CHECK.replace("@MOUNT@", member).replace("@ENGAGEMENT@", engagement).replace("@CODE@", "\n".join(code))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "visit.c").write_text(production(), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", OVERLAY, "/I", GAME, *flags,
                        "visit.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "visit.exe"], check=True, cwd=path)
