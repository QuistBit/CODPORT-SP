"""Compare live negotiation endpoint reads with the controlled GAME vector stream."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
SRC = ROOT / "src/game"

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#define COD1_GSC_TEST_WIP 1
#include "g_cod1_node_host.h"
#include "g_cod1_dynamic_path_core.h"
#include "g_cod1_node_sort_data.h"
#include "bg_cod1_path_follow.h"
#include "gsc_map_ordinary_source.h"
#include "g_cod1_actor_critical_core.h"

typedef struct {
 unsigned count,linkCount,ownerCount;
 unsigned char *records,*authoredToPhysical;
 C1DPNode *nodes;
 C1DPLink *links;
 int *owners;
} C1DPGraphCandidate;
static unsigned char records[32*116],mapping[64];
static C1DPNode nodes[32];
static C1DPLink links[2];
static GscNodeScriptRef scripts[32];
static C1NPPrepared prepared,*cod1GraphPrepared=&prepared;
static int owner;
static C1DPGraphCandidate graph={32,2,1,records,mapping,nodes,links,&owner};
static C1DPGraphCandidate *cod1GraphStaged=&graph;
static uint64_t cod1GraphReceipt=11,cod1NodeEpoch=21;
static int cod1NodeBusy,cod1GraphBusy,cod1GraphCancelled,active,privateOutput;
static int TrainingGraphCurrent(uint64_t receipt){
 return receipt==cod1GraphReceipt&&receipt&&prepared.registryEpoch==cod1NodeEpoch;
}
static int Cod1NodeAvailable(void){return active;}
static int Cod1NodeRefCurrent(const GscNodeRef*ref){
 return ref&&ref->epoch==cod1NodeEpoch&&ref->generation==1&&ref->index<32;
}
static int Cod1GraphTargetPrivate(const void*p,size_t n){return privateOutput;}
@PAIR@
typedef struct {
 unsigned pathWords[C1PF_BYTES/4];
 struct {unsigned cell024c,cell0120,cell025c;} allocation;
} cod1ActorLocalDefaults_t;
typedef struct {
 cod1ActorLocalDefaults_t defaults;
 int pathPlanning,alive;
 uint64_t serial;
 struct {int currentTop,currentStack[6],mounted,claimedNode40;}turretMount;
 cod1ActorCriticalState_t critical;
 struct {int active;uint64_t receipt;}combat;
 struct {uint64_t frame,goal;int kind,category,source;
  struct {uint64_t selection,frame;unsigned mode;int source;}motionReturn;
 }mapPath;
 struct {uint64_t serial,frame,goal,ending;int replacedCritical;cod1NegotiationPair_t edge;}mapTraverse;
 unsigned nativeMode264;
  struct {uint64_t selectionSerial,lastSelectionFrame;int currentSource,nativeClass268,timer28;
         unsigned lastCategory258,requestedCategory260;}scriptedController;
 struct {uint64_t assignment;} goal;
 uint64_t pathGraphReceipt,goalGraphReceipt;
 struct {struct {float origin[3];}entity;}nativeData;
}cod1ActorRecord_t;
typedef struct {GscEntityRef entity;struct {unsigned actorIndex;}lease;}C1ALCall;
static cod1ActorRecord_t cod1Actors[1];
static struct {struct {float currentOrigin[3];} r;}g_entities[2];
static struct {int integer;}g_debugMove;
static struct {int time;}level;
static unsigned char*path=(unsigned char*)cod1Actors->defaults.pathWords;
static int fault,reads;
static unsigned b,e,auth;
#define G_Printf(...) ((void)0)
static void EntityError(char*p,size_t n,const char*reason){snprintf(p,n,"%s",reason);}
static int ActorLookFence(C1ALCall*c){
 if(++reads==1)return fault!=1;
 switch(fault){
  case 2:return 0;
  case 3:cod1Actors->goal.assignment++;break;
  case 4:cod1Actors->goalGraphReceipt++;break;
  case 5:cod1Actors->pathGraphReceipt++;break;
  case 6:cod1Actors->pathPlanning=1;break;
  case 7:links[0].blockers=1;break;
  case 8:scripts[auth].entry++;break;
  case 9:cod1NodeEpoch++;break;
  case 10:cod1Actors->nativeData.entity.origin[1]++;break;
  case 11:g_entities[1].r.currentOrigin[0]++;break;
  case 12:C1PFSetShort(path,0x386,1);break;
  case 13:C1PFSetFloat(records+116*e,0x38,700);break;
  case 14:prepared.sessionId++;break;
  case 15:cod1GraphBusy=1;break;
 }
 return 1;
}
#include "gsc_host/g_cod1_actor_traverse_methods.inc"

static unsigned physical(int j){return (j*7u+3)%32;}
static void setup(int count,int lower){
 const float o[3]={-600.f,30.f,20.f};
 cod1ActorRecord_t*a=cod1Actors;
 active=1;cod1NodeBusy=cod1GraphCancelled=cod1GraphBusy=privateOutput=reads=fault=0;
 prepared.count=graph.count=32;prepared.scripts=scripts;cod1NodeEpoch=prepared.registryEpoch=21;
 prepared.sessionId=9;
 memset(a,0,sizeof(*a));memset(records,0,sizeof(records));memset(nodes,0,sizeof(nodes));
 memset(links,0,sizeof(links));memset(scripts,0,sizeof(scripts));
 a->goal.assignment=8;a->pathGraphReceipt=a->goalGraphReceipt=11;
 memcpy(a->nativeData.entity.origin,o,12);memcpy(g_entities[1].r.currentOrigin,o,12);
 for(int j=0;j<32;j++){
  const unsigned dest=physical(j),index=31-j;
  unsigned char*r=records+116*j;
  C1PFSetShort(mapping,2*index,j);C1PFSetShort(r,0x28,index);
  C1PFSetFloat(r,0x38,128.f+j);C1PFSetFloat(r,0x3c,224.f+j);C1PFSetFloat(r,0x40,32.f+j);
  C1PFSetFloat(path,28*j,700.f+j);C1PFSetFloat(path,28*j+4,800.f+j);C1PFSetFloat(path,28*j+8,48.f+j);
  C1PFSetWord(path,28*j+24,dest);
 }
 C1PFSetShort(path,0x380,count);C1PFSetShort(path,0x382,count);C1PFSetShort(path,0x386,lower);
 if(!count||!lower){a->pathGraphReceipt=0;active=0;return;}
 b=physical(lower);e=physical(lower-1);auth=31-b;
 C1PFSetWord(records+116*b,0x24,16);C1PFSetWord(records+116*e,0x24,17);
 C1PFSetShort(records+116*b,0x30,71);C1PFSetShort(records+116*e,0x2c,71);
 C1PFSetShort(records+116*b,0x32,12);C1PFSetFloat(records+116*b,0x44,90.f);
 scripts[auth]=(GscNodeScriptRef){13,3};
 nodes[b].first=0;nodes[b].active=nodes[b].count=1;links[0].target=(uint16_t)e;
}
static int query(float xyz[3]){
 char error[128]={0};
 C1ALCall c={0};
 GscActorLookRequest q={0};
 GscActorLookReply result,prior;
 memset(&result,0x55,sizeof(result));prior=result;
 c.entity.slot=1;q.entity=c.entity;q.method=GSC_ACTOR_NEGOTIATION_END;
 q.precision_bits=53;q.runtime_identity=8;q.catalog_identity=2;
 if(!ActorTraverseMethod(&c,&q,&result,error,sizeof(error))){
  assert(!memcmp(&result,&prior,sizeof(prior)));return 0;
 }
 assert(!*error&&reads==2&&result.kind==GSC_ACTOR_LOOK_RESULT_VECTOR);
 memcpy(xyz,result.vector_bits,12);return 1;
}
static struct {uint64_t id;} cod1GenericMapOwner={9};
static int ActorCoverBinding(const cod1ActorRecord_t*a){return a->turretMount.claimedNode40;}
static int ActorMapOrdinaryStack(const cod1ActorRecord_t*a){
 return a->critical.stack[0]==a->turretMount.currentStack[0]&&
        (!a->combat.active||a->combat.receipt==a->goalGraphReceipt)&&
        (a->critical.stack[0]!=1||ActorCoverBinding(a));
}
static float ActorFloatFromBits(unsigned u){float f;memcpy(&f,&u,4);return f;}
static cod1ActorCriticalState_t ActorStateQueueKernel(const cod1ActorRecord_t*a){return a->critical;}
static void ActorStateQueueCommit(cod1ActorRecord_t*a,const cod1ActorCriticalState_t*s){a->critical=*s;}
@ARRIVE@
/* Exercise the route's actual category gate before it rolls the frame. */
static int overlayCategory(const cod1ActorRecord_t*a){
 return !@CATEGORY_REFUSAL@;
}
static void startVisit(int base,int upper){
 cod1ActorRecord_t*a=cod1Actors;
 setup(6,5);
 a->serial=7;a->alive=1;
 a->mapPath.frame=23;a->mapPath.goal=8;a->mapPath.category=1;a->mapPath.source=2;
 a->critical.stack[0]=a->turretMount.currentStack[0]=base;
 a->critical.native_cell02a4=1;
 if(base!=4){a->combat.active=1;a->combat.receipt=11;}
 if(base==1)a->turretMount.claimedNode40=1;
 if(upper){
  a->turretMount.currentTop=a->critical.top=1;
  a->turretMount.currentStack[1]=a->critical.stack[1]=8;
 }
 C1PFSetWord(path,0x3b8,0x51);
}
static void traversal(void){
 cod1ActorRecord_t*a=cod1Actors,prior;
 C1MapTraverseArrival v,saved;
 int total=0,bad=0;
 for(int base=1;base<=4;base*=2)for(int upper=0;upper<2;upper++)
 for(int order=0;order<3;order++)for(int entry=1;entry<=32;entry++)for(int mode=1;mode<=3;mode++){
  startVisit(base,upper);
  if(order==1){
   if(upper){
    assert(Cod1ActorCriticalAppend(&a->critical,3,0));--a->critical.top;
   }else assert(Cod1ActorPlanPush(&a->critical,8)==1);
  }
  scripts[auth].entry=entry;
  prior=*a;
  assert(ActorMapPlanTraverse(a,path,5,&v)&&!memcmp(a,&prior,sizeof(prior)));
  assert(v.yaw==90&&v.edge.script.entry==entry&&ActorMapTraverseUnchanged(a,path,&v));
  ActorMapCommitTraverse(a,&v);
  assert(ActorMapTraverseOwned(a)&&ActorMapTraverseStack(a)&&!ActorMapTraverseActive(a));
  assert(a->critical.commands[0].operation==(upper?1:2)&&a->critical.commands[0].state==11);
  if(order==2){
   ++a->goal.assignment;C1PFSetWord(path,0x380,0);a->pathGraphReceipt=0;
   assert(ActorMapTraverseStack(a));
  }
  a->turretMount.currentTop=1;a->turretMount.currentStack[1]=11;a->critical.command_count=0;
  a->turretMount.claimedNode40=0;a->defaults.allocation.cell024c=2;
  assert(ActorMapTraverseActive(a)&&ActorMapTraverseStack(a)&&!ActorMapTraverseSource(a));
  a->mapPath.frame++;a->mapPath.source=63+entry;a->mapPath.goal=a->goal.assignment;
  a->mapPath.category=ActorMapTraverseCategory(2);a->mapPath.kind=1;
  a->defaults.allocation.cell024c=mode;
  assert(a->mapPath.category==6&&ActorMapTraverseSource(a));
  a->mapPath.frame++;a->mapPath.category=ActorMapTraverseCategory(mode);
  assert(a->mapPath.category==(mode==1?4:mode==2?6:5)&&ActorMapTraverseSource(a));
   a->scriptedController.selectionSerial=18;
   a->scriptedController.lastSelectionFrame=a->mapPath.frame;
   a->scriptedController.currentSource=a->mapPath.source;
   a->scriptedController.nativeClass268=1;
   a->scriptedController.lastCategory258=a->defaults.allocation.cell025c=a->mapPath.category;
   assert(ActorMapTraverseMotionCategory(a)==a->mapPath.category);
   a->nativeMode264=4; /* The current interval is already selected. */
   assert(ActorMapTraverseMotionCategory(a)==a->mapPath.category);
   a->scriptedController.lastCategory258=a->defaults.allocation.cell025c=4;
   assert(ActorMapTraverseMotionCategory(a)==4);
   a->nativeMode264=6;
   assert(ActorMapTraverseMotionCategory(a)==4);
   a->scriptedController.lastCategory258=a->defaults.allocation.cell025c=6;
   assert(ActorMapTraverseMotionCategory(a)==6);
   prior=*a;
#define BAD_MOTION(x) do{x;assert(!ActorMapTraverseMotionCategory(a));*a=prior;}while(0)
   BAD_MOTION(a->nativeMode264=8);BAD_MOTION(a->nativeMode264=3);
   BAD_MOTION(a->mapTraverse.serial++);BAD_MOTION(a->scriptedController.lastSelectionFrame--);
   BAD_MOTION(a->scriptedController.selectionSerial=0);BAD_MOTION(a->scriptedController.currentSource++);
   BAD_MOTION(a->scriptedController.lastCategory258=4);BAD_MOTION(a->scriptedController.nativeClass268=0);
   BAD_MOTION(a->scriptedController.requestedCategory260=6);
   BAD_MOTION(a->defaults.allocation.cell025c=a->scriptedController.lastCategory258=7);
   if(mode!=3)BAD_MOTION(a->defaults.allocation.cell025c=a->scriptedController.lastCategory258=5);
#undef BAD_MOTION
   for(unsigned anim=4;anim<=6;anim+=2){
    cod1ActorRecord_t b=*a,saved;
    memset(&b.mapTraverse,0,sizeof(b.mapTraverse));
    b.turretMount.currentTop=b.critical.top=0;b.combat.active=1;
    b.mapPath.motionReturn.selection=b.scriptedController.selectionSerial++;
    b.mapPath.motionReturn.source=GSC_MAP_TRAVERSE_FIRST;
    b.mapPath.motionReturn.mode=b.scriptedController.lastCategory258=b.defaults.allocation.cell025c=anim;
    b.mapPath.motionReturn.frame=b.scriptedController.lastSelectionFrame=++b.mapPath.frame;
    b.mapPath.source=b.scriptedController.currentSource=GSC_MAP_REACQUIRE;
    b.mapPath.category=2;b.nativeMode264=b.mapPath.kind=b.scriptedController.nativeClass268=0;
    for(int cover=GSC_MAP_COVER_FIRST;cover<=GSC_MAP_COVER_LAST;cover++){
     cod1ActorRecord_t stop=b,bad;
     stop.mapPath.source=stop.scriptedController.currentSource=1;
     stop.mapPath.motionReturn.source=cover;
     stop.mapPath.category=7;stop.turretMount.currentStack[0]=1;
     stop.scriptedController.timer28=100;stop.mapPath.goal=stop.goal.assignment=12;
     assert(ActorMapStopReturnCategory(&stop)==anim);
#define BAD_STOP(x) do{bad=stop;x;assert(!ActorMapStopReturnCategory(&bad));}while(0)
     BAD_STOP(bad.combat.active=0);BAD_STOP(bad.mapPath.motionReturn.source=GSC_MAP_COMBAT);
     BAD_STOP(++bad.mapPath.motionReturn.selection);BAD_STOP(--bad.mapPath.motionReturn.frame);
     BAD_STOP(bad.mapPath.motionReturn.mode=5);BAD_STOP(bad.scriptedController.currentSource=2);
     BAD_STOP(bad.scriptedController.requestedCategory260=7);BAD_STOP(++bad.scriptedController.timer28);
     BAD_STOP(bad.turretMount.currentStack[0]=2);BAD_STOP(++bad.goal.assignment);
     BAD_STOP(bad.mapPath.category=1);BAD_STOP(bad.nativeMode264=anim);
#undef BAD_STOP
     /* A stop selected on leaving cover can push 8 while the old
      * gravity mode still owns motion. Route and movement must agree. */
     stop.turretMount.currentTop=stop.critical.top=1;
     stop.critical.stack[0]=1;stop.critical.command_count=0;
     stop.turretMount.currentStack[1]=stop.critical.stack[1]=COD1_CRITICAL_STATE;
     assert(!ActorMapSearchMotionCategory(&stop)&&overlayCategory(&stop));
     ++stop.mapPath.frame;
     assert(!overlayCategory(&stop));
     ++stop.scriptedController.lastSelectionFrame;
     assert(ActorMapStopReturnCategory(&stop)==anim&&overlayCategory(&stop));
#define BAD_HELD(x) do{bad=stop;x;assert(!overlayCategory(&bad));}while(0)
     BAD_HELD(++bad.scriptedController.selectionSerial);BAD_HELD(bad.mapPath.motionReturn.frame=0);
     BAD_HELD(bad.mapPath.motionReturn.frame=bad.mapPath.frame+1);
     BAD_HELD(bad.turretMount.currentTop=0);BAD_HELD(bad.turretMount.currentStack[1]=7);
     BAD_HELD(bad.mapPath.motionReturn.source=GSC_MAP_COMBAT);BAD_HELD(++bad.goal.assignment);
     BAD_HELD(bad.turretMount.currentStack[0]=2);BAD_HELD(bad.combat.active=0);
     BAD_HELD(bad.scriptedController.timer28=101);BAD_HELD(bad.scriptedController.nativeClass268=1);
     BAD_HELD(bad.scriptedController.requestedCategory260=7);BAD_HELD(bad.nativeMode264=anim);
     BAD_HELD(bad.mapPath.motionReturn.mode=5);BAD_HELD(bad.mapPath.category=1);
#undef BAD_HELD
     /* A replacement claim can start RUN or WALK before the outgoing
      * cover category reaches movement. PUSH 8 retains that same selection. */
     for(int source=2;source<=3;++source){
      cod1ActorRecord_t run=stop;
      run.mapPath.source=run.scriptedController.currentSource=source;
      run.mapPath.category=1;run.defaults.allocation.cell0120=4;
      run.turretMount.claimedNode40=1;run.pathGraphReceipt=run.goalGraphReceipt=run.combat.receipt=11;
      C1PFSetWord((unsigned char*)run.defaults.pathWords,0x380,4*65537u);
      run.mapPath.motionReturn.frame=run.mapPath.frame;
      for(int tick=0;tick<5;++tick){
       const cod1ActorRecord_t before=run;
       assert(ActorMapCombatMoving(&run)&&ActorMapTravelReturnCategory(&run)==anim);
       assert(overlayCategory(&run)&&!memcmp(&before,&run,sizeof(run)));
#define BAD_RUN(x) do{bad=run;x;assert(!overlayCategory(&bad));}while(0)
       BAD_RUN(++bad.mapPath.motionReturn.selection);BAD_RUN(bad.mapPath.motionReturn.frame=0);
       BAD_RUN(bad.mapPath.motionReturn.frame=bad.mapPath.frame+1);BAD_RUN(bad.mapPath.motionReturn.mode=5);
       BAD_RUN(bad.mapPath.motionReturn.source=GSC_MAP_COMBAT);BAD_RUN(++bad.scriptedController.lastSelectionFrame);
       BAD_RUN(++bad.scriptedController.currentSource);BAD_RUN(bad.scriptedController.timer28=101);
       BAD_RUN(bad.scriptedController.nativeClass268=1);BAD_RUN(bad.scriptedController.lastCategory258=1);
       BAD_RUN(bad.scriptedController.requestedCategory260=1);BAD_RUN(bad.nativeMode264=anim);
       BAD_RUN(bad.turretMount.claimedNode40=0);BAD_RUN(bad.turretMount.currentStack[0]=4);
       BAD_RUN(++bad.goal.assignment);BAD_RUN(++bad.pathGraphReceipt);BAD_RUN(bad.combat.active=0);
       BAD_RUN(bad.mapPath.kind=1);BAD_RUN(bad.defaults.allocation.cell0120=2);
       BAD_RUN(C1PFSetWord((unsigned char*)bad.defaults.pathWords,0x380,0));
       if(tick){BAD_RUN(bad.turretMount.currentTop=0);BAD_RUN(bad.turretMount.currentStack[1]=7);}
#undef BAD_RUN
       ++run.mapPath.frame;assert(!overlayCategory(&run));++run.scriptedController.lastSelectionFrame;
      }
     }
    }
    for(int travel=2;travel<=3;travel++){
     cod1ActorRecord_t ordinary=b,bad;
     ordinary.combat.active=0;ordinary.mapPath.category=1;
     ordinary.mapPath.source=ordinary.scriptedController.currentSource=travel;
     ordinary.critical.stack[0]=ordinary.turretMount.currentStack[0]=4;
     ordinary.scriptedController.timer28=500;
     ordinary.mapPath.goal=ordinary.goal.assignment=12;
     assert(ActorMapTravelReturnCategory(&ordinary)==anim&&!ActorMapSearchMotionCategory(&ordinary));
#define BAD_ORDINARY(x) do{bad=ordinary;x;assert(!ActorMapTravelReturnCategory(&bad));}while(0)
     BAD_ORDINARY(bad.combat.active=1);
     BAD_ORDINARY(bad.critical.stack[0]--);
     BAD_ORDINARY(bad.turretMount.currentStack[0]--);
     BAD_ORDINARY(bad.scriptedController.timer28++);
     BAD_ORDINARY(bad.mapPath.goal++);
     BAD_ORDINARY(bad.mapPath.goal=bad.goal.assignment=0);
     BAD_ORDINARY(bad.mapPath.motionReturn.mode=0);
     BAD_ORDINARY(bad.scriptedController.selectionSerial++);
     BAD_ORDINARY(bad.mapPath.motionReturn.frame--);
     BAD_ORDINARY(bad.nativeMode264=anim);
     BAD_ORDINARY(bad.mapPath.source=bad.scriptedController.currentSource=1);
#undef BAD_ORDINARY
    }
    assert(ActorMapSearchMotionCategory(&b)==anim&&overlayCategory(&b));saved=b;
    for(int travel=1;travel<=3;travel++)for(int from=1;from<=2;from++){
     cod1ActorRecord_t move=b,bad;
     move.mapPath.source=move.scriptedController.currentSource=travel;
     move.mapPath.category=1;move.turretMount.currentStack[0]=from;
     assert(ActorMapTravelReturnCategory(&move)==anim&&!ActorMapSearchMotionCategory(&move));
#define BAD_RETURN(x) do{bad=move;x;assert(!ActorMapTravelReturnCategory(&bad));}while(0)
     BAD_RETURN(++bad.mapPath.motionReturn.selection);
     BAD_RETURN(--bad.mapPath.motionReturn.frame);
     BAD_RETURN(bad.mapPath.motionReturn.mode=0);
     BAD_RETURN(bad.scriptedController.lastCategory258=1);
     BAD_RETURN(bad.mapPath.category=7);BAD_RETURN(bad.mapPath.kind=1);
     BAD_RETURN(bad.mapPath.source=bad.scriptedController.currentSource=4);
     BAD_RETURN(bad.nativeMode264=anim);BAD_RETURN(bad.mapTraverse.serial=1);
     BAD_RETURN(bad.turretMount.currentStack[0]=4);BAD_RETURN(bad.combat.active=0);
     ++move.mapPath.frame;++move.scriptedController.lastSelectionFrame;
     assert(!ActorMapTravelReturnCategory(&move));
     move.turretMount.currentTop=move.critical.top=1;
     move.turretMount.currentStack[1]=move.critical.stack[1]=COD1_CRITICAL_STATE;
     assert(ActorMapTravelReturnCategory(&move)==anim);
     BAD_RETURN(bad.turretMount.currentStack[1]=7);
#undef BAD_RETURN
    }
#define BAD_SEARCH(x) do{x;assert(!ActorMapSearchMotionCategory(&b));b=saved;}while(0)
    BAD_SEARCH(b.mapPath.motionReturn.selection--);BAD_SEARCH(b.mapPath.motionReturn.frame--);
    BAD_SEARCH(b.mapPath.motionReturn.mode=0);BAD_SEARCH(b.mapTraverse.serial=1);
    BAD_SEARCH(b.scriptedController.lastCategory258=2);BAD_SEARCH(b.scriptedController.nativeClass268=1);
    BAD_SEARCH(b.scriptedController.lastSelectionFrame--);BAD_SEARCH(b.scriptedController.currentSource++);
    BAD_SEARCH(b.scriptedController.requestedCategory260=2);BAD_SEARCH(b.combat.active=0);
    BAD_SEARCH(b.mapPath.kind=1);BAD_SEARCH(b.mapPath.source++);BAD_SEARCH(b.nativeMode264=4);
    BAD_SEARCH(b.mapPath.motionReturn.mode=b.scriptedController.lastCategory258=b.defaults.allocation.cell025c=5);
    ++b.mapPath.frame;++b.scriptedController.lastSelectionFrame;
    assert(!ActorMapSearchMotionCategory(&b));
    b.turretMount.currentTop=b.critical.top=1;
    b.turretMount.currentStack[1]=b.critical.stack[1]=COD1_CRITICAL_STATE;
    assert(ActorMapSearchMotionCategory(&b)==anim);saved=b;
    BAD_SEARCH(b.mapPath.motionReturn.frame=0);BAD_SEARCH(b.mapPath.motionReturn.frame=b.mapPath.frame+1);
    BAD_SEARCH(b.turretMount.currentStack[1]=7);BAD_SEARCH(b.turretMount.currentTop=0);
    BAD_SEARCH(b.scriptedController.selectionSerial++);
    b.scriptedController.lastCategory258=b.defaults.allocation.cell025c=2;
    assert(ActorMapSearchMotionCategory(&b)==2);
#undef BAD_SEARCH
   }
  prior=*a;
#define BAD(x) do{x;assert(!ActorMapTraverseSource(a));*a=prior;bad++;}while(0)
  BAD(a->mapTraverse.serial++);BAD(a->mapTraverse.goal=a->goal.assignment+1);
  BAD(a->mapTraverse.edge.receipt++);BAD(a->mapTraverse.edge.sessionId++);
  BAD(a->mapTraverse.edge.script.entry++);BAD(a->mapTraverse.edge.script.cache=0);
  BAD(a->mapPath.kind=0);BAD(a->mapPath.category=1);BAD(a->mapPath.frame=23);
  BAD(a->critical.command_count=1);BAD(a->critical.stack[1]=8);BAD(a->mapTraverse.ending=9);
  if(!upper){BAD(a->turretMount.claimedNode40=1);}
  else if(base==1){a->turretMount.claimedNode40=1;assert(ActorMapTraverseSource(a));*a=prior;}
  BAD(a->pathGraphReceipt++);BAD(a->defaults.allocation.cell024c=0);
  BAD(a->turretMount.currentTop=0);BAD(a->alive=0);BAD(a->pathPlanning=1);
  if(order!=2){BAD(C1PFSetShort(path,0x386,0));BAD(C1PFSetWord(path,28*4+24,0));}
#undef BAD
  ++total;
 }
 for(int j=0;j<12;j++){
  startVisit(4,0);assert(ActorMapPlanTraverse(a,path,5,&v));
  switch(j){
   case 0:a->alive=0;break;case 1:a->serial++;break;case 2:a->goal.assignment++;break;
   case 3:a->mapPath.frame++;break;case 4:a->critical.stack[0]=2;break;
   case 5:a->pathGraphReceipt++;break;case 6:links[0].blockers=1;break;
   case 7:scripts[auth].cache++;break;case 8:C1PFSetShort(path,0x386,1);break;
   case 9:C1PFSetShort(path,0x380,0);break;case 10:prepared.sessionId++;break;
   case 11:C1PFSetWord(path,28*5+24,0);break;
  }
  prior=*a;saved=v;
  assert(!ActorMapTraverseUnchanged(a,path,&v)&&!memcmp(&prior,a,sizeof(prior))&&!memcmp(&saved,&v,sizeof(v)));
  ++bad;
 }
 assert(total==1728);
 printf("PASS %d queued and live transitions, %d rejected changes\n",total,bad);
}
int main(void){
 traversal();
 float xyz[3];int bad=0;
 FILE*f=fopen("vectors.bin","wb");assert(f);
 for(int n=0;n<=32;n++)for(int k=0;k<(n?n:32);k++){
  setup(n,k);
  cod1ActorRecord_t saved=*cod1Actors;
  assert(query(xyz)&&!memcmp(&saved,cod1Actors,sizeof(saved)));
  assert(fwrite(xyz,12,1,f)==1);
 }
 assert(!fclose(f));
 for(int i=1;i<=38;i++){
  setup(6,5);fault=i;
  switch(i){
   case 16:cod1Actors->pathPlanning=1;break;
   case 17:cod1Actors->goal.assignment=0;break;
   case 18:cod1Actors->pathGraphReceipt++;break;
   case 19:cod1Actors->goalGraphReceipt++;break;
   case 20:C1PFSetShort(path,0x380,33);break;
   case 21:C1PFSetShort(path,0x386,6);break;
   case 22:C1PFSetShort(path,0x386,-1);break;
   case 23:C1PFSetWord(path,5*28+24,0xffffffff);break;
   case 24:C1PFSetWord(path,4*28+24,32);break;
   case 25:C1PFSetWord(path,4*28+24,b);break;
   case 26:C1PFSetShort(mapping,2*auth,e);break;
   case 27:C1PFSetWord(records+116*b,0x24,17);break;
   case 28:C1PFSetWord(records+116*e,0x24,16);break;
   case 29:C1PFSetShort(records+116*e,0x2c,72);break;
   case 30:links[0].target=(uint16_t)b;break;
   case 31:links[1]=links[0];nodes[b].active=nodes[b].count=2;break;
   case 32:nodes[b].active=0;break;
   case 33:scripts[auth].cache=0;break;
   case 34:privateOutput=1;break;
   case 35:cod1NodeBusy=1;break;
   case 36:cod1GraphCancelled=1;break;
   case 37:C1PFSetFloat(records+116*e,0x40,NAN);break;
   case 38:C1PFSetFloat(path,0x398,NAN);break;
  }
  assert(!query(xyz));bad++;
 }
 printf("PASS %d refused route, owner, script, node and active edge changes\n",bad);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    pair = (SRC / "g_cod1_node_negotiation_pair.inc").read_text(encoding="utf-8")
    code = CHECK.replace("@PAIR@", pair[:pair.index("int G_Cod1NodeGraphNegotiationPair(")])
    def part(key, begin, end):
        folder = GAME if key != "path_step" else SRC
        text = (folder / f"gsc_host/g_cod1_actor_{key}.inc").read_text(encoding="utf-8")
        i = text.index(begin)
        return text[i:text.index(end, i)]
    checks = [
        part("registry", "static int ActorQuantizeAngle(", "int G_Cod1ActorInitializeNativeData("),
        part("locomotion_select", "static int ActorMapTraverseOwned(", '#include "g_cod1_actor_custom_select.inc"'),
        part("locomotion_select", "static int ActorMapCoverTravel(", "/* 572C0 changes"),
        part("locomotion_select", "static int ActorMapCombatGaitSelection(", "static int ActorMapSearchStop("),
        part("path_step", "/* 52BE2, 61500.", '#include "g_cod1_actor_custom_motion.inc"'),
    ]
    code = code.replace("@ARRIVE@", "\n".join(checks))
    route = (SRC / "gsc_host/g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    start = route.index("(a->defaults.allocation.cell025c!=", route.index("  stage=18;"))
    code = code.replace("@CATEGORY_REFUSAL@", route[start:route.index("||", start)])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "endpoint.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(GAME / "cod1_gsc"),
                        "/I" + str(SRC), "/I" + str(SRC / "cod1_gsc"),
                        "/I" + str(ROOT / "src/qcommon"),
                        "endpoint.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "endpoint.exe"], check=True, cwd=path)
        data = (path / "vectors.bin").read_bytes()
        assert len(data) == 560 * 12
        assert hashlib.sha256(data).hexdigest() == "960141b144668fd4e9e3e27d67812238c5e348e914312aa2cd3e9221a68a3577"
        print("PASS 560 GAME endpoint vectors, reversed paths and retained empty cursors")


if __name__ == "__main__":
    main()
