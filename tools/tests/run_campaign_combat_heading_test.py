"""Isolated test for ordinary combat heading selection with real movement code."""
import argparse
from pathlib import Path
import subprocess
import tempfile
ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
PROFILE = ROOT / "tools/source-revisions/campaign/src"
TARGET = "game/gsc_host/g_cod1_actor_path_step.inc"


def read(name):
    source = PROFILE / name
    return (source if source.is_file() else SRC / name).read_text(encoding="utf-8")


def take(s,a,b):
    i=s.index(a)
    return s[i:s.index(b,i)]


def fn(s,name):
    i=s.index("static int "+name+"(")
    return s[i:s.index("\n}",i)+2]


HEAD=r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include "bg_cod1_path_search.h"
#include "bg_cod1_actor_immediate14.h"
#include "bg_cod1_actor_orientation14.h"
#include "bg_cod1_actor_body_turn14.h"
#include "cod1_actor_root_interval14.h"
#include "bg_cod1_path_follow.h"
#include "bg_cod1_actor_gait14.h"
#include "g_cod1_actor_postinit_target.h"
#include "bg_cod1_actor_path_step14.h"
#include "cod1_actor_perception14.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"

static float ActorFloatFromBits(uint32_t x){float y;memcpy(&y,&x,4);return y;}
typedef struct {float pitch,yaw,yawCopy;} cod1ActorOrientationDefaults_t;
enum { COD1_SENTIENT_CAPACITY=C1PER14_SLOTS,COD1_ACTOR_CAPACITY=1,COD1_ACTOR_LEASE_ACTOR=2,COD1_ACTOR_LEASE_PLAYER=1 };
typedef struct {uint64_t epoch;unsigned slot,generation;} Ref;
typedef Ref GscEntityRef;
enum { COD1_CRITICAL_STATE=8 };
typedef struct {Ref owner;uint64_t serial;} Cod1ObservationTarget;
typedef struct {Ref entity;uint64_t serial;unsigned sentientIndex,kind;} cod1ActorLease_t;
typedef struct {
 Cod1ObservationTarget observationTargets[COD1_SENTIENT_CAPACITY];
 c1per14Memory_t observations;
 unsigned sentientIndex;uint64_t serial;Ref owner;
 int alive;
 struct {int currentTop,currentStack[2],claimedNode40;}turretMount;
 struct {int source,category,kind,timeout,singleWait;uint64_t frame,goal;struct {uint64_t serial;} contact;}mapPath;
 Cod1ObservationTarget avoidance77c;
 int pair;
 struct {uint64_t assignment;}goal;
 uint64_t pathGraphReceipt,goalGraphReceipt;
 struct {int active,coverRoot;Ref enemy;uint64_t receipt;} combat;
 struct {struct {int cell0120,cell0134,cell025c;} allocation;unsigned char pathWords[C1PF_BYTES];int cell0774;} defaults;
 struct {cod1ActorOrientationDefaults_t orientation;} nativeData;
 float orientAngles138[3];uint32_t orientWord130;
 struct {int timer28,currentSource;uint64_t lastSelectionFrame,selectionSerial;} scriptedController;
} cod1ActorRecord_t;
typedef struct {
 int enemyKnown;Ref enemy;struct {unsigned team;} defaults;
 int activation;unsigned actorIndex;uint64_t serial;Ref owner;
} cod1SentientRecord_t;

static struct {int time;} level;
static struct {struct {float currentOrigin[3];}r;}g_entities[16];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static cod1ActorLease_t owner={{15,5,7},99,0,2},opponent={{15,7,5},199,1,2};
static int alive=1;
static int ActorRefEqual(const Ref*x,const Ref*y){return x->epoch==y->epoch&&x->slot==y->slot&&x->generation==y->generation;}
static int ActorLeaseValid(const cod1ActorLease_t*l){return !memcmp(l,&owner,sizeof(owner))||(alive&&!memcmp(l,&opponent,sizeof(opponent)));}
static int SentientLeaseForEntity(const Ref*r,cod1ActorLease_t*t){
 if(!alive||!ActorRefEqual(r,&opponent.entity))return 0;
 *t=opponent;return 1;
}
"""
CALL=r"""
typedef struct {
 uint32_t offset130,overrideMode;
 int releasedFacing,releasedGait;
 cod1ActorLease_t target;
 C1MapNotice notice;
 C1PathHeading history;
 unsigned char path[C1PF_BYTES];
 float enemy[3];
 @SIGHT_FIELD@
} C1MapMovement;
@TRAVEL@
static int rootValid,query,requests;
static int ActorMapCombatRoot(const cod1ActorRecord_t*a){
 return rootValid&&a->alive&&a->combat.active&&a->goalGraphReceipt&&
        a->combat.receipt==a->goalGraphReceipt&&a->mapPath.goal==a->goal.assignment;
}
static int ActorMapCoverQueued(const cod1ActorRecord_t*a){return 0;}
static int ActorMapCoverOverlay(const cod1ActorRecord_t*a,int overlay){return 0;}
/* The source-selector gates are independent of target lifetime.
 * Use the real path and action predicates for moving state 2. */
