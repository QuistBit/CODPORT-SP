"""Stationary Actor pass, zero-direction discard and peer bounds on x86."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdlib.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include "bg_cod1_actor_stop14.h"

/* application predicates */
typedef struct {int draw[2],used;} SeparationRandom;
static int sampleDirection(void*ctx){
 SeparationRandom*r=ctx;
 assert(r->used<2);return r->draw[r->used++];
}
static void compareIntervals(void){
 {
  const float p[3]={10,-9,4},near[3]={16,-1,5},root[3]={2,-3,1},delta[3]={-2,3,1};
  for(int mode=0;mode<=8;mode++){
   SeparationRandom rng={{0,32767},0};
   float out[3];
   memcpy(out,delta,12);
   assert(C1AS14CombatDelta(mode,p,near,root,50,out,sampleDirection,&rng)==(mode>=2&&mode<=7));
   assert(!rng.used);
   if(mode==7)assert(out[0]==-2.1633307933807373f&&out[1]==-2.8844411373138428f&&out[2]==0);
   else assert(!memcmp(delta,out,12));
   assert(C1AS14CombatDelta(mode,p,p,root,50,out,sampleDirection,&rng)==(mode>=2&&mode<=7));
   assert(rng.used==(mode==7?2:0));
  }
  puts("PASS combat contacts preserve categories 2..6 and separate only in 7");
 }
 static const float dx[]={0,.125f,-1,3.1875f,7.25f,-15.125f,29.984375f,37.5f};
 static const float dy[]={0,-.125f,0,-1.75f,9.875f,31.25f,-26.25f,28.125f};
 static const float rx[]={0,1.25f,1.5f,1.5000001192092896f,1.502f,2,4.8125f,-6.125f};
 static const float ry[]={0,.125f,-1.625f,6.525f};
 static const int samples[][2]={{0,0},{16384,16384},{32767,16384},{0,32767},
  {32767,0},{3143,9271},{22613,17395},{16385,16383}};
 float p[3]={17,-81.125f,7.625f},o[3],delta[3]={0};
 FILE*f=fopen("departure.bin","wb");assert(f);
 for(int i=0;i<32768;i++){
  int row=i/2,which=row>>11;
  SeparationRandom rng={{samples[which][0],samples[which][1]},0};
  float root[3]={rx[(row>>6)&7],ry[(row>>9)&3],300};
  o[0]=p[0]-dx[row&7];o[1]=p[1]-dy[(row>>3)&7];o[2]=110;
  assert(C1AS14Separate(p,o,root,50,delta,sampleDirection,&rng)&&!delta[2]);
  assert(rng.used==(o[0]==p[0]&&o[1]==p[1]?2:0));
  assert(fwrite(delta,1,8,f)==8&&fputc(rng.used,f)==rng.used);
 }
 assert(!fclose(f));
 for(int fail=0;fail<2;fail++){
  float saved[3],root[3]={4,2,0};
  SeparationRandom rng={{0,0},0};
  rng.draw[fail]=fail?-1:32768;
  memcpy(saved,delta,sizeof(saved));
  assert(!C1AS14Separate(p,p,root,50,delta,sampleDirection,&rng));
  assert(rng.used==fail+1&&!memcmp(saved,delta,sizeof(saved)));
 }
}
static void separation(void){
 unsigned char path[C1PF_BYTES]={0};
 float pos[3]={0},peer[3]={0},root[3]={0},out[3]={0};
 static const float d[]={-40,-37.5f,-37.499f,-30.f,-29.999f,-2.f,-1.999f,-1,0,1,1.999f,2,29.999f,30,37.499f,37.5f,40};
 int count=0,steps=0;
 for(unsigned i=0;i<sizeof(d)/sizeof(d[0]);i++)for(unsigned j=0;j<sizeof(d)/sizeof(d[0]);j++){
  double x=pos[0]=d[i],y=pos[1]=d[j],sq=x*x+y*y;
  for(int z=-80;z<=80;z+=40){
   pos[2]=(float)z;
   assert(C1AS14AtClaim(pos,peer)==(sq<4&&abs(z)<80));
  }
  for(int opt=0;opt<64;opt++){
   int cat=opt&1?1:opt&2?7:4,link=(opt>>2)&1,walk=(opt>>3)&1;
   double dx=opt&16?1:-1,dy=opt&32?1:-1;
   int clear=!link&&walk&&(cat==1||cat==7)&&dx*x+dy*y>0;
   int expected=(float)sq>=1406.25f?C1AS14_RELEASE:
     (float)sq>=900.f&&clear?C1AS14_RESUME:C1AS14_RETAIN;
   C1PFSetShort(path,0x380,walk);
   C1PFSetFloat(path,0x398,(float)dx);C1PFSetFloat(path,0x39c,(float)dy);
   assert(C1AS14Dispatch(pos,peer,link,cat,path)==expected);count++;
  }
  for(int k=0;k<4;k++){
   float old[3];memcpy(old,out,sizeof(out));
   root[0]=(float)k;root[1]=(float)k/2;root[2]=130;
   if(!sq){
    assert(!C1AS14Separate(pos,peer,root,50,out,NULL,NULL)&&!memcmp(old,out,sizeof(out)));continue;
   }
   assert(C1AS14Separate(pos,peer,root,50,out,NULL,NULL));
   assert(fabs(hypot(out[0],out[1])-fmax(1.5,hypot(root[0],root[1])))<.00001);
   assert(x*out[0]+y*out[1]>0&&fabs(x*out[1]-y*out[0])<.0001&&!out[2]);steps++;
  }
 }
 pos[0]=30;pos[1]=0;
 assert(C1AS14Dispatch(pos,peer,-1,7,path)==C1AS14_INVALID);
 C1PFSetFloat(path,0x398,NAN);
 assert(C1AS14Dispatch(pos,peer,0,7,path)==C1AS14_INVALID);
 assert(!C1AS14Separate(pos,peer,root,49,out,NULL,NULL)&&!C1AS14Separate(pos,peer,root,50,peer,NULL,NULL));
 peer[2]=NAN;
 assert(!C1AS14Separate(pos,peer,root,50,out,NULL,NULL)&&C1AS14AtClaim(pos,peer)<0);
 printf("PASS %d contact dispatch decisions, %d horizontal intervals, claim, alias and stale input\n",count,steps);
}
/* Six-point path, all five possible approach indices. Compare the
 * observable movement class, count, timers and cursor against GAME. */
static void negotiationStop(C1AF14Frame input){
 unsigned char path[C1PF_BYTES]={0},old[C1PF_BYTES];
 static const float speed[]={0,.025f,.0499f};
 FILE *f=fopen("negotiation.bin","wb");int n=0;
 assert(f);
 C1PFSetShort(path,0x380,6);C1PFSetShort(path,0x382,6);
 C1PFSetFloat(path,0x39c,-0.f);
 for(int lower=1;lower<6;lower++)for(int cat=1;cat<=7;cat+=6)
 for(int k=0;k<3;k++)for(int contact=0;contact<=1;contact++)
 for(int wait=0;wait<=50;wait+=50)for(int due=-50;due<=400;due+=450)
 for(int cursor=-1;cursor<=1;cursor+=2){
  C1AF14Frame v=input,saved;C1AF14Stage step;
  v.now=253700;v.timeout=v.now+wait;v.deadline=v.now+due;
  v.nonzero11d0=contact;v.delta[0]=-speed[k];v.category=cat;
  C1PFSetShort(path,0x386,lower);C1PFSetShort(path,0x384,cursor);
  C1PFSetShort(path,0x38a,cursor<0?31:2047);
  saved=v;memcpy(old,path,sizeof(old));
  assert(!C1AS14Discard(path,&v)&&C1AF14Resolve(path,&v,&step));
  assert(!memcmp(old,path,sizeof(old))&&!memcmp(&saved,&v,sizeof(v)));
  assert(!step.store774&&!step.store6fe&&!step.retire&&!step.pairedStop);
  assert(step.store770==(contact&&!wait));
  int data[]={step.classified,C1PFShort(path,0x380),step.deadline-v.now,
   step.timeout-v.now,step.tail,C1PFShort(path,0x384)&65535,step.retire};
  assert(fwrite(data,1,sizeof(data),f)==sizeof(data));++n;
 }
 assert(n==480&&!fclose(f));
 for(int bad=-1;bad<=6;bad+=7){
  C1AF14Stage out,copy;memset(&out,0x5c,sizeof(out));copy=out;
  C1PFSetShort(path,0x386,bad);
  assert(!C1AS14Discard(path,&input)&&!C1AF14Resolve(path,&input,&out)&&!memcmp(&copy,&out,sizeof(out)));
 }
}
int main(void){
 compareIntervals();separation();
 static const float d[]={-80,-79.999f,-30,-29.999f,-24,-18,0,18,24,29.999f,30,79.999f,80};
 unsigned char path[C1PF_BYTES]={0},old[C1PF_BYTES];
 C1AS14Pool p={0};
 C1AF14Frame v={0},input;
 C1AF14Stage first;
 int i,j,k,n=sizeof(d)/sizeof(d[0]),scan=0,clear=0,bad=0;
 validateStop();
 for(i=0;i<C1AS14_ROWS;i++)p.actors[i].state=C1AS14_FREE;
 p.owner=18;p.actors[18].state=C1AS14_LIVE;
 assert(C1AS14Scan(&p)==C1AS14_ROWS);
 p.actors[8].state=C1AS14_LIVE;
 for(i=0;i<n;i++)for(j=0;j<n;j++)for(k=0;k<n;k++){
  C1AS14Pool copy;
  double x=d[i],y=d[j],z=d[k];
  int far=x*x+y*y>=900.||z*z>=6400.;
  p.actors[8].position[0]=d[i];p.actors[8].position[1]=d[j];p.actors[8].position[2]=d[k];
  copy=p;
  assert(C1AS14Scan(&p)==(far?C1AS14_ROWS:8));
  assert(!memcmp(&copy,&p,sizeof(p)));
  clear+=far;++scan;
 }
 /* The three differences round separately to float. The squared sum
  * stays in double precision until the comparison. */
 for(i=0;i<3;i++){
  memset(p.actors[8].position,0,12);
  p.actors[8].position[i]=i==2?80.f:30.f;
  p.actors[18].position[i]=1.f/2097152.f;
  assert(C1AS14Scan(&p)==C1AS14_ROWS);
  p.actors[18].position[i]=1.f/32768.f;
  assert(C1AS14Scan(&p)==8);
  p.actors[18].position[i]=0;
 }
 p.actors[31].state=C1AS14_LIVE;
 assert(C1AS14Scan(&p)==31);
 p.actors[0].state=C1AS14_LIVE;
 assert(C1AS14Scan(&p)==0);
 p.actors[0].excluded=1;assert(C1AS14Scan(&p)==31);
 p.actors[31].excluded=1;assert(C1AS14Scan(&p)==C1AS14_ROWS);
 p.actors[0].excluded=2;assert(C1AS14Scan(&p)<0);
 p.actors[0].excluded=p.actors[31].excluded=0;
#define REJECT(x) do{assert(x);++bad;}while(0)
 p.actors[31].state=0;REJECT(C1AS14Scan(&p)<0);
 p.actors[31].state=C1AS14_LIVE;p.actors[31].position[0]=NAN;
 REJECT(C1AS14Scan(&p)<0);
 p.actors[31].state=C1AS14_FREE;
 p.owner=4;REJECT(C1AS14Scan(&p)<0);
 p.owner=-1;REJECT(C1AS14Scan(&p)<0);
 REJECT(C1AS14Scan(NULL)<0);
 for(i=0;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
 v.now=32500;v.category=1;v.owner=15;v.members[15].kind=C1AF14_ACTOR;v.empty778=1;
 C1PFSetShort(path,0x380,2);C1PFSetShort(path,0x382,7);C1PFSetShort(path,0x386,0);
 C1PFSetShort(path,0x38a,2047);C1PFSetFloat(path,0x3a4,1);
 negotiationStop(v);memcpy(old,path,sizeof(old));input=v;
 assert(C1AS14Discard(path,&v)&&!C1AF14Resolve(path,&v,&first));
 assert(!memcmp(path,old,sizeof(path))&&!memcmp(&input,&v,sizeof(v)));
 v.delta[0]=.0499f;assert(C1AS14Discard(path,&v));
 v.delta[0]=.05f;REJECT(!C1AS14Discard(path,&v));
 v.delta[0]=.04f;v.delta[1]=.04f;REJECT(!C1AS14Discard(path,&v));
 v=input;C1PFSetFloat(path,0x398,1);REJECT(!C1AS14Discard(path,&v));
 C1PFSetFloat(path,0x398,0);C1PFSetFloat(path,0x39c,-.2f);REJECT(!C1AS14Discard(path,&v));
 C1PFSetFloat(path,0x39c,-0.f);assert(C1AS14Discard(path,&v));
 v.timeout=v.now+1;REJECT(!C1AS14Discard(path,&v));
 v.timeout=v.now;assert(C1AS14Discard(path,&v));
 v.nonzero11d0=1;REJECT(!C1AS14Discard(path,&v));
 v=input;v.empty778=0;REJECT(!C1AS14Discard(path,&v));
 v=input;v.members[35].kind=0;REJECT(!C1AS14Discard(path,&v));
 v=input;v.delta[1]=NAN;REJECT(!C1AS14Discard(path,&v));
 v=input;REJECT(!C1AS14Discard(NULL,&v));REJECT(!C1AS14Discard(path,NULL));
 C1PFSetShort(path,0x380,0);REJECT(!C1AS14Discard(path,&v));
 printf("PASS stationary actors=%d clear=%d refusals=%d\n",scan,clear,bad);
 return 0;
}
"""


