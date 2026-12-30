"""Exercise path-world snapshots around real GAME query and placement code.

The collision backend and per-class readers are controlled inputs. Allocation
checks, trace guards, contents masking, comparisons and recovery run in GAME.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_entity_knob_test import routine
from run_campaign_player_link_test import ROOT, GAME, span

HOST = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <stdint.h>
#include <string.h>
#include "g_local.h"
#define COD1_GSC_TEST_WIP 1
#include "g_cod1_actor.h"
#include "bg_cod1_script_entity.h"

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static uint64_t cod1EntityEpoch;
static unsigned cod1EntityGeneration[MAX_GENTITIES],cod1EntityRetired[MAX_GENTITIES];
#include "g_cod1_dynamic_path_core.h"
static int g_cod1MapEntities=1,cod1EntityActive=1,cod1PathWorldPhase;
enum { C1_NODE_MASKED=2,C1_NODE_NORMAL=3,C1_NODE_PLACING=4 };
enum { EMPTY, RESERVE, HELPER, TURRET, SPAWNER, ACTOR, VEHICLE, SOLID, POINT, MODEL, TRIGGER, ITEM, DYNAMIC };
enum { MASK=0x00820011u };
static unsigned role[MAX_GENTITIES],actorFlags,refused,reads,backend,fault;
static cod1ActorPathView_t actor;
gentity_t*g_camEnt;
void QDECL G_Printf(const char*fmt,...){(void)fmt;}
int trap_Milliseconds(void){return 1;}
uint64_t G_Cod1EntityMapEpoch(void){return cod1EntityEpoch;}
@RECORDS@
static int G_Cod1BodyReserveCurrent(const GscEntityRef*q){return role[q->slot]==RESERVE;}
static int G_Cod1ScriptHelperCurrent(const GscEntityRef*q){return role[q->slot]==HELPER;}
static int Cod1PathEntityTurretCurrent(const GscEntityRef*q){return role[q->slot]==TURRET;}
static int Cod1PathEntitySpawnerCurrent(const GscEntityRef*q){return role[q->slot]==SPAWNER;}
static int Cod1PathVehicle(const GscEntityRef*q){return role[q->slot]==VEHICLE?2:0;}
static int Cod1PathProjectionRecord(const GscEntityRef*q){return q->slot==TRIGGER;}
int G_Cod1ActorPathRead(const GscEntityRef*q,cod1ActorPathView_t*out){
 ++reads;if(role[q->slot]!=ACTOR)return 0;
 *out=actor;out->lease.entity=*q;out->flags=actorFlags;return 1;
}
#define Cod1DoorCurrent(q) 0
#define G_Cod1PathTriggerMultipleCurrent(q) ((q)->slot==TRIGGER)
#define G_Cod1PathTriggerHurtCurrent(q) 0
#define G_Cod1SpawnPointCurrent(q) ((q)->slot==POINT&&!refused)
#define Cod1InfoPointCurrent(q) 0
#define Cod1PathEntityModelCurrent(q) ((q)->slot==MODEL)
#define Cod1HealthCurrent(q) ((q)->slot==ITEM)
#define Cod1PathProjectionActive(q,c) 0
static int G_Cod1VehiclePathState(const GscEntityRef*q,int m){abort();}
static int Cod1PlacementMasked(const GscEntityRef*);
static int Cod1PathQueryTrace(const cod1SpatialTraceQuery_t*,trace_t*,uint32_t,int);
static void disturb(unsigned which){
 switch(which){
 case 0:break;
 case 1:cod1EntityEpoch++;break;
 case 2:level.num_entities--;break;
 case 3:cod1EntityGeneration[POINT]++;break;
 case 4:cod1EntityRetired[TRIGGER]=1;break;
 case 5:g_entities[SPAWNER].s.number++;break;
 case 6:g_entities[ACTOR].inuse=0;break;
 case 7:g_entities[EMPTY].inuse=1;break;
 case 8:g_entities[MODEL].r.currentOrigin[1]++;break;
 case 9:g_entities[SOLID].s.pos.trBase[0]++;break;
 case 10:actor.lease.serial++;break;
 case 11:actor.contents^=8;break;
 case 12:actorFlags^=0x2000;break;
 case 13:role[RESERVE]=HELPER;break;
 case 14:role[TURRET]=SPAWNER;break;
 case 15:role[ACTOR]=VEHICLE;break;
 case 16:cod1PathEntities[POINT].flags++;break;
 case 17:refused=1;break;
 case 18:actor.linked=0;break;
 case 19:g_entities[TRIGGER].r.contents^=CONTENTS_SOLID;break;
 case 20:cod1PathEntities[ITEM].nativeContents|=CONTENTS_SOLID;break;
 case 21:g_entities[VEHICLE].r.contents|=CONTENTS_SOLID;break;
 case 22:cod1PathWorldPhase=1;break;
 case 23:g_entities[HELPER].r.linkcount++;break;
 case 24:g_entities[POINT].s.eType++;break;
 case 25:g_entities[RESERVE].r.contents++;break;
 case 26:g_entities[SPAWNER].r.absmin[2]--;break;
 case 27:role[SPAWNER]=RESERVE;break;
 case 28:actor.lease.sentientIndex++;break;
 case 29:role[HELPER]=TURRET;break;
 case 30:cod1EntityGeneration[DYNAMIC]++;break;
 case 31:g_entities[DYNAMIC].r.contents=CONTENTS_SOLID;break;
 case 32:level.time++;break;
 case 33:level.restarted=1;break;
 default:abort();
 }
}
int trap_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t*q,trace_t*out){
 trace_t nested;
 ++backend;
 assert(!Cod1PathQueryTrace(q,&nested,q->contentsMask,0));
 out->fraction=.375f;
 if(fault==35)((cod1SpatialTraceQuery_t*)q)->contentsMask^=1;
 else if(fault<=33)disturb(fault);
 return fault==34?-11:COD1_SPATIAL_OK;
}
"""

