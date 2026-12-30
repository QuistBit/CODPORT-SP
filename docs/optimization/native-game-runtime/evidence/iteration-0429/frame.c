/* Observe the direct-parent scheduling candidate. No new link or player provider. */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "g_local.h"
#include "g_cod1_entity_host.h"
#define CHECK(c) do{if(!(c)){fprintf(stderr,"check failed line %d: %s\n",__LINE__,#c);exit(1);}}while(0)
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static uint64_t cod1EntityEpoch=13;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityReady=1,cod1EntityActive=1;
#include "support.inc"
static int ActorMapAvailable(void){return cod1EntityReady&&cod1EntityActive;}
static int ActorGoalBuffers(const void *p,size_t n,void *out,size_t b,char *err,size_t cap){
 return p&&n==sizeof(GscEntityLinkRequest)&&!out&&!b&&err&&cap==256&&!ActorOverlap(p,n,err,cap);
}
#include "g_cod1_entity_links.inc"

static int root,sliced,frames,turns,calls,scriptCalls,cut;
static int due[6],indices[4];
static float position[4];
static int current(void *ctx){return ctx==&level;}
static int unlinks,errors,action;
void QDECL G_Error(const char *fmt,...){(void)fmt;CHECK(action>=5);++errors;}
void G_Cod1NativeDamageTriggerThink(gentity_t *e){abort();}
void G_Cod1SpawnPointThink(gentity_t *e){abort();}
qboolean G_Script_ScriptRun(gentity_t *e){scriptCalls++;return qtrue;}
void BG_EvaluateTrajectory(const trajectory_t*t,int now,vec3_t v){abort();}
/* Observe the existing entity life cycle with unrelated owners absent. */
#define G_Cod1TurretFactoryBeforeFree(r) 1
#define G_Cod1VehicleBeforeFree(r) 1
#define ScriptTreeRelease(r) 1
#define G_Cod1PlayerLifetimeBeforeBirth(e,r) ((void)0)
#define ActorDObjFreeOwner(r) 1
#define ActorSpatialUnlinkOwner(r) 1
#define AmmoDObjFreeOwner(r,a,b,c) 1
#define ActorRetireEntity(r) ((void)0)
#define AmmoCandidateRetire(r) ((void)0)
#define NativeStaticDetachAndRetire(r) ((void)0)
#define G_Cod1PlayerLifetimeAfterBirth(e) ((void)0)
#define G_Cod1VehicleFreePhase(r,p) 1
#define G_Cod1PlayerLifetimeRetire(e) ((void)0)
#define G_Cod1ItemLifecyclePreparedFreeGuard(r) 1
#define G_Cod1EntityFree(r) 1
#define G_Cod1LoopSoundBeforeFree(r) 1
#define G_Cod1LoopFxBeforeFree(r) 1
#define G_Cod1ScriptTreeBeforeClear(r) 1
#define G_Cod1NativeGrenadeBeforeFree(r) ((void)0)
#define G_Cod1NativeGrenadeRetire(r) ((void)0)
#define G_Cod1LoopFxAfterFree(r) ((void)0)
#include "lifetime.inc"
void trap_UnlinkEntity(gentity_t *e){CHECK(e->inuse);unlinks++;}
static void G_RunMissileInEntityFrame(gentity_t*e){abort();}
void G_RunItem(gentity_t *e){abort();}
void G_RunSpit(gentity_t *e){abort();}
void G_RunMover(gentity_t *e){abort();}
void G_RunClient(gentity_t *e){abort();}
int G_Cod1ScriptMotionFrame(gentity_t *e){return 0;}
typedef int c1fp35Token;
#define C1FP35_Begin(t) (t)
#define C1FP35_End(a,b,c) ((void)(b))
#ifndef COD1_FRAME_MORE
#define COD1_FRAME_MORE 1
#endif
int trap_Milliseconds(void){return 100+(action<0?(calls+2)/3:(calls>0));}
void trap_LinkEntity(gentity_t *e){
 CHECK(turns<4);
 indices[turns]=e->s.number;
 position[turns++]=e->r.currentOrigin[0];
}
#include "frame.inc"
static void sample(gentity_t *e){
 CHECK(calls<6&&e->nextthink==0&&g_frameSliceEntity==e->s.number);
 due[calls++]=e->s.number;
 if(e->s.number==root)e->r.currentOrigin[0]+=5;
}
static void pair(int k,int p){
 GscEntityLinkRequest r={0};
 char error[256]={0};
 CHECK(G_Cod1EntityCapture(g_entities+k,&r.child));
 CHECK(G_Cod1EntityCapture(g_entities+p,&r.parent));
 r.now_ms=level.time;r.argc=4;r.explicit_offsets=1;r.operation=GSC_ENTITY_LINK_ATTACH;
 const GscEntityLinkHost *h=G_Cod1EntityLinkHost();
 CHECK(h->invoke(h->user,&r,error,sizeof(error),current,&level));
}
static void run(int mode){
 action=-1;
 EntityLinksReset();
 turns=calls=scriptCalls=cut=0;
 level.num_entities=147;level.time=3000;
 root=mode==1?144:146;
 for(int k=144;k<=146;k++){
  gentity_t *e=g_entities+k;
  memset(e,0,sizeof(*e));
  e->s.number=k;e->inuse=qtrue;e->classname="script_origin";e->think=sample;
  cod1EntityGeneration[k]++;
  GscEntityRef ref;
  CHECK(G_Cod1EntityCapture(e,&ref));
  G_Cod1EntityLinkOriginBorn(&ref);
 }
 if(mode==0){pair(144,146);pair(145,146);}
 if(mode==1){pair(145,144);pair(146,144);}
 if(mode==2){pair(144,145);pair(145,146);}
 for(frames=61;frames<63;frames++){
  level.time=frames*50;level.framenum=frames;
  for(int k=144;k<=146;k++)g_entities[k].nextthink=level.time;
  g_frameSliceTime=level.time;g_frameSliceStage=G_FRAME_ENTITIES;g_frameSliceCursor=0;
  g_frameSliceStart=trap_Milliseconds();g_frameSliceBudget=sliced?1:0;
  int result=traverse(level.time);
  if(sliced){
   CHECK(result==COD1_FRAME_MORE&&g_frameSliceCursor==145);
   cut++;
   g_frameSliceStart=trap_Milliseconds();
   result=traverse(level.time);
  }
  CHECK(result==99&&g_frameSliceStage==G_FRAME_TAIL&&g_frameSliceCursor==147);
 }
 CHECK(calls==6&&scriptCalls==6&&turns==4&&cut==2*sliced);
 printf("%d %d %d",mode,sliced,cut);
 for(int j=0;j<calls;j++)printf(" %d",due[j]);
 for(int j=0;j<turns;j++)printf(" %d %.0f",indices[j],position[j]);
 puts("");
}
static int owners[8],generations[8],cursors[8];
static void change(gentity_t *e);
static void create(int k){
 gentity_t *e=g_entities+k;
 CHECK(!e->inuse);
 G_InitGentity(e);
 e->classname="script_origin";e->think=change;e->nextthink=level.time;
 GscEntityRef ref;
 CHECK(G_Cod1EntityCapture(e,&ref));
 G_Cod1EntityLinkOriginBorn(&ref);
}
static void releaseSlot(int k){
 GscEntityRef old;
 CHECK(G_Cod1EntityCapture(g_entities+k,&old));
 G_FreeEntity(g_entities+k);
 CHECK(!G_Cod1EntitySameAllocation(&old));
 CHECK(!cod1EntityLinkHeads[k]&&!cod1EntityLinks[k].owner.epoch);
}
static void change(gentity_t *e){
 int i=e->s.number, k=g_frameSliceCursor;
 CHECK(calls<8&&g_frameSliceEntity==i&&entityVisits[i].generation==cod1EntityGeneration[i]);
 CHECK(entityVisits[i].frame==level.framenum);
 CHECK(traverse(level.time)==COD1_FRAME_MORE&&k==g_frameSliceCursor&&i==g_frameSliceEntity);
 owners[calls]=i;generations[calls]=cod1EntityGeneration[i];cursors[calls]=k;calls++;
 if(k==144&&i==146&&cod1EntityGeneration[i]==3){
  if(action==0||action==1||action==4){
   releaseSlot(144);
   if(action==1)create(144);
  }else if(action==2){releaseSlot(146);create(146);}
  else if(action==3){releaseSlot(145);create(145);}
  else if(action==5)++level.time;
  else if(action==6)++cod1EntityEpoch;
  else if(action==7)++level.framenum;
 }else if(action==4&&k==145&&i==145){
  create(144);pair(146,144);
 }
}
static void exercise(int n){
 action=n;turns=calls=scriptCalls=cut=unlinks=errors=0;
 EntityLinksReset();
 level.time=3050;level.framenum=61;
 level.num_entities=147;
 for(int k=144;k<=146;k++){
  memset(g_entities+k,0,sizeof(*g_entities));
  cod1EntityGeneration[k]=2;create(k);
 }
 pair(144,146);
 g_frameSliceStage=G_FRAME_ENTITIES;g_frameSliceCursor=0;g_frameSliceTime=level.time;
 g_frameSliceStart=100;g_frameSliceBudget=sliced;
 int result=traverse(level.time);
 if(action>=5){
  CHECK(result==COD1_FRAME_MORE&&errors==1&&g_frameSliceCursor==144&&calls==1&&!turns);
  printf("fence %d refused\n",action);
  return;
 }
 if(sliced){
  CHECK(result==COD1_FRAME_MORE&&g_frameSliceCursor==145&&g_frameSliceEntity==-1);
  cut++;
  g_frameSliceStart=trap_Milliseconds();
  result=traverse(level.time);
 }
 CHECK(result==99&&g_frameSliceStage==G_FRAME_TAIL&&g_frameSliceCursor==147);
 CHECK(unlinks==1&&errors==0&&calls==scriptCalls&&g_frameSliceEntity==-1);
 printf("life %d %d %d",action,sliced,cut);
 for(int j=0;j<calls;j++)printf(" %d:%d:%d",cursors[j],owners[j],generations[j]);
 puts("");
 if(action==4){
  CHECK(g_entities[144].nextthink==3050&&entityVisits[144].generation==4&&entityVisits[144].frame==61);
  g_frameSliceStage=G_FRAME_ENTITIES;g_frameSliceCursor=0;g_frameSliceTime=level.time=3100;
  level.framenum=62;g_frameSliceBudget=0;
  int before=calls;
  CHECK(traverse(level.time)==99&&calls==before+1);
  CHECK(owners[before]==144&&generations[before]==4&&!g_entities[144].nextthink);
 }
}
int main(void){
 for(int mode=0;mode<3;mode++)for(sliced=0;sliced<2;sliced++)run(mode);
 for(int n=0;n<5;n++)for(sliced=0;sliced<2;sliced++)exercise(n);
 sliced=0;
 for(int n=5;n<8;n++)exercise(n);
 return 0;
}