static int claim;
static int ActorCoverBinding(const cod1ActorRecord_t*a){return claim;}
static int ActorMapSelectedPath(const cod1ActorRecord_t*a){return rootValid;}
static int ActorMapYieldState(const cod1ActorRecord_t*a){return a->pair;}
@RELEASED@
static int current(const C1MapMovement*c,const cod1ActorRecord_t*a,const cod1ActorLease_t*l){
 if(c->target.serial){
 @LIVE@
 }else return 0;
 return 1;
}
static cod1ActorRecord_t actor;
static C1MapMovement bound;
static C1PredictionMotion result;
static const char*headingRefused;
static int ActorInterestPoint(C1MapMovement*c,float origin[3],const float**point){
 if(c->target.serial){
  assert(!c->releasedFacing&&c->target.serial==opponent.serial);
  requests++;*point=NULL;
  if(query==-1)return 0;
  if(query==-2)return 1;
  if(query==-3)actor.observations.row[1].word[2]++;
  if(query==-4)actor.observationTargets[1].serial++;
  if(query==-6)return 1;
  if(query==-7)return 0;
  if(query==-8)actor.observations.row[1].word[9]++;
  if(query==-9)cod1History[0][1].releasedSerial--;
  if(query==-10)actor.observationTargets[1]=(Cod1ObservationTarget){opponent.entity,opponent.serial};
  if(query==-11)cod1Sentients[0].serial++;
  if(query==-22)actor.observationTargets[1]=(Cod1ObservationTarget){opponent.entity,opponent.serial};
  if(query==-23)actor.observations.row[1].word[9]++;
  if(query==-24)alive=0;
  origin[0]=-10;origin[1]=20;origin[2]=5;*point=origin;
  return 1;
 }
 assert(c->releasedFacing||c->releasedGait);
 requests++;*point=NULL;
 if(query==15)cod1Sentients[0].enemy=opponent.entity;
 if(query==14)return 0;
 if(query==13){origin[0]=10;origin[1]=65;origin[2]=5;*point=origin;}
 return 1;
}
static int ActorMapMovementCurrent(C1MapMovement*c){return current(c,&actor,&owner);}
static int exercise(unsigned team,int action,unsigned age,int fraction,int category,int remaining,
                    int aiming,int orientation,int mode,int fault){
 const int dying=0,pain=0,combat=1,cover=0,traversal=0,custom=0;
 const int atCover=action==101&&orientation==1&&category==4;
 struct {int now;} now={279650},*q=&now;
 level.time=now.now;headingRefused=NULL;
 C1MapMovement c={0};
 cod1ActorRecord_t*a=&actor;
 const cod1ActorLease_t*l=&owner;
 const float position[3]={10,20,5};
 C1PredictionMotion*t=&result;
 C1PathStep plan={0};
 memset(a,0,sizeof(*a));memset(t,0,sizeof(*t));
 memset(cod1Sentients,0,sizeof(cod1Sentients));
 cod1Sentients[0].enemyKnown=1;cod1Sentients[0].enemy=opponent.entity;
 cod1Sentients[0].defaults.team=team;cod1Sentients[1].defaults.team=3-team;
 a->alive=a->combat.active=alive=1;a->combat.enemy=opponent.entity;
 a->defaults.allocation.cell0120=orientation;
 a->defaults.allocation.cell0134=mode;c.overrideMode=mode;
 a->scriptedController.timer28=action;a->mapPath.source=category==7?3:1;a->mapPath.category=category;
 a->nativeData.orientation=(cod1ActorOrientationDefaults_t){5,38,39};
 a->orientAngles138[0]=10;a->orientAngles138[1]=170;a->orientAngles138[2]=171;
 float enemy[3]={10,105,5};
 memcpy(g_entities[opponent.entity.slot].r.currentOrigin,enemy,sizeof(enemy));
 a->observationTargets[1]=(Cod1ObservationTarget){opponent.entity,opponent.serial};
 uint32_t *row=a->observations.row[1].word;
 row[0]=fraction>0;float visibility=.5f*fraction;memcpy(row+1,&visibility,4);
 row[2]=q->now-age;
 if(fault<=-19){
  a->observationTargets[1]=(Cod1ObservationTarget){0};
  if(fault==-20)a->observationTargets[1].owner=opponent.entity;
  if(fault==-21)row[9]=0x44700000;
 }else if(fault<=-5){
  /* The previous opponent has left a physical history row. The new
   * enemy has a valid lease and has not been sampled by this observer. */
  Cod1ObservationHistory*h=cod1History[0]+1;
  a->owner=cod1Sentients[0].owner=owner.entity;
  a->serial=cod1Sentients[0].serial=owner.serial;
  a->observationTargets[1]=(Cod1ObservationTarget){0};
  if(action!=100){a->turretMount.currentTop=1;a->turretMount.currentStack[1]=8;}
  a->mapPath.source=1;
  h->observerSerial=owner.serial;h->releasedSerial=opponent.serial-1;h->epoch=owner.entity.epoch;
  row[9]=0x44700000;memcpy(h->tail,row+1,sizeof(h->tail));
  if(fault==-12)h->observerSerial++;
  if(fault==-13)h->releasedSerial=opponent.serial;
  if(fault==-14)h->epoch++;
  if(fault==-15)h->tail[14]++;
  if(fault==-16)a->observationTargets[1].owner=opponent.entity;
  if(fault==-17)h->releasedSerial=0;
  if(fault==-18)row[0]=0x100;
 }
 C1PFSetWord(c.path,0x3bc,q->now-3000);
 C1PFSetShort(c.path,0x380,remaining);
 memcpy(a->defaults.pathWords,c.path,sizeof(c.path));a->pathGraphReceipt=a->goalGraphReceipt=9;
 a->combat.receipt=a->goalGraphReceipt;
 a->mapPath.frame=5;a->mapPath.goal=a->goal.assignment=8;
 a->turretMount.currentStack[0]=2;
 claim=0;
 if((action==200&&(category==4||category==7))||(category==2&&action>=203&&action<=210)){
  a->mapPath.source=a->scriptedController.currentSource=category==4?GSC_MAP_COMBAT:GSC_MAP_REACQUIRE;
  a->scriptedController.lastSelectionFrame=a->mapPath.frame;
  a->scriptedController.selectionSerial=41;a->defaults.allocation.cell025c=category;
  if(!remaining)a->pathGraphReceipt=0;
 }
 if(action==100&&(category==7||category==1)){
  claim=1;a->turretMount.currentStack[0]=1;
  a->mapPath.source=a->scriptedController.currentSource=category==7?1:2;
  a->scriptedController.lastSelectionFrame=a->mapPath.frame;
  a->scriptedController.selectionSerial=41;a->defaults.allocation.cell025c=category;
  a->combat.receipt=a->goalGraphReceipt;
  if(!remaining)a->pathGraphReceipt=0;
  if(category==7&&(remaining==4||(remaining==2&&fault==22))){
   a->mapPath.timeout=level.time+(remaining==4?-850:150);a->pair=1;a->avoidance77c.owner.slot=8;
   C1PFSetShort(c.path,0x382,remaining);C1PFSetShort(c.path,0x38a,8);
   memcpy(a->defaults.pathWords,c.path,sizeof(c.path));
  }
 }
 c.history.direction[0][0]=-1;
 query=fault;requests=0;rootValid=1;
 if(fault>=12){
  a->turretMount.currentTop=1;a->turretMount.currentStack[1]=8;
  a->combat.enemy=cod1Sentients[0].enemy=(Ref){0};
  if(fault==16)a->combat.enemy.slot=1;
  if(fault==17)cod1Sentients[0].enemy.generation=1;
  if(fault==18)cod1Sentients[0].enemyKnown=0;
  if(fault==19)rootValid=0;
  if(fault==20)a->turretMount.currentStack[1]=7;
  if(fault==21)a->turretMount.currentTop=0;
 }
 switch(fault){
 case 1:a->observationTargets[1].serial++;break;
 case 2:a->observationTargets[1].owner.generation++;break;
 case 3:row[1]=0x7fc00000;break;
 case 4:row[2]=0;break;
 case 5:cod1Sentients[0].enemyKnown=0;break;
 case 6:a->combat.enemy.generation++;break;
 case 7:alive=0;break;
 case 8:cod1Sentients[1].defaults.team=team;break;
 case 9:row[2]=q->now+1;break;
 case 10:row[1]=0x40000000;break;
 case 11:row[1]=0xbf800000;break;
 }
 const int moving=ActorMapCombatMoving(a);
 @GATE@
 bound=c;
 if(!current(&c,a,l))goto fail;
 if(aiming){
  const int arrivalReturn=0,interest=0;
  unsigned char life[256]={0};
  C1PredictionFacing f={0};float interestOrigin[3];
  const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
  f.base[0]=o->pitch;f.base[1]=o->yaw;f.base[2]=o->yawCopy;
  memcpy(f.alternate,a->orientAngles138,12);f.now=q->now;f.from=position;f.enemy=c.enemy;
  t->root.q2[1]=1;t->root.translation[0]=7;t->root.translation[1]=4;
  @ANGLE@
 }else{
  unsigned char life[256]={0};
  if(remaining>0&&fault>-5){float speed=55;memcpy(life+12,&speed,4);}
  memcpy(plan.path,c.path,sizeof(c.path));plan.history=c.history;
  plan.heading=120;t->category=category;
  if(c.releasedGait){
   const cod1ActorOrientationDefaults_t*o=&a->nativeData.orientation;
   if(category==7){t->base[0]=o->pitch;t->base[1]=o->yaw;t->base[2]=o->yawCopy;}
   else C1PathStepFacing(&plan,o->pitch,o->yaw,o->yawCopy,t->base);
   t->desired=t->base[2];memcpy(t->alternate,a->orientAngles138,12);
   const int held=0,changedTravel=0;
   if(plan.traverse)goto fail;
   @DISPATCH@
   if(!mode&&ActorMapInterestMode(remaining,remaining&&category!=7?55:0,0)){
    const float*point=NULL;float origin[3];
    if(!ActorInterestPoint(&c,origin,&point)||!ActorMapMovementCurrent(&c))goto fail;
    if(point&&!ActorVisibleAngles(position,point,0,t->base))goto fail;
    t->desired=t->base[2];
   }
  }else if(!ActorMapTravelAngles(&c,&plan,a,q->now,position,life,t,&headingRefused))goto fail;
 }
 return 1;
fail:
 return 0;
}
static int same(void){return current(&bound,&actor,&owner);}
static int invariant(void){
 const float initial[3]={5,38,39},alternate[3]={10,170,171};
 return !memcmp(result.base,initial,12)&&!memcmp(result.alternate,alternate,12)&&result.desired==39;
}
int main(void){
 int count=0,blocked=0,wrong=0;
 for(unsigned age=0;age<=1000;++age){
  for(int category=2;category<=7;category+=5){
   int ok=exercise(2,202,age,0,category,0,1,4,0,0);
   count++;
   cod1ActorRecord_t ordinary=actor;ordinary.combat.active=0;
   C1MapNotice existing;
   assert(ActorMapNoticeRead(&owner,&ordinary,level.time,&existing)&&!existing.face);
   if(!ok){blocked++;continue;}
   if(!invariant())wrong++;
   assert(result.physics==(category==7?1:2));
  }
 }
 printf("combat heading cases=%d refused=%d wrong-heading=%d\n",count,blocked,wrong);
 if(blocked||wrong)return 3;
 for(int k=1;k<=11;k++){
  assert(!exercise(2,202,550,0,7,0,1,4,0,k));
  assert(headingRefused&&!strcmp(headingRefused,k>=5&&k<=7?"target":"sight"));
 }
 assert(!exercise(2,202,1001,0,7,0,1,4,0,0));
 assert(exercise(2,202,600,0,7,0,1,4,0,0)&&same());
 #define STALE(edit,restore) do{edit;assert(!same());restore;assert(same());}while(0)
 STALE(++actor.observations.row[1].word[2],--actor.observations.row[1].word[2]);
 STALE(actor.observations.row[1].word[1]=0x3f000000,actor.observations.row[1].word[1]=0);
 STALE(++actor.observations.row[1].word[0],--actor.observations.row[1].word[0]);
 STALE(++actor.observationTargets[1].serial,--actor.observationTargets[1].serial);
 STALE(++actor.observationTargets[1].owner.generation,--actor.observationTargets[1].owner.generation);
 STALE(++actor.scriptedController.timer28,--actor.scriptedController.timer28);
 STALE(++actor.defaults.allocation.cell0134,--actor.defaults.allocation.cell0134);
 STALE(cod1Sentients[0].defaults.team=1,cod1Sentients[0].defaults.team=2);
 STALE(alive=0,alive=1);
 STALE(level.time+=401,level.time-=401);
 /* Both owners have retired the enemy while 593BE still owns RUN.
  * For a fixed override keep +124 and +138. Motion writes +138 only.
  * An unforced travelling actor follows the path with nonzero XY. */
 for(int action=211;action<=215;action+=4){
  for(int mode=0;mode<=2;mode++){
   assert(exercise(2,action,0,0,1,2,0,4,mode,12)&&same());
   assert(bound.releasedGait&&!bound.releasedFacing&&!bound.target.serial&&!requests);
   assert(result.desired==(mode==1?171:120));
   assert(result.base[2]==(mode?39:120)&&result.alternate[2]==(mode==2?120:171));
   STALE(++actor.combat.enemy.generation,--actor.combat.enemy.generation);
   STALE(++cod1Sentients[0].enemy.slot,--cod1Sentients[0].enemy.slot);
   STALE(--cod1Sentients[0].enemyKnown,++cod1Sentients[0].enemyKnown);
   STALE(--actor.turretMount.currentTop,++actor.turretMount.currentTop);
   STALE(++actor.turretMount.currentStack[1],--actor.turretMount.currentStack[1]);
   STALE(++actor.defaults.allocation.cell0120,--actor.defaults.allocation.cell0120);
   STALE(++actor.defaults.allocation.cell0134,--actor.defaults.allocation.cell0134);
   STALE(++actor.goal.assignment,--actor.goal.assignment);
   STALE(--actor.pathGraphReceipt,++actor.pathGraphReceipt);
   STALE(++actor.scriptedController.timer28,--actor.scriptedController.timer28);
   STALE(++actor.mapPath.category,--actor.mapPath.category);
   STALE(rootValid=0,rootValid=1);
   STALE(actor.alive=0,actor.alive=1);
   STALE(actor.combat.active=0,actor.combat.active=1);
   STALE(cod1Sentients[0].enemy=opponent.entity,cod1Sentients[0].enemy=(Ref){0});
   for(int f=16;f<=21;f++)assert(!exercise(2,action,0,0,1,2,0,4,mode,f));
   assert(!exercise(2,action,0,0,1,0,0,4,mode,12));
   assert(!exercise(2,action,0,0,1,2,0,4,3,12));
   assert(!exercise(2,action,0,0,7,2,0,4,mode,12));
  }
 }
 /* Pegasus Day, STOP at cover with no path after target retirement.
  * Keep the old angles without a point, or face a current point. */
 assert(exercise(2,100,0,0,7,0,0,4,0,12)&&same()&&requests==1&&invariant());
 assert(bound.releasedGait&&!bound.target.serial&&!bound.releasedFacing);
 STALE(claim=0,claim=1);
 STALE(--actor.combat.receipt,++actor.combat.receipt);
 STALE(++actor.turretMount.currentStack[0],--actor.turretMount.currentStack[0]);
 STALE(++actor.pathGraphReceipt,--actor.pathGraphReceipt);
 STALE(++actor.defaults.allocation.cell025c,--actor.defaults.allocation.cell025c);
 STALE(++actor.scriptedController.timer28,--actor.scriptedController.timer28);
 STALE(--actor.scriptedController.currentSource,++actor.scriptedController.currentSource);
 STALE(actor.scriptedController.selectionSerial=0,actor.scriptedController.selectionSerial=41);
 STALE(actor.mapPath.frame+=2,actor.mapPath.frame-=2);
 STALE(++actor.mapPath.goal,--actor.mapPath.goal);
 STALE(++actor.defaults.pathWords[0x382],--actor.defaults.pathWords[0x382]);
 assert(exercise(2,100,0,0,7,0,0,4,0,13)&&same()&&requests==1&&result.desired==90);
 for(int fault=14;fault<=21;fault++)assert(!exercise(2,100,0,0,7,0,0,4,0,fault));
 assert(!exercise(2,100,0,0,7,2,0,4,0,12));
 assert(!exercise(2,100,0,0,7,0,0,3,0,12));
 assert(!exercise(2,100,0,0,7,0,0,4,3,12));
 /* STOP at a cover yield still has four unconsumed points. Only the
  * released heading changes. Keep the active route and expired timer. */
 assert(exercise(2,100,0,0,7,4,0,4,0,12)&&same()&&requests==1&&invariant());
 assert(bound.releasedGait&&!bound.target.serial&&!bound.releasedFacing);
 assert(actor.mapPath.timeout==level.time-850&&!memcmp(actor.defaults.pathWords,bound.path,sizeof(bound.path)));
 STALE(claim=0,claim=1);
 STALE(actor.pair=-1,actor.pair=1);
 STALE(++actor.avoidance77c.owner.slot,--actor.avoidance77c.owner.slot);
 STALE(++actor.mapPath.singleWait,--actor.mapPath.singleWait);
 STALE(actor.mapPath.timeout=0,actor.mapPath.timeout=level.time-850);
 STALE(actor.mapPath.timeout=level.time+501,actor.mapPath.timeout=level.time-850);
 STALE(++actor.pathGraphReceipt,--actor.pathGraphReceipt);
 STALE(++actor.mapPath.goal,--actor.mapPath.goal);
 STALE(++actor.scriptedController.timer28,--actor.scriptedController.timer28);
 STALE(++actor.defaults.pathWords[0x380],--actor.defaults.pathWords[0x380]);
 STALE(--actor.defaults.pathWords[0x382],++actor.defaults.pathWords[0x382]);
 assert(exercise(2,100,0,0,7,4,0,4,0,13)&&same()&&requests==1&&result.desired==90);
 for(int fault=14;fault<=21;fault++)assert(!exercise(2,100,0,0,7,4,0,4,0,fault));
 assert(!exercise(2,100,0,0,7,4,0,4,1,12)&&!requests);
 assert(exercise(2,100,0,0,7,2,0,4,0,22)&&same()&&requests==1&&invariant());
 assert(actor.mapPath.timeout==level.time+150&&!memcmp(actor.defaults.pathWords,bound.path,sizeof(bound.path)));
 STALE(actor.mapPath.timeout=level.time+501,actor.mapPath.timeout=level.time+150);
 STALE(++actor.avoidance77c.owner.slot,--actor.avoidance77c.owner.slot);
 STALE(--actor.defaults.pathWords[0x382],++actor.defaults.pathWords[0x382]);
 puts("PASS cover STOP with a retained yield after target retirement");
 /* A retained REACQUIRE can lose its enemy while standing in mode 4.
  * Keep the old angles or turn to a point, without using the old enemy. */
 for(int team=1;team<=2;team++){
  assert(exercise(team,200,0,0,7,0,1,4,0,12)&&same()&&requests==1&&invariant());
  assert(bound.releasedFacing==4&&!bound.releasedGait&&!bound.target.serial&&result.physics==1);
  STALE(++actor.turretMount.claimedNode40,--actor.turretMount.claimedNode40);
  STALE(++actor.combat.coverRoot,--actor.combat.coverRoot);
  STALE(--actor.turretMount.currentStack[0],++actor.turretMount.currentStack[0]);
  STALE(--actor.combat.receipt,++actor.combat.receipt);
  STALE(++actor.goal.assignment,--actor.goal.assignment);
  STALE(++actor.pathGraphReceipt,--actor.pathGraphReceipt);
  STALE(++actor.defaults.pathWords[0x382],--actor.defaults.pathWords[0x382]);
  STALE(++actor.defaults.allocation.cell025c,--actor.defaults.allocation.cell025c);
  STALE(++actor.defaults.allocation.cell0134,--actor.defaults.allocation.cell0134);
  STALE(++actor.defaults.allocation.cell0120,--actor.defaults.allocation.cell0120);
  STALE(++actor.scriptedController.timer28,--actor.scriptedController.timer28);
  STALE(--actor.scriptedController.currentSource,++actor.scriptedController.currentSource);
  STALE(actor.scriptedController.selectionSerial=0,actor.scriptedController.selectionSerial=41);
  STALE(++actor.mapPath.frame,--actor.mapPath.frame);
  STALE(++actor.mapPath.source,--actor.mapPath.source);
  STALE(++actor.mapPath.category,--actor.mapPath.category);
  STALE(++actor.mapPath.kind,--actor.mapPath.kind);
  assert(exercise(team,200,0,0,7,0,1,4,0,13)&&same()&&requests==1&&fabsf(result.desired-90.f)<.01f);
  for(int fault=14;fault<=21;fault++)assert(!exercise(team,200,0,0,7,0,1,4,0,fault));
  assert(!exercise(team,200,0,0,7,2,1,4,0,12)&&!requests);
  assert(exercise(team,200,0,0,7,0,1,4,1,13)&&same()&&!requests);
  assert(bound.releasedFacing==4&&!bound.releasedGait&&!bound.target.serial&&result.physics==1);
  assert(result.desired==171&&!memcmp(result.base,(float[]){5,38,39},12));
  assert(!memcmp(result.alternate,(float[]){10,170,171},12));
  STALE(--actor.defaults.allocation.cell0134,++actor.defaults.allocation.cell0134);
  STALE(++actor.pathGraphReceipt,--actor.pathGraphReceipt);
  STALE(++actor.scriptedController.timer28,--actor.scriptedController.timer28);
  STALE(++actor.mapPath.frame,--actor.mapPath.frame);
  for(int fault=16;fault<=21;fault++)assert(!exercise(team,200,0,0,7,0,1,4,1,fault)&&!requests);
  assert(!exercise(team,200,0,0,7,0,1,4,2,12)&&!requests);
  assert(!exercise(team,200,0,0,7,0,0,4,0,12)&&!requests);
 }
 puts("PASS stopped reacquisition after target retirement, interest scan, fixed heading and stale selections");
 for(int team=1;team<=2;team++)for(int action=203;action<=210;action++){
  if(action==207||action==209){
   assert(!exercise(team,action,0,0,2,0,1,4,0,12));continue;
  }
  assert(exercise(team,action,0,0,2,0,1,4,0,12)&&same()&&requests==1&&invariant());
  assert(bound.releasedFacing==4&&!bound.releasedGait&&!bound.target.serial&&result.physics==2);
  STALE(++actor.turretMount.claimedNode40,--actor.turretMount.claimedNode40);
  STALE(++actor.combat.coverRoot,--actor.combat.coverRoot);
  STALE(++actor.mapPath.frame,--actor.mapPath.frame);
  STALE(++actor.mapPath.kind,--actor.mapPath.kind);
  STALE(++actor.mapPath.source,--actor.mapPath.source);
  STALE(++actor.mapPath.category,--actor.mapPath.category);
  STALE(++actor.defaults.allocation.cell025c,--actor.defaults.allocation.cell025c);
  STALE(++actor.pathGraphReceipt,--actor.pathGraphReceipt);
  STALE(++actor.defaults.pathWords[0x382],--actor.defaults.pathWords[0x382]);
  STALE(++actor.combat.enemy.generation,--actor.combat.enemy.generation);
  assert(exercise(team,action,0,0,2,0,1,4,0,13)&&same()&&requests==1&&fabsf(result.desired-90.f)<.01f);
  assert(exercise(team,action,0,0,2,0,1,4,1,13)&&same()&&!requests&&result.desired==171);
  for(int fault=14;fault<=21;fault++)assert(!exercise(team,action,0,0,2,0,1,4,0,fault));
  assert(!exercise(team,action,0,0,2,2,1,4,0,12)&&!requests);
  assert(!exercise(team,action,0,0,2,0,1,4,2,12)&&!requests);
 }
 puts("PASS pathless critical search after target retirement, both teams and stale references");
 /* A critical stationary MAIN can retain +134=1 after both enemy refs
  * retire. The fixed script angles require neither a target nor a point. */
 for(int team=1;team<=2;team++){
  assert(exercise(team,200,0,0,4,0,1,3,1,13)&&same()&&!requests);
  assert(bound.releasedFacing==3&&!bound.releasedGait&&!bound.target.serial);
  assert(result.desired==171&&result.physics==2);
  assert(!memcmp(result.base,(float[]){5,38,39},12)&&!memcmp(result.alternate,(float[]){10,170,171},12));
  STALE(++actor.combat.enemy.generation,--actor.combat.enemy.generation);
  STALE(++cod1Sentients[0].enemy.slot,--cod1Sentients[0].enemy.slot);
  STALE(--cod1Sentients[0].enemyKnown,++cod1Sentients[0].enemyKnown);
  STALE(--actor.turretMount.currentTop,++actor.turretMount.currentTop);
  STALE(--actor.turretMount.currentStack[1],++actor.turretMount.currentStack[1]);
  STALE(--actor.turretMount.currentStack[0],++actor.turretMount.currentStack[0]);
  STALE(--actor.combat.receipt,++actor.combat.receipt);
  STALE(++actor.goal.assignment,--actor.goal.assignment);
  STALE(++actor.pathGraphReceipt,--actor.pathGraphReceipt);
  STALE(++actor.defaults.pathWords[0x382],--actor.defaults.pathWords[0x382]);
  STALE(++actor.defaults.allocation.cell025c,--actor.defaults.allocation.cell025c);
  STALE(++actor.defaults.allocation.cell0134,--actor.defaults.allocation.cell0134);
  STALE(++actor.defaults.allocation.cell0120,--actor.defaults.allocation.cell0120);
  STALE(++actor.scriptedController.timer28,--actor.scriptedController.timer28);
  STALE(--actor.scriptedController.currentSource,++actor.scriptedController.currentSource);
  STALE(actor.scriptedController.selectionSerial=0,actor.scriptedController.selectionSerial=41);
  STALE(++actor.mapPath.frame,--actor.mapPath.frame);
  STALE(++actor.mapPath.source,--actor.mapPath.source);
  STALE(++actor.mapPath.category,--actor.mapPath.category);
  STALE(++actor.mapPath.kind,--actor.mapPath.kind);
  STALE(rootValid=0,rootValid=1);
  for(int fault=16;fault<=21;fault++)assert(!exercise(team,200,0,0,4,0,1,3,1,fault)&&!requests);
  assert(!exercise(team,200,0,0,4,1,1,3,1,12)&&!requests);
  assert(!exercise(team,200,0,0,4,0,1,3,2,12)&&!requests);
  assert(!exercise(team,200,0,0,4,0,0,3,1,12)&&!requests);
  assert(!exercise(team,200,0,0,4,0,1,3,1,7)&&!requests);
 }
 puts("PASS fixed combat heading after target retirement, no point scan, both teams and stale selections");
 assert(exercise(2,101,0,0,4,0,1,1,0,0)&&same()&&!requests&&result.desired==39);
 assert(exercise(2,101,0,0,3,0,1,1,3,12)&&same()&&requests==1&&result.desired==171);
 assert(!memcmp(result.base,(float[]){5,38,39},12)&&!memcmp(result.alternate,(float[]){10,170,171},12));
 STALE(++actor.combat.enemy.generation,--actor.combat.enemy.generation);
 STALE(++cod1Sentients[0].enemy.slot,--cod1Sentients[0].enemy.slot);
 STALE(--cod1Sentients[0].enemyKnown,++cod1Sentients[0].enemyKnown);
 STALE(--actor.turretMount.currentTop,++actor.turretMount.currentTop);
 STALE(++actor.turretMount.currentStack[1],--actor.turretMount.currentStack[1]);
 STALE(++actor.defaults.allocation.cell0120,--actor.defaults.allocation.cell0120);
 STALE(--actor.defaults.allocation.cell0134,++actor.defaults.allocation.cell0134);
 STALE(rootValid=0,rootValid=1);
 assert(exercise(2,101,0,0,3,0,1,1,3,13)&&requests==1&&fabsf(result.desired-90.f)<.01f&&result.base[2]==39);
 assert(exercise(2,200,0,0,7,0,1,3,0,13)&&requests==1&&fabsf(result.desired-90.f)<.01f&&result.alternate[2]==171);
 for(int k=14;k<=21;k++){
  assert(!exercise(2,101,0,0,3,0,1,1,3,k));
  assert(requests==(k==14||k==15));
 }
 assert(!exercise(2,101,0,0,3,0,0,1,3,12)&&!requests);
 assert(!exercise(2,101,0,0,3,0,1,1,1,12)&&!requests);
 assert(!exercise(2,202,0,0,7,0,1,4,0,12)&&!requests);
 assert(exercise(2,202,800,1,7,0,1,4,0,0)&&!invariant()&&fabsf(result.desired-90.f)<.01f);
 assert(exercise(2,202,50,0,7,0,1,3,0,0)&&fabsf(result.desired-90.f)<.01f);
 assert(exercise(1,202,50,0,7,0,1,4,0,0)&&fabsf(result.desired-90.f)<.01f);
 assert(exercise(2,211,50,0,7,0,1,4,0,0)&&fabsf(result.desired-90.f)<.01f);
 assert(exercise(1,202,500,0,7,0,1,4,0,0)&&!requests&&fabsf(result.desired-90.f)<.01f);
 assert(exercise(1,202,550,0,7,0,1,4,0,0)&&requests==1&&fabsf(result.desired-180.f)<.01f);
 assert(exercise(2,211,550,0,7,0,1,4,0,0)&&requests==1&&fabsf(result.desired-180.f)<.01f);
 /* A fresh target may precede the first sample, including when a
  * newly spawned ally reuses an opponent's retired Sentient slot. */
 assert(exercise(1,202,279650,0,7,0,1,4,0,-19)&&requests==1&&fabsf(result.desired-180.f)<.01f);
 assert(!actor.observationTargets[1].serial&&!actor.observations.row[1].word[2]);
 assert(exercise(1,202,279650,0,7,0,1,4,0,0)&&requests==1&&fabsf(result.desired-180.f)<.01f);
 assert(exercise(1,202,279650,0,7,0,1,4,0,-2)&&requests==1&&invariant());
 {float seen;assert(!ActorMapSightFraction(&actor,&opponent,0,0,&seen));}
 for(int fault=-20;fault>=-24;fault--){
  assert(!exercise(1,202,279650,0,7,0,1,4,0,fault)&&requests==(fault<=-22));
  assert(headingRefused&&!strcmp(headingRefused,"combat-node"));
 }
 for(int fault=1;fault<=3;fault++)
  assert(!exercise(1,202,279650,0,7,0,1,4,0,fault)&&!requests);
 assert(exercise(1,202,279650,0,7,0,1,4,0,-5)&&requests==1&&fabsf(result.desired-180.f)<.01f);
 for(int fault=-7;fault>=-18;fault--){
  assert(!exercise(1,202,279650,0,7,0,1,4,0,fault)&&requests==(fault>=-11));
  assert(headingRefused&&!strcmp(headingRefused,"combat-node"));
 }
 puts("PASS unsampled combat target, graph lookup, empty or retired row and stale history rejection");
 /* A held stop during a sidestep resolves a node for the replacement,
  * without granting a live visibility fraction from the retired row. */
 assert(exercise(2,211,67400,0,7,2,0,4,0,-5)&&requests==1&&fabsf(result.desired-180.f)<.01f);
 assert(!actor.observationTargets[1].serial&&ActorObservationReused(&actor,&opponent));
 {float seen;assert(!ActorMapSightFraction(&actor,&opponent,level.time-67400,0,&seen));}
 assert(exercise(2,211,67400,0,7,2,0,4,0,-6)&&requests==1&&invariant());
 for(int fault=-7;fault>=-18;--fault){
  assert(!exercise(2,211,67400,0,7,2,0,4,0,fault)&&requests==(fault>=-11));
  assert(headingRefused&&!strcmp(headingRefused,"travel-node"));
 }
 assert(exercise(2,202,550,0,7,0,1,3,0,0)&&requests==1&&fabsf(result.desired-180.f)<.01f);
 for(int aiming=0;aiming<=1;aiming++){
  assert(exercise(1,215,550,0,aiming?7:1,0,aiming,4,0,0)&&requests==1&&fabsf(result.desired-180.f)<.01f);
  assert(exercise(1,215,550,0,aiming?7:1,0,aiming,4,0,-2)&&requests==1&&invariant());
  for(int fault=-4;fault<0;fault++)if(fault!=-2){
   assert(!exercise(1,215,550,0,aiming?7:1,0,aiming,4,0,fault)&&requests==1);
   assert(headingRefused&&!strcmp(headingRefused,aiming?"combat-node":"travel-node"));
  }
 }
 assert(exercise(2,202,550,0,7,0,1,4,1,0)&&result.desired==171);
 assert(exercise(2,202,550,0,7,0,1,4,2,0)&&result.desired==171);
 assert(exercise(2,202,550,0,7,0,1,4,3,0)&&requests==1&&fabsf(result.desired-180.f)<.01f&&result.base[2]==39);
 assert(exercise(2,202,50,0,7,0,1,4,3,0)&&fabsf(result.desired-90.f)<.01f&&result.base[2]==39);
 assert(exercise(2,215,550,0,7,3,0,4,0,0)&&fabsf(result.desired-180.f)<.01f);
 assert(exercise(2,215,550,0,1,3,0,4,0,0)&&result.desired==120);
 /* A moving opponent on Red Square can spend 1050 ms out of sight.
  * Expiration drops only visibility. Future and stale-owner rows fail. */
 for(unsigned age=1001;age<=1250;age++){
  for(int visible=0;visible<=1;visible++){
   assert(exercise(1,215,age,visible,1,3,0,4,0,0)&&result.desired==120);
   assert(exercise(2,215,age,visible,1,3,0,4,0,0)&&result.desired==120&&bound.sight.path);
   assert(exercise(2,100,age,visible,1,3,0,4,0,0)&&result.desired==120&&bound.sight.path);
  }
 }
 /* A cover RUN acquires an enemy in a reused slot. Travel continues
  * on the existing path without borrowing the dead target's sight. */
 assert(exercise(2,100,66950,0,1,4,0,4,0,-5)&&result.desired==120&&bound.sight.path&&same());
 assert(bound.sight.retired==opponent.serial-1&&!bound.sight.seen&&!bound.sight.fraction);
 STALE(--cod1History[0][1].releasedSerial,++cod1History[0][1].releasedSerial);
 STALE(++actor.observations.row[1].word[9];++cod1History[0][1].tail[8],
       --actor.observations.row[1].word[9];--cod1History[0][1].tail[8]);
 STALE(++actor.pathGraphReceipt,--actor.pathGraphReceipt);
 STALE(actor.observationTargets[1].serial++,actor.observationTargets[1].serial--);
 assert(!exercise(2,100,66950,0,1,0,0,4,0,-5));
 assert(!exercise(2,100,279650,0,1,4,0,4,0,-5));
 assert(!exercise(2,100,-50,0,1,4,0,4,0,-5));
 for(int fault=-12;fault>=-18;fault--)assert(!exercise(2,100,66950,0,1,4,0,4,0,fault));
 assert(exercise(2,100,1000,1,1,3,0,4,0,0)&&!bound.sight.path);
 assert(exercise(2,100,1050,1,1,3,0,4,0,0)&&bound.sight.path&&same());
 STALE(claim=0,claim=1);
 STALE(++actor.observationTargets[1].serial,--actor.observationTargets[1].serial);
 STALE(actor.observations.row[1].word[1]=0,actor.observations.row[1].word[1]=0x3f000000);
 STALE(++actor.pathGraphReceipt,--actor.pathGraphReceipt);
#undef STALE
 assert(!exercise(2,100,1050,1,1,0,0,4,0,0));
 for(int fault=1;fault<=11;fault++)assert(!exercise(2,100,1050,1,1,3,0,4,0,fault));
 for(int fault=1;fault<=11;fault++)
  if(fault<=4||fault>=9)assert(!exercise(1,215,1050,0,1,3,0,4,0,fault));
 assert(exercise(2,215,550,0,7,0,0,4,0,0)&&invariant());
 /* Keep the first view live across a second call. The same allocation
  * and full row are accepted. A changed serial, lease generation or
  * independently valid observation must never revive the older view. */
 C1MapMovement prior;
 cod1ActorLease_t firstOwner,firstTarget;
 assert(exercise(2,202,550,0,7,0,1,4,0,0));
 prior=bound;firstOwner=owner;firstTarget=opponent;
 assert(exercise(2,202,550,0,7,0,1,4,0,0)&&current(&prior,&actor,&firstOwner));
 assert(exercise(2,202,551,0,7,0,1,4,0,0)&&same()&&!current(&prior,&actor,&firstOwner));
 assert(exercise(2,202,550,1,7,0,1,4,0,0)&&same()&&!current(&prior,&actor,&firstOwner));
 ++opponent.entity.generation;
 assert(exercise(2,202,550,0,7,0,1,4,0,0)&&same()&&!current(&prior,&actor,&firstOwner));
 opponent=firstTarget;++opponent.serial;
 assert(exercise(2,202,550,0,7,0,1,4,0,0)&&same()&&!current(&prior,&actor,&firstOwner));
 opponent=firstTarget;++owner.entity.generation;
 assert(exercise(2,202,550,0,7,0,1,4,0,0)&&same()&&!current(&prior,&actor,&firstOwner));
 assert(exercise(2,202,550,0,7,0,1,4,0,0)&&current(&bound,&actor,&owner));
 puts("PASS retained/moving, visible, 211, override, reentry, owner/target reuse and refusal diagnostics");
 return 0;
}
"""


def source():
    prefix="game/gsc_host/g_cod1_actor_"
    step=read(TARGET)
    movement=read(prefix+"locomotion_resources.inc")
    facing=take(movement[movement.index('#include "../bg_cod1_actor_body_turn14.h"'):],
                'typedef struct {','/* The prediction class')
    direct=take(step,'static int ActorMapDirectFacing(','/* 553E0.')
    watch='static int ActorMapCombatMoving(const cod1ActorRecord_t*);\n'
    watch+=take(step,'typedef struct {\n unsigned stamp,seen;','static int ActorMapSightFraction(')+fn(step,'ActorMapHeadingSight')
    notice=take(step,"typedef struct C1MapNotice {","} C1MapNotice;")+"} C1MapNotice;\n"+fn(step,'ActorMapNoticeRead')
    target=take(step," if(combat){\n  const cod1SentientRecord_t*from="," ActorReserveTransfer(&c.fields")
    live=take(step,"  cod1ActorLease_t current;\n  const cod1SentientRecord_t*t=",
              " }else if(a->combat.active&&a->alive&&a->mapPath.source!=GSC_MAP_PAIN)")
    angles=take(step,"  f.useAlternate=c.overrideMode!=0;","  memcpy(plan.path,c.path,sizeof(plan.path));")
    code=CALL.replace("@SIGHT_FIELD@","C1MapHeadingSight sight;")
    select=read(prefix+"locomotion_select.inc")
    gait="\n".join(fn(select,k) for k in ("ActorMapCriticalStopOwner","ActorMapStopGait","ActorMapStopShape",
                                           "ActorMapStopped","ActorMapSearchStop","ActorMapCoverTravel","ActorMapCombatTravel","ActorMapRetainedStop",
                                           "ActorMapCombatGaitSelection","ActorMapCombatMoving","ActorMapCombatStationary"))
    gait+="\n"+fn(step,"ActorMapInterestMode")
    code=code.replace("@RELEASED@","\n".join((gait,fn(step,"ActorMapReleasedFacing"),fn(step,"ActorMapReleasedGait"),fn(step,"ActorMapFixedHeading"))))
    dispatch=take(step[step.index(" if(!rootMotion){"):],"  }else if(c.overrideMode==2){","  if(!plan.traverse&&c.notice.target.serial)")
    code=code.replace("@DISPATCH@",dispatch.lstrip()[1:])
    code=code.replace("@TRAVEL@",direct).replace("@LIVE@",live).replace("@GATE@",target).replace("@ANGLE@",angles)
    registry=read(prefix+"registry.inc")
    history=take(registry,"typedef struct {\n    uint64_t observerSerial, releasedSerial, epoch;","/* Zero means no ownership")
    history+=take(read(prefix+"observation.inc"),"static uint64_t ActorHistoryRead(","/* 6AF28")
    history+=fn(read(prefix+"observation.inc"),"ActorVisibilityBinding")
    return "\n".join((HEAD,history,fn(registry,"ActorQuantizeAngle"),facing,
                      fn(read(prefix+"map_combat.inc"),"ActorMapSightFraction"),notice,watch,code))


def run(asan):
    with tempfile.TemporaryDirectory() as work:
        where=Path(work)
        (where/"check.c").write_text(source(),encoding="utf-8")
        flags=["/Od","/fsanitize=address","/Zi"] if asan else ["/O2","/fp:precise"]
        args=["cl","/nologo","/W3","/MT","/std:c11",*flags,"/Gy","/DWIN32","/D_WINDOWS",
              "/D_CRT_SECURE_NO_WARNINGS",*["/I"+str(b/d) for b in (PROFILE,SRC)
              for d in ("game","qcommon","")],"check.c","/link","/incremental:no","/opt:ref"]
        status=subprocess.run(args,cwd=where,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        output=status.stdout.decode("utf8",errors="replace")
        if status.returncode:
            print("\n".join(x for x in output.splitlines() if "error " in x)[:1420])
            raise SystemExit(4)
        status=subprocess.run([where/'check.exe'],cwd=where,timeout=20)
        status.check_returncode()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan",action="store_true")
    args=parser.parse_args()
    run(args.asan)