GRAPH = r"""
#include "cod1_navigation_placement.h"
typedef struct {void*session;uint64_t id,world,receipt;void*prepared;cod1NavigationResource_t resource;} C1GraphAcquire;
static struct {int active;void*session;uint64_t id,world,receipt;void*prepared;cod1NavigationResource_t resource;} cod1GraphLatePin;
static int cod1GraphBusy=1,cod1GraphCancelled;
enum { C1NS_POOL_COUNT=8 };
typedef struct {C1DPOwner*owners;unsigned count,ownerCount;} C1DPGraphCandidate;
static C1DPOwner objects[MAX_GENTITIES];
static C1DPGraphCandidate live={objects,2,DYNAMIC+1},*cod1GraphStaged=&live;
static struct {unsigned count,sessionId,registryEpoch,scripts;} map={2,19,23,1},*cod1GraphPrepared=&map;
static struct {uint64_t incarnation,bytes;} cod1NodeResource={37,444},cod1GraphResource={37,444};
static int cod1GraphWorld,cod1GraphPublished=1;
static uint64_t cod1NodeRetiredResource=36,cod1GraphTopologyRevision=998,cod1GraphReceipt=571;
static GscEntityRef cod1PathOwnerRefs[MAX_GENTITIES];
static int Cod1NodePreparedOwner(unsigned epoch){return epoch==23;}
static unsigned resourceCall,mutateAt,mutation,prepared;
#define gsc_session_postcohort_graph_current(...) 0
#define Cod1NodePreparedPostCohortCurrent(...) 0
#define G_Cod1LateDisconnectCurrent(...) 0
#define gsc_session_node_graph_current(s,id,r) ((id)==19&&(r)==571)
static int Cod1GraphResourceCurrent(const cod1NavigationResource_t*r){
 if(++resourceCall==mutateAt)disturb(mutation);
 return r->incarnation==37;
}
static int Cod1OptPrepared(void*p,void*s,uint64_t id){
 ++prepared;return id==19&&p&&s;
}
"""
CHECK = r"""
static cod1SpatialTraceQuery_t input;
static void setup(int dynamic){
 Cod1PathNodeWorldReset();
 cod1PathWorldPhase=0;refused=actorFlags=reads=backend=fault=0;
 memset(&actor,0,sizeof(actor));actor.linked=1;actor.lease.serial=197;
 memset(&level,0,sizeof(level));level.num_entities=DYNAMIC+dynamic;level.time=471;
 memset(g_entities,0,sizeof(g_entities));memset(cod1PathEntities,0,sizeof(cod1PathEntities));
 memset(cod1EntityRetired,0,sizeof(cod1EntityRetired));cod1EntityEpoch=19;
 for(int i=0;i<level.num_entities;i++){
  gentity_t*e=g_entities+i;C1PathEntityRecord*r=cod1PathEntities+i;
  role[i]=i;cod1EntityGeneration[i]=3;
  e->s.number=i;e->inuse=i!=EMPTY;e->r.linked=qtrue;
  r->entity=(GscEntityRef){19,(uint32_t)i,3};r->present=1;
  if(i==SOLID||i==DYNAMIC){
   e->s.eType=ET_MOVER;e->r.bmodel=qtrue;e->r.contents=CONTENTS_SOLID;
   if(i==DYNAMIC){
    e->classname="script_brushmodel";e->spawnflags=r->spawnflags=1;
    e->model="*9";strcpy(r->modelName,"*9");r->model=e->s.modelindex=9;r->flags=0x3000u;
   }
  }else if(i==POINT){r->kind=6;e->r.linked=qfalse;}
  else if(i==MODEL){r->kind=7;r->nativeContents=C1SM_MODEL_CONTENTS;}
  else if(i==TRIGGER){r->kind=14;e->r.contents=r->nativeContents=0x40000000u;}
  else if(i==ITEM){r->kind=8;}
 }
 g_camEnt=g_entities+HELPER;
 g_entities[RESERVE].neverFree=qtrue;
 cod1PathEntities[TURRET].kind=10;cod1PathEntities[SPAWNER].kind=11;
 cod1PathEntities[ACTOR].present=cod1PathEntities[VEHICLE].present=0;
 memset(&input,0,sizeof(input));input.contentsMask=MASK;
 input.mins[0]=input.mins[1]=-15;input.maxs[0]=input.maxs[1]=15;input.maxs[2]=30;
 input.passEntity[0]=input.passEntity[1]=ENTITYNUM_NONE;
}
static void unchanged(void){
 static C1SpawnTraceRow empty[MAX_GENTITIES];
 assert(!cod1SpawnTraceBusy&&!memcmp(cod1SpawnTraceRows,empty,sizeof(empty)));
}
/* Native GAME and server sides of the optional placement call. Only
 * the actual CM lifetime and the collision backend are supplied here. */
typedef struct {int dllHandle,entryPoint;} vm_t;
static vm_t vm={1,1},*gvm=&vm,*cod1NavigationGameVM=&vm,*currentVM=&vm;
static const cod1NavigationResource_t currentNav={1,24,37,57,0};
static unsigned navCalls,cmCalls,traces,spanFault,breakInTrace,badTrace,legacy;
static unsigned char sourceRows[2048][116],expectedRows[2048][116],actualRows[2048][116];
static int CM_Cod1NavigationResource(const cod1NavigationRequest_t*q,cod1NavigationResource_t*out,void*buf,uint32_t cap){
 ++cmCalls;
 if(!q||!out||buf||cap||q->bytes!=24||q->version!=1)return 0;
 if(q->operation==COD1_NAV_DESCRIBE){*out=currentNav;return 1;}
 if(q->operation!=COD1_NAV_CURRENT||q->incarnation!=37||q->length!=57)return 0;
 if(spanFault==1&&cmCalls==2)return 0;
 *out=currentNav;
 if(spanFault==2&&cmCalls==2)out->incarnation++;
 return 1;
}
static int SV_Cod1SpatialCapsuleTrace(const cod1SpatialTraceQuery_t*q,trace_t*out){
 int high=q->maxs[2]==72;
 unsigned n=(unsigned)q->start[0];
 float z=(float)n*.25f-64;
 assert(cod1SpawnTraceBusy&&cod1PlacementReceipt);
 /* Fault 31 deliberately unmasks the dynamic owner during the fourth
  * trace. No result from this span may survive the closing comparison. */
 assert(g_entities[DYNAMIC].r.contents==(breakInTrace==31&&traces>=4?CONTENTS_SOLID:0));
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->contentsMask==MASK&&q->passEntity[0]==ENTITYNUM_NONE&&q->passEntity[1]==ENTITYNUM_NONE);
 assert(q->mins[0]==-15&&q->mins[1]==-15&&q->mins[2]==0);
 assert(q->maxs[0]==15&&q->maxs[1]==15&&(high||q->maxs[2]==30));
 assert(n<2048&&q->end[0]==n&&q->start[1]==-11&&q->end[1]==-11);
 assert(q->start[2]==(high?z-40:z+1)&&q->end[2]==(high?z-40:z-256));
 assert(!high||n%6>=3);
 ++traces;
 memset(out,0,sizeof(*out));
 out->fraction=(!high&&n%6==0)?1.0f:.375f;
 out->allsolid=n%6==(high?3:1);
 out->startsolid=n%6==(high?4:2);
 memcpy(out->endpos,q->start,12);out->endpos[2]=z-(high?41:40);
 if(breakInTrace&&traces==4)disturb(breakInTrace);
 if(spanFault==3&&traces==3)currentVM=NULL;
 if(spanFault==4&&traces==2)cod1NavigationGameVM=NULL;
 if(spanFault==5&&traces==1)((cod1SpatialTraceQuery_t*)q)->contentsMask++;
 return traces==badTrace?-11:COD1_SPATIAL_OK;
}
static int SV_Cod1PathSight(const cod1PathSightQuery_t*q,int*hit){
 unsigned i=traces++;
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->slot==31&&q->expectedContents==CONTENTS_SOLID);
 assert(!q->actor.slot&&!q->actor.epoch&&!q->actor.lease&&!q->actor.generation);
 assert(q->start[0]==i&&q->end[1]==2*i&&q->start[2]==-18&&q->end[2]==72);
 if(spanFault==3&&traces==3)currentVM=NULL;
 if(spanFault==4&&traces==2)cod1NavigationGameVM=NULL;
 if(spanFault==5&&traces==1)((cod1PathSightQuery_t*)q)->slot++;
 *hit=(spanFault==6&&traces==3)?1:-(int)(i&1);
 return traces==badTrace?-11:COD1_SPATIAL_OK;
}
#include "../server/sv_cod1_navigation_placement.inc"
static void serverSight(void){
 cod1NavigationRequest_t q={1,24,37,57,COD1_NAV_SIGHT_PROBE};
 cod1NavigationResource_t reply={0},empty={0};
 cod1NavigationSight_t batch={0},saved;
 unsigned i,n;
 assert(SV_Cod1NavigationRequest(&q,&reply,NULL,0)&&!memcmp(&reply,&currentNav,sizeof(reply)));
 assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));
 q.operation=COD1_NAV_SIGHT;
 batch.slot=31;
 for(i=0;i<64;i++){
  batch.edge[i].start[0]=(float)i;batch.edge[i].end[1]=(float)(2*i);
  batch.edge[i].start[2]=-18;batch.edge[i].end[2]=72;
 }
 for(n=1;n<=64;n++){
  traces=cmCalls=0;batch.count=n;batch.completed=0;saved=batch;
  assert(SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));
  assert(traces==n&&cmCalls==2&&batch.completed==n&&batch.count==n&&batch.slot==31);
  assert(!memcmp(saved.edge,batch.edge,sizeof(batch.edge)));
  for(i=0;i<n;i++)assert(batch.result[i]==-(int)(i&1));
 }
 assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));
 batch.completed=0;batch.count=65;
 assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));
 batch.count=0;assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));
 batch.count=64;batch.slot=ENTITYNUM_WORLD;
 assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));
 batch.slot=31;
 assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)-1));
 assert(!SV_Cod1NavigationRequest(&q,(cod1NavigationResource_t*)&batch,&batch,sizeof(batch)));
 for(i=1;i<=70;i++){
  memset(batch.result,0x55,sizeof(batch.result));saved=batch;reply=empty;
  traces=cmCalls=0;badTrace=i<=64?i:0;spanFault=i>64?i-64:0;
  assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));
  assert(!memcmp(&batch,&saved,sizeof(saved))&&!memcmp(&reply,&empty,sizeof(empty)));
  if(i<=64)assert(traces==i);
  cod1NavigationGameVM=currentVM=&vm;
 }
 spanFault=traces=badTrace=cmCalls=0;
 puts("PASS 64 target sight spans, 70 failures with no partial result");
}
int trap_Cod1NavigationResource(const cod1NavigationRequest_t*q,cod1NavigationResource_t*out,void*buf,uint32_t cap){
 int status;
 cod1NavigationPlacement_t*batch=buf;
 ++navCalls;
 if(legacy)return CM_Cod1NavigationResource(q,out,buf,cap);
 status=SV_Cod1NavigationRequest(q,out,buf,cap);
 if(!status)return 0;
 if(spanFault==6)out->length++;
 if(spanFault==7)((cod1NavigationRequest_t*)q)->length++;
 if(spanFault==8)return 2;
 if(buf){
  if(spanFault==9)batch->count++;
  if(spanFault==10)batch->traces++;
  if(spanFault==11)batch->start[1][0]++;
  if(spanFault==12)batch->result[1].reason=4;
  if(spanFault==13)batch->result[1].end[0]=NAN;
  if(spanFault==14)cod1GraphCancelled=1;
 }
 return 1;
}
#include "g_cod1_node_placement.inc"
static void initRows(void){
 for(unsigned n=0;n<2048;n++){
  unsigned type=n%17+1;
  float v[3]={(float)n,-11,(float)n*.25f-64};
  memset(sourceRows[n],0x57,116);
  memcpy(sourceRows[n]+0x24,&type,4);memcpy(sourceRows[n]+0x38,v,12);
  memcpy(expectedRows[n],sourceRows[n],116);
  v[2]-=n%6<3?40:41;
  if(n%6!=5)memset(expectedRows[n]+0x24,0,4);
  memcpy(expectedRows[n]+0x38,v,12);
 }
}
static void prepareRows(C1GraphAcquire*a){
 cod1OptNav.active=0;setup(1);
 cod1GraphCancelled=resourceCall=mutateAt=mutation=legacy=badTrace=breakInTrace=spanFault=0;
 vm.dllHandle=vm.entryPoint=1;gvm=cod1NavigationGameVM=currentVM=&vm;
 *a=(C1GraphAcquire){&input,19,0,571,&input,currentNav};
 assert(Cod1NodeWorldCapture(&a->world,1));
 navCalls=cmCalls=traces=0;
}
static void enterRows(C1GraphAcquire*a){
 prepareRows(a);
 assert(Cod1GraphPlacementSupport(a)==1&&navCalls==1&&!traces);
 assert(Cod1GraphPlacementFence(a,1)&&!g_entities[DYNAMIC].r.contents);
 resourceCall=prepared=reads=navCalls=cmCalls=traces=0;
}
static void leaveRows(C1GraphAcquire*a,unsigned changed){
 if(!changed)assert(Cod1GraphPlacementFence(a,0));
 else (void)Cod1GraphPlacementFence(a,0);
 G_Cod1PathNodeWorldEnd(a->world);
 assert(!cod1NodeWorldReceipt&&!cod1PlacementReceipt);
 if(changed==1||changed==2||changed==30)assert(!g_entities[DYNAMIC].r.contents);
 else assert(g_entities[DYNAMIC].r.contents==CONTENTS_SOLID);
 unchanged();
}
static void placement(void){
 C1GraphAcquire a;
 cod1NavigationRequest_t q={1,24,37,57,COD1_NAV_PLACE};
 cod1NavigationResource_t reply={0};
 cod1NavigationPlacement_t batch={0};
 unsigned index,total=0;
 initRows();prepareRows(&a);
 legacy=1;assert(Cod1GraphPlacementSupport(&a)==0&&!traces);
 a.resource.incarnation=0;assert(Cod1GraphPlacementSupport(&a)==0&&navCalls==1);
 a.resource=currentNav;legacy=0;
 for(spanFault=6;spanFault<=8;spanFault++)assert(Cod1GraphPlacementSupport(&a)==-1);
 spanFault=0;
 assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));
 batch.count=65;assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));
 batch.count=1;batch.traces=1;assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));
 batch.traces=0;
 assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)-1));
 assert(!SV_Cod1NavigationRequest(&q,(cod1NavigationResource_t*)&q,&batch,sizeof(batch)));
 assert(!SV_Cod1NavigationRequest(&q,&reply,&reply,sizeof(batch)));
 assert(!SV_Cod1NavigationRequest(&q,&reply,&q,sizeof(batch)));
 q.version++;assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));q.version--;
 q.incarnation++;assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));q.incarnation--;
 currentVM=NULL;assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));currentVM=gvm;
 q.operation=COD1_NAV_PLACE_PROBE;assert(!SV_Cod1NavigationRequest(&q,&reply,&batch,sizeof(batch)));
 q.operation=COD1_NAV_DESCRIBE;assert(SV_Cod1NavigationRequest(&q,&reply,NULL,0)&&reply.incarnation==37);
 assert(!traces);G_Cod1PathNodeWorldEnd(a.world);
 for(unsigned n=1;n<=2048;n++){
  unsigned groups=(n+63)/64;
  total+=1+((n-1)%6>=3);
  enterRows(&a);memset(&cod1OptNav,0,sizeof(cod1OptNav));cod1OptNav.active=n&1;
  memcpy(actualRows,sourceRows,n*116);
  assert(Cod1GraphPlaceRows(&a,*actualRows,n,&index));
  assert(traces==total&&navCalls==groups&&cmCalls==2*groups&&resourceCall==4*groups);
  assert(prepared==2*groups&&reads==5*DYNAMIC*groups&&index==(groups-1)*64);
  assert(cod1OptNav.traceCalls==(n&1?groups:0)&&cod1OptNav.backendCalls==(n&1?total:0));
  assert(!memcmp(expectedRows,actualRows,n*116));leaveRows(&a,0);
 }
 puts("PASS ordered groups of up to 64, all 2048 counts, exact endpoints, type clears and five world scans per group");
 for(unsigned where=1;where<=5;where++)for(unsigned i=1;i<=33;i++){
  enterRows(&a);memcpy(actualRows,sourceRows,64*116);
  if(where==5)breakInTrace=i;else {mutateAt=where;mutation=i;}
  assert(!Cod1GraphPlaceRows(&a,*actualRows,64,&index));
  assert(!memcmp(sourceRows,actualRows,64*116)&&!index&&navCalls==(where>2));
  leaveRows(&a,i);
 }
 for(unsigned i=1;i<=14;i++){
  enterRows(&a);spanFault=i;memcpy(actualRows,sourceRows,64*116);
  assert(!Cod1GraphPlaceRows(&a,*actualRows,64,&index)&&navCalls==1&&!index);
  assert(!memcmp(sourceRows,actualRows,64*116));leaveRows(&a,0);
 }
 for(unsigned i=1;i<=191;i++){
  enterRows(&a);badTrace=i;memcpy(actualRows,sourceRows,128*116);
  assert(!Cod1GraphPlaceRows(&a,*actualRows,128,&index)&&index==(i<=95?0:64));
  assert(traces==i&&navCalls==(index?2:1));
  assert(!memcmp(actualRows,expectedRows,index*116));
  assert(!memcmp(actualRows[index],sourceRows[index],(128-index)*116));leaveRows(&a,0);
 }
 cod1OptNav.active=0;
 puts("PASS 165 changed world boundaries, 14 invalid replies/owners, 191 stopped traces, no scalar retries");
}
static int reaches(void*c,unsigned i,unsigned j,const float*p,const float*q,const float*lo,const float*hi,unsigned slot,unsigned mask){
 assert(!i&&j==1&&slot==DYNAMIC&&mask==0x2820011u);return *(const int*)c;
}
static void planes(void){
 C1DPNode nodes[2]={{0,1,1},{1,0,0}};
 C1DPLink links[1]={{1}};
 C1DPRecord pool[C1NS_POOL_COUNT]={{0,0,1,1}};
 C1DPState state={nodes,links,pool,objects,2,1,C1NS_POOL_COUNT,DYNAMIC+1};
 C1DPOwner *o=objects+DYNAMIC;
 GscEntityRef ref,other;
 int block=1;
 uint32_t flags=9;
 setup(1);
 assert(G_Cod1EntityCapture(&g_entities[DYNAMIC],&ref));
 cod1PathOwnerRefs[DYNAMIC]=ref;
 cod1GraphBusy=0;
 *o=(C1DPOwner){0x3000u,0,DYNAMIC,0};
 for(int tick=99;tick<104;tick++){
  block=tick&1;
  assert(C1DP_CandidateTransition(&state,DYNAMIC,1,tick,reaches,&block)==C1DP_OK);
  cod1PathContact_t value=G_Cod1PathPhysicalContact(&ref);
  assert(value.valid&&!value.flags&&value.time==tick&&value.receipt==571&&value.revision==998&&o->head==block);
  assert(G_Cod1ContactFlags(&ref,&flags)&&!flags);
  assert(C1DP_ConnectOwned(&state,DYNAMIC)==C1DP_OK);
  value=G_Cod1PathPhysicalContact(&ref);
  assert(value.valid&&value.flags==0x4000u&&value.time==tick&&!o->head);
  assert(G_Cod1ContactFlags(&ref,&flags)&&flags==0x4000u);
  assert(G_Cod1PathEntityRead(&ref,&flags)&&flags==0x3000u);
 }
 for(int i=1;i<=21;i++){
  switch(i){
   case 1:cod1GraphBusy=1;break;
   case 2:cod1GraphCancelled=1;break;
   case 3:cod1GraphPublished=0;break;
   case 4:cod1GraphWorld=1;break;
   case 5:cod1GraphTopologyRevision=0;break;
   case 6:cod1GraphReceipt=0;break;
   case 7:live.ownerCount=DYNAMIC;break;
   case 8:cod1PathOwnerRefs[DYNAMIC].generation++;break;
   case 9:o->flags^=0x1000u;break;
   case 10:o->flags^=0x2000u;break;
   case 11:o->entity--;break;
   case 12:o->time=-1;break;
   case 13:o->time=level.time+1;break;
   case 14:o->head=1;break;
   case 15:cod1NodeResource.bytes++;break;
   case 16:cod1NodeRetiredResource++;break;
   case 17:map.count++;break;
   case 18:map.registryEpoch++;break;
   case 19:map.sessionId=0;break;
   case 20:map.scripts=0;break;
   case 21:o->flags=0x3000u;o->head=C1NS_POOL_COUNT;break;
  }
  flags=9;
  assert(!G_Cod1PathPhysicalContact(&ref).valid&&!G_Cod1ContactFlags(&ref,&flags)&&flags==9);
  *o=(C1DPOwner){0x7000u,0,DYNAMIC,103};cod1PathOwnerRefs[DYNAMIC]=ref;
  cod1GraphBusy=cod1GraphCancelled=cod1GraphWorld=0;cod1GraphPublished=1;
  cod1GraphTopologyRevision=998;cod1GraphReceipt=571;live.ownerCount=DYNAMIC+1;
  cod1NodeResource=cod1GraphResource;cod1NodeRetiredResource=36;
  map.count=2;map.registryEpoch=23;map.sessionId=19;map.scripts=1;
 }
 assert(G_Cod1EntityCapture(&g_entities[TURRET],&other));
 assert(G_Cod1ContactFlags(&other,&flags)&&!flags&&!G_Cod1PathEntityRead(&other,&flags));
 role[TURRET]=0;assert(!G_Cod1PathPhysicalContact(&other).valid);
 assert(!G_Cod1PathPhysicalContact(NULL).valid);
 cod1GraphBusy=1;
 puts("PASS dynamic plane flags and disconnect stamps across five graph cycles, initial turret and 21 invalid reads");
}
static void flags(void){
 GscEntityRef ref,stale;
 uint32_t f=9;
 setup(0);assert(G_Cod1EntityCapture(&g_entities[ACTOR],&ref));
 for(int i=0;i<8;i++){
  actorFlags=(unsigned)i<<12;
  assert(G_Cod1PathEntityRead(&ref,&f)&&f==(actorFlags&0x3000u));
  assert(G_Cod1ContactFlags(&ref,&f)&&f==(actorFlags&0x4000u));
 }
 f=9;
 cod1PathEntities[ACTOR].present=1;
 assert(!G_Cod1PathEntityRead(&ref,&f)&&f==9);
 assert(!G_Cod1ContactFlags(&ref,&f)&&f==9);
 assert(!G_Cod1PathSpawnWorldReady());
 cod1PathEntities[ACTOR].present=0;
 stale=ref;stale.generation++;reads=0;
 assert(!G_Cod1PathEntityRead(&stale,&f)&&!reads&&f==9);
 assert(!G_Cod1PathEntityRead(&ref,&cod1PathEntities[ACTOR].flags)&&!reads);
 assert(!G_Cod1ContactFlags(&ref,NULL)&&!reads);
}
/* A second resource read runs immediately before the placement
 * trace. A change there must be rejected before visiting collision.
 * Later resource reads cannot authorize output after world drift. */
static void graph(void){
 C1DPPlaceTrace old,out;
 C1GraphAcquire a={&input,19,0,571,&old,{1,24,37,57,0}};
 memset(&old,0x55,sizeof(old));
 for(unsigned where=0;where<=4;where++){
  for(unsigned i=1;i<=33;i++){
   setup(1);
   assert(Cod1NodeWorldCapture(&a.world,1)&&Cod1PlacementFence(a.world,1));
   resourceCall=prepared=reads=0;mutateAt=where;mutation=i;out=old;
   assert(Cod1GraphPlaceImpl(&a,input.start,input.mins,input.maxs,input.end,2047,MASK,&out)==!where);
   if(!where){
    assert(out.fraction==.375f&&resourceCall==4&&prepared==2&&backend==1);
    assert(reads==5*DYNAMIC);
    assert(Cod1PlacementFence(a.world,0));
    G_Cod1PathNodeWorldEnd(a.world);
   }else{
    assert(backend==(where>2)&&!memcmp(&out,&old,sizeof(old)));
    assert(!cod1NodeWorldReceipt&&!cod1PlacementReceipt);
   }
   unchanged();
  }
 }
 puts("PASS 33 placements, five world scans and 132 rejected resource changes before or after collision");
}
int main(void){
 serverSight();planes();flags();graph();placement();
 trace_t result,old;uint64_t receipt;unsigned n=0;
 for(unsigned i=0;i<=35;i++){
  if(i>=30&&i<=33)continue;
  setup(0);assert(G_Cod1PathSpawnWorldReady());reads=0;fault=i;
  memset(&old,0x55,sizeof(old));result=old;
  assert(G_Cod1PathNodePlaceTrace(&input,&result)==!i);
  if(!i){assert(result.fraction==.375f&&reads==2*(DYNAMIC-1));}
  else {assert(!memcmp(&result,&old,sizeof(old)));n++;}
  assert(backend==1&&input.contentsMask==MASK);unchanged();
 }
 for(unsigned i=1;i<=29;i++){
  setup(0);assert(G_Cod1PathNodeWorldBegin(&receipt));
  reads=0;assert(G_Cod1PathNodeWorldCurrent(receipt)&&reads==DYNAMIC-1);
  disturb(i);assert(!G_Cod1PathNodeWorldCurrent(receipt)&&!cod1NodeWorldReceipt);n++;
 }
 for(unsigned i=0;i<=35;i++){
  setup(1);assert(!G_Cod1PathNodePlaceTrace(&input,&result)&&!backend);unchanged();
  assert(Cod1NodeWorldCapture(&receipt,1)&&Cod1PlacementFence(receipt,1));
  assert(!g_entities[DYNAMIC].r.contents&&G_Cod1PathNodeWorldCurrent(receipt));
  result=old;fault=i;
  assert(Cod1PlacementTrace(receipt,&input,&result)==!i);
  if(!i){
   assert(result.fraction==.375f&&Cod1PlacementFence(receipt,0));
   assert(g_entities[DYNAMIC].r.contents==CONTENTS_SOLID);
   G_Cod1PathNodeWorldEnd(receipt);
  }else{
   assert(!memcmp(&old,&result,sizeof(old)));n++;
   /* New generation, map retirement or an out-of-range slot has no rollback owner. */
   if(i==30||i==1||i==2)assert(!g_entities[DYNAMIC].r.contents);
   else assert(g_entities[DYNAMIC].r.contents==CONTENTS_SOLID);
  }
  assert(!cod1PlacementReceipt&&!cod1NodeWorldReceipt&&backend==1);unchanged();
 }
 setup(0);input.contentsMask=0x0281c011u;
 assert(G_Cod1PathSpawnTrace(&input,&result)&&result.fraction==.375f);
 for(int i=0;i<=1;i++){
  level.num_entities=i?MAX_GENTITIES+1:-1;result=old;
  assert(!G_Cod1PathSpawnTrace(&input,&result)&&!memcmp(&result,&old,sizeof(old)));
  unchanged();
 }
 printf("PASS queried and masked path worlds, one Actor lookup per live row per capture and validation, %u changed calls refused\n",n);
 return 0;
}
"""


