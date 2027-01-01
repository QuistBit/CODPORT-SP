"""Drive the live cover ledger, actor lease and queued transition together."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include <limits.h>
#include "bg_cod1_actor_cover14.h"
#include "cod1_actor_may_move14.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
static struct {int time,spawning,restarted;} level;
#include "g_cod1_node_visibility.h"
#include "bg_cod1_path_navigation.h"
typedef struct {unsigned count;unsigned char*records;C1NTree*tree;C1NVisibility*visibility;} C1DPGraphCandidate;
static C1DPGraphCandidate*cod1GraphStaged;
static uint64_t cod1GraphReceipt=42,cod1NodeEpoch=3;
static int calls,stale;
static int Cod1PlacedGraphCurrent(void){return ++calls!=stale;}
#include "g_cod1_actor_cover_graph.inc"
#include "g_cod1_actor_state_consumer_core.h"
#define COD1_SENTIENT_CAPACITY 1
#define COD1_ACTOR_LEASE_ACTOR 1
#define G_Printf printf
static struct {int integer;} g_debugMove;
static struct {struct {float currentOrigin[3];} r;} g_entities[2];
typedef struct {unsigned slot,epoch;} GscEntityRef;
typedef struct {
 int claimedNode40Known,claimedNode40,currentStack[6],currentTop;
 uint64_t serial;
 int initialized,mounted,pendingOwnerNotify,pendingStateNotify,pendingStand;
 int blocker1164Known,blocker1164;
 GscEntityRef requestedGun,occupiedGun;
} cod1ActorTurretMount_t;
typedef struct {
 int timer28,timer2c,timer34,base_entered_ms,criticalEnteredMs;
 int currentSource,nativeClass268,entered,invalid,force250,painHeldNode;
 uint64_t revision,actorSerial,selectionSerial,lastSelectionFrame;
} cod1ActorScriptedController_t;
typedef struct {
 GscEntityRef owner,enemy;
 uint64_t serial,claimGraph;
 struct {int team;float goalradiusSquared;} defaults;
 struct {unsigned node0040;float position[3];} rawGoal;
} cod1SentientRecord_t;
typedef struct {
 uint64_t serial,goalGraphReceipt,pathGraphReceipt;
 GscEntityRef owner;
 unsigned sentientIndex,nativeThreatCount7c8;
 cod1ActorScriptedController_t scriptedController;
 struct {int active,coverRoot,attempt;uint64_t receipt;GscEntityRef enemy;} combat;
 struct {uint64_t frame,goal;int kind,category,source,timeout;} mapPath;
 int pathPlanning,alive;
 struct {int hit;} contacts;
 struct {uint64_t assignment;} goal;
 struct {struct {float pitch,yaw,yawCopy;} orientation;} nativeData;
 int nativeMode264;
 cod1ActorTurretMount_t turretMount;
 struct {int active;} motion;
 cod1ActorCriticalState_t critical;
 struct {struct {uint32_t word[16];}row[2];} observations;
 struct {unsigned lifeWords[64],cell0774;unsigned char pathWords[C1PF_BYTES];struct {int cell0120,cell025c,defaultsightlatency;} allocation;} defaults;
} cod1ActorRecord_t;
typedef struct {GscEntityRef entity;uint64_t serial;unsigned actorIndex,sentientIndex,kind;} cod1ActorLease_t;
typedef struct {int now_ms;} GscActorMethodRequest;
typedef struct {int active;} GscSession;
typedef struct {
 struct {struct {struct {cod1ActorLease_t lease;} owner;} clock;struct {int now;} request;} frame;
 const GscActorMethodRequest*cover;
 GscSession*coverSession;
 uint64_t coverId;
 void*coverContext;
 int coverRefresh;
 cod1ActorRecord_t actor;
 cod1SentientRecord_t sentient;
} C1MapPathOperation;
typedef struct {
 const cod1ActorLease_t*owner;
 cod1ActorRecord_t*actor;
 const cod1SentientRecord_t*member;
 int now;
 C1MapPathOperation*operation;GscSession*session;uint64_t id;
 C1AC14Node choice;
 int coverRoot;
} C1MapEngagement;
static cod1SentientRecord_t cod1Sentients[1];
static cod1ActorRecord_t cod1Actors[1];
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return a->slot==b->slot;}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 if(l->entity.slot==1)return l->serial==88;
 return !l->sentientIndex&&!l->actorIndex&&l->serial==cod1Actors->serial&&l->serial==cod1Sentients->serial;
}
static cod1ActorCriticalState_t ActorStateQueueKernel(cod1ActorRecord_t*a){return a->critical;}
static void ActorControllerActualRead(cod1ActorRecord_t*a,cod1ActorActualState_t*dst){
 memset(dst,0,sizeof(*dst));
 dst->top=a->turretMount.currentTop;
 memcpy(dst->stack,a->turretMount.currentStack,sizeof(dst->stack));
 dst->base_entered_ms=a->scriptedController.base_entered_ms;
}
static void ActorControllerActualCommit(cod1ActorRecord_t*a,const cod1ActorActualState_t*src){
 a->turretMount.currentTop=src->top;
 memcpy(a->turretMount.currentStack,src->stack,sizeof(src->stack));
 a->scriptedController.base_entered_ms=src->base_entered_ms;
}
static void ActorStateQueueCommit(cod1ActorRecord_t*a,const cod1ActorCriticalState_t*q){a->critical=*q;}
static int nearResult,routeResult,visited;
static int ActorCoverNeighborhood(C1MapEngagement*c,const cod1ActorLease_t*t,const C1AC14Node*n,int*pass){
 visited++;*pass=nearResult>0;return nearResult>=0;
}
static int ActorCoverTravel(C1MapEngagement*c,const cod1ActorLease_t*t,const C1AC14Node*n,int*pass){
 visited+=2;*pass=routeResult>0;return routeResult>=0;
}
static int pick,tries;
static float sight;
static unsigned exposureReads;
static C1AC14Node physical;
static int SentientLeaseForEntity(const GscEntityRef*ref,cod1ActorLease_t*l){
 if(ref->slot!=1)return 0;
 *l=(cod1ActorLease_t){{1},88,1,1,COD1_ACTOR_LEASE_ACTOR};return 1;
}
static int ActorMapCombatTarget(const C1MapEngagement*c,int latency,cod1ActorLease_t*t,float*out){
 const C1MapPathOperation*op=c->operation;
 assert(latency==250&&op&&op->frame.request.now==c->now);
 assert(!memcmp(&op->actor,c->actor,sizeof(op->actor))&&!memcmp(&op->sentient,c->member,sizeof(op->sentient)));
 assert(!op->sentient.rawGoal.node0040&&!op->sentient.claimGraph&&!op->actor.turretMount.claimedNode40);
 assert(op->actor.turretMount.currentStack[0]==2&&op->actor.critical.stack[0]==2&&!op->actor.critical.command_count);
 assert(op->actor.scriptedController.base_entered_ms==c->now);
 ++exposureReads;*out=sight;return SentientLeaseForEntity(&c->member->enemy,t);
}
static int ActorMapCoverAttempt(C1MapEngagement*c,const cod1ActorLease_t*t,int search){
 if(!search){
  assert((c->operation->cover||c->operation->coverRefresh)&&t->serial==88&&c->actor->nativeThreatCount7c8>0);
  --c->actor->nativeThreatCount7c8;
  if(++tries==pick){c->choice=physical;c->coverRoot=6;}
  return 1;
 }
 assert(!c->member->rawGoal.node0040&&!c->member->claimGraph&&!c->actor->turretMount.claimedNode40);
 assert(search&&t->serial==88);
 ++tries;
 c->actor->nativeThreatCount7c8=tries<2;
 if(pick==tries){c->choice=physical;c->coverRoot=6;}
 return 1;
}
static int wrongRow;
static int ActorVisibilityBinding(const cod1ActorRecord_t*a,const cod1ActorLease_t*t){
 return !wrongRow&&a==cod1Actors&&t->sentientIndex==1&&t->serial==88;
}
/* transition */
#ifndef ENTITYNUM_WORLD
#define ENTITYNUM_WORLD 1022
#endif
static int cod1NormalRecords[1],cod1SentientByEntity[ENTITYNUM_WORLD];
static int ActorMapRouteGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return ActorLeaseValid(l)&&a->goalGraphReceipt==42;}
static int ActorMapOrdinaryStack(const cod1ActorRecord_t*a){return a->turretMount.currentStack[0]==1&&a->critical.stack[0]==1;}
static int ActorMapPathOwner(C1MapPathOperation*op){
 if(op->coverRefresh)return !op->cover&&!op->coverSession&&ActorLeaseValid(&op->frame.clock.owner.lease);
 return op->coverSession->active&&op->coverContext==op->cover&&op->coverId==7&&ActorLeaseValid(&op->frame.clock.owner.lease);}
static int ActorMapCoverSearch(C1MapEngagement*c,unsigned retrySlot){
 assert(retrySlot&&retrySlot==c->member->rawGoal.node0040);
 c->actor->nativeThreatCount7c8=3;tries=0;return 1;
}
static int ActorContactCurrent(unsigned hit,int*record){return hit==0;}
static int ActorMapNodeRoute(C1MapEngagement*c,const cod1ActorLease_t*t,const C1AC14Node*n,int*pass){
 assert(n->index+1==c->member->rawGoal.node0040&&t->serial==88);
 *pass=routeResult;return 1;
}
/* same or new cover */
/* GAME 58F00 -> 58CA0 vs direct 58CA0. Compare arrival timers,
 * any SET 1 at 4DEA0, orientation mode, category and cached root.
 * The current origin and the claimed node need not coincide. */
static void outsideGoal(C1MapEngagement c,C1AC14Node n){
 const int ages[]={0,50,175,249,250,251,800};
 const float d=1.f/65536.f;
 const float goal[][3]={{0,0,0},{32,0,80},{32+d,0,0},{32-d,0,-80},{0,32+d,0},{0,0,-80-d},
                        {0,0,80+d},{-32,0,-80},{-32-d,0,0},{-32+d,0,80},{30,14,0},{30,11,0}};
 const float enemy[3]={800,0,0};
 const int roots[]={9,5,7,8,6,11,10,4,2,3};
 cod1ActorRecord_t*a=c.actor,original=*a;
 cod1SentientRecord_t*s=cod1Sentients+a->sentientIndex,member=*s;
 float*origin=g_entities[c.owner->entity.slot].r.currentOrigin;
 float before[3];
 FILE*out=fopen("hold.bin","wb");
 unsigned count=0,replaced=0;
 assert(out);memcpy(before,origin,12);
 c.now=217700;memset(n.position,0,12);n.yaw=0;
 for(n.kind=2;n.kind<=11;n.kind++)for(int arrive=0;arrive<2;arrive++)
 for(unsigned i=0;i<sizeof(ages)/sizeof(*ages);i++)for(unsigned j=0;j<sizeof(goal)/sizeof(*goal);j++)
 for(int side=-1;side<=1;side+=2)for(int other=0;other<2;other++){
  *a=original;
  cod1ActorScriptedController_t*m=&a->scriptedController;
  cod1ActorCriticalState_t q=ActorStateQueueKernel(a);
  assert(!q.command_count&&q.stack[0]==1);
  a->nativeMode264=0;a->defaults.allocation.cell0120=4;a->mapPath.category=7;
  a->combat.coverRoot=roots[(n.kind+1)%10];
  s->defaults.goalradiusSquared=1024;
  for(unsigned k=0;k<3;k++){
   s->rawGoal.position[k]=goal[j][k]*(k?side:1);
   origin[k]=other&&!arrive?goal[j][k]+(k?0:33*side):0;
  }
  m->timer28=arrive?100:101;m->timer2c=c.now-50;m->timer34=c.now+450;
  m->base_entered_ms=c.now-ages[i];
  const int result=ActorMapCoverHold(&c,&n,enemy,arrive,80);
  const int reset=result==C1_COVER_REENTER;
  assert(reset||result==1);
  if(reset){
   assert(ActorMapPlanCoverChange(a,&q,1)&&q.stack[0]==1&&q.command_count==1);
   assert(ActorCoverBinding(a)&&a->mapPath.frame==original.mapPath.frame);
   assert(!ActorMapPlanCoverChange(a,&q,1));
   ++replaced;
  }
  const uint32_t record[]={reset,m->timer28,m->timer2c,m->base_entered_ms,m->timer34,
   reset?q.commands[0].operation:0,reset?q.commands[0].state:0,q.command_count,
   a->defaults.allocation.cell0120,a->mapPath.category,a->combat.coverRoot};
  assert(fwrite(record,sizeof(record),1,out)==1);++count;
 }
 assert(!fclose(out)&&count==6720&&replaced==2400);
 *a=original;*s=member;memcpy(origin,before,12);
}
int main(int argc,char**argv){
 int team=argc==1?1:2;
 unsigned char data[2*116]={0};
 float target[3]={100,20,10};
 C1DPGraphCandidate g={2,data,NULL};
 cod1ActorLease_t l={{0},77,0,0,COD1_ACTOR_LEASE_ACTOR};
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 C1MapEngagement c={&l,a,s,500};
 C1MapPathOperation move={0};
 move.frame.clock.owner.lease=l;
 unsigned char*p=a->defaults.pathWords;
 C1AC14Node read;
 unsigned kind=6,noLink=UINT32_MAX;
 level.time=c.now;cod1GraphStaged=&g;
 memcpy(data+116+0x24,&kind,4);memcpy(data+116+0x38,target,12);memcpy(data+116+0x4c,&noLink,4);
 Cod1CoverRow(data+116,1,&c.choice);c.coverRoot=6;
 a->nativeThreatCount7c8=3;
 a->serial=s->serial=l.serial;s->defaults.team=team;
 a->combat.active=1;a->combat.receipt=a->goalGraphReceipt=a->pathGraphReceipt=42;
 a->combat.enemy.slot=s->enemy.slot=1;
 a->turretMount.claimedNode40Known=1;
 a->critical.stack[0]=a->turretMount.currentStack[0]=2;
 C1PFSetShort(p,0x380,4);C1PFSetShort(p,0x382,4);
 assert(!ActorMapTakeCover(&c,1)&&!s->rawGoal.node0040&&!a->critical.command_count);
 memcpy(p+0x38c,target,12);
 calls=0;stale=2;
 assert(!ActorMapTakeCover(&c,1)&&!s->rawGoal.node0040&&!a->critical.command_count);
 assert(a->nativeThreatCount7c8==3);stale=0;
 assert(ActorMapTakeCover(&c,1)&&a->turretMount.currentStack[0]==2);
 assert(ActorMapCoverQueued(a)&&!a->nativeThreatCount7c8&&s->rawGoal.node0040==2&&s->claimGraph==42);
 /* A second 5B600 in the same frame repeats SET(1) while the actual
  * dispatcher still runs state 2. Neither serial nor claim may drift. */
 for(int mode=0;mode<2;mode++){
  a->critical.native_cell02a4=mode;
  assert(ActorMapTakeCover(&c,1)&&ActorMapCoverQueued(a));
  assert(ActorClaimRead(&l,500,&read)&&read.index==1);
  assert(a->critical.command_count==1&&a->turretMount.currentStack[0]==2);
 }
 {
  C1AC14Node previous=c.choice;
  float alternate[3]={114,16,10};
  memcpy(data+0x24,&kind,4);memcpy(data+0x38,alternate,12);memcpy(data+0x4c,&noLink,4);
  Cod1CoverRow(data,0,&c.choice);
  assert(!ActorMapTakeCover(&c,1)&&s->rawGoal.node0040==2);
  memcpy(p+0x38c,alternate,12);
  assert(ActorMapTakeCover(&c,1)&&ActorMapCoverQueued(a)&&s->rawGoal.node0040==1);
  assert(ActorClaimRead(&l,500,&read)&&read.index==0);
  c.choice=previous;memcpy(p+0x38c,target,12);
  assert(ActorMapTakeCover(&c,1)&&ActorMapCoverQueued(a)&&s->rawGoal.node0040==2);
  puts("PASS repeated interrupt, path mismatch and replacement under one queued transition");
 }
 a->critical.commands[0].state=2;
 assert(!ActorMapTakeCover(&c,1));a->critical.commands[0].state=1;
 l.serial++;assert(!ActorClaimRead(&l,500,&read)&&!ActorMapTakeCover(&c,1));l.serial--;
 s->claimGraph++;assert(!ActorMapTakeCover(&c,1));s->claimGraph--;
 assert(ActorMapCoverQueued(a));
 /* Existing SET 1 followed by GSC entering a critical animation.
  * The physical cover graph and the actual consumer are both live. */
 {
  cod1ActorRecord_t saved=*a,queued;
  cod1ActorScriptedController_t*m=&a->scriptedController;
  a->alive=m->entered=1;m->actorSerial=l.serial;m->selectionSerial=16;
  a->mapPath.frame=m->lastSelectionFrame=3181;
  a->mapPath.source=m->currentSource=GSC_MAP_COMBAT;
  a->mapPath.goal=a->goal.assignment=1;
  a->mapPath.category=a->defaults.allocation.cell025c=4;
  a->defaults.allocation.cell0120=3;m->timer28=200;
  a->turretMount.currentStack[1]=COD1_CRITICAL_STATE;
  a->critical.native_cell02a4=1;
  {
   /* A route to the exact point under the actor retires in
    * ActorMapNodeRoute. SET 1 still precedes this frame's PUSH 8. */
   cod1ActorRecord_t before=*a,held;
   float*origin=g_entities[0].r.currentOrigin;
   memcpy(origin,target,12);
   assert(C1PFRetire(p,p,origin));C1PFSetWord(p,0x380,0);
   a->pathGraphReceipt=0;a->defaults.cell0774=0;
   assert(ActorMapTakeCover(&c,1)&&Cod1ActorCriticalBegin(&a->critical,0)==COD1_CRITICAL_READ_LABEL);
   assert(ActorMapCoverQueued(a)&&!ActorMapCoverClaimQueued(a));
   held=*a;
   a->pathGraphReceipt=42;assert(!ActorMapCoverQueued(a));*a=held;
   C1PFSetShort(p,0x382,1);assert(!ActorMapCoverQueued(a));*a=held;
   a->defaults.cell0774=1;assert(!ActorMapCoverQueued(a));*a=held;
   s->claimGraph++;assert(!ActorMapConsumeCover(&l,c.now));s->claimGraph--;
   origin[2]=target[2]+3;assert(!ActorMapConsumeCover(&l,c.now));
   assert(!memcmp(a,&held,sizeof(held)));
   origin[2]=target[2]+1;
   assert(ActorMapConsumeCover(&l,c.now)&&ActorMapCoverCritical(a));
   assert(m->timer28==101&&a->defaults.allocation.cell0120==1&&m->criticalEnteredMs==c.now);
   assert(!a->critical.command_count&&ActorClaimRead(&l,c.now,&read)&&read.index==1);
   assert(!a->pathGraphReceipt&&!memcmp(p,held.defaults.pathWords,sizeof(a->defaults.pathWords)));
   m->timer28=100;a->defaults.allocation.cell0120=3;assert(!ActorMapCoverCritical(a));
   *a=before;memset(origin,0,12);
   puts("PASS critical transition at claimed point with retired path and strict arrival radius");
  }
  assert(Cod1ActorCriticalBegin(&a->critical,0)==COD1_CRITICAL_READ_LABEL);
  assert(a->critical.command_count==2&&a->critical.commands[1].operation==2&&
         a->critical.commands[1].state==8&&a->critical.stack[0]==1);
  assert(ActorMapCoverQueued(a)&&!ActorMapCoverClaimQueued(a));
  queued=*a;
  assert(!ActorMapTakeCover(&c,1)&&!memcmp(a,&queued,sizeof(*a)));
  assert(!ActorMapConsumeCover(&l,c.now+1)&&!memcmp(a,&queued,sizeof(*a)));
  s->claimGraph++;assert(!ActorMapConsumeCover(&l,c.now));s->claimGraph--;
  s->enemy.slot=2;assert(!ActorMapConsumeCover(&l,c.now));s->enemy.slot=1;
  l.serial++;assert(!ActorMapConsumeCover(&l,c.now));l.serial--;
  assert(!memcmp(a,&queued,sizeof(*a)));
  C1PFSetFloat(p,0x38c,target[0]+1);
  assert(!ActorMapConsumeCover(&l,c.now)&&a->critical.command_count==2);
  *a=queued;
  memcpy(g_entities[0].r.currentOrigin,target,12);
  C1PFSetFloat(p,0x38c,target[0]+1);
  assert(!ActorMapConsumeCover(&l,c.now)&&a->critical.command_count==2);
  for(int action=200;action<=202;action+=2)for(int distance=0;distance<=3;distance++){
   *a=queued;
   m->timer28=action;
   assert(ActorMapCoverCritical(a)&&ActorMapCoverQueued(a));
   g_entities[0].r.currentOrigin[0]=target[0]+distance;
   assert(ActorMapConsumeCover(&l,c.now)&&ActorMapCoverCritical(a));
   assert(m->timer28==(distance<3?101:100)&&m->base_entered_ms==500&&m->criticalEnteredMs==500);
   assert(a->defaults.allocation.cell0120==(distance<3?1:3));
   assert(a->turretMount.currentTop==1&&a->turretMount.currentStack[0]==1&&a->turretMount.currentStack[1]==8);
   assert(!a->critical.command_count&&ActorClaimRead(&l,c.now,&read)&&read.index==1);
   assert(!memcmp(a->defaults.pathWords,queued.defaults.pathWords,sizeof(a->defaults.pathWords)));
  }
  *a=queued;
  memset(g_entities[0].r.currentOrigin,0,12);
  assert(ActorMapConsumeCover(&l,c.now)&&ActorMapCoverCritical(a));
  assert(a->turretMount.currentTop==1&&a->turretMount.currentStack[0]==1&&
         a->turretMount.currentStack[1]==8&&a->critical.top==1&&a->critical.stack[0]==1&&
         a->critical.stack[1]==8&&!a->critical.command_count);
  assert(m->timer28==100&&m->timer2c==550&&m->timer34==1050&&m->base_entered_ms==500&&
         m->criticalEnteredMs==500&&m->revision==queued.scriptedController.revision+1);
  assert(m->currentSource==GSC_MAP_COMBAT&&m->selectionSerial==16&&m->lastSelectionFrame==3181);
  assert(ActorClaimRead(&l,c.now,&read)&&read.index==1);
  assert(!memcmp(a->defaults.pathWords,queued.defaults.pathWords,sizeof(a->defaults.pathWords)));
  assert(!ActorMapConsumeCover(&l,c.now));
  *a=saved;
  puts("PASS cover SET then critical PUSH, real claim, callbacks, timers and stale owners");
 }
 s->enemy.slot=2;assert(!ActorMapConsumeCover(&l,500)&&ActorMapCoverQueued(a));s->enemy.slot=1;
 assert(ActorMapConsumeCover(&l,500)&&!ActorMapCoverQueued(a));
 assert(a->turretMount.currentStack[0]==1&&a->critical.stack[0]==1&&!a->critical.command_count);
 assert(a->scriptedController.timer28==100&&a->scriptedController.timer2c==550&&
        a->scriptedController.timer34==1050&&a->scriptedController.base_entered_ms==500);
 assert(ActorClaimRead(&l,500,&read)&&read.index==1);
 {
  C1MapPathOperation op={0};
  op.frame.request.now=c.now;
  a->turretMount.serial=l.serial;
  a->turretMount.initialized=a->turretMount.blocker1164Known=1;
  assert(ActorMapCoverReceipt(op.frame.request.now,&l,a));
  s->claimGraph++;assert(!ActorMapCoverReceipt(op.frame.request.now,&l,a));s->claimGraph--;
  a->pathGraphReceipt++;assert(!ActorMapCoverReceipt(op.frame.request.now,&l,a));a->pathGraphReceipt--;
  a->critical.command_count++;assert(!ActorMapCoverReceipt(op.frame.request.now,&l,a));a->critical.command_count--;
  a->turretMount.pendingStand=1;assert(!ActorMapCoverReceipt(op.frame.request.now,&l,a));a->turretMount.pendingStand=0;
  p[0x38c]^=1;assert(!ActorMapCoverReceipt(op.frame.request.now,&l,a));p[0x38c]^=1;
  a->scriptedController.timer28=101;
  assert(!ActorMapCoverReceipt(op.frame.request.now,&l,a));
  memcpy(g_entities[0].r.currentOrigin,target,12);
  assert(ActorMapCoverReceipt(op.frame.request.now,&l,a));
  memset(g_entities[0].r.currentOrigin,0,12);
  a->scriptedController.timer28=100;
  puts("PASS second sight pass with owned cover, matching path or physical arrival");
 }
 {
  const float enemy[3]={1001,20,10},behind[3]={-1001,20,10};
  cod1ActorRecord_t saved;
  const char*names[]={"concealment_crouch","concealment_prone","concealment_stand",
     "cover_crouch","cover_left","cover_prone","cover_right","cover_stand","cover_wide_left","cover_wide_right"};
  assert(!GscMapCoverSource(1)&&!GscMapCoverSource(12));
  assert(GscMapOrdinarySource(GSC_MAP_PAIN)&&!strcmp(GscMapOrdinaryModule(GSC_MAP_PAIN),"animscripts/pain"));
  assert(!GscMapOrdinarySource(4)&&!GscMapOrdinaryModule(GSC_MAP_PAIN+1));
  assert(GSC_MAP_DEATH==17&&!strcmp(GscMapOrdinaryModule(GSC_MAP_DEATH),"animscripts/death"));
  for(int j=0;j<10;j++){
   int src=GscMapCoverSource(j+2);
   assert(GscMapOrdinarySource(src)&&!strcmp(GscMapOrdinaryModule(src)+12,names[j]));
  }
  {
   int root;
   cod1ActorLease_t foe={{1},88,1,1,COD1_ACTOR_LEASE_ACTOR};
   memcpy(g_entities[1].r.currentOrigin,enemy,12);
   for(nearResult=-1;nearResult<=1;nearResult++)for(routeResult=-1;routeResult<=1;routeResult++){
    visited=0;root=32;
    assert(ActorMapCoverTest(&c,&foe,&read,&root)==(nearResult>=0&&(!nearResult||routeResult>=0)));
    assert(visited==(nearResult>0?3:1)&&root==(nearResult==1&&routeResult==1?6:0));
   }
   memcpy(g_entities[1].r.currentOrigin,behind,12);visited=0;
   assert(ActorMapCoverTest(&c,&foe,&read,&root)&&!root&&!visited);
   assert(a->combat.coverRoot==6);
   puts("PASS cover recheck ordering, unavailable and rejected route, expired sector");
  }
  a->goal.assignment=7;s->defaults.goalradiusSquared=81;
  memcpy(s->rawGoal.position,target,12);
  c.now=550;
  assert(ActorMapCoverHold(&c,&read,enemy,1,77));
  assert(a->scriptedController.timer28==101&&a->scriptedController.timer2c==600&&
    a->scriptedController.timer34==1100&&a->scriptedController.base_entered_ms==550);
  assert(a->defaults.allocation.cell0120==1&&a->mapPath.kind==1&&a->mapPath.category==3&&
    a->mapPath.goal==7&&a->mapPath.frame==77&&a->mapPath.source==GscMapCoverSource(6));
  c.now=799;a->nativeMode264=4;
  assert(ActorMapCoverHold(&c,&read,behind,0,78)&&a->scriptedController.base_entered_ms==550&&a->mapPath.category==4);
  c.now=800;saved=*a;
  assert(ActorMapCoverHold(&c,&read,behind,0,79)==C1_COVER_SEARCH);
  assert(!a->combat.coverRoot&&a->scriptedController.base_entered_ms==800&&
    a->mapPath.frame==78&&a->mapPath.source==saved.mapPath.source);
  *a=saved;
  s->defaults.goalradiusSquared=NAN;
  assert(!ActorMapCoverHold(&c,&read,enemy,0,79)&&!memcmp(&saved,a,sizeof(saved)));
  s->defaults.goalradiusSquared=81;
  s->rawGoal.position[2]+=81;
  assert(ActorMapCoverHold(&c,&read,enemy,0,79)==C1_COVER_REENTER&&!memcmp(&saved,a,sizeof(saved)));
  s->rawGoal.position[2]-=81;
  assert(ActorMapCoverHold(&c,&read,enemy,0,79)&&a->scriptedController.base_entered_ms==800);
  outsideGoal(c,read);
  puts("PASS 10 modules, arrival, arc refresh at 250 ms, expired goal and retained class");
 }
 physical=read;a->defaults.allocation.defaultsightlatency=250;
 {
  cod1ActorLease_t foe={{1},88,1,1,COD1_ACTOR_LEASE_ACTOR};
  GscSession session={0};GscActorMethodRequest q={1250};
  int answer=-1;
  level.time=c.now=q.now_ms;
  g_entities[1].r.currentOrigin[0]=1001;
#define FAILED_SHOT ActorMapCoverFailure(&session,7,&q,&q,&l,&foe,&answer)
  assert(!FAILED_SHOT);session.active=1;
  pick=0;
  assert(FAILED_SHOT&&answer==1&&tries==3&&s->rawGoal.node0040==2&&a->scriptedController.timer28==101);
  pick=2;routeResult=1;
  Cod1CoverRow(data,0,&physical);
  memcpy(p+0x38c,physical.position,12);
  assert(FAILED_SHOT&&answer==1&&tries==2&&s->rawGoal.node0040==1);
  assert(a->scriptedController.timer28==100&&a->scriptedController.timer2c==1300&&a->scriptedController.timer34==1800);
  {
   cod1ActorRecord_t before=*a;
   assert(ActorMapPendingCoverTransition(&l,a)&&!memcmp(a,&before,sizeof(*a)));
   for(int root=2;root<=11;root++){
    a->mapPath.source=GscMapCoverSource(root);
    assert(ActorMapPendingCoverTransition(&l,a));
   }
   *a=before;
#define STALE(field,bad) do{a->field=(bad);assert(!ActorMapPendingCoverTransition(&l,a));*a=before;}while(0)
   STALE(mapPath.source,GSC_MAP_COMBAT);STALE(scriptedController.timer28,101);
   STALE(turretMount.currentTop,1);STALE(mapPath.kind,0);STALE(mapPath.category,1);
   STALE(mapPath.frame,0);STALE(mapPath.goal,6);STALE(pathPlanning,1);
   STALE(defaults.allocation.cell0120,4);STALE(combat.receipt,41);STALE(pathGraphReceipt,43);
   STALE(critical.command_count,1);STALE(turretMount.pendingStand,1);
#undef STALE
   C1PFSetShort(p,0x380,0);assert(!ActorMapPendingCoverTransition(&l,a));*a=before;
   p[0x38c]^=1;assert(!ActorMapPendingCoverTransition(&l,a));*a=before;
   s->claimGraph++;assert(!ActorMapPendingCoverTransition(&l,a));s->claimGraph--;
   puts("PASS prior pose with new physical cover before the next Think");
  }
  pick=3;physical=read;memcpy(p+0x38c,target,12);
  assert(FAILED_SHOT&&answer==1&&tries==3&&s->rawGoal.node0040==2);
  {
   C1MapPathOperation op={0};
   op.frame.clock.owner.lease=l;op.frame.request.now=c.now;op.coverRefresh=1;c.operation=&op;
   pick=0;g_entities[1].r.currentOrigin[0]=-1001;
   assert(ActorMapCoverRetry(&c,&foe,&answer)&&!answer&&tries==3&&ActorMapCoverExitQueued(a));
   assert(ActorMapChangeCover(&c,2)&&!ActorCoverBinding(a)&&a->turretMount.currentStack[0]==2);
   c.choice=physical;c.coverRoot=6;
   assert(ActorMapTakeCover(&c,1)&&ActorMapConsumeCover(&l,c.now));
   pick=2;Cod1CoverRow(data,0,&physical);memcpy(p+0x38c,physical.position,12);
   assert(ActorMapCoverRetry(&c,&foe,&answer)&&answer&&tries==2&&s->rawGoal.node0040==1);
   pick=3;physical=read;memcpy(p+0x38c,target,12);
   assert(ActorMapCoverRetry(&c,&foe,&answer)&&answer&&tries==3&&s->rawGoal.node0040==2);
   c.operation=&move;move.frame.request.now=c.now;
   puts("PASS controller refresh without a script request, exit and new cover");
  }
  pick=0;g_entities[1].r.currentOrigin[0]=-1001;
  /* A cover MAIN can call cantAttackFromCover after the controller
   * selected a stationary shot and before the next readiness test. */
  a->pathGraphReceipt=0;C1PFSetShort(p,0x380,0);C1PFSetShort(p,0x382,0);
  assert(ActorMapCoverHold(&c,&read,(float[3]){1001,20,10},1,5602)==1);
  assert(a->scriptedController.timer28==101&&a->combat.coverRoot);
  assert(FAILED_SHOT&&!answer&&tries==3&&ActorMapCoverExitQueued(a));
  {
   cod1ActorRecord_t queued=*a;
   cod1SentientRecord_t retained=*s;
   assert(!a->combat.coverRoot&&!ActorMapCoverReceipt(c.now,&l,a));
   for(int root=2;root<=11;root++)for(int category=2;category<=7;category++){
    a->mapPath.source=GscMapCoverSource(root);a->mapPath.category=category;
    cod1ActorRecord_t last=*a;
    assert(ActorMapPendingCoverTransition(&l,a));
    assert(!memcmp(&last,a,sizeof(last))&&!memcmp(&retained,s,sizeof(retained)));
   }
   *a=queued;
#define INVALID(field,bad) do{a->field=(bad);assert(!ActorMapPendingCoverTransition(&l,a));*a=queued;}while(0)
   INVALID(combat.coverRoot,6);INVALID(combat.active,0);INVALID(combat.receipt,41);
   INVALID(critical.command_count,0);INVALID(critical.command_count,2);INVALID(critical.top,1);
   INVALID(critical.commands[0].operation,2);INVALID(critical.commands[0].state,1);
   INVALID(critical.stack[0],1);INVALID(turretMount.currentStack[0],2);INVALID(turretMount.currentTop,1);
   INVALID(turretMount.claimedNode40,0);INVALID(turretMount.pendingStand,1);
   INVALID(mapPath.source,GSC_MAP_COMBAT);INVALID(mapPath.kind,0);INVALID(mapPath.category,1);
   INVALID(mapPath.goal,6);INVALID(mapPath.frame,0);INVALID(scriptedController.timer28,100);
   INVALID(defaults.allocation.cell0120,4);INVALID(pathGraphReceipt,42);INVALID(pathPlanning,1);
   INVALID(motion.active,1);INVALID(turretMount.serial,76);
#undef INVALID
   for(int j=0;j<4;j++){p[0x380+j]=1;assert(!ActorMapPendingCoverTransition(&l,a));p[0x380+j]=0;}
   ++s->claimGraph;assert(!ActorMapPendingCoverTransition(&l,a));*s=retained;
   --s->rawGoal.node0040;assert(!ActorMapPendingCoverTransition(&l,a));*s=retained;
   ++l.serial;assert(!ActorMapPendingCoverTransition(&l,a));--l.serial;
   assert(ActorMapPendingCoverTransition(&l,a)&&!memcmp(a,&queued,sizeof(queued)));
   puts("PASS 60 stationary cover exits and 31 stale or moving controls before EXIT1");
  }
  assert(ActorMapChangeCover(&c,2)&&!ActorCoverBinding(a)&&a->turretMount.currentStack[0]==2);
  assert(!ActorMapPendingCoverTransition(&l,a)&&!s->rawGoal.node0040&&!s->claimGraph);
  a->pathGraphReceipt=42;C1PFSetShort(p,0x380,4);C1PFSetShort(p,0x382,4);
  c.choice=physical;c.coverRoot=6;
  assert(ActorMapTakeCover(&c,1)&&ActorMapConsumeCover(&l,c.now));
  puts("PASS failed shots, fresh list, retained claim, replacement, timers and queued exit");
 }
 for(int k=0;k<4;k++){
  int now=5000+100*k;
  level.time=c.now=now;
  move.frame.request.now=now;
  pick=(k&1)+1;tries=0;
  {
   cod1ActorRecord_t saved=*a;
   cod1SentientRecord_t member=*s;
   c.operation=NULL;assert(!ActorMapChangeCover(&c,1));c.operation=&move;
   ++move.frame.request.now;assert(!ActorMapChangeCover(&c,2));--move.frame.request.now;
   ++move.frame.clock.owner.lease.serial;assert(!ActorMapChangeCover(&c,1));--move.frame.clock.owner.lease.serial;
   ++level.time;assert(!ActorMapChangeCover(&c,1));--level.time;
   assert(!memcmp(a,&saved,sizeof(saved))&&!memcmp(s,&member,sizeof(member))&&!tries);
  }
  assert(ActorMapChangeCover(&c,1)&&tries==pick&&ActorCoverBinding(a));
  assert(a->critical.stack[0]==1&&a->turretMount.currentStack[0]==1);
  assert(a->scriptedController.timer28==100&&a->scriptedController.base_entered_ms==now);
  assert(!a->critical.command_count&&!a->nativeThreatCount7c8);
  assert(ActorClaimRead(&l,now,&read)&&read.index==1);
  level.time=c.now=move.frame.request.now=now+50;tries=0;pick=0;sight=(float)(k&1);
  move.actor=*a;move.sentient=*s;
  assert(move.sentient.rawGoal.node0040&&move.actor.turretMount.currentStack[0]==1);
  assert(ActorMapChangeCover(&c,k<2?1:2)&&tries==(k<2?2:0));
  assert(!ActorCoverBinding(a)&&!s->rawGoal.node0040&&!s->claimGraph);
  assert(a->scriptedController.timer28==(sight?200:202)&&a->scriptedController.timer34==now+600);
  assert(a->combat.attempt==now+50&&a->scriptedController.base_entered_ms==now+50);
  assert(a->critical.stack[0]==2&&a->turretMount.currentStack[0]==2&&!a->critical.command_count);
  if(k<3){
   c.choice=physical;c.coverRoot=6;
   assert(ActorMapTakeCover(&c,1)&&ActorMapConsumeCover(&l,c.now));
  }
 }
 assert(exposureReads==6);
 puts("PASS 6 committed exposure reads, direct, exhausted and queued exits, 16 stale owners or clocks");
 puts("PASS state 1 reentry with a new search and return to 200 or 202 with fresh timers");
 puts("PASS physical claim, delayed state entry, path identity, release and stale owners");
 /* 59EA0 -> SET1 from 2 without a claim. Use the same physical
  * graph and consumer as the state-one reentry checks above. */
 for(int i=0;i<32;++i){
  const int now=6500+i*200;
  const uint32_t due=(i&1)?INT_MAX:(uint32_t)now+1;
  level.time=c.now=move.frame.request.now=now;
  a->scriptedController.timer28=202;a->goal.assignment=98;
  a->observations.row[1].word[7]=due;
  tries=0;pick=1+(i&1);
  assert(!s->rawGoal.node0040&&!a->turretMount.claimedNode40&&a->combat.active);
  assert(a->critical.stack[0]==2&&a->turretMount.currentStack[0]==2&&!a->critical.command_count);
  for(int fault=0;fault<10;++fault){
   const cod1ActorRecord_t saved=*a;
   const cod1SentientRecord_t member=*s;
   if(fault==0)a->observations.row[1].word[7]=now;
   if(fault==1)a->observations.row[1].word[7]=UINT32_MAX;
   if(fault==2)wrongRow=1;
   if(fault==3)s->claimGraph=42;
   if(fault==4)a->turretMount.claimedNode40=1;
   if(fault==5)a->critical.stack[0]=1;
   if(fault==6)a->scriptedController.timer28=200;
   if(fault==7)s->enemy.slot++;
   if(fault==8)a->critical.command_count=1;
   assert(!ActorMapChangeCover(&c,fault==9?2:1)&&!tries);
   wrongRow=0;
   if(fault==0||fault==1)a->observations.row[1].word[7]=due;
   if(fault==3)s->claimGraph=0;
   if(fault==4)a->turretMount.claimedNode40=0;
   if(fault==5)a->critical.stack[0]=2;
   if(fault==6)a->scriptedController.timer28=202;
   if(fault==7)s->enemy.slot--;
   if(fault==8)a->critical.command_count=0;
   assert(!memcmp(a,&saved,sizeof(saved))&&!memcmp(s,&member,sizeof(member)));
  }
  assert(ActorMapChangeCover(&c,1)&&tries==pick&&ActorCoverBinding(a));
  assert(a->critical.stack[0]==1&&a->turretMount.currentStack[0]==1&&a->scriptedController.timer28==100);
  level.time=c.now=move.frame.request.now=now+50;
  tries=0;pick=0;sight=0;
  assert(ActorMapChangeCover(&c,2)&&!ActorCoverBinding(a)&&a->scriptedController.timer28==202);
 }
 for(int via=0;via<2;++via)for(int i=0;i<64;++i){
  const int now=18000+200*(via*64+i);
  const uint32_t deadline=(i&1)?INT_MAX:(uint32_t)now+1;
  const int before=exposureReads;
  const cod1ActorRecord_t saved=*a;
  const cod1SentientRecord_t member=*s;
  level.time=c.now=move.frame.request.now=now;
  if(via){
   c.choice=physical;c.coverRoot=6;
   assert(ActorMapTakeCover(&c,1)&&ActorMapConsumeCover(&l,c.now));
  }else{
   C1PFSetWord(p,0x380,0);a->pathGraphReceipt=0;
  }
  a->observations.row[1].word[7]=deadline;
  tries=pick=0;sight=(float)((i>>1)&1);
  assert(ActorMapChangeCover(&c,1)&&tries==2&&!ActorCoverBinding(a));
  assert(!a->critical.command_count&&!a->critical.top&&!a->turretMount.currentTop);
  assert(a->critical.stack[0]==a->turretMount.currentStack[0]&&a->goal.assignment==98);
  assert(s->enemy.slot==1&&a->observations.row[1].word[7]==deadline);
  assert(a->scriptedController.base_entered_ms==now&&a->scriptedController.timer2c==now+50);
  if(team==2){
   assert(a->critical.stack[0]==4&&!a->combat.active&&!a->combat.receipt);
   assert(!a->combat.enemy.slot&&!a->pathGraphReceipt&&!C1PFWord(p,0x380));
   assert(a->scriptedController.timer28==500&&a->scriptedController.timer34==now+2000);
   assert(exposureReads==before);
  }else{
   assert(a->critical.stack[0]==2&&a->combat.active&&a->combat.enemy.slot==1);
   assert(a->scriptedController.timer28==(sight?200:202)&&a->scriptedController.timer34==now+550);
   assert(exposureReads==before+1);
  }
  *a=saved;*s=member;
 }
 printf("PASS team %d, 32 unclaimed orders, 128 exhausted searches, 320 rejected changes\n",team);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = GAME / "gsc_host"
    registry = (host / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    combat = (host / "g_cod1_actor_map_combat.inc").read_text(encoding="utf-8")
    select = (host / "g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    binding = registry[registry.index("static int ActorCoverBinding("):]
    binding = binding[:binding.index("\n}", binding.index("static int ActorClaimChange(")) + 2]
    check = combat[combat.index("static int ActorMapCoverTest("):combat.index("static int ActorMapCoverAttempt(")]
    transition = combat[combat.index("/* 58A40 uses"):combat.index("static int ActorMapEnterCombat(")]
    sight = (ROOT / "src/game/gsc_host/g_cod1_actor_map_perception.inc").read_text(encoding="utf-8")
    pain = (ROOT / "src/game/gsc_host/g_cod1_actor_map_pain.inc").read_text(encoding="utf-8")
    retire = pain[pain.index("static int ActorMapRetirePath("):]
    retire = retire[:retire.index("\n}", retire.index("static int ActorMapClearPath(")) + 2]
    resume = pain[pain.index("static void ActorMapResumeGoal("):]
    resume = resume[:resume.index("\n}") + 2]
    returned = sight[sight.index("static int ActorMapHeldCover("):sight.index("static int ActorMapCombatReturnSame(")]
    timer = combat[combat.index("static void ActorMapCombatTimer(cod1ActorScriptedController_t*m,"):]
    queued = select[select.index("static int ActorMapCoverClaimQueued("):]
    locomotion = select[select.index("static int ActorLocomotionState("):]
    locomotion = locomotion[:locomotion.index("\n}")+2]
    search_point = combat[combat.index("static int ActorMapSearchClaim("):combat.index("static int ActorMapNodeRoute(")]
    def extract(name):
        start = registry.index(name)
        return registry[start:registry.index("\n}", start) + 2]
    code = CHECK.replace("/* transition */", "\n".join((
        extract("static float ActorFloatFromBits( uint32_t bits ) {"),
        extract("static int ActorQuantizeAngle( float input, float *out ) {"),
        check, binding, search_point, queued[:queued.index("static int ActorMapCoverTravel(")], timer[:timer.index("\n}") + 2], retire, resume, locomotion, transition, returned
    )))
    code = code.replace("/* same or new cover */", combat[combat.index("/* GAME 58E10 is shared"):])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "cover_state.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "cover_state.c", "/link", "/incremental:no"], check=True, cwd=path)
        for args in ([], ["allies"]):
            subprocess.run([path / "cover_state.exe", *args], check=True, cwd=path)
            result = (path / "hold.bin").read_bytes()
            assert len(result) == 6720 * 44
            digest = hashlib.sha256(result).hexdigest()
            assert digest == "7997ccee8ff4d86a0ce18c3929f39e536ae6a6cab64ad4b02de4f1021c60b6e8", digest
            print("PASS 6720 GAME cover decisions, 2400 SET 1, exact timers, stack, mode and root")


if __name__ == "__main__":
    main()