STAGE = r"""
#include "cod1_actor_path_stance14.h"
#include "g_cod1_actor_postinit_target.h"
#include "cod1_gsc/gsc_map_ordinary_source.h"
#include "g_cod1_actor_critical_core.h"
#include "g_cod1_actor_state_consumer_core.h"
enum { GSC_ACTOR_ANIMATION_SET=2,GSC_ACTOR_ANIMATION_CLEAR=1,GSC_ACTOR_INTERRUPT_POINT=15,GSC_ACTOR_ANIMATION_ORIENT_MODE=8 };
typedef struct { unsigned method,scalar_bits[3];char notify[64]; } GscActorAnimationRequest;
typedef struct {
 int criticalEnteredMs,base_entered_ms,painEnteredMs,force250,timer28,entered,invalid,currentSource,nativeClass268;
 int requestedClass269,requestedCategory260,lastCategory258;
 uint16_t painHeldNode;
 uint64_t lastSelectionFrame,selectionSerial,actorSerial,runtime,initTask;
} cod1ActorScriptedController_t;
enum { FRESH_LINK_UNATTACHED=1,FRESH_LINK_ATTACHED=2 };
typedef struct {uint64_t program,runtime;int module,function;} GscActorCallable;
typedef struct {uint64_t program,runtime;} R243StanceRequest;
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {
 GscEntityRef owner;
 struct {struct {float origin[3];unsigned nativeEntityFlags;} entity;struct {unsigned history[21];}orientation;} nativeData;
 uint64_t pathGraphReceipt,goalGraphReceipt,serial,positionAssignment,positionRunSelection;
 int pathPlanning,alive,positionPostinit,pair,rawGoalCell078f;
 struct {struct {unsigned slot;} owner;} avoidance77c;
 uint32_t nativeMode264;
 unsigned sentientIndex;
 cod1ActorScriptedController_t scriptedController;
 struct {int active,coverRoot,attempt;uint64_t receipt;GscEntityRef enemy;} combat;
 struct {int currentTop,currentStack[6],claimedNode40,mounted;struct {uint64_t epoch;} occupiedGun,requestedGun;} turretMount;
 cod1ActorCriticalState_t critical;
 struct {unsigned char pathWords[C1PF_BYTES];int cell0774;struct {int cell0120,cell0134,cell025c;} allocation;} defaults;
 struct {struct {uint64_t serial;}contact;uint64_t frame,goal,replacement,deathSelection,deathGoal;
  int deathFrom,kind,category,source,timeout,singleWait;
  uint64_t directInit,directTree,releasedSelection,releasedFrame,releasedTree,releasedSerial,releasedLeaf,releasedSlot;
  uint64_t releasedAux,releasedQueueFrame,nodeStop,nodeResumes;
  struct {uint64_t selection,frame,tree,registration,leftFrame;unsigned heldNode,lower;} push;
 } mapPath;
 struct {uint64_t selection,frame,leftFrame,arrivalTree,arrivalGoal;} customReturn;
 int stationaryGoal;
 struct {uint64_t operation,serial;} spawnCompletion;
 struct {uint64_t revision;int link;} scriptedAux;
 uint64_t initialGoalAssignment;
 int dynamicTargetApplied,placedTargetApplied;
 GscActorCallable custom244;
 struct {int assigned;uint64_t assignment;int changed;} goal;
 struct {int active,busy;} motion;
} cod1ActorRecord_t;
#define COD1_SENTIENT_CAPACITY 1
static struct { int time; } level;
static cod1ActorRecord_t cod1Actors[1];
/* The detour fixture tests both entity leases. Vary their read result
 * here to exercise selection and the actual critical command queue. */
static int ActorMapYieldState(const cod1ActorRecord_t*a){return a->pair;}
static int ActorMapRootPeerCurrent(const cod1ActorRecord_t*a){return a->mapPath.contact.serial==22;}
/* Stance passes no animation request. A node query here is a regression. */
static int ActorMapPendingNode(const cod1ActorRecord_t*a,const GscActorAnimationRequest*q){
 assert(0 && "unexpected animation node read from stance");
 return 0;
}
/* State dispatch fixture. The full lifetime and allocation tests run
 * separately in run_campaign_death_lifetime_test.py. */
#define ActorCustomDeathPath(a) (assert(0),0)
static int ActorDeathLifetime(const cod1ActorRecord_t*a){
 return !a->alive&&!a->turretMount.currentTop&&a->critical.stack[0]==6&&
    a->critical.command_count==1&&a->critical.commands[0].operation==1&&a->critical.commands[0].state==6;
}
typedef struct {
 struct {unsigned node0040,node004c;float position[3];} rawGoal;
 struct {float cell0020,goalradius,goalangletolerance;} defaults;
 int followPending;
 uint64_t claimGraph;
} cod1SentientRecord_t;
static cod1SentientRecord_t cod1Sentients[1];
static int ActorCoverBinding(const cod1ActorRecord_t*a){
 return !a->sentientIndex&&a->turretMount.claimedNode40&&cod1Sentients[0].rawGoal.node0040!=0;
}
typedef struct {unsigned actorIndex,sentientIndex;struct {unsigned slot;}entity;} cod1ActorLease_t;
typedef struct {int reading,physical;uint64_t receipt;cod1ActorLease_t lease;const R243StanceRequest*source;} R243StanceGameFrame;
typedef struct {uint64_t selection;} C1MapGoalOwner;
typedef struct {uint64_t frame,identity,dispatch;int valid;} C1FaceFrame;
static C1FaceFrame cod1FaceFrames[1];
static int ActorMapFaceBound(unsigned i){return !i&&cod1FaceFrames[0].valid;}
static uint64_t ActorMapPrefixFrame(const C1FaceFrame*f){return f->dispatch;}
static int ActorMapMovementBeforePush(const cod1ActorLease_t*l,const cod1ActorRecord_t*a,
 uint64_t frame,uint64_t tree,uint64_t program){
 return !l->actorIndex&&a==cod1Actors&&tree==29&&program==7&&
     frame==a->scriptedController.lastSelectionFrame+1&&a->alive&&
     a->turretMount.currentStack[0]==2&&!a->turretMount.currentTop&&
     a->critical.stack[0]==2&&a->critical.top==1&&
     a->critical.command_count==1&&a->critical.commands[0].operation==2&&
     a->critical.commands[0].state==a->critical.stack[1]&&!a->pathPlanning&&
     ((a->critical.stack[1]==9&&a->scriptedController.timer28==200&&a->scriptedController.currentSource==5)||
      (a->critical.stack[1]==10&&a->scriptedController.timer28==210&&a->scriptedController.currentSource==GSC_MAP_REACQUIRE))&&
     !a->mapPath.push.selection&&!a->mapPath.contact.serial;
}
static int change,local,selection=37;
static int StanceCurrent(R243StanceGameFrame*f){
 cod1ActorRecord_t*a=cod1Actors;
 switch(change){
 case 1:return 0;
 case 2:a->goal.assignment++;break;
 case 3:a->goalGraphReceipt++;break;
 case 4:a->mapPath.frame=0;break;
 case 5:a->motion.busy=1;break;
 case 6:a->motion.active=1;break;
 case 7:cod1Sentients[0].rawGoal.node0040=2;break;
 case 8:a->pathGraphReceipt=2;break;
 case 9:a->goal.assigned=0;break;
 case 10:a->combat.receipt++;break;
 case 11:a->turretMount.currentStack[0]=4;break;
 case 12:a->defaults.allocation.cell0120=2;break;
 case 13:a->mapPath.kind=1;break;
 case 14:a->critical.stack[0]=4;break;
 case 15:a->critical.command_count=1;break;
 case 16:a->combat.active=0;a->mapPath.source=1;a->mapPath.category=7;break;
 case 17:a->mapPath.goal--;break;
 case 18:++selection;break;
 case 19:a->goal.changed=0;break;
 case 20:a->pathPlanning=1;break;
 case 21:C1PFSetShort(a->defaults.pathWords,0x382,4);break;
 case 22:a->alive=0;break;
 case 23:a->positionAssignment--;break;
 case 24:a->critical.commands[0].operation=1;break;
 case 25:a->mapPath.contact.serial=1;break;
 case 26:a->scriptedController.selectionSerial++;break;
 case 27:a->scriptedController.lastSelectionFrame=++a->mapPath.frame;break;
 case 28:a->mapPath.push.tree++;break;
 case 29:a->mapPath.push.registration++;break;
 case 30:a->custom244.function++;break;
 case 31:a->scriptedAux.revision++;break;
 case 32:a->scriptedController.currentSource=1;break;
 case 33:cod1Sentients[0].claimGraph=11;break;
 case 34:a->scriptedAux.link=FRESH_LINK_ATTACHED;break;
 case 35:a->mapPath.push.selection++;break;
 case 36:a->mapPath.push.frame++;break;
 case 37:++cod1FaceFrames[0].identity;break;
 case 38:++cod1FaceFrames[0].dispatch;break;
 case 39:cod1FaceFrames[0].valid=0;break;
 case 40:++cod1FaceFrames[0].frame;break;
 case 41:a->scriptedAux.link=FRESH_LINK_UNATTACHED;break;
 }
 return f->lease.actorIndex==0;
}
static int ActorMapRouteGoal(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){return l->actorIndex==0&&a->goal.assigned;}
/* The full selected owner and its return run in the thread fixture. */
static int ActorCustomCurrent(const cod1ActorRecord_t*a){
 return a->alive&&!a->pathPlanning&&a->scriptedController.currentSource==GSC_MAP_CUSTOM&&
    a->mapPath.source==GSC_MAP_CUSTOM&&a->mapPath.frame==a->scriptedController.lastSelectionFrame&&
    a->turretMount.currentStack[1]==10&&!C1PFShort(a->defaults.pathWords,0x382);
}
static int ActorMapOrdinaryStack(const cod1ActorRecord_t*);
static int ActorMapRunningGoalOwner(const cod1ActorLease_t*l,C1MapGoalOwner*out,int writing){
 const cod1ActorRecord_t*a=cod1Actors;
 if(writing||!selection||a->motion.active)return -1;
 if(a->positionAssignment){
  if(l->actorIndex||a->goal.assigned||a->positionAssignment!=a->goal.assignment||!ActorMapOrdinaryStack(a))return -1;
 }else if(!ActorMapRouteGoal(l,a)||
     (a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==8&&!ActorMapOrdinaryStack(a)))return -1;
 out->selection=selection;return 2;
}
static int StanceLocalMask(R243StanceGameFrame*f){++local;return -1;}
typedef struct {unsigned index;} C1AC14Node;
static int ActorClaimRead(const cod1ActorLease_t*l,int now,C1AC14Node*out){
 if(!ActorCoverBinding(cod1Actors)||cod1Sentients[0].rawGoal.node0040!=22)return 0;
 out->index=21;return 1;
}
static int StancePhysical(const unsigned char*p){return 21;}
static int G_Cod1NodeGraphStance(const void*s,uint64_t r,int i){assert(i==21&&r==11);return 3;}
"""
GUARDS = r"""
typedef struct {uint64_t generation;int now;} C1MCRequest;
typedef struct {cod1ActorLease_t lease;} C1MCPrepared;
typedef struct {struct {const C1MCRequest*q;C1MCPrepared owner;}clock;const C1MCPrepared*borrowed;} C1MapPoseCall;
typedef struct {struct {float currentOrigin[3],currentAngles[3];}r;} gentity_t;
static gentity_t g_entities[1];
static int notified,changed;
static struct {int integer;}g_debugMove;
enum {YAW=1};
#define G_Printf printf
static int ActorLeaseValid(const cod1ActorLease_t*l){return l&&!l->actorIndex&&!l->sentientIndex&&!l->entity.slot;}
static int ActorMapPublishCurrent(C1MapPoseCall*c){return c->borrowed==&c->clock.owner&&!changed;}
static int ActorMapContactHeld(const cod1ActorLease_t*l,const cod1ActorRecord_t*a){
 return ActorLeaseValid(l)&&a==cod1Actors&&ActorMapRootPeerCurrent(a);
}
static const void*ActorFollowTarget(const cod1SentientRecord_t*s){return NULL;}
static int G_Cod1GscMapActorGoal(const C1MCRequest*q,const C1MCPrepared*p){
 assert(p&&ActorLeaseValid(&p->lease)&&q->generation==cod1Actors[0].mapPath.frame);
 assert(cod1Actors[0].rawGoalCell078f==1);
 ++notified;return 1;
}
/* completed movement */
static void rootArrival(const cod1ActorRecord_t*owner){
 cod1ActorRecord_t save=cod1Actors[0],*a=cod1Actors;
 cod1SentientRecord_t old=cod1Sentients[0];
 C1MCRequest q={owner->mapPath.frame,204500};
 C1MapPoseCall c={0};
 c.clock.q=&q;c.borrowed=&c.clock.owner;
 *a=*owner;a->goal.assigned=1;a->mapPath.contact.serial=22;
 memset(cod1Sentients,0,sizeof(cod1Sentients));cod1Sentients[0].defaults.goalradius=16;
 memcpy(g_entities[0].r.currentOrigin,a->nativeData.entity.origin,12);
 memcpy(cod1Sentients[0].rawGoal.position,g_entities[0].r.currentOrigin,12);
 assert(ActorMapCombatRoot(a));
 notified=0;
 assert(ActorMapGoalFrame(&c)&&notified==1&&a->rawGoalCell078f);
 assert(ActorMapGoalFrame(&c)&&notified==2&&a->rawGoalCell078f);
 cod1Sentients[0].rawGoal.position[0]+=32;
 assert(ActorMapGoalFrame(&c)&&notified==2&&!a->rawGoalCell078f);
 cod1Sentients[0].rawGoal.position[0]-=32;
 a->mapPath.contact.serial++;assert(!ActorMapGoalFrame(&c));a->mapPath.contact.serial--;
 ++q.generation;assert(!ActorMapGoalFrame(&c));--q.generation;
 ++a->goal.assignment;assert(!ActorMapGoalFrame(&c));--a->goal.assignment;
 changed=1;assert(!ActorMapGoalFrame(&c));changed=0;
 assert(notified==2&&!a->rawGoalCell078f);
 for(int reaction=0;reaction<3;reaction++){
  a->alive=reaction!=0;
  a->turretMount.currentTop=reaction!=0;
  a->turretMount.currentStack[1]=reaction==2?11:7;
  a->mapPath.timeout=q.now+500;
  a->mapPath.source=a->scriptedController.currentSource=reaction==2?GSC_MAP_TRAVERSE_FIRST:reaction?GSC_MAP_PAIN:GSC_MAP_DEATH;
  assert(ActorMapGoalFrame(&c)&&notified==3+reaction&&a->rawGoalCell078f);
  ++a->mapPath.timeout;assert(!ActorMapGoalFrame(&c));--a->mapPath.timeout;
  ++a->mapPath.contact.serial;assert(!ActorMapGoalFrame(&c));--a->mapPath.contact.serial;
  a->scriptedController.currentSource=3;assert(!ActorMapGoalFrame(&c)&&notified==3+reaction);
 }
 /* A selected transition can step outside the node radius. Only the
  * first completed crossing is recorded. Notifications keep their
  * usual range and resume when the feet return to the goal. */
 {
  const int count=notified;
  const gentity_t oldEntity=g_entities[0];
  const uint64_t frame=q.generation=3375;
  memset(a,0,sizeof(*a));memset(cod1Sentients,0,sizeof(cod1Sentients));
  a->alive=a->goal.assigned=a->goal.assignment=a->mapPath.goal=1;
  a->mapPath.directInit=10;a->mapPath.directTree=50;
  a->mapPath.push.frame=3369;a->mapPath.push.selection=5;
  a->mapPath.source=a->scriptedController.currentSource=GSC_MAP_CUSTOM;
  a->mapPath.frame=a->scriptedController.lastSelectionFrame=frame;
  a->scriptedController.timer28=500;a->scriptedController.selectionSerial=6;
  a->turretMount.currentTop=2;a->turretMount.currentStack[0]=4;
  a->turretMount.currentStack[1]=10;a->turretMount.currentStack[2]=COD1_CRITICAL_STATE;
  a->mapPath.category=4;cod1Sentients[0].defaults.goalradius=8;
  a->nativeData.entity.origin[1]=7;
  memcpy(g_entities[0].r.currentOrigin,a->nativeData.entity.origin,12);
  assert(ActorMapGoalFrame(&c)&&notified==count+1&&a->rawGoalCell078f&&!a->mapPath.push.leftFrame);
  a->nativeData.entity.origin[1]=g_entities[0].r.currentOrigin[1]=9;
  changed=1;assert(!ActorMapGoalFrame(&c)&&a->rawGoalCell078f&&!a->mapPath.push.leftFrame);changed=0;
  assert(ActorMapGoalFrame(&c)&&notified==count+1&&!a->rawGoalCell078f&&a->mapPath.push.leftFrame==frame);
  a->mapPath.frame=a->scriptedController.lastSelectionFrame=++q.generation;
  assert(ActorMapGoalFrame(&c)&&notified==count+1&&!a->rawGoalCell078f&&a->mapPath.push.leftFrame==frame);
  a->nativeData.entity.origin[1]=g_entities[0].r.currentOrigin[1]=7;
  assert(ActorMapGoalFrame(&c)&&notified==count+2&&a->rawGoalCell078f&&!a->mapPath.push.leftFrame);
  notified=count;g_entities[0]=oldEntity;
 }
 *a=save;cod1Sentients[0]=old;
}
static cod1ActorCriticalState_t ActorStateQueueKernel(cod1ActorRecord_t*a){return a->critical;}
static void ActorControllerActualRead(cod1ActorRecord_t*a,cod1ActorActualState_t*dst){
 memset(dst,0,sizeof(*dst));
 dst->top=a->turretMount.currentTop;
 for(int k=0;k<=dst->top;k++)dst->stack[k]=a->turretMount.currentStack[k];
 dst->base_entered_ms=50;
}
static void ActorControllerActualCommit(cod1ActorRecord_t*a,const cod1ActorActualState_t*src){
 assert(src->base_entered_ms==50);
 a->turretMount.currentTop=src->top;
 for(int k=0;k<=src->top;k++)a->turretMount.currentStack[k]=src->stack[k];
}
static void ActorStateQueueCommit(cod1ActorRecord_t*a,const cod1ActorCriticalState_t*q){a->critical=*q;}
/* transition deadline */
static int recordPhase(void*ctx,int phase,int state,int related,int*out){
 static const int expected[4][3]={{3,4,8},{1,8,0},{2,8,4},{4,4,8}};
 const int i=(*(int*)ctx)++;
 assert(i<4&&phase==expected[i][0]&&state==expected[i][1]&&related==expected[i][2]);
 *out=0;
 return 1;
}
static void validateStack(cod1ActorRecord_t a){
 int n=0;
 cod1ActorActualState_t actual={{4},0,50};
 cod1ActorStateCallbacks_t host={&n,recordPhase};
 cod1ActorRecord_t bad;
 assert(!ActorMapOrdinaryStack(&a));
 a.turretMount.currentStack[0]=a.critical.stack[0]=4;
 assert(ActorMapOrdinaryStack(&a));
 assert(Cod1ActorCriticalBegin(&a.critical,0)==COD1_CRITICAL_READ_LABEL);
 assert(ActorMapOrdinaryStack(&a));
 bad=a;bad.critical.commands[0].state=9;assert(!ActorMapOrdinaryStack(&bad));
 bad=a;bad.critical.commands[0].operation=3;assert(!ActorMapOrdinaryStack(&bad));
 bad=a;bad.critical.stack[1]=9;assert(!ActorMapOrdinaryStack(&bad));
 bad=a;bad.critical.top=2;assert(!ActorMapOrdinaryStack(&bad));
 bad=a;bad.mapPath.category=1;assert(!ActorMapOrdinaryStack(&bad));
 bad=a;bad.critical.command_count=0;assert(!ActorMapOrdinaryStack(&bad));
 assert(Cod1ActorStateConsume(&actual,&a.critical,100,&host)&&n==2);
 a.turretMount.currentTop=actual.top;
 a.turretMount.currentStack[1]=actual.stack[1];
 assert(actual.top==1&&actual.stack[1]==8&&ActorMapOrdinaryStack(&a));
 bad=a;bad.critical.command_count=1;assert(!ActorMapOrdinaryStack(&bad));
 bad=a;bad.turretMount.currentStack[1]=9;assert(!ActorMapOrdinaryStack(&bad));
 bad=a;bad.turretMount.currentTop=-1;assert(!ActorMapOrdinaryStack(&bad));
 assert(Cod1ActorCriticalEnd(&a.critical,0)==COD1_CRITICAL_LEFT);
 assert(ActorMapOrdinaryStack(&a));
 bad=a;bad.goal.assignment++;
 assert(!ActorMapStopped(&bad)&&ActorMapStopShape(&bad)&&ActorMapOrdinaryStack(&bad));
 bad.goal.assignment-=2;
 assert(!ActorMapStopShape(&bad)&&!ActorMapOrdinaryStack(&bad));
 bad=a;bad.critical.commands[0].state=8;assert(!ActorMapOrdinaryStack(&bad));
 bad=a;bad.critical.command_count=2;assert(!ActorMapOrdinaryStack(&bad));
 assert(Cod1ActorStateConsume(&actual,&a.critical,150,&host)&&n==4);
 a.turretMount.currentTop=actual.top;
 assert(!actual.top&&actual.stack[0]==4&&actual.base_entered_ms==50&&ActorMapOrdinaryStack(&a));
 a.turretMount.currentStack[0]=a.critical.stack[0]=2;
 assert(!ActorMapOrdinaryStack(&a));
 a.combat.active=1;a.combat.receipt=a.goalGraphReceipt;
 assert(ActorMapOrdinaryStack(&a)&&!ActorMapSelectedPath(&a));
 a.mapPath.source=5;a.mapPath.category=4;a.defaults.allocation.cell0120=3;
 assert(ActorMapSelectedPath(&a));
 {
  cod1ActorStateCallbacks_t combat={&a,ActorLocomotionState};
  int result=-1;
  actual.stack[0]=2;
  assert(Cod1ActorCriticalBegin(&a.critical,0)==COD1_CRITICAL_READ_LABEL);
  assert(ActorMapSelectedPath(&a));
  bad=a;bad.critical.commands[0].state=9;assert(!ActorMapSelectedPath(&bad));
  bad=a;bad.mapPath.category=7;assert(!ActorMapSelectedPath(&bad));
  bad=a;bad.pathGraphReceipt=11;assert(!ActorMapSelectedPath(&bad));
  cod1Sentients[0].rawGoal.node0040=12;
  assert(!ActorLocomotionState(&a,COD1_ACTOR_STATE_SUSPEND,2,8,&result));
  cod1Sentients[0].rawGoal.node0040=0;
  assert(!ActorLocomotionState(&a,COD1_ACTOR_STATE_RESUME,2,9,&result));
  level.time=200;
  assert(Cod1ActorStateConsume(&actual,&a.critical,level.time,&combat));
  a.turretMount.currentTop=actual.top;
  a.turretMount.currentStack[1]=actual.stack[1];
  assert(actual.top==1&&actual.stack[1]==8&&ActorMapSelectedPath(&a));
  assert(a.scriptedController.criticalEnteredMs==level.time);
  /* Two animations can hand off before the next selection. A reduced
   * replacement restarts the critical clock without resuming combat. */
  bad=a;bad.critical.native_cell02a4=1;bad.scriptedController.timer28=200;
  assert(Cod1ActorCriticalEnd(&bad.critical,0)==COD1_CRITICAL_LEFT);
  assert(Cod1ActorCriticalBegin(&bad.critical,0)==COD1_CRITICAL_READ_LABEL);
  assert(bad.critical.command_count==1&&bad.critical.commands[0].operation==1&&
         bad.critical.commands[0].state==8&&ActorMapSelectedPath(&bad));
  {
   int valid=0;
   for(int op=0;op<4;op++)for(int state=0;state<12;state++){
    bad.critical.commands[0].operation=op;bad.critical.commands[0].state=state;
    valid+=ActorMapSelectedPath(&bad);
    assert(ActorMapSelectedPath(&bad)==(op==1&&state==8));
   }
   assert(valid==1);
  }
  bad.critical.commands[0].operation=1;bad.critical.commands[0].state=8;
  bad.critical.command_count=2;assert(!ActorMapSelectedPath(&bad));
  bad.critical.command_count=1;level.time=450;
  assert(ActorMapConsumeState(&bad,level.time,0)&&ActorMapSelectedPath(&bad));
  assert(bad.scriptedController.criticalEnteredMs==450&&bad.scriptedController.timer28==200&&
         bad.turretMount.currentTop==1&&bad.turretMount.currentStack[1]==8&&
         !bad.critical.command_count&&bad.critical.top==1&&bad.critical.stack[0]==2);
  level.time=200;
  puts("PASS reduced critical replacement, renewed entry and 47 rejected pairs");
  assert(ActorMapCriticalLimit(level.time-1,level.time)==-1);
  assert(ActorMapCriticalLimit(level.time,-1)==-1);
  for(int delta=0;delta<=10050;delta++){
   int limit=ActorMapCriticalLimit(level.time+delta,level.time);
   assert(limit==(delta?(delta-1)/2500*2500:0));
  }
  bad=a;bad.critical.command_count=1;
  assert(!ActorMapConsumeState(&bad,level.time+10050,1));
  bad=a;bad.turretMount.currentStack[1]=7;
  assert(!ActorMapConsumeState(&bad,level.time+10050,1));
  bad=a;bad.scriptedController.timer28=202;
  assert(ActorMapConsumeState(&bad,level.time+10050,1));
  assert(bad.turretMount.currentTop==0&&bad.turretMount.currentStack[0]==2);
  assert(!bad.critical.top&&!bad.critical.command_count&&bad.critical.stack[0]==2);
  assert(bad.scriptedController.timer28==202&&bad.scriptedController.criticalEnteredMs==200);
  assert(ActorMapSelectedPath(&bad)&&!ActorMapConsumeState(&bad,level.time+10100,1));
  puts("PASS 10051 critical ages, expired pop and retained combat action");
  assert(Cod1ActorCriticalEnd(&a.critical,0)==COD1_CRITICAL_LEFT);
  assert(ActorMapSelectedPath(&a));
  level.time=250;
  assert(Cod1ActorStateConsume(&actual,&a.critical,level.time,&combat));
  a.turretMount.currentTop=actual.top;
  assert(!actual.top&&actual.stack[0]==2&&actual.base_entered_ms==50&&ActorMapSelectedPath(&a));
  assert(a.scriptedController.criticalEnteredMs==200);
  puts("PASS combat MAIN critical push and pop preserve base and entry time");
 }
 a.combat.receipt++;
 assert(!ActorMapSelectedPath(&a));
 puts("PASS stopped MAIN push, suspend, enter, pop, exit, resume and stale queues");
}
typedef struct {cod1ActorLease_t lease;uint64_t runtime,catalog;} C1GARecord;
typedef struct {cod1ActorLease_t lease;uint64_t runtime,catalog;int knownAngle,known144,cell0144,tick;} C1AIRecord;
/* stop override */
static void validateOverride(void){
 /* Signed zero remains a real script value. The ordinary path heading
  * must not replace the retained base or alternate turn. */
 for(unsigned i=0;i<4096;i++){
  float alternate[3]={40,17,i?(float)(i-2048.)/8.f:-0.f},old[3]={30,60,90},out[3]={1,2,3},desired=7;
  for(unsigned j=0;j<8;j++)if(j!=1)assert(!ActorMapFixedHeading(j,30,60,90,alternate,out,&desired));
  assert(desired==7&&out[0]==1&&out[1]==2&&out[2]==3);
  assert(ActorMapFixedHeading(1,30,60,90,alternate,out,&desired));
  assert(!memcmp(old,out,12)&&!memcmp(&desired,alternate+2,4));
  alternate[i%3]=NAN;
  assert(!ActorMapFixedHeading(1,30,60,90,alternate,out,&desired));
 }
 puts("PASS ordinary Actor fixed heading, both angle triples and override ownership");
 cod1ActorLease_t l={3,17};
 C1GARecord r={l,610,56};
 C1AIRecord p={l,610,56,1,1,0,981};
 int i;
 for(i=0;i<8;i++){
  assert(ActorMapOverrideCurrent(&l,&r,&p,i,981,0)==(i>=1&&i<=3));
  assert(ActorMapOverrideCurrent(&l,&r,&p,i,981,1)==(i==1||i==2));
 }
 for(i=0;i<10;i++){
  C1GARecord h=r;
  C1AIRecord v=p;
  switch(i){
  case 0:v.knownAngle=0;break;
  case 1:v.known144=0;break;
  case 2:v.cell0144=1;break;
  case 3:v.lease.actorIndex++;break;
  case 4:v.lease.sentientIndex++;break;
  case 5:h.lease.actorIndex++;break;
  case 6:h.runtime++;break;
  case 7:v.catalog++;break;
  case 8:v.tick++;break;
  case 9:v.tick=-1;break;
  }
  assert(!ActorMapOverrideCurrent(&l,&h,&v,1,981,0));
  assert(!ActorMapOverrideCurrent(&l,&h,&v,2,981,0));
  assert(!ActorMapOverrideCurrent(&l,&h,&v,3,981,0));
  assert(!ActorMapOverrideCurrent(&l,&h,&v,1,981,1));
  assert(!ActorMapOverrideCurrent(&l,&h,&v,2,981,1));
 }
}

static void validatePainStack(cod1ActorRecord_t a){
 cod1ActorRecord_t bad;
 a.critical.native_cell02a4=1;
 a.combat.active=1;a.combat.receipt=a.goalGraphReceipt;
 a.turretMount.currentStack[0]=a.critical.stack[0]=2;
 a.mapPath.source=GSC_MAP_COMBAT;a.mapPath.category=4;a.defaults.allocation.cell0120=3;
 assert(ActorMapSelectedPath(&a));
 assert(Cod1ActorPlanPush(&a.critical,7)==1&&ActorMapSelectedPath(&a));
 bad=a;bad.critical.commands[0].operation=1;assert(!ActorMapOrdinaryStack(&bad));
 bad=a;bad.alive=0;assert(!ActorMapOrdinaryStack(&bad));
 bad=a;bad.combat.receipt++;assert(!ActorMapOrdinaryStack(&bad));
 bad=a;bad.turretMount.currentTop=1;bad.turretMount.currentStack[1]=8;
 bad.critical.commands[0].operation=1;assert(ActorMapOrdinaryStack(&bad));
 bad.turretMount.currentStack[1]=9;assert(!ActorMapOrdinaryStack(&bad));
 a.critical.command_count=0;a.turretMount.currentTop=1;a.turretMount.currentStack[1]=7;
 assert(!ActorMapOrdinaryStack(&a));
 a.scriptedController.force250=1;a.scriptedController.currentSource=GSC_MAP_COMBAT;
 assert(ActorMapOrdinaryStack(&a)&&!ActorMapSelectedPath(&a));
 a.mapPath.source=GSC_MAP_PAIN;a.defaults.allocation.cell0120=1;
 a.scriptedController.currentSource=GSC_MAP_PAIN;a.scriptedController.force250=0;
 assert(ActorMapSelectedPath(&a));
 bad=a;bad.pathGraphReceipt=11;assert(!ActorMapSelectedPath(&bad));
 bad=a;bad.mapPath.category=7;assert(!ActorMapSelectedPath(&bad));
 bad=a;bad.defaults.allocation.cell0120=3;assert(!ActorMapSelectedPath(&bad));
 bad=a;bad.critical.stack[0]=bad.turretMount.currentStack[0]=1;
 assert(ActorMapSelectedPath(&bad));bad.turretMount.claimedNode40=1;
 assert(!ActorMapSelectedPath(&bad));
 bad=a;bad.critical.stack[0]=bad.turretMount.currentStack[0]=4;
 bad.combat.active=0;assert(ActorMapSelectedPath(&bad));
 assert(Cod1ActorPlanPush(&a.critical,7)==1&&a.critical.commands[0].operation==1);
 assert(ActorMapSelectedPath(&a));a.critical.commands[0].operation=2;
 assert(!ActorMapSelectedPath(&a));
}
/* Pegasus Day, actor 189. Both the outgoing stance command and the
 * suspended STOP must still see state 8 and the same occupied cover. */
static void validateCoverPain(cod1ActorRecord_t a){
 cod1ActorRecord_t bad;
 a.critical.native_cell02a4=1;
 a.scriptedController.selectionSerial=58;
 a.scriptedController.lastSelectionFrame=a.mapPath.frame=2398;
 a.scriptedController.currentSource=a.mapPath.source=1;
 a.mapPath.category=a.defaults.allocation.cell025c=7;
 a.mapPath.kind=0;a.pathGraphReceipt=0;memset(a.defaults.pathWords,0,C1PF_BYTES);
 a.turretMount.currentTop=a.critical.top=1;
 a.turretMount.currentStack[1]=a.critical.stack[1]=8;
 assert(ActorMapStopped(&a)&&ActorMapCombatStopped(&a)&&ActorMapSelectedPath(&a));
 assert(Cod1ActorPlanPush(&a.critical,7)==1&&ActorMapSelectedPath(&a));
 assert(Cod1ActorCriticalBegin(&a.critical,0)==COD1_CRITICAL_READ_LABEL);
 assert(ActorMapPainCritical(&a)&&ActorMapSelectedPath(&a)&&ActorMapInterruptRow(&a)==8);
#define BAD_COVER_PAIN(edit) do{bad=a;edit;assert(!ActorMapOrdinaryStack(&bad)&&!ActorMapSelectedPath(&bad));}while(0)
 BAD_COVER_PAIN(bad.scriptedController.painHeldNode=12);
 BAD_COVER_PAIN(bad.scriptedController.currentSource=GSC_MAP_COMBAT);
 BAD_COVER_PAIN(bad.scriptedController.currentSource=bad.mapPath.source=3);
 BAD_COVER_PAIN(bad.scriptedController.selectionSerial=0);
 BAD_COVER_PAIN(bad.scriptedController.timer28=101);
 BAD_COVER_PAIN(bad.turretMount.claimedNode40=0);
 BAD_COVER_PAIN(bad.turretMount.currentStack[0]=2);
 BAD_COVER_PAIN(bad.critical.stack[0]=2);
 BAD_COVER_PAIN(bad.mapPath.category=4);
 BAD_COVER_PAIN(bad.mapPath.kind=1);
 BAD_COVER_PAIN(bad.defaults.allocation.cell0120=3);
 BAD_COVER_PAIN(bad.mapPath.frame=0);
 BAD_COVER_PAIN(bad.pathPlanning=1);
 BAD_COVER_PAIN(C1PFSetShort(bad.defaults.pathWords,0x380,1));
 BAD_COVER_PAIN(++bad.goal.assignment);
 a.turretMount.currentTop=2;a.turretMount.currentStack[1]=7;a.turretMount.currentStack[2]=8;
 a.critical.command_count=0;a.scriptedController.painHeldNode=12;
 ActorMapStageCritical(&a,2399);
 assert(ActorMapPainCritical(&a)&&ActorMapSelectedPath(&a)&&ActorMapInterruptRow(&a)==8);
 BAD_COVER_PAIN(bad.scriptedController.painHeldNode=0);
 BAD_COVER_PAIN(++bad.scriptedController.painHeldNode);
 assert(Cod1ActorCriticalEnd(&a.critical,0)==COD1_CRITICAL_LEFT);
 assert(ActorMapSelectedPath(&a)&&ActorMapInterruptRow(&a)==8);
 BAD_COVER_PAIN(bad.scriptedController.painHeldNode=0);
#undef BAD_COVER_PAIN
 puts("PASS cover STOP retains the same claim and stance through injury, suspension and queued POP");
}
static void validateTravel(cod1ActorRecord_t src){
 int n=0;
 for(int paired=0;paired<=1;paired++)for(int orient=2;orient<=4;orient+=2)
 for(int remain=1;remain<=500;remain++){
  cod1ActorRecord_t a=src,bad;
  unsigned char saved[C1PF_BYTES];
  a.positionPostinit=1;a.pathGraphReceipt=a.goalGraphReceipt;
  a.defaults.allocation.cell0120=orient;
  a.turretMount.currentStack[0]=a.critical.stack[0]=4;
  C1PFSetShort(a.defaults.pathWords,0x380,3);
  C1PFSetShort(a.defaults.pathWords,0x382,3);
  C1PFSetShort(a.defaults.pathWords,0x38a,paired?21:2047);
  memcpy(saved,a.defaults.pathWords,sizeof(saved));
  a.avoidance77c.owner.slot=21;a.pair=paired;a.mapPath.singleWait=!paired;
  level.time=11000;a.mapPath.timeout=level.time+remain;
  assert(ActorMapTravelStop(&a,level.time)&&!ActorMapStopped(&a));
  assert(ActorMapCombatWait(&a,level.time)&&!ActorMapCombatWait(&a,a.mapPath.timeout));
  {
   cod1ActorRecord_t rest=a;
   rest.pathGraphReceipt=0;C1PFSetWord(rest.defaults.pathWords,0x380,0);
   assert(ActorMapOrdinaryWait(&rest,level.time)&&ActorMapCombatWait(&rest,level.time));
   assert(ActorMapStopped(&rest)&&!ActorMapTravelStop(&rest,level.time));
   assert(!ActorMapOrdinaryWait(&rest,rest.mapPath.timeout));
   bad=rest;bad.pair=-1;assert(!ActorMapOrdinaryWait(&bad,level.time));
   bad=rest;bad.pair=!paired;assert(!ActorMapOrdinaryWait(&bad,level.time));
   bad=rest;bad.positionPostinit=0;assert(!ActorMapOrdinaryWait(&bad,level.time));
   bad=rest;bad.mapPath.timeout=level.time+501;assert(!ActorMapOrdinaryWait(&bad,level.time));
   bad=rest;bad.mapPath.source=3;assert(!ActorMapOrdinaryWait(&bad,level.time));
   bad.mapPath.contact.serial=21;
   assert(ActorMapStopped(&bad)&&ActorMapOrdinaryWait(&bad,level.time)&&ActorMapSelectedPath(&bad));
   bad.mapPath.contact.serial=0;bad.scriptedController.currentSource=3;
   bad.scriptedController.lastSelectionFrame=bad.mapPath.frame;bad.scriptedController.selectionSerial=9;
   assert(ActorMapStopped(&bad)&&ActorMapOrdinaryWait(&bad,level.time));
   bad.scriptedController.lastSelectionFrame++;assert(!ActorMapStopped(&bad));
   bad=rest;bad.mapPath.category=1;assert(!ActorMapOrdinaryWait(&bad,level.time));
   bad=rest;bad.pathPlanning=1;assert(!ActorMapOrdinaryWait(&bad,level.time));
   bad=rest;bad.alive=0;assert(!ActorMapOrdinaryWait(&bad,level.time));
  }
  bad=a;bad.mapPath.timeout=level.time+501;assert(!ActorMapCombatWait(&bad,level.time));
  bad=a;bad.pair=-1;assert(!ActorMapCombatWait(&bad,level.time));
  bad=a;bad.pair=!a.pair;assert(!ActorMapCombatWait(&bad,level.time));
  bad=a;bad.critical.stack[0]=2;assert(!ActorMapCombatWait(&bad,level.time));
  bad=a;bad.turretMount.currentStack[0]=2;assert(!ActorMapCombatWait(&bad,level.time));
  bad=a;bad.pathGraphReceipt++;assert(!ActorMapCombatWait(&bad,level.time));
  bad=a;bad.goal.assignment++;assert(!ActorMapCombatWait(&bad,level.time));
  bad=a;bad.mapPath.source=3;assert(!ActorMapCombatWait(&bad,level.time));
  bad=a;bad.combat.active=1;assert(!ActorMapCombatWait(&bad,level.time));
  assert(Cod1ActorCriticalBegin(&a.critical,0)==COD1_CRITICAL_READ_LABEL);
  assert(ActorMapOrdinaryStack(&a)&&ActorMapSelectedPath(&a));
  bad=a;bad.pathPlanning=1;assert(!ActorMapOrdinaryStack(&bad));
  bad=a;bad.positionPostinit=0;assert(!ActorMapOrdinaryStack(&bad));
  bad=a;bad.defaults.allocation.cell0120=3;assert(!ActorMapOrdinaryStack(&bad));
  bad=a;bad.mapPath.timeout=level.time+501;assert(!ActorMapOrdinaryStack(&bad));
  bad=a;bad.pair=-1;assert(!ActorMapOrdinaryStack(&bad));
  bad=a;bad.pair=!a.pair;assert(!ActorMapOrdinaryStack(&bad));
  bad=a;bad.pathGraphReceipt++;assert(!ActorMapOrdinaryStack(&bad));
  bad=a;bad.goal.assignment++;assert(!ActorMapOrdinaryStack(&bad));
  bad=a;bad.mapPath.category=1;assert(!ActorMapOrdinaryStack(&bad));
  bad=a;bad.mapPath.kind=1;assert(!ActorMapOrdinaryStack(&bad));
  bad=a;bad.critical.commands[0].state=9;assert(!ActorMapOrdinaryStack(&bad));
  bad=a;bad.alive=0;assert(!ActorMapOrdinaryStack(&bad));
  if(!paired&&remain==50){
   /* 53545 keeps +6FE and renews +770 for a single tick on contact.
    * 4E187 may release the peer before the queued PUSH is consumed. */
   C1AF14Frame v={0};
   C1AF14Stage step;
   /* Follow trace at 143300. The previous pair with 203 was already
    * released, leaving the same tail on a five-point route. */
   const int priorTick=level.time;
   v.now=143300;v.timeout=143300;v.category=7;v.nonzero11d0=v.empty778=1;
   v.members[0].kind=v.members[1].kind=C1AF14_ACTOR;
   v.members[0].slot=207;v.members[1].slot=203;
   for(int i=2;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
   for(int source=1;source<=3;source+=2)for(int held=0;held<2;held++){
    cod1ActorRecord_t q=a,prior;
    q.goal.assigned=0;q.goal.assignment=q.mapPath.goal=1;
    q.scriptedController.timer28=500;
    C1PFSetShort(q.defaults.pathWords,0x380,5);
    C1PFSetShort(q.defaults.pathWords,0x382,5);
    C1PFSetShort(q.defaults.pathWords,0x38a,203);
    assert(C1AF14Resolve(q.defaults.pathWords,&v,&step)&&step.store770&&
      step.timeout==143350&&step.tail==203&&!step.store6fe&&!step.links[v.owner].driver);
    q.mapPath.timeout=step.timeout;q.scriptedController.currentSource=q.mapPath.source=source;
    q.scriptedController.selectionSerial=25;q.scriptedController.lastSelectionFrame=q.mapPath.frame;
    q.mapPath.contact.serial=held?18:0;
    level.time=step.timeout;prior=q;
    assert(!ActorMapCriticalStopOwner(&q)&&ActorMapTravelStop(&q,level.time));
    assert(ActorMapOrdinaryStack(&q)&&ActorMapSelectedPath(&q)&&!ActorMapCombatWait(&q,level.time));
    assert(!ActorMapTravelStop(&q,level.time+1)&&!memcmp(&q,&prior,sizeof(q)));
    cod1ActorRecord_t singlePain=q;
    singlePain.critical.commands[0].state=singlePain.critical.stack[1]=7;
    assert(ActorMapTravelStop(&singlePain,level.time)&&ActorMapOrdinaryStack(&singlePain));
    assert(!ActorMapTravelStop(&singlePain,level.time+1));
#define REFUSE_SINGLE(op) do{bad=q;op;assert(!ActorMapTravelStop(&bad,level.time));}while(0)
    REFUSE_SINGLE(bad.critical.command_count=0);
    REFUSE_SINGLE(bad.critical.commands[0].operation=1);
    REFUSE_SINGLE(bad.critical.commands[0].state=7);
    REFUSE_SINGLE(bad.turretMount.currentStack[0]=2);
    REFUSE_SINGLE(bad.scriptedController.selectionSerial=0);
    REFUSE_SINGLE(bad.scriptedController.currentSource=2);
    REFUSE_SINGLE(bad.scriptedController.lastSelectionFrame--);
    REFUSE_SINGLE(bad.mapPath.timeout=0);
    REFUSE_SINGLE(bad.mapPath.singleWait=2);
    REFUSE_SINGLE(bad.mapPath.singleWait=0;bad.mapPath.contact.serial=0);
    REFUSE_SINGLE(bad.mapPath.goal++);
    REFUSE_SINGLE(bad.pathGraphReceipt++);
    REFUSE_SINGLE(bad.pair=-1);
    REFUSE_SINGLE(bad.pair=1);
    REFUSE_SINGLE(C1PFSetShort(bad.defaults.pathWords,0x38a,2046));
#undef REFUSE_SINGLE
    assert(ActorMapConsumeState(&q,level.time,0)&&ActorMapCriticalStopOwner(&q));
    assert(ActorMapOrdinaryStack(&q)&&!ActorMapCombatWait(&q,level.time));
    assert(q.mapPath.timeout==level.time&&!memcmp(prior.defaults.pathWords,q.defaults.pathWords,C1PF_BYTES));
    level.time=priorTick;
   }
  }
  if(paired&&remain==500){
   for(int source=1;source<=3;source+=2)for(int pair=1;pair<=2;pair++){
    cod1ActorRecord_t q=a;
    q.pair=pair;q.scriptedController.currentSource=q.mapPath.source=source;
    q.scriptedController.selectionSerial=9;
    q.scriptedController.lastSelectionFrame=q.mapPath.frame;
    q.mapPath.contact.serial=18;
    level.time=q.mapPath.timeout;
    assert(!ActorMapCriticalStopOwner(&q)&&ActorMapTravelStop(&q,level.time));
    assert(ActorMapOrdinaryStack(&q)&&!ActorMapCombatWait(&q,level.time));
    assert(!ActorMapTravelStop(&q,level.time+1));
#define REFUSE_QUEUED_STOP(op) do{bad=q;op;assert(!ActorMapTravelStop(&bad,level.time));}while(0)
    REFUSE_QUEUED_STOP(bad.critical.command_count=0);
    REFUSE_QUEUED_STOP(bad.critical.command_count=2);
    REFUSE_QUEUED_STOP(bad.critical.commands[0].operation=1);
    REFUSE_QUEUED_STOP(bad.critical.commands[0].state=7);
    REFUSE_QUEUED_STOP(bad.critical.top=0);
    REFUSE_QUEUED_STOP(bad.critical.stack[1]=7);
    REFUSE_QUEUED_STOP(bad.critical.stack[0]=1);
    REFUSE_QUEUED_STOP(bad.turretMount.currentStack[0]=2);
    REFUSE_QUEUED_STOP(bad.turretMount.currentTop=1;bad.turretMount.currentStack[1]=7);
    REFUSE_QUEUED_STOP(bad.scriptedController.selectionSerial=0);
    REFUSE_QUEUED_STOP(bad.scriptedController.currentSource=2);
    REFUSE_QUEUED_STOP(bad.scriptedController.lastSelectionFrame--);
    REFUSE_QUEUED_STOP(bad.mapPath.singleWait=1);
    REFUSE_QUEUED_STOP(bad.mapPath.goal++);
    REFUSE_QUEUED_STOP(bad.pathGraphReceipt++);
    REFUSE_QUEUED_STOP(bad.pair=-1);
    REFUSE_QUEUED_STOP(C1PFSetShort(bad.defaults.pathWords,0x38a,pair==1?22:0));
#undef REFUSE_QUEUED_STOP
    /* A player grenade can queue a reaction on the last tick of a
     * paired stop. The path survives until ENTER7 consumes that PUSH. */
    {
     cod1ActorRecord_t injured=q,prior;
     injured.critical.stack[1]=injured.critical.commands[0].state=7;
     injured.mapPath.contact.serial=0;
     injured.mapPath.timeout=15050;
     injured.scriptedController.timer28=500;
     injured.scriptedController.lastSelectionFrame=injured.mapPath.frame=285;
     C1PFSetShort(injured.defaults.pathWords,0x380,2);
     C1PFSetShort(injured.defaults.pathWords,0x382,2);
     level.time=15050;prior=injured;
     assert(ActorMapTravelStop(&injured,level.time)&&ActorMapOrdinaryStack(&injured));
     assert(!ActorMapTravelStop(&injured,level.time+1)&&!memcmp(&prior,&injured,sizeof(prior)));
#define PAIN_STOP_BAD(op) do{bad=injured;op;assert(!ActorMapTravelStop(&bad,level.time));}while(0)
     PAIN_STOP_BAD(bad.critical.stack[1]=8);PAIN_STOP_BAD(bad.critical.commands[0].state=8);
     PAIN_STOP_BAD(bad.critical.stack[1]=bad.critical.commands[0].state=9);
     PAIN_STOP_BAD(bad.critical.commands[0].operation=1);PAIN_STOP_BAD(++bad.critical.command_count);
     PAIN_STOP_BAD(++bad.mapPath.frame);PAIN_STOP_BAD(++bad.goal.assignment);
     PAIN_STOP_BAD(++bad.pathGraphReceipt);PAIN_STOP_BAD(bad.pair=-1);
#undef PAIN_STOP_BAD
     level.time=q.mapPath.timeout;
    }
    assert(ActorMapConsumeState(&q,level.time,0)&&ActorMapCriticalStopOwner(&q));
    assert(ActorMapOrdinaryStack(&q)&&!ActorMapCombatWait(&q,level.time));
    assert(q.mapPath.timeout==level.time&&!memcmp(saved,q.defaults.pathWords,sizeof(saved)));
    level.time=11000;
   }
  }
  bad=a;C1PFSetShort(bad.defaults.pathWords,0x380,4);assert(!ActorMapOrdinaryStack(&bad));
  assert(ActorMapConsumeState(&a,level.time,0)&&a.turretMount.currentTop==1);
  assert(ActorMapOrdinaryStack(&a)&&ActorMapTravelStop(&a,level.time));
  {
   cod1ActorRecord_t overlay=a;
   overlay.scriptedController.currentSource=1;
   overlay.scriptedController.selectionSerial=3;
   overlay.scriptedController.lastSelectionFrame=overlay.mapPath.frame;
   level.time+=remain;
   assert(ActorMapTravelStop(&overlay,level.time)&&ActorMapOrdinaryStack(&overlay));
   bad=overlay;C1PFSetShort(bad.defaults.pathWords,0x38a,2046);
   assert(!ActorMapTravelStop(&bad,level.time));
   if(paired){
    bad=overlay;bad.scriptedController.lastSelectionFrame++;
    assert(!ActorMapOrdinaryStack(&bad));
    bad=overlay;bad.pair=-1;assert(!ActorMapOrdinaryStack(&bad));
   }
   level.time+=50;overlay.mapPath.frame++;
   assert(ActorMapOrdinaryStack(&overlay)&&ActorMapSelectedPath(&overlay));
   assert(!ActorMapCombatWait(&overlay,level.time));
   assert(Cod1ActorCriticalEnd(&overlay.critical,0)==COD1_CRITICAL_LEFT);
   assert(ActorMapOrdinaryStack(&overlay)&&ActorMapConsumeState(&overlay,level.time,0));
   assert(!ActorMapCriticalStopOwner(&overlay)&&!memcmp(overlay.defaults.pathWords,saved,sizeof(saved)));
   assert(overlay.mapPath.timeout==11000+remain);
   level.time=11000;
  }
  bad=a;bad.mapPath.source=3;bad.mapPath.contact.serial=17;
  assert(ActorMapOrdinaryStack(&bad)&&ActorMapTravelStop(&bad,level.time));
  bad.mapPath.source=2;assert(!ActorMapOrdinaryStack(&bad));
  assert(Cod1ActorCriticalEnd(&a.critical,0)==COD1_CRITICAL_LEFT);
  assert(ActorMapOrdinaryStack(&a)&&ActorMapConsumeState(&a,level.time,0));
  assert(!a.turretMount.currentTop&&ActorMapOrdinaryStack(&a)&&!ActorMapStopped(&a));
  assert(!memcmp(a.defaults.pathWords,saved,sizeof(saved)));
  assert(C1PFShort(a.defaults.pathWords,0x380)==3&&a.mapPath.timeout==level.time+remain);
  ++n;
 }
 printf("PASS retained stop transitions=%d invalid=%d\n",n,n*13);
}
static void validateStop(void){
 validateOverride();
 assert(ActorMapInterestMode(0,44,-120)==1&&ActorMapInterestMode(1,-0.0f,0)==1);
 assert(!ActorMapInterestMode(2,0,.001f)&&!ActorMapInterestMode(1,-60,0));
 assert(ActorMapInterestMode(0,NAN,0)<0&&ActorMapInterestMode(7,0,INFINITY)<0);
 cod1ActorRecord_t src={0};
 R243StanceGameFrame f={0};
 int allowed,i,mask,bit;
 src.alive=1;src.goalGraphReceipt=11;src.goal.assigned=1;src.goal.assignment=12;
 src.mapPath.goal=12;src.mapPath.source=1;src.mapPath.category=7;src.mapPath.frame=99;
 C1PFSetShort(src.defaults.pathWords,0x386,1);
 cod1Actors[0]=src;
 validateTravel(src);
 validateStack(src);
 validatePainStack(src);
 for(int source=2;source<=3;++source){
  cod1ActorRecord_t moving=src,bad;
  moving.turretMount.currentStack[0]=moving.critical.stack[0]=4;
  moving.pathGraphReceipt=moving.goalGraphReceipt;
  moving.mapPath.category=1;moving.mapPath.source=source;
  moving.defaults.allocation.cell0120=4;
  C1PFSetShort(moving.defaults.pathWords,0x380,4);
  C1PFSetShort(moving.defaults.pathWords,0x382,4);
  assert(Cod1ActorCriticalBegin(&moving.critical,0)==COD1_CRITICAL_READ_LABEL);
  assert(ActorMapOrdinaryStack(&moving)&&!ActorMapStopped(&moving));
  bad=moving;bad.mapPath.goal++;assert(!ActorMapOrdinaryStack(&bad));
  bad=moving;bad.goal.assignment++;assert(!ActorMapOrdinaryStack(&bad));
  bad=moving;bad.pathGraphReceipt++;assert(!ActorMapOrdinaryStack(&bad));
  bad=moving;bad.mapPath.kind=1;assert(!ActorMapOrdinaryStack(&bad));
  bad=moving;bad.mapPath.category=7;assert(!ActorMapOrdinaryStack(&bad));
  bad=moving;bad.mapPath.source=1;assert(!ActorMapOrdinaryStack(&bad));
  bad=moving;bad.defaults.allocation.cell0120=3;assert(!ActorMapOrdinaryStack(&bad));
  bad=moving;bad.pathPlanning=1;assert(!ActorMapOrdinaryStack(&bad));
  bad=moving;bad.alive=0;assert(!ActorMapOrdinaryStack(&bad));
  bad=moving;C1PFSetShort(bad.defaults.pathWords,0x380,0);assert(!ActorMapOrdinaryStack(&bad));
  level.time=600;assert(ActorMapConsumeState(&moving,level.time,0));
  assert(ActorMapOrdinaryStack(&moving)&&moving.turretMount.currentTop==1);
  /* setgoalnode in a held transition changes the target between the
   * preceding goal notification and the next ordinary Think. */
  {
   cod1ActorRecord_t q=moving;
   C1PostinitPosition order={0};
   const float target[3]={128,16,0};
   C1MCRequest tick={q.mapPath.frame+1,650};
   C1MapPoseCall publish={0};
   cod1ActorRecord_t saved=cod1Actors[0];
   cod1SentientRecord_t original=cod1Sentients[0];
   const int before=notified;
   q.scriptedController.actorSerial=q.serial=9;
   q.scriptedController.entered=1;
   q.scriptedController.currentSource=q.mapPath.source;
   q.scriptedController.lastSelectionFrame=q.mapPath.frame;
   q.scriptedController.selectionSerial=13;
   q.scriptedController.timer28=500;
   q.defaults.allocation.cell025c=1;
   order.cell78f=1;order.radius=32;
   order.path6f4=C1PFWord(q.defaults.pathWords,0x380);
   order.cursor6fa=C1PFShort(q.defaults.pathWords,0x386);
   assert(ActorMapCriticalRoute(&q)&&!ActorMapHeldTravelGoal(&q));
   assert(C1RunningNodeTargetApply(&order,target)&&!order.path6f4&&!order.cell78f);
   C1PFSetWord(q.defaults.pathWords,0x380,order.path6f4);
   q.pathGraphReceipt=0;
   assert(!ActorMapOrdinaryStack(&q));
   q.goal.changed=1;++q.goal.assignment;
   assert(ActorMapChangedTravelGoal(&q)&&!ActorMapHeldTravelGoal(&q)&&ActorMapOrdinaryStack(&q));
   assert(!ActorMapSelectedPath(&q)&&!ActorMapStopped(&q));
   {
    cod1ActorRecord_t pending=q;
    pending.turretMount.currentTop=0;pending.critical.top=0;
    assert(Cod1ActorCriticalBegin(&pending.critical,0)==COD1_CRITICAL_READ_LABEL);
    assert(ActorMapOrdinaryStack(&pending)&&ActorMapChangedTravelGoal(&pending));
    assert(!ActorMapHeldTravelGoal(&pending)&&!ActorMapSelectedPath(&pending));
    bad=pending;bad.critical.commands[0].operation=1;assert(!ActorMapChangedTravelGoal(&bad));
    bad=pending;bad.critical.commands[0].state=7;assert(!ActorMapChangedTravelGoal(&bad));
    bad=pending;bad.critical.command_count=0;assert(!ActorMapChangedTravelGoal(&bad));
    level.time=650;
    assert(ActorMapConsumeState(&pending,level.time,0)&&ActorMapChangedTravelGoal(&pending));
    assert(pending.turretMount.currentTop==1&&pending.scriptedController.criticalEnteredMs==650);
   }
#define NO_HELD(change) do{bad=q;change;assert(!ActorMapChangedTravelGoal(&bad));}while(0)
   NO_HELD(bad.alive=0);NO_HELD(++bad.scriptedController.actorSerial);
   NO_HELD(bad.serial=bad.scriptedController.actorSerial=0);
   NO_HELD(bad.scriptedController.entered=0);NO_HELD(bad.scriptedController.invalid=1);
   NO_HELD(bad.scriptedController.force250=1);
   NO_HELD(bad.scriptedController.selectionSerial=0);
   NO_HELD(bad.scriptedController.currentSource=1);
   NO_HELD(bad.scriptedController.nativeClass268=1);
   NO_HELD(bad.mapPath.source=1);NO_HELD(bad.mapPath.kind=1);
   NO_HELD(bad.mapPath.category=7);NO_HELD(bad.defaults.allocation.cell025c=7);
   NO_HELD(bad.nativeMode264=1);NO_HELD(bad.defaults.allocation.cell0120=3);
   NO_HELD(bad.goal.assigned=0);NO_HELD(bad.goal.changed=0);
   NO_HELD(++bad.goal.assignment);NO_HELD(--bad.goal.assignment);
   NO_HELD(bad.positionAssignment=bad.goal.assignment);
   NO_HELD(bad.mapPath.goal=0);NO_HELD(bad.mapPath.frame--);
   NO_HELD(bad.mapPath.frame+=2);NO_HELD(bad.scriptedController.lastSelectionFrame=0);
   NO_HELD(bad.goalGraphReceipt=0);NO_HELD(bad.pathGraphReceipt=bad.goalGraphReceipt);
   NO_HELD(bad.pathPlanning=1);
   NO_HELD(C1PFSetShort(bad.defaults.pathWords,0x380,1));
   NO_HELD(C1PFSetShort(bad.defaults.pathWords,0x382,1));
   NO_HELD(bad.turretMount.claimedNode40=1);NO_HELD(bad.turretMount.mounted=1);
   NO_HELD(bad.mapPath.contact.serial=1);NO_HELD(bad.mapPath.timeout=50);
   NO_HELD(bad.mapPath.singleWait=1);NO_HELD(bad.combat.active=1);
   NO_HELD(bad.turretMount.currentStack[0]=2);NO_HELD(bad.critical.stack[0]=2);
   NO_HELD(bad.turretMount.currentStack[1]=7);NO_HELD(bad.critical.stack[1]=7);
   NO_HELD(bad.turretMount.currentTop=0);NO_HELD(bad.critical.top=0);
   NO_HELD(bad.critical.command_count=1);
   /* A detour can end at an authored node after the yield expired.
    * The next node write retires both path counts and +774 but leaves
    * the historical +6FE slot. It must not rebind that slot. */
   {
    cod1ActorRecord_t held=q;
    const int oldTime=level.time;
    level.time=40050;held.mapPath.timeout=39000;
    held.mapPath.replacement=held.goal.assignment;held.defaults.allocation.cell0120=2;
    ActorMapSelectCategory(&held,0);ActorFinishCategory(&held);
    C1PFSetShort(held.defaults.pathWords,0x38a,239);
    assert(ActorMapChangedTravelGoal(&held)&&ActorMapOrdinaryStack(&held));
    assert(!ActorMapSelectedPath(&held)&&!ActorMapHeldTravelGoal(&held));
#define NO_NODE_HOLD(change) do{bad=held;change;assert(!ActorMapChangedTravelGoal(&bad));}while(0)
    NO_NODE_HOLD(bad.mapPath.timeout=level.time);NO_NODE_HOLD(bad.mapPath.timeout=-1);
    NO_NODE_HOLD(bad.mapPath.timeout=level.time+1);NO_NODE_HOLD(bad.pair=1);
    NO_NODE_HOLD(bad.pair=-1);NO_NODE_HOLD(bad.mapPath.singleWait=1);
    NO_NODE_HOLD(bad.mapPath.contact.serial=1);NO_NODE_HOLD(bad.defaults.cell0774=40850);
    NO_NODE_HOLD(bad.turretMount.currentTop=0);NO_NODE_HOLD(bad.critical.top=0);
    NO_NODE_HOLD(bad.critical.command_count=1);NO_NODE_HOLD(bad.critical.stack[1]=7);
    NO_NODE_HOLD(bad.scriptedController.timer28=215);NO_NODE_HOLD(bad.combat.coverRoot=3);
    NO_NODE_HOLD(++bad.scriptedController.lastCategory258);NO_NODE_HOLD(bad.scriptedController.requestedCategory260=1);
    NO_NODE_HOLD(bad.combat.receipt=1);NO_NODE_HOLD(bad.turretMount.claimedNode40=1);
    NO_NODE_HOLD(bad.defaults.allocation.cell0120=4);NO_NODE_HOLD(--bad.mapPath.replacement);
    NO_NODE_HOLD(bad.positionAssignment=bad.goal.assignment);NO_NODE_HOLD(bad.pathGraphReceipt=bad.goalGraphReceipt);
    NO_NODE_HOLD(C1PFSetShort(bad.defaults.pathWords,0x382,1));
    NO_NODE_HOLD(C1PFSetShort(bad.defaults.pathWords,0x38a,0));
    NO_NODE_HOLD(C1PFSetShort(bad.defaults.pathWords,0x38a,2046));
    NO_NODE_HOLD(C1PFSetShort(bad.defaults.pathWords,0x38a,2047));
    NO_NODE_HOLD(C1PFSetShort(bad.defaults.pathWords,0x38a,-1));
#undef NO_NODE_HOLD
    /* A completed detour can also clear +6FE before the changed
     * node arrives. Only a queued POP of that gait owns this case. */
    for(int orient=2;orient<=4;orient+=2){
     cod1ActorRecord_t x=held;
     x.defaults.allocation.cell0120=orient;
     level.time=orient==2?33300:62850;x.mapPath.timeout=orient==2?32800:26650;
     C1PFSetShort(x.defaults.pathWords,0x38a,2047);
     assert(!ActorMapOrdinaryStack(&x));
     assert(Cod1ActorCriticalEnd(&x.critical,0)==COD1_CRITICAL_LEFT);
     assert(ActorMapOrdinaryStack(&x)&&ActorMapChangedTravelGoal(&x));
     assert(!ActorMapSelectedPath(&x)&&!ActorMapHeldTravelGoal(&x)&&!ActorMapOrdinaryWait(&x,level.time));
     for(int op=0;op<4;op++)for(int state=0;state<12;state++){
      bad=x;bad.critical.commands[0].operation=op;bad.critical.commands[0].state=state;
      assert(ActorMapOrdinaryStack(&bad)==(op==3&&!state));
     }
#define NO_NODE_POP(change) do{bad=x;change;assert(!ActorMapOrdinaryStack(&bad));}while(0)
     NO_NODE_POP(bad.mapPath.timeout=level.time);NO_NODE_POP(bad.mapPath.timeout=level.time+1);
     NO_NODE_POP(bad.mapPath.timeout=-1);NO_NODE_POP(bad.pair=1);NO_NODE_POP(bad.pair=-1);
     NO_NODE_POP(bad.mapPath.contact.serial=1);NO_NODE_POP(bad.mapPath.singleWait=1);
     NO_NODE_POP(bad.defaults.cell0774=level.time+600);NO_NODE_POP(bad.defaults.allocation.cell0120=3);
     NO_NODE_POP(bad.scriptedController.timer28=215);NO_NODE_POP(bad.scriptedController.lastCategory258=7);
     NO_NODE_POP(bad.scriptedController.requestedCategory260=7);
     /* WALK can separately own a STOP pose. Neither gait can use
      * a STOP as the outgoing category-1 selection. */
     bad=x;bad.mapPath.category=7;
     assert(!ActorMapChangedTravelGoal(&bad)&&ActorMapOrdinaryStack(&bad)==(source==3));
     NO_NODE_POP(bad.critical.top=1);NO_NODE_POP(bad.turretMount.currentTop=0);
     NO_NODE_POP(bad.critical.command_count=0);NO_NODE_POP(bad.critical.command_count=2);
     NO_NODE_POP(bad.turretMount.currentStack[1]=7);NO_NODE_POP(bad.turretMount.claimedNode40=1);
     NO_NODE_POP(bad.combat.coverRoot=3);NO_NODE_POP(bad.combat.receipt=1);
     NO_NODE_POP(--bad.mapPath.replacement);NO_NODE_POP(bad.goal.changed=0);
     NO_NODE_POP(++bad.goal.assignment;++bad.mapPath.replacement);
     NO_NODE_POP(bad.positionAssignment=bad.goal.assignment);NO_NODE_POP(bad.pathGraphReceipt=bad.goalGraphReceipt);
     NO_NODE_POP(C1PFSetShort(bad.defaults.pathWords,0x380,1));
     NO_NODE_POP(C1PFSetShort(bad.defaults.pathWords,0x382,1));
     NO_NODE_POP(C1PFSetShort(bad.defaults.pathWords,0x38a,239));
     NO_NODE_POP(C1PFSetShort(bad.defaults.pathWords,0x38a,2046));
#undef NO_NODE_POP
     cod1Actors[0]=x;memset(cod1Sentients,0,sizeof(cod1Sentients));
     change=0;local=0;
     assert(StancePathMask(&f)==7&&!local&&!memcmp(cod1Actors,&x,sizeof(x)));
     for(i=1;i<=25;i++){
      if(i>=10&&i<=16)continue;
      change=i;
      assert(StancePathMask(&f)<0&&!local);
      cod1Actors[0]=x;cod1Sentients[0].rawGoal.node0040=0;
     }
     change=0;cod1Actors[0]=saved;cod1Sentients[0]=original;
     assert(ActorMapConsumeState(&x,level.time,0)&&!x.turretMount.currentTop&&!x.critical.command_count);
     assert(ActorMapOrdinaryStack(&x)&&ActorMapGoalReplaced(&x)&&!ActorMapSelectedPath(&x));
     assert(!ActorMapChangedTravelGoal(&x)&&x.mapPath.timeout==(orient==2?32800:26650)&&!x.pathGraphReceipt);
     assert(x.mapPath.goal==q.mapPath.goal&&x.goal.assignment==q.goal.assignment);
     level.time=40050;
    }
    /* A fresh RUN can be retargeted just as PUSH 8 is queued after
     * the previous detour expired. Keep only its actual ENTER clock
     * and the staged STOP, never a new route to the replacement node. */
    if(source==2){
     cod1ActorRecord_t x=held;
     level.time=142000;x.mapPath.timeout=124950;
     x.defaults.allocation.cell0120=4;
     C1PFSetShort(x.defaults.pathWords,0x38a,2047);
     x.turretMount.currentTop=x.critical.top=0;
     assert(Cod1ActorCriticalBegin(&x.critical,0)==COD1_CRITICAL_READ_LABEL);
     assert(ActorMapChangedTravelGoal(&x)&&ActorMapOrdinaryStack(&x));
     assert(!ActorMapSelectedPath(&x)&&!ActorMapHeldTravelGoal(&x)&&!ActorMapOrdinaryWait(&x,level.time));
     for(int op=0;op<4;op++)for(int state=0;state<12;state++){
      bad=x;bad.critical.commands[0].operation=op;bad.critical.commands[0].state=state;
      assert(ActorMapOrdinaryStack(&bad)==(op==2&&state==COD1_CRITICAL_STATE));
     }
#define NO_NODE_PUSH(change) do{bad=x;change;assert(!ActorMapChangedTravelGoal(&bad));}while(0)
     NO_NODE_PUSH(bad.mapPath.timeout=level.time);NO_NODE_PUSH(bad.mapPath.timeout=level.time+1);
     NO_NODE_PUSH(bad.mapPath.timeout=-1);NO_NODE_PUSH(bad.pair=1);NO_NODE_PUSH(bad.pair=-1);
     NO_NODE_PUSH(bad.mapPath.contact.serial=1);NO_NODE_PUSH(bad.mapPath.singleWait=1);
     NO_NODE_PUSH(bad.defaults.cell0774=level.time+600);NO_NODE_PUSH(bad.defaults.allocation.cell0120=2);
     NO_NODE_PUSH(bad.scriptedController.timer28=215);NO_NODE_PUSH(bad.scriptedController.lastCategory258=7);
     NO_NODE_PUSH(bad.scriptedController.requestedCategory260=7);
     NO_NODE_PUSH(bad.scriptedController.currentSource=bad.mapPath.source=3);NO_NODE_PUSH(bad.mapPath.category=7);
     NO_NODE_PUSH(bad.critical.top=0);NO_NODE_PUSH(bad.turretMount.currentTop=1);
     NO_NODE_PUSH(bad.critical.command_count=0);NO_NODE_PUSH(bad.critical.command_count=2);
     NO_NODE_PUSH(bad.critical.stack[1]=7);NO_NODE_PUSH(bad.turretMount.claimedNode40=1);
     NO_NODE_PUSH(bad.combat.coverRoot=3);NO_NODE_PUSH(bad.combat.receipt=1);
     NO_NODE_PUSH(--bad.mapPath.replacement);NO_NODE_PUSH(bad.goal.changed=0);
     NO_NODE_PUSH(++bad.goal.assignment;++bad.mapPath.replacement);
     NO_NODE_PUSH(bad.positionAssignment=bad.goal.assignment);NO_NODE_PUSH(bad.pathGraphReceipt=bad.goalGraphReceipt);
     NO_NODE_PUSH(C1PFSetShort(bad.defaults.pathWords,0x380,1));
     NO_NODE_PUSH(C1PFSetShort(bad.defaults.pathWords,0x382,1));
     NO_NODE_PUSH(C1PFSetShort(bad.defaults.pathWords,0x38a,239));
     NO_NODE_PUSH(C1PFSetShort(bad.defaults.pathWords,0x38a,2046));
     assert(ActorMapConsumeState(&x,level.time,0)&&x.turretMount.currentTop==1);
     assert(x.scriptedController.criticalEnteredMs==level.time&&ActorMapOrdinaryStack(&x));
     NO_NODE_PUSH(--bad.scriptedController.criticalEnteredMs);
     NO_NODE_PUSH(++bad.scriptedController.criticalEnteredMs);
     ActorMapStageCritical(&x,x.mapPath.frame+1);
     assert(ActorMapHeldTravelGoal(&x)&&!ActorMapSelectedPath(&x));
     ActorMapSelectCategory(&x,1);ActorFinishCategory(&x);
     x.scriptedController.lastSelectionFrame=x.mapPath.frame;level.time+=50;
     assert(ActorMapOrdinaryStack(&x)&&ActorMapHeldTravelGoal(&x)&&!ActorMapSelectedPath(&x));
     NO_NODE_PUSH(bad.scriptedController.criticalEnteredMs=x.mapPath.timeout);
     NO_NODE_PUSH(bad.scriptedController.criticalEnteredMs=level.time+1);
     NO_NODE_PUSH(bad.critical.command_count=1;bad.critical.commands[0].operation=1);
#undef NO_NODE_PUSH
     assert(Cod1ActorCriticalEnd(&x.critical,0)==COD1_CRITICAL_LEFT);
     assert(ActorMapOrdinaryStack(&x)&&ActorMapHeldTravelGoal(&x)&&!ActorMapSelectedPath(&x));
     assert(ActorMapConsumeState(&x,level.time,0)&&!x.turretMount.currentTop);
     assert(ActorMapOrdinaryStack(&x)&&!ActorMapChangedTravelGoal(&x)&&ActorMapGoalReplaced(&x));
     assert(!ActorMapSelectedPath(&x)&&!x.pathGraphReceipt&&x.mapPath.timeout==124950);
     assert(x.mapPath.goal==q.mapPath.goal&&x.goal.assignment==q.goal.assignment);
     level.time=40050;
     puts("PASS new critical RUN over a cleared detour, ENTER, held STOP, POP and expired timer");
    }
    ActorMapStageCritical(&held,held.mapPath.frame+1);
    assert(ActorMapHeldTravelGoal(&held)&&!ActorMapSelectedPath(&held));
    ActorMapSelectCategory(&held,1);ActorFinishCategory(&held);
    held.scriptedController.lastSelectionFrame=held.mapPath.frame;
    assert(Cod1ActorCriticalEnd(&held.critical,0)==COD1_CRITICAL_LEFT);
    assert(ActorMapOrdinaryStack(&held)&&ActorMapHeldTravelGoal(&held)&&!ActorMapSelectedPath(&held));
    assert(ActorMapConsumeState(&held,level.time,0)&&!held.turretMount.currentTop);
    assert(!ActorMapHeldTravelGoal(&held)&&ActorMapGoalReplaced(&held)&&!ActorMapSelectedPath(&held));
    assert(!held.pathGraphReceipt&&!ActorMapOrdinaryWait(&held,level.time)&&held.mapPath.timeout==39000);
    level.time=oldTime;
   }
   /* The terminal node is replaced by a position while this travel
    * MAIN leaves its critical overlay. No new route exists yet. */
   {
    cod1ActorRecord_t x=q;
    ActorMapSelectCategory(&x,0);ActorFinishCategory(&x);
    x.goal.assigned=0;x.positionAssignment=x.goal.assignment;
    assert(ActorMapOrdinaryStack(&x)&&ActorMapChangedTravelGoal(&x)&&!ActorMapSelectedPath(&x));
    /* The first RUN can queue its transition before setgoalpos
     * retires the path. Only the physical ENTER may hold that gait. */
    if(source==2)for(int repeated=0;repeated<2;repeated++){
     const int oldTime=level.time;
     cod1ActorRecord_t p=x;
     level.time=170600;
     p.mapPath.goal=repeated?7:1;
     p.goal.assignment=p.positionAssignment=p.mapPath.goal+1;
     p.scriptedController.selectionSerial=repeated?6:1;
     p.positionRunSelection=repeated?6:0;
     p.defaults.allocation.cell0120=2;
     C1PFSetShort(p.defaults.pathWords,0x38a,2047);
     p.turretMount.currentTop=p.critical.top=0;
     assert(Cod1ActorCriticalBegin(&p.critical,0)==COD1_CRITICAL_READ_LABEL);
     assert(ActorMapChangedTravelGoal(&p)&&ActorMapOrdinaryStack(&p));
     assert(!ActorMapSelectedPath(&p)&&!ActorMapHeldTravelGoal(&p)&&!ActorMapPendingPositionPop(&p));
     for(int op=0;op<4;op++)for(int state=0;state<12;state++){
      bad=p;bad.critical.commands[0].operation=op;bad.critical.commands[0].state=state;
      assert(ActorMapOrdinaryStack(&bad)==(op==2&&state==COD1_CRITICAL_STATE));
     }
#define NO_POSITION_PUSH(change) do{bad=p;change;assert(!ActorMapChangedTravelGoal(&bad));}while(0)
     NO_POSITION_PUSH(bad.turretMount.currentTop=1);NO_POSITION_PUSH(bad.critical.top=0);
     NO_POSITION_PUSH(bad.critical.command_count=0);NO_POSITION_PUSH(bad.critical.command_count=2);
     NO_POSITION_PUSH(bad.critical.stack[1]=7);NO_POSITION_PUSH(bad.turretMount.claimedNode40=1);
     NO_POSITION_PUSH(bad.goal.changed=0);NO_POSITION_PUSH(bad.goal.assigned=1);
     NO_POSITION_PUSH(--bad.positionAssignment);NO_POSITION_PUSH(++bad.goal.assignment;++bad.positionAssignment);
     NO_POSITION_PUSH(bad.goalGraphReceipt=0);NO_POSITION_PUSH(bad.pathGraphReceipt=bad.goalGraphReceipt);
     NO_POSITION_PUSH(C1PFSetShort(bad.defaults.pathWords,0x380,1));
     NO_POSITION_PUSH(C1PFSetShort(bad.defaults.pathWords,0x382,1));
     NO_POSITION_PUSH(C1PFSetShort(bad.defaults.pathWords,0x38a,0));
     NO_POSITION_PUSH(C1PFSetShort(bad.defaults.pathWords,0x38a,407));
     NO_POSITION_PUSH(bad.mapPath.timeout=level.time-1);NO_POSITION_PUSH(bad.mapPath.timeout=level.time);
     NO_POSITION_PUSH(bad.mapPath.contact.serial=1);NO_POSITION_PUSH(bad.mapPath.singleWait=1);
     NO_POSITION_PUSH(bad.defaults.cell0774=level.time+200);NO_POSITION_PUSH(bad.pair=1);
     NO_POSITION_PUSH(bad.scriptedController.timer28=215);NO_POSITION_PUSH(bad.combat.receipt=1);
     NO_POSITION_PUSH(++bad.scriptedController.actorSerial);NO_POSITION_PUSH(++bad.scriptedController.lastSelectionFrame);
     NO_POSITION_PUSH(++bad.scriptedController.selectionSerial);NO_POSITION_PUSH(bad.mapPath.category=7);
     NO_POSITION_PUSH(bad.scriptedController.currentSource=bad.mapPath.source=3);
     NO_POSITION_PUSH(bad.defaults.allocation.cell0120=4);NO_POSITION_PUSH(bad.scriptedController.lastCategory258=7);
     NO_POSITION_PUSH(bad.scriptedController.requestedCategory260=1);
     NO_POSITION_PUSH(bad.positionRunSelection=9);
     NO_POSITION_PUSH(bad.positionRunSelection=bad.scriptedController.selectionSerial=UINT64_MAX);
     if(repeated){
      NO_POSITION_PUSH(bad.positionRunSelection=0);NO_POSITION_PUSH(--bad.positionRunSelection);
     }
#undef NO_POSITION_PUSH
     assert(ActorMapConsumeState(&p,level.time,0)&&p.turretMount.currentTop==1);
     assert(p.scriptedController.criticalEnteredMs==level.time&&ActorMapChangedTravelGoal(&p));
     ActorMapStageCritical(&p,p.mapPath.frame+1);
     assert(ActorMapHeldTravelGoal(&p)&&!ActorMapSelectedPath(&p));
     ActorMapSelectCategory(&p,1);ActorFinishCategory(&p);
     p.scriptedController.lastSelectionFrame=p.mapPath.frame;level.time+=50;
     assert(ActorMapOrdinaryStack(&p)&&ActorMapHeldTravelGoal(&p)&&!ActorMapSelectedPath(&p));
     /* A second stance transition before the visit reduces the queued
      * POP and PUSH to REPLACE 8. Keep the same retired position order. */
     {
      cod1ActorRecord_t r=p;
      level.time=171700;r.critical.native_cell02a4=1;
      assert(Cod1ActorCriticalEnd(&r.critical,0)==COD1_CRITICAL_LEFT);
      assert(Cod1ActorCriticalBegin(&r.critical,0)==COD1_CRITICAL_READ_LABEL);
      assert(r.critical.command_count==1&&r.critical.commands[0].operation==1&&r.critical.commands[0].state==8);
      assert(ActorMapPendingTravelReplace(&r)&&ActorMapOrdinaryStack(&r));
      assert(!ActorMapChangedTravelGoal(&r)&&!ActorMapHeldTravelGoal(&r)&&!ActorMapSelectedPath(&r));
      for(int op=0;op<4;op++)for(int state=0;state<12;state++){
       bad=r;bad.critical.commands[0].operation=op;bad.critical.commands[0].state=state;
       assert(ActorMapOrdinaryStack(&bad)==(op==1&&state==COD1_CRITICAL_STATE));
      }
#define NO_POSITION_REPLACE(change) do{bad=r;change;assert(!ActorMapPendingTravelReplace(&bad));}while(0)
      NO_POSITION_REPLACE(bad.critical.command_count=0);NO_POSITION_REPLACE(bad.critical.command_count=2);
      NO_POSITION_REPLACE(bad.critical.top=0);NO_POSITION_REPLACE(bad.turretMount.currentTop=0);
      NO_POSITION_REPLACE(bad.turretMount.currentStack[1]=7);NO_POSITION_REPLACE(bad.critical.stack[1]=7);
      NO_POSITION_REPLACE(--bad.positionAssignment);NO_POSITION_REPLACE(bad.goal.changed=0);
      NO_POSITION_REPLACE(bad.goal.assigned=1);NO_POSITION_REPLACE(bad.goalGraphReceipt=0);
      NO_POSITION_REPLACE(bad.pathGraphReceipt=bad.goalGraphReceipt);NO_POSITION_REPLACE(bad.combat.receipt=1);
      NO_POSITION_REPLACE(++bad.scriptedController.actorSerial);NO_POSITION_REPLACE(++bad.scriptedController.selectionSerial);
      NO_POSITION_REPLACE(bad.scriptedController.criticalEnteredMs=0);
      NO_POSITION_REPLACE(bad.scriptedController.criticalEnteredMs=level.time+1);
      NO_POSITION_REPLACE(bad.scriptedController.timer28=215);NO_POSITION_REPLACE(bad.defaults.allocation.cell0120=4);
      NO_POSITION_REPLACE(bad.mapPath.source=bad.scriptedController.currentSource=3);
      NO_POSITION_REPLACE(bad.scriptedController.lastCategory258=bad.defaults.allocation.cell025c=bad.mapPath.category=1);
      NO_POSITION_REPLACE(bad.mapPath.timeout=level.time-1);NO_POSITION_REPLACE(bad.defaults.cell0774=level.time+50);
      NO_POSITION_REPLACE(bad.mapPath.contact.serial=1);NO_POSITION_REPLACE(bad.pair=1);
      NO_POSITION_REPLACE(C1PFSetShort(bad.defaults.pathWords,0x382,1));
      NO_POSITION_REPLACE(C1PFSetShort(bad.defaults.pathWords,0x38a,421));
      NO_POSITION_REPLACE(bad.positionRunSelection=9);
      NO_POSITION_REPLACE(bad.positionRunSelection=bad.scriptedController.selectionSerial=UINT64_MAX);
      if(repeated){
       NO_POSITION_REPLACE(bad.positionRunSelection=0);NO_POSITION_REPLACE(--bad.positionRunSelection);
      }
#undef NO_POSITION_REPLACE
      assert(ActorMapConsumeState(&r,level.time,0)&&r.scriptedController.criticalEnteredMs==level.time);
      assert(!ActorMapPendingTravelReplace(&r)&&ActorMapHeldTravelGoal(&r)&&!ActorMapSelectedPath(&r));
      ActorMapStageCritical(&r,r.mapPath.frame+1);ActorMapSelectCategory(&r,1);ActorFinishCategory(&r);
      r.scriptedController.lastSelectionFrame=r.mapPath.frame;level.time+=50;
      assert(Cod1ActorCriticalEnd(&r.critical,0)==COD1_CRITICAL_LEFT);
      assert(ActorMapHeldTravelGoal(&r)&&ActorMapConsumeState(&r,level.time,0));
      assert(!r.turretMount.currentTop&&!ActorMapSelectedPath(&r)&&ActorMapGoalReplaced(&r));
      assert(r.mapPath.goal==(repeated?7:1)&&r.goal.assignment==r.mapPath.goal+1&&r.positionAssignment==r.goal.assignment&&!r.pathGraphReceipt);
      level.time=170650;
     }
     assert(Cod1ActorCriticalEnd(&p.critical,0)==COD1_CRITICAL_LEFT);
     assert(ActorMapHeldTravelGoal(&p)&&ActorMapConsumeState(&p,level.time,0));
     assert(!p.turretMount.currentTop&&!ActorMapChangedTravelGoal(&p)&&ActorMapGoalReplaced(&p));
     assert(!ActorMapSelectedPath(&p)&&!p.pathGraphReceipt&&!p.mapPath.timeout);
     assert(p.mapPath.goal==(repeated?7:1)&&p.goal.assignment==p.mapPath.goal+1&&p.positionAssignment==p.goal.assignment);
     level.time=oldTime;
     puts("PASS first and resumed RUN retargeted to a position before PUSH, held STOP and physical POP");
    }
    {
     cod1ActorRecord_t held=x;
#define NO_POSITION_HOLD(change) do{bad=held;change;assert(!ActorMapChangedTravelGoal(&bad));}while(0)
     NO_POSITION_HOLD(bad.turretMount.currentTop=0);NO_POSITION_HOLD(bad.critical.top=0);
     NO_POSITION_HOLD(bad.critical.command_count=1);NO_POSITION_HOLD(bad.critical.stack[1]=7);
     NO_POSITION_HOLD(bad.scriptedController.timer28=215);NO_POSITION_HOLD(bad.combat.coverRoot=3);
     NO_POSITION_HOLD(++bad.scriptedController.lastCategory258);NO_POSITION_HOLD(bad.scriptedController.requestedCategory260=1);
     NO_POSITION_HOLD(bad.combat.receipt=1);NO_POSITION_HOLD(--bad.positionAssignment);
     NO_POSITION_HOLD(--bad.mapPath.goal);NO_POSITION_HOLD(bad.goal.assigned=1);
     NO_POSITION_HOLD(bad.mapPath.contact.serial=1);NO_POSITION_HOLD(bad.pathGraphReceipt=bad.goalGraphReceipt);
     NO_POSITION_HOLD(C1PFSetShort(bad.defaults.pathWords,0x382,1));
     C1PFSetShort(held.defaults.pathWords,0x38a,2047);
     held.mapPath.timeout=level.time-1;
     assert(held.mapPath.timeout>0&&ActorMapChangedTravelGoal(&held));
     NO_POSITION_HOLD(bad.mapPath.timeout=level.time);NO_POSITION_HOLD(bad.mapPath.timeout=-1);
     NO_POSITION_HOLD(bad.mapPath.timeout=level.time+1);NO_POSITION_HOLD(bad.pair=1);
     NO_POSITION_HOLD(bad.pair=-1);NO_POSITION_HOLD(bad.mapPath.singleWait=1);
     NO_POSITION_HOLD(C1PFSetShort(bad.defaults.pathWords,0x38a,-1));
     NO_POSITION_HOLD(C1PFSetShort(bad.defaults.pathWords,0x38a,2046));
     NO_POSITION_HOLD(C1PFSetShort(bad.defaults.pathWords,0x38a,2048));
     for(int slot=0;slot<=2045;slot+=409){
      C1PFSetShort(held.defaults.pathWords,0x38a,slot);
      assert(ActorMapChangedTravelGoal(&held)&&!ActorMapSelectedPath(&held));
     }
     C1PFSetShort(held.defaults.pathWords,0x38a,407);
     NO_POSITION_HOLD(bad.pair=1);NO_POSITION_HOLD(bad.mapPath.contact.serial=1);
     NO_POSITION_HOLD(bad.mapPath.timeout=level.time);NO_POSITION_HOLD(bad.mapPath.singleWait=1);
     NO_POSITION_HOLD(C1PFSetShort(bad.defaults.pathWords,0x380,1));
     NO_POSITION_HOLD(C1PFSetShort(bad.defaults.pathWords,0x382,1));
     NO_POSITION_HOLD(bad.pathGraphReceipt=bad.goalGraphReceipt);
#undef NO_POSITION_HOLD
     for(int frame=0;frame<2;frame++){
      ActorMapStageCritical(&held,held.mapPath.frame+1);
      assert(ActorMapHeldTravelGoal(&held)&&held.mapPath.goal==q.mapPath.goal);
      ActorMapSelectCategory(&held,1);ActorFinishCategory(&held);
      held.scriptedController.lastSelectionFrame=held.mapPath.frame;
      assert(ActorMapOrdinaryStack(&held)&&ActorMapHeldTravelGoal(&held)&&!ActorMapSelectedPath(&held));
      assert(held.mapPath.category==7&&held.defaults.allocation.cell025c==7&&!held.pathGraphReceipt);
       assert(C1PFShort(held.defaults.pathWords,0x38a)==407);
     }
     held.critical.native_cell02a4=1;
     assert(Cod1ActorCriticalEnd(&held.critical,0)==COD1_CRITICAL_LEFT);
     assert(ActorMapHeldTravelGoal(&held)&&!ActorMapSelectedPath(&held));
     assert(ActorMapConsumeState(&held,750,0)&&!held.turretMount.currentTop);
     assert(!ActorMapHeldTravelGoal(&held)&&ActorMapGoalReplaced(&held)&&!ActorMapSelectedPath(&held));
    }
    x.critical.native_cell02a4=1;
    assert(Cod1ActorCriticalEnd(&x.critical,0)==COD1_CRITICAL_LEFT);
    assert(ActorMapOrdinaryStack(&x)&&!ActorMapCriticalRoute(&x));
    assert(!ActorMapHeldTravelGoal(&x)&&!ActorMapSelectedPath(&x)&&!ActorMapChangedTravelGoal(&x));
    for(int op=0;op<4;op++)for(int state=0;state<12;state++){
     bad=x;bad.critical.commands[0].operation=op;bad.critical.commands[0].state=state;
     assert(ActorMapOrdinaryStack(&bad)==(op==3&&!state));
    }
#define NO_POSITION_POP(op) do{bad=x;op;assert(!ActorMapOrdinaryStack(&bad));}while(0)
    NO_POSITION_POP(bad.critical.command_count=0);NO_POSITION_POP(bad.critical.command_count=2);
    NO_POSITION_POP(bad.critical.top=1);NO_POSITION_POP(bad.turretMount.currentTop=0);
    NO_POSITION_POP(bad.critical.stack[0]=2);NO_POSITION_POP(bad.turretMount.currentStack[1]=7);
    NO_POSITION_POP(bad.goal.changed=0);NO_POSITION_POP(bad.goal.assigned=1);
    NO_POSITION_POP(bad.positionAssignment--);NO_POSITION_POP(--bad.mapPath.goal);
    NO_POSITION_POP(bad.goalGraphReceipt=0);NO_POSITION_POP(bad.pathGraphReceipt=bad.goalGraphReceipt);
    NO_POSITION_POP(C1PFSetShort(bad.defaults.pathWords,0x380,1));
    NO_POSITION_POP(C1PFSetShort(bad.defaults.pathWords,0x382,1));
    NO_POSITION_POP(bad.mapPath.contact.serial=1);NO_POSITION_POP(bad.mapPath.timeout=1);
    NO_POSITION_POP(bad.mapPath.timeout=level.time-1;C1PFSetShort(bad.defaults.pathWords,0x38a,407));
    NO_POSITION_POP(bad.turretMount.claimedNode40=1);NO_POSITION_POP(bad.turretMount.mounted=1);
    NO_POSITION_POP(bad.scriptedController.timer28=215);NO_POSITION_POP(bad.combat.receipt=1);
    NO_POSITION_POP(++bad.scriptedController.actorSerial);NO_POSITION_POP(bad.scriptedController.invalid=1);
    NO_POSITION_POP(++bad.scriptedController.lastCategory258);NO_POSITION_POP(bad.scriptedController.requestedCategory260=1);
    NO_POSITION_POP(++bad.scriptedController.lastSelectionFrame);NO_POSITION_POP(bad.scriptedController.currentSource=1);
#undef NO_POSITION_POP
    cod1Actors[0]=x;memset(cod1Sentients,0,sizeof(cod1Sentients));
    change=0;local=0;
    assert(StancePathMask(&f)==7&&!local&&!memcmp(cod1Actors,&x,sizeof(x)));
    for(i=1;i<=25;i++){
     if(i>=9&&i<=16)continue;
     change=i;
     assert(StancePathMask(&f)<0&&!local);
     cod1Actors[0]=x;cod1Sentients[0].rawGoal.node0040=0;
    }
    change=0;cod1Actors[0]=saved;cod1Sentients[0]=original;
    assert(ActorMapConsumeState(&x,650,0)&&!x.turretMount.currentTop&&!x.critical.command_count);
    assert(ActorMapOrdinaryStack(&x)&&!ActorMapSelectedPath(&x)&&ActorMapGoalReplaced(&x));
    assert(x.mapPath.goal==q.mapPath.goal&&x.goal.assignment==q.goal.assignment);
    puts("PASS ordinary travel position POP, stance ownership and retired route");
   }
   /* A running node assignment retired both path counts. Exercise the
    * real reducer while the old MAIN is still physically in state 8. */
   for(int held=0;held<=1;held++){
    cod1ActorRecord_t x=q;
    int now=level.time;
    ActorMapSelectCategory(&x,0);ActorFinishCategory(&x);
    if(held){
     ActorMapStageCritical(&x,tick.generation);
     ActorMapSelectCategory(&x,1);ActorFinishCategory(&x);
     x.scriptedController.lastSelectionFrame=x.mapPath.frame;
    }
    assert(x.mapPath.category==(held?7:1)&&ActorMapChangedTravelGoal(&x));
    x.critical.native_cell02a4=1;
    assert(Cod1ActorCriticalEnd(&x.critical,0)==COD1_CRITICAL_LEFT);
    assert(Cod1ActorCriticalBegin(&x.critical,0)==COD1_CRITICAL_READ_LABEL);
    assert(x.critical.command_count==1&&x.critical.commands[0].operation==1&&
           x.critical.commands[0].state==8&&ActorMapPendingTravelReplace(&x));
    assert(ActorMapOrdinaryStack(&x)&&!ActorMapSelectedPath(&x)&&
           !ActorMapChangedTravelGoal(&x)&&!ActorMapHeldTravelGoal(&x));
    for(int op=0;op<4;op++)for(int state=0;state<12;state++){
     bad=x;bad.critical.commands[0].operation=op;bad.critical.commands[0].state=state;
     assert(ActorMapPendingTravelReplace(&bad)==(op==1&&state==8));
     assert(ActorMapOrdinaryStack(&bad)==(op==1&&state==8));
    }
#define NO_REPLACE(change) do{bad=x;change;assert(!ActorMapPendingTravelReplace(&bad));}while(0)
    NO_REPLACE(bad.critical.command_count=0);NO_REPLACE(bad.critical.command_count=2);
    NO_REPLACE(bad.turretMount.currentTop=0);NO_REPLACE(bad.critical.top=0);
    NO_REPLACE(bad.turretMount.currentStack[1]=7);NO_REPLACE(bad.critical.stack[1]=7);
    NO_REPLACE(bad.turretMount.currentStack[0]=2);NO_REPLACE(bad.critical.stack[0]=2);
    NO_REPLACE(bad.alive=0);NO_REPLACE(bad.combat.active=1);
    NO_REPLACE(++bad.scriptedController.actorSerial);NO_REPLACE(bad.scriptedController.invalid=1);
    NO_REPLACE(++bad.mapPath.frame);NO_REPLACE(++bad.scriptedController.lastSelectionFrame);
    NO_REPLACE(++bad.defaults.allocation.cell025c);NO_REPLACE(++bad.scriptedController.lastCategory258);
    NO_REPLACE(bad.scriptedController.requestedCategory260=7);NO_REPLACE(bad.scriptedController.currentSource=1);
    NO_REPLACE(bad.goal.changed=0);NO_REPLACE(bad.goal.assigned=0);
    NO_REPLACE(++bad.goal.assignment);NO_REPLACE(--bad.goal.assignment);
    NO_REPLACE(bad.goalGraphReceipt=0);NO_REPLACE(bad.pathGraphReceipt=bad.goalGraphReceipt);
    NO_REPLACE(C1PFSetShort(bad.defaults.pathWords,0x380,1));
    NO_REPLACE(C1PFSetShort(bad.defaults.pathWords,0x382,1));
    NO_REPLACE(bad.turretMount.mounted=1);NO_REPLACE(bad.turretMount.claimedNode40=1);
    NO_REPLACE(bad.mapPath.timeout=50);NO_REPLACE(bad.mapPath.contact.serial=1);
#undef NO_REPLACE
    level.time=now+50;
    assert(x.scriptedController.criticalEnteredMs<level.time);
    assert(ActorMapConsumeState(&x,level.time,0)&&!x.critical.command_count);
    assert(x.scriptedController.criticalEnteredMs==level.time&&x.turretMount.currentTop==1&&
           x.turretMount.currentStack[1]==8&&ActorMapChangedTravelGoal(&x));
    ActorMapStageCritical(&x,x.mapPath.frame+1);
    ActorMapSelectCategory(&x,1);ActorFinishCategory(&x);
    x.scriptedController.lastSelectionFrame=x.mapPath.frame;
    assert(ActorMapHeldTravelGoal(&x)&&!ActorMapSelectedPath(&x)&&
           x.mapPath.goal==q.mapPath.goal&&x.goal.assignment==q.goal.assignment&&
           !x.pathGraphReceipt&&!C1PFWord(x.defaults.pathWords,0x380));
    level.time=now;
   }
   ActorMapStageCritical(&q,tick.generation);
   assert(ActorMapHeldTravelGoal(&q)&&ActorMapOrdinaryStack(&q));
   assert(q.mapPath.goal+1==q.goal.assignment&&q.mapPath.category==7&&q.defaults.allocation.cell025c==1);
   ActorMapSelectCategory(&q,1);
   assert(q.defaults.allocation.cell025c==7&&q.scriptedController.requestedCategory260==7);
   ActorFinishCategory(&q);
   q.scriptedController.lastSelectionFrame=q.mapPath.frame;
   assert(q.scriptedController.lastCategory258==7&&!q.scriptedController.requestedCategory260);
   assert(ActorMapHeldTravelGoal(&q)&&!ActorMapSelectedPath(&q));
   ActorMapStageCritical(&q,++tick.generation);ActorMapSelectCategory(&q,1);
   ActorFinishCategory(&q);q.scriptedController.lastSelectionFrame=q.mapPath.frame;
   assert(ActorMapHeldTravelGoal(&q)&&q.mapPath.goal+1==q.goal.assignment);
   publish.clock.q=&tick;publish.borrowed=&publish.clock.owner;
   cod1Actors[0]=q;
   memset(cod1Sentients,0,sizeof(cod1Sentients));
   cod1Sentients[0].defaults.goalradius=order.radius;
   memcpy(cod1Sentients[0].rawGoal.position,target,12);
   memcpy(g_entities[0].r.currentOrigin,q.nativeData.entity.origin,12);
   assert(ActorMapGoalFrame(&publish)&&notified==before&&!cod1Actors[0].rawGoalCell078f);
   ++cod1Actors[0].goal.assignment;
   assert(!ActorMapGoalFrame(&publish)&&notified==before);
   /* A second accepted node during the same held gait. A bare
    * assignment increment above must not establish ownership. */
   cod1Actors[0].mapPath.replacement=cod1Actors[0].goal.assignment;
   assert(ActorMapHeldTravelGoal(&cod1Actors[0])&&ActorMapOrdinaryStack(&cod1Actors[0]));
   assert(ActorMapGoalFrame(&publish)&&notified==before);
   ++cod1Actors[0].goal.assignment;
   assert(!ActorMapHeldTravelGoal(&cod1Actors[0]));
   assert(!ActorMapGoalFrame(&publish)&&notified==before);
   cod1Actors[0]=saved;cod1Sentients[0]=original;
   assert(Cod1ActorCriticalEnd(&q.critical,0)==COD1_CRITICAL_LEFT);
   assert(ActorMapOrdinaryStack(&q)&&ActorMapHeldTravelGoal(&q));
   NO_HELD(bad.critical.commands[0].operation=2);
   NO_HELD(bad.critical.commands[0].state=8);
   NO_HELD(bad.critical.command_count=0);
   NO_HELD(bad.critical.command_count=2);
   assert(ActorMapConsumeState(&q,650,0)&&!q.turretMount.currentTop);
   assert(!ActorMapHeldTravelGoal(&q)&&ActorMapOrdinaryStack(&q)&&ActorMapGoalReplaced(&q));
   assert(!ActorMapSelectedPath(&q)&&!ActorMapStopped(&q));
#undef NO_HELD
  }
  assert(Cod1ActorCriticalEnd(&moving.critical,0)==COD1_CRITICAL_LEFT);
  assert(ActorMapOrdinaryStack(&moving));
  level.time=850;assert(ActorMapConsumeState(&moving,level.time,0));
  assert(!moving.turretMount.currentTop&&moving.turretMount.currentStack[0]==4);
  assert(ActorMapSelectedPath(&moving)&&moving.mapPath.source==source&&
         C1PFShort(moving.defaults.pathWords,0x380)==4);
 }
 puts("PASS state 8 across walking and running, retained and replaced routes, PUSH and POP");
 puts("PASS 4 replaced travel overlays, 192 command pairs and 120 stale state refusals");
 assert(ActorMapStopped(&src)&&ActorMapSelectedPath(&src));
 for(int search=0;search<=1;search++){
  R243StanceRequest request={7,9};
  cod1ActorRecord_t pending=src;
  const C1FaceFrame prepared={412,29,413,1};
  pending.serial=pending.scriptedController.actorSerial=17;
  pending.goal.assigned=pending.goal.assignment=pending.mapPath.goal=1;
  pending.combat.active=1;pending.combat.receipt=pending.goalGraphReceipt=11;
  pending.combat.coverRoot=0;pending.turretMount.claimedNode40=0;
  pending.turretMount.currentTop=0;pending.turretMount.currentStack[0]=2;
  pending.critical.stack[0]=2;pending.critical.stack[1]=9;pending.critical.top=1;
  pending.critical.command_count=1;pending.critical.commands[0].operation=2;pending.critical.commands[0].state=9;
  pending.mapPath.source=pending.scriptedController.currentSource=GSC_MAP_COMBAT;
  pending.scriptedController.timer28=200;pending.mapPath.kind=0;pending.mapPath.category=4;
  pending.scriptedController.lastSelectionFrame=pending.mapPath.frame=412;
  pending.scriptedController.selectionSerial=3;pending.scriptedController.runtime=9;
  pending.scriptedAux.link=FRESH_LINK_ATTACHED;pending.scriptedAux.revision=15;
  pending.defaults.allocation.cell0120=3;
  if(search){
   pending.critical.stack[1]=pending.critical.commands[0].state=10;
   pending.scriptedAux.link=FRESH_LINK_UNATTACHED;
   pending.defaults.allocation.cell0120=4;pending.scriptedController.timer28=210;
   pending.mapPath.source=pending.scriptedController.currentSource=GSC_MAP_REACQUIRE;
   pending.mapPath.category=2;pending.custom244.program=request.program;
   pending.custom244.runtime=request.runtime;
  }
  f.source=&request;cod1Actors[0]=pending;cod1FaceFrames[0]=prepared;
  assert(!ActorMapSelectedPath(&pending));
  assert(search?ActorMapCombatSearching(&pending):ActorMapCombatStationary(&pending));
  for(mask=0;mask<=7;mask++)for(bit=1;bit<=4;bit*=2){
   int path=StancePathMask(&f);
   assert(path==7&&!local&&!f.receipt&&!f.reading&&C1APS14_Allowed(mask,path,bit,&allowed));
   assert(allowed==!!(mask&bit)&&!memcmp(cod1Actors,&pending,sizeof(pending)));
  }
  const int edits[]={1,2,3,4,5,6,7,8,9,10,11,12,13,14,16,17,20,21,22,24,25,26,27,31,32,33,35,37,38,39,40,41};
  for(i=0;i<sizeof(edits)/sizeof(*edits);i++){
   change=search&&edits[i]==41?34:edits[i];assert(StancePathMask(&f)<0&&!local);change=0;
   cod1Sentients[0].rawGoal.node0040=0;cod1Sentients[0].claimGraph=0;
   cod1Actors[0]=pending;cod1FaceFrames[0]=prepared;
  }
#define BAD_LINKED_PUSH(field) do{++(field);assert(StancePathMask(&f)<0);--(field);}while(0)
  BAD_LINKED_PUSH(cod1Actors[0].critical.commands[0].state);
  BAD_LINKED_PUSH(cod1Actors[0].critical.stack[1]);
  BAD_LINKED_PUSH(cod1Actors[0].scriptedController.runtime);
  BAD_LINKED_PUSH(cod1Actors[0].turretMount.claimedNode40);
  BAD_LINKED_PUSH(cod1Actors[0].combat.coverRoot);
  BAD_LINKED_PUSH(request.program);
  if(search){
   BAD_LINKED_PUSH(cod1Actors[0].custom244.program);
   BAD_LINKED_PUSH(cod1Actors[0].custom244.runtime);
   change=30;assert(StancePathMask(&f)<0);change=0;cod1Actors[0]=pending;
  }
#undef BAD_LINKED_PUSH
  cod1Actors[0].scriptedController.selectionSerial=0;assert(StancePathMask(&f)<0);
  cod1Actors[0]=src;f.source=NULL;local=0;memset(cod1FaceFrames,0,sizeof(cod1FaceFrames));
  puts(search?"PASS stance on the last search pose before PUSH 10 and changed callable":
              "PASS stance on the last stationary combat pose before a linked PUSH, held frame and stale callbacks");
 }
 {
  cod1ActorRecord_t wait={0},before;
  wait.alive=1;wait.turretMount.currentStack[0]=wait.critical.stack[0]=4;
  wait.turretMount.currentStack[1]=10;wait.scriptedController.timer28=500;
  wait.defaults.allocation.cell0120=2;
  wait.positionAssignment=wait.goal.assignment=wait.mapPath.goal=3;
  wait.mapPath.source=wait.scriptedController.currentSource=GSC_MAP_CUSTOM;
  wait.mapPath.frame=wait.scriptedController.lastSelectionFrame=4433;
  wait.mapPath.releasedSerial=51;wait.mapPath.timeout=223000;wait.pair=2;
  before=wait;
  assert(ActorMapStepObstacles(NULL,&wait,222550,0,0,0)&&!memcmp(&wait,&before,sizeof(wait)));
  assert(!ActorMapStepObstacles(NULL,&wait,222499,0,0,0));
  wait.pair=-1;assert(!ActorMapStepObstacles(NULL,&wait,222550,0,0,0));
  wait.pair=0;assert(!ActorMapStepObstacles(NULL,&wait,222550,0,0,0));
  wait.mapPath.singleWait=1;assert(ActorMapStepObstacles(NULL,&wait,222550,0,0,0));
  wait.mapPath.goal++;assert(!ActorMapStepObstacles(NULL,&wait,222550,0,0,0));
 }
 {
  R243StanceRequest request={7,9};
  cod1ActorRecord_t custom=src;
  custom.serial=custom.spawnCompletion.serial=17;custom.spawnCompletion.operation=2;
  custom.initialGoalAssignment=custom.goal.assignment=custom.mapPath.goal=1;
  custom.dynamicTargetApplied=1;
  custom.turretMount.currentStack[0]=4;custom.turretMount.currentStack[1]=10;
  custom.mapPath.source=custom.scriptedController.currentSource=GSC_MAP_CUSTOM;
  custom.mapPath.kind=1;custom.mapPath.category=4;
  custom.scriptedController.lastSelectionFrame=custom.mapPath.frame=3580;
  custom.scriptedController.selectionSerial=9;
  custom.mapPath.push.frame=3580;custom.mapPath.push.selection=8;
  custom.mapPath.push.tree=4;custom.mapPath.push.registration=14;
  custom.scriptedAux.link=FRESH_LINK_UNATTACHED;custom.scriptedAux.revision=15;
  custom.custom244.program=request.program;custom.custom244.runtime=request.runtime;
  custom.custom244.module=74;custom.custom244.function=955;
  f.source=&request;cod1Actors[0]=custom;
  cod1Sentients[0].rawGoal.node004c=22;
  for(mask=0;mask<=7;mask++)for(bit=1;bit<=4;bit*=2){
   int path=StancePathMask(&f);
   assert(path==7&&!local&&!f.receipt&&!f.reading&&C1APS14_Allowed(mask,path,bit,&allowed));
   assert(allowed==!!(mask&bit)&&!memcmp(cod1Actors,&custom,sizeof(custom)));
  }
  for(i=1;i<=36;i++){
   if((i>9&&i<20)||(i>22&&i<26))continue;
   change=i;
   assert(StancePathMask(&f)<0&&!local);
   cod1Sentients[0].rawGoal.node0040=0;cod1Sentients[0].claimGraph=0;cod1Actors[0]=custom;
  }
  change=0;
  for(i=1;i<=10;i++){
   cod1ActorRecord_t*a=cod1Actors;
   *a=custom;
   switch(i){
   case 1:a->spawnCompletion.serial--;break;
   case 2:a->initialGoalAssignment++;break;
   case 3:a->mapPath.directInit=3;break;
   case 4:a->mapPath.replacement=2;break;
   case 5:a->placedTargetApplied=1;break;
   case 6:a->turretMount.currentStack[1]=9;break;
   case 7:a->custom244.runtime++;break;
   case 8:a->custom244.program++;break;
   case 9:a->pathGraphReceipt=11;break;
   case 10:a->scriptedAux.link=FRESH_LINK_ATTACHED;break;
   }
   assert(StancePathMask(&f)<0);
  }
  puts("PASS stopped spawn node under custom MAIN, actor masks=24, stale/refused=33");
  custom.turretMount.currentStack[0]=2;custom.scriptedController.timer28=210;
  custom.combat.active=1;custom.combat.receipt=custom.goalGraphReceipt=11;
  custom.combat.enemy=(GscEntityRef){0};custom.rawGoalCell078f=1;
  custom.mapPath.directInit=custom.scriptedController.initTask=337;
  custom.mapPath.directTree=custom.mapPath.push.tree;cod1Actors[0]=custom;local=0;
  assert(StanceCustomNode(&custom)&&ActorCustomCurrent(&custom));
  assert(StancePathMask(&f)==7&&!local);
  const int edits[]={1,2,3,4,5,6,7,8,9,10,20,21,26,27,28,29,30,31,32,33,34,35,36};
  for(i=0;i<sizeof(edits)/sizeof(*edits);i++){
   change=edits[i];assert(StancePathMask(&f)<0&&!local);change=0;
   cod1Sentients[0].rawGoal.node0040=0;cod1Sentients[0].claimGraph=0;cod1Actors[0]=custom;
  }
#define BAD_CUSTOM_SEARCH(field) do{++(field);assert(StancePathMask(&f)<0);--(field);}while(0)
  BAD_CUSTOM_SEARCH(cod1Actors[0].scriptedController.timer28);
  BAD_CUSTOM_SEARCH(cod1Actors[0].mapPath.directInit);
  BAD_CUSTOM_SEARCH(cod1Actors[0].mapPath.directTree);
  BAD_CUSTOM_SEARCH(cod1Actors[0].initialGoalAssignment);
  BAD_CUSTOM_SEARCH(cod1Actors[0].turretMount.claimedNode40);
  BAD_CUSTOM_SEARCH(cod1Actors[0].mapPath.releasedSerial);
#undef BAD_CUSTOM_SEARCH
  cod1Sentients[0].rawGoal.node004c=0;local=0;f.source=NULL;cod1Actors[0]=src;
  puts("PASS first custom pose at a direct INIT search node and stale selection refusals");
 }
 for(mask=0;mask<=7;mask++)for(bit=1;bit<=4;bit*=2){
  int path=StancePathMask(&f);
  assert(path==7&&C1APS14_Allowed(mask,path,bit,&allowed));
  assert(allowed==!!(mask&bit));
 }
 for(i=1;i<=9;i++){
  change=i;
  assert(StancePathMask(&f)<0&&!local);
  cod1Sentients[0].rawGoal.node0040=0;cod1Actors[0]=src;
 }
 change=0;
 for(i=1;i<=8;i++){
  cod1ActorRecord_t*a=cod1Actors;
  *a=src;
  switch(i){
  case 1:a->pathGraphReceipt=11;break;
  case 2:a->mapPath.kind=1;break;
  case 3:a->mapPath.source=2;break;
  case 4:a->mapPath.goal--;break;
  case 5:a->mapPath.category=1;break;
  case 6:a->goalGraphReceipt=0;break;
  case 7:a->mapPath.frame=0;break;
  case 8:C1PFSetShort(a->defaults.pathWords,0x382,3);break;
  }
  assert(!ActorMapStopped(a)&&!ActorMapSelectedPath(a));
  assert(StancePathMask(&f)<0&&local==i);
 }
 cod1Actors[0]=src;
 cod1Actors[0].pathPlanning=1;
 assert(!ActorMapSelectedPath(cod1Actors)&&StancePathMask(&f)<0);
 cod1Actors[0]=src;
 cod1Sentients[0].rawGoal.node0040=1;
 assert(StancePathMask(&f)<0);
 cod1Sentients[0].rawGoal.node0040=0;
 cod1Actors[0].pathGraphReceipt=11;
 C1PFSetWord(cod1Actors[0].defaults.pathWords,0x380,0x00020002);
 assert(!ActorMapStopped(cod1Actors)&&ActorMapSelectedPath(cod1Actors));
 assert(StancePathMask(&f)==3&&f.receipt==11&&!f.reading);
 puts("PASS stopped stance=24 stale=17 planning, occupied and canonical path");
 src.turretMount.currentStack[0]=src.critical.stack[0]=2;
 src.mapPath.source=5;src.mapPath.category=4;src.defaults.allocation.cell0120=3;
 src.combat.active=1;src.combat.receipt=src.goalGraphReceipt;
 assert(!ActorMapStopped(&src)&&ActorMapSelectedPath(&src));
 {
  cod1ActorRecord_t held=src,bad,before;
  held.turretMount.currentTop=held.critical.top=1;
  held.turretMount.currentStack[1]=held.critical.stack[1]=COD1_CRITICAL_STATE;
  held.mapPath.contact.serial=125;
  held.scriptedController.timer28=200;held.scriptedController.currentSource=GSC_MAP_COMBAT;
  held.scriptedController.lastSelectionFrame=held.mapPath.frame;
  held.defaults.allocation.cell025c=4;held.goal.changed=1;
  held.mapPath.replacement=++held.goal.assignment;
  before=held;
  assert(ActorMapSearchContact(&held)&&!ActorMapDisplacedSearch(&held));
  assert(!ActorMapSelectedPath(&held)&&!ActorMapCombatRoot(&held)&&!memcmp(&before,&held,sizeof(held)));
#define NO_HELD_PEER(change) do{bad=held;change;assert(!ActorMapSearchContact(&bad));}while(0)
  NO_HELD_PEER(bad.mapPath.contact.serial=0);NO_HELD_PEER(bad.goal.changed=0);
  NO_HELD_PEER(bad.goal.assigned=0;bad.positionAssignment=bad.goal.assignment);
  NO_HELD_PEER(--bad.mapPath.replacement);NO_HELD_PEER(++bad.combat.receipt);
  NO_HELD_PEER(bad.pathGraphReceipt=bad.goalGraphReceipt);
  NO_HELD_PEER(C1PFSetShort(bad.defaults.pathWords,0x382,1));
  NO_HELD_PEER(bad.turretMount.currentTop=0);NO_HELD_PEER(bad.critical.top=0);
  NO_HELD_PEER(bad.critical.command_count=1);NO_HELD_PEER(bad.turretMount.claimedNode40=1);
  NO_HELD_PEER(bad.combat.coverRoot=6);NO_HELD_PEER(bad.turretMount.currentStack[0]=1);
  NO_HELD_PEER(bad.alive=0);NO_HELD_PEER(bad.scriptedController.timer28=210);
  NO_HELD_PEER(++bad.scriptedController.lastSelectionFrame);NO_HELD_PEER(bad.mapPath.source=2);
  NO_HELD_PEER(bad.scriptedController.currentSource=2);NO_HELD_PEER(bad.mapPath.category=1);
#undef NO_HELD_PEER
  ActorMapStageCritical(&held,held.mapPath.frame+1);
  assert(!ActorMapSearchContact(&held)&&ActorMapSelectedPath(&held)&&ActorMapCombatRoot(&held));
  assert(held.mapPath.contact.serial==125&&!held.pathGraphReceipt&&
     !C1PFWord((const unsigned char*)held.defaults.pathWords,0x380));
 }
 cod1Actors[0]=src;local=0;
 for(mask=0;mask<=7;mask++)for(bit=1;bit<=4;bit*=2){
  int path=StancePathMask(&f);
  assert(path==7&&C1APS14_Allowed(mask,path,bit,&allowed));
  assert(allowed==!!(mask&bit));
 }
 for(i=1;i<=16;i++){
  change=i;
  assert(StancePathMask(&f)<0&&!local);
  cod1Sentients[0].rawGoal.node0040=0;cod1Actors[0]=src;
 }
 change=0;
 puts("PASS exposed combat stance=24 stale=16");
 rootArrival(&src);
 {
  cod1ActorRecord_t*owner=cod1Actors;
  *owner=src;owner->alive=0;owner->critical.stack[0]=6;
  owner->critical.command_count=1;owner->critical.commands[0].operation=1;
  owner->critical.commands[0].state=6;
  owner->scriptedController.entered=1;owner->scriptedController.selectionSerial=13;
  owner->scriptedController.lastSelectionFrame=owner->mapPath.frame;
  owner->scriptedController.currentSource=owner->mapPath.source;
  owner->scriptedController.nativeClass268=owner->mapPath.kind;
  assert(StancePathMask(&f)==7&&!local);
  ++owner->scriptedController.lastSelectionFrame;
  assert(!StanceRouteCurrent(owner)&&StancePathMask(&f)<0);
  *owner=src;
 }
 src.mapPath.source=1;src.mapPath.category=7;src.defaults.allocation.cell0120=4;
 assert(!ActorMapSelectedPath(&src));
 {
  cod1ActorRecord_t side=src;
  side.mapPath.category=2;side.mapPath.source=GSC_MAP_REACQUIRE;
  /* A stopped Actor acquired a contact and +770, then left cover
   * for a category-2 search without a path. Keep both receipts. */
  for(int remaining=1;remaining<=500;remaining++){
   cod1ActorRecord_t next=side,prior;
   next.scriptedController.timer28=203;next.mapPath.contact.serial=22;
   next.mapPath.timeout=204500;next.pair=1;next.mapPath.singleWait=0;
   prior=next;
   assert(ActorMapCombatRoot(&next)&&ActorMapStopDelay(&next,204500-remaining));
   assert(!memcmp(&next,&prior,sizeof(next))&&!ActorMapStopDelay(&next,204500));
   next.mapPath.contact.serial=21;assert(!ActorMapStopDelay(&next,204500-remaining));
   next=prior;next.pair=-1;assert(!ActorMapStopDelay(&next,204500-remaining));
  }
  for(int action=200;action<=215;action++){
   side.scriptedController.timer28=action;
   assert(ActorMapSelectedPath(&side)==((action>=203&&action<=206)||action==208||action==210));
  }
  for(int action=200;action<=210;action++){
   cod1ActorRecord_t q=side;
   q.scriptedController.timer28=action;q.scriptedController.currentSource=GSC_MAP_REACQUIRE;
   q.mapPath.category=action<=202?7:2;
   q.mapPath.contact.serial=46;
   q.goal.assigned=0;q.goal.changed=1;q.positionAssignment=++q.goal.assignment;
   assert(ActorMapSearchContact(&q)==(action!=201));
   assert(!ActorMapSelectedPath(&q)&&!ActorMapCombatRoot(&q));
   q.mapPath.contact.serial=0;assert(!ActorMapSearchContact(&q));
   assert(ActorMapDisplacedSearch(&q)==(action!=201));
   q.goal.assigned=1;q.positionAssignment=0;
   assert(ActorMapDisplacedSearch(&q)==(action!=201));
   {
    cod1ActorRecord_t held=q;
    held.mapPath.timeout=204500;held.pair=0;held.mapPath.singleWait=1;
    assert(ActorMapStopDelay(&held,204300)==(action!=201));
    assert(!ActorMapStopDelay(&held,204500)&&!ActorMapStopDelay(&held,203999));
    held.mapPath.source=held.scriptedController.currentSource=GSC_MAP_COMBAT;
    held.mapPath.category=4;held.defaults.allocation.cell0120=3;
    assert(ActorMapCombatStationary(&held)&&ActorMapStopDelay(&held,204300));
    assert(!ActorMapCombatRoot(&held)&&!ActorMapSelectedPath(&held));
    held.goal.changed=0;assert(!ActorMapStopDelay(&held,204300));held.goal.changed=1;
    held.pathGraphReceipt=held.goalGraphReceipt;assert(!ActorMapStopDelay(&held,204300));
   }
   q.mapPath.contact.serial=46;
   q.pathGraphReceipt=q.goalGraphReceipt;assert(!ActorMapSearchContact(&q));q.pathGraphReceipt=0;
   q.goal.changed=0;assert(!ActorMapSearchContact(&q));q.goal.changed=1;
   q.turretMount.claimedNode40=1;assert(!ActorMapSearchContact(&q));
  }
   /* Replacing a node between a stopped search and its pending PUSH
    * retires the old route. Only the stack survives until dispatch. */
   for(int position=0;position<=1;position++)
   for(int action=200;action<=202;action+=2)
   for(int mode=3;mode<=4;mode++){
    cod1ActorRecord_t q=side,bad,prior;
    q.scriptedController.timer28=action;q.scriptedController.currentSource=GSC_MAP_REACQUIRE;
    q.scriptedController.lastSelectionFrame=q.mapPath.frame;
    q.mapPath.category=q.defaults.allocation.cell025c=7;q.defaults.allocation.cell0120=mode;
    q.critical.native_cell02a4=1;
    assert(ActorMapSelectedPath(&q)&&Cod1ActorCriticalBegin(&q.critical,0)==COD1_CRITICAL_READ_LABEL);
    ++q.goal.assignment;q.goal.changed=1;q.goal.assigned=!position;
    q.positionAssignment=position?q.goal.assignment:0;
    prior=q;
    assert(ActorMapOrdinaryStack(&q)&&ActorMapRetainedCombatShape(&q)&&ActorMapDisplacedSearch(&q));
    assert(!ActorMapSelectedPath(&q)&&!ActorMapCombatRoot(&q)&&!ActorMapCombatSearching(&q));
    assert(!memcmp(&q,&prior,sizeof(q)));
#define NO_STOP_PUSH(op) do{bad=q;op;assert(!ActorMapOrdinaryStack(&bad));}while(0)
    NO_STOP_PUSH(bad.mapPath.source=GSC_MAP_COMBAT);
    NO_STOP_PUSH(bad.scriptedController.currentSource=GSC_MAP_COMBAT);
    NO_STOP_PUSH(bad.scriptedController.lastSelectionFrame++);
    NO_STOP_PUSH(bad.scriptedController.timer28=201);
    NO_STOP_PUSH(bad.defaults.allocation.cell0120=1);
    NO_STOP_PUSH(bad.mapPath.kind=1);
    NO_STOP_PUSH(bad.goal.changed=0);
    NO_STOP_PUSH(bad.goalGraphReceipt++);
    NO_STOP_PUSH(bad.positionAssignment++);
    NO_STOP_PUSH(bad.turretMount.claimedNode40=1);
    NO_STOP_PUSH(bad.combat.coverRoot=1);
    NO_STOP_PUSH(bad.pathGraphReceipt=bad.goalGraphReceipt);
    NO_STOP_PUSH(C1PFSetWord(bad.defaults.pathWords,0x380,0x10000));
    NO_STOP_PUSH(bad.critical.commands[0].state=9);
    NO_STOP_PUSH(bad.critical.commands[0].operation=1);
    NO_STOP_PUSH(bad.critical.command_count=0);
#undef NO_STOP_PUSH
    assert(ActorMapConsumeState(&q,level.time,0)&&q.turretMount.currentTop==1);
    assert(ActorMapOrdinaryStack(&q)&&!ActorMapSelectedPath(&q)&&q.mapPath.goal==prior.mapPath.goal);
    ActorMapStageCritical(&q,q.mapPath.frame+1);
    assert(q.mapPath.goal==q.goal.assignment&&ActorMapSelectedPath(&q)&&!q.pathGraphReceipt);
    assert(Cod1ActorCriticalEnd(&q.critical,0)==COD1_CRITICAL_LEFT);
    assert(ActorMapConsumeState(&q,level.time+50,0)&&!q.turretMount.currentTop&&ActorMapSelectedPath(&q));
   }
   puts("PASS stopped search across goal replacement and state 8, 8 cases and 128 refused mutations");
   /* A two-point remainder was still present when 202 missed both
   * side tests. No provider has replaced it yet. */
  for(int count=1;count<=32;++count){
   cod1ActorRecord_t held=side,bad,prior;
   held.pathGraphReceipt=held.goalGraphReceipt;
   C1PFSetShort(held.defaults.pathWords,0x380,count);
   C1PFSetShort(held.defaults.pathWords,0x382,count<=5?5:count);
   C1PFSetShort(held.defaults.pathWords,0x386,count-1);
   for(int action=203;action<=206;++action){
    held.scriptedController.timer28=action;prior=held;
    assert(ActorMapCombatSearching(&held)&&ActorMapSelectedPath(&held));
    assert(!ActorMapCombatMoving(&held)&&!memcmp(&prior,&held,sizeof(held)));
    bad=held;bad.critical.top=1;bad.critical.stack[1]=COD1_CRITICAL_STATE;
    bad.critical.command_count=1;bad.critical.commands[0].operation=2;
    bad.critical.commands[0].state=COD1_CRITICAL_STATE;
    assert(ActorMapOrdinaryStack(&bad)&&ActorMapSelectedPath(&bad));
#define REFUSE_PATH(op) do{bad=held;op;assert(!ActorMapSelectedPath(&bad));}while(0)
    REFUSE_PATH(bad.pathGraphReceipt++);
    REFUSE_PATH(bad.combat.receipt++);
    REFUSE_PATH(bad.mapPath.goal++);
    REFUSE_PATH(bad.turretMount.claimedNode40=1);
    REFUSE_PATH(bad.turretMount.currentStack[0]=1);
    REFUSE_PATH(bad.pathPlanning=1);
    REFUSE_PATH(bad.defaults.allocation.cell0120=3);
    REFUSE_PATH(bad.nativeData.entity.origin[0]=NAN);
    REFUSE_PATH(C1PFSetShort(bad.defaults.pathWords,0x380,33));
    REFUSE_PATH(C1PFSetShort(bad.defaults.pathWords,0x382,count-1));
    REFUSE_PATH(C1PFSetShort(bad.defaults.pathWords,0x386,count));
    REFUSE_PATH(C1PFSetFloat(bad.defaults.pathWords,(count-1)*28+4,NAN));
    REFUSE_PATH(bad.scriptedController.timer28=208);
    REFUSE_PATH(bad.scriptedController.timer28=210);
#undef REFUSE_PATH
   }
  }
  puts("PASS 128 retained search paths through MAIN and queued transition, 1792 invalid inputs");
  /* 73810 clears both path counts on the new leader. 739A0 can
   * replace that point before the Actor has another Think, including
   * an active critical transition, its queued PUSH or its POP. */
  for(int action=203;action<=206;++action)for(int turn=0;turn<3;++turn){
   cod1ActorRecord_t q=side,prior,bad;
   q.scriptedController.timer28=action;
   q.turretMount.currentTop=turn!=0;q.critical.top=turn!=2;
   if(turn)q.turretMount.currentStack[1]=COD1_CRITICAL_STATE;
   if(turn!=2)q.critical.stack[1]=COD1_CRITICAL_STATE;
   if(turn!=1){
    q.critical.command_count=1;q.critical.commands[0].operation=turn?3:2;
    q.critical.commands[0].state=turn?0:COD1_CRITICAL_STATE;
   }
   q.pathGraphReceipt=q.goalGraphReceipt;
   C1PFSetWord(q.defaults.pathWords,0x380,5*65537u);
   C1PFSetShort(q.defaults.pathWords,0x386,4);
   assert(ActorMapOrdinaryStack(&q)&&ActorMapSelectedPath(&q));
   C1PFSetWord(q.defaults.pathWords,0x380,0);q.pathGraphReceipt=0;
   q.goal.assigned=0;q.goal.changed=1;
   for(int order=1;order<=2;++order){
    q.positionAssignment=++q.goal.assignment;prior=q;
    assert(ActorMapOrdinaryStack(&q)&&!ActorMapSelectedPath(&q)&&!ActorMapCombatRoot(&q));
    assert(!memcmp(&q,&prior,sizeof(q)));
#define NO_OLD_ORDER(op) do{bad=q;op;assert(!ActorMapOrdinaryStack(&bad));}while(0)
    NO_OLD_ORDER(bad.mapPath.goal=bad.goal.assignment+1);
    NO_OLD_ORDER(bad.positionAssignment--);
    NO_OLD_ORDER(bad.goal.changed=0);
    NO_OLD_ORDER(bad.pathGraphReceipt=bad.goalGraphReceipt);
    NO_OLD_ORDER(C1PFSetShort(bad.defaults.pathWords,0x382,1));
    NO_OLD_ORDER(bad.combat.receipt++);
    NO_OLD_ORDER(bad.turretMount.claimedNode40=1);
    NO_OLD_ORDER(bad.scriptedController.timer28=207);
    NO_OLD_ORDER(bad.defaults.allocation.cell0120=3);
    NO_OLD_ORDER(bad.critical.stack[0]=4);
#undef NO_OLD_ORDER
   }
   q.mapPath.goal=q.goal.assignment;++q.mapPath.frame;
   assert(ActorMapSelectedPath(&q)&&ActorMapCombatRoot(&q));
  }
  puts("PASS 24 replaced orders over search transitions, 240 invalid owners");
  side.mapPath.category=7;
  for(int mode=3;mode<=4;++mode)for(int remaining=1;remaining<=500;++remaining){
   cod1ActorRecord_t next=side,bad;
   next.scriptedController.timer28=202;next.defaults.allocation.cell0120=mode;
   next.mapPath.contact.serial=22;next.mapPath.source=3;
   next.mapPath.timeout=204500;next.pair=1;next.mapPath.singleWait=0;
   assert(ActorMapStopped(&next)&&ActorMapCombatSearching(&next));
   rootArrival(&next);
   next.mapPath.source=GSC_MAP_REACQUIRE;rootArrival(&next);next.mapPath.source=3;
   assert(ActorMapCombatRoot(&next)&&ActorMapStopDelay(&next,204500-remaining));
   assert(!ActorMapCombatMoving(&next)&&!ActorMapCombatStopped(&next));
   bad=next;bad.scriptedController.timer28=200;assert(!ActorMapSelectedPath(&bad));
   bad=next;bad.mapPath.category=2;assert(!ActorMapSelectedPath(&bad));
   bad=next;bad.defaults.allocation.cell0120=1;assert(!ActorMapSelectedPath(&bad));
   bad=next;bad.mapPath.contact.serial=0;bad.scriptedController.currentSource=GSC_MAP_REACQUIRE;
   assert(!ActorMapSelectedPath(&bad));
   bad.scriptedController.currentSource=3;bad.scriptedController.lastSelectionFrame=bad.mapPath.frame;
   bad.scriptedController.selectionSerial=9;assert(ActorMapSelectedPath(&bad));
   ++bad.mapPath.frame;assert(!ActorMapSelectedPath(&bad));
  }
  puts("PASS 2001 combat root arrivals, repeated and out-of-range checks and 8004 stale frames");
  puts("PASS 1000 search walks, released peers and 5000 wrong actions, categories, headings or selections");
  for(int action=200;action<=215;action++){
   side.scriptedController.timer28=action;
   assert(ActorMapSelectedPath(&side)==(action==200||action==202));
  }
  side.mapPath.category=2;
  side.scriptedController.timer28=211;side.defaults.allocation.cell0120=3;
  assert(!ActorMapSelectedPath(&side));
  {
   /* A node write during a physical critical section clears the
    * approach after negotiation. Only the search animation survives. */
   cod1ActorRecord_t q=side,bad,prior;
   q.scriptedController.currentSource=GSC_MAP_REACQUIRE;
   q.scriptedController.lastSelectionFrame=q.mapPath.frame;
   q.scriptedController.actorSerial=q.serial=9;q.scriptedController.selectionSerial=35;
   q.scriptedController.lastCategory258=q.defaults.allocation.cell025c=2;
   q.turretMount.currentTop=q.critical.top=1;
   q.turretMount.currentStack[1]=q.critical.stack[1]=COD1_CRITICAL_STATE;
   q.mapPath.timeout=level.time-1;
   C1PFSetShort(q.defaults.pathWords,0x38a,2047);
   q.goal.assigned=1;q.goal.changed=1;q.mapPath.replacement=++q.goal.assignment;
   prior=q;
   assert(ActorMapOrdinaryStack(&q)&&ActorMapRetainedCombatShape(&q));
   assert(!ActorMapSelectedPath(&q)&&!ActorMapCombatRoot(&q)&&!memcmp(&q,&prior,sizeof(q)));
#define NO_HELD_SEARCH(op) do{bad=q;op;assert(!ActorMapCombatSearching(&bad));}while(0)
   NO_HELD_SEARCH(bad.mapPath.replacement--);
   NO_HELD_SEARCH(bad.scriptedController.lastSelectionFrame--);
   NO_HELD_SEARCH(bad.scriptedController.actorSerial++);
   NO_HELD_SEARCH(bad.scriptedController.currentSource=GSC_MAP_COMBAT);
   NO_HELD_SEARCH(bad.scriptedController.timer28=209);
   NO_HELD_SEARCH(bad.scriptedController.nativeClass268=1);
   NO_HELD_SEARCH(bad.goal.changed=0);
   NO_HELD_SEARCH(bad.positionAssignment=bad.goal.assignment;bad.goal.assigned=0);
   NO_HELD_SEARCH(bad.turretMount.claimedNode40=1);
   NO_HELD_SEARCH(bad.turretMount.currentTop=0);
   NO_HELD_SEARCH(bad.critical.stack[0]=1);
   NO_HELD_SEARCH(bad.critical.command_count=1);
   NO_HELD_SEARCH(bad.mapPath.contact.serial=1);
   NO_HELD_SEARCH(bad.mapPath.timeout=level.time);
   NO_HELD_SEARCH(bad.pair=1);
   NO_HELD_SEARCH(bad.combat.coverRoot=1);
   NO_HELD_SEARCH(bad.combat.receipt++);
   NO_HELD_SEARCH(bad.pathGraphReceipt=bad.goalGraphReceipt);
   NO_HELD_SEARCH(C1PFSetWord(bad.defaults.pathWords,0x380,0x10000));
   NO_HELD_SEARCH(C1PFSetShort(bad.defaults.pathWords,0x38a,883));
   ActorMapStageCritical(&q,q.mapPath.frame+1);
   assert(ActorMapSelectedPath(&q)&&ActorMapCombatRoot(&q)&&!ActorMapCombatMoving(&q));
   q.scriptedController.lastSelectionFrame=q.mapPath.frame;
   assert(ActorMapSelectedPath(&q));
   NO_HELD_SEARCH(bad.mapPath.replacement--);
   NO_HELD_SEARCH(bad.scriptedController.lastSelectionFrame-=2);
   NO_HELD_SEARCH(bad.turretMount.currentTop=0);
   q.critical.top=0;q.critical.command_count=1;
   q.critical.commands[0].operation=3;q.critical.commands[0].state=0;
   assert(ActorMapOrdinaryStack(&q));
   NO_HELD_SEARCH(bad.critical.commands[0].operation=2);
   q.turretMount.currentTop=0;q.critical.command_count=0;
   assert(!ActorMapSelectedPath(&q)&&!ActorMapCombatRoot(&q));
#undef NO_HELD_SEARCH
   puts("PASS node replacement during critical reacquisition, retired route and physical POP");
  }
  {
   cod1ActorRecord_t point=side,bad;
   point.defaults.allocation.cell0120=4;point.turretMount.claimedNode40=1;
   point.combat.coverRoot=0;cod1Sentients[0].rawGoal.node0040=22;
   /* A temporary search point survives PUSH 8 and POP, including
    * the switch from the search animation to the ordinary stop. */
   for(int k=0;k<2;k++){
    cod1ActorRecord_t held=point,old;
    cod1ActorActualState_t state={0};
    cod1ActorStateCallbacks_t cb={&held,ActorLocomotionState};
    int result=-1;
    if(k){held.mapPath.source=1;held.mapPath.category=7;}
    old=held;state.stack[0]=2;
    assert(Cod1ActorCriticalBegin(&held.critical,0)==COD1_CRITICAL_READ_LABEL);
    assert(Cod1ActorStateConsume(&state,&held.critical,level.time,&cb));
    assert(state.top==1&&state.stack[1]==8);
    held.turretMount.currentTop=1;held.turretMount.currentStack[1]=8;
    assert(Cod1ActorCriticalEnd(&held.critical,0)==COD1_CRITICAL_LEFT);
    assert(Cod1ActorStateConsume(&state,&held.critical,level.time,&cb)&&!state.top&&state.stack[0]==2);
    assert(held.scriptedController.timer28==211&&held.turretMount.claimedNode40&&
           cod1Sentients[0].rawGoal.node0040==22&&!memcmp(&held.mapPath,&old.mapPath,sizeof(old.mapPath)));
    bad=old;bad.combat.coverRoot=4;assert(!ActorLocomotionState(&bad,COD1_ACTOR_STATE_SUSPEND,2,8,&result));
    bad=old;bad.scriptedController.timer28=215;assert(!ActorLocomotionState(&bad,COD1_ACTOR_STATE_RESUME,2,8,&result));
    bad=old;bad.turretMount.claimedNode40=0;assert(!ActorLocomotionState(&bad,COD1_ACTOR_STATE_SUSPEND,2,8,&result));
    bad=old;bad.combat.receipt++;assert(!ActorLocomotionState(&bad,COD1_ACTOR_STATE_RESUME,2,8,&result));
   }
   for(int count=0;count<=32;++count){
    point.pathGraphReceipt=count?point.goalGraphReceipt:0;
    C1PFSetWord(point.defaults.pathWords,0x380,count*65537u);
    assert(ActorMapCombatSearching(&point)&&ActorMapSelectedPath(&point));
    assert(!ActorMapCombatMoving(&point)&&!ActorMapCoverFiring(&point));
    bad=point;bad.turretMount.claimedNode40=0;assert(!ActorMapSelectedPath(&bad));
    bad=point;bad.pathGraphReceipt++;assert(!ActorMapSelectedPath(&bad));
    bad=point;bad.combat.coverRoot=6;assert(!ActorMapSelectedPath(&bad));
    bad=point;bad.turretMount.currentStack[0]=1;assert(!ActorMapSelectedPath(&bad));
    bad=point;bad.mapPath.goal++;assert(!ActorMapSelectedPath(&bad));
    bad=point;bad.combat.receipt++;assert(!ActorMapSelectedPath(&bad));
   }
   cod1Sentients[0].rawGoal.node0040=0;
   assert(!ActorMapSelectedPath(&point));
   puts("PASS 33 point selections before the first movement and 199 stale graph or claim states");
  }
  side.pathGraphReceipt=side.goalGraphReceipt;
  C1PFSetShort((unsigned char*)side.defaults.pathWords,0x380,2);
  assert(ActorMapCombatSearching(&side)&&ActorMapSelectedPath(&side));
  /* Reproduce a 4 -> 2 transition at t=188250. 53F68 wrote +770
   * at 187800. The search step owns the replacement path immediately. */
  for(int paired=0;paired<2;paired++)for(int remaining=1;remaining<=500;remaining++){
   cod1ActorRecord_t next=side,bad,prior;
   const int now=188300-remaining;
   next.pair=paired;next.avoidance77c.owner.slot=21;
   next.mapPath.timeout=188300;next.mapPath.singleWait=!paired;
   C1PFSetShort(next.defaults.pathWords,0x382,2);C1PFSetShort(next.defaults.pathWords,0x38a,2047);
   prior=next;
   assert(ActorMapCombatWait(&next,now)&&ActorMapStopDelay(&next,now));
   assert(!ActorMapCombatWait(&next,187799)&&!ActorMapStopDelay(&next,188300));
   assert(!memcmp(&next,&prior,sizeof(next))&&!ActorMapRetainedStop(&next));
#define REFUSE_ROOT_WAIT(op) do{bad=next;op;assert(!ActorMapCombatWait(&bad,now));}while(0)
   REFUSE_ROOT_WAIT(bad.pair=-1);
   REFUSE_ROOT_WAIT(bad.pair=!paired);
   REFUSE_ROOT_WAIT(bad.mapPath.singleWait=2);
   REFUSE_ROOT_WAIT(bad.mapPath.contact.serial=21);
      bad=next;bad.mapPath.contact.serial=22;assert(ActorMapCombatWait(&bad,now));
   REFUSE_ROOT_WAIT(bad.pathGraphReceipt++);
   REFUSE_ROOT_WAIT(bad.mapPath.goal++);
   REFUSE_ROOT_WAIT(bad.combat.receipt++);
   REFUSE_ROOT_WAIT(bad.critical.stack[0]=4);
   REFUSE_ROOT_WAIT(bad.turretMount.currentStack[0]=4);
   REFUSE_ROOT_WAIT(bad.defaults.allocation.cell0120=4);
   REFUSE_ROOT_WAIT(bad.pathPlanning=1);
   REFUSE_ROOT_WAIT(bad.scriptedController.timer28=210);
   REFUSE_ROOT_WAIT(bad.mapPath.category=7);
   REFUSE_ROOT_WAIT(bad.alive=0);
   REFUSE_ROOT_WAIT(C1PFSetShort(bad.defaults.pathWords,0x382,1));
   REFUSE_ROOT_WAIT(C1PFSetShort(bad.defaults.pathWords,0x386,2));
   REFUSE_ROOT_WAIT(C1PFSetShort(bad.defaults.pathWords,0x38a,-1));
   REFUSE_ROOT_WAIT(C1PFSetShort(bad.defaults.pathWords,0x38a,2046));
   REFUSE_ROOT_WAIT(C1PFSetShort(bad.defaults.pathWords,0x38a,2048));
   if(paired)REFUSE_ROOT_WAIT(C1PFSetShort(bad.defaults.pathWords,0x38a,22));
#undef REFUSE_ROOT_WAIT
   /* A scan can drop +778/+77C while the Actor is searching. The
    * next sidestep inherits a numeric +6FE without an active pair.
    * It must not probe that slot or edit the waiting route. */
   for(int idx=0;idx<5;idx++){
    const int tails[5]={21,22,0,880,2047};
    const int tail=tails[idx],ok=!paired||tail==21||tail==2047;
    cod1ActorRecord_t held=next,before;
    C1PFSetShort(held.defaults.pathWords,0x38a,tail);before=held;
    assert(ActorMapStopDelay(&held,now)==ok);
    assert(ActorMapStepObstacles(NULL,&held,now,0,1,0)==ok);
    assert(!memcmp(&held,&before,sizeof(held)));
   }
   next=prior;next.defaults.allocation.cell0120=4;
   next.mapPath.category=1;next.mapPath.source=2;
   assert(ActorMapCombatMoving(&next)&&!ActorMapStopDelay(&next,now));
   next=prior;next.scriptedController.timer28=203;next.defaults.allocation.cell0120=4;
   assert(ActorMapCombatWait(&next,now));
   next.pathGraphReceipt=0;C1PFSetWord(next.defaults.pathWords,0x380,0);
   assert(ActorMapCombatWait(&next,now));
   next.scriptedController.timer28=202;next.defaults.allocation.cell0120=3;
   next.mapPath.source=GSC_MAP_COMBAT;next.mapPath.category=4;
   assert(ActorMapCombatWait(&next,now));
  }
  puts("PASS 1000 combat search and root delays across retirement, replanning and deadline expiry");
  side.defaults.allocation.cell0120=4;assert(!ActorMapSelectedPath(&side));
  side.scriptedController.timer28=207;assert(ActorMapSelectedPath(&side));
  side.scriptedController.timer28=208;assert(!ActorMapSelectedPath(&side));
  side.scriptedController.timer28=209;assert(ActorMapSelectedPath(&side));
  side.scriptedController.timer28=210;assert(!ActorMapSelectedPath(&side));
  side.scriptedController.timer28=211;
  side.mapPath.source=3;side.mapPath.category=1;
  assert(ActorMapCombatMoving(&side)&&ActorMapSelectedPath(&side));
  side.pathGraphReceipt++;assert(!ActorMapSelectedPath(&side));
  puts("PASS reacquire category and side path ownership");
 }
 src.scriptedController.timer28=215;
 assert(ActorMapStopped(&src)&&ActorMapCombatStopped(&src)&&ActorMapSelectedPath(&src));
 {
  cod1ActorRecord_t wait=src,mutated;
  unsigned char*p=(unsigned char*)wait.defaults.pathWords;
  const int now=level.time;
  wait.mapPath.timeout=now+500;
  /* 572C0 chose WALK in category 7 with +6F4 empty. 4E187 then
   * released the contact under an actual transition. 593BE rolls
   * the frame, but does not choose a new gait or start another wait. */
  for(int route=0;route<3;route++)for(int elapsed=50;elapsed<=550;elapsed+=50){
   cod1ActorRecord_t q=wait,bad,prior;
   q.mapPath.source=q.scriptedController.currentSource=3;
   q.scriptedController.selectionSerial=14;
   q.scriptedController.lastSelectionFrame=q.mapPath.frame;
   q.scriptedController.timer28=route==0?211:route==1?215:202;
   q.mapPath.contact.serial=22;
   q.mapPath.singleWait=1;
   C1PFSetShort(q.defaults.pathWords,0x38a,589);
   assert(ActorMapStopped(&q)&&ActorMapSelectedPath(&q));
   assert(Cod1ActorCriticalBegin(&q.critical,0)==COD1_CRITICAL_READ_LABEL);
   assert(ActorMapConsumeState(&q,now,0));
   level.time=now+elapsed;
   q.mapPath.contact.serial=0;
   assert(ActorMapStopped(&q)&&ActorMapSelectedPath(&q));
   ++q.mapPath.frame;prior=q;
   assert(ActorMapCriticalStopOwner(&q)&&ActorMapStopped(&q)&&ActorMapSelectedPath(&q));
   assert(!ActorMapRetainedStop(&q)&&!memcmp(&prior,&q,sizeof(q)));
   if(route!=2)assert(ActorMapStopDelay(&q,level.time)==(elapsed<500));
#define REFUSE_RELEASE(op) do{bad=q;op;assert(!ActorMapSelectedPath(&bad));}while(0)
   REFUSE_RELEASE(bad.turretMount.currentTop=0);
   REFUSE_RELEASE(bad.turretMount.currentStack[1]=7);
   REFUSE_RELEASE(++bad.mapPath.frame);
   REFUSE_RELEASE(bad.scriptedController.lastSelectionFrame=0);
   REFUSE_RELEASE(bad.scriptedController.lastSelectionFrame=bad.mapPath.frame+1);
   REFUSE_RELEASE(bad.scriptedController.selectionSerial=0);
   REFUSE_RELEASE(bad.scriptedController.currentSource=2);
   REFUSE_RELEASE(bad.mapPath.goal++);
   REFUSE_RELEASE(bad.combat.receipt++);
   REFUSE_RELEASE(bad.pathGraphReceipt=bad.goalGraphReceipt);
   REFUSE_RELEASE(C1PFSetShort(bad.defaults.pathWords,0x382,1));
#undef REFUSE_RELEASE
   ++q.scriptedController.lastSelectionFrame;
   assert(Cod1ActorCriticalEnd(&q.critical,0)==COD1_CRITICAL_LEFT);
   assert(ActorMapConsumeState(&q,level.time,0)&&ActorMapSelectedPath(&q));
   assert(q.mapPath.timeout==now+500&&!q.mapPath.contact.serial);
   ++q.mapPath.frame;assert(!ActorMapSelectedPath(&q));
   level.time=now;
  }
  puts("PASS 33 released walk contacts through critical frames and POP, 363 invalid owners");
  assert(ActorMapStopDelay(&wait,now)&&!ActorMapStopDelay(&wait,now-1));
  assert(ActorMapCombatWait(&wait,now)&&!ActorMapCombatWait(&wait,now-1));
  assert(ActorMapStopDelay(&wait,now+499)&&!ActorMapStopDelay(&wait,now+500));
  {
   cod1ActorRecord_t replacement=wait;
   replacement.goal.assignment++;replacement.goal.changed=1;
   assert(ActorMapStopDelay(&replacement,now)&&!ActorMapSelectedPath(&replacement));
   mutated=replacement;mutated.goal.changed=0;assert(!ActorMapStopDelay(&mutated,now));
   mutated=replacement;mutated.goal.assigned=0;assert(!ActorMapStopDelay(&mutated,now));
   for(int source=1;source<=3;++source){
    replacement.mapPath.source=source;
    replacement.mapPath.category=source==1?7:1;
    cod1Actors[0]=replacement;change=0;local=0;
    assert(StancePathMask(&f)==7&&!local&&!ActorMapSelectedPath(cod1Actors));
    selection=0;assert(StancePathMask(&f)<0);selection=37;
    for(i=1;i<=22;i++){
     if(i>9&&i<17)continue;
     change=i;
     assert(StancePathMask(&f)<0&&!local);
     cod1Actors[0]=replacement;cod1Sentients[0].rawGoal.node0040=0;
    }
   }
   change=0;cod1Actors[0]=src;
   puts("PASS goal replacement during stop, run and walk, stale MAIN and route refused");
  }
  wait.pathGraphReceipt=wait.goalGraphReceipt;
  C1PFSetShort(p,0x380,4);C1PFSetShort(p,0x382,4);
  assert(!ActorMapStopped(&wait)&&ActorMapRetainedStop(&wait));
  assert(ActorMapStopDelay(&wait,now)&&ActorMapSelectedPath(&wait));
  {
   cod1ActorRecord_t ordinary=wait;
   unsigned char*head=ordinary.defaults.pathWords;
   C1PFSetShort(head,0x38a,81);
   ordinary.pair=1;ordinary.avoidance77c.owner.slot=81;
   assert(ActorMapRetainedStop(&ordinary)&&ActorMapSelectedPath(&ordinary));
   ordinary.avoidance77c.owner.slot=79;assert(!ActorMapRetainedStop(&ordinary));
   C1PFSetShort(head,0x38a,2047);assert(ActorMapRetainedStop(&ordinary));
   ordinary.pair=-1;assert(!ActorMapRetainedStop(&ordinary));
   ordinary.pair=0;ordinary.mapPath.timeout=0;
   C1PFSetShort(head,0x38a,81);
   ordinary.defaults.cell0774=now+1000;
   assert(ActorMapRetainedStop(&ordinary)&&ActorMapSelectedPath(&ordinary));
   assert(!ActorMapStopDelay(&ordinary,now));
   ordinary.defaults.cell0774++;assert(!ActorMapRetainedStop(&ordinary));
   ordinary.defaults.cell0774=now;assert(!ActorMapRetainedStop(&ordinary));
   ordinary.defaults.cell0774=now+50;ordinary.mapPath.singleWait=1;
   assert(!ActorMapRetainedStop(&ordinary));
   ordinary.mapPath.singleWait=0;ordinary.pair=1;ordinary.avoidance77c.owner.slot=81;
   assert(!ActorMapRetainedStop(&ordinary));
   ordinary.pair=0;C1PFSetShort(head,0x38a,2046);assert(!ActorMapRetainedStop(&ordinary));
   puts("PASS combat pair identities, new path tail and independent one-second retry");
  }
  mutated=wait;mutated.mapPath.source=3;mutated.scriptedController.currentSource=1;
  assert(!ActorMapSelectedPath(&mutated));
  mutated.mapPath.contact.serial=9;
  assert(ActorMapRetainedStop(&mutated)&&ActorMapSelectedPath(&mutated)&&ActorMapStopDelay(&mutated,now));
  mutated.mapPath.contact.serial=0;mutated.scriptedController.currentSource=3;
  mutated.scriptedController.selectionSerial=13;
  mutated.scriptedController.lastSelectionFrame=mutated.mapPath.frame;
  assert(ActorMapRetainedStop(&mutated)&&ActorMapSelectedPath(&mutated));
  mutated.scriptedController.lastSelectionFrame--;
  assert(!ActorMapSelectedPath(&mutated));
  level.time=now+500;
  assert(ActorMapSelectedPath(&wait)&&!ActorMapStopDelay(&wait,level.time));
  level.time++;assert(!ActorMapSelectedPath(&wait));level.time=now;
  /* A held 53500 pair outlives +770 under 593BE. Reproduce the
   * inherited driver's physical tail, including a released +11D0. */
  for(int base=1;base<=2;base++)for(int pair=1;pair<=2;pair++)for(int source=1;source<=3;source+=2){
   cod1ActorRecord_t overlay=wait,bad;
   const unsigned savedNode=cod1Sentients[0].rawGoal.node0040;
   unsigned char saved[C1PF_BYTES];
   cod1Sentients[0].rawGoal.node0040=base==1?22:0;
   overlay.turretMount.claimedNode40=base==1;
   overlay.turretMount.currentStack[0]=overlay.critical.stack[0]=base;
   overlay.scriptedController.timer28=base==1?100:215;
   overlay.scriptedController.currentSource=overlay.mapPath.source=source;
   overlay.scriptedController.selectionSerial=9;
   overlay.scriptedController.lastSelectionFrame=overlay.mapPath.frame;
   overlay.mapPath.singleWait=0;overlay.mapPath.contact.serial=0;
   overlay.pair=pair;overlay.avoidance77c.owner.slot=81;
   C1PFSetShort(overlay.defaults.pathWords,0x38a,pair==1?81:96);
   memcpy(saved,overlay.defaults.pathWords,sizeof(saved));
   level.time=now+150;
   assert(Cod1ActorCriticalBegin(&overlay.critical,0)==COD1_CRITICAL_READ_LABEL);
   assert(!ActorMapCriticalStopOwner(&overlay)&&ActorMapSelectedPath(&overlay));
   assert(ActorMapConsumeState(&overlay,level.time,0)&&ActorMapSelectedPath(&overlay));
   level.time=now+500;
   assert(ActorMapSelectedPath(&overlay)&&!ActorMapCombatWait(&overlay,level.time));
   level.time+=50;
   assert(ActorMapCriticalStopOwner(&overlay)&&ActorMapSelectedPath(&overlay));
   assert(!ActorMapStopDelay(&overlay,level.time)&&!ActorMapCombatWait(&overlay,level.time));
   /* A bend retry has no pair or half-second timeout. At the exact
    * expiry and afterwards a closed state 8 still owns stance queries. */
   bad=overlay;bad.pair=0;bad.mapPath.timeout=0;bad.defaults.cell0774=level.time;
   assert(ActorMapRetainedStop(&bad)&&ActorMapSelectedPath(&bad)&&!ActorMapStopDelay(&bad,level.time));
   bad.defaults.cell0774-=50;
   assert(ActorMapRetainedStop(&bad)&&ActorMapOrdinaryStack(&bad)&&ActorMapSelectedPath(&bad));
   bad.defaults.cell0774=0;assert(!ActorMapRetainedStop(&bad));
   bad.defaults.cell0774=level.time-50;bad.mapPath.frame+=2;assert(!ActorMapRetainedStop(&bad));
   bad.mapPath.frame-=2;bad.turretMount.currentTop=0;assert(!ActorMapRetainedStop(&bad));
#define REFUSE_CRITICAL_STOP(op) do{bad=overlay;op;assert(!ActorMapSelectedPath(&bad));}while(0)
   REFUSE_CRITICAL_STOP(bad.pair=-1);
   REFUSE_CRITICAL_STOP(bad.mapPath.timeout=0);
   REFUSE_CRITICAL_STOP(bad.mapPath.singleWait=1);
   REFUSE_CRITICAL_STOP(bad.mapPath.frame+=2);
   REFUSE_CRITICAL_STOP(bad.scriptedController.selectionSerial=0);
   REFUSE_CRITICAL_STOP(bad.scriptedController.currentSource=2);
   REFUSE_CRITICAL_STOP(bad.scriptedController.lastSelectionFrame++);
   REFUSE_CRITICAL_STOP(bad.turretMount.currentStack[1]=7);
   REFUSE_CRITICAL_STOP(bad.pathGraphReceipt++);
   REFUSE_CRITICAL_STOP(bad.mapPath.goal++);
   REFUSE_CRITICAL_STOP(C1PFSetShort(bad.defaults.pathWords,0x38a,pair==1?82:0));
   REFUSE_CRITICAL_STOP(C1PFSetShort(bad.defaults.pathWords,0x38a,2046));
#undef REFUSE_CRITICAL_STOP
   ++overlay.mapPath.frame;assert(ActorMapSelectedPath(&overlay));
   ++overlay.scriptedController.lastSelectionFrame;
   assert(Cod1ActorCriticalEnd(&overlay.critical,0)==COD1_CRITICAL_LEFT);
   assert(ActorMapSelectedPath(&overlay)&&ActorMapConsumeState(&overlay,level.time,0));
   assert(!ActorMapCriticalStopOwner(&overlay)&&!ActorMapSelectedPath(&overlay));
   assert(!memcmp(saved,overlay.defaults.pathWords,sizeof(saved))&&overlay.mapPath.timeout==now+500);
   cod1Sentients[0].rawGoal.node0040=savedNode;level.time=now;
  }
  puts("PASS state 8 retains selected combat STOP and separation WALK through +770 expiry and pending POP");
  mutated=wait;mutated.pathGraphReceipt++;assert(!ActorMapSelectedPath(&mutated));
  mutated=wait;mutated.mapPath.goal++;assert(!ActorMapSelectedPath(&mutated));
  mutated=wait;mutated.combat.receipt++;assert(!ActorMapSelectedPath(&mutated));
  mutated=wait;mutated.scriptedController.timer28=200;assert(!ActorMapSelectedPath(&mutated));
  mutated=wait;mutated.mapPath.source=2;assert(!ActorMapSelectedPath(&mutated));
  mutated=wait;mutated.defaults.allocation.cell0120=3;assert(!ActorMapSelectedPath(&mutated));
  wait.mapPath.timeout=0;assert(!ActorMapSelectedPath(&wait));
  C1PFSetShort(p,0x38a,2047);
  assert(ActorMapRetainedStop(&wait)&&ActorMapSelectedPath(&wait));
  C1PFSetShort(p,0x382,3);assert(!ActorMapSelectedPath(&wait));
  C1PFSetShort(p,0x382,33);assert(!ActorMapSelectedPath(&wait));
  puts("PASS stopped combat travel with a retained route and 500 ms player delay");
 }
 src.mapPath.goal--;
 assert(ActorMapCombatStopped(&src)&&!ActorMapSelectedPath(&src));
 src.mapPath.goal++;
 src.pathGraphReceipt=src.goalGraphReceipt;
 assert(!ActorMapCombatStopped(&src)&&!ActorMapSelectedPath(&src));
 {
  cod1ActorRecord_t moving=src,mutated;
  moving.mapPath.category=1;moving.mapPath.source=2;
  C1PFSetShort((unsigned char*)moving.defaults.pathWords,0x380,4);
  C1PFSetShort((unsigned char*)moving.defaults.pathWords,0x382,4);
  assert(ActorMapCombatMoving(&moving)&&ActorMapSelectedPath(&moving));
  {
   cod1ActorRecord_t cover=moving;
   cover.scriptedController.timer28=200;cover.mapPath.source=GSC_MAP_COMBAT;
   cover.mapPath.category=4;cover.defaults.allocation.cell0120=3;
   assert(Cod1ActorCriticalAppend(&cover.critical,1,1));cover.critical.stack[0]=1;
   assert(!ActorMapOrdinaryStack(&cover));
   cod1Sentients[0].rawGoal.node0040=12;cover.turretMount.claimedNode40=1;
   assert(ActorMapCoverQueued(&cover)&&ActorMapSelectedPath(&cover));
   {
    cod1ActorRecord_t q=cover,bad,prior;
    q.serial=q.scriptedController.actorSerial=9;
    q.alive=q.scriptedController.entered=1;
    q.scriptedController.selectionSerial=16;q.combat.coverRoot=6;
    q.mapPath.frame=q.scriptedController.lastSelectionFrame=3181;
    q.scriptedController.currentSource=GSC_MAP_COMBAT;
    q.defaults.allocation.cell025c=4;
    q.critical.native_cell02a4=1;
    q.turretMount.currentStack[1]=COD1_CRITICAL_STATE;
    C1PFSetShort(q.defaults.pathWords,0x380,1);
    C1PFSetShort(q.defaults.pathWords,0x382,1);
    assert(Cod1ActorCriticalBegin(&q.critical,0)==COD1_CRITICAL_READ_LABEL);
    prior=q;
    assert(ActorMapCoverQueued(&q)&&!ActorMapCoverClaimQueued(&q)&&ActorMapOrdinaryStack(&q));
    assert(ActorMapSelectedPath(&q)&&ActorMapCombatRoot(&q)&&ActorMapInterruptRow(&q)==2);
    assert(!ActorMapCombatMoving(&q)&&!ActorMapCoverFiring(&q)&&!memcmp(&q,&prior,sizeof(q)));
    /* A crouch-to-stand notetrack can finish just after an interrupt
     * queued cover and the transition entered a critical section. */
    q.scriptedController.timer28=202;
    C1PFSetShort(q.defaults.pathWords,0x380,3);
    C1PFSetShort(q.defaults.pathWords,0x382,3);
    prior=q;
    assert(ActorMapCoverCritical(&q)&&ActorMapOrdinaryStack(&q)&&ActorMapCoverQueued(&q));
    assert(ActorMapSelectedPath(&q)&&ActorMapCombatRoot(&q)&&ActorMapInterruptRow(&q)==2);
    assert(!ActorMapCombatMoving(&q)&&!ActorMapCoverFiring(&q)&&!memcmp(&q,&prior,sizeof(q)));
#define BAD_COVER_PUSH(op) do{bad=q;op;assert(!ActorMapCoverQueued(&bad));}while(0)
    BAD_COVER_PUSH(bad.alive=0);BAD_COVER_PUSH(bad.critical.command_count=1);
    BAD_COVER_PUSH(bad.critical.command_count=3);BAD_COVER_PUSH(bad.critical.top=0);
    BAD_COVER_PUSH(bad.critical.commands[0].state=2);BAD_COVER_PUSH(bad.critical.commands[0].operation=2);
    BAD_COVER_PUSH(bad.critical.commands[1].state=9);BAD_COVER_PUSH(bad.critical.commands[1].operation=1);
    BAD_COVER_PUSH(bad.critical.stack[1]=7);BAD_COVER_PUSH(bad.critical.stack[0]=2);
    BAD_COVER_PUSH(bad.turretMount.currentTop=1);BAD_COVER_PUSH(bad.turretMount.claimedNode40=0);
    BAD_COVER_PUSH(bad.combat.receipt++);BAD_COVER_PUSH(bad.pathGraphReceipt++);
    BAD_COVER_PUSH(bad.mapPath.goal++);BAD_COVER_PUSH(bad.scriptedController.actorSerial++);
    BAD_COVER_PUSH(bad.scriptedController.selectionSerial=0);BAD_COVER_PUSH(bad.scriptedController.force250=1);
    BAD_COVER_PUSH(bad.scriptedController.currentSource=2);BAD_COVER_PUSH(bad.scriptedController.timer28=100);
    BAD_COVER_PUSH(bad.scriptedController.timer28=201);BAD_COVER_PUSH(bad.scriptedController.timer28=208);
    BAD_COVER_PUSH(C1PFSetShort(bad.defaults.pathWords,0x382,2));
    BAD_COVER_PUSH(bad.scriptedController.lastSelectionFrame--);BAD_COVER_PUSH(bad.mapPath.source=2);
    BAD_COVER_PUSH(bad.defaults.allocation.cell0120=4);BAD_COVER_PUSH(bad.mapPath.kind=1);
    BAD_COVER_PUSH(C1PFSetShort(bad.defaults.pathWords,0x380,0));
#undef BAD_COVER_PUSH
    /* Follow the actual post-consumer state through SELECT and POP. */
    q.critical.command_count=0;q.turretMount.currentStack[0]=1;
    q.turretMount.currentTop=1;q.scriptedController.timer28=100;
    assert(!ActorMapCoverQueued(&q)&&ActorMapSelectedPath(&q)&&ActorMapInterruptRow(&q)==8);
    ActorMapStageCritical(&q,3182);
    assert(ActorMapCombatRoot(&q)&&!ActorMapCombatMoving(&q));
    bad=q;++bad.mapPath.frame;assert(!ActorMapSelectedPath(&bad));
    bad=q;bad.scriptedController.timer28=101;assert(!ActorMapSelectedPath(&bad));
    bad.defaults.allocation.cell0120=1;
    assert(ActorMapCoverCritical(&bad)&&ActorMapSelectedPath(&bad)&&ActorMapCombatRoot(&bad));
    assert(!ActorMapCoverFiring(&bad)&&!ActorMapCombatMoving(&bad));
    assert(Cod1ActorCriticalEnd(&bad.critical,0)==COD1_CRITICAL_LEFT);
    assert(ActorMapOrdinaryStack(&bad)&&ActorMapCombatRoot(&bad));
    assert(ActorMapConsumeState(&bad,level.time,0)&&!ActorMapCoverCritical(&bad));
    bad=q;bad.defaults.allocation.cell0120=1;assert(!ActorMapSelectedPath(&bad));
    bad=q;bad.critical.commands[0].state=7;bad.critical.command_count=1;
    assert(!ActorMapOrdinaryStack(&bad));
    q.scriptedController.lastSelectionFrame=3182;
    assert(Cod1ActorCriticalEnd(&q.critical,0)==COD1_CRITICAL_LEFT);
    assert(ActorMapOrdinaryStack(&q)&&ActorMapSelectedPath(&q));
    assert(ActorMapConsumeState(&q,level.time,0)&&!q.turretMount.currentTop);
    assert(ActorMapOrdinaryStack(&q)&&!ActorMapCoverCritical(&q)&&!ActorMapSelectedPath(&q));
    assert(ActorMapInterruptRow(&q)==1&&q.scriptedController.selectionSerial==16);
    puts("PASS SET 1 + PUSH 8 from actions 200/202, 28 bad queues or owners, held root and POP");
   }
   assert(ActorMapInterruptRow(&cover)==2);
   mutated=cover;mutated.alive=0;assert(!ActorMapInterruptRow(&mutated));
   mutated.critical.stack[0]=6;mutated.critical.commands[0].state=6;
   assert(ActorMapInterruptRow(&mutated)==2);
   mutated.turretMount.currentStack[0]=1;assert(ActorMapInterruptRow(&mutated)==1);
   mutated.turretMount.currentStack[0]=6;assert(!ActorMapInterruptRow(&mutated));
   cover.critical.commands[0].state=2;assert(!ActorMapSelectedPath(&cover));
   cover.critical.command_count=0;cover.turretMount.currentStack[0]=1;
   cover.scriptedController.timer28=100;cover.defaults.allocation.cell0120=4;
   cover.mapPath.source=2;cover.mapPath.category=1;
   assert(ActorMapCoverTravel(&cover)&&ActorMapCombatMoving(&cover)&&ActorMapSelectedPath(&cover));
   assert(ActorMapInterruptRow(&cover)==1);
   validateCoverPain(cover);
   /* Burnville, 32300. A second POP7 reclaims the cover path with
    * 300 ms of a player separation wait still in force. */
   {
    cod1ActorRecord_t q=cover,bad,prior;
    q.alive=q.scriptedController.entered=1;
    q.serial=q.scriptedController.actorSerial=9;
    q.mapPath.frame=q.scriptedController.lastSelectionFrame=629;
    q.mapPath.source=q.scriptedController.currentSource=GSC_MAP_PAIN;
    q.scriptedController.selectionSerial=13;
    q.mapPath.category=4;q.defaults.allocation.cell0120=1;
    q.mapPath.timeout=32600;q.mapPath.singleWait=0;
    q.pair=1;q.avoidance77c.owner.slot=0;
    C1PFSetShort(q.defaults.pathWords,0x380,2);C1PFSetShort(q.defaults.pathWords,0x382,2);
    C1PFSetShort(q.defaults.pathWords,0x38a,0);
    prior=q;
    for(int ms=1;ms<=500;ms++)assert(ActorMapCombatWait(&q,32600-ms));
    assert(!ActorMapCombatWait(&q,32099)&&!ActorMapCombatWait(&q,32600));
    assert(!ActorMapSelectedPath(&q)&&!ActorMapCombatRoot(&q)&&!memcmp(&q,&prior,sizeof(q)));
#define BAD_PAIN_WAIT(op) do{bad=q;op;assert(!ActorMapCombatWait(&bad,32300));}while(0)
    BAD_PAIN_WAIT(++bad.serial);BAD_PAIN_WAIT(bad.alive=0);BAD_PAIN_WAIT(bad.pair=-1);
    BAD_PAIN_WAIT(bad.scriptedController.selectionSerial=0);BAD_PAIN_WAIT(++bad.mapPath.frame);
    BAD_PAIN_WAIT(bad.scriptedController.force250=1);BAD_PAIN_WAIT(bad.scriptedController.painHeldNode=3);
    BAD_PAIN_WAIT(bad.scriptedController.currentSource=2);BAD_PAIN_WAIT(bad.mapPath.source=2);
    BAD_PAIN_WAIT(++bad.mapPath.goal);BAD_PAIN_WAIT(++bad.mapPath.kind);
    BAD_PAIN_WAIT(++bad.combat.receipt);BAD_PAIN_WAIT(++bad.pathGraphReceipt);
    BAD_PAIN_WAIT(bad.critical.command_count=1);BAD_PAIN_WAIT(bad.critical.stack[0]=2);
    BAD_PAIN_WAIT(bad.turretMount.claimedNode40=0);BAD_PAIN_WAIT(bad.turretMount.currentTop=1);
    BAD_PAIN_WAIT(bad.mapPath.singleWait=1);BAD_PAIN_WAIT(bad.avoidance77c.owner.slot=1);
    BAD_PAIN_WAIT(C1PFSetShort(bad.defaults.pathWords,0x380,0));
    /* A hit during a stop cleared the path. On POP 7 no new
     * cover was found, leaving the same separation deadline. */
    q.pathGraphReceipt=0;C1PFSetWord(q.defaults.pathWords,0x380,0);
    C1PFSetShort(q.defaults.pathWords,0x38a,355);
    q.turretMount.currentStack[0]=q.critical.stack[0]=2;
    q.turretMount.claimedNode40=0;q.combat.coverRoot=0;
    q.scriptedController.painEnteredMs=32250;q.combat.attempt=32300;
    for(int action=200;action<=202;action+=2)for(int pair=0;pair<=2;pair++){
     q.pair=pair;q.mapPath.singleWait=!pair;
     q.scriptedController.timer28=action;prior=q;
     assert(ActorMapCombatWait(&q,32300)&&!ActorMapCombatWait(&q,32301));
     assert(!ActorMapSelectedPath(&q)&&!ActorMapCombatRoot(&q)&&!memcmp(&q,&prior,sizeof(q)));
     BAD_PAIN_WAIT(--bad.combat.attempt);BAD_PAIN_WAIT(++bad.combat.attempt);
     BAD_PAIN_WAIT(bad.combat.active=0);BAD_PAIN_WAIT(++bad.combat.receipt);
     BAD_PAIN_WAIT(bad.scriptedController.painEnteredMs=32300);
     BAD_PAIN_WAIT(bad.scriptedController.timer28=215);
     BAD_PAIN_WAIT(bad.scriptedController.force250=1);
     BAD_PAIN_WAIT(bad.scriptedController.painHeldNode=3);
     BAD_PAIN_WAIT(bad.combat.coverRoot=3);BAD_PAIN_WAIT(++bad.pathGraphReceipt);
     BAD_PAIN_WAIT(bad.turretMount.claimedNode40=1);BAD_PAIN_WAIT(bad.critical.top=1);
     BAD_PAIN_WAIT(++bad.mapPath.goal);BAD_PAIN_WAIT(++bad.mapPath.frame);
     BAD_PAIN_WAIT(bad.pair=-1);BAD_PAIN_WAIT(bad.mapPath.singleWait^=1);
     BAD_PAIN_WAIT(C1PFSetShort(bad.defaults.pathWords,0x380,1));
     BAD_PAIN_WAIT(C1PFSetShort(bad.defaults.pathWords,0x382,1));
    }
#undef BAD_PAIN_WAIT
    puts("PASS six open combat waits after pain and 108 refused transitions");
    puts("PASS 500 post-pain cover waits and 20 stale selections, claims or obstacles");
   }
   /* Physical cover + critical travel. A new node retires the route
    * while the claim and the old MAIN still have distinct owners. */
   for(int gait=2;gait<=3;gait++){
    cod1ActorRecord_t x=cover,bad;
    x.combat.coverRoot=6;
    x.scriptedController.actorSerial=x.serial=9;
    x.scriptedController.entered=1;
    x.scriptedController.currentSource=x.mapPath.source=gait;
    x.scriptedController.lastSelectionFrame=x.mapPath.frame;
    x.scriptedController.selectionSerial=13;
    x.defaults.allocation.cell025c=1;
    assert(Cod1ActorCriticalBegin(&x.critical,0)==COD1_CRITICAL_READ_LABEL);
    assert(ActorMapConsumeState(&x,600,0)&&ActorMapSelectedPath(&x));
    x.goal.changed=1;++x.goal.assignment;
    C1PFSetWord(x.defaults.pathWords,0x380,0);
    C1PFSetShort(x.defaults.pathWords,0x38a,141);
    assert(!ActorMapOrdinaryStack(&x));
    x.pathGraphReceipt=0;
    assert(ActorMapOrdinaryStack(&x)&&ActorMapChangedTravelGoal(&x)&&!ActorMapHeldTravelGoal(&x));
    assert(!ActorMapSelectedPath(&x)&&!ActorMapCombatMoving(&x)&&!ActorMapCombatRoot(&x));
    /* A repeated cover order extends the replacement serial only.
     * EXIT8 must still retire the same outgoing movement selection. */
    {
     cod1ActorRecord_t repeated=x;
     ++repeated.goal.assignment;
     repeated.mapPath.replacement=repeated.goal.assignment;
     assert(ActorMapChangedCombatTravelGoal(&repeated)&&ActorMapOrdinaryStack(&repeated));
     assert(!ActorMapSelectedPath(&repeated)&&!ActorMapCombatMoving(&repeated));
     bad=repeated;--bad.mapPath.replacement;assert(!ActorMapChangedCombatTravelGoal(&bad));
     bad=repeated;bad.goal.changed=0;assert(!ActorMapChangedCombatTravelGoal(&bad));
     bad=repeated;bad.turretMount.claimedNode40=0;assert(!ActorMapChangedCombatTravelGoal(&bad));
     ActorMapStageCritical(&repeated,repeated.mapPath.frame+1);
     assert(ActorMapHeldTravelGoal(&repeated)&&repeated.mapPath.goal==x.mapPath.goal);
     assert(!ActorMapSelectedPath(&repeated)&&ActorMapOrdinaryStack(&repeated));
    }
    for(int travel=211;travel<=215;travel+=4){
     cod1ActorRecord_t open=x;
     open.turretMount.currentStack[0]=open.critical.stack[0]=2;
     open.turretMount.claimedNode40=open.combat.coverRoot=0;
     open.scriptedController.timer28=travel;
     assert(ActorMapOrdinaryStack(&open)&&ActorMapChangedCombatTravelGoal(&open));
     assert(!ActorMapSelectedPath(&open)&&!ActorMapCombatMoving(&open)&&!ActorMapCombatRoot(&open));
     bad=open;bad.combat.coverRoot=6;assert(!ActorMapChangedCombatTravelGoal(&bad));
     bad=open;bad.turretMount.claimedNode40=1;assert(!ActorMapChangedCombatTravelGoal(&bad));
     bad=open;bad.scriptedController.timer28=210;assert(!ActorMapChangedCombatTravelGoal(&bad));
     {
      cod1ActorRecord_t pending=open;
      const cod1SentientRecord_t saved=cod1Sentients[pending.sentientIndex];
      cod1Sentients[pending.sentientIndex].rawGoal.node0040=0;
      assert(Cod1ActorCriticalEnd(&pending.critical,0)==COD1_CRITICAL_LEFT);
      assert(ActorMapConsumeState(&pending,650,0)&&!pending.turretMount.currentTop);
      pending.mapPath.replacement=pending.goal.assignment;
      C1PFSetShort(pending.defaults.pathWords,0x38a,2047);
      pending.scriptedController.lastCategory258=1;
      pending.critical.native_cell02a4=1;
      assert(Cod1ActorCriticalBegin(&pending.critical,0)==COD1_CRITICAL_READ_LABEL);
      assert(ActorMapPendingCombatPush(&pending)&&ActorMapOrdinaryStack(&pending));
      assert(!ActorMapRetainedCombatShape(&pending)&&!ActorMapHeldTravelGoal(&pending));
      assert(!ActorMapSelectedPath(&pending)&&!ActorMapCombatMoving(&pending)&&!ActorMapCombatRoot(&pending));
#define NO_COMBAT_PUSH(change) do{bad=pending;change;assert(!ActorMapPendingCombatPush(&bad));}while(0)
      NO_COMBAT_PUSH(bad.mapPath.replacement--);NO_COMBAT_PUSH(bad.goal.changed=0);
      NO_COMBAT_PUSH(bad.goal.assigned=0;bad.positionAssignment=bad.goal.assignment);
      NO_COMBAT_PUSH(bad.pathGraphReceipt=bad.goalGraphReceipt);
      NO_COMBAT_PUSH(C1PFSetShort(bad.defaults.pathWords,0x380,1));
      NO_COMBAT_PUSH(C1PFSetShort(bad.defaults.pathWords,0x38a,141));
      NO_COMBAT_PUSH(bad.turretMount.claimedNode40=1);NO_COMBAT_PUSH(bad.combat.coverRoot=6);
      NO_COMBAT_PUSH(bad.combat.receipt++);NO_COMBAT_PUSH(bad.scriptedController.timer28=210);
      NO_COMBAT_PUSH(bad.scriptedController.lastSelectionFrame++);NO_COMBAT_PUSH(bad.scriptedController.actorSerial++);
      NO_COMBAT_PUSH(bad.scriptedController.requestedCategory260=1);NO_COMBAT_PUSH(bad.scriptedController.lastCategory258=7);
      NO_COMBAT_PUSH(bad.mapPath.timeout=level.time+1);NO_COMBAT_PUSH(bad.defaults.cell0774=1);
      NO_COMBAT_PUSH(bad.mapPath.contact.serial=1);NO_COMBAT_PUSH(bad.pair=1);
      NO_COMBAT_PUSH(bad.critical.command_count=2);NO_COMBAT_PUSH(bad.critical.commands[0].operation=1);
      NO_COMBAT_PUSH(bad.critical.commands[0].state=9);NO_COMBAT_PUSH(bad.critical.stack[1]=7);
      {
       const int oldTime=level.time;
       level.time=827100;
       pending.mapPath.timeout=826750;
       /* A released separation deadline can precede both the new
        * order and the physical ENTER. The old RUN owns no route. */
       assert(ActorMapPendingCombatPush(&pending)==(travel==211&&gait==2));
       if(travel==211&&gait==2){
        cod1ActorRecord_t held=pending;
        assert(ActorMapOrdinaryStack(&held)&&!ActorMapSelectedPath(&held));
        NO_COMBAT_PUSH(bad.mapPath.timeout=level.time);
        NO_COMBAT_PUSH(bad.mapPath.timeout=-1);
        NO_COMBAT_PUSH(bad.goal.assignment++;bad.mapPath.replacement++);
        NO_COMBAT_PUSH(bad.mapPath.singleWait=1);NO_COMBAT_PUSH(bad.pair=1);
        NO_COMBAT_PUSH(bad.mapPath.contact.serial=1);NO_COMBAT_PUSH(bad.defaults.cell0774=1);
        NO_COMBAT_PUSH(C1PFSetShort(bad.defaults.pathWords,0x38a,509));
        assert(ActorMapConsumeState(&held,level.time,0)&&ActorMapChangedCombatTravelGoal(&held));
        ActorMapStageCritical(&held,held.mapPath.frame+1);
        assert(ActorMapHeldTravelGoal(&held)&&!ActorMapSelectedPath(&held)&&!ActorMapCombatMoving(&held));
       }
       level.time=oldTime;pending.mapPath.timeout=0;
      }
#undef NO_COMBAT_PUSH
      cod1Sentients[pending.sentientIndex].rawGoal.node0040=1;
      assert(!ActorMapPendingCombatPush(&pending));
      cod1Sentients[pending.sentientIndex].rawGoal.node0040=0;
      assert(ActorMapConsumeState(&pending,700,0)&&pending.turretMount.currentTop==1);
      assert(!ActorMapPendingCombatPush(&pending)&&ActorMapChangedCombatTravelGoal(&pending));
      ActorMapStageCritical(&pending,pending.mapPath.frame+1);
      assert(ActorMapHeldTravelGoal(&pending)&&ActorMapOrdinaryStack(&pending));
      assert(pending.mapPath.goal==open.mapPath.goal&&!pending.pathGraphReceipt&&!ActorMapSelectedPath(&pending));
      cod1Sentients[pending.sentientIndex]=saved;
     }
     if(travel==211){
      cod1ActorRecord_t ended=open;
      const int oldTime=level.time;
      const cod1SentientRecord_t saved=cod1Sentients[ended.sentientIndex];
      cod1Sentients[ended.sentientIndex].rawGoal.node0040=0;
      level.time=173450;
      C1PFSetShort(ended.defaults.pathWords,0x38a,2047);
      ended.defaults.cell0774=0;ended.mapPath.timeout=173250;
      assert(ActorMapOrdinaryStack(&ended)&&ActorMapChangedCombatTravelGoal(&ended));
      assert(!ActorMapSelectedPath(&ended)&&!ActorMapCombatMoving(&ended)&&!ActorMapCombatRoot(&ended));
#define NO_EXPIRED_OPEN(change) do{bad=ended;change;assert(!ActorMapChangedCombatTravelGoal(&bad));}while(0)
      NO_EXPIRED_OPEN(bad.mapPath.timeout=level.time);
      NO_EXPIRED_OPEN(bad.mapPath.timeout=level.time+1);
      NO_EXPIRED_OPEN(bad.mapPath.timeout=-1);
      NO_EXPIRED_OPEN(bad.defaults.cell0774=1);
      NO_EXPIRED_OPEN(C1PFSetShort(bad.defaults.pathWords,0x38a,195));
      NO_EXPIRED_OPEN(C1PFSetShort(bad.defaults.pathWords,0x38a,2046));
      NO_EXPIRED_OPEN(bad.mapPath.contact.serial=1);
      NO_EXPIRED_OPEN(bad.mapPath.singleWait=1);NO_EXPIRED_OPEN(bad.pair=1);NO_EXPIRED_OPEN(bad.pair=-1);
      NO_EXPIRED_OPEN(bad.turretMount.claimedNode40=1);NO_EXPIRED_OPEN(bad.combat.coverRoot=6);
      NO_EXPIRED_OPEN(bad.turretMount.currentTop=0);NO_EXPIRED_OPEN(bad.scriptedController.timer28=215);
      NO_EXPIRED_OPEN(bad.combat.receipt++);NO_EXPIRED_OPEN(bad.pathGraphReceipt=bad.goalGraphReceipt);
      NO_EXPIRED_OPEN(bad.goal.assigned=0;bad.positionAssignment=bad.goal.assignment);
#undef NO_EXPIRED_OPEN
      /* Both open travel actions can still name an old detour actor.
       * The node write must have retired the entire route first. */
      for(int action=211;action<=215;action+=4){
       cod1ActorRecord_t stale=ended;
       stale.scriptedController.timer28=action;
       stale.mapPath.replacement=stale.goal.assignment;
       C1PFSetShort(stale.defaults.pathWords,0x38a,action==215?240:445);
       assert(ActorMapChangedCombatTravelGoal(&stale)&&ActorMapOrdinaryStack(&stale));
       assert(!ActorMapSelectedPath(&stale)&&!ActorMapCombatMoving(&stale));
#define NO_RETIRED_PEER(change) do{bad=stale;change;assert(!ActorMapChangedCombatTravelGoal(&bad));}while(0)
       NO_RETIRED_PEER(--bad.mapPath.replacement);
       NO_RETIRED_PEER(bad.mapPath.timeout=level.time);NO_RETIRED_PEER(bad.defaults.cell0774=1);
       NO_RETIRED_PEER(bad.mapPath.singleWait=1);NO_RETIRED_PEER(bad.pair=1);
       NO_RETIRED_PEER(bad.mapPath.contact.serial=1);NO_RETIRED_PEER(bad.pathGraphReceipt=bad.goalGraphReceipt);
       NO_RETIRED_PEER(C1PFSetShort(bad.defaults.pathWords,0x38a,2046));
       NO_RETIRED_PEER(C1PFSetShort(bad.defaults.pathWords,0x38a,0));
       NO_RETIRED_PEER(bad.combat.coverRoot=6);NO_RETIRED_PEER(bad.scriptedController.timer28=210);
       NO_RETIRED_PEER(bad.goal.changed=0);NO_RETIRED_PEER(bad.combat.receipt++);
       NO_RETIRED_PEER(bad.turretMount.claimedNode40=1);NO_RETIRED_PEER(bad.pair=-1);
       NO_RETIRED_PEER(C1PFSetShort(bad.defaults.pathWords,0x380,1));
       if(action==215)NO_RETIRED_PEER(C1PFSetShort(bad.defaults.pathWords,0x38a,2047));
#undef NO_RETIRED_PEER
       ActorMapStageCritical(&stale,stale.mapPath.frame+1);
       assert(ActorMapHeldTravelGoal(&stale)&&ActorMapOrdinaryStack(&stale));
       ActorMapSelectCategory(&stale,1);ActorFinishCategory(&stale);
       stale.scriptedController.lastSelectionFrame=stale.mapPath.frame;
       assert(Cod1ActorCriticalEnd(&stale.critical,0)==COD1_CRITICAL_LEFT);
       assert(ActorMapHeldTravelGoal(&stale)&&ActorMapOrdinaryStack(&stale));
       assert(ActorMapConsumeState(&stale,level.time,0)&&!stale.turretMount.currentTop);
       assert(!ActorMapSelectedPath(&stale)&&!ActorMapHeldTravelGoal(&stale));
       assert(ActorMapOrdinaryStack(&stale)&&!ActorMapCombatWait(&stale,level.time));
      }
      ActorMapStageCritical(&ended,ended.mapPath.frame+1);
      assert(ActorMapHeldTravelGoal(&ended)&&ActorMapOrdinaryStack(&ended));
      ActorMapSelectCategory(&ended,1);ActorFinishCategory(&ended);
      ended.scriptedController.lastSelectionFrame=ended.mapPath.frame;
      assert(Cod1ActorCriticalEnd(&ended.critical,0)==COD1_CRITICAL_LEFT);
      assert(ActorMapHeldTravelGoal(&ended)&&ActorMapOrdinaryStack(&ended));
      assert(!ActorMapSelectedPath(&ended)&&!ended.pathGraphReceipt);
      assert(ActorMapConsumeState(&ended,level.time,0)&&!ended.turretMount.currentTop);
      assert(ActorMapOrdinaryStack(&ended)&&ActorMapGoalReplaced(&ended));
      assert(!ActorMapHeldTravelGoal(&ended)&&!ActorMapSelectedPath(&ended)&&!ActorMapCombatMoving(&ended));
      assert(!ActorMapCombatWait(&ended,level.time)&&!ended.pathGraphReceipt);
      cod1Sentients[ended.sentientIndex]=saved;
      level.time=oldTime;
     }
     {
      cod1ActorRecord_t position=open;
      position.goal.assigned=0;position.positionAssignment=position.goal.assignment;
      assert(ActorMapChangedCombatTravelGoal(&position)&&ActorMapOrdinaryStack(&position));
      assert(!ActorMapSelectedPath(&position)&&!ActorMapCombatMoving(&position));
      bad=position;bad.positionAssignment--;assert(!ActorMapChangedCombatTravelGoal(&bad));
      bad=position;bad.goal.changed=0;assert(!ActorMapChangedCombatTravelGoal(&bad));
      bad=position;bad.pathGraphReceipt=bad.goalGraphReceipt;assert(!ActorMapChangedCombatTravelGoal(&bad));
      bad=position;bad.turretMount.claimedNode40=1;assert(!ActorMapChangedCombatTravelGoal(&bad));
      bad=position;bad.combat.coverRoot=6;assert(!ActorMapChangedCombatTravelGoal(&bad));
      ActorMapStageCritical(&position,position.mapPath.frame+1);
      assert(ActorMapHeldTravelGoal(&position)&&ActorMapOrdinaryStack(&position));
      ActorMapSelectCategory(&position,1);ActorFinishCategory(&position);
      position.scriptedController.lastSelectionFrame=position.mapPath.frame;
      position.critical.native_cell02a4=1;
      assert(Cod1ActorCriticalEnd(&position.critical,0)==COD1_CRITICAL_LEFT);
      assert(ActorMapOrdinaryStack(&position)&&!ActorMapSelectedPath(&position));
      assert(Cod1ActorCriticalBegin(&position.critical,0)==COD1_CRITICAL_READ_LABEL);
      assert(ActorMapPendingTravelReplace(&position)&&ActorMapOrdinaryStack(&position));
      assert(!ActorMapHeldTravelGoal(&position)&&!ActorMapSelectedPath(&position));
      /* Walk may also own an independent STOP. Only the outgoing
       * travel selection is allowed to authorize this REPLACE. */
      bad=position;bad.positionAssignment++;assert(!ActorMapPendingTravelReplace(&bad));
      if(gait==2)assert(!ActorMapOrdinaryStack(&bad));
      bad=position;bad.critical.commands[0].state=7;assert(!ActorMapOrdinaryStack(&bad));
      bad=position;bad.critical.commands[0].operation=2;assert(!ActorMapOrdinaryStack(&bad));
      bad=position;bad.scriptedController.requestedCategory260=1;assert(!ActorMapPendingTravelReplace(&bad));
      if(gait==2)assert(!ActorMapOrdinaryStack(&bad));
      bad=position;bad.turretMount.claimedNode40=1;assert(!ActorMapPendingTravelReplace(&bad));
      if(gait==2)assert(!ActorMapOrdinaryStack(&bad));
      bad=position;bad.combat.receipt++;assert(!ActorMapOrdinaryStack(&bad));
      assert(ActorMapConsumeState(&position,level.time,0)&&ActorMapOrdinaryStack(&position));
      assert(ActorMapHeldTravelGoal(&position)&&!ActorMapSelectedPath(&position));
     }
     ActorMapStageCritical(&open,open.mapPath.frame+1);
     assert(ActorMapHeldTravelGoal(&open)&&!ActorMapSelectedPath(&open)&&ActorMapOrdinaryStack(&open));
     assert(Cod1ActorCriticalEnd(&open.critical,0)==COD1_CRITICAL_LEFT);
     assert(ActorMapOrdinaryStack(&open)&&ActorMapHeldTravelGoal(&open));
    }
#define NO_COVER_TRAVEL(action) do{bad=x;action;assert(!ActorMapChangedCombatTravelGoal(&bad));}while(0)
    NO_COVER_TRAVEL(bad.alive=0);NO_COVER_TRAVEL(bad.combat.active=0);
    NO_COVER_TRAVEL(bad.combat.receipt++);NO_COVER_TRAVEL(bad.combat.coverRoot=0);
    NO_COVER_TRAVEL(bad.turretMount.claimedNode40=0);NO_COVER_TRAVEL(bad.turretMount.mounted=1);
    NO_COVER_TRAVEL(bad.turretMount.currentStack[0]=2);NO_COVER_TRAVEL(bad.critical.stack[0]=2);
    NO_COVER_TRAVEL(bad.turretMount.currentStack[1]=7);NO_COVER_TRAVEL(bad.critical.stack[1]=7);
    NO_COVER_TRAVEL(bad.turretMount.currentTop=0);NO_COVER_TRAVEL(bad.critical.top=0);
    NO_COVER_TRAVEL(bad.critical.command_count=1);NO_COVER_TRAVEL(bad.critical.top=2);
    NO_COVER_TRAVEL(++bad.scriptedController.actorSerial);NO_COVER_TRAVEL(bad.scriptedController.invalid=1);
    NO_COVER_TRAVEL(bad.scriptedController.timer28=101);NO_COVER_TRAVEL(++bad.scriptedController.lastSelectionFrame);
    NO_COVER_TRAVEL(bad.scriptedController.currentSource=bad.mapPath.source=1);
    NO_COVER_TRAVEL(bad.mapPath.source=1);NO_COVER_TRAVEL(bad.mapPath.kind=1);
    NO_COVER_TRAVEL(bad.defaults.allocation.cell0120=2);NO_COVER_TRAVEL(bad.defaults.allocation.cell025c=7);
    NO_COVER_TRAVEL(bad.goal.assigned=0);NO_COVER_TRAVEL(bad.positionAssignment=bad.goal.assignment);
    NO_COVER_TRAVEL(++bad.goal.assignment);NO_COVER_TRAVEL(--bad.goal.assignment);
    NO_COVER_TRAVEL(bad.goal.changed=0);NO_COVER_TRAVEL(bad.pathPlanning=1);
    NO_COVER_TRAVEL(bad.pathGraphReceipt=bad.goalGraphReceipt);
    NO_COVER_TRAVEL(C1PFSetShort(bad.defaults.pathWords,0x380,1));
    NO_COVER_TRAVEL(C1PFSetShort(bad.defaults.pathWords,0x382,1));
    NO_COVER_TRAVEL(bad.mapPath.contact.serial=1);NO_COVER_TRAVEL(bad.mapPath.timeout=50);
    NO_COVER_TRAVEL(bad.mapPath.singleWait=1);NO_COVER_TRAVEL(bad.pair=1);NO_COVER_TRAVEL(bad.pair=-1);
    {
     cod1ActorRecord_t ended=x;
     const int oldTime=level.time;
     level.time=111850;
     C1PFSetShort(ended.defaults.pathWords,0x38a,2047);
     ended.defaults.cell0774=0;ended.mapPath.timeout=110050;
     assert(ActorMapOrdinaryStack(&ended)&&ActorMapChangedTravelGoal(&ended));
     assert(!ActorMapSelectedPath(&ended)&&!ActorMapCombatMoving(&ended));
#define NO_EXPIRED_COVER(change) do{bad=ended;change;assert(!ActorMapChangedCombatTravelGoal(&bad));}while(0)
     NO_EXPIRED_COVER(bad.mapPath.timeout=level.time);
     NO_EXPIRED_COVER(bad.mapPath.timeout=level.time+1);
     NO_EXPIRED_COVER(bad.mapPath.timeout=-1);
     NO_EXPIRED_COVER(bad.defaults.cell0774=level.time);
     NO_EXPIRED_COVER(C1PFSetShort(bad.defaults.pathWords,0x38a,83));
     NO_EXPIRED_COVER(C1PFSetShort(bad.defaults.pathWords,0x38a,2046));
     NO_EXPIRED_COVER(bad.mapPath.contact.serial=1);
     NO_EXPIRED_COVER(bad.mapPath.singleWait=1);
     NO_EXPIRED_COVER(bad.pair=1);NO_EXPIRED_COVER(bad.pair=-1);
     NO_EXPIRED_COVER(bad.turretMount.claimedNode40=0);
     NO_EXPIRED_COVER(bad.combat.receipt++);
     NO_EXPIRED_COVER(bad.pathGraphReceipt=bad.goalGraphReceipt);
     NO_EXPIRED_COVER(bad.turretMount.currentStack[0]=bad.critical.stack[0]=2;
        bad.turretMount.claimedNode40=bad.combat.coverRoot=0;bad.scriptedController.timer28=215);
#undef NO_EXPIRED_COVER
     ActorMapStageCritical(&ended,ended.mapPath.frame+1);
     assert(ActorMapHeldTravelGoal(&ended)&&ActorMapOrdinaryStack(&ended));
     ActorMapSelectCategory(&ended,1);ActorFinishCategory(&ended);
     ended.scriptedController.lastSelectionFrame=ended.mapPath.frame;
     assert(Cod1ActorCriticalEnd(&ended.critical,0)==COD1_CRITICAL_LEFT);
     assert(ActorMapHeldTravelGoal(&ended)&&ActorMapOrdinaryStack(&ended));
     assert(!ActorMapSelectedPath(&ended)&&!ended.pathGraphReceipt);
     /* The expired wait is inert even while the old MAIN is released.
      * The resumed cover base must not inherit the previous route. */
     assert(ActorMapConsumeState(&ended,level.time,0)&&!ended.turretMount.currentTop);
     assert(ActorMapOrdinaryStack(&ended)&&ActorCoverBinding(&ended)&&ActorMapGoalReplaced(&ended));
     assert(!ActorMapHeldTravelGoal(&ended)&&!ActorMapSelectedPath(&ended)&&!ActorMapCombatMoving(&ended));
     assert(!ActorMapCombatWait(&ended,level.time)&&!ended.pathGraphReceipt);
     level.time=oldTime;
    }
    for(int frame=0;frame<2;frame++){
     ActorMapStageCritical(&x,x.mapPath.frame+1);
     assert(ActorMapHeldTravelGoal(&x)&&ActorMapOrdinaryStack(&x));
     ActorMapSelectCategory(&x,1);ActorFinishCategory(&x);
     x.scriptedController.lastSelectionFrame=x.mapPath.frame;
     assert(x.defaults.allocation.cell025c==7&&x.mapPath.goal+1==x.goal.assignment);
     assert(ActorMapHeldTravelGoal(&x)&&!ActorMapSelectedPath(&x)&&!ActorMapCombatRoot(&x));
     assert(!x.pathGraphReceipt&&!C1PFWord(x.defaults.pathWords,0x380)&&C1PFShort(x.defaults.pathWords,0x38a)==141);
    }
    NO_COVER_TRAVEL(bad.mapPath.frame+=2);
    assert(Cod1ActorCriticalEnd(&x.critical,0)==COD1_CRITICAL_LEFT);
    assert(ActorMapOrdinaryStack(&x)&&ActorMapHeldTravelGoal(&x)&&!ActorMapSelectedPath(&x));
    NO_COVER_TRAVEL(bad.critical.command_count=2);NO_COVER_TRAVEL(bad.critical.command_count=0);
    for(int op=0;op<4;op++)for(int state=0;state<12;state++){
     bad=x;bad.critical.commands[0].operation=op;bad.critical.commands[0].state=state;
     assert(ActorMapHeldTravelGoal(&bad)==(op==3&&!state));
    }
#undef NO_COVER_TRAVEL
    assert(ActorMapConsumeState(&x,750,0)&&!x.turretMount.currentTop&&ActorCoverBinding(&x));
    assert(ActorMapOrdinaryStack(&x)&&!ActorMapHeldTravelGoal(&x)&&!ActorMapSelectedPath(&x));
    assert(ActorMapGoalReplaced(&x)&&x.scriptedController.timer28==100);
   }
   puts("PASS changed cover node keeps only the outgoing travel MAIN through physical POP");
   {
    cod1ActorRecord_t saved=cod1Actors[0],arrived=cover;
    arrived.scriptedController.timer28=101;arrived.defaults.allocation.cell0120=1;
    arrived.pathGraphReceipt=0;memset(arrived.defaults.pathWords,0,C1PF_BYTES);
    arrived.mapPath.kind=1;arrived.mapPath.category=3;
    for(int root=2;root<=11;root++){
     arrived.combat.coverRoot=root;arrived.mapPath.source=GscMapCoverSource(root);
     assert(ActorMapCoverFiring(&arrived)&&ActorMapSelectedPath(&arrived));
     arrived.mapPath.source++;assert(!ActorMapSelectedPath(&arrived));
    }
    arrived.mapPath.source--;arrived.mapPath.kind=0;assert(!ActorMapSelectedPath(&arrived));
    arrived.mapPath.kind=1;
    cod1Actors[0]=arrived;assert(StancePathMask(&f)<0);
    cod1Sentients[0].rawGoal.node0040=22;
    assert(StancePathMask(&f)==3&&f.receipt==11&&f.physical==21&&!f.reading);
    cod1Actors[0].pathGraphReceipt=11;assert(StancePathMask(&f)<0);
    cod1Actors[0]=saved;cod1Sentients[0].rawGoal.node0040=12;
    assert(Cod1ActorCriticalBegin(&arrived.critical,0)==COD1_CRITICAL_READ_LABEL);
    assert(ActorMapConsumeState(&arrived,600,0)&&ActorMapInterruptRow(&arrived)==8);
    /* A position order changes during the held transition. It must not
     * make this old selection usable by motion or fire. */
    {
     cod1ActorRecord_t next=arrived,broken;
     next.scriptedController.currentSource=next.mapPath.source;
     next.goal.changed=1;next.goal.assigned=0;
     next.positionAssignment=++next.goal.assignment;
     assert(ActorMapOrdinaryStack(&next));
     assert(!ActorMapCoverFiring(&next)&&!ActorMapCombatShape(&next)&&!ActorMapSelectedPath(&next));
#define REJECT_COVER_ORDER(edit) do{broken=next;edit;assert(!ActorMapRetainedCombatShape(&broken));}while(0)
     REJECT_COVER_ORDER(broken.alive=0);
     REJECT_COVER_ORDER(broken.goal.changed=0);
     REJECT_COVER_ORDER(broken.goal.assigned=1);
     REJECT_COVER_ORDER(broken.positionAssignment--);
     REJECT_COVER_ORDER(broken.mapPath.goal=0);
     REJECT_COVER_ORDER(broken.mapPath.goal=broken.goal.assignment+1);
     REJECT_COVER_ORDER(broken.mapPath.frame=0);
     REJECT_COVER_ORDER(broken.mapPath.source++);
     REJECT_COVER_ORDER(broken.scriptedController.currentSource++);
     REJECT_COVER_ORDER(broken.scriptedController.timer28=100);
     REJECT_COVER_ORDER(broken.combat.receipt++);
     REJECT_COVER_ORDER(broken.turretMount.currentTop=0);
     REJECT_COVER_ORDER(broken.turretMount.currentStack[1]=7);
     REJECT_COVER_ORDER(broken.turretMount.claimedNode40=0);
     REJECT_COVER_ORDER(broken.critical.top=0);
     REJECT_COVER_ORDER(broken.critical.stack[0]=2);
     REJECT_COVER_ORDER(broken.critical.stack[1]=7);
     REJECT_COVER_ORDER(broken.critical.command_count=1);
     REJECT_COVER_ORDER(broken.pathGraphReceipt=broken.goalGraphReceipt);
     REJECT_COVER_ORDER(C1PFSetShort((unsigned char*)broken.defaults.pathWords,0x380,1));
     /* A script node can replace the order during the same cover
      * transition. Only the owner's SELECT may bind the new node. */
     next.goal.assigned=1;next.positionAssignment=0;
     next.mapPath.replacement=next.goal.assignment;
     next.mapPath.timeout=next.mapPath.singleWait=next.pair=0;
     next.defaults.cell0774=next.mapPath.contact.serial=0;
     next.scriptedController.actorSerial=next.serial=8;
     next.scriptedController.selectionSerial=92;
     next.scriptedController.lastSelectionFrame=next.mapPath.frame;
     next.scriptedController.nativeClass268=1;
     next.scriptedController.lastCategory258=next.defaults.allocation.cell025c=next.mapPath.category;
     next.scriptedController.requestedCategory260=0;
     for(int root=2;root<=11;root++){
      next.combat.coverRoot=root;
      next.scriptedController.currentSource=next.mapPath.source=GscMapCoverSource(root);
      cod1ActorRecord_t held=next;
      assert(ActorMapRetainedCombatShape(&next)&&ActorMapOrdinaryStack(&next));
      assert(!ActorMapCoverFiring(&next)&&!ActorMapCombatRoot(&next)&&!ActorMapSelectedPath(&next));
      assert(!memcmp(&held,&next,sizeof(next)));
      /* The writer can also run between PUSH 8 and ENTER 8. The
       * outbound claim survives both stack checks without firing. */
      next.turretMount.currentTop=next.critical.top=0;
      assert(Cod1ActorCriticalBegin(&next.critical,0)==COD1_CRITICAL_READ_LABEL);
      assert(ActorMapRetainedCombatShape(&next)&&ActorMapOrdinaryStack(&next));
      assert(!ActorMapCoverFiring(&next)&&!ActorMapCombatRoot(&next)&&!ActorMapSelectedPath(&next));
      REJECT_COVER_ORDER(broken.critical.command_count=0);
      REJECT_COVER_ORDER(broken.critical.command_count=2);
      REJECT_COVER_ORDER(broken.critical.commands[0].operation=1);
      REJECT_COVER_ORDER(broken.critical.commands[0].state=7);
      REJECT_COVER_ORDER(broken.critical.stack[1]=7);
      REJECT_COVER_ORDER(broken.critical.stack[0]=2);
      REJECT_COVER_ORDER(broken.turretMount.currentTop=1);
      REJECT_COVER_ORDER(broken.goal.assigned=0;broken.positionAssignment=broken.goal.assignment);
      REJECT_COVER_ORDER(--broken.mapPath.replacement);
      REJECT_COVER_ORDER(broken.scriptedController.selectionSerial=0);
      REJECT_COVER_ORDER(broken.turretMount.claimedNode40=0);
      REJECT_COVER_ORDER(++broken.pathGraphReceipt);
      {
       /* A much older separation timer survived the approach. Its
        * peer and retry are both gone when the node changes. */
       const int oldTime=level.time;
       const cod1ActorRecord_t pending=next;
       level.time=650;next.mapPath.timeout=50;
       C1PFSetShort((unsigned char*)next.defaults.pathWords,0x38a,2047);
       assert(ActorMapRetainedCombatShape(&next)&&ActorMapOrdinaryStack(&next));
       assert(!ActorMapCoverFiring(&next)&&!ActorMapSelectedPath(&next));
       REJECT_COVER_ORDER(broken.mapPath.timeout=-1);
       REJECT_COVER_ORDER(broken.mapPath.timeout=level.time);
       REJECT_COVER_ORDER(broken.mapPath.timeout=level.time+1);
       REJECT_COVER_ORDER(C1PFSetShort((unsigned char*)broken.defaults.pathWords,0x38a,142));
       REJECT_COVER_ORDER(++broken.defaults.cell0774);
       REJECT_COVER_ORDER(++broken.mapPath.contact.serial);
       REJECT_COVER_ORDER(++broken.mapPath.singleWait);
       REJECT_COVER_ORDER(++broken.pair);
       REJECT_COVER_ORDER(--broken.mapPath.goal);
       assert(ActorMapConsumeState(&next,650,0)&&ActorMapRetainedCombatShape(&next));
       assert(!ActorMapCoverFiring(&next)&&!ActorMapSelectedPath(&next));
       ActorMapStageCritical(&next,next.mapPath.frame+1);
       assert(ActorMapCoverFiring(&next)&&ActorMapSelectedPath(&next)&&next.mapPath.timeout==50);
       level.time=oldTime;next=pending;
      }
      assert(ActorMapConsumeState(&next,650,0)&&ActorMapRetainedCombatShape(&next));
      assert(ActorMapOrdinaryStack(&next)&&!ActorMapSelectedPath(&next)&&!ActorMapCoverFiring(&next));
      ActorMapStageCritical(&next,next.mapPath.frame+1);
      assert(ActorMapCoverFiring(&next)&&ActorMapSelectedPath(&next));
      next=held;
      REJECT_COVER_ORDER(--broken.mapPath.replacement);
      REJECT_COVER_ORDER(broken.positionAssignment=broken.goal.assignment);
      REJECT_COVER_ORDER(broken.goal.assigned=2);
      REJECT_COVER_ORDER(broken.goal.changed=0);
      REJECT_COVER_ORDER(++broken.scriptedController.actorSerial);
      REJECT_COVER_ORDER(++broken.scriptedController.lastSelectionFrame);
      REJECT_COVER_ORDER(broken.scriptedController.selectionSerial=0);
      REJECT_COVER_ORDER(++broken.scriptedController.currentSource);
      REJECT_COVER_ORDER(++broken.scriptedController.nativeClass268);
      REJECT_COVER_ORDER(++broken.scriptedController.lastCategory258);
      REJECT_COVER_ORDER(++broken.scriptedController.requestedCategory260);
      REJECT_COVER_ORDER(++broken.defaults.allocation.cell025c);
      REJECT_COVER_ORDER(++broken.mapPath.contact.serial);
      REJECT_COVER_ORDER(++broken.mapPath.singleWait);
      REJECT_COVER_ORDER(++broken.pair);
      REJECT_COVER_ORDER(++broken.defaults.cell0774);
      REJECT_COVER_ORDER(broken.turretMount.claimedNode40=0);
      REJECT_COVER_ORDER(++broken.combat.receipt);
      REJECT_COVER_ORDER(++broken.critical.command_count);
      REJECT_COVER_ORDER(++broken.pathGraphReceipt);
      REJECT_COVER_ORDER(C1PFSetShort((unsigned char*)broken.defaults.pathWords,0x382,1));
      ActorMapStageCritical(&held,held.mapPath.frame+1);
      assert(held.mapPath.goal==held.goal.assignment&&ActorMapCoverFiring(&held)&&ActorMapSelectedPath(&held));
     }
     puts("PASS queued and held cover node orders, ten sources, expired waits and 420 rejected mutations");
#undef REJECT_COVER_ORDER
     next.mapPath.goal=next.goal.assignment;
     assert(ActorMapCoverFiring(&next)&&ActorMapSelectedPath(&next));
    }
    assert(Cod1ActorCriticalEnd(&arrived.critical,0)==COD1_CRITICAL_LEFT);
    assert(ActorMapConsumeState(&arrived,650,0)&&ActorMapInterruptRow(&arrived)==1);
   }
   cover.scriptedController.timer28=215;assert(!ActorMapSelectedPath(&cover));
   cover.scriptedController.timer28=100;cod1Sentients[0].rawGoal.node0040=0;
   assert(!ActorMapOrdinaryStack(&cover));
   puts("PASS pending cover, movement, stale claim and wrong base action");
  }
  assert(Cod1ActorCriticalBegin(&moving.critical,0)==COD1_CRITICAL_READ_LABEL);
  assert(ActorMapSelectedPath(&moving));
  mutated=moving;mutated.scriptedController.timer28=200;assert(!ActorMapSelectedPath(&mutated));
  mutated=moving;mutated.pathGraphReceipt++;assert(!ActorMapSelectedPath(&mutated));
  mutated=moving;mutated.mapPath.goal++;assert(!ActorMapSelectedPath(&mutated));
  mutated=moving;mutated.mapPath.source=GSC_MAP_COMBAT;assert(!ActorMapSelectedPath(&mutated));
  mutated=moving;mutated.critical.commands[0].state=9;assert(!ActorMapSelectedPath(&mutated));
  level.time=600;
  assert(ActorMapConsumeState(&moving,level.time,0)&&ActorMapSelectedPath(&moving));
  assert(moving.scriptedController.criticalEnteredMs==600&&moving.turretMount.currentTop==1);
  assert(ActorMapInterruptRow(&moving)==COD1_CRITICAL_STATE);
  assert(Cod1ActorCriticalEnd(&moving.critical,0)==COD1_CRITICAL_LEFT);
  mutated=moving;
  /* Leave queued during the last RUN blend. Replace the position
   * after the goal notification, before the next state visit. */
  {
   cod1ActorRecord_t x=moving,bad,prior;
   x.scriptedController.currentSource=x.mapPath.source;
   x.scriptedController.lastSelectionFrame=x.mapPath.frame;
   x.scriptedController.selectionSerial=9;
   x.goal.assigned=0;x.goal.changed=1;x.positionAssignment=++x.goal.assignment;
   x.pathGraphReceipt=0;
   C1PFSetWord((unsigned char*)x.defaults.pathWords,0x380,0);
   prior=x;
   assert(ActorMapOrdinaryStack(&x)&&ActorMapInterruptRow(&x)==COD1_CRITICAL_STATE);
   assert(!ActorMapSelectedPath(&x)&&!ActorMapCombatShape(&x)&&!ActorMapCombatMoving(&x));
   assert(!memcmp(&x,&prior,sizeof(x)));
#define NO_POP(change) do{bad=x;change;assert(!ActorMapTravelPop(&bad));}while(0)
   NO_POP(bad.turretMount.currentTop=0);NO_POP(bad.turretMount.currentStack[1]=7);
   NO_POP(bad.turretMount.currentStack[0]=1);NO_POP(bad.critical.stack[0]=4);
   NO_POP(bad.critical.top=1);NO_POP(bad.critical.command_count=0);
   NO_POP(bad.critical.commands[0].operation=1);NO_POP(bad.critical.commands[0].state=8);
   NO_POP(bad.turretMount.claimedNode40=1);NO_POP(bad.combat.coverRoot=2);
   NO_POP(bad.scriptedController.timer28=211);NO_POP(bad.scriptedController.selectionSerial=0);
   NO_POP(bad.scriptedController.currentSource++);NO_POP(++bad.scriptedController.lastSelectionFrame);
   NO_POP(bad.mapPath.category=7);NO_POP(bad.mapPath.kind=1);
   NO_POP(bad.defaults.allocation.cell0120=3);NO_POP(bad.combat.active=0);
   NO_POP(bad.alive=0);NO_POP(bad.pathPlanning=1);
   NO_POP(bad.mapPath.goal=bad.goal.assignment);NO_POP(bad.goal.assigned=1);
   NO_POP(bad.goal.changed=0);NO_POP(bad.positionAssignment--);
   NO_POP(bad.combat.receipt++);NO_POP(bad.pathGraphReceipt=bad.goalGraphReceipt);
   NO_POP(C1PFSetShort((unsigned char*)bad.defaults.pathWords,0x380,1));
   NO_POP(C1PFSetShort((unsigned char*)bad.defaults.pathWords,0x382,1));
#undef NO_POP
   assert(ActorMapConsumeState(&x,level.time,0)&&!x.turretMount.currentTop);
   assert(!x.critical.command_count&&!ActorMapTravelPop(&x)&&ActorMapOrdinaryStack(&x));
   assert(ActorMapInterruptRow(&x)==2&&!ActorMapSelectedPath(&x));
   assert(x.positionAssignment==x.goal.assignment&&x.mapPath.goal<x.goal.assignment);
   puts("PASS unclaimed combat RUN POP before a replacement position, 28 stale owners");
  }
  assert(ActorMapInterruptRow(&moving)==COD1_CRITICAL_STATE&&!memcmp(&moving,&mutated,sizeof(moving)));
  mutated.critical.commands[0].state=8;assert(!ActorMapInterruptRow(&mutated));
  mutated=moving;mutated.turretMount.currentStack[1]=2;assert(!ActorMapInterruptRow(&mutated));
  level.time=1100;
  assert(ActorMapSelectedPath(&moving)&&ActorMapConsumeState(&moving,level.time,0));
  assert(ActorMapCombatMoving(&moving)&&moving.turretMount.currentTop==0&&
         C1PFShort((const unsigned char*)moving.defaults.pathWords,0x380)==4);
  assert(ActorMapInterruptRow(&moving)==2);
  puts("PASS current interrupt row during pending pop, cover and combat transitions");
 }
 src.pathGraphReceipt=0;src.defaults.allocation.cell0120=3;
 assert(!ActorMapCombatStopped(&src)&&!ActorMapSelectedPath(&src));
 puts("PASS combat stop for goal travel, mode 4 and retired path");
}
"""


