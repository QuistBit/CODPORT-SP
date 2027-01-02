"""Exercise physical neighbour selection, held leases and two-way release."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "bg_cod1_actor_stop14.h"
#include "bg_cod1_actor_gait14.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"

enum {COD1_ACTOR_CAPACITY=32,COD1_SENTIENT_CAPACITY=36,ENTITYNUM_WORLD=2046,
      COD1_ACTOR_LEASE_ACTOR=1,COD1_ACTOR_LEASE_PLAYER=2};
typedef struct {unsigned epoch,slot,generation;} GscEntityRef;
typedef struct {GscEntityRef entity;unsigned actorIndex,sentientIndex,kind,serial;} cod1ActorLease_t;
typedef struct {GscEntityRef ref;} C1ContactOwner;
typedef struct {
 int activation,travel,chain,alive,positionPostinit;
 uint64_t pathGraphReceipt,goalGraphReceipt,positionAssignment;
 struct {int currentStack[2],currentTop;unsigned claimedNode40;}turretMount;
 int rawGoalCell078f;
 struct {uint64_t assignment;int assigned;struct {unsigned index;}node;} goal;
 unsigned serial,sentientIndex;
 GscEntityRef owner;
 struct {int active;uint64_t receipt;int coverRoot;GscEntityRef enemy;}combat;
 struct {
  struct {unsigned cell0134,cell025c;}allocation;
  unsigned lifeWords[64];
  unsigned char pathWords[C1PF_BYTES];
 }defaults;
 struct {C1ContactOwner hit;}contacts;
 struct {cod1ActorLease_t contact;int timeout,source,singleWait,category,kind;uint64_t frame,goal;}mapPath;
 struct {int requestedCategory260,timer28,timer2c,timer34,currentSource;}scriptedController;
} cod1ActorRecord_t;
typedef struct {cod1ActorLease_t lease;struct {int node0040;}rawGoal;} Sentient;
typedef struct {float position[3];int kind;} C1AC14Node;
static int C1AC14ReacquireNode(const C1AC14Node*n){return n->kind==13;}
static cod1ActorRecord_t cod1Actors[32];
static Sentient cod1Sentients[36];
static unsigned cod1SentientByEntity[2048];
typedef struct {cod1ActorLease_t lease;uint64_t runtime,catalog;} C1GARecord;
typedef struct {cod1ActorLease_t lease;uint64_t runtime,catalog;int knownAngle,known144,cell0144,tick;} C1AIRecord;
static C1GARecord cod1GenericActors[32];
static C1AIRecord cod1ActorImmediate[32];
typedef struct {
 struct {float currentOrigin[3];int linked;}r;
 struct {int number;}s;
 int inuse,*client;
} gentity_t;
static gentity_t g_entities[2048];
static struct {int*clients;int time;} level;
static struct {int program;unsigned epoch;}cod1GenericMapOwner={1,1};
static int cod1ActorByEntity[2048],client,connected;
static struct {int integer;}g_debugMove;
static C1AC14Node claim;
static int claimKnown;
#define G_Printf(...) ((void)0)

static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 if(!l->serial||l->sentientIndex>=36||l->entity.slot>=2046||
    cod1SentientByEntity[l->entity.slot]!=l->sentientIndex+1||
    memcmp(l,&cod1Sentients[l->sentientIndex].lease,sizeof(*l)))return 0;
 return l->kind==COD1_ACTOR_LEASE_PLAYER?!l->entity.slot:
   l->actorIndex<32&&cod1Actors[l->actorIndex].activation>=0&&
   cod1Actors[l->actorIndex].serial==l->serial&&ActorRefEqual(&cod1Actors[l->actorIndex].owner,&l->entity);
}
static int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*r,unsigned serial){
 return connected&&serial==301&&ActorRefEqual(r,&cod1Sentients[0].lease.entity);
}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*out){
 unsigned slot=(unsigned)(e-g_entities);
 if(slot>=2046||!e->inuse||!cod1SentientByEntity[slot])return 0;
 *out=cod1Sentients[cod1SentientByEntity[slot]-1].lease.entity;
 return 1;
}
static int ActorMapCoverTravel(const cod1ActorRecord_t*a){return a->combat.active&&a->travel&&a->turretMount.currentStack[0]==1;}
static int ActorMapCombatTravel(const cod1ActorRecord_t*a){return a->combat.active&&a->travel;}
static int ActorClaimRead(const cod1ActorLease_t*l,int now,C1AC14Node*out){
 if(!ActorLeaseValid(l)||now!=100||!claimKnown)return 0;
 *out=claim;return 1;
}
static int ActorPerceptionMemberLease(const Sentient*s,cod1ActorLease_t*l){
 if(!ActorLeaseValid(&s->lease))return 0;
 *l=s->lease;return 1;
}
static int ActorContactCurrent(unsigned hit,const C1ContactOwner*owner){
 return hit==2047||hit==2046||(hit<2046&&owner->ref.slot==hit&&owner->ref.epoch==1&&owner->ref.generation==4);
}
static int SentientLeaseForEntity(const GscEntityRef*ref,cod1ActorLease_t*l){
 unsigned n=cod1SentientByEntity[ref->slot];
 if(!n||n>36||!ActorRefEqual(ref,&cod1Sentients[n-1].lease.entity))return 0;
 return ActorPerceptionMemberLease(cod1Sentients+n-1,l);
}
static int ActorMapYieldState(const cod1ActorRecord_t*a){return a->chain;}
#define ActorMapSearchContact(a) 0
static int resumeOwner;
#define ActorMapResumingContact(l,a) (resumeOwner)
static int displaced;
#define ActorMapDisplacedSearch(a) (displaced)
static int ActorMapCombatRoot(const cod1ActorRecord_t*a){
 return !displaced&&a->alive&&a->combat.active&&a->combat.receipt==12&&!a->travel&&a->scriptedController.timer28!=214;
}
static int ActorGoalLease(const GscEntityRef*ref,cod1ActorLease_t*l){
 if(ref->slot>=2046||!cod1SentientByEntity[ref->slot])return 0;
 *l=cod1Sentients[cod1SentientByEntity[ref->slot]-1].lease;
 return ActorRefEqual(ref,&l->entity)&&ActorLeaseValid(l);
}
/* Only the lifetime and stack providers are fixture inputs. The
 * neighbour leases, dispatch and movement admission run the host code. */
static int reactionOwned;
static int ActorDeathLifetime(const cod1ActorRecord_t*a){return reactionOwned&&!a->alive;}
static int ActorMapPainCurrent(const cod1ActorRecord_t*a){
 return a->alive&&a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==7;
}
static int ActorMapPainStack(const cod1ActorRecord_t*a){return reactionOwned&&ActorMapPainCurrent(a);}
static int ActorMapStopDelay(const cod1ActorRecord_t*a,int now){assert(0);return 0;}
static int ActorCustomPositionWait(const cod1ActorRecord_t*a,int now){assert(0);return 0;}
/* actual code */

static cod1ActorLease_t bind(unsigned i,unsigned s,unsigned slot,float x){
 cod1ActorLease_t l={{1,slot,4},i,s,COD1_ACTOR_LEASE_ACTOR,500+s};
 cod1ActorRecord_t*a=cod1Actors+i;
 a->activation=0;a->alive=1;a->owner=l.entity;a->serial=l.serial;a->sentientIndex=s;
 a->combat.active=a->travel=1;a->defaults.lifeWords[(0x35c-0x26c)/4]=2047;
 a->defaults.allocation.cell025c=7;
 cod1SentientByEntity[slot]=s+1;cod1Sentients[s].lease=l;
 g_entities[slot].r.currentOrigin[0]=x;
 return l;
}
static void touch(cod1ActorRecord_t*a,unsigned hit){
 a->defaults.lifeWords[(0x35c-0x26c)/4]=hit;
 a->contacts.hit.ref=(GscEntityRef){1,hit,4};
}
static int scan(const cod1ActorLease_t*self){
 cod1ActorLease_t contact={0};
 cod1ActorRecord_t before[32];
 memcpy(before,cod1Actors,sizeof(before));
 int ok=ActorMapStopScan(self,100,&contact);
 assert(!memcmp(before,cod1Actors,sizeof(before)));
 if(!ok){assert(!contact.serial);return -1;}
 if(!contact.serial)return 32;
 assert(ActorLeaseValid(&contact));return contact.kind==COD1_ACTOR_LEASE_PLAYER?33:(int)contact.actorIndex;
}
int main(void){
 for(unsigned i=0;i<32;i++)cod1Actors[i].activation=-1;
 const cod1ActorLease_t self=bind(18,3,121,0),first=bind(6,7,130,29),next=bind(9,1,120,-1);
 const cod1ActorLease_t player={{1,0,4},~0u,0,COD1_ACTOR_LEASE_PLAYER,301};
 cod1Sentients[0].lease=player;cod1SentientByEntity[0]=1;
 cod1ActorRecord_t*a=cod1Actors+18,*b=cod1Actors+6,*c=cod1Actors+9;
 float*x=g_entities[self.entity.slot].r.currentOrigin;
 unsigned char*p=a->defaults.pathWords;
 assert(scan(&self)==6&&!ActorMapStopScan(&self,100,NULL));
 {
  const cod1ActorRecord_t saved=*a;
  a->alive=1;a->travel=0;a->combat.receipt=12;
  a->defaults.allocation.cell025c=2;
  a->chain=1;a->mapPath.timeout=600;
  assert(!ActorMapContactState(a)&&!ActorMapRootPeerCurrent(a));
  a->mapPath.contact=first;
  assert(ActorMapRootPeerCurrent(a)&&ActorMapContactDispatch(&self,a,150));
  assert(a->mapPath.contact.serial==first.serial&&a->mapPath.timeout==600);
  cod1ActorRecord_t stale=*a;
  assert(!ActorMapRootPeerCurrent(&stale));
  ++a->mapPath.contact.serial;assert(!ActorMapRootPeerCurrent(a));--a->mapPath.contact.serial;
  a->mapPath.contact.entity.generation++;assert(!ActorMapContactDispatch(&self,a,150));
  a->mapPath.contact=first;
  b->mapPath.contact=self;
  x[0]=-8.5f;
  assert(ActorMapContactDispatch(&self,a,150)&&!a->mapPath.contact.serial&&!b->mapPath.contact.serial);
  assert(a->mapPath.timeout==600&&!a->scriptedController.requestedCategory260);
  *a=saved;x[0]=0;
  puts("PASS combat search carries the live peer until reciprocal release, independent of the paired deadline");
 }
 {
  const cod1ActorRecord_t saved=*a;
  a->alive=1;a->travel=0;a->combat.active=1;a->combat.receipt=7;
  a->scriptedController.timer28=202;a->turretMount.currentStack[0]=2;
  a->mapPath.contact=first;b->mapPath.contact=self;
  assert(!ActorMapContactHeld(&self,a));resumeOwner=1;
  assert(ActorMapContactDispatch(&self,a,150)&&a->mapPath.contact.serial==first.serial);
  ++a->mapPath.contact.entity.generation;
  assert(!ActorMapContactDispatch(&self,a,150));--a->mapPath.contact.entity.generation;
  x[0]=-8.5f;
  assert(ActorMapContactDispatch(&self,a,150)&&!a->mapPath.contact.serial&&!b->mapPath.contact.serial);
  *a=saved;x[0]=0;resumeOwner=0;
  puts("PASS resumed combat retains a near peer, rejects a stale allocation and releases a distant pair");
 }
 {
  char message[128],small[6];
  for(int n=-1;n<=25;n++){
   message[0]=0;
   assert(!ActorMapRouteFailure(&self,n,message,sizeof(message)));
   assert(strstr(message,"actor 121/4 route ")==message);
   if(n==3)assert(strstr(message,"gait or stationary scan"));
   if(n==17)assert(strstr(message,"contact dispatch"));
   if(n==21)assert(strstr(message,"combat exit"));
   if(n==22)assert(strstr(message,"traversal"));
   if(n==23)assert(strstr(message,"scripted combat resume"));
   if(n==24)assert(strstr(message,"custom resume"));
   if(n<0||n>24)assert(strstr(message,"unknown phase"));else assert(!strstr(message,"unknown phase"));
   memcpy(message,"script reason",14);
   assert(!ActorMapRouteFailure(&self,n,message,sizeof(message))&&!strcmp(message,"script reason"));
   memset(small,'x',sizeof(small));small[0]=0;
   assert(!ActorMapRouteFailure(&self,n,small,5)&&!small[4]&&small[5]=='x');
   assert(!ActorMapRouteFailure(&self,n,NULL,0));
  }
  puts("PASS 24 route phases, actor generation, preserved cause and bounded error buffers");
  cod1ActorRecord_t saved=*a;
  a->turretMount.currentStack[0]=4;a->combat.active=0;
  a->alive=a->positionPostinit=1;a->pathGraphReceipt=a->goalGraphReceipt=12;
  C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,3);C1PFSetShort(p,0x38a,2047);
  unsigned char before[C1PF_BYTES];memcpy(before,p,sizeof(before));
  assert(scan(&self)==6&&!ActorMapStopScan(&self,100,NULL));
  a->mapPath.contact=first;a->mapPath.timeout=150;
  {
   cod1ActorRecord_t ordinary=*a,valid;
   level.time=100;a->goal.assignment=8;a->travel=0;
   a->combat.active=1;a->combat.receipt=12;a->turretMount.currentStack[0]=2;
   a->scriptedController.timer28=214;a->scriptedController.timer2c=150;a->scriptedController.timer34=650;
   valid=*a;
   assert(ActorMapContactState(a)&&ActorMapContactHeld(&self,a)&&scan(&self)==6);
#define INVALID_START(field,value) do{a->field=(value);assert(!ActorMapContactState(a));*a=valid;}while(0)
   INVALID_START(alive,0);INVALID_START(turretMount.currentTop,1);INVALID_START(turretMount.currentStack[0],1);
   INVALID_START(scriptedController.timer28,202);INVALID_START(scriptedController.timer2c,151);
   INVALID_START(scriptedController.timer34,601);INVALID_START(rawGoalCell078f,1);
   INVALID_START(goal.assignment,0);INVALID_START(combat.receipt,11);INVALID_START(pathGraphReceipt,0);
   INVALID_START(goalGraphReceipt,0);
#undef INVALID_START
   C1PFSetShort(p,0x380,4);assert(!ActorMapContactState(a));*a=valid;
   C1PFSetShort(p,0x380,0);assert(!ActorMapContactState(a));*a=valid;
   C1PFSetShort(p,0x382,33);assert(!ActorMapContactState(a));*a=valid;
   level.time+=50;assert(!ActorMapContactState(a));level.time=100;
   a->mapPath.contact.serial++;assert(!ActorMapContactHeld(&self,a)&&scan(&self)<0);
   *a=valid;a->scriptedController.timer28=210;
   a->pathGraphReceipt=0;C1PFSetWord(p,0x380,0);
   a->mapPath.contact=(cod1ActorLease_t){0};
   assert(ActorMapContactState(a)&&scan(&self)==6);
   displaced=1;
   assert(!ActorMapCombatRoot(a)&&ActorMapContactState(a)&&scan(&self)==6);
   a->turretMount.currentTop=1;assert(scan(&self)<0);a->turretMount.currentTop=0;
   C1PFSetShort(p,0x382,3);assert(scan(&self)<0);C1PFSetShort(p,0x382,0);
   a->pathGraphReceipt=12;assert(scan(&self)<0);a->pathGraphReceipt=0;
   a->combat.receipt=11;assert(scan(&self)<0);a->combat.receipt=12;
   a->mapPath.contact=first;assert(scan(&self)==6);++a->mapPath.contact.serial;
   assert(scan(&self)<0);
   displaced=0;
   puts("PASS 210 search scan with fresh or retained peer and five invalid states");
   *a=ordinary;
   puts("PASS 214 contact during the first goal step and 16 rejected owners, paths or clocks");
  }
  {
   cod1ActorRecord_t ordinary=*a,valid;
   a->combat.receipt=12;a->goal.assigned=1;
   a->mapPath.goal=a->goal.assignment=17;a->mapPath.frame=10715;
   a->scriptedController.timer28=500;
   for(int source=1;source<=3;source++){
    a->scriptedController.currentSource=a->mapPath.source=source;
    assert(ActorMapContactHeld(&self,a)&&scan(&self)==6);
    a->mapPath.contact=(cod1ActorLease_t){0};
    assert(scan(&self)==6);a->mapPath.contact=first;
   }
   valid=*a;
#define BAD_ROUTE(field,value) do{a->field=(value);assert(!ActorMapContactState(a));*a=valid;}while(0)
   BAD_ROUTE(combat.receipt,11);BAD_ROUTE(combat.enemy.epoch,1);
   BAD_ROUTE(combat.coverRoot,8);BAD_ROUTE(turretMount.claimedNode40,4);
   BAD_ROUTE(turretMount.currentTop,1);BAD_ROUTE(scriptedController.timer28,215);
   BAD_ROUTE(scriptedController.currentSource,1);BAD_ROUTE(mapPath.source,4);
   BAD_ROUTE(mapPath.frame,0);BAD_ROUTE(mapPath.goal,16);
   BAD_ROUTE(goal.assigned,0);BAD_ROUTE(pathGraphReceipt,0);BAD_ROUTE(goalGraphReceipt,13);
   BAD_ROUTE(positionAssignment,17);
   a->goal.assigned=0;a->goal.node.index=0;
   a->positionAssignment=a->mapPath.goal=a->goal.assignment=18;
   a->scriptedController.currentSource=a->mapPath.source=2;
   assert(ActorMapContactHeld(&self,a)&&scan(&self)==6);
   valid=*a;
   BAD_ROUTE(positionAssignment,17);BAD_ROUTE(goal.node.index,3);BAD_ROUTE(mapPath.goal,17);
   C1PFSetWord(p,0x380,0);assert(!ActorMapContactState(a));
   a->pathGraphReceipt=0;a->mapPath.singleWait=1;a->mapPath.timeout=544550;
   a->mapPath.source=a->scriptedController.currentSource=3;a->mapPath.category=7;
   assert(ActorMapContactHeld(&self,a));
   valid=*a;
   BAD_ROUTE(mapPath.singleWait,0);BAD_ROUTE(mapPath.contact.serial,0);BAD_ROUTE(mapPath.kind,1);
   BAD_ROUTE(mapPath.category,1);BAD_ROUTE(mapPath.timeout,0);
   a->turretMount.currentTop=1;a->turretMount.currentStack[1]=8;
   assert(ActorMapContactHeld(&self,a));valid=*a;
   BAD_ROUTE(turretMount.currentTop,2);BAD_ROUTE(turretMount.currentStack[1],7);
   BAD_ROUTE(mapPath.contact.serial,0);BAD_ROUTE(mapPath.category,1);
   BAD_ROUTE(mapPath.kind,1);BAD_ROUTE(mapPath.timeout,0);
   a->mapPath.source=a->scriptedController.currentSource=2;
   assert(!ActorMapContactHeld(&self,a));
#undef BAD_ROUTE
   *a=ordinary;
   puts("PASS ordinary path contact with a previous cover query, STOP, RUN, WALK, fresh and held peers");
  }
  assert(ActorMapContactHeld(&self,a)&&ActorMapContactDispatch(&self,a,100));
  assert(a->mapPath.contact.serial==first.serial&&a->mapPath.timeout==150);
#define REFUSE(field,value) do{unsigned char raw[sizeof(field)];memcpy(raw,&(field),sizeof(field));(field)=(value);   assert(scan(&self)<0&&!ActorMapContactDispatch(&self,a,100));memcpy(&(field),raw,sizeof(field));assert(scan(&self)==6);}while(0)
  REFUSE(a->alive,0);REFUSE(a->positionPostinit,0);REFUSE(a->combat.receipt,11);
  REFUSE(a->turretMount.currentStack[0],3);REFUSE(a->goalGraphReceipt,13);
  REFUSE(a->pathGraphReceipt,0);REFUSE(a->mapPath.contact.serial,first.serial+1);
  REFUSE(a->mapPath.contact.entity.generation,3);REFUSE(a->mapPath.contact.kind,COD1_ACTOR_LEASE_PLAYER);
#undef REFUSE
  {
   static const float speed[]={0,.25f,-.5f,.75f,-.99999994f,1,-1.00001f,10};
   cod1ActorRecord_t moving=*a,held;
   cod1ActorLease_t chosen={0};
   a->pathGraphReceipt=0;C1PFSetWord(p,0x380,0);
   for(int existing=0;existing<2;existing++)for(int i=0;i<8;i++)for(int j=0;j<8;j++){
    float v[2]={speed[i],speed[j]};
    memcpy(a->defaults.lifeWords+(0x278-0x26c)/4,v,8);
    a->mapPath.contact=existing?next:(cod1ActorLease_t){0};
    held=*a;
    int source=-1;
    assert(ActorMapRestSource(&self,100,&chosen,&source));
    assert(chosen.serial==(existing?next.serial:first.serial));
    assert(source==((double)v[0]*v[0]+(double)v[1]*v[1]>=1.?3:1));
    assert(!memcmp(a,&held,sizeof(held))&&!ActorMapStopScan(&self,100,NULL));
    a->mapPath.contact=chosen;
    assert(ActorMapContactHeld(&self,a));
   }
   float invalid=NAN;memcpy(a->defaults.lifeWords+(0x278-0x26c)/4,&invalid,4);
   int source=-1;chosen=player;
   assert(!ActorMapRestSource(&self,100,&chosen,&source)&&source==-1&&chosen.serial==player.serial);
   C1PFSetShort(p,0x382,3);assert(scan(&self)<0);
   C1PFSetShort(p,0x382,0);a->goalGraphReceipt=0;assert(scan(&self)<0);
   *a=moving;
   puts("PASS 128 empty path source decisions with new and retained neighbours");
  }
  C1PFSetShort(p,0x380,4);assert(scan(&self)<0);
  C1PFSetShort(p,0x380,0);assert(scan(&self)<0);
  C1PFSetShort(p,0x380,3);C1PFSetShort(p,0x382,33);assert(scan(&self)<0);
  C1PFSetShort(p,0x382,3);
  float root[3]={0},delta[3];const float*y=g_entities[first.entity.slot].r.currentOrigin;
  assert(C1AS14Separate(x,y,root,50,delta,NULL,NULL)&&fabsf(delta[0]+1.5f)<.00001f);
  x[0]=-9;b->mapPath.contact=self;
  assert(ActorMapContactDispatch(&self,a,150)&&!a->mapPath.contact.serial&&!b->mapPath.contact.serial);
  assert(!memcmp(before,p,sizeof(before))&&a->mapPath.timeout==150);
  *a=saved;x[0]=0;
  puts("PASS ordinary stationary contact, 12 invalid owners, reciprocal separation with retained route");
  C1GARecord*r=cod1GenericActors+self.actorIndex;
  C1AIRecord*immediate=cod1ActorImmediate+self.actorIndex;
  *r=(C1GARecord){self,61,23};
  *immediate=(C1AIRecord){self,61,23,0,1,0,50};
  a->defaults.allocation.cell0134=1;
  assert(scan(&self)<0);
  immediate->knownAngle=1;
  a->combat.active=0;
  assert(scan(&self)==32&&ActorMapStopScan(&self,100,NULL));
  a->defaults.allocation.cell0134=3;assert(scan(&self)<0);
  {
   /* ENTER4 has retired the combat path and claim. The earlier MAIN
    * and its face enemy command are still current until SELECT. */
   cod1ActorRecord_t previous=*a,other=*c;
   cod1ActorLease_t peer={0};
   int source=-1;
   a->turretMount.currentStack[0]=4;a->alive=a->positionPostinit=1;
   a->goalGraphReceipt=12;a->goal.assignment=8;
   a->mapPath.source=a->scriptedController.currentSource=GscMapCoverSource(9);
   a->scriptedController.timer28=500;
   assert(ActorMapContactState(a)&&ActorMapOverrideCurrent(&self,r,immediate,3,100,0));
   cod1ActorRecord_t bound=*a;
   if(!ActorMapRestSource(&self,100,&peer,&source)){
    fputs("FAIL 572C0 after cover exit: current face enemy command rejected before SELECT\n",stderr);
    return 2;
   }
   assert(!peer.serial&&source==1&&!memcmp(a,&bound,sizeof(*a)));
   /* The earlier physical row without a Sentient hit is still filtered. */
   touch(c,self.entity.slot);
   for(int speed=0;speed<2;speed++){
    const float vx=(float)speed;
    memcpy(a->defaults.lifeWords+(0x278-0x26c)/4,&vx,sizeof(vx));
    bound=*a;
    assert(ActorMapRestSource(&self,100,&peer,&source));
    assert(peer.serial==next.serial&&source==(speed?3:1)&&!memcmp(a,&bound,sizeof(*a)));
   }
   for(int fault=0;fault<14;fault++){
    const C1GARecord generic=*r;
    const C1AIRecord command=*immediate;
    switch(fault){
    case 0:++r->lease.serial;break;
    case 1:++immediate->lease.entity.generation;break;
    case 2:++immediate->catalog;break;
    case 3:++r->runtime;break;
    case 4:immediate->tick=101;break;
    case 5:immediate->known144=0;break;
    case 6:immediate->cell0144=1;break;
    case 7:immediate->knownAngle=0;break;
    case 8:a->defaults.allocation.cell0134=4;break;
    case 9:a->combat.receipt=12;break;
    case 10:a->goalGraphReceipt=0;break;
    case 11:a->turretMount.currentStack[0]=2;break;
    case 12:a->alive=0;break;
    case 13:++cod1Sentients[self.sentientIndex].lease.serial;break;
    }
    source=-1;peer=player;
    assert(!ActorMapRestSource(&self,100,&peer,&source)&&source==-1&&!memcmp(&peer,&player,sizeof(peer)));
    *a=bound;*r=generic;*immediate=command;cod1Sentients[self.sentientIndex].lease=self;
   }
   *a=previous;*c=other;
   puts("PASS face enemy after combat exit, restricted scan, stop and walk, 14 invalid owners");
  }
  a->defaults.allocation.cell0134=1;
  immediate->knownAngle=0;assert(scan(&self)<0);immediate->knownAngle=1;
  touch(c,0);
  assert(scan(&self)<0&&!ActorMapStopScan(&self,100,NULL)); /* no path to retain */
  a->turretMount.currentStack[0]=4;
  a->alive=a->positionPostinit=1;a->pathGraphReceipt=a->goalGraphReceipt=12;
  memcpy(p,before,sizeof(before));
  assert(scan(&self)==9&&!ActorMapStopScan(&self,100,NULL));
  *a=saved;a->defaults.allocation.cell0134=1;
  puts("PASS ordinary scripted facing restricts separation to a Sentient contact");
 }
 touch(c,0);
 assert(scan(&self)==9);
 touch(b,120);
 assert(scan(&self)==6);
 b->contacts.hit.ref.generation--;
 assert(scan(&self)<0);
 touch(b,444); /* world prop with no Sentient */
 assert(scan(&self)==9);
 a->defaults.allocation.cell0134=0;
 a->turretMount.currentStack[0]=1;
 cod1Sentients[3].rawGoal.node0040=1;
 assert(scan(&self)<0);
 claimKnown=1;
 {
  cod1ActorRecord_t previous=*a;
  a->turretMount.currentStack[0]=2;claim.kind=13;
  for(int action=200;action<=215;action++){
   a->scriptedController.timer28=action;
   a->travel=1;
   assert((scan(&self)>=0)==(action==211||action==214||action==215));
  }
  claim.kind=6;assert(scan(&self)<0);
  claim.kind=13;a->turretMount.currentStack[0]=4;assert(scan(&self)<0);
  *a=previous;claim.kind=0;
 }
 claim.position[0]=1.999f;
 assert(scan(&self)==9);
 claim.position[0]=2.f;
 assert(scan(&self)==6);
 claim.position[0]=0;claim.position[2]=80;
 assert(scan(&self)==6);
 claim.position[2]=79.999f;
 assert(scan(&self)==9);
 a->mapPath.contact=first;claimKnown=0;
 assert(scan(&self)==6); /* first contact survives while the gate is held */
 a->mapPath.contact.entity.generation++;
 assert(scan(&self)<0&&!ActorMapContactDispatch(&self,a,100));
 a->mapPath.contact=player;assert(scan(&self)<0);
 {
  gentity_t*ent=g_entities+121;
  cod1ActorRecord_t before;
  unsigned char saved[C1PF_BYTES];memcpy(saved,p,sizeof(saved));
  ent->s.number=121;ent->inuse=cod1ActorByEntity[121]=1;
  connected=g_entities[0].inuse=g_entities[0].r.linked=1;
  level.clients=g_entities[0].client=&client;
  a->mapPath.contact=first;before=*a;
  G_Cod1MapActorPlayerContact(g_entities,ent);
  assert(!memcmp(a,&before,sizeof(before))); /* first contact wins */
  a->mapPath.contact=(cod1ActorLease_t){0};
  cod1GenericMapOwner.epoch=2;G_Cod1MapActorPlayerContact(g_entities,ent);
  assert(!a->mapPath.contact.serial);cod1GenericMapOwner.epoch=1;
  G_Cod1MapActorPlayerContact(g_entities,ent);
  assert(scan(&self)==33&&ActorMapContactHeld(&self,a)&&!ActorMapContactPeer(&self,&player));
  assert(a->mapPath.contact.actorIndex==~0u);
  x[0]=0;g_entities[0].r.currentOrigin[0]=29.99f;
  assert(ActorMapContactDispatch(&self,a,100)&&a->mapPath.contact.serial==301);
  assert(!memcmp(saved,p,sizeof(saved)));
#define BAD_CLIENT(field,value) do{unsigned char raw[sizeof(field)];memcpy(raw,&(field),sizeof(field));(field)=(value);\
  before=*a;assert(scan(&self)<0&&!ActorMapContactDispatch(&self,a,100));\
  assert(!memcmp(a,&before,sizeof(before)));memcpy(&(field),raw,sizeof(field));}while(0)
  BAD_CLIENT(connected,0);
  BAD_CLIENT(level.clients,NULL);
  BAD_CLIENT(g_entities[0].client,NULL);
  BAD_CLIENT(g_entities[0].inuse,0);
  BAD_CLIENT(g_entities[0].r.linked,0);
  BAD_CLIENT(a->mapPath.contact.entity.generation,5);
  BAD_CLIENT(a->mapPath.contact.entity.epoch,2);
  BAD_CLIENT(a->mapPath.contact.entity.slot,121);
  BAD_CLIENT(a->mapPath.contact.serial,300);
  BAD_CLIENT(a->mapPath.contact.sentientIndex,3);
  BAD_CLIENT(a->mapPath.contact.kind,COD1_ACTOR_LEASE_ACTOR);
#undef BAD_CLIENT
 {
  const cod1ActorRecord_t old=*a,neighbour=*b;
  const float distances[]={0.f,8.f,29.999f,30.f,37.499f,37.5f,38.f,64.f};
  const float oldPeer=g_entities[first.entity.slot].r.currentOrigin[0];
  unsigned n=0;
  for(int pain=0;pain<2;pain++)for(int client=0;client<2;client++)
  for(int chain=0;chain<2;chain++)for(int oldWalk=0;oldWalk<2;oldWalk++)
  for(int link=0;link<2;link++)for(int j=0;j<8;j++){
   const cod1ActorLease_t peer=client?player:first;
   const float d=distances[j];
   const int far=d>=37.5f,resume=!far&&d>=30.f&&!chain&&oldWalk;
   *a=old;*b=neighbour;
   a->travel=a->combat.active=0;
   a->alive=pain;a->turretMount.currentStack[0]=pain?2:6;
   a->turretMount.currentTop=pain;a->turretMount.currentStack[1]=7;
   a->mapPath.contact=peer;b->mapPath.contact=link?self:next;
   a->chain=chain;a->defaults.allocation.cell025c=oldWalk?7:4;
   a->scriptedController.requestedCategory260=0;
   a->mapPath.timeout=600;
   C1PFSetShort(p,0x380,2);C1PFSetFloat(p,0x398,-1.f);C1PFSetFloat(p,0x39c,0.f);
   g_entities[peer.entity.slot].r.currentOrigin[0]=d;
   reactionOwned=0;
   assert(!ActorMapContactDispatch(&self,a,100));
   reactionOwned=1;
   ++a->mapPath.contact.entity.generation;
   assert(!ActorMapContactDispatch(&self,a,100));
   --a->mapPath.contact.entity.generation;
   if(!pain){
    a->turretMount.currentStack[0]=2;assert(!ActorMapContactDispatch(&self,a,100));
    a->turretMount.currentStack[0]=6;
   }
   assert(ActorMapContactDispatch(&self,a,100));
   assert(a->mapPath.contact.serial==((far||resume)?0:peer.serial));
   assert(b->mapPath.contact.serial==((!client&&far&&link)?0:(link?self:next).serial));
   assert(a->scriptedController.requestedCategory260==resume&&a->mapPath.timeout==600);
   a->scriptedController.currentSource=3;
   a->mapPath.source=pain?GSC_MAP_PAIN:GSC_MAP_DEATH;
   assert(!ActorMapStepObstacles(&self,a,100,0,0,0));
   a->scriptedController.currentSource=a->mapPath.source;
   assert(ActorMapStepObstacles(&self,a,100,0,0,0));
   assert(ActorMapStepObstacles(&self,a,750,0,0,0));
   assert(!ActorMapStepObstacles(&self,a,99,0,0,0));
   a->mapPath.timeout=-1;assert(!ActorMapStepObstacles(&self,a,100,0,0,0));
   a->mapPath.timeout=0;
   if(a->mapPath.contact.serial){
    ++a->mapPath.contact.serial;assert(!ActorMapStepObstacles(&self,a,100,0,0,0));
   }
   ++n;
  }
  printf("PASS %u death and pain contact steps with stored peers, deadlines and reciprocal cleanup\n",n);
  *a=old;*b=neighbour;
  g_entities[first.entity.slot].r.currentOrigin[0]=oldPeer;
  g_entities[0].r.currentOrigin[0]=29.99f;
 }
  g_entities[0].r.currentOrigin[0]=37.5f;b->mapPath.contact=self;
  assert(ActorMapContactDispatch(&self,a,100)&&!a->mapPath.contact.serial);
  assert(b->mapPath.contact.serial==self.serial&&!memcmp(saved,p,sizeof(saved)));
  G_Cod1MapActorPlayerContact(g_entities,ent);
  C1PFSetShort(p,0x380,4);C1PFSetFloat(p,0x398,-1);
  g_entities[0].r.currentOrigin[0]=30;
  assert(ActorMapContactDispatch(&self,a,100)&&!a->mapPath.contact.serial);
  assert(a->scriptedController.requestedCategory260==1&&b->mapPath.contact.serial==self.serial);
  a->scriptedController.requestedCategory260=0;memcpy(p,saved,sizeof(saved));
  puts("PASS actual PM binding, 11 stale player cases and both releases without an Actor slot");
 }
 a->mapPath.contact=first;
 a->mapPath.timeout=600;
 b->mapPath.contact=self;
 C1PFSetShort(p,0x380,4);C1PFSetFloat(p,0x398,-1);
 assert(ActorMapContactDispatch(&self,a,100)&&a->mapPath.contact.serial==first.serial);
 x[0]=-1;
 a->chain=1;
 assert(ActorMapContactDispatch(&self,a,100)&&a->mapPath.contact.serial==first.serial);
 a->chain=0;
 assert(ActorMapContactDispatch(&self,a,100)&&!a->mapPath.contact.serial);
 assert(a->scriptedController.requestedCategory260==1&&b->mapPath.contact.serial==self.serial);
 assert(a->mapPath.timeout==600&&C1PFShort(p,0x380)==4);
 for(int i=0;i<3;i++){
  a->mapPath.contact=first;
  a->scriptedController.requestedCategory260=0;
  b->mapPath.contact=i==0?next:self;
  if(i==2)b->mapPath.contact.entity.generation++;
  x[0]=-8.5f;
  assert(ActorMapContactDispatch(&self,a,100)==(i!=2));
  assert(a->mapPath.contact.serial==(i==2?first.serial:0));
  assert(b->mapPath.contact.serial==(i==0?next.serial:i==1?0:self.serial));
  assert(!a->scriptedController.requestedCategory260&&a->mapPath.timeout==600);
 }
 puts("PASS physical order, occupied claim, player/actor hit, stale slot, retained route and reciprocal release");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = ROOT / "src/game/gsc_host"
    motion = (host / "g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
    route = (host / "g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    parts = []
    for source, names in [(motion, ["ActorMapOverrideCurrent", "ActorMapContactPeer", "ActorMapContactState", "ActorMapPlayerObstacle",
                                    "ActorMapSeparationPeer", "ActorMapContactHeld", "ActorMapStepObstacles",
                                    "ActorMapRootPeerCurrent"]),
                          (route, ["ActorMapRouteFailure", "ActorMapStopScan", "ActorMapRestSource", "ActorMapContactDispatch"])]:
        for name in names:
            start = source.index("static int " + name + "(")
            parts.append(source[start:source.index("\n}", start) + 2])
    start = route.index("void G_Cod1MapActorPlayerContact(")
    parts.append(route[start:route.index("\n}", start) + 2])
    code = CHECK.replace("/* actual code */", "\n".join(parts))
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "separation.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "separation.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "separation.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
