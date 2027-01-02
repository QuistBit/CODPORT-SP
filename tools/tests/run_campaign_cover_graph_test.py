"""Verify the published graph, expiry and team ownership of rejected cover."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <limits.h>
#include "bg_cod1_actor_cover14.h"
typedef struct {struct {int connected;}pers;} gclient_t;
static struct {int time,spawning,restarted,framenum;gclient_t *clients;} level;
#include "g_cod1_node_visibility.h"
#include "bg_cod1_path_navigation.h"
typedef struct {unsigned count;unsigned char*records;C1NTree*tree;C1NVisibility*visibility;} C1DPGraphCandidate;
static C1DPGraphCandidate*cod1GraphStaged;
static uint64_t cod1GraphReceipt=42,cod1NodeEpoch=3;
static int calls,stale;
static int Cod1PlacedGraphCurrent(void){return ++calls!=stale;}
#include "g_cod1_actor_cover_graph.inc"
#define GSC_MAP_COMBAT 5
#define GSC_MAP_CUSTOM 19
#define FRESH_LINK_ATTACHED 2
#define GSC_MAP_REACQUIRE 6
typedef struct {uint64_t graph;unsigned slot;unsigned char valid,fallback;float origin[3];} C1SentientPosition;
typedef struct {uint64_t receipt;unsigned slot[2];unsigned char refresh[2],replace[2],fallback[2];int visible;} C1EnemyNodeResult;
typedef struct {unsigned revision;} cod1NavigationResource_t;
static cod1NavigationResource_t cod1GraphResource={9};
static int cod1NodeBusy,cod1GraphBusy,cod1GraphCancelled,retired,traces;
static uint64_t cod1GraphTopologyRevision=17;
static C1PNGraph view;
static int Cod1GraphResourceCurrent(const cod1NavigationResource_t*r){
 return cod1GraphBusy&&r->revision==cod1GraphResource.revision;
}
static const C1PNGraph*Cod1RouteGraphView(void){return cod1GraphBusy?&view:NULL;}
static void Cod1GraphRelease(void){cod1GraphCancelled=0;++retired;}
#include "g_cod1_cover_neighbor.inc"
static int sight(void*ctx,const float*a,const float*mins,const float*maxs,const float*b,
 unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 assert(cod1GraphBusy&&pass==2047&&pass2==2047&&mask==0x820011);
 ++traces;
 switch(*(int*)ctx){
 case 1:return 0;
 case 2:cod1GraphCancelled=1;break;
 case 3:++cod1GraphTopologyRevision;break;
 case 4:++cod1GraphResource.revision;break;
 case 5:++cod1GraphReceipt;break;
 }
 *blocked=*(int*)ctx==6;
 return 1;
}
enum {COD1_ACTOR_LEASE_ACTOR=1,COD1_ACTOR_LEASE_PLAYER=2,
      C1THREAT_INIT=2,COD1_ACTOR_CAPACITY=2,MAX_CLIENTS=1,CON_CONNECTED=2};
typedef struct {unsigned slot,generation,epoch;} Ref;
typedef struct {Ref entity;uint64_t serial;unsigned sentientIndex,actorIndex,kind;} cod1ActorLease_t;
typedef struct {
 struct {int team;float cell0020;}defaults;
 int enemyKnown;struct {unsigned node0040;}rawGoal;uint64_t claimGraph;
 Ref owner,enemy;
 uint64_t nearestGraphReceipt;
 unsigned observation54,observation58,observation59;
} cod1SentientRecord_t;
typedef struct {unsigned initTask,lastSelectionFrame,currentSource,selectionSerial,nativeClass268,resumed4,force250,entered,invalid,actorSerial,runtime,catalog;} cod1ActorScriptedController_t;
typedef struct {unsigned assigned,assignment;float position[3];unsigned node;} cod1ActorGoalSnapshot_t;
typedef struct {
 int nativeDataInitialized,pathPlanning,alive;
 uint64_t goalGraphReceipt;
 cod1ActorGoalSnapshot_t goal;
 unsigned positionAssignment,initialGoalAssignment,stationaryGoal,serial;
 Ref owner;
 struct {int busy,model;}motion;
 struct {int top,stack[2],command_count;}critical;
 struct {unsigned frame,goal,source,kind;uint64_t directInit,directTree,releasedSerial,releasedTree;struct {uint64_t frame,tree,selection,registration;unsigned heldNode;}push;}mapPath;
 struct {uint64_t operation,serial;}spawnCompletion;
 int dynamicTargetApplied,placedTargetApplied;
 struct {int active;uint64_t receipt;Ref enemy;}combat;
 struct {int record,link;}scriptedAux;
 struct {int mounted,currentStack[2],currentTop,claimedNode40;}turretMount;
 struct {int source;}mapTurret;
 cod1ActorScriptedController_t scriptedController;
} Person;
typedef Person cod1ActorRecord_t;
typedef struct {gclient_t*client;struct {float currentOrigin[3];}r;} gentity_t;
typedef struct {
 cod1SentientRecord_t sentient;
 Person actor;
 struct {struct {struct {cod1ActorLease_t lease;}owner;}clock;
  struct {unsigned generation;struct {struct {unsigned program;}bank;}binding;}request;}frame;
 struct {int key;}mount;
 unsigned firstInit,returned;
 uint64_t customSelection,traverseSelection;
 void *interrupt,*cover;
} Path;
typedef Path C1MapPathOperation;
enum {C1CTRL_SELECT=1,C1CTRL_UPDATE=2};
typedef struct {
 unsigned present,revision,mapSlot,mapRegistration,mapSelection,mapIdentity,resources,runtime,catalog;
 int created,updated,endOrdinal;
 uint64_t endFrame;
 struct {int clip,firstUpdate;}value;
 cod1ActorLease_t lease;
} C1NormalRecord;
typedef struct {
 struct {struct {unsigned epoch,program;}bank;struct {int selection;}queued;}map;
 struct {struct {unsigned locomotion_source,frame_generation;}step;}q;
 unsigned epoch,resourceRevision,treeOwnerIdentity;
 int now,kind,replacing9,busy;
 cod1ActorLease_t lease;
 C1NormalRecord recordBefore,*recordPointerBefore;
 Person*before;
} C1ControllerOperation;
typedef struct {Path *path;cod1ActorLease_t member;C1ControllerOperation*owner;} C1MapPerception;
static cod1SentientRecord_t cod1Sentients[2];
static Person cod1Actors[2];
static gentity_t g_entities[2];
static int cod1EntityReady=1,cod1Sight,actorEnemyPair,traceMutation,sampleCount;
static struct {cod1ActorLease_t lease;int active,cancelled;} cod1SpawnControllerScope;
static int ActorRefEqual(const Ref*a,const Ref*b){return a->slot==b->slot&&a->generation==b->generation;}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return l->sentientIndex<2&&ActorRefEqual(&cod1Sentients[l->sentientIndex].owner,&l->entity);
}
static int ActorVisibilityBinding(const Person*a,const cod1ActorLease_t*l){
 return a==cod1Actors&&l->sentientIndex==1;
}
static int cod1ActorGoalBusy,cod1PlacedInitBusy,cod1FaceFrameOperation,retiredGoal;
static struct {int active;}cod1PlacedControllerScope;
static C1ControllerOperation cod1ControllerOperation;
static struct {int busy;}cod1NormalUpdate,cod1GenericOperation;
static struct {int parent,pending;}cod1ControllerProviderGate;
static int ActorMapPathPlanning(Path*c){
 return !memcmp(&c->sentient,cod1Sentients,sizeof(c->sentient))&&
        !memcmp(&c->actor,cod1Actors,sizeof(c->actor));
}
static int ActorMapRawGoalCurrent(const cod1ActorLease_t*l,const float*goal){return goal[0]==5;}
static int ActorMapPositionOnGraph(const cod1ActorLease_t*l,const Person*a,uint64_t graph){
 return graph==a->goalGraphReceipt&&a->goal.assignment==1&&ActorMapRawGoalCurrent(l,a->goal.position);
}
static int ActorMapRouteGoal(const cod1ActorLease_t*l,const Person*a){
 return !cod1ActorGoalBusy&&!retiredGoal&&!cod1GraphBusy&&ActorMapPositionOnGraph(l,a,cod1GraphReceipt);
}
#define ActorLocomotionControllerCurrent(a,s) ((s)==77)
#define ActorCustomCurrent(a) (assert(0),0)
#define ActorCustomResumeOwner(a) 0
#define ActorCustomReturned(a,f) 0
#define ActorLinkedBaseCurrent(a) 0
#define ActorMapControllerStack(a) ((a)->turretMount.currentStack[0]==1)
#define FRESH_AUX_EMPTY 0
#define FRESH_LINK_UNATTACHED 0
#define ActorMapTurretSightSame(...) 0
#define ActorMapNewController(a,l,p) ((p)==3)
#define ActorMapCombatReturnSame(...) 0
#define GscMapOrdinarySource(x) ((x)==2)
#define ActorMapPreviousTurret(...) 0
#define ActorMapTraversalSight(...) 0
#define ActorMapPainCurrent(a) 0
#define ActorMapTurretStack(a) 0
@GOAL@
@PATH_CHECK@
static int ActorControllerUnrouted(const Person*a){return !a->mapPath.frame;}
static int ActorMapStoredGoal(const cod1ActorLease_t*l,const Person*a){return ActorMapRouteGoal(l,a);}
#define ActorMapInitialRecordGoal(o,a) ActorMapScriptedGoal(&(o)->lease,(a),0)
static int ActorMapScriptedGoal(const cod1ActorLease_t*l,const Person*a,int heldContact){
 return !heldContact&&ActorMapRouteGoal(l,a);
}
typedef struct {int status;uint64_t receipt;float position[3],yaw;} cod1NodeGoalSource_t;
static cod1NodeGoalSource_t G_Cod1NodeActorGoalSource(const unsigned*n){
 cod1NodeGoalSource_t s={!cod1GraphBusy&&!retiredGoal&&*n==17,cod1GraphReceipt,{5,0,0},0};
 return s;
}
@RECORD_GOAL@
static int ActorControllerScopeGraph(const C1ControllerOperation*o,uint64_t graph){
 return o==&cod1ControllerOperation&&o->busy&&o->kind==C1CTRL_UPDATE&&o->now==level.time&&
   o->before&&!memcmp(o->before,cod1Actors,sizeof(Person))&&ActorMapRecordGoal(o,cod1Actors,graph);
}
static int ActorMapPerceptionSnapshot(const C1MapPerception*p){
 return !p->path&&p->owner==&cod1ControllerOperation&&p->owner->busy&&
  p->owner->recordPointerBefore==&p->owner->recordBefore;
}
static int ActorMapPerceptionSame(const C1MapPerception*p){
 if(p->owner)return ActorMapPerceptionSnapshot(p)&&ActorControllerScopeGraph(p->owner,0);
 return !p->owner&&(!p->path||ActorMapPathSightSame(p->path));
}
static int ActorMapPerceptionCurrent(const C1MapPerception*p){return ActorMapPerceptionSame(p);}
static const cod1ActorLease_t*ActorMapSenseLease(const C1MapPerception*p){return &p->member;}
static int ActorThreatMapOwner(const cod1ActorLease_t*l){return C1THREAT_INIT;}
static int ActorRouteSight(void*ignored,const float*a,const float*mins,const float*maxs,const float*b,
 unsigned pass,unsigned pass2,unsigned mask,int*blocked){
 int mode=0;
 ++sampleCount;
 switch(traceMutation){
 case 1:++cod1Sentients[0].owner.generation;break;
 case 2:++cod1Sentients[1].owner.generation;break;
 case 3:++g_entities[1].r.currentOrigin[1];break;
 case 4:++level.framenum;break;
 case 5:++cod1Sentients[0].enemy.generation;break;
 case 6:cod1Actors[1].pathPlanning=1;break;
 case 7:cod1SpawnControllerScope.cancelled=1;break;
 case 8:++cod1Sentients[1].observation54;break;
 case 9:return 0;
 case 10:++cod1Actors->goalGraphReceipt;break;
 case 11:cod1ActorGoalBusy=1;break;
 case 12:++cod1Actors->mapPath.frame;break;
 case 13:++cod1Actors->goal.position[0];break;
 case 14:++cod1GraphTopologyRevision;break;
 case 15:retiredGoal=1;break;
 case 16:cod1ControllerOperation.busy=!cod1ControllerOperation.busy;break;
 case 17:++cod1ControllerOperation.recordBefore.mapSelection;break;
 case 18:++cod1ControllerOperation.recordBefore.updated;break;
 case 19:cod1ControllerOperation.kind=C1CTRL_SELECT;break;
 case 20:cod1ControllerOperation.recordPointerBefore=NULL;break;
 case 21:++cod1Actors->mapPath.push.selection;break;
 case 22:++cod1Actors->combat.receipt;break;
 case 23:++cod1Actors->combat.enemy.generation;break;
 }
 return sight(&mode,a,mins,maxs,b,pass,pass2,mask,blocked);
}
@ENDPOINT@
@THREAT@
static void compareCopies(void){
 C1SentientPosition a={0},b;
 cod1ActorLease_t l,m;
 memset(&l,0,sizeof(l));l.entity.generation=3;l.serial=77;l.kind=COD1_ACTOR_LEASE_ACTOR;
 /* Mismatching padding is intentional. Check that the fixture really
  * has nonidentical object representations for the same two values. */
 memset(&a,0,sizeof(a));memset(&b,0x55,sizeof(b));
 b.graph=a.graph=42;b.slot=a.slot=83;b.valid=a.valid=1;b.fallback=a.fallback=0;
 memcpy(b.origin,a.origin,sizeof(b.origin));
 assert(memcmp(&a,&b,sizeof(a))&&ActorSameEndpoint(&a,&b));
 memset(&m,0x69,sizeof(m));
 m.entity=l.entity;m.serial=l.serial;m.sentientIndex=l.sentientIndex;
 m.actorIndex=l.actorIndex;m.kind=l.kind;
 assert(memcmp(&l,&m,sizeof(l))&&ActorSameSenseOwner(&l,&m));
 #define CHANGE(field) ++b.field;assert(!ActorSameEndpoint(&a,&b));--b.field
 CHANGE(graph);CHANGE(slot);CHANGE(valid);CHANGE(fallback);
 CHANGE(origin[0]);CHANGE(origin[1]);CHANGE(origin[2]);
 #undef CHANGE
 b.origin[2]=-0.0f;assert(!ActorSameEndpoint(&a,&b));
 #define CHANGE(field) ++m.field;assert(!ActorSameSenseOwner(&l,&m));--m.field
 CHANGE(entity.slot);CHANGE(entity.generation);CHANGE(serial);CHANGE(kind);CHANGE(actorIndex);CHANGE(sentientIndex);
 #undef CHANGE
 puts("PASS endpoint and lease padding, all named field changes and signed zero");
}
static void publication(void){
 compareCopies();
 cod1ActorLease_t l={{0,3},77,0,0,COD1_ACTOR_LEASE_ACTOR},target={{1,4},78,1,1,COD1_ACTOR_LEASE_ACTOR};
 Path path;
 C1MapPerception read={&path,l};
 int visible;
 for(int record=0;record<=3;record++)for(traceMutation=0;traceMutation<(record==3?24:record?21:17);traceMutation++){
  Person before;
  if(record&&traceMutation==7)continue;
  read.path=record?NULL:&path;read.owner=record?&cod1ControllerOperation:NULL;
  memset(&path,0,sizeof(path));memset(cod1Actors,0,sizeof(cod1Actors));
  cod1ActorGoalBusy=retiredGoal=cod1ControllerOperation.busy=0;
  path.frame.clock.owner.lease=l;path.frame.request.generation=125;
  cod1Actors->goalGraphReceipt=42;cod1Actors->alive=1;
  cod1Actors->goal.assignment=1;cod1Actors->goal.position[0]=5;
  cod1Actors->turretMount.currentStack[0]=1;
  cod1Actors->mapPath.frame=cod1Actors->scriptedController.lastSelectionFrame=124;
  cod1Actors->mapPath.goal=cod1Actors->scriptedController.selectionSerial=1;
  cod1Actors->mapPath.source=cod1Actors->scriptedController.currentSource=2;
  cod1SentientRecord_t*s=cod1Sentients;
  memset(s,0,sizeof(cod1Sentients));memset(g_entities,0,sizeof(g_entities));
  s[0].owner=l.entity;s[1].owner=s[0].enemy=target.entity;
  s[0].enemyKnown=1;s[0].defaults.team=2;s[1].defaults.team=1;
  cod1Actors[0].nativeDataInitialized=cod1Actors[1].nativeDataInitialized=1;
  cod1Actors[1].pathPlanning=0;
  cod1SpawnControllerScope.lease=l;cod1SpawnControllerScope.active=traceMutation==7;cod1SpawnControllerScope.cancelled=0;
  g_entities[0].r.currentOrigin[0]=9999;g_entities[1].r.currentOrigin[0]=56;
  C1ThreatIssue issue={0};
  sampleCount=0;visible=33;path.sentient=*s;path.actor=*cod1Actors;
  if(record){
   C1ControllerOperation*o=read.owner;
   Person*a=cod1Actors;
   C1NormalRecord*p=&o->recordBefore;
   memset(o,0,sizeof(*o));o->busy=1;o->now=level.time;
   o->kind=C1CTRL_UPDATE;o->lease=l;o->map.bank.epoch=o->epoch=7;o->map.bank.program=1;
   o->recordPointerBefore=p;o->before=&before;o->q.step.frame_generation=125;
   o->resourceRevision=9;o->treeOwnerIdentity=8;
   p->present=p->revision=p->mapRegistration=p->mapSlot=p->mapSelection=p->value.clip=1;
   p->mapIdentity=8;p->resources=9;p->updated=level.time;p->lease=l;
   p->runtime=a->scriptedController.runtime=11;p->catalog=a->scriptedController.catalog=12;
   a->serial=a->scriptedController.actorSerial=77;a->owner=l.entity;
   a->scriptedController.entered=1;a->scriptedController.currentSource=4;
   memset(&a->mapPath,0,sizeof(a->mapPath));
   a->turretMount.currentTop=a->critical.top=1;
   a->turretMount.currentStack[0]=a->critical.stack[0]=4;
   a->turretMount.currentStack[1]=a->critical.stack[1]=9;
   a->goal.assigned=record==2;a->positionAssignment=record==1;a->goal.node=record==2?17:0;
   if(record==3){
    /* Grounded scripted action over cover with no remaining claim. */
    a->turretMount.currentStack[0]=a->critical.stack[0]=1;
    a->combat.active=1;a->combat.receipt=42;a->combat.enemy=s[0].enemy;
    a->mapPath.push.selection=3;a->mapPath.push.tree=p->mapIdentity;
    a->mapPath.push.frame=a->scriptedController.lastSelectionFrame;
    a->mapPath.push.registration=5;p->mapRegistration=6;
    a->scriptedController.selectionSerial=p->mapSelection=4;
   }
   before=*a;
   assert(ActorMapPerceptionCurrent(&read));
   cod1GraphBusy=1;
   assert(!ActorMapPerceptionSame(&read)&&ActorControllerScopeGraph(o,42)&&!ActorControllerScopeGraph(o,43));
   cod1GraphBusy=0;
  }else if(traceMutation!=7){
   assert(ActorMapPathSightSame(&path));
   cod1GraphBusy=1;
   assert(!ActorMapPathSightSame(&path)&&ActorMapPathSightCheck(&path,42)&&!ActorMapPathSightCheck(&path,43));
   cod1GraphBusy=0;
  }
  if(traceMutation){
   assert(!ActorMapThreatNodeSight(traceMutation==7?NULL:&read,&l,&target,&visible,&issue));
   assert(issue.reason&&issue.slot==target.entity.slot&&issue.generation==target.entity.generation);
   assert(visible==33&&!s[0].observation58&&!s[1].observation58&&!path.sentient.observation58);
  }else{
   assert(ActorMapThreatNodeSight(&read,&l,&target,&visible,&issue)&&!visible&&!issue.reason);
   assert(ActorMapPerceptionSame(&read)&&s[0].nearestGraphReceipt==42&&s[1].nearestGraphReceipt==42);
   if(record)assert(!path.sentient.observation58&&!path.sentient.nearestGraphReceipt);
   assert(!s[0].observation54&&s[0].observation59&&s[0].observation58);
   assert(s[1].observation54&&s[1].observation58&&!s[1].observation59);
   assert(ActorMapThreatNodeSight(&read,&l,&target,&visible,&issue)&&!visible&&!issue.reason);
  }
  assert(sampleCount==1&&!cod1GraphBusy);
 }
 cod1ControllerOperation.busy=0;
 puts("PASS held graph with live position goal, cache publication, path mirror, 16 interrupted traces");
 puts("PASS scripted UPDATE with position, node or first combat goal, both caches and 60 interrupted reads");
}
static void neighborhood(C1DPGraphCandidate*g,const C1AC14Node*n){
 C1PSNode nodes[6]={0};
 unsigned char bits[4]={0};
 C1NVisibility v={6,4,bits};
 C1SentientPosition p={42,1,1,0,{0}};
 C1EnemyNodeResult out;
 int mode=0;
 view.records=g->records;view.nodes=nodes;view.count=g->count;view.tree=g->tree;
 g->visibility=&v;nodes[0].active=1;
 assert(n->index==1);
#define NEAR() G_Cod1CoverNeighborhood(42,1,level.time,&p,n,sight,&mode)
 assert(!NEAR().visible);
 bits[0]=2;assert(C1NV_Get(&v,0,1,0)==1&&!NEAR().visible);
 bits[0]=1;assert(C1NV_Get(&v,0,1,0)==0&&NEAR().visible);
 out=NEAR();assert(out.receipt==42&&out.slot[0]==1&&!out.refresh[0]&&!traces);
 v.bytes--;assert(!NEAR().receipt);v.bytes++;
 g->visibility=NULL;out=NEAR();assert(out.receipt==42&&!out.visible);
 p.slot=2;nodes[1].active=1;assert(NEAR().visible);
 p.graph=41;assert(!NEAR().receipt);p.graph=42;
 p.slot=7;assert(!NEAR().receipt);
 p.slot=0;p.valid=0;p.graph=0;p.origin[0]=9999;
 out=NEAR();assert(out.receipt==42&&out.visible&&!out.slot[0]&&out.refresh[0]&&!out.replace[0]&&out.fallback[0]);
 p.graph=42;p.slot=1;out=NEAR();
 assert(out.receipt==42&&!out.visible&&out.slot[0]==1&&out.refresh[0]&&!out.replace[0]&&out.fallback[0]);
 p.origin[0]=175;out=NEAR();assert(out.receipt==42&&out.replace[0]&&out.slot[0]==1&&!out.fallback[0]&&!traces);
 p.origin[0]=56;
 g->visibility=&v;
 for(mode=1;mode<=5;mode++){
  assert(!NEAR().receipt&&!cod1GraphBusy);
  assert(traces==mode);
  cod1GraphReceipt=42;
 }
 assert(retired==1);
 out=NEAR();assert(out.receipt==42&&out.refresh[0]&&out.replace[0]&&out.fallback[0]);
 mode=0;out=NEAR();assert(out.receipt==42&&out.refresh[0]&&!out.fallback[0]);
 g->visibility=NULL;
 {
  C1SentientPosition pair[2]={{42,1,1,0,{0}},{42,2,1,0,{0}}};
  int saved=retired;
  g->visibility=&v;traces=0;
#define MEMORY() G_Cod1NodeThreatPair(0,level.time,pair,sight,&mode)
  assert(!G_Cod1NodeThreatPair(43,level.time,pair,sight,&mode).receipt&&!traces);
  bits[0]=1;out=MEMORY();assert(out.receipt==42&&!out.visible&&!traces);
  bits[0]=2;out=MEMORY();assert(out.receipt==42&&out.visible&&!traces);
  pair[1].graph=44;assert(!MEMORY().receipt);pair[1].graph=42;
  v.bytes--;assert(!MEMORY().receipt);v.bytes++;
  g->visibility=NULL;out=MEMORY();assert(out.receipt==42&&!out.visible);
  pair[1].slot=1;assert(MEMORY().visible);
  pair[0]=(C1SentientPosition){0};pair[0].origin[0]=9999;
  pair[1]=(C1SentientPosition){0};pair[1].origin[0]=56;
  out=MEMORY();
  assert(out.receipt==42&&!out.visible&&!out.slot[0]&&out.refresh[0]&&!out.replace[0]);
  assert(out.slot[1]&&out.refresh[1]&&out.replace[1]&&traces==1);
  pair[0].graph=42;pair[0].slot=out.slot[1];out=MEMORY();
  assert(out.receipt==42&&out.visible&&out.refresh[0]&&!out.replace[0]&&out.fallback[0]);
  for(mode=1;mode<=5;mode++){
   assert(!MEMORY().receipt&&!cod1GraphBusy);
   cod1GraphReceipt=42;
  }
  assert(retired==saved+1);
  mode=0;
  assert(!G_Cod1NodeInterest(42,1,level.time,pair,sight,&mode,NULL,NULL).receipt);
  publication();
  puts("PASS threat pair, direct split, two lookups on first miss, retained slot and stale graph rejection");
#undef MEMORY
 }
 puts("PASS neighborhood, split visibility, nearest cache, empty, blocked, trace and stale owners");
}
static void row(unsigned char*p,unsigned kind,float x,float z){
 float xyz[4]={x,0,z,90};
 uint32_t none=UINT32_MAX;
 memcpy(p+0x24,&kind,4);memcpy(p+0x38,xyz,16);memcpy(p+0x4c,&none,4);
}
static void reacquire(void){
 unsigned char data[18*116]={0};
 C1DPGraphCandidate g={18,data,NULL};
 C1AC14List list={0},before;
 C1AC14Score weight={0};
 C1AC14Node n;
 float goal[3]={0},origin[3]={10,0,0};
 unsigned i;
 int t=210,available=-1;
 for(i=0;i<14;i++)row(data+116*i,13,16.f*i,0);
 row(data+116*14,13,1,80.1f);row(data+116*15,6,1,0);
 row(data+116*16,13,0,0);data[116*16+0x2a]=1;
 row(data+116*17,13,201,0);
 memcpy(data+116+8,&t,4);
 g.tree=C1NTreeBuild(data,sizeof(data),g.count);assert(g.tree);cod1GraphStaged=&g;
 ++cod1NodeEpoch;level.time=t;
#define FIND(team) G_Cod1ReacquireSearch(42,team,level.time,77,goal,200,origin,&list)
 assert(FIND(1)&&list.count==10&&list.nodes[9].index==0&&list.nodes[0].index==10);
 assert(FIND(2)&&list.count==10&&list.nodes[9].index==1);
 n=list.nodes[9];assert(C1AC14Arc(&n,origin)==-1&&!G_Cod1CoverInvalid(42,1,t,77,&n));
 assert(G_Cod1CoverAvailable(42,1,t,77,&n,&available)&&!available);
 assert(G_Cod1CoverAvailable(42,2,t,77,&n,&available)&&available);
 level.time++;
 assert(G_Cod1CoverAvailable(42,1,t+1,77,&n,&available)&&available);
 assert(FIND(1)&&list.count==10&&list.nodes[9].index==1&&list.nodes[8].index==0);
 n.position[0]++;assert(!G_Cod1CoverAvailable(42,1,t+1,77,&n,&available));n.position[0]--;
 assert(!G_Cod1CoverAvailable(41,1,t+1,77,&n,&available));
 assert(!G_Cod1CoverAvailable(42,1,t,77,&n,&available));
 assert(!G_Cod1CoverAvailable(42,0,t+1,77,&n,&available));
 before=list;calls=0;stale=2;assert(!FIND(1)&&!memcmp(&before,&list,sizeof(list)));stale=0;
 assert(G_Cod1CoverSearch(42,1,t+1,77,goal,200,&weight,&list)&&list.count==1&&list.nodes[0].index==15);
 assert(G_Cod1ReacquireSearch(42,1,t+1,77,origin,1,origin,&list)&&!list.count);
 C1NTreeFree(g.tree);
 puts("PASS reacquire mask, top ten, pop order, expiration, team, exclusion, stale row, empty");
}
static void adjacent(unsigned char*r,short first,short second){
 memcpy(r+0x4c,&first,2);memcpy(r+0x4e,&second,2);
}
enum { COD1_ACTOR_TEAM_AXIS=1 };
@HIT_COVER@
static void claims(void){
 unsigned char data[7*116]={0},saved[sizeof(data)];
 C1DPGraphCandidate g={7,data,NULL};
 C1AC14Node n[7];
 unsigned char before[sizeof(cod1Cover)];
 int available=-1;
 uint64_t a=UINT64_C(0x100000086),b=134;
 cod1GraphStaged=&g;++cod1NodeEpoch;level.time=550;
 for(int i=0;i<7;i++){
  row(data+i*116,i==4?13:6,(float)i*10,20);
  Cod1CoverRow(data+i*116,i,&n[i]);
 }
 adjacent(data,1,2);adjacent(data+3*116,1,-1);
 adjacent(data+5*116,1,8);adjacent(data+6*116,-1,1);
 memcpy(saved,data,sizeof(data));
#define CHANGE(who,old,nxt) G_Cod1CoverChange(42,1,level.time,who,old,nxt)
#define OPEN(team,who,node) (G_Cod1CoverAvailable(42,team,level.time,who,n+node,&available)&&available)
 assert(CHANGE(a,0,n));
 assert(G_Cod1CoverOwned(42,1,550,a,1).kind==6&&!G_Cod1CoverOwned(42,1,550,b,1).kind);
 assert(OPEN(1,a,0)&&!OPEN(1,b,0)&&!OPEN(2,b,0)&&!OPEN(1,a,1));
 assert(!G_Cod1CoverUnderFire(42,550,b,1)&&!G_Cod1CoverUnderFire(42,551,a,1));
 assert(!G_Cod1CoverUnderFire(42,550,a,0)&&!G_Cod1CoverUnderFire(42,550,a,2));
 {
  cod1ActorLease_t other={0};
  cod1Sentients[0].defaults.team=1;
  for(int state=0;state<=11;state++)for(int team=0;team<=2;team++)for(int slot=0;slot<=1;slot++){
   int expect=state==1&&team==1&&slot;
   assert(ActorDamagePenalizesCover(state,team,slot,NULL)==expect);
   cod1Sentients[0].defaults.team=1;
   assert(!ActorDamagePenalizesCover(state,team,slot,&other));
   cod1Sentients[0].defaults.team=2;
   assert(ActorDamagePenalizesCover(state,team,slot,&other)==expect);
  }
  assert(ActorDamagePenalizesCover(1,1,1,NULL)&&G_Cod1CoverUnderFire(42,550,a,1));
  puts("PASS 216 cover filters including WORLD without a Sentient");
 }
 assert(cod1Cover.rows[0].penaltyUntil[1]==5550&&!cod1Cover.rows[0].penaltyUntil[2]);
 assert(OPEN(1,a,0)&&!OPEN(1,b,0)&&cod1Cover.rows[0].globalUntil==INT_MAX);
 assert(CHANGE(a,1,n)&&cod1Cover.rows[1].overlaps==1);
 assert(CHANGE(b,0,n+3)&&cod1Cover.rows[1].overlaps==2);
 memcpy(before,&cod1Cover,sizeof(before));
 assert(!CHANGE(b,1,NULL)&&!CHANGE(a,1,n+5)&&!CHANGE(0,0,n));
 calls=0;stale=2;assert(!CHANGE(a,1,n+4));stale=0;
 assert(!memcmp(before,&cod1Cover,sizeof(before)));
 assert(CHANGE(a,1,n+4)&&cod1Cover.rows[1].overlaps==1);
 assert(!G_Cod1CoverUnderFire(42,550,a,1)&&cod1Cover.rows[0].penaltyUntil[1]==5550);
 assert(OPEN(1,a,2)&&!OPEN(1,b,2)&&!OPEN(1,a,1)&&!OPEN(1,b,1));
 assert(CHANGE(b,4,NULL)&&!cod1Cover.rows[1].overlaps&&OPEN(1,b,1));
 assert(!OPEN(1,a,1)&&!OPEN(2,b,0)&&OPEN(1,a,0));
 assert(CHANGE(a,5,NULL)&&!G_Cod1CoverOwned(42,1,550,a,5).kind);
 assert(G_Cod1CoverInvalid(42,1,550,a,n)&&!OPEN(1,a,0)&&OPEN(2,b,0));
 assert(OPEN(2,a,1)&&OPEN(2,b,2));
 assert(CHANGE(a,0,n+6)&&!cod1Cover.rows[1].overlaps);
 level.time=5550;assert(!OPEN(1,a,0)&&!OPEN(2,b,4));
 level.time++;assert(OPEN(1,a,0)&&OPEN(2,b,4));
 ++cod1NodeEpoch;
 assert(OPEN(2,b,6)&&!G_Cod1CoverOwned(42,1,level.time,a,7).kind);
 /* Actor and player share overlap 1. Slot 3 must immediately drop its
  * reservation without unblocking node 1 or losing unrelated timers. */
 assert(CHANGE(a,0,n)&&CHANGE(b,0,n+3)&&cod1Cover.rows[1].overlaps==2);
 assert(G_Cod1CoverUnderFire(42,level.time,a,1));
 memcpy(before,&cod1Cover,sizeof(before));
#define GIVE(src,slot,dst,old,deny) G_Cod1CoverGive(42,1,level.time,src,slot,dst,old,deny)
 assert(!GIVE(a,1,b,5,0)&&!GIVE(b,1,a,4,0)&&!GIVE(a,1,a,0,0)&&!GIVE(a,8,b,4,0));
 assert(!G_Cod1CoverGive(42,2,level.time,a,1,b,4,0));
 calls=0;stale=2;assert(!GIVE(a,1,b,4,0));stale=0;
 assert(!memcmp(before,&cod1Cover,sizeof(before)));
 assert(GIVE(a,1,b,4,0)&&OPEN(1,b,0)&&!OPEN(1,a,0)&&OPEN(1,a,3));
 assert(cod1Cover.rows[1].overlaps==1&&cod1Cover.rows[2].overlaps==1);
 assert(cod1Cover.rows[0].penaltyUntil[1]==level.time+5000&&!cod1Cover.rows[0].rejected[1]);
 assert(G_Cod1CoverOwned(42,1,level.time,b,1).kind==6);
 assert(CHANGE(a,0,n+3)&&GIVE(a,4,b,1,1)&&OPEN(1,b,3)&&OPEN(1,a,0));
 assert(cod1Cover.rows[1].overlaps==1&&!cod1Cover.rows[2].overlaps&&OPEN(1,a,2));
 assert(cod1Cover.rows[3].rejected[1]==level.time+5000);
 ++cod1NodeEpoch;
 assert(CHANGE(a,0,n)&&GIVE(a,1,b,0,0)&&OPEN(1,b,0)&&!OPEN(1,a,0));
 assert(!memcmp(saved,data,sizeof(data)));
 puts("PASS player transfer, old claim, shared neighbor and rejection rollback");
 for(int team=1;team<=2;team++){
  ++cod1NodeEpoch;
  assert(G_Cod1CoverChange(42,team,level.time,a,0,n));
  assert(G_Cod1CoverOwned(42,3,level.time,a,1).kind==6);
  assert(!G_Cod1CoverOwned(42,3,level.time,b,1).kind);
  assert(!G_Cod1CoverOwned(42,3,level.time,a,0).kind&&!G_Cod1CoverOwned(42,3,level.time,a,2049).kind);
  memcpy(before,&cod1Cover,sizeof(before));
  assert(!G_Cod1CoverChange(42,3,level.time,a,0,n+3));
  assert(!G_Cod1CoverChange(42,3,level.time,a,1,n+3));
  assert(!G_Cod1CoverChange(42,3,level.time,b,1,NULL));
  assert(!G_Cod1CoverChange(42,3,level.time,a,2,NULL));
  assert(!G_Cod1CoverChange(42,3,level.time,a,0,NULL));
  assert(!G_Cod1CoverChange(43,3,level.time,a,1,NULL));
  assert(!G_Cod1CoverChange(42,3,level.time+1,a,1,NULL));
  ++cod1NodeEpoch;assert(!G_Cod1CoverChange(42,3,level.time,a,1,NULL));--cod1NodeEpoch;
  calls=0;stale=2;assert(!G_Cod1CoverChange(42,3,level.time,a,1,NULL));stale=0;
  assert(!memcmp(before,&cod1Cover,sizeof(before)));
  assert(G_Cod1CoverChange(42,3,level.time,a,1,NULL));
  assert(!G_Cod1CoverOwned(42,3,level.time,a,1).kind&&!G_Cod1CoverChange(42,3,level.time,a,1,NULL));
  for(int j=0;j<=2;j++){
   const Cod1CoverEntry*row=cod1Cover.rows+j;
   assert(!row->overlaps&&row->owner==a&&row->team==team&&row->globalUntil==level.time+5000);
  }
 }
 puts("PASS neutral owner can release its own claim but cannot acquire another");
#undef GIVE
#undef OPEN
#undef CHANGE
 puts("PASS claims, two overlaps, release, owner priority, expiry, invalidation and atomic rejection");
}
int main(void){
 unsigned char data[6*116]={0};
 C1DPGraphCandidate g={6,data,NULL};
 C1AC14List list={0},before;
 C1AC14Score weight={0};
 C1AC14Node close;
 float goal[3]={0};
 claims();reacquire();
 row(data,6,175,0);row(data+116,6,92,0);
 row(data+232,1,1,0);row(data+348,3,200.01f,0);
 row(data+464,3,2,80.1f);row(data+580,6,10,0);data[580+0x2a]=1;
 g.tree=C1NTreeBuild(data,sizeof(data),g.count);assert(g.tree);cod1GraphStaged=&g;
 level.time=301;
#define QUERY(team) G_Cod1CoverSearch(42,team,level.time,77,goal,200,&weight,&list)
 assert(QUERY(1)&&list.count==2&&list.nodes[1].index==1);
 close=list.nodes[1];neighborhood(&g,&close);
 weight.retrySlot=2;
 assert(!QUERY(1)); /* no reservation */
 assert(G_Cod1CoverChange(42,1,level.time,77,0,&close));
 assert(QUERY(1)&&list.count==1&&list.nodes[0].index==0);
 weight.origin[0]=160;
 assert(QUERY(1)&&!list.count);
 assert(G_Cod1CoverOwned(42,1,level.time,77,2).index==1);
 weight.origin[0]=159;
 assert(QUERY(1)&&list.count==1&&list.nodes[0].index==0);
 weight.retrySlot=0;weight.origin[0]=0;
 assert(QUERY(1)&&list.count==2);
 assert(G_Cod1CoverChange(42,1,level.time,77,2,NULL));
 cod1NodeEpoch++;
 assert(G_Cod1CoverInvalid(42,1,301,77,&close));
 assert(QUERY(1)&&list.count==1&&list.nodes[0].index==0);
 assert(QUERY(2)&&list.count==2);
 level.time=5301;assert(QUERY(1)&&list.count==1);
 level.time=5302;assert(QUERY(1)&&list.count==2);
 assert(G_Cod1CoverInvalid(42,1,5302,77,&close));
 cod1NodeEpoch++;assert(QUERY(1)&&list.count==2);
 close.position[0]++;assert(!G_Cod1CoverInvalid(42,1,5302,77,&close));close.position[0]--;
 assert(!G_Cod1CoverInvalid(41,1,5302,77,&close));
 assert(!G_Cod1CoverInvalid(42,2,5301,77,&close));
 assert(QUERY(1)&&list.count==2);before=list;
 calls=0;stale=2;assert(!QUERY(1)&&!memcmp(&before,&list,sizeof(list)));
 stale=0;level.restarted=1;assert(!QUERY(1));level.restarted=0;
 weight.lastSlot=7;assert(!QUERY(1));weight.lastSlot=0;
 assert(!QUERY(3));cod1GraphReceipt++;assert(!QUERY(1));
 C1NTreeFree(g.tree);
 puts("PASS cover tree, goal cylinder, arc mask, cooldown, team, epoch and stale graph");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = ROOT / "src/game/gsc_host"
    route = (host / "g_cod1_actor_route.inc").read_text(encoding="utf-8")
    pose = (host / "g_cod1_actor_map_perception.inc").read_text(encoding="utf-8")
    a = route.index("static int ActorEnemyEndpoint(const cod1ActorLease_t*l,C1SentientPosition*point){")
    b = pose.index("typedef struct {\n const C1MapPerception*update;")
    same = route[route.index("static int ActorSameEndpoint("):route.index("static int ActorEnemyEndpoint(")]
    obs = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_observation.inc").read_text(encoding="utf-8")
    reject = obs[obs.index("typedef struct {const char*reason;unsigned slot,generation;} C1ThreatIssue;"):obs.index("static int ActorThreatReport(")]
    code = CHECK.replace("@ENDPOINT@", same + reject + route[a:route.index("\n}", a) + 2])
    controller = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_scripted_controller.inc").read_text(encoding="utf-8")
    n = controller.index("static int ActorMapRecordGoal(")
    stack = controller[controller.index("static int ActorMapScriptedBase("):controller.index("/* A script notification can replace")]
    code = code.replace("@RECORD_GOAL@", stack + controller[n:controller.index("\n}", n) + 2])
    code = code.replace("@THREAT@", pose[b:pose.index("static int ActorMapThreatSelect(", b)])
    goal = (host / "g_cod1_actor_map_route.inc").read_text(encoding="utf-8")
    a = goal.index("static int ActorMapSightGoal(")
    code = code.replace("@GOAL@", goal[a:goal.index("\n}", a) + 2])
    a = pose.index("static int ActorMapPathSightCheck(")
    code = code.replace("@PATH_CHECK@", pose[a:pose.index("static const cod1ActorLease_t *ActorMapSenseLease(", a)])
    finish = (host / "g_cod1_actor_damage_finish.inc").read_text(encoding="utf-8")
    a = finish.index("static int ActorDamagePenalizesCover(")
    code = code.replace("@HIT_COVER@", finish[a:finish.index("\n}", a) + 2])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "cover_graph.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "cover_graph.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cover_graph.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