def stop_guard():
    host = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
    select = (host / "g_cod1_actor_locomotion_select.inc").read_text(encoding="utf-8")
    stance = (host / "g_cod1_r243_stance.inc").read_text(encoding="utf-8")
    a = select.index("static int ActorMapStopShape(")
    b = select.index("static int ActorMapBaseDeath(", a)
    placed = (host / "g_cod1_actor_placed_init.inc").read_text(encoding="utf-8")
    first = placed.index("static int ActorMapPendingCommand(const cod1ActorRecord_t*a,")
    pending = placed[first:placed.index("\n}", first) + 2] + "\n"
    c = stance.index("static int StanceRouteCurrent(")
    d = stance.index("static int r243_stance_game_query(", c)
    a0 = select.index("static int ActorLocomotionState(")
    b0 = select.index("static int ActorLocomotionSelect(", a0)
    route = (ROOT / "src/game/gsc_host/g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    start = route.index("static int ActorMapCriticalLimit(")
    end = route.index("static int ActorMapDeathStep(", start)
    guards = GUARDS.replace("/* transition deadline */", route[start:end])
    step = (ROOT / "src/game/gsc_host/g_cod1_actor_path_step.inc").read_text(encoding="utf-8")
    override = step[step.index("static int ActorMapOverrideCurrent("):step.index("static int ActorMapLinkAndContact(")]
    travel = step[step.index("static int ActorMapTravelStop("):step.index("static int ActorMapMovementState(", step.index("static int ActorMapTravelStop("))]
    stop_owner = select[select.index("static int ActorMapCriticalStopOwner("):a]
    arrival = step[step.index("static int ActorMapPathBeyond("):step.index("/* 63490.")]
    start = select.index("static int ActorMapTraverseActive(")
    arrival += select[start:select.index("\n}", start) + 2] + "\n"
    start = step.index("static int ActorMapStepObstacles(")
    arrival += step[start:step.index("\n}", start) + 2] + "\n"
    start = step.index("static void ActorCustomGoalRange(")
    arrival += step[start:step.index("\n}", start) + 2] + "\n"
    start = step.index("static int ActorMapDeliverGoal(")
    arrival += step[start:step.index("\n}", start) + 2] + "\n"
    start = step.index("static int ActorMapGoalFrame(")
    arrival += step[start:step.index("\n}", start) + 2]
    guards = guards.replace("/* completed movement */", arrival)
    registry = (host / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    category = registry[registry.index("static void ActorSelectCategory("):registry.index("static cod1ActorCriticalState_t ActorStateQueueKernel(")]
    custom = (ROOT / "src/game/gsc_host/g_cod1_actor_custom_select.inc").read_text(encoding="utf-8")
    node = custom.index("static int ActorCustomStoppedNode(")
    stopped_node = custom[custom.index("static int ActorCustomLaterNode("):custom.index("\n}", node) + 2] + "\n"
    arrived = custom.index("static int ActorCustomArrival(")
    stopped_node += custom[arrived:custom.index("\n}", arrived) + 2] + "\n"
    wait = custom.index("static int ActorCustomPositionWait(")
    position = custom.index("static int ActorCustomPositionStop(")
    delay = (custom[custom.index("static int ActorCustomInitialPosition("):custom.index("\n}", position) + 2] + "\n" +
             custom[wait:custom.index("\n}", wait) + 2] + "\n")
    return STAGE + delay + stop_owner + travel + select[a:b] + category + select[a0:b0] + pending + stopped_node + stance[c:d] + guards.replace("/* stop override */", override)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        for name in ("bg_cod1_actor_stop14.h", "bg_cod1_actor_filter14.h"):
            (path / name).write_bytes((ROOT / "src/game" / name).read_bytes())
        program = FIXTURE.replace("/* application predicates */", stop_guard())
        (path / "stop.c").write_text(program, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"), *flags, "stop.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "stop.exe"], cwd=path, check=True)
        # 50AF0 to 50C83. Each interval was sampled with a client
        # and an Actor peer. Only the two deltas and draw count remain.
        probe = (path / "negotiation.bin").read_bytes()
        assert len(probe) == 480 * 28
        assert hashlib.sha256(probe).hexdigest() == "bb9a3c1802612c015e51c8634364a711b8d108430e92fdb4577f6083a205f9d1"
        print("PASS 480 stationary approaches, contact precedence and signed cursor")
        raw = (path / "departure.bin").read_bytes()
        assert len(raw) == 32768 * 9
        digest = hashlib.sha256(raw).hexdigest()
        assert digest == "5b500ec440787678867ff9be359a7957386aebc10ad2126011aaabb6173f4844", digest
        print("PASS 32768 GAME separation intervals including 1024 coincident pairs")


if __name__ == "__main__":
    main()
