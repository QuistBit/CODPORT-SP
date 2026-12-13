/* Observe the existing candidate unchanged. No new link or player provider. */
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
void QDECL G_Error(const char *fmt,...){(void)fmt;abort();}
void G_Cod1NativeDamageTriggerThink(gentity_t *e){abort();}
void G_Cod1SpawnPointThink(gentity_t *e){abort();}
qboolean G_Script_ScriptRun(gentity_t *e){scriptCalls++;return qtrue;}
void BG_EvaluateTrajectory(const trajectory_t*t,int now,vec3_t v){abort();}
void G_FreeEntity(gentity_t *e){abort();}
void trap_UnlinkEntity(gentity_t *e){abort();}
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
int trap_Milliseconds(void){return 100+(calls+2)/3;}
void trap_LinkEntity(gentity_t *e){
 CHECK(turns<4);
 indices[turns]=e->s.number;
 position[turns++]=e->r.currentOrigin[0];
}
#include "frame.inc"
static void sample(gentity_t *e){
 CHECK(calls<6&&e->nextthink==0);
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
  g_frameSliceStage=G_FRAME_ENTITIES;g_frameSliceEntity=0;
  g_frameSliceStart=trap_Milliseconds();g_frameSliceBudget=sliced?1:0;
  int result=traverse(level.time);
  if(sliced){
   CHECK(result==COD1_FRAME_MORE&&g_frameSliceEntity==145);
   cut++;
   g_frameSliceStart=trap_Milliseconds();
   result=traverse(level.time);
  }
  CHECK(result==99&&g_frameSliceStage==G_FRAME_TAIL&&g_frameSliceEntity==147);
 }
 CHECK(calls==6&&scriptCalls==6&&turns==4&&cut==2*sliced);
 printf("%d %d %d",mode,sliced,cut);
 for(int j=0;j<calls;j++)printf(" %d",due[j]);
 for(int j=0;j<turns;j++)printf(" %d %.0f",indices[j],position[j]);
 puts("");
}
int main(void){
 for(int mode=0;mode<3;mode++)for(sliced=0;sliced<2;sliced++)run(mode);
 return 0;
}