def source():
    registry = GAME / "g_cod1_path_entity_registry.inc"
    host = GAME / "gsc_host/g_cod1_entity_host.c"
    text = registry.read_text(encoding="utf-8")
    records = "\n".join([
        span(text, "typedef struct {", "static int Cod1PathProjectionActive("),
        routine(host, "int G_Cod1EntitySameAllocation("),
        routine(host, "int G_Cod1EntityCapture("),
        routine(registry, "static int Cod1PathEntityOverlap("),
        routine(registry, "static int Cod1PathRecordOwns("),
        routine(ROOT / "src/game/g_cod1_path_world.inc", "static int Cod1PathWorldOverlap("),
    ])
    return "\n".join([
        HOST.replace("@RECORDS@", records),
        span((GAME / "g_cod1_path_entity_host.h").read_text(encoding="utf-8"),
             "/* A value copy of the horizontal plane", "int G_Cod1ContactFlags("),
        span(text, "static int Cod1PathFlagsCurrent(", "/* Original6B180 is a non-linked"),
        routine(registry, "static int Cod1PlacementDynamic("),
        span(text, "static int Cod1ModelExcluded(", "/* Separate typed path-flag proof"),
        GRAPH,
        routine(GAME / "g_cod1_node_graph_stage.inc", "cod1PathContact_t G_Cod1NodeGraphContact("),
        span((GAME / "g_cod1_node_graph_stage.inc").read_text(encoding="utf-8"),
             "static int Cod1GraphAcquireImpl(", "static int Cod1GraphPlace("),
        CHECK,
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/I", GAME, "/I", GAME / "cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/game/cod1_gsc", "/I", ROOT / "src/qcommon",
                        "test.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
