"""Exercise the GAME path selector with a client Sentient, including callback changes."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <stddef.h>
#include <string.h>
#include <math.h>
#define ENTITYNUM_WORLD 1022
#include "bg_cod1_actor_detour14.h"
#include "bg_cod1_actor_gait14.h"
#include "bg_cod1_actor_stop14.h"
#include "g_cod1_actor_critical_core.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"

enum {COD1_ACTOR_LEASE_PLAYER=1,COD1_ACTOR_LEASE_ACTOR=2,COD1_ACTOR_CAPACITY=32,
      COD1_SENTIENT_CAPACITY=36,COD1_SPATIAL_ACTOR_CONTENTS=0x2000000,CONTENTS_CORPSE=0x4000000};
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {float position[3];} C1AC14Node;
typedef struct {uint64_t serial;GscEntityRef owner;} Cod1ObservationTarget;
typedef struct {GscEntityRef ref;uint64_t actorSerial;} C1ContactOwner;
static int cod1SentientByEntity[1024];
typedef struct {unsigned kind;uint64_t serial;GscEntityRef entity;unsigned sentientIndex,actorIndex;} cod1ActorLease_t;
typedef struct {cod1ActorLease_t lease;unsigned flags,contents;int linked;} cod1ActorPathView_t;
typedef struct {
 int activation,enemyKnown;
 GscEntityRef enemy;
 struct {int team;float goalradius;} defaults;
 struct {float position[3];} rawGoal;
} cod1SentientRecord_t;
typedef struct {
 int timer28,timer2c,timer34,currentSource,requestedCategory260,initTask,base_entered_ms,nativeClass268;
 unsigned lastCategory258;
 uint64_t selectionSerial,lastSelectionFrame,actorSerial;
} cod1ActorScriptedController_t;
typedef struct {
 uint64_t serial,goalGraphReceipt,pathGraphReceipt,positionAssignment;
 GscEntityRef owner;
 Cod1ObservationTarget avoidance778,avoidance77c;
 struct {C1ContactOwner hit;} contacts;
 struct {int active;uint64_t receipt;int coverRoot;GscEntityRef enemy;} combat;
 int activation,alive,positionPostinit,rawGoalCell078f;struct{int linked;}spatial;
 unsigned sentientIndex;
 struct {int currentStack[6],currentTop;unsigned claimedNode40;} turretMount;
 cod1ActorCriticalState_t critical;
 struct {struct {unsigned nativeServerFlags,cell01a4;}entity;} nativeData;
 cod1ActorScriptedController_t scriptedController;
 int pathPlanning;unsigned nativeMode264;
 struct {uint64_t serial;struct {struct {unsigned entry;}script;}edge;} mapTraverse;
 struct {uint64_t assignment;struct {unsigned index;}node;int assigned;} goal;
 struct {uint64_t goal,frame;int source,category,kind,timeout,singleWait;cod1ActorLease_t contact;
  struct {uint64_t selection,frame;unsigned mode;int source;} motionReturn;
 } mapPath;
 struct {
  union {unsigned char pathWords[C1PF_BYTES];uint32_t routeWords[C1PF_BYTES/4];};
  int cell0774,lifeWords[64];
  struct {int cell025c,cell0120;float interval,personalspace,walkdist;} allocation;
 } defaults;
} cod1ActorRecord_t;
typedef struct {float currentOrigin[3],mins[3],maxs[3];int linked;} entityShared_t;
typedef struct {entityShared_t r;struct {struct {float trBase[3];}pos;}s;int *client,inuse;} gentity_t;
typedef struct {
 struct {struct {struct {cod1ActorLease_t lease;}owner;}clock;
  struct {struct {struct {int program;}bank;}binding;uint64_t generation;}request;}frame;
 uint64_t traverseSelection;int traverseSource;
 struct {uint64_t selection,goal,graph;int until,source;unsigned counts;Cod1ObservationTarget peer,driver;} approachPop;
 cod1ActorRecord_t actor;cod1SentientRecord_t sentient;
 int firstInit,returned,interrupt,cover;
} C1MapPathOperation;
static int client,other,connected,goal,policy,fail,legs,stopped,current;
static struct {int integer;}g_debugMove;
static struct {int *clients,time;} level;
static gentity_t g_entities[82];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static cod1ActorLease_t owner={2,11,{7,80,2},0,0},player={1,17,{7,0,9},6,~0u};
static cod1ActorLease_t ally={2,37,{7,81,4},1,1};
static cod1ActorLease_t coming={2,47,{7,79,6},2,2};
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){
 return a->slot==b->slot&&a->epoch==b->epoch&&a->generation==b->generation;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return !memcmp(l,l->kind==1?&player:l->actorIndex==2?&coming:l->actorIndex==1?&ally:&owner,sizeof(*l));
}
static int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*r,uint64_t serial){
 return connected&&serial==17&&ActorRefEqual(r,&player.entity);
}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){
 if(ActorRefEqual(r,&owner.entity)){*l=owner;return 1;}
 if(ActorRefEqual(r,&ally.entity)){*l=ally;return 1;}
 if(!ActorRefEqual(r,&player.entity))return 0;
 *l=player;return 1;
}
static int ActorContactCurrent(unsigned hit,const C1ContactOwner*h){
 if(hit==2046||hit==2047)return !h->ref.epoch&&!h->actorSerial;
 if(hit==81)return ActorRefEqual(&h->ref,&ally.entity)&&h->actorSerial==ally.serial;
 return hit==h->ref.slot&&h->ref.epoch==7&&
  (hit==80?(ActorRefEqual(&h->ref,&owner.entity)&&h->actorSerial==owner.serial):
   (hit==0?ActorRefEqual(&h->ref,&player.entity):hit==77&&h->ref.generation==4));
}
static int ActorPerceptionMemberLease(const cod1SentientRecord_t*t,cod1ActorLease_t*l){
 if(t==cod1Sentients+2&&t->activation>=0){*l=coming;return 1;}
 if(t==cod1Sentients+1&&t->activation>=0){*l=ally;return 1;}
 if(t!=cod1Sentients&&t!=cod1Sentients+6)return 0;
 *l=t==cod1Sentients?owner:player;return 1;
}
static int ActorMapPathPlanning(C1MapPathOperation*c){
 return current&&!memcmp(cod1Actors,&c->actor,sizeof(c->actor))&&
        !memcmp(cod1Sentients,&c->sentient,sizeof(c->sentient));
}
static int beside;
static int ActorMapContactHeld(const cod1ActorLease_t*,const cod1ActorRecord_t*);
static int ActorMapStopScan(const cod1ActorLease_t*l,int now,cod1ActorLease_t*peer){
 assert(ActorLeaseValid(l)&&level.time==now);
 if(peer){
  assert((cod1Actors->combat.active||cod1Actors->positionPostinit)&&!peer->serial);
  if(cod1Actors->mapPath.contact.serial){
   if(!ActorMapContactHeld(l,cod1Actors))return 0;
   *peer=cod1Actors->mapPath.contact;
  }
  else if(beside)*peer=ally;
 }
 if(fail==22)cod1Actors[1].mapPath.timeout++;
 if(fail==23)cod1Actors[1].nativeData.entity.cell01a4++;
 if(fail==24)cod1Actors[1].avoidance778.owner.generation++;
 if(fail==25)player.entity.generation++;
 if(fail==26)cod1Actors[1].defaults.allocation.cell025c++;
 if(fail==27)cod1Actors[1].scriptedController.timer28++;
 if(fail==28)cod1Actors[1].turretMount.currentStack[0]++;
 if(fail==29)cod1Sentients[1].defaults.team++;
 if(fail==30)cod1Actors[1].alive=1;
 if(fail==31)cod1Actors[1].scriptedController.currentSource=0;
 if(fail==32)cod1Actors[1].spatial.linked=0;
 if(fail==33){cod1Sentients[0].enemyKnown=1;cod1Sentients[0].enemy=player.entity;}
 if(fail==34)cod1Actors->mapPath.motionReturn.selection++;
 stopped++;return fail!=17;
}
#define ActorMapPathOwner(c) (current)
#define ActorMapRouteGoal(l,a) (goal)
#define ActorMapNewController(a,l,p) ((p)==3)
/* Only this fixture's explicit relink has an installed death controller. */
#define ActorMapDeathSource(a) ((a)->scriptedController.currentSource==42)
#define ActorDeathLifetime(a) 0
#define ActorMapPainStack(a) 0
static int ActorMapContactPeer(const cod1ActorLease_t*l,const cod1ActorLease_t*p){
 return ActorLeaseValid(l)&&ActorLeaseValid(p)&&l->serial!=p->serial&&p->kind==2;
}
static int ActorClockLease(const GscEntityRef*r,cod1ActorLease_t*out){
 if(ActorRefEqual(r,&coming.entity)&&cod1Actors[2].alive){*out=coming;return 1;}
 if(ActorRefEqual(r,&owner.entity)&&cod1Actors[0].alive){*out=owner;return 1;}
 if(!ActorRefEqual(r,&ally.entity)||(!cod1Actors[1].alive&&!ActorMapDeathSource(cod1Actors+1)))return 0;
 *out=ally;return 1;
}
#define ActorBspLinkedOwner(a) ((a)==cod1Actors+1)
static int readFault,reads,relinked;
static char reason[300];
#define G_Printf(fmt,...) do{if(strstr(fmt,"[map detour] refused"))snprintf(reason,sizeof(reason),fmt,__VA_ARGS__);}while(0)
static int G_Cod1ActorPathRead(const GscEntityRef*r,cod1ActorPathView_t*p){
 assert(ActorRefEqual(r,&ally.entity));
 memset(p,0,sizeof(*p));p->lease=ally;p->linked=1;p->contents=relinked?CONTENTS_CORPSE:COD1_SPATIAL_ACTOR_CONTENTS;
 assert(offsetof(cod1ActorLease_t,serial)>sizeof(unsigned));
 ((unsigned char*)&p->lease)[sizeof(unsigned)]=(unsigned char)(91+ ++reads);
 if(reads>1)switch(readFault){
  case 1:p->lease.kind++;break;
  case 2:p->lease.actorIndex++;break;
  case 3:p->lease.sentientIndex++;break;
  case 4:p->lease.serial++;break;
  case 5:p->lease.entity.epoch++;break;
  case 6:p->lease.entity.slot++;break;
  case 7:p->lease.entity.generation++;break;
  case 8:p->linked=0;break;
  case 9:p->contents++;break;
  case 10:p->flags++;break;
 case 11:cod1Actors[1].scriptedController.currentSource=0;break;
 case 12:p->contents=COD1_SPATIAL_ACTOR_CONTENTS;break;
 case 13:g_entities[81].r.currentOrigin[0]++;break;
 }
 return 1;
}
static int ActorMapDetourProbe(void*ctx,const float*a,const float*b,const float*lo,
 const float*hi,int probe,int*hit){
 assert(probe==81&&cod1Sentients[1].activation>=0);
 if(fail==18)cod1Actors[1].contacts.hit.ref.generation++;
 if(fail==19)cod1Actors[1].contacts.hit.actorSerial++;
 if(fail==20)cod1Actors[1].defaults.lifeWords[(0x35c-0x26c)/4]=2046;
 if(fail==21)cod1SentientByEntity[80]=0;
 ++legs;*hit=1;return 1;
}
#define ActorMapSearchContact(a) 0
#define ActorMapResumingContact(l,a) 0
#define ActorMapDisplacedSearch(a) 0
#define ActorMapCombatRoot(a) 0
#define ActorMapCoverTravel(a) ((a)->turretMount.currentStack[0]==1&&(a)->scriptedController.timer28==100)
#define ActorMapTraverseStack(a) (assert(!"active traversal in a base scan"),0)
enum { MAX_GENTITIES=2048 };
static cod1ActorLease_t tailOwner={2,57,{7,78,4},3,3};
static int ActorLeaseRecordsValid(const cod1ActorLease_t*l){
 const cod1ActorLease_t*expected=l->actorIndex==3?&tailOwner:l->actorIndex==2?&coming:l->actorIndex==1?&ally:&owner;
 return l->actorIndex==expected->actorIndex&&l->sentientIndex==expected->sentientIndex&&
    l->serial==expected->serial&&l->kind==expected->kind&&ActorRefEqual(&l->entity,&expected->entity);
}
#define pathWords routeWords
@RETIRE@
#undef pathWords
@GAME@
static int ActorMapDetourTrace(void*ctx,int cap,const float*a,const float*b,const float*lo,
 const float*hi,int pass,uint32_t mask,c1mmp14Trace_t*t){
 assert(cap==1&&lo[0]==-15&&lo[2]==18&&hi[2]==72);
 assert((pass==80&&mask==0x2824015)||(pass==2047&&mask==0x2820011));
 memset(t,0,sizeof(*t));memcpy(t->end,b,12);t->fraction=1;
 if(a[2]!=b[2]){
  assert(a[2]-b[2]==72);t->fraction=.25f;t->normal[2]=1;t->end[2]=a[2]-18;return 1;
 }
 if(!(policy&(1<<legs))){t->fraction=0;memcpy(t->end,a,12);}
 if(!legs++)switch(fail){
  case 1:connected=0;break;
  case 2:player.entity.generation++;break;
  case 3:g_entities[0].r.currentOrigin[1]++;break;
  case 4:g_entities[0].s.pos.trBase[0]++;break;
  case 5:g_entities[0].r.maxs[2]++;break;
  case 6:g_entities[0].r.linked=0;break;
  case 7:g_entities[0].client=&other;break;
  case 8:g_entities[80].r.currentOrigin[2]++;break;
  case 9:cod1Sentients[6].defaults.team=1;break;
  case 10:level.time++;break;
  case 11:current=0;break;
  case 12:player.serial++;break;
  case 13:cod1Sentients[0].rawGoal.position[1]++;break;
  case 14:return 0;
 }
 return 1;
}
static C1MapPathOperation op;
static void setup(int cat,float x){
 cod1ActorRecord_t*a=cod1Actors;
 unsigned char*p=a->defaults.pathWords;
 float d=4,velocity=80;
 memset(a,0,sizeof(*a));memset(g_entities,0,sizeof(g_entities));memset(&op,0,sizeof(op));
 memset(cod1Sentients,0,sizeof(cod1Sentients));
 for(int i=1;i<COD1_SENTIENT_CAPACITY;i++)cod1Sentients[i].activation=-1;
 cod1Sentients[6].activation=0;cod1Sentients[0].defaults.team=cod1Sentients[6].defaults.team=2;
 cod1Sentients[0].defaults.goalradius=64;cod1Sentients[0].rawGoal.position[0]=320;
 player.entity.generation=9;player.serial=17;
 level.time=37500;level.clients=g_entities[0].client=&client;
 g_entities[0].inuse=g_entities[0].r.linked=1;
 g_entities[0].r.currentOrigin[0]=g_entities[0].s.pos.trBase[0]=x;
 a->serial=owner.serial;a->owner=owner.entity;a->goal.assignment=a->alive=a->positionPostinit=1;
 a->goalGraphReceipt=a->pathGraphReceipt=9;
 a->defaults.allocation.cell025c=cat;a->defaults.allocation.interval=96;
 a->defaults.allocation.personalspace=40;a->defaults.allocation.walkdist=112;
 a->defaults.lifeWords[(0x2d0-0x26c)/4]=0x02820011;
 memcpy(a->defaults.lifeWords+(0x298-0x26c)/4,&d,4);
 memcpy(a->defaults.lifeWords+(0x278-0x26c)/4,&velocity,4);
 a->scriptedController.timer28=500;a->scriptedController.initTask=op.firstInit=1;
 op.frame.clock.owner.lease=owner;op.frame.request.binding.bank.program=3;
 connected=goal=current=1;legs=stopped=fail=0;policy=-1;readFault=reads=0;
 for(int i=0;i<2;++i){
  C1PFSetFloat(p,28*i,(float)(320-160*i));C1PFSetFloat(p,28*i+12,1);C1PFSetFloat(p,28*i+20,160);
 }
 C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x388,1);
 C1PFSetShort(p,0x38a,2047);C1PFSetFloat(p,0x38c,320);
 C1PFSetFloat(p,0x398,1);C1PFSetFloat(p,0x3a4,1);C1PFSetFloat(p,0x3ac,140);
 C1PFSetFloat(p,0x3b0,400);C1PFSetFloat(p,0x3b4,20);C1PFSetFloat(p,0x3c4,160);
}
static int choose(void){
 return ActorMapChoosePath(&op,&owner,cod1Actors,level.time,75);
}
static void enter(int action,int newPath){
 cod1ActorRecord_t*a=cod1Actors,*b=a+1;
 unsigned char*p=a->defaults.pathWords;
 setup(7,512);
 cod1Sentients[1].activation=0;cod1Sentients[1].defaults.team=2;
 cod1Sentients[0].rawGoal.position[0]=32;
 *b=(cod1ActorRecord_t){0};b->serial=ally.serial;b->owner=ally.entity;b->alive=1;
 b->sentientIndex=1;b->defaults.allocation.cell025c=b->rawGoalCell078f=1;
 b->defaults.lifeWords[(0x35c-0x26c)/4]=2047;
 g_entities[81].r.linked=g_entities[81].inuse=1;
 g_entities[81].s.pos.trBase[0]=g_entities[81].r.currentOrigin[0]=32;
 assert(choose()&&!legs&&stopped==1&&ActorMapYieldState(a)==1&&a->mapPath.timeout==38000);
 assert(ActorMapTravelStop(a,37750)&&C1PFShort(p,0x38a)==81);
 /* The new cover path can have a fresh tail while the wait is live. */
 a->combat.active=1;a->combat.receipt=9;
 a->turretMount.currentStack[0]=action==100?1:2;
 a->scriptedController.timer28=action;level.time=37750;
 if(newPath)C1PFSetShort(p,0x38a,2047);
 cod1Sentients[0].rawGoal.position[0]=320;
 op.firstInit=0;stopped=0;
}
/* Compare the route, not a dereference of an unpaired +6FE. GAME
 * 53460 can also clear another Actor's pair during the travel scan. */
static void releaseDuringTransition(void){
 cod1ActorRecord_t*a=cod1Actors;
 const int actions[]={100,211,215};
 const int delays[]={-50,0,50,100,500,950};
 int n=0;
 for(int k=0;k<3;k++)for(int source=1;source<=3;source+=2)for(int path=0;path<=1;path++)
 for(int d=0;d<6;d++)for(int phase=0;phase<8;phase++){
  enter(actions[k],path);
  a->mapPath.source=a->scriptedController.currentSource=source;
  a->scriptedController.selectionSerial=17;
  a->scriptedController.lastSelectionFrame=a->mapPath.frame;
  a->defaults.allocation.cell0120=4;
  a->turretMount.currentTop=1;a->turretMount.currentStack[1]=COD1_CRITICAL_STATE;
  level.time=a->mapPath.timeout+delays[d];
  switch(phase){
  case 1: a->mapPath.frame++;break;
  case 2: a->turretMount.currentTop=0;break;
  case 3: a->turretMount.currentStack[1]=7;break;
  case 4: a->mapPath.frame+=2;break;
  case 5: a->scriptedController.currentSource=2;break;
  case 6: a->scriptedController.selectionSerial=0;break;
  case 7: a->mapPath.timeout=0;break;
  }
  int keep=(d==0&&phase!=7)||phase<2;
  cod1ActorRecord_t expected=*a;
  expected.avoidance778=expected.avoidance77c=(Cod1ObservationTarget){0};
  expected.mapPath.singleWait=keep;
  assert(ActorMapYieldState(a)==1);
  ActorMapPublishYield(NULL,a,(C1AF14Link){0},level.time);
  assert(!memcmp(a,&expected,sizeof(expected))&&ActorMapYieldState(a)==0);
  if(phase<=1)assert(ActorMapRetainedStop(a));
  if(!phase&&delays[d]>0&&!path){
   a->turretMount.currentTop=0;
   assert(!ActorMapRetainedStop(a));
  }
  n++;
 }
 printf("PASS %d yield releases at, before and after the selected stop delay, no cursor or timer changes\n",n);
}
static void arriveAfterBend(int besideAtStop){
 cod1ActorRecord_t*a=cod1Actors,*b=a+1,copy;
 unsigned char*p=a->defaults.pathWords;
 enter(215,0);level.time=38000;
 a->defaults.allocation.cell025c=1;b->scriptedController.timer28=215;
 b->turretMount.currentStack[0]=2;
 C1PFSetShort(p,0x384,1);a->defaults.cell0774=37999;
 a->defaults.lifeWords[(0x35c-0x26c)/4]=2047;
 policy=0;beside=besideAtStop;
 assert(choose()&&legs&&stopped==1&&a->mapPath.timeout==38500);
 beside=0;
 assert(!a->pathGraphReceipt&&!C1PFWord(p,0x380)&&!a->defaults.cell0774);
 assert(ActorMapYieldState(a)==1&&C1PFShort(p,0x38a)==81);
 assert(a->mapPath.source==(besideAtStop?3:1)&&a->mapPath.category==7);
 assert(a->mapPath.contact.serial==(besideAtStop?ally.serial:0));
 a->critical.stack[0]=2;a->rawGoalCell078f=1;a->defaults.allocation.cell025c=7;
 a->scriptedController.currentSource=a->mapPath.source;a->scriptedController.selectionSerial=9;
 a->scriptedController.lastSelectionFrame=a->mapPath.frame;a->scriptedController.actorSerial=a->serial;
 level.time+=50;g_entities[81].r.currentOrigin[0]=40;
 assert(ActorMapContactDispatch(&owner,a,level.time)&&!a->mapPath.contact.serial);
 assert(ActorMapStopShape(a)&&!ActorMapRetainedStop(a));
 for(;level.time<38500;level.time+=50){
  copy=*a;
  assert(ActorMapApproachWait(a,level.time)&&!memcmp(a,&copy,sizeof(copy)));
#define BAD_BEND(expr) do{copy=*a;expr;assert(!ActorMapApproachWait(&copy,level.time));}while(0)
  BAD_BEND(copy.avoidance778.serial++);BAD_BEND(copy.avoidance77c.owner.generation++);
  BAD_BEND(copy.scriptedController.timer28=214);BAD_BEND(copy.scriptedController.actorSerial++);
  BAD_BEND(copy.scriptedController.selectionSerial=0);BAD_BEND(copy.scriptedController.lastSelectionFrame++);
  BAD_BEND(copy.critical.stack[0]++);BAD_BEND(copy.critical.command_count++);
  BAD_BEND(copy.turretMount.currentTop++);BAD_BEND(copy.mapPath.frame++);
  BAD_BEND(copy.combat.receipt++);BAD_BEND(copy.goal.assignment++);
  BAD_BEND(copy.mapPath.category=1);BAD_BEND(copy.defaults.allocation.cell025c=1);
  BAD_BEND(copy.mapPath.source=besideAtStop?1:3);
  BAD_BEND(copy.scriptedController.currentSource=besideAtStop?1:3);
  BAD_BEND(copy.scriptedController.currentSource=copy.mapPath.source=2);
  BAD_BEND(copy.mapPath.contact=ally);BAD_BEND(copy.mapPath.singleWait=1);
  BAD_BEND(copy.mapPath.timeout=level.time);BAD_BEND(copy.mapPath.timeout=level.time+501);
  BAD_BEND(copy.defaults.cell0774=38300);BAD_BEND(copy.pathGraphReceipt=9);
  BAD_BEND(C1PFSetShort(copy.defaults.pathWords,0x382,3));
  BAD_BEND(C1PFSetShort(copy.defaults.pathWords,0x38a,2047));
#undef BAD_BEND
 }
 assert(!ActorMapApproachWait(a,level.time));
 puts(besideAtStop?"PASS 215 arrived after a retired bend and released WALK contact":
                   "PASS 215 arrived after a retired bend with STOP and an active direct yield");
}
static void arriveDuringStop(void){
 cod1ActorRecord_t*a=cod1Actors;
 for(int inherited=0;inherited<=1;inherited++)
 for(int gait=1;gait<=3;gait+=2)for(int dt=0;dt<=1000;dt+=50){
  enter(215,0);
  if(inherited){
   a->avoidance778=(Cod1ObservationTarget){ally.serial,ally.entity};
   a->avoidance77c=(Cod1ObservationTarget){player.serial,player.entity};
   assert(ActorMapYieldState(a)==2);
  }
  a->mapPath.source=a->scriptedController.currentSource=gait;
  a->scriptedController.selectionSerial=17;
  a->scriptedController.lastSelectionFrame=a->mapPath.frame;
  op.frame.request.generation=a->mapPath.frame+1;
  a->rawGoalCell078f=1;a->defaults.allocation.cell0120=4;
  a->turretMount.currentTop=a->critical.top=1;
  a->critical.stack[0]=2;
  a->turretMount.currentStack[1]=a->critical.stack[1]=COD1_CRITICAL_STATE;
  assert(Cod1ActorCriticalEnd(&a->critical,0)==COD1_CRITICAL_LEFT);
  level.time=a->mapPath.timeout+dt;
  assert(ActorMapRetainedStop(a)&&!ActorMapApproachWait(a,level.time));
  assert(!ActorMapApproachPop(&op,a,level.time,1));
#define BAD_POP(x) do{++(x);assert(!ActorMapApproachPop(&op,a,level.time,0));--(x);}while(0)
  BAD_POP(a->critical.commands[0].operation);BAD_POP(a->critical.commands[0].state);
  BAD_POP(a->critical.command_count);BAD_POP(a->turretMount.currentStack[1]);
  BAD_POP(a->avoidance778.serial);BAD_POP(a->avoidance77c.serial);BAD_POP(a->mapPath.singleWait);
  BAD_POP(a->mapPath.frame);BAD_POP(op.frame.request.generation);
  BAD_POP(a->defaults.allocation.cell025c);BAD_POP(a->defaults.allocation.cell0120);
  BAD_POP(a->scriptedController.timer28);BAD_POP(a->mapPath.category);
  BAD_POP(a->rawGoalCell078f);BAD_POP(a->combat.receipt);
  BAD_POP(a->mapPath.source);BAD_POP(a->scriptedController.currentSource);
  if(gait==3){BAD_POP(a->mapPath.contact.serial);}
#undef BAD_POP
  C1PFSetShort(a->defaults.pathWords,0x38a,79);
  assert(!ActorMapApproachPop(&op,a,level.time,0));
  C1PFSetShort(a->defaults.pathWords,0x38a,81);
  assert(!op.approachPop.selection);
  cod1ActorRecord_t saved=*a;
  assert(ActorMapApproachPop(&op,a,level.time,0)&&!memcmp(a,&saved,sizeof(saved)));
  assert(!ActorMapApproachPop(&op,a,level.time,0)&&!ActorMapApproachPop(&op,a,level.time,1));
  a->turretMount.currentTop=a->critical.command_count=0;saved=*a;
  assert(!!ActorMapRetainedStop(a)==(dt==0)&&!ActorMapApproachWait(a,level.time));
  assert(ActorMapApproachPop(&op,a,level.time,1)&&!memcmp(a,&saved,sizeof(saved)));
#define BAD_RESUME(x) do{++(x);assert(!ActorMapApproachPop(&op,a,level.time,1));--(x);}while(0)
  BAD_RESUME(a->avoidance778.serial);BAD_RESUME(a->avoidance77c.serial);
  BAD_RESUME(a->critical.command_count);BAD_RESUME(a->turretMount.currentTop);
  BAD_RESUME(a->scriptedController.selectionSerial);BAD_RESUME(a->rawGoalCell078f);
  BAD_RESUME(a->pathGraphReceipt);BAD_RESUME(a->mapPath.goal);BAD_RESUME(a->mapPath.frame);
  BAD_RESUME(op.approachPop.selection);BAD_RESUME(op.approachPop.graph);
  BAD_RESUME(op.approachPop.until);BAD_RESUME(op.approachPop.counts);BAD_RESUME(op.approachPop.goal);
  BAD_RESUME(op.approachPop.peer.serial);BAD_RESUME(op.approachPop.peer.owner.generation);
  BAD_RESUME(op.approachPop.driver.serial);BAD_RESUME(op.approachPop.driver.owner.generation);
  BAD_RESUME(op.approachPop.source);BAD_RESUME(a->scriptedController.currentSource);
  if(gait==3){BAD_RESUME(a->mapPath.contact.serial);}
  a->mapPath.source=a->scriptedController.currentSource=4-gait;
  assert(!ActorMapApproachPop(&op,a,level.time,1));
  a->mapPath.source=a->scriptedController.currentSource=gait;
#undef BAD_RESUME
  C1PFSetShort(a->defaults.pathWords,0x38a,2047);
  assert(!ActorMapApproachPop(&op,a,level.time,1));
 }
 puts("PASS arrival during STOP or retained WALK, expired direct or inherited yield, actual POP and same-visit peer checks");
}
static void waitDuringSearch(void){
 const int categories[]={1,2,3,4,7},waits[]={1,50,100,150,200,250,300,350,400,450,499,500};
 const int tails[]={0,81,880,2047},cursors[]={0,1,-1};
 cod1ActorRecord_t*a=cod1Actors,*b=a+1;
 unsigned char*p=a->defaults.pathWords;
 FILE*rows=NULL;assert(!fopen_s(&rows,"wait-search.bin","wb")&&rows);
 for(int k=0;k<5;k++)for(int pair=0;pair<=1;pair++)for(int j=0;j<12;j++)
 for(int n=0;n<4;n++)for(int c=0;c<3;c++){
  if(pair&&n!=1&&n!=3)continue;
  enter(211,0);
  level.time=208600-waits[j];a->mapPath.timeout=208600;
  a->defaults.allocation.cell025c=categories[k];a->defaults.cell0774=level.time-150;
  if(!pair){
   a->avoidance778=a->avoidance77c=(Cod1ObservationTarget){0};
   a->mapPath.singleWait=1;
  }
  C1PFSetShort(p,0x38a,tails[n]);C1PFSetShort(p,0x384,cursors[c]);
  assert(choose()&&stopped==1&&a->mapPath.category==7&&C1PFShort(p,0x380)==3);
  assert(ActorMapRetainedStop(a));
  int data[]={a->mapPath.source,a->mapPath.timeout,a->defaults.cell0774,
    ActorMapYieldState(a),C1PFShort(p,0x384),C1PFShort(p,0x38a),legs};
  assert(fwrite(data,sizeof(data),1,rows)==1);
 }
 assert(!fclose(rows));
 assert(!fopen_s(&rows,"wait-peer.bin","wb")&&rows);
 for(int k=0;k<5;k++)for(int t=208150;t<=208550;t+=50)for(int range=0;range<2;range++){
  enter(211,0);level.time=t;a->mapPath.timeout=t;a->defaults.cell0774=t-150;
  a->defaults.allocation.cell025c=1;C1PFSetFloat(p,0x3ac,32);
  a->avoidance778=a->avoidance77c=(Cod1ObservationTarget){0};
  b->defaults.allocation.cell025c=categories[k];b->mapPath.timeout=t+350;
  b->rawGoalCell078f=range;b->nativeData.entity.cell01a4=t;
  b->avoidance778=(Cod1ObservationTarget){ally.serial,ally.entity};
  b->avoidance77c=(Cod1ObservationTarget){owner.serial,owner.entity};
  C1PFSetShort(b->defaults.pathWords,0x38a,80);
  policy=0;
  assert(choose());
  int data[]={!!b->avoidance778.serial,!!b->avoidance77c.serial,b->mapPath.timeout,
    C1PFShort(b->defaults.pathWords,0x38a)==80};
  assert(b->mapPath.singleWait==!data[0]&&fwrite(data,sizeof(data),1,rows)==1);
 }
 assert(!fclose(rows));
}
/* The route tail is a third actor. Its removal clears +6FE without
 * retiring the driver's or the other blocker's allocation. */
static void retiredTail(void){
 cod1ActorRecord_t*a=cod1Actors,*b=a+1,*c=a+2,*old=a+3,before,bad;
 unsigned char*p=a->defaults.pathWords;
 enter(500,0);
 a->combat.active=0;a->combat.receipt=0;a->critical.stack[0]=a->turretMount.currentStack[0]=4;
 a->defaults.allocation.cell0120=2;a->defaults.allocation.cell025c=7;
 a->scriptedController.actorSerial=a->serial;a->scriptedController.currentSource=a->mapPath.source=1;
 a->scriptedController.selectionSerial=9;a->scriptedController.lastSelectionFrame=a->mapPath.frame;
 a->avoidance778=(Cod1ObservationTarget){ally.serial,ally.entity};
 a->avoidance77c=(Cod1ObservationTarget){coming.serial,coming.entity};
 cod1Sentients[2].activation=0;cod1Sentients[2].defaults.team=2;
 *c=(cod1ActorRecord_t){0};c->serial=coming.serial;c->owner=coming.entity;c->alive=1;
 c->sentientIndex=2;c->defaults.allocation.cell025c=1;
 c->defaults.lifeWords[(0x35c-0x26c)/4]=2047;
 g_entities[79].r.linked=g_entities[79].inuse=1;
 g_entities[79].r.currentOrigin[0]=g_entities[79].s.pos.trBase[0]=480;
 *old=(cod1ActorRecord_t){0};old->serial=tailOwner.serial;old->owner=tailOwner.entity;old->sentientIndex=3;
 C1PFSetShort(p,0x38a,tailOwner.entity.slot);
 assert(ActorMapYieldState(a)==2&&ActorMapTravelStop(a,37600));
 before=*a;
 old->owner.generation++;ActorReleaseRoutePeers(3);assert(!memcmp(a,&before,sizeof(before)));
 old->owner=tailOwner.entity;ActorReleaseRoutePeers(3);
 C1PFSetShort(before.defaults.pathWords,0x38a,2047);
 assert(!memcmp(a,&before,sizeof(before))&&ActorMapYieldState(a)==2);
 for(int i=37500;i<38000;++i)assert(ActorMapTravelStop(a,i));
 assert(!ActorMapTravelStop(a,37499)&&!ActorMapTravelStop(a,38000));
#define BAD_TAIL(change) do{bad=*a;change;assert(!ActorMapTravelStop(&bad,37600));}while(0)
 BAD_TAIL(++bad.avoidance778.owner.generation);BAD_TAIL(++bad.avoidance77c.serial);
 BAD_TAIL(bad.avoidance778=((Cod1ObservationTarget){owner.serial,owner.entity}));
 BAD_TAIL(C1PFSetShort(bad.defaults.pathWords,0x38a,2046));BAD_TAIL(bad.mapPath.singleWait=1);
 BAD_TAIL(++bad.scriptedController.lastSelectionFrame);BAD_TAIL(bad.scriptedController.selectionSerial=0);
 BAD_TAIL(++bad.scriptedController.actorSerial);BAD_TAIL(++bad.scriptedController.currentSource);
 BAD_TAIL(bad.scriptedController.timer28=215);BAD_TAIL(bad.mapPath.contact=ally);
 BAD_TAIL(bad.turretMount.currentTop=1);BAD_TAIL(bad.critical.command_count=1);
 BAD_TAIL(++bad.mapPath.goal);BAD_TAIL(++bad.pathGraphReceipt);BAD_TAIL(bad.combat.active=1);
 BAD_TAIL(bad.defaults.allocation.cell025c=1);BAD_TAIL(bad.defaults.allocation.cell0120=4);
 /* 593BE holds the selected STOP across the same removal. Check the
  * old frame and the staged one, then the actual POP back to 4. */
 a->turretMount.currentTop=a->critical.top=1;
 a->turretMount.currentStack[1]=a->critical.stack[1]=COD1_CRITICAL_STATE;
 for(int staged=0;staged<2;++staged){
  a->mapPath.frame=before.mapPath.frame+staged;
  for(int t=37500;t<=38050;++t)assert(ActorMapTravelStop(a,t));
  assert(!ActorMapTravelStop(a,37499));
  BAD_TAIL(++bad.avoidance778.serial);BAD_TAIL(++bad.avoidance77c.owner.generation);
  BAD_TAIL(bad.turretMount.currentStack[1]=7);BAD_TAIL(bad.critical.stack[1]=7);
  BAD_TAIL(bad.turretMount.currentStack[0]=2);BAD_TAIL(bad.critical.stack[0]=2);
  BAD_TAIL(bad.critical.top=0);BAD_TAIL(++bad.critical.command_count);
  BAD_TAIL(bad.scriptedController.lastSelectionFrame=bad.mapPath.frame-2);
  BAD_TAIL(bad.scriptedController.lastSelectionFrame=bad.mapPath.frame+1);
  BAD_TAIL(++bad.scriptedController.actorSerial);BAD_TAIL(bad.scriptedController.selectionSerial=0);
  BAD_TAIL(bad.scriptedController.currentSource=3);BAD_TAIL(bad.scriptedController.timer28=215);
  BAD_TAIL(bad.mapPath.contact=ally);BAD_TAIL(bad.mapPath.singleWait=1);
  BAD_TAIL(++bad.goal.assignment);BAD_TAIL(++bad.pathGraphReceipt);
  BAD_TAIL(bad.defaults.allocation.cell0120=4);BAD_TAIL(bad.mapPath.timeout=0);
 }
 a->mapPath.frame=before.mapPath.frame;a->critical.top=0;
 a->critical.command_count=1;a->critical.commands[0].operation=3;
 assert(ActorMapTravelStop(a,37600)&&ActorMapTravelStop(a,38050));
 BAD_TAIL(bad.critical.commands[0].operation=2);BAD_TAIL(bad.critical.commands[0].state=8);
 BAD_TAIL(++bad.critical.command_count);BAD_TAIL(++bad.mapPath.frame);
 a->turretMount=before.turretMount;a->critical=before.critical;
 assert(!ActorMapTravelStop(a,38050));
#undef BAD_TAIL
 /* Driver has already completed its own detour. The next 53460
  * removes the stale pair without renewing the follower's deadline. */
 assert(!b->avoidance778.serial&&!memcmp(a,&before,sizeof(before)));
 level.time=37600;
 assert(choose()&&!ActorMapYieldState(a)&&a->mapPath.singleWait==1&&a->mapPath.timeout==38000);
 assert(C1PFShort(p,0x38a)==2047&&ActorMapTravelStop(a,level.time));
 memset(c,0,sizeof(*c));memset(old,0,sizeof(*old));
 puts("PASS inherited wait after route-tail retirement, 500 retained ticks, 18 stale selections and pair normalization");
 puts("PASS selected STOP during state 8 and POP after tail release, 1102 retained ticks and 44 stale owners");
}
/* The inherited driver waits for the player, while a different
 * Actor crosses the follower. Only the follower acquires +770. */
static void crossing(void){
 cod1ActorRecord_t*a=cod1Actors,*b=a+1,*c=a+2;
 unsigned char*p=a->defaults.pathWords;
 const float speed=-3.1f;
 for(int k=0;k<=9;k++){
  enter(215,0);level.time=38000;
  b->defaults.allocation.cell025c=7;b->mapPath.timeout=38000;
  b->nativeData.entity.cell01a4=38000;
  a->avoidance778=b->avoidance778=(Cod1ObservationTarget){ally.serial,ally.entity};
  a->avoidance77c=b->avoidance77c=(Cod1ObservationTarget){player.serial,player.entity};
  g_entities[81].s.pos.trBase[0]=g_entities[81].r.currentOrigin[0]=-400;
  cod1Sentients[2].activation=0;cod1Sentients[2].defaults.team=2;
  *c=(cod1ActorRecord_t){0};c->serial=coming.serial;c->owner=coming.entity;c->alive=1;
  c->sentientIndex=2;c->defaults.allocation.cell025c=1;
  c->defaults.lifeWords[(0x35c-0x26c)/4]=2047;
  memcpy(c->defaults.lifeWords+(0x298-0x26c)/4,&speed,4);
  g_entities[79].r.linked=g_entities[79].inuse=1;
  g_entities[79].s.pos.trBase[0]=g_entities[79].r.currentOrigin[0]=45;
  a->defaults.cell0774=37850;
  cod1ActorRecord_t before=*a,driver=*b,opposite=*c;
  if(k){
   fail=k==9?17:21+k;
   assert(!choose()&&!legs&&stopped==1&&!memcmp(&before,a,sizeof(before)));continue;
  }
  assert(choose()&&!legs&&stopped==1&&ActorMapYieldState(a)==2);
  assert(a->mapPath.timeout==38500&&!a->mapPath.singleWait&&ActorMapRetainedStop(a));
  {
   cod1ActorRecord_t arrived=*a,copy;
   arrived.rawGoalCell078f=1;arrived.defaults.allocation.cell0120=4;
   for(int dt=0;dt<500;dt+=50){
    level.time=38000+dt;
    copy=arrived;
    assert(ActorMapApproachWait(&arrived,level.time)&&!memcmp(&copy,&arrived,sizeof(copy)));
    copy=arrived;copy.avoidance778.serial++;assert(!ActorMapApproachWait(&copy,level.time));
    copy=arrived;copy.avoidance77c.serial++;assert(!ActorMapApproachWait(&copy,level.time));
    copy=arrived;copy.scriptedController.timer28=214;assert(!ActorMapApproachWait(&copy,level.time));
    copy=arrived;copy.mapPath.singleWait=1;assert(!ActorMapApproachWait(&copy,level.time));
    copy=arrived;copy.mapPath.timeout=level.time;assert(!ActorMapApproachWait(&copy,level.time));
    copy=arrived;copy.mapPath.timeout=level.time+501;assert(!ActorMapApproachWait(&copy,level.time));
    copy=arrived;copy.mapPath.goal++;assert(!ActorMapApproachWait(&copy,level.time));
    copy=arrived;copy.pathGraphReceipt=0;assert(!ActorMapApproachWait(&copy,level.time));
    copy=arrived;copy.mapPath.category=1;assert(!ActorMapApproachWait(&copy,level.time));
    copy=arrived;copy.defaults.allocation.cell0120=3;assert(!ActorMapApproachWait(&copy,level.time));
   }
   /* Arrival can post during the final 50 ms of an inherited STOP.
    * Its next decision sees the exact deadline, not another live wait. */
   level.time=arrived.mapPath.timeout;
   arrived.critical.stack[0]=2;
   arrived.defaults.cell0774=0;
   arrived.defaults.allocation.cell025c=7;
   arrived.scriptedController.actorSerial=arrived.serial;
   arrived.scriptedController.currentSource=arrived.mapPath.source=1;
   arrived.scriptedController.selectionSerial=27;
   arrived.scriptedController.lastSelectionFrame=arrived.mapPath.frame;
   C1PFSetShort(arrived.defaults.pathWords,0x38a,79);
   copy=arrived;
   assert(ActorMapRetainedStop(&arrived)&&ActorMapApproachWait(&arrived,level.time));
   assert(!memcmp(&arrived,&copy,sizeof(copy)));
#define NO_INHERITED_END(change) do{copy=arrived;change;assert(!ActorMapApproachWait(&copy,level.time));}while(0)
   NO_INHERITED_END(--copy.mapPath.timeout);NO_INHERITED_END(copy.mapPath.timeout=0);
   NO_INHERITED_END(++copy.avoidance778.serial);NO_INHERITED_END(++copy.avoidance77c.serial);
   NO_INHERITED_END(++copy.scriptedController.actorSerial);NO_INHERITED_END(copy.scriptedController.selectionSerial=0);
   NO_INHERITED_END(++copy.scriptedController.lastSelectionFrame);NO_INHERITED_END(copy.scriptedController.currentSource=3);
   NO_INHERITED_END(copy.critical.command_count=1);NO_INHERITED_END(copy.turretMount.currentTop=1);
   NO_INHERITED_END(copy.mapPath.singleWait=1);NO_INHERITED_END(copy.mapPath.contact=ally);
   NO_INHERITED_END(copy.mapPath.goal++);NO_INHERITED_END(copy.pathGraphReceipt=0);
   NO_INHERITED_END(copy.pathPlanning=1);NO_INHERITED_END(copy.combat.receipt++);
   NO_INHERITED_END(copy.defaults.allocation.cell025c=1);NO_INHERITED_END(copy.rawGoalCell078f=2);
   NO_INHERITED_END(copy.scriptedController.timer28=214);NO_INHERITED_END(copy.mapPath.category=1);
   NO_INHERITED_END(C1PFSetShort(copy.defaults.pathWords,0x380,0));
#undef NO_INHERITED_END
   level.time=38000;
  }
  assert(!memcmp(&driver,b,sizeof(driver))&&!memcmp(&opposite,c,sizeof(opposite)));
  assert(a->mapPath.category==7&&a->defaults.cell0774==37850&&C1PFShort(p,0x38a)==81);
  g_entities[79].s.pos.trBase[0]=g_entities[79].r.currentOrigin[0]=512;
  level.time+=50;
  assert(choose()&&a->mapPath.singleWait&&!ActorMapYieldState(a)&&ActorMapRetainedStop(a));
  assert(a->mapPath.timeout==38500&&!legs&&C1PFShort(p,0x38a)==81);
  level.time=38500;
  assert(choose()&&!a->mapPath.singleWait&&C1PFShort(p,0x38a)==2047);
  level.time+=50;
  assert(choose()&&a->mapPath.category==1&&C1PFShort(p,0x380)==3&&!legs);
 }
 puts("PASS opposing Actor, inherited driver, blocker, expiry and travel with 9 rejected writes");
}
static void relay(void){
 cod1ActorRecord_t*a=cod1Actors,*b=a+1;
 unsigned char*p=a->defaults.pathWords;
 for(int k=0;k<12;k++){
  enter(100,0);
  level.time=38000;
  a->defaults.allocation.cell025c=1;
  C1PFSetFloat(p,0x3ac,28.53f);C1PFSetFloat(p,0x3b0,52);
  b->defaults.allocation.cell025c=k==10||k==11?3:7;
  b->mapPath.timeout=38200;b->nativeData.entity.cell01a4=38050;
  b->avoidance778=(Cod1ObservationTarget){ally.serial,ally.entity};
  b->avoidance77c=(Cod1ObservationTarget){player.serial,player.entity};
  if(k>=10)cod1Sentients[0].rawGoal.position[0]=32;
  g_entities[81].s.pos.trBase[0]=g_entities[81].r.currentOrigin[0]=k>=10?32:49.3f;
  if(k>=1&&k<=8)fail=21+k;
  if(k==9||k==10)fail=17;
  if(fail){
   cod1ActorRecord_t before=*a;
   assert(!choose()&&!legs&&stopped==1&&!memcmp(&before,a,sizeof(before)));
   assert(b->avoidance778.serial==ally.serial&&b->avoidance77c.serial==player.serial);
   continue;
  }
  assert(choose()&&!legs&&stopped==1&&a->mapPath.timeout==38500);
  assert(C1PFShort(p,0x38a)==81&&!a->defaults.cell0774);
  if(k==11){
   assert(ActorMapYieldState(a)==1&&a->avoidance77c.serial==ally.serial);
   assert(!b->avoidance778.serial&&!b->avoidance77c.serial&&b->mapPath.singleWait&&b->mapPath.timeout==38200);
   continue;
  }
  assert(ActorMapYieldState(a)==2&&a->avoidance778.serial==ally.serial&&a->avoidance77c.serial==player.serial);
  a->defaults.allocation.cell025c=7;
  level.time=38249;
  assert(choose()&&ActorMapYieldState(a)==2&&!a->mapPath.singleWait);
  assert(a->mapPath.timeout==38500&&C1PFShort(p,0x38a)==81);
  level.time=38250;
  assert(choose()&&!ActorMapYieldState(a)&&a->mapPath.singleWait&&a->mapPath.timeout==38500);
  assert(b->avoidance778.serial==ally.serial&&b->avoidance77c.serial==player.serial);
 }
 puts("PASS inherited client wait, 50 ms expiry, staged peer cleanup, ten refused publications");
}
static void blockedBend(void){
 cod1ActorRecord_t*a=cod1Actors,*b=a+1;
 unsigned char*p=a->defaults.pathWords;
 for(int k=0;k<12;k++){
  int client=k%3==0,reverse=k%3==2;
  if(client){
   setup(1,32);policy=0;
   a->combat.active=1;a->combat.receipt=9;
   a->turretMount.currentStack[0]=1;a->scriptedController.timer28=100;
  }else{
   enter(100,0);
   a->defaults.allocation.cell025c=1;
   if(reverse){
    b->avoidance778=(Cod1ObservationTarget){ally.serial,ally.entity};
    b->avoidance77c=(Cod1ObservationTarget){owner.serial,owner.entity};
   }
  }
  level.time=38000;
  C1PFSetShort(p,0x384,k<6?1:0);
  C1PFSetShort(p,0x38a,client?0:81);
  C1PFSetFloat(p,0x3b0,k<6?400.f:.001f);
  a->defaults.cell0774=37999;
  a->defaults.lifeWords[(0x35c-0x26c)/4]=2047;
  if((k/3)&1){
   cod1ActorRecord_t before=*a;
   fail=17;
   assert(!choose()&&legs&&stopped==1&&!memcmp(&before,a,sizeof(before)));
   continue;
  }
  assert(choose()&&legs&&stopped==1&&a->mapPath.timeout==38500);
  assert(!a->pathGraphReceipt&&!C1PFWord(p,0x380)&&!a->defaults.cell0774);
  assert(C1PFShort(p,0x38a)==(client?0:81));
  assert(ActorMapYieldState(a)==!reverse&&a->mapPath.singleWait==reverse);
  assert(a->mapPath.category==7&&a->mapPath.source==1&&a->defaults.allocation.cell0120==4);
  assert(ActorMapRouteQuery(&owner,a,38499)==C1_ROUTE_WAIT);
  assert(ActorMapRouteQuery(&owner,a,38500)==C1_ROUTE_QUERY);
  assert(ActorMapCoverWait(a,38050,NULL,NULL));
  if(!reverse){
   cod1ActorRecord_t copy;
   copy=*a;copy.pathGraphReceipt=9;assert(!ActorMapCoverWait(&copy,38050,NULL,NULL));
   copy=*a;copy.defaults.cell0774=38100;assert(!ActorMapCoverWait(&copy,38050,NULL,NULL));
   copy=*a;C1PFSetShort(copy.defaults.pathWords,0x382,3);assert(!ActorMapCoverWait(&copy,38050,NULL,NULL));
   copy=*a;copy.avoidance77c.serial++;assert(!ActorMapCoverWait(&copy,38050,NULL,NULL));
   copy=*a;copy.mapPath.singleWait=1;assert(!ActorMapCoverWait(&copy,38050,NULL,NULL));
   /* Reproduce a live yield whose timer expired before the one-point
    * approach to the current cover claim. Validation must be read only. */
   const C1AC14Node node={{1501,254,146.125f}};
   float at[]={1501.76f,254.74f,146.125f};
   copy=*a;copy.combat.active=1;copy.combat.receipt=copy.pathGraphReceipt=copy.goalGraphReceipt;
   copy.turretMount.currentStack[0]=1;copy.scriptedController.timer28=101;
   copy.defaults.allocation.cell0120=1;
   unsigned char*route=copy.defaults.pathWords;
   memset(route,0,C1PF_BYTES);
   memcpy(route,node.position,12);memcpy(route+0x38c,node.position,12);
   C1PFSetShort(route,0x380,1);C1PFSetShort(route,0x382,1);
   const cod1ActorRecord_t saved=copy;
   assert(ActorMapCoverWait(&copy,39600,at,&node)&&!memcmp(&copy,&saved,sizeof(copy)));
   assert(!ActorMapCoverWait(&copy,38499,at,&node));
   assert(!ActorMapCoverWait(&copy,39600,(float[3]){1504,254,146.125f},&node));
#define BAD_ARRIVAL(expr) do{copy=saved;expr;assert(!ActorMapCoverWait(&copy,39600,at,&node));}while(0)
   BAD_ARRIVAL(copy.avoidance77c.serial++);
   BAD_ARRIVAL(copy.mapPath.singleWait=1);
   BAD_ARRIVAL(copy.scriptedController.timer28=202);
   BAD_ARRIVAL(copy.turretMount.currentStack[0]=2);
   BAD_ARRIVAL(copy.defaults.cell0774=39700);
   BAD_ARRIVAL(copy.pathGraphReceipt++);
   BAD_ARRIVAL(copy.combat.receipt++);
   BAD_ARRIVAL(C1PFSetFloat(route,0x390,255));
   BAD_ARRIVAL(C1PFSetFloat(route,0,1500));
   BAD_ARRIVAL(C1PFSetShort(route,0x382,2));
   BAD_ARRIVAL(C1PFSetShort(route,0x386,1));
#undef BAD_ARRIVAL
  }
 }
 puts("PASS blocked player, Actor and reverse waits, six staged retirements, six refused and twenty stale cover reads");
}
static void combat(void){
 const int actions[]={100,211,214,215};
 cod1ActorRecord_t*a=cod1Actors;
 unsigned char*p=a->defaults.pathWords;
 for(int moving=0;moving<2;moving++)for(int human=0;human<2;human++)
 for(int age=0;age<64;age++){
  setup(7,512);level.time=205000;
  a->mapPath.goal=1;a->mapPath.frame=74;a->mapPath.source=3;
  a->mapPath.category=7;a->mapPath.timeout=level.time-age;
  a->mapPath.contact=human?player:ally;
  a->turretMount.currentStack[0]=2;
  a->combat.active=1;a->combat.receipt=9;
  a->scriptedController.timer28=214;a->scriptedController.timer2c=level.time+50;
  a->scriptedController.timer34=level.time+550;
  if(!moving)a->defaults.lifeWords[(0x278-0x26c)/4]=0;
  cod1ActorRecord_t saved=*a;
  assert(choose()&&!legs&&stopped==1);
  assert(!memcmp(p,saved.defaults.pathWords,C1PF_BYTES)&&a->pathGraphReceipt==9);
  assert(!memcmp(&a->mapPath.contact,&saved.mapPath.contact,sizeof(a->mapPath.contact)));
  assert(a->mapPath.frame==75&&a->mapPath.source==(moving?3:1)&&a->mapPath.category==7);
  assert(a->mapPath.timeout==level.time+50);
  a->scriptedController.timer28=215;
  a->scriptedController.currentSource=a->mapPath.source;
  a->scriptedController.lastSelectionFrame=a->mapPath.frame;
  a->scriptedController.selectionSerial=16;
  a->turretMount.currentTop=1;a->turretMount.currentStack[1]=COD1_CRITICAL_STATE;
  /* Retain a Sentient plane across the walk/stop blend. The physical
     plane is independent of the contact that expires during state 8. */
  int plane=(age&2)?2047:(human?0:81),far=age&1;
  C1PFSetShort(p,0x38a,plane);
  g_entities[human?0:81].r.currentOrigin[0]=far?-48.f:-32.f;
  int deadline=a->mapPath.timeout;
  level.time+=150;
  assert(ActorMapContactHeld(&owner,a)&&ActorMapCombatStopped(a));
  assert(ActorMapContactDispatch(&owner,a,level.time)&&!a->mapPath.contact.serial);
  assert(a->scriptedController.requestedCategory260==!far);
  assert(ActorMapCombatStopped(a));
  assert(!ActorMapYieldState(a)&&a->mapPath.singleWait==1&&a->mapPath.timeout==deadline);
  ++a->mapPath.frame;
  assert(ActorMapCombatStopped(a)&&C1PFShort(p,0x38a)==plane);
  if(plane!=2047){
   cod1ActorRecord_t bad=*a;
   ++bad.mapPath.frame;assert(!ActorMapCombatStopped(&bad));
   bad=*a;bad.turretMount.currentTop=0;assert(!ActorMapCombatStopped(&bad));
   bad=*a;bad.mapPath.singleWait=0;assert(!ActorMapCombatStopped(&bad));
   bad=*a;bad.scriptedController.currentSource=2;assert(!ActorMapCombatStopped(&bad));
   bad=*a;bad.goal.assignment++;assert(!ActorMapCombatStopped(&bad));
   bad=*a;C1PFSetShort(bad.defaults.pathWords,0x38a,2046);assert(!ActorMapCombatStopped(&bad));
  }
  level.time-=150;
  *a=saved;a->scriptedController.timer2c--;saved=*a;
  assert(!choose()&&!memcmp(&saved,a,sizeof(saved)));
 }
 puts("PASS 256 real 214 to 215 contact holds, state 8 resume/release after deadline, 256 rejected clocks");
 for(int k=0;k<4;k++)for(int fresh=0;fresh<2;fresh++){
  int action=actions[k];
  for(int j=0;j<12;j++){
   enter(action,fresh);
   switch(j){
    case 0:a->avoidance778.serial++;break;
    case 1:a->avoidance77c.owner.generation++;break;
    case 2:a->avoidance77c.serial++;break;
    case 3:cod1Actors[1].alive=0;break;
    case 4:a->mapPath.singleWait=1;break;
    case 5:a->mapPath.timeout=38251;break;
    case 6:a->turretMount.currentStack[0]=4;break;
    case 7:a->combat.receipt++;break;
    case 8:a->scriptedController.timer28=200;break;
    case 9:C1PFSetShort(p,0x38a,55);break;
    case 10:a->mapPath.timeout=0;break;
    case 11:fail=17;break;
   }
   cod1ActorRecord_t before=*a;
   assert(!choose()&&!memcmp(&before,a,sizeof(before)));
  }
  enter(action,fresh);
  if(action==214){
   assert(choose()&&legs&&stopped==1&&!ActorMapYieldState(a));
   assert(a->defaults.cell0774==38750&&!a->mapPath.timeout);
   continue;
  }
  for(int j=0;j<500;j++){
   level.time=37500+j;
   assert(choose()&&!legs&&stopped==j+1&&ActorMapYieldState(a)==1);
   assert(a->mapPath.category==7&&a->mapPath.source==1&&a->defaults.allocation.cell0120==4);
   assert(a->mapPath.timeout==38000&&a->pathGraphReceipt==9&&C1PFShort(p,0x380)==3);
   assert(C1PFShort(p,0x38a)==(fresh?2047:81));
  }
  level.time=38000;
  assert(choose()&&legs&&stopped==501&&C1PFShort(p,0x38a)==81);
  if(action==215){
   assert(!ActorMapYieldState(a)&&a->mapPath.timeout==38000&&a->defaults.cell0774==39000);
   level.time=38050;assert(choose()&&a->mapPath.category==1);
  }else{
   assert(ActorMapYieldState(a)==1&&a->mapPath.timeout==38500);
   level.time=38500;
   g_entities[81].s.pos.trBase[0]=g_entities[81].r.currentOrigin[0]=512;
   assert(choose()&&!ActorMapYieldState(a)&&C1PFShort(p,0x38a)==2047&&a->mapPath.category==7);
   level.time+=50;assert(choose()&&a->mapPath.category==1);
  }
 }
 puts("PASS 3000 retained combat waits, 96 rejected changes, cover, sidestep and goal retries");
}
static void routePlanes(void){
 const int hits[]={2047,2046,77,0,81,80};
 int total=0;
 for(unsigned n=0;n<6;n++)for(int count=0;count<=32;count++)
 for(int deadline=-1;deadline<=501;deadline++){
  cod1ActorRecord_t*a=cod1Actors,prior;
  unsigned hit=hits[n];
  int allowed=deadline<=500&&hit!=80;
  int query=count||(deadline<=0&&hit!=81&&hit);
  setup(1,80);
  cod1SentientByEntity[0]=7;cod1SentientByEntity[80]=1;cod1SentientByEntity[81]=2;
  a->mapPath.timeout=level.time+deadline;
  a->defaults.lifeWords[(0x35c-0x26c)/4]=hit;
  C1PFSetShort(a->defaults.pathWords,0x380,count);
  C1PFSetShort(a->defaults.pathWords,0x382,count);
  if(!count)a->pathGraphReceipt=0;
  if(hit==0)a->contacts.hit.ref=player.entity;
  if(hit==77)a->contacts.hit.ref=(GscEntityRef){7,77,4};
  if(hit==80){a->contacts.hit.ref=owner.entity;a->contacts.hit.actorSerial=owner.serial;}
  if(hit==81){a->contacts.hit.ref=ally.entity;a->contacts.hit.actorSerial=ally.serial;}
  prior=*a;
#define QUERY ActorMapRouteQuery(&owner,a,level.time)
  assert(QUERY==(allowed?query:C1_ROUTE_INVALID)&&!memcmp(&prior,a,sizeof(prior)));total++;
  if(!allowed||deadline)continue;
  a->contacts.hit.ref.epoch++;assert(QUERY==C1_ROUTE_INVALID);*a=prior;
  a->contacts.hit.actorSerial++;assert(QUERY==C1_ROUTE_INVALID);*a=prior;
  a->pathGraphReceipt++;assert(QUERY==C1_ROUTE_INVALID);*a=prior;
  a->goalGraphReceipt=0;assert(QUERY==C1_ROUTE_INVALID);*a=prior;
  C1PFSetShort(a->defaults.pathWords,0x382,33);assert(QUERY==C1_ROUTE_INVALID);*a=prior;
  if(!hit){
   connected=0;assert(QUERY==C1_ROUTE_INVALID);connected=1;
   g_entities[0].r.linked=0;assert(QUERY==C1_ROUTE_INVALID);
  }
  if(hit==81||!hit){cod1SentientByEntity[hit]=0;assert(QUERY==C1_ROUTE_INVALID);}
#undef QUERY
 }
 memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
 printf("PASS %d retained and empty route decisions on six previous planes\n",total);
}
/* 53890 filters the excluded team once. The second pass still sees
 * actors that left their team, up to 4C5FE. Compare path ownership,
 * both clocks, pending bend, wait pair and whether legs were tested. */
static void physicalTeams(void){
 const int teams[]={4,0,1,2,3},cursors[]={0,-1,1},actions[]={100,211};
 const float distance[]={34,111.5f};
 cod1ActorRecord_t*a=cod1Actors,*b=a+1;
 unsigned char*p=a->defaults.pathWords;
 FILE*rows=NULL;
 int fallen=0;
 assert(!fopen_s(&rows,"physical-teams.bin","wb")&&rows);
 for(int team=0;team<4;team++)for(int k=0;k<5;k++)for(int due=0;due<=1;due++)
 for(int c=0;c<3;c++)for(int far=0;far<=1;far++)for(int g=0;g<=1;g++)
 for(int i=0;i<2;i++)for(int j=0;j<2;j++){
  float step=6,speed=120;
  const int detached=teams[k]==4;
  enter(actions[j],0);
  level.time=185200;policy=0;
  a->avoidance778=a->avoidance77c=(Cod1ObservationTarget){0};
  a->mapPath.timeout=185050;a->defaults.cell0774=due?185050:186150;
  a->rawGoalCell078f=1;a->defaults.allocation.cell025c=7;
  a->defaults.lifeWords[(0x35c-0x26c)/4]=2047;
  memcpy(a->defaults.lifeWords+(0x298-0x26c)/4,&step,4);
  memcpy(a->defaults.lifeWords+(0x278-0x26c)/4,&speed,4);
  cod1Sentients[0].defaults.team=team;cod1Sentients[1].defaults.team=teams[k];
  cod1Sentients[0].rawGoal.position[0]=distance[i]+200*far;
  b->alive=!detached;b->spatial.linked=1;b->defaults.allocation.cell025c=4;
  b->scriptedController.timer28=detached?401:100;
  b->scriptedController.currentSource=detached?42:1;
  b->scriptedController.base_entered_ms=184350;
  b->turretMount.currentStack[0]=detached?6:1;
  b->rawGoalCell078f=g;b->mapPath.timeout=185550;
  b->nativeData.entity.cell01a4=level.time;
  g_entities[81].s.pos.trBase[0]=g_entities[81].r.currentOrigin[0]=distance[i];
  C1PFSetShort(p,0x384,cursors[c]);C1PFSetShort(p,0x38a,81);
  C1PFSetFloat(p,0x3ac,32);C1PFSetFloat(p,0x3b0,.001f);C1PFSetWord(p,0x3b8,16);
  relinked=detached;reason[0]=0;
  if(detached&&team==2&&!due&&!c&&!far&&g&&!i&&!j){
   /* The independent stop query runs after the final leg check.
    * It must not publish the wait against a missing body. */
   cod1ActorRecord_t before=*a,other=*b;
   for(int f=26;f<=32;f++){
    fail=f;
    assert(!choose()&&!memcmp(&before,a,sizeof(before)));
    *b=other;cod1Sentients[1].defaults.team=4;
   }
   stopped=fail=reads=0;reason[0]=0;
  }
  cod1ActorRecord_t peer=*b;
  assert(choose()&&!memcmp(&peer,b,sizeof(peer))&&!reason[0]);
  int data[]={a->mapPath.category==7,a->mapPath.timeout,a->defaults.cell0774,
    ActorMapYieldState(a),C1PFShort(p,0x384),C1PFShort(p,0x38a)==81,legs!=0};
  assert(data[0]==stopped&&data[3]>=0&&C1PFShort(p,0x380)==3&&a->pathGraphReceipt==9);
  assert(fwrite(data,sizeof(data),1,rows)==1);
  if(detached){
   assert(reads>=3&&data[5]&&ActorMapYieldState(b)==0);
   if(data[3]){
    b->spatial.linked=0;assert(ActorMapYieldState(a)==-1);b->spatial.linked=1;
    a->avoidance77c.owner.generation++;assert(ActorMapYieldState(a)==-1);
   }
   ++fallen;
  }
  relinked=0;
 }
 assert(!fclose(rows)&&fallen==384);
 puts("PASS 384 detached neighbours through active cover and combat search");
}
static void corpseTail(void){
 cod1ActorRecord_t*a=cod1Actors,*b=a+1,copy;
 unsigned char*p=a->defaults.pathWords;
 for(int released=0;released<2;released++)for(int k=0;k<=16;k++){
  setup(1,512);
  cod1Sentients[1].activation=0;cod1Sentients[1].defaults.team=2;
  *b=(cod1ActorRecord_t){0};b->serial=ally.serial;b->owner=ally.entity;b->sentientIndex=1;
  b->defaults.lifeWords[(0x35c-0x26c)/4]=2047;
  b->turretMount.currentStack[0]=6;b->scriptedController.timer28=400;
  b->scriptedController.base_entered_ms=37000;
  b->scriptedController.currentSource=42;
  g_entities[81].inuse=g_entities[81].r.linked=1;
  g_entities[81].s.pos.trBase[0]=124;
  g_entities[81].r.currentOrigin[0]=released?60.f:59.99f;
  C1PFSetShort(p,0x384,-1);C1PFSetShort(p,0x38a,81);
  if(k==14)b->scriptedController.base_entered_ms++;
  if(k==15)b->turretMount.currentStack[0]=1;
  if(k==16)g_entities[81].r.linked=0;
  relinked=1;reason[0]=0;readFault=k;copy=*a;
  if(!k){
   assert(choose()&&reads>=3&&!reason[0]&&!legs);
   assert(C1PFShort(p,0x38a)==(released?2047:81));
   assert(C1PFShort(p,0x384)==(released?0:-1));
  }else{
   assert(!choose()&&reads==(k==16?1:2)&&!memcmp(&copy,a,sizeof(copy)));
   /* Fault 13 moves the live bounds inside the mock view read,
    * after the initial bounds check. The exit check owns this fault. */
   assert(strstr(reason,k==13?"phase=after peer=81":"phase=before peer=81"));
  }
  relinked=0;
 }
 puts("PASS relinked death at 500 ms, retained and released detours, 32 rejected stale reads");
}
/* 543C2 and 5449F. A reverse wait does not recreate the owner's
 * pair. Compare the selected gait, waits, both links and cursor to
 * the blocked-leg GAME matrix, including all four clock intervals. */
static void peerProgress(void){
 static const int times[]={198250,198500,199000,199950},actions[]={100,211,500};
 cod1ActorRecord_t*a=cod1Actors,*b=a+1;
 unsigned char*p=a->defaults.pathWords;
 FILE*rows=NULL;
 int timesHeld=0;
 assert(!fopen_s(&rows,"peer-progress.bin","wb")&&rows);
 for(int cat=1;cat<=7;cat+=6)for(int len=0;len<2;len++)
 for(int t=0;t<4;t++)for(int k=-1;k<=2;k++)
 for(int range=0;range<=1;range++)for(int other=1;other<=7;other+=6)
 for(int back=0;back<=1;back++)for(int j=0;j<3;j++){
  const int now=times[t],action=actions[j];
  float d=6,velocity=120;
  enter(action,0);
  level.time=now;
  a->avoidance778=(Cod1ObservationTarget){0};a->avoidance77c=(Cod1ObservationTarget){0};
  a->rawGoalCell078f=1;a->defaults.allocation.cell025c=cat;a->defaults.cell0774=now-150;
  a->defaults.lifeWords[(0x35c-0x26c)/4]=2047;
  memcpy(a->defaults.lifeWords+(0x298-0x26c)/4,&d,4);
  memcpy(a->defaults.lifeWords+(0x278-0x26c)/4,&velocity,4);
  a->defaults.allocation.interval=30;
  if(action==500){
   a->combat.active=0;a->combat.receipt=0;a->turretMount.currentStack[0]=4;
  }
  b->defaults.allocation.cell025c=other;b->rawGoalCell078f=range;
  b->turretMount.currentStack[0]=1;b->scriptedController.timer28=100;b->mapPath.timeout=now+450;
  if(back){
   b->avoidance778=(Cod1ObservationTarget){ally.serial,ally.entity};
   b->avoidance77c=(Cod1ObservationTarget){owner.serial,owner.entity};
  }
  C1PFSetShort(p,0x384,k);C1PFSetShort(p,0x38a,81);
  C1PFSetFloat(p,0x3ac,len?140.f:11.f);C1PFSetFloat(p,0x3b0,.001f);
  C1PFSetWord(p,0x3b8,16);
  cod1ActorRecord_t peer=*b;
  assert(choose()&&legs==3&&!memcmp(b,&peer,sizeof(peer)));
  int data[]={a->mapPath.category==7,a->mapPath.timeout,a->defaults.cell0774,
    ActorMapYieldState(a),ActorMapYieldState(b),C1PFShort(p,0x380)>0,C1PFShort(p,0x384)};
  assert(data[4]==back&&C1PFShort(p,0x38a)==81&&stopped==data[0]);
  assert(fwrite(data,sizeof(data),1,rows)==1);
  if(back&&other==7&&range&&data[5]&&data[1]>now){
   assert(k&&data[0]&&data[1]==now+500&&data[2]==now-150&&data[6]==k);
   assert(a->mapPath.singleWait&&!data[3]&&a->pathGraphReceipt==9);
   if(action!=500)assert(ActorMapCombatStopped(a));
   ++timesHeld;
   /* Check both scheduling orders during the remaining wait. The
    * neighbour finishes a tick earlier. Its release cannot shorten
    * this actor's own wait. */
   a->defaults.allocation.cell025c=7;
   cod1ActorRecord_t held=*a;
   for(int late=0;late<=1;late++){
    *a=held;*b=peer;
    g_entities[81].s.pos.trBase[0]=g_entities[81].r.currentOrigin[0]=32;
    int startLegs=legs;
    for(int tick=1;tick<=9;tick++){
     level.time=now+50*tick;
     b->nativeData.entity.cell01a4=level.time+(late?0:50);
     if(tick==9&&!late){
      b->avoidance778=(Cod1ObservationTarget){0};b->avoidance77c=(Cod1ObservationTarget){0};
     }
     assert(choose()&&a->mapPath.singleWait&&!ActorMapYieldState(a)&&a->mapPath.category==7);
     assert(a->mapPath.timeout==now+500&&a->defaults.cell0774==now-150);
     assert(C1PFShort(p,0x384)==k&&C1PFShort(p,0x38a)==81&&legs==startLegs);
    }
    b->avoidance778=(Cod1ObservationTarget){0};b->avoidance77c=(Cod1ObservationTarget){0};
    g_entities[81].s.pos.trBase[0]=g_entities[81].r.currentOrigin[0]=512;
    level.time=now+500;
    assert(choose()&&!a->mapPath.singleWait&&!ActorMapYieldState(a)&&C1PFShort(p,0x38a)==2047);
    level.time+=50;
    assert(choose()&&a->mapPath.category==1&&C1PFShort(p,0x380)==3&&legs==startLegs);
   }
  }
 }
 assert(!fclose(rows)&&timesHeld==90);
 printf("PASS %d retained reverse waits, 180 expiry and travel resumptions\n",timesHeld);
}
static void crossingPlayer(void){
 cod1ActorRecord_t*a=cod1Actors;
 unsigned char*p=a->defaults.pathWords;
 for(int blocked=0;blocked<2;blocked++)for(int i=0;i<=16;i++){
  setup(2,35.215f);
  cod1Sentients[0].defaults.team=1;
  cod1Sentients[0].enemyKnown=1;cod1Sentients[0].enemy=ally.entity;
  a->turretMount.currentStack[0]=2;
  a->combat.active=1;a->combat.receipt=9;
  a->scriptedController.timer28=211;
  policy=blocked?0:-1;fail=i==15?17:i==16?33:i;
  cod1ActorRecord_t before=*a;
  if(i){
   assert(!choose()&&legs&&!memcmp(&before,a,sizeof(before)));
   assert(stopped==(i>=15));
   continue;
  }
  assert(choose()&&legs&&stopped==1&&C1PFShort(p,0x38a)==0);
  assert(a->mapPath.category==7&&a->pathGraphReceipt==9);
  assert(ActorRefEqual(&cod1Sentients[0].enemy,&ally.entity));
  if(blocked)assert(ActorMapYieldState(a)==1&&a->avoidance77c.serial==player.serial&&
       a->mapPath.timeout==38000);
  else assert(!ActorMapYieldState(a)&&a->defaults.cell0774==38500);
 }
 puts("PASS opposing player crossing a search path to a different target, bend, wait and 32 interruptions");
}
static void returnedPose(unsigned category,float distance){
 cod1ActorRecord_t*a=cod1Actors;
 setup(category,distance);
 op.firstInit=0;op.frame.request.generation=75;
 a->mapPath.frame=a->scriptedController.lastSelectionFrame=74;
 a->mapPath.goal=a->goal.assignment;
 a->mapPath.motionReturn.selection=op.traverseSelection=a->scriptedController.selectionSerial=3;
 a->mapPath.motionReturn.frame=75;
 a->mapPath.motionReturn.source=op.traverseSource=a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_TRAVERSE_FIRST;
 a->mapPath.category=a->scriptedController.lastCategory258=category;
 a->mapPath.kind=a->scriptedController.nativeClass268=1;
 a->mapPath.motionReturn.mode=a->nativeMode264=category==6?6:0;
 a->turretMount.currentStack[0]=a->critical.stack[0]=4;
}
static void returnedScan(void){
 cod1ActorRecord_t*a=cod1Actors,prior;
 C1MapPathOperation snapshot;
 unsigned char*p=a->defaults.pathWords;
 for(unsigned category=5;category<=6;category++){
  returnedPose(category,512);
  prior=*a;snapshot=op;
#define BAD_RETURN(edit) do{edit;assert(!choose()&&!legs&&!stopped);*a=prior;op=snapshot;}while(0)
  BAD_RETURN(op.traverseSelection=0);
  BAD_RETURN(op.traverseSource++);
  BAD_RETURN(op.frame.clock.owner.lease.serial++);
  BAD_RETURN(op.frame.request.generation++);
  BAD_RETURN(a->alive=0);
  BAD_RETURN(a->pathPlanning=1);
  BAD_RETURN(a->mapTraverse.serial=1);
  BAD_RETURN(a->turretMount.currentTop=1;a->turretMount.currentStack[1]=11);
  BAD_RETURN(a->critical.top=1;a->critical.stack[1]=11);
  BAD_RETURN(a->mapPath.motionReturn.selection++);
  BAD_RETURN(a->mapPath.motionReturn.frame--);
  BAD_RETURN(a->mapPath.motionReturn.mode++);
  BAD_RETURN(a->mapPath.motionReturn.source++);
  BAD_RETURN(a->mapPath.kind=0);
  BAD_RETURN(a->mapPath.frame++);
  BAD_RETURN(a->scriptedController.currentSource++);
  BAD_RETURN(a->scriptedController.lastCategory258++);
  BAD_RETURN(a->scriptedController.nativeClass268=0);
  BAD_RETURN(a->scriptedController.requestedCategory260=1);
  if(category==5)BAD_RETURN(a->mapPath.category=6);
  assert(choose()&&!legs&&!stopped&&a->mapPath.frame==75&&a->mapPath.category==1);
  assert(a->defaults.allocation.cell025c==category&&C1PFShort(p,0x380)==3);
  /* The replacement can carry mode 6 for its first interval. A slide
   * is authored on the edge only and cannot survive the replacement. */
  op.traverseSelection=op.traverseSource=0;
  a->mapPath.motionReturn.frame=a->mapPath.frame=a->scriptedController.lastSelectionFrame=74;
  a->scriptedController.currentSource=a->mapPath.source;
  a->scriptedController.selectionSerial++;a->scriptedController.nativeClass268=a->nativeMode264=0;
  prior=*a;snapshot=op;
  BAD_RETURN(a->mapPath.motionReturn.selection--);
  BAD_RETURN(a->mapPath.motionReturn.source=GSC_MAP_COMBAT);
  BAD_RETURN(a->mapPath.motionReturn.frame--);
  BAD_RETURN(a->scriptedController.timer28++);
  assert(choose()==(category==6));
#undef BAD_RETURN
  returnedPose(category,63);
  assert(choose()&&legs&&stopped==1&&C1PFShort(p,0x38a)==0&&a->mapPath.category==7);
  returnedPose(category,63);prior=*a;fail=34;
  assert(!choose()&&legs&&stopped==1);
  prior.mapPath.motionReturn.selection++;
  assert(!memcmp(&prior,a,sizeof(prior)));
 }
 puts("PASS traversal return scans, held motion, physical detour, stale selection and interrupted publication");
}
int main(void){
 retiredTail();
 returnedScan();
 crossingPlayer();
 physicalTeams();
 peerProgress();
 corpseTail();
 routePlanes();
 cod1ActorRecord_t*a=cod1Actors,before;
 unsigned char*p=a->defaults.pathWords;
 for(int cat=0;cat<=7;cat=cat?cat+6:1){
  setup(cat,63);
  assert(choose()&&legs>0&&C1PFShort(p,0x38a)==0&&a->defaults.cell0774==38500);
  assert(a->mapPath.frame==75&&a->mapPath.goal==1&&!a->avoidance778.serial);
  assert(stopped==(cat!=1)&&a->mapPath.category==(cat==1?1:7));
  if(cat!=1)assert(ActorMapTravelStop(a,37500));
  for(int i=1;i<=16;i++){
   setup(cat,63);fail=i;
   if(i==15)goal=0;
   if(i==16)a->pathGraphReceipt++;
   before=*a;
   assert(!choose()&&!memcmp(&before,a,sizeof(before))&&!stopped);
   assert((legs>0)==(i<=14));
  }
  setup(cat,34);policy=0;
  assert(choose()&&legs&&stopped==1&&a->avoidance778.serial==11&&a->avoidance77c.serial==17);
  assert(ActorMapTravelStop(a,37500)&&ActorMapTravelStop(a,37999)&&!ActorMapTravelStop(a,38000));
  assert(C1PFShort(p,0x38a)==0&&a->mapPath.timeout==38000);
  a->defaults.allocation.cell025c=7;level.time=37950;
  assert(choose()&&ActorMapYieldState(a)==1&&a->mapPath.timeout==38000);
  g_entities[0].r.currentOrigin[0]=g_entities[0].s.pos.trBase[0]=512;level.time=38000;
  assert(choose()&&!ActorMapYieldState(a)&&C1PFShort(p,0x38a)==2047);
 }
 for(int moving=0;moving<2;moving++){
  setup(7,512);
  a->mapPath.goal=1;a->mapPath.frame=74;a->mapPath.source=1;
  a->mapPath.category=7;a->mapPath.singleWait=1;a->mapPath.timeout=37550;
  a->turretMount.currentStack[0]=4;
  if(!moving)a->defaults.lifeWords[(0x278-0x26c)/4]=0;
  unsigned char saved[C1PF_BYTES];memcpy(saved,p,sizeof(saved));
  beside=1;
  assert(choose()&&!legs&&stopped==1&&a->mapPath.contact.serial==ally.serial);
  assert(a->mapPath.source==(moving?3:1)&&a->mapPath.category==7&&a->mapPath.timeout==37550);
  assert(ActorMapTravelStop(a,37500)&&!ActorMapYieldState(a)&&!memcmp(saved,p,sizeof(saved)));
  beside=0;
  for(int step=1;step<=5;step++){
   level.time+=50;
   assert(choose()&&a->mapPath.contact.serial==ally.serial&&a->mapPath.timeout==level.time+50);
   assert(a->mapPath.singleWait==1&&ActorMapTravelStop(a,level.time)&&!ActorMapYieldState(a));
   assert(a->mapPath.source==(moving?3:1)&&a->mapPath.category==7&&!memcmp(saved,p,sizeof(saved)));
  }
  memset(&a->mapPath.contact,0,sizeof(a->mapPath.contact));
  if(moving){
   assert(!ActorMapTravelStop(a,level.time));
   a->scriptedController.currentSource=3;a->scriptedController.selectionSerial=9;
   a->scriptedController.lastSelectionFrame=a->mapPath.frame;
   assert(ActorMapTravelStop(a,level.time));
   --a->scriptedController.lastSelectionFrame;assert(!ActorMapTravelStop(a,level.time));
   ++a->scriptedController.lastSelectionFrame;
  }
  level.time+=50;
  assert(choose()&&!a->mapPath.contact.serial&&a->mapPath.category==1&&!a->mapPath.singleWait);
  assert(!memcmp(saved,p,sizeof(saved)));
 }
 puts("PASS ordinary stop and walk with a new peer in the last tick of a delay, five timed holds then release");
 for(int moving=0;moving<2;moving++)for(int remaining=0;remaining<=500;remaining++){
  setup(7,28);
  a->mapPath.goal=1;a->mapPath.frame=74;a->mapPath.source=1;
  a->mapPath.category=7;a->mapPath.singleWait=remaining>0;
  a->mapPath.timeout=level.time+remaining;a->mapPath.contact=player;
  a->turretMount.currentStack[0]=4;
  if(!moving)a->defaults.lifeWords[(0x278-0x26c)/4]=0;
  unsigned char saved[C1PF_BYTES];memcpy(saved,p,sizeof(saved));
  assert(choose()&&!legs&&stopped==1&&a->mapPath.contact.serial==player.serial);
  assert(a->mapPath.source==(moving?3:1)&&a->mapPath.category==7&&a->mapPath.singleWait);
  assert(a->mapPath.timeout==level.time+(remaining?remaining:50));
  assert(ActorMapTravelStop(a,level.time)&&!ActorMapYieldState(a)&&!memcmp(saved,p,sizeof(saved)));
 }
 puts("PASS 1002 PM contacts retaining client ownership, path and active deadline");
 for(int j=0;j<=10;j++){
  enter(100,0);level.time=38000;
  g_entities[81].s.pos.trBase[0]=g_entities[81].r.currentOrigin[0]=29;
  cod1Actors[1].defaults.lifeWords[(0x35c-0x26c)/4]=2046;
  cod1Actors[1].mapPath.contact=owner;
  reason[0]=0;reads=0;readFault=j;before=*a;
  if(!j){
   assert(choose()&&reads>=3&&legs>0&&!reason[0]);
   assert(a->mapPath.category==7&&a->mapPath.timeout==38500);
  }else{
   assert(!choose()&&reads==2&&!memcmp(&before,a,sizeof(before)));
   assert(strstr(reason,"owner=80/2")&&strstr(reason,"phase=before peer=81")&&strstr(reason,"hit=2046"));
  }
 }
 readFault=0;
 puts("PASS contact with WORLD, independent alignment bytes and ten protected path view fields");
 for(int cat=2;cat<=4;cat++){
  for(int wait=0;wait<2;wait++){
   enter(100,1);a->defaults.allocation.cell025c=cat;
   if(!wait)level.time=38000;
   a->defaults.lifeWords[(0x298-0x26c)/4]=0;
   g_entities[81].s.pos.trBase[0]=g_entities[81].r.currentOrigin[0]=87;
   for(int i=0;i<4;i++){
    C1PFSetFloat(p,28*i,(float)(320-80*i));C1PFSetFloat(p,28*i+12,1);
    C1PFSetFloat(p,28*i+20,80);
   }
   C1PFSetShort(p,0x380,5);C1PFSetShort(p,0x382,5);C1PFSetShort(p,0x388,3);
   C1PFSetFloat(p,0x3c4,80);C1PFSetFloat(p,0x3ac,1.81f);
   reason[0]=0;
   assert(choose()&&!reason[0]&&stopped==1&&a->mapPath.category==7&&C1PFShort(p,0x380)==5);
   if(wait){
    assert(!legs&&!ActorMapYieldState(a)&&a->mapPath.singleWait==1);
    assert(a->mapPath.timeout==38000&&C1PFShort(p,0x38a)==2047);
    level.time=38000;a->defaults.allocation.cell025c=7;
    assert(choose()&&stopped==2);
   }
   assert(legs&&ActorMapYieldState(a)==1&&!a->mapPath.singleWait);
   assert(a->mapPath.timeout==38500&&C1PFShort(p,0x38a)==81);
  }
 }
 puts("PASS six held-pose cover choices at 87 units with five points, waiting pair release and reacquisition");
 for(int j=0;j<9;j++){
  enter(j==3?215:100,1);a->defaults.allocation.cell025c=1;level.time=38000;
  cod1ActorRecord_t*b=cod1Actors+1;
  cod1SentientByEntity[80]=1;cod1SentientByEntity[0]=7;
  b->contacts.hit=(C1ContactOwner){owner.entity,owner.serial};
  if(j==1)b->contacts.hit=(C1ContactOwner){player.entity,0};
  if(j==2)b->contacts.hit=(C1ContactOwner){{7,77,4},0};
  if(j==4)b->contacts.hit.ref.generation++;
  if(j>4)fail=j+13;
  b->defaults.lifeWords[(0x35c-0x26c)/4]=b->contacts.hit.ref.slot;
  g_entities[81].s.pos.trBase[0]=g_entities[81].r.currentOrigin[0]=29;
  before=*a;
  if(j>=4){
   assert(!choose()&&!memcmp(&before,a,sizeof(before)));
   assert((legs>0)==(j>4));
  }else{
   assert(choose()&&legs&&a->mapPath.category==7);
   assert(stopped==(j==2)&&a->mapPath.source==(j==2?1:3));
   assert(a->mapPath.contact.serial==(j==2?0:ally.serial));
   if(j!=2)assert(ActorRefEqual(&a->mapPath.contact.entity,&ally.entity));
  }
 }
 puts("PASS first touching neighbour, independent target, two moving gaits and five stale reads");
 releaseDuringTransition();
 arriveAfterBend(1);arriveAfterBend(0);
 arriveDuringStop();
 waitDuringSearch();
 crossing();
 relay();
 blockedBend();
 combat();
 puts("PASS GAME client detour, first selection, travel, STOP, paired delay, release and 48 failed publications");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    folder = ROOT / "src/game/gsc_host"
    motion, detour, route = [
        (folder / f"g_cod1_actor_{name}.inc").read_text(encoding="utf-8")
        for name in ("path_step", "detour", "map_route")
    ]
    start = motion.index("static int ActorMapPlayerObstacle(")
    peers = motion[start:motion.index("static int ActorMapContactHeld(", start)]
    start = motion.index("static int ActorMapYieldActor(")
    sense = (folder / "g_cod1_actor_route.inc").read_text(encoding="utf-8")
    left = sense.index("static int ActorSameSenseOwner(")
    combat = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_map_combat.inc").read_text("utf-8")
    select = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_locomotion_select.inc").read_text("utf-8")
    registry = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_registry.inc").read_text("utf-8")
    retire = registry[registry.index("static int ActorRouteRecord("):
                      registry.index("\n}", registry.index("static void ActorReleaseRoutePeers(uint32_t index){")) + 2]
    def contact(text, name):
        start = text.index("static int " + name + "(")
        return text[start:text.index("\n}", start) + 2] + "\n"
    peers += contact(select, "ActorMapCombatTravel") + contact(motion, "ActorMapContactState")
    peers += contact(select, "ActorMapPainCurrent") + contact(motion, "ActorMapContactHeld")
    held = select.index("static int ActorMapCriticalStopOwner(")
    traversal = contact(select, "ActorMapTraverseOwned") + contact(select, "ActorMapTraverseActive")
    traversal += contact(route[route.index("/* State 11. Selection and completion"):], "ActorMapTraversalSight")
    for name in ("ActorMapReturnMotionCategory", "ActorMapStopReturnCategory",
                 "ActorMapSearchMotionCategory", "ActorMapTravelReturnCategory"):
        traversal += contact(motion, name)
    game = (
        select[held:select.index("static int ActorMapStopShape(", held)] + "\n"
        + sense[left:sense.index("\n}", left) + 2] + "\n"
        + peers + motion[start:motion.index("static int ActorMapMovementState(", start)]
        + detour[detour.index("typedef struct {"):detour.index("static int ActorMapDetourProbe(")]
        + detour[detour.index("static int ActorMapDetourTrace("):]
        + route[route.index("static int ActorMapCombatGait("):route.index('#include "g_cod1_actor_detour.inc"')]
        + traversal + route[route.index("static int ActorMapCombatYield("):route.index("extern uint64_t G_Cod1PositionGoalGraph(")]
        + contact(route, "ActorMapContactDispatch") + contact(select, "ActorMapStopShape")
        + contact(select, "ActorMapRetainedStop") + contact(select, "ActorMapCombatStopped")
        + contact(combat, "ActorMapAtCover") + contact(combat, "ActorMapCoverPath")
        + combat[combat.index("static int ActorMapCoverWait("):combat.index("static int ActorMapCoverThink(")]
    )
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "owner.c").write_text(FIXTURE.replace("@GAME@", game).replace("@RETIRE@", retire), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        *flags, "owner.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "owner.exe"], cwd=path, check=True)
        for key, count, size, expected in (
                ("physical-teams", 1920, 28, "39519f57660afb58d46dcd8c635e8ec83cc67ccbb327063e9e3df4f28677dd34"),
                ("wait-search", 1080, 28, "099834ea4f1d7f1e98cdf6d782df4dfe2132ef091502b6ba51d5d5748569c1fc"),
                ("wait-peer", 90, 16, "b42a5af98377ddbf0e77b5d7f5a9497750fe2422880e59e72f0ed7372c86ce69")):
            rows = (path / (key + ".bin")).read_bytes()
            digest = hashlib.sha256(rows).hexdigest()
            assert len(rows) == count * size and digest == expected, (key, digest)
            print("PASS", count, "GAME", key, digest)
        rows = (path / "peer-progress.bin").read_bytes()
        digest = hashlib.sha256(rows).hexdigest()
        assert len(rows) == 1536 * 28 and digest == "37ebf871af16f02b619e6b039b96730d13e26c0d5cc0c904f222d258fd981cd9", digest
        print("PASS 1536 GAME blocked paths with and without a reverse link", digest)


if __name__ == "__main__":
    main()
