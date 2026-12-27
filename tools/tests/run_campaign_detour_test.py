"""GAME 53500 and 63140 on a synthetic three-point path and a flat floor."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#define ENTITYNUM_WORLD 1022
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "bg_cod1_actor_detour14.h"
#include "bg_cod1_actor_gait14.h"

typedef struct {int block,probe,world,fail,invalid;} Scene;

static int probe(void*ctx,const float*a,const float*b,const float*lo,const float*hi,int target,int*hit){
 Scene*s=ctx;
 assert(target==81&&lo[0]==-15&&lo[2]==18&&hi[2]==72&&b[2]==a[2]);
 if(++s->probe==s->fail)return 0;
 *hit=(s->block&(1<<(s->probe-1)))!=0;
 return 1;
}
static int trace(void*ctx,int capsule,const float*a,const float*b,const float*lo,
 const float*hi,int pass,uint32_t mask,c1mmp14Trace_t*t){
 Scene*s=ctx;
 ++s->world;
 if(s->world==s->invalid)return 0;
 assert(capsule==1&&((pass==80&&mask==0x2820015)||(pass==2047&&mask==0x820011)));
 assert(lo[0]==-15&&lo[2]==18&&hi[2]==72);
 memset(t,0,sizeof(*t));memcpy(t->end,b,12);t->fraction=1;
 if(a[2]!=b[2]){
  assert(a[2]-b[2]==72);
  t->fraction=.25f;t->normal[2]=1;t->end[2]=a[2]-18;
 }
 return 1;
}
static void setup(unsigned char*p,C1AF14Frame*v){
 int i;
 memset(p,0,C1PF_BYTES);memset(v,0,sizeof(*v));
 for(i=0;i<C1AF14_ROWS;i++)v->members[i].kind=C1AF14_FREE;
 v->members[0].kind=C1AF14_ACTOR;v->members[0].team=1;v->members[0].slot=80;
 v->members[1]=v->members[0];v->members[1].slot=81;v->members[1].motionKnown=1;
 v->members[1].trBase[0]=63;v->members[1].hit=2047;
 v->delta[0]=4;v->interval=30;v->velocity[0]=80;
 v->now=6500;v->category=v->empty778=v->inRange=1;v->mask=0x02820011;
 for(i=0;i<2;++i){
  C1PFSetFloat(p,28*i,(float)(320-160*i));
  C1PFSetFloat(p,28*i+12,1);
  C1PFSetFloat(p,28*i+20,160);
 }
 C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x388,1);
 C1PFSetShort(p,0x38a,2047);C1PFSetFloat(p,0x38c,320);
 C1PFSetFloat(p,0x398,1);C1PFSetFloat(p,0x3a4,1);C1PFSetFloat(p,0x3ac,140);
 C1PFSetFloat(p,0x3b0,400);C1PFSetFloat(p,0x3b4,20);C1PFSetFloat(p,0x3c4,160);
}
static int run(unsigned char*out,const unsigned char*p,C1AF14Frame*v,C1AF14Stage*stage,Scene*s){
 assert(C1AF14Scan(p,v,stage)&&stage->classified==-1);
 return C1AD14Try(out,p,v,stage,v->members[1].trBase,211,trace,probe,s);
}
typedef struct { uint64_t epoch;unsigned slot,generation; } GscEntityRef;
typedef struct { uint64_t serial;GscEntityRef owner; } Cod1ObservationTarget;
typedef struct { unsigned kind;uint64_t serial;GscEntityRef entity;unsigned actorIndex,sentientIndex; } cod1ActorLease_t;
typedef struct {
 uint64_t serial,goalGraphReceipt,pathGraphReceipt;
 GscEntityRef owner;
 Cod1ObservationTarget avoidance778,avoidance77c;
 struct { int active;uint64_t receipt; } combat;
 int alive,positionPostinit,nativeDataInitialized,dataInitialized;
 int initialized,modelBusy,modelMethodBusy;unsigned sentientIndex;
 struct {int busy;} dobj;
 int damageStateUnavailable,damageLocation230,damageTaken21c;
 uint64_t damageWorldEpoch;
 Cod1ObservationTarget damageAttacker;
 struct { int currentTop,currentStack[2]; } turretMount;
 struct { int top,stack[2],command_count;struct {int operation,state;}commands[1]; } critical;
 struct { struct { int health; } entity; } nativeData;
 struct { int linked,busy; } spatial;
 struct { uint64_t assignment; } goal;
 struct { uint64_t goal,frame;int source,category,kind,timeout,singleWait;
  cod1ActorLease_t contact; } mapPath;
 struct { int currentSource,base_entered_ms;uint64_t selectionSerial,lastSelectionFrame; } scriptedController;
 struct { unsigned char pathWords[C1PF_BYTES];int cell0774,lifeWords[32];struct {int cell025c;}allocation; } defaults;
} cod1ActorRecord_t;
enum { COD1_ACTOR_LEASE_PLAYER=1,COD1_ACTOR_LEASE_ACTOR=2,COD1_CRITICAL_STATE=8 };
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){
 return a->slot==b->slot&&a->epoch==b->epoch&&a->generation==b->generation;
}
static cod1ActorLease_t live={2,12,{7,81,3}},player={1,17,{7,0,9}};
static int client,other,connected=1,reserved=1;
static struct { int*clients;int time; } level={&client,6500};
typedef struct { int inuse,*client;struct {int linked,contents;}r; } TestEntity;
static TestEntity g_entities[1024]={{1,&client,{1}}};
enum {COD1_SENTIENT_CAPACITY=2};
typedef struct {int activation;GscEntityRef owner;}cod1SentientRecord_t;
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static unsigned cod1SentientByEntity[1024];
static int SentientLeaseForEntity(const GscEntityRef*peer,cod1ActorLease_t*lease){
 if(!ActorRefEqual(peer,&player.entity))return 0;
 *lease=player;
 return 1;
}
enum {COD1_ACTOR_CAPACITY=2,MAX_GENTITIES=1024};
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static unsigned cod1ActorByEntity[MAX_GENTITIES];
static int ActorLeaseValid(const cod1ActorLease_t*l){
 if(l->kind==COD1_ACTOR_LEASE_PLAYER)return reserved&&l->serial==player.serial;
 return l->kind==COD1_ACTOR_LEASE_ACTOR&&l->actorIndex<2&&
  (l->actorIndex||live.kind==COD1_ACTOR_LEASE_ACTOR)&&
  l->serial==cod1Actors[l->actorIndex].serial&&l->sentientIndex==l->actorIndex&&
  ActorRefEqual(&l->entity,&cod1Actors[l->actorIndex].owner);
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r->slot>=81&&r->slot<=82&&ActorRefEqual(r,&cod1Actors[r->slot-81].owner);
}
static int G_Cod1EntityCapture(const TestEntity*e,GscEntityRef*out){
 if(e!=g_entities+81&&e!=g_entities+82)return 0;
 *out=cod1Actors[e-g_entities-81].owner;
 return 1;
}
static void peerSetup(void){
 memset(cod1Actors,0,sizeof(cod1Actors));
 for(int i=0;i<2;i++){
  cod1ActorRecord_t*b=cod1Actors+i;
  b->alive=b->nativeDataInitialized=b->dataInitialized=b->spatial.linked=1;
  b->owner=(GscEntityRef){7,81+i,3};b->serial=12+i;b->sentientIndex=i;
  cod1ActorByEntity[81+i]=cod1SentientByEntity[81+i]=i+1;
  cod1Sentients[i].owner=b->owner;cod1Sentients[i].activation=0;
  g_entities[81+i].r.contents=0x2000000;
 }
}
static int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*r,uint64_t serial){
 return connected&&serial==17&&ActorRefEqual(r,&player.entity);
}
enum { COD1_SPATIAL_ACTOR_CONTENTS=0x2000000, CONTENTS_CORPSE=0x4000000 };
#define ActorMapDeathSource(a) ((a)->scriptedController.currentSource==42)
/* YIELD_DECISION */
static void falling(void){
 const int mask=COD1_SPATIAL_ACTOR_CONTENTS;
 cod1ActorRecord_t p={0},q;
 p.alive=p.spatial.linked=p.nativeDataInitialized=p.dataInitialized=1;
 p.owner.epoch=p.damageWorldEpoch=7;
 assert(ActorMapDetourPeer(&p,mask,0)&&!ActorMapDetourPeer(&p,mask,1));
 assert(!ActorMapDetourPeer(&p,CONTENTS_CORPSE,0));
 p.alive=0;
 assert(!ActorMapDetourPeer(&p,mask,0));
 p.damageLocation230=2;p.damageTaken21c=86;p.nativeData.entity.health=-85;
 p.critical.stack[0]=6;
 for(int base=1;base<=11;base++){
  p.turretMount.currentStack[0]=base;
  p.critical.command_count=base!=6;
  p.critical.commands[0].operation=1;p.critical.commands[0].state=6;
  assert(ActorMapDetourPeer(&p,mask,base));
  q=p;q.scriptedController.currentSource=42;q.scriptedController.base_entered_ms=6000;
  assert(ActorMapDetourPeer(&q,CONTENTS_CORPSE,base)==(base==6));
  q.scriptedController.base_entered_ms=6001;assert(!ActorMapDetourPeer(&q,CONTENTS_CORPSE,base));
  q.scriptedController.base_entered_ms=-1;assert(!ActorMapDetourPeer(&q,CONTENTS_CORPSE,base));
  q.scriptedController.base_entered_ms=5700;q.damageWorldEpoch++;
  assert(!ActorMapDetourPeer(&q,CONTENTS_CORPSE,base));
  assert(!ActorMapDetourPeer(&p,CONTENTS_CORPSE,base));
  assert(!ActorMapDetourPeer(&p,mask,0)&&!ActorMapDetourPeer(&p,mask^1,base));
  assert(!ActorMapDetourPeer(&p,mask,base==6?1:6));
  q=p;q.alive=1;assert(!ActorMapDetourPeer(&q,mask,base));
  q=p;q.critical.command_count=!q.critical.command_count;assert(!ActorMapDetourPeer(&q,mask,base));
  q=p;q.critical.stack[0]=7;assert(!ActorMapDetourPeer(&q,mask,base));
  q=p;q.spatial.linked=0;assert(!ActorMapDetourPeer(&q,mask,base));
  q=p;q.nativeData.entity.health=1;assert(!ActorMapDetourPeer(&q,mask,base));
  q=p;q.damageWorldEpoch++;assert(!ActorMapDetourPeer(&q,mask,base));
  q=p;q.damageTaken21c=0;assert(!ActorMapDetourPeer(&q,mask,base));
  q=p;q.damageStateUnavailable=1;assert(!ActorMapDetourPeer(&q,mask,base));
  q=p;q.damageWorldEpoch=0;q.damageAttacker=(Cod1ObservationTarget){live.serial,live.entity};
  assert(ActorMapDetourPeer(&q,mask,base));
  q.damageAttacker.owner.epoch++;assert(!ActorMapDetourPeer(&q,mask,base));
 }
 puts("PASS 11 pending or falling bases, linked hull, damage owner and lifetime changes");
}
static void movementHit(void){
 int n=0;
 for(int role=0;role<2;role++)for(int base=1;base<=11;base++){
  peerSetup();
  cod1ActorRecord_t*a=cod1Actors,*b=cod1Actors+role;
  C1MayMoveHit before,after,repeat;
  a->defaults.allocation.cell025c=7;
  a->avoidance778=(Cod1ObservationTarget){13,cod1Actors[1].owner};
  assert(ActorMayMoveHit(81,82,&before)&&before.pass&&before.sentient);
  b->alive=0;b->nativeData.entity.health=-400;
  b->damageWorldEpoch=7;b->damageTaken21c=500;b->damageLocation230=2;
  b->turretMount.currentStack[0]=base;b->critical.stack[0]=6;
  b->critical.command_count=base!=6;b->critical.commands[0].operation=1;b->critical.commands[0].state=6;
  assert(ActorMayMoveHit(81,82,&after)&&after.pass&&memcmp(&after,&before,sizeof(after)));
  assert(after.hitDeathBase==(role?0:base)&&after.chainDeathBase==(role?base:0));
  assert(ActorMayMoveHit(81,82,&repeat)&&!memcmp(&after,&repeat,sizeof(after)));
  g_entities[81].r.contents=CONTENTS_CORPSE;
  assert(ActorMayMoveHit(81,82,&repeat)&&memcmp(&after,&repeat,sizeof(after)));
  assert(ActorMayMoveHit(81,80,&after)&&!after.pass);
  b->spatial.linked=0;assert(!ActorMayMoveHit(81,82,&repeat));b->spatial.linked=1;
  b->damageWorldEpoch++;assert(!ActorMayMoveHit(81,82,&repeat));b->damageWorldEpoch--;
  a->avoidance778.serial++;assert(!ActorMayMoveHit(81,82,&repeat));
  a->defaults.allocation.cell025c=1;assert(ActorMayMoveHit(81,80,&after)&&after.pass);
  cod1Sentients[0].owner.generation++;assert(!ActorMayMoveHit(81,82,&repeat));
  cod1Sentients[1].owner=a->owner;cod1SentientByEntity[81]=2;
  assert(!ActorMayMoveHit(81,82,&repeat));n++;
 }
 assert(n==22);
 puts("PASS 22 mayMoveToPoint hit/driver transitions, owner, phase, mask, category and reachability");
}
static void fallingWait(void){
 movementHit();
 cod1ActorRecord_t a={0},*b;
 unsigned char*p=a.defaults.pathWords;
 cod1ActorLease_t result;
 a.serial=11;a.owner=(GscEntityRef){7,80,2};a.pathGraphReceipt=a.goalGraphReceipt=a.combat.receipt=9;
 a.positionPostinit=a.alive=a.combat.active=1;a.goal.assignment=a.mapPath.goal=2;
 a.mapPath.frame=13;a.mapPath.category=7;a.mapPath.timeout=7000;
 a.scriptedController.currentSource=2;
 C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x38a,81);
 int checked=0;
 for(int fall=0;fall<2;fall++)for(int role=0;role<3;role++)for(int walk=0;walk<2;walk++){
  peerSetup();
  a.mapPath.source=walk?3:1;
  a.mapPath.contact.serial=walk?12:0;
  a.avoidance778=role?(Cod1ObservationTarget){13,cod1Actors[1].owner}:(Cod1ObservationTarget){11,a.owner};
  a.avoidance77c=(Cod1ObservationTarget){12,live.entity};
  b=cod1Actors+(role==2);
  assert(ActorGoalLease(&b->owner,&result)&&ActorMapRetainedStop(&a));
  b->alive=0;b->nativeData.entity.health=-400;
  b->damageWorldEpoch=7;b->damageTaken21c=500;b->damageLocation230=2;
  b->turretMount.currentStack[0]=fall?6:1;b->critical.stack[0]=6;
  b->critical.command_count=!fall;b->critical.commands[0].operation=1;b->critical.commands[0].state=6;
  b->scriptedController.base_entered_ms=6250;
  assert(!ActorGoalLease(&b->owner,&result)&&ActorClockLease(&b->owner,&result));
  assert(ActorMapYieldState(&a)==(role?2:1)&&ActorMapRetainedStop(&a));
  cod1ActorRecord_t saved=*b;
  for(int fault=0;fault<14;fault++){
   *b=saved;
   switch(fault){
   case 0:b->spatial.linked=0;break;
   case 1:b->owner.generation++;break;
   case 2:b->serial++;break;
   case 3:b->damageTaken21c=0;break;
   case 4:b->damageLocation230=0;break;
   case 5:b->damageWorldEpoch++;break;
   case 6:b->nativeData.entity.health=1;break;
   case 7:b->critical.command_count=fall;break;
   case 8:b->critical.stack[0]=7;break;
   case 9:b->sentientIndex++;break;
   case 10:b->modelBusy=1;break;
   case 11:b->spatial.busy=1;break;
   case 12:b->dobj.busy=1;break;
   case 13:b->damageStateUnavailable=1;break;
   }
   assert(ActorMapYieldState(&a)<0&&!ActorMapRetainedStop(&a));checked++;
  }
 }
 assert(checked==168);peerSetup();
 puts("PASS 12 direct/inherited waits with pending or active death, 168 stale or unlinked states");
}
static void owners(void){
 fallingWait();
 cod1ActorRecord_t a={0},b;
 C1AF14Frame v;
 unsigned char*p=a.defaults.pathWords;
 int i;
 a.serial=11;a.owner=(GscEntityRef){7,80,2};a.pathGraphReceipt=a.goalGraphReceipt=9;
 a.positionPostinit=a.alive=1;a.goal.assignment=a.mapPath.goal=2;
 a.mapPath.frame=13;a.mapPath.source=1;a.mapPath.category=7;a.mapPath.timeout=7000;
 setup(p,&v);C1PFSetShort(p,0x38a,81);
 assert(!ActorMapYieldState(&a)&&!ActorMapTravelStop(&a,6500));
 a.mapPath.singleWait=1;
 for(i=6500;i<7000;i++)assert(ActorMapTravelStop(&a,i));
 assert(!ActorMapTravelStop(&a,6499)&&!ActorMapTravelStop(&a,7000));
 a.mapPath.singleWait=2;assert(!ActorMapTravelStop(&a,6500));
 a.mapPath.singleWait=0;
 a.mapPath.timeout=6500;a.defaults.cell0774=7500;
 for(i=6500;i<7500;i++)assert(ActorMapTravelStop(&a,i));
 assert(!ActorMapTravelStop(&a,6499)&&!ActorMapTravelStop(&a,7500));
 a.mapPath.singleWait=1;assert(!ActorMapTravelStop(&a,6500));a.mapPath.singleWait=0;
 a.mapPath.timeout=0;assert(!ActorMapTravelStop(&a,6499));
 a.mapPath.timeout=7000;a.defaults.cell0774=0;
 a.avoidance778=(Cod1ObservationTarget){11,a.owner};
 a.avoidance77c=(Cod1ObservationTarget){12,live.entity};
 assert(ActorMapYieldState(&a)==1);
 a.mapPath.singleWait=1;assert(!ActorMapTravelStop(&a,6500));a.mapPath.singleWait=0;
 assert(!ActorMapTravelStop(&a,6499)&&!ActorMapTravelStop(&a,7000));
 for(i=6500;i<7000;i++)assert(ActorMapTravelStop(&a,i));
 for(i=0;i<19;i++){
  b=a;
  switch(i){
   case 0:b.avoidance778.serial++;break;
   case 1:b.avoidance778.owner.generation++;break;
   case 2:b.avoidance77c.owner.slot=b.owner.slot;break;
   case 3:b.avoidance77c.owner.generation++;break;
   case 4:b.avoidance77c.serial++;break;
   case 5:b.avoidance77c.owner.epoch++;break;
   case 6:b.avoidance77c.serial=0;break;
   case 7:b.goal.assignment++;break;
   case 8:b.alive=0;break;
   case 9:b.mapPath.source=2;break;
   case 10:b.mapPath.category=1;break;
   case 11:b.pathGraphReceipt++;break;
   case 12:b.mapPath.frame=0;break;
   case 13:b.mapPath.kind=1;break;
   case 14:b.combat.active=1;break;
   case 15:b.positionPostinit=0;break;
   case 16:C1PFSetShort(b.defaults.pathWords,0x38a,83);break;
   case 17:C1PFSetShort(b.defaults.pathWords,0x380,4);break;
   case 18:live.kind=1;break;
  }
  assert(!ActorMapTravelStop(&b,6500));
 }
 live.kind=2;
 C1PFSetShort(p,0x38a,0);
 a.avoidance77c=(Cod1ObservationTarget){17,player.entity};
 for(i=6500;i<7000;i++)assert(ActorMapTravelStop(&a,i));
 assert(!ActorMapTravelStop(&a,6499)&&!ActorMapTravelStop(&a,7000));
 for(i=0;i<10;i++){
  switch(i){
   case 0:player.kind=2;break;
   case 1:player.entity.generation++;break;
   case 2:player.serial++;break;
   case 3:level.clients=NULL;break;
   case 4:g_entities[0].inuse=0;break;
   case 5:g_entities[0].client=&other;break;
   case 6:g_entities[0].r.linked=0;break;
   case 7:reserved=0;break;
   case 8:connected=0;break;
   case 9:player.entity.epoch++;break;
  }
  assert(ActorMapYieldState(&a)<0&&!ActorMapTravelStop(&a,6500));
  player=(cod1ActorLease_t){1,17,{7,0,9}};
  level.clients=g_entities[0].client=&client;
  connected=reserved=g_entities[0].inuse=g_entities[0].r.linked=1;
 }
 C1PFSetShort(p,0x38a,81);assert(!ActorMapTravelStop(&a,6500));
 puts("PASS allied player 500 retained ticks, 10 invalid leases or hulls, mismatched tail");
 printf("PASS owner and peer generation, 500 retained ticks, 19 invalid stops\n");
}
/* Compare every byte, including the two retry clocks, the one-hop
 * wait, contact count and the three-point path after each decision.
 * The reference used the same synthetic hull, slots and flat floor. */
static void combatDetours(int scene){
 const int world=scene==1,held=scene==2,touch=scene==3,linked=scene==4;
 static const float closePeer[8]={14,19,25,29,29.9f,29.999f,30,30.5f};
 static const int hits[4]={77,80,81,2046};
 static const float postHit[8]={29,32,37.5f,50,60,63,79,93};
 static const float cover[8]={29,32,37.5f,50,60,63,87,111};
 static const int action[4]={100,211,214,215};
 static const float d[8]={32,37.4998f,37.5f,50,59.99f,60,63,79};
 static const float close[8]={15.25f,22,25,27.5f,29,29.5f,29.999f,30};
 static const int blocks[4]={7,0,1,3};
 int n;
 unsigned char p[C1PF_BYTES],out[C1PF_BYTES];
 FILE *results=fopen(linked?"near.bin":touch?"cursor.bin":held?"held.bin":world?"world.bin":"combat.bin","wb");
 assert(results&&sizeof(int)==4&&sizeof(p)==984);
 for(n=0;n<32768;n++){
  C1AF14Frame v;
  C1AF14Stage step;
  int row[6],pair=!!(n&16384),status=1;
  Scene s={blocks[(n>>12)&3]};
  setup(p,&v);
  C1AF14Member *r=v.members+1;
  v.category=held?2+n%3:n&4?7:1;v.goal[0]=n&8?32.0f:-110.0f;v.inRange=0;
  v.goalRadius=50;v.personalSpace=40;
  v.timeout=n&256?6750:6500;v.deadline=n&128?7300:6450;
  if(pair){v.empty778=0;v.members[0].link=(C1AF14Link){1,2};}
  if(held)v.delta[0]=0;
  if(touch)C1PFSetShort(p,0x384,-1);
  r->trBase[0]=(touch?postHit:held?cover:world?close:d)[(n>>9)&7];r->hit=world?2046:2047;
  if(linked){
   r->trBase[0]=closePeer[(n>>9)&7];
   r->hit=hits[((n>>2)^(n>>6))&3];
   r->plane=r->hit==77?C1AF14_SOLID:r->hit==2046?0:C1AF14_SENTIENT;
  }
  r->goalKnown=1;r->inRange=!!(n&16);
  if(n&32)r->link=(C1AF14Link){2,1};
  r->category=n&32?7:1;
  C1PFSetShort(p,0x38a,n&64?81:2047);
  C1PFSetFloat(p,0x3ac,9.83f);C1PFSetFloat(p,0x3b0,0.001f);
  C1PFSetWord(p,0x3b8,16);
  memcpy(out,p,sizeof(p));
  assert(C1AF14Scan(p,&v,&step));
  if(step.classified<0)status=C1AD14Try(out,p,&v,&step,r->trBase,held&&(n&4)?500:action[n&3],trace,probe,&s);
  pair=step.links[0].driver;
  assert((!pair&&!step.links[0].blocker)||(pair==1&&step.links[0].blocker==2));
  C1AF14WriteTail(out,&step);
  assert(status&&step.classified>=0);
  row[0]=step.classified;row[1]=step.timeout;row[2]=step.deadline;
  row[3]=pair;row[4]=pair;row[5]=s.probe;
  assert(fwrite(row,1,sizeof(row),results)==sizeof(row));
  if(linked){
   int has=!!step.contact;
   assert(!has||step.contact==2);
   assert(fwrite(&has,sizeof(has),1,results)==1);
  }else assert(!step.contact);
  assert(fwrite(out,1,sizeof(out),results)==sizeof(out));
 }
 assert(!fclose(results));
}
/* GAME 53500 with an Actor yielding to a third Sentient. Both
 * references are separate from the short at path+38A. */
static void chainedDetours(void){
 static const int category[4]={7,1,7,3},op[4]={0,214,215,100};
 static const int mode[4]={100,211,214,215},cursor[4]={0,1,-1,2};
 static const float d[8]={33.5f,37.4998f,37.5f,59,60,63,79,29};
 int inherited=0,local=0;
 FILE *f=fopen("chain.bin","wb");
 assert(f);
 for(int i=0;i<16384;++i){
  C1AF14Frame v;
  C1AF14Stage step;
  unsigned char p[C1PF_BYTES],out[C1PF_BYTES];
  Scene s={i&8192?0:7};
  setup(p,&v);
  C1AF14Member *r=v.members+1;
  v.category=i&4?7:1;v.goal[0]=i&8?32.f:-110.f;v.inRange=0;
  v.goalRadius=50;v.personalSpace=40;v.timeout=6500;v.deadline=6450;
  v.members[0].state=4;
  if(i&8192){v.members[0].link=(C1AF14Link){1,2};v.empty778=0;}
  v.members[2]=v.members[0];v.members[2].slot=82;
  v.members[2].trBase[0]=2000;v.members[2].link=(C1AF14Link){0};
  r->trBase[0]=d[(i*37>>7)&7];r->goalKnown=1;r->inRange=!!(i&16);
  r->link=(C1AF14Link){2,3};r->until=6900;r->state=4;
  r->action=op[(i>>9)&3];r->category=category[(i>>6)&3];
  C1PFSetShort(p,0x384,cursor[(i>>11)&3]);C1PFSetShort(p,0x38a,81);
  C1PFSetFloat(p,0x3ac,(i*11>>4)&1?65.f:9.83f);C1PFSetFloat(p,0x3b0,(i*23>>5)&1?140.f:.001f);
  C1PFSetWord(p,0x3b8,16+((i*17>>6)&3));
  memcpy(out,p,sizeof(p));
  assert(C1AF14Scan(p,&v,&step));
  if(step.classified<0)assert(C1AD14Try(out,p,&v,&step,r->trBase,mode[i&3],trace,probe,&s));
  C1AF14WriteTail(out,&step);
  int row[]={step.classified,step.timeout,step.deadline,step.links[0].driver,
             step.links[0].blocker,s.probe,step.links[1].driver,step.links[1].blocker};
  inherited+=row[3]==2;local+=row[3]==1;
  assert(fwrite(row,1,sizeof(row),f)==sizeof(row)&&fwrite(out,1,sizeof(out),f)==sizeof(out));
 }
 assert(!fclose(f));
 printf("chains %d inherited, %d direct waits\n",inherited,local);
}
/* Combined GAME 53500 and 52A30. Match reference bytes on both
 * edges of a clock interval with blocked movement in each direction. */
static void clockDetours(void){
 static const int cat[]={1,3,7,0},state[]={4,9,10,2},op[]={0,214,215,100};
 static const int mode[]={100,211,214,215},cursor[]={0,1,-1,0},now[]={7999,8000,8499,8500};
 static const float d[]={33.5f,37.4998f,37.5f,59,60,63,79,29};
 int retired=0;
 FILE *f=fopen("clock.bin","wb");
 assert(f);
 for(int i=0;i<65536;i++){
  C1AF14Frame v;
  C1AF14Stage step;
  unsigned char p[C1PF_BYTES],out[C1PF_BYTES];
  Scene s={7};
  setup(p,&v);
  C1AF14Member *r=v.members+1;
  v.category=i&4?7:1;v.now=now[i>>14];v.goal[0]=-110;v.inRange=0;
  v.goalRadius=50;v.personalSpace=40;v.timeout=6500;v.deadline=6450;
  r->trBase[0]=d[(i*37>>7)&7];r->goalKnown=1;r->inRange=!!(i&16);
  if(i&32)r->link=(C1AF14Link){2,1};
  r->category=cat[(i>>6)&3];r->state=state[(i>>8)&3];r->action=op[(i>>10)&3];
  C1PFSetShort(p,0x384,cursor[(i>>12)&3]);C1PFSetShort(p,0x38a,81);
  C1PFSetFloat(p,0x3ac,(i*11>>4)&1?65.f:9.83f);C1PFSetFloat(p,0x3b0,(i*23>>5)&1?140.f:.001f);
  C1PFSetWord(p,0x3b8,16+((i*17>>6)&1));
  memcpy(out,p,sizeof(p));
  assert(C1AF14Scan(p,&v,&step));
  if(step.classified<0)assert(C1AD14Try(out,p,&v,&step,r->trBase,mode[i&3],trace,probe,&s));
  if(step.retire){
   assert(!step.deadline&&step.store774&&step.classified==1&&step.store770);
   assert(step.timeout==v.now+500&&step.pairedStop+step.peerDelay==1);
   assert(C1PFRetire(out,out,v.origin));C1PFSetWord(out,0x380,0);
   ++retired;
  }
  C1AF14WriteTail(out,&step);
  int row[]={step.classified,step.timeout,step.deadline,step.links[0].driver==1,
             step.links[0].blocker==2,s.probe};
  assert(fwrite(row,1,sizeof(row),f)==sizeof(row)&&fwrite(out,1,sizeof(out),f)==sizeof(out));
 }
 assert(!fclose(f));
 printf("clock: %d retired prefixes at the blocked bend\n",retired);
}
static void chainTiming(void){
 C1AF14Frame v;
 C1AF14Stage step,before;
 unsigned char p[C1PF_BYTES];
 setup(p,&v);
 v.members[2]=v.members[0];v.members[2].slot=82;
 v.members[3]=v.members[0];v.members[3].slot=83;
 v.members[0].link=(C1AF14Link){2,3};v.empty778=0;v.timeout=7000;
 v.members[1].link=(C1AF14Link){3,4};
 v.members[2].link=(C1AF14Link){3,4};
 for(int i=0;i<4;i++)v.members[i].category=1;
 for(int k=0;k<2;k++){
  v.members[2].until=6500;v.members[2].scheduled=k?6500:6600;
  for(v.now=6499;v.now<=6550;v.now++){
   int active=v.now<(k?6550:6500);
   assert(C1AF14Scan(p,&v,&step)&&step.classified==1&&step.timeout==7000);
   assert(step.links[0].driver==active*3&&step.links[0].blocker==active*4);
   assert(step.links[1].driver==3&&step.links[2].driver==3);
  }
 }
 v.now=6499;
 v.members[2].link.blocker=1;
 assert(C1AF14Scan(p,&v,&step)&&!step.links[0].driver&&!step.links[0].blocker);
 v.members[2].link=(C1AF14Link){0};
 assert(C1AF14Scan(p,&v,&step)&&!step.links[0].driver&&!step.links[0].blocker);
 v.members[2].link=(C1AF14Link){2,4};
 before=step;assert(!C1AF14Scan(p,&v,&step)&&!memcmp(&step,&before,sizeof(step)));
 v.members[2].link=(C1AF14Link){3,4};v.category=3;
 assert(C1AF14Scan(p,&v,&step)&&!step.links[0].driver&&!step.links[0].blocker);
 v.category=7;v.members[0].link=(C1AF14Link){1,3};
 assert(C1AF14Scan(p,&v,&step)&&step.links[0].driver==1&&step.links[0].blocker==3);
 puts("PASS 104 root times, direct hold, reverse target, missing root, category and cycle");
}
int main(void){
 clockDetours();
 chainTiming();
 chainedDetours();
 combatDetours(0);
 combatDetours(1);
 combatDetours(2);
 combatDetours(3);
 combatDetours(4);
 {
  C1AF14Frame v;C1AF14Stage step;unsigned char p[C1PF_BYTES];
  setup(p,&v);v.inRange=0;
  C1AF14Member *r=v.members+1;
  r->trBase[0]=29;r->hit=80;r->plane=C1AF14_SENTIENT;
  v.members[2]=*r;v.members[2].trBase[0]=22;v.members[2].slot=82;
  assert(C1AF14Scan(p,&v,&step)&&step.contact==2&&step.nearIndex==2);
  r->delta[0]=4;
  assert(C1AF14Scan(p,&v,&step)&&step.contact==2&&step.nearIndex==2);
  r->plane=C1AF14_SOLID;
  assert(C1AF14Scan(p,&v,&step)&&step.contact==3&&step.nearIndex==2);
  v.members[2].trBase[0]=30;
  assert(C1AF14Scan(p,&v,&step)&&!step.contact);
  puts("PASS physical contact survives a different nearest peer and a rejected velocity");
 }
 for(int k=0;k<8;k++){
  C1AF14Frame v;C1AF14Stage step;
  unsigned char p[C1PF_BYTES],out[C1PF_BYTES];
  float origin[3]={k&1?60.f:59.99f,0,0};
  Scene scene={0};
  setup(p,&v);v.members[1].trBase[0]=124;v.inRange=0;
  v.category=k&2?7:1;v.deadline=k&4?7300:6450;
  C1PFSetShort(p,0x384,-2);C1PFSetShort(p,0x38a,81);
  assert(!C1AF14Scan(p,&v,&step));
  C1PFSetShort(p,0x384,-1);
  assert(C1AF14Scan(p,&v,&step)&&step.classified==-1&&!step.nearKind);
  assert(C1AD14Try(out,p,&v,&step,origin,100,trace,probe,&scene));
  assert(step.classified==(k==3)&&step.tail==((k&1)?2047:81));
  assert(C1PFShort(out,0x384)==((k&1)?0:-1)&&!scene.probe);
  assert(step.deadline==((k&1)&&k!=3?0:v.deadline));
  assert(C1PFShort(p,0x384)==-1&&C1PFShort(p,0x38a)==81);
 }
 puts("PASS negative contact cursor retained at 59.99 and released at 60, invalid -2 rejected");
 {
  C1AF14Member r={0};
  for(int hit=0;hit<=2048;hit++){
   r.hit=hit;
   assert(C1AF14PossibleContact(&r,899.999f)==(hit!=2046&&hit!=2047));
   assert(!C1AF14PossibleContact(&r,900));
  }
 }
 unsigned char p[C1PF_BYTES],out[C1PF_BYTES],old[C1PF_BYTES],before[C1PF_BYTES];
 C1AF14Frame v;
 C1AF14Stage step,saved;
 Scene scene={0};
 int i,legs,queries;
 owners();
 falling();
 /* A stopped actor checks both sides again after +770. Only the
  * retained blocker may consume the previous +774 deadline. */
 {
  static const float d[]={37.5f,45,64.25f,85};
  int n,resumed=0,rejoined=0,waiting=0,delayed=0,paired=0;
  for(n=0;n<4096;n++){
   C1AF14Member *r=v.members+1;
   int same=n&1,live=(n>>1)&1,policy=(n>>2)&3;
   int back=(n>>4)&1,range=(n>>5)&1,deadline;
   Scene test={(int[]){0,1,3,3}[policy]};
   setup(p,&v);
   v.category=7;v.interval=96;v.inRange=(n>>6)&1;
   v.delta[0]=0;v.velocity[0]=0;v.timeout=v.now-50*((n>>7)&3);v.deadline=v.now+(live?500:-50);
   r->goalKnown=1;r->link=(C1AF14Link){2*back,back};r->inRange=range;r->category=back?7:1;
   r->trBase[0]=d[(n>>9)&3];r->delta[0]=3.89f;r->delta[1]=-4.322f;
   C1PFSetFloat(p,0x3ac,n<2048?7.33f:46.25f);C1PFSetFloat(p,0x3b0,0.001f);
   C1PFSetWord(p,0x3b8,16);
   C1PFSetShort(p,0x38a,same?81:2047);
   memcpy(old,p,sizeof(p));memset(out,0xa5,sizeof(out));memcpy(before,out,sizeof(out));
   assert(C1AF14Scan(p,&v,&step)&&step.classified==-1&&step.nearIndex==1);
   saved=step;
   if(!same||!live){
    Scene failed={0,0,0,1};
    assert(!C1AD14Try(out,p,&v,&step,r->trBase,500,trace,probe,&failed));
    assert(!memcmp(out,before,sizeof(out))&&!memcmp(&step,&saved,sizeof(step)));
   }
   assert(C1AD14Try(out,p,&v,&step,r->trBase,500,trace,probe,&test));
   assert(!memcmp(old,p,sizeof(p))&&step.tail==81&&C1PFShort(out,0x38a)==81);
   assert(step.clearPairs==2&&!step.opposing&&step.store6fe==!same);
   deadline=same?v.deadline:0;
   if(same&&live){
    assert(!step.classified&&!test.world&&!test.probe&&!memcmp(out,p,sizeof(p)));
    assert(!step.store774&&!step.store770&&step.deadline==deadline&&step.timeout==v.timeout);
    assert(!step.pairedStop&&!step.peerDelay&&!C1AF14KeepsPath(&v,&step));
    resumed++;
    continue;
   }
   assert(step.classified==1&&test.probe>0);
   if(policy<2||(range&&back)){
    assert(!step.store770&&step.timeout==v.timeout&&step.store774&&step.deadline==7500);
    assert(!step.pairedStop&&!step.peerDelay&&C1AF14KeepsPath(&v,&step));
    if(policy<2){
     assert(C1PFShort(out,0x380)==4&&C1PFShort(out,0x384)==2&&test.world);
     assert(C1PFFloat(out,0x3cc)==(policy?37.5f:-37.5f));
     rejoined++;
    }else{
     assert(C1PFShort(out,0x380)==3&&!test.world);waiting++;
    }
   }else{
    assert(step.store770&&step.timeout==7000&&step.deadline==deadline&&step.store774==!same);
    assert(C1PFShort(out,0x380)==3&&!test.world&&step.pairedStop==!back&&step.peerDelay==back);
    assert(C1AF14KeepsPath(&v,&step)==back);
    if(back)delayed++;
    else paired++;
   }
  }
  assert(resumed==1024&&rejoined==1536&&waiting==384&&delayed==384&&paired==768);
  printf("PASS travel pause resume=%d side=%d peer=%d delay=%d paired=%d\n",
   resumed,rejoined,waiting,delayed,paired);
 }
 /* A follower uses the ordinary gait with the detour result. The route
  * still ends at the original formation point, at either gait. */
 {
  C1AG14Input in={0};
  C1AG14Result gait;
  Scene along={0};
  setup(p,&v);memcpy(old,p,sizeof(p));
  assert(C1AF14Scan(p,&v,&step)&&step.classified==-1);
  assert(C1AD14Try(out,p,&v,&step,v.members[1].trBase,1,trace,probe,&along));
  assert(step.classified==0&&step.tail==81&&step.deadline==7500&&along.probe);
  assert(!memcmp(p,old,sizeof(p))&&!memcmp(out+0x38c,p+0x38c,12));
  assert(C1PFShort(out,0x380)==4&&C1PFShort(out,0x384)==2);
  in.now=v.now;in.classified=step.classified;in.inRange=1;in.walkdist=30;
  assert(C1AG14Decide(out,&in,&gait)&&gait.action==C1AG14_RUN&&gait.cell0120==4);
  in.walkdist=400;
  assert(C1AG14Decide(out,&in,&gait)&&gait.action==C1AG14_WALK&&gait.cell0120==4);
 }
 setup(p,&v);memcpy(old,p,sizeof(p));
 assert(run(out,p,&v,&step,&scene));
 assert(!memcmp(old,p,sizeof(p))&&step.classified==0&&step.tail==81&&step.deadline==7500);

 assert(C1PFShort(out,0x380)==4&&C1PFShort(out,0x384)==2&&C1PFShort(out,0x38a)==81);
 assert(C1PFFloat(out,0x3c8)==25.5&&C1PFFloat(out,0x3cc)==-37.5);
 legs=scene.probe;queries=scene.world;
 assert(legs==4&&queries==8);
 memset(out,0x5a,sizeof(out));memcpy(before,out,sizeof(out));
 assert(C1AF14Scan(p,&v,&saved));
 for(i=1;i<=legs+queries;i++){
  scene=(Scene){0};if(i<=legs)scene.fail=i;else scene.invalid=i-legs;
  assert(!run(out,p,&v,&step,&scene));
  assert(!memcmp(old,p,sizeof(p))&&!memcmp(out,before,sizeof(out))&&!memcmp(&step,&saved,sizeof(step)));
 }
 scene=(Scene){1};
 assert(run(out,p,&v,&step,&scene)&&step.deadline==7500&&C1PFFloat(out,0x3cc)==37.5);
 scene=(Scene){3};
 assert(run(out,p,&v,&step,&scene)&&scene.probe==2&&!scene.world&&step.deadline==0);
 C1PFSetShort(old,0x38a,81);assert(!memcmp(out,old,sizeof(out)));
 scene=(Scene){0};v.deadline=7500;
 assert(run(out,old,&v,&step,&scene)&&!scene.probe&&!scene.world&&step.deadline==7500);
 assert(!memcmp(old,out,sizeof(out)));
 v.members[2]=v.members[1];v.members[2].slot=82;v.members[2].trBase[0]=52;
 assert(C1AF14Scan(p,&v,&step)&&step.nearIndex==2);
 v.members[2].trBase[0]=63;
 assert(C1AF14Scan(p,&v,&step)&&step.nearIndex==1);
 v.members[2].kind=C1AF14_FREE;
 C1PFSetShort(old,0x384,2);v.members[1].trBase[0]=-59;
 assert(run(out,old,&v,&step,&scene)&&step.tail==81&&step.deadline==7500&&!scene.probe);
 v.members[1].trBase[0]=-60;
 assert(run(out,old,&v,&step,&scene)&&step.tail==2047&&!step.deadline&&!scene.probe);
 /* A short lookahead can still leave enough room for both side legs.
  * With both sides blocked the caller retains the original path. */
 setup(p,&v);
 C1PFSetFloat(p,0x3ac,12.7f);C1PFSetFloat(p,0x3b0,0.001f);
 C1PFSetWord(p,0x3b8,16);
 for(i=0;i<2;++i){
  v.members[1].trBase[0]=i?37.5f:63;
  scene=(Scene){0};
  assert(run(out,p,&v,&step,&scene)&&step.tail==81&&step.deadline==7500);
  assert(C1PFShort(out,0x384)==2&&scene.probe==4&&scene.world==8);
  scene=(Scene){3};
  assert(run(out,p,&v,&step,&scene)&&step.tail==81&&!step.deadline&&scene.probe==2);
  memcpy(old,p,sizeof(old));C1PFSetShort(old,0x38a,81);
  assert(!memcmp(old,out,sizeof(out)));
 }
 /* Both legs blocked away from the destination. Check the retry,
  * travel pause and the peer's existing right of way independently. */
 {
  static const float d[]={30,31,33,35.296f,37,37.4998f,37.5f,38};
  int n,paired=0,delayed=0,continued=0,waiting=0;
  for(n=0;n<1024;n++){
   int cat=(n&1)?7:1,back=(n>>1)&1,same=(n>>2)&1,live=(n>>3)&1;
   C1AF14Member *r=v.members+1;
   Scene both={7};
   setup(p,&v);
   v.category=cat;v.inRange=(n>>4)&1;v.goal[0]=-110;
   if(cat==7)v.delta[0]=v.velocity[0]=0;
   r->goalKnown=1;r->link=(C1AF14Link){2*back,back};r->inRange=(n>>5)&1;r->category=back?7:1;
   r->trBase[0]=d[(n>>6)&7];
   v.deadline=live?7300:6450;
   C1PFSetShort(p,0x38a,same?81:2047);
   C1PFSetFloat(p,0x3ac,n<512?4.91f:59.99f);C1PFSetFloat(p,0x3b0,0.001f);
   C1PFSetWord(p,0x3b8,16);
   memcpy(old,p,sizeof(p));memset(out,0xa5,sizeof(out));memcpy(before,out,sizeof(out));
   assert(C1AF14Scan(p,&v,&step)&&step.classified==-1&&step.nearIndex==1);
   if(!(same&&live)&&r->trBase[0]<37.5f){
    int j;
    saved=step;
    for(j=1;j<=3;j++){
     Scene failed={7,0,0,j};
     assert(!C1AD14Try(out,p,&v,&step,r->trBase,500,trace,probe,&failed));
     assert(!memcmp(&step,&saved,sizeof(saved))&&!memcmp(out,before,sizeof(out)));
    }
    for(j=214;j<=215;j++){
     Scene combat={7};
     C1AF14Stage attempt=saved;
     assert(C1AD14Try(out,p,&v,&attempt,r->trBase,j,trace,probe,&combat));
     assert(attempt.classified==(cat==7)&&attempt.deadline==7500&&attempt.store774);
     assert(!attempt.pairedStop&&!attempt.peerDelay&&!attempt.store770&&combat.probe==3);
     assert(C1AF14KeepsPath(&v,&attempt)==(cat==7));
    }
   }
   assert(C1AD14Try(out,p,&v,&step,r->trBase,500,trace,probe,&both));
   assert(!memcmp(old,p,sizeof(p))&&step.tail==81&&step.store6fe==!same&&step.clearPairs==2);
   C1PFSetShort(old,0x38a,81);assert(!memcmp(old,out,sizeof(out)));
   if(same&&live){
    assert(!step.classified&&!both.probe&&!step.store770&&!step.store774&&step.deadline==7300);
    continued++;
   }else if(r->trBase[0]<37.5f&&back&&r->inRange){
    assert(both.probe==3&&!both.world&&step.classified==(cat==7));
    assert(!step.store770&&!step.pairedStop&&!step.peerDelay&&step.store774&&step.deadline==7500);
    assert(C1AF14KeepsPath(&v,&step)==(cat==7));
    waiting++;
   }else if(r->trBase[0]<37.5f){
    assert(both.probe==3&&!both.world&&step.classified==1&&step.store770&&step.timeout==7000);
    assert(step.store774==!same&&step.deadline==(same?6450:0));
    assert(step.pairedStop==!back&&step.peerDelay==back&&C1AF14KeepsPath(&v,&step)==back);
    if(back)delayed++;
    else paired++;
   }else{
    assert(both.probe==2&&!both.world&&step.classified==(cat==7));
    assert(step.pairedStop==(cat==7&&!back)&&step.peerDelay==(cat==7&&back&&!r->inRange));
   }
  }
  assert(paired==288&&delayed==144&&waiting==144&&continued==256);
  printf("PASS blocked approach paired=%d peer-held=%d retry=%d live-retry=%d\n",paired,delayed,waiting,continued);
 }
 /* The selected peer can cross the 37.5 boundary during a live
  * retry. A stationary peer at the owner's goal needs a paired stop.
  * A stop has a separate timeout and does not issue a fresh trace. */
 {
  int retry=0,yield=0;
  setup(p,&v);
  C1PFSetFloat(p,0x3ac,12.7f);C1PFSetFloat(p,0x3b0,0.001f);
  C1PFSetWord(p,0x3b8,16);
  /* For each offset, the eight nibbles give the four occupied
   * distances for each radius pair, before height and arrival. */
  static const unsigned occupied[8]={0x44444444u,0x77777777u,0x77777007u,0x77007000u,
                                     0u,0x77777777u,0x70007000u,0x55555555u};
  static const float limits[8][2]={{50,40},{20,40},{10,9},{56,82},{40,120},{110,40},{48,41},{80,80}};
  static const float off[8][2]={{-18,0},{0,0},{30,0},{40,0},{-35,0},{7,3},{41,0},{-16,0}};
  static const float dz[8]={0,80,-80,79.8f,-79.75f,0,32,1};
  static const float d[4]={35.731f,32,37.4998f,37.5f};
  C1AF14Member*r=v.members+1;
  C1PFSetShort(p,0x38a,81);C1PFSetShort(p,0x384,2);
  v.deadline=7300;
  scene=(Scene){0};memcpy(old,p,sizeof(p));
  memset(out,0xa5,sizeof(out));memcpy(before,out,sizeof(out));
  r->trBase[0]=35.73f;
  assert(!run(out,p,&v,&step,&scene)&&!memcmp(out,before,sizeof(out)));
  r->goalKnown=1;
  for(i=0;i<4096;i++){
   const int a=(i/8)%8,b=(i/64)%8;
   float x=(float)(-1069.25867f+d[(i/2)%4]);
   float y=4818.92383f;
   int mustYield;
   r->trBase[0]=x-(-1069.25867f);r->inRange=i&1;
   v.goal[0]=(float)(x+off[b][0])-(-1069.25867f);
   v.goal[1]=(float)(y+off[b][1])-y;
   v.goal[2]=(float)(-23.875f+dz[i/512])+23.875f;
   v.goalRadius=limits[a][0];v.personalSpace=limits[a][1];
   assert(C1AF14Scan(p,&v,&saved)&&saved.classified==-1);
   mustYield=(i&1)&&i/512!=1&&i/512!=2&&((occupied[b]>>((i/2)%32))&1u);
   assert(mustYield==(saved.nearSquared<1406.25f&&C1AD14YieldGoal(&v,r,r->trBase)==1));
   memcpy(out,before,sizeof(out));
   if(mustYield){
    assert(run(out,p,&v,&step,&scene)&&!memcmp(out,old,sizeof(out)));
    assert(step.classified==1&&step.pairedStop&&!step.retire&&step.nearIndex==1);
    assert(step.tail==81&&!step.store6fe&&step.store774&&!step.deadline);
    assert(step.store770&&step.timeout==7000&&!C1AF14KeepsPath(&v,&step));
    yield++;
   }else{
    assert(run(out,p,&v,&step,&scene)&&!memcmp(out,old,sizeof(out)));
    assert(step.tail==81&&!step.classified&&step.deadline==7300&&!step.store774&&!step.store770);
    retry++;
   }
   assert(!scene.probe&&!scene.world&&!memcmp(p,old,sizeof(p)));
  }
  assert(retry==3466&&yield==630);
  r->inRange=1;v.goalRadius=50;v.personalSpace=40;
  v.goal[0]=35;v.goal[1]=v.goal[2]=0;r->trBase[0]=35;
  assert(run(out,p,&v,&step,&scene)&&step.pairedStop);
  assert(C1AF14Scan(p,&v,&step));
  {float actual[3]={35,0,80};
   assert(C1AD14Try(out,p,&v,&step,actual,500,trace,probe,&scene));
   assert(!scene.probe&&!scene.world&&step.deadline==7300&&!memcmp(out,old,sizeof(out)));
  }
  v.goal[0]=NAN;
  assert(!run(out,p,&v,&step,&scene));
  v.goal[0]=35;r->category=7;r->link=(C1AF14Link){2,1};
  assert(run(out,p,&v,&step,&scene)&&!step.pairedStop&&!step.classified&&step.deadline==7300);
  r->link.blocker=37;assert(!C1AF14Scan(p,&v,&step));
  r->link=(C1AF14Link){0};
  v.now=INT32_MAX-499;memcpy(out,before,sizeof(out));
  assert(!run(out,p,&v,&step,&scene)&&!memcmp(out,before,sizeof(out)));
  v.now--;assert(run(out,p,&v,&step,&scene)&&step.timeout==INT32_MAX);
  v.now=6500;
  C1PFSetShort(p,0x38a,2047);
  assert(run(out,p,&v,&step,&scene)&&step.pairedStop&&step.store6fe&&step.tail==81);
  assert(!memcmp(out,old,sizeof(out)));
  {
   C1AG14Input in={0};C1AG14Result gait;
   in.now=v.now;in.classified=step.classified;in.inRange=1;in.walkdist=30;
   assert(!C1AG14Decide(out,&in,&gait));
   in.stationaryComplete=1;
   assert(C1AG14Decide(out,&in,&gait)&&gait.action==C1AG14_STOP&&gait.category==7&&gait.cell0120==4);
   v.timeout=step.timeout;v.deadline=step.deadline;v.category=7;
   for(i=1;i<500;i++){
    v.now=6500+i;
    assert(C1AF14Scan(out,&v,&step)&&C1AF14KeepsPath(&v,&step)&&!step.pairedStop&&step.timeout==7000);
   }
   v.now=7000;
   assert(run(out,old,&v,&step,&scene)&&step.pairedStop&&step.timeout==7500);
   /* At speed 80, 60 units still falls inside the short-look scan. */
   r->trBase[0]=-80;
   assert(run(out,old,&v,&step,&scene)&&C1AF14KeepsPath(&v,&step)&&step.tail==2047);
   assert(!scene.probe&&!scene.world);
  }
  printf("PASS short detour retained=%d paired-stop=%d independent live height and trajectory\n",retry,yield);
 }
 printf("PASS detour short=4 sides=2 blocked=1 nearest=2 retention=2 atomic-failures=%d\n",legs+queries);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        motion = (ROOT / "src/game/gsc_host/g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
        start = motion.index("static int ActorMapPlayerObstacle(")
        player = motion[start:motion.index("\n}", start) + 2]
        start = motion.index("static int ActorMapYieldActor(")
        end = motion.index("static int ActorMapMovementState(", start)
        detour = (ROOT / "src/game/gsc_host/g_cod1_actor_detour.inc").read_text(encoding="utf-8")
        registry = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_registry.inc").read_text(encoding="utf-8")
        a = detour.index("static int ActorMapDetourPeer(")
        b = detour.index("static int ActorMapDetourCurrent(", a)
        c = registry.index("static int ActorDeathLifetime(")
        d = registry.index("int G_Cod1BspLinkedOwner(", c)
        select = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_locomotion_select.inc").read_text("utf-8")
        held = select.index("static int ActorMapCriticalStopOwner(")
        critical = select[held:select.index("static int ActorMapStopShape(", held)]
        goals = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_goal.inc").read_text("utf-8")
        leases = goals[goals.index("static int ActorClockLease("):goals.index('#include "../g_cod1_actor_postinit_target.h"')]
        begin = select.index("static int ActorMapRetainedStop(")
        retained = select[begin:select.index("\n}", begin) + 2]
        may = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_may_move.inc").read_text("utf-8")
        hit = may[may.index("typedef struct {GscEntityRef"):may.index("/* 67A50")]
        case = FIXTURE.replace("/* YIELD_DECISION */", "\n".join(
            [player, critical, registry[c:d], leases, motion[start:end], retained, detour[a:b], hit]))
        (path / "detour.c").write_text(case, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        *flags, "detour.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "detour.exe"], cwd=path, check=True)
        clock = (path / "clock.bin").read_bytes()
        digest = hashlib.sha256(clock).hexdigest()
        if len(clock) != 65536 * 1008 or digest != "5e076be3c5dd470b39060ce030099f6a424d708db9d3662664cb4604072a119e":
            raise ValueError(f"clock decisions {len(clock)} bytes, SHA-256 {digest}")
        print("PASS 65536 blocked bends over clock edges and 4840 retired paths", digest)
        del clock
        chain = (path / "chain.bin").read_bytes()
        digest = hashlib.sha256(chain).hexdigest()
        if len(chain) != 16384 * 1016 or digest != "228771f1e77bade5c76ad3435f0fcaf38b6886f215aaa5c8f619673724eff1e3":
            raise ValueError(f"chained yield decisions {len(chain)} bytes, SHA-256 {digest}")
        print("PASS 16384 three-Actor decisions, 5287 inherited waits", digest)
        del chain
        near = (path / "near.bin").read_bytes()
        digest = hashlib.sha256(near).hexdigest()
        if len(near) != 32768 * 1012 or digest != "548fdb1097c9be527776fb65086034fda209ece28955184da215e1a2bf16473e":
            raise ValueError(f"near plane decisions {len(near)} bytes, SHA-256 {digest}")
        print("PASS 32768 typed hit decisions including 6144 new physical contacts", digest)
        del near
        cursor = (path / "cursor.bin").read_bytes()
        digest = hashlib.sha256(cursor).hexdigest()
        if len(cursor) != 32768 * 1008 or digest != "d57d19940918e243459b6cad8d4c74bcd66548c1f2b68c3f7d68b38cba294bf1":
            raise ValueError(f"contact cursor decisions {len(cursor)} bytes, SHA-256 {digest}")
        print("PASS 32768 negative cursors after physical contact", digest)
        del cursor
        held = (path / "held.bin").read_bytes()
        digest = hashlib.sha256(held).hexdigest()
        if len(held) != 32768 * 1008 or digest != "05a77edfd181622be00230c8b1fab17efae028f633f951fde51c2673a0b8dc4c":
            raise ValueError(f"prior pose path decisions {len(held)} bytes, SHA-256 {digest}")
        print("PASS 32768 prior categories 2, 3, 4 through actions 100, 211, 214, 215, 500", digest)
        del held
        wall = (path / "world.bin").read_bytes()
        digest = hashlib.sha256(wall).hexdigest()
        if len(wall) != 32768 * 1008 or digest != "b683f6634c1412e616189a1d857bea5aec283f334d1e080a20a56a3f8d3eee19":
            raise ValueError(f"close WORLD hit decisions {len(wall)} bytes, SHA-256 {digest}")
        print("PASS 32768 close WORLD hits with retained combat paths and retry clocks", digest)
        result = (path / "combat.bin").read_bytes()
        digest = hashlib.sha256(result).hexdigest()
        if len(result) != 32768 * 1008 or digest != "38db2c0ada73acfd73fbe536034bd42a08753a6a0dffe31d3222305842a432ed":
            raise ValueError(f"combat path decisions {len(result)} bytes, SHA-256 {digest}")
        print("PASS 32768 combat detours and retained waits, actions 100, 211, 214, 215", digest)


if __name__ == "__main__":
    main()
