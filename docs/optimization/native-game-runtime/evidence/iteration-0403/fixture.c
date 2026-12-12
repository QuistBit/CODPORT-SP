/* Actual GAME binding and invoke bodies. The map, resources, actor pair,
 * provider callbacks and clock counters are controlled by this component. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "g_local.h"
#include "g_cod1_actor.h"
#include "g_cod1_animation_start_origin.h"
#include "g_cod1_actor_scripted_queue_core.h"
#include "bg_cod1_turret_pose.h"
#include "bg_cod1_turret_target.h"
#include "../qcommon/cod1_actor_turret_tree14.h"
#define CHECK(a) do { if(!(a)){fprintf(stderr,"failed at %d: %s\n",__LINE__,#a);exit(1);} } while(0)
#include "records.inc"
gentity_t g_entities[MAX_GENTITIES];
level_locals_t level;
static C1TRecord pair;
static C1TARecord cod1TurretAnimations[1];
static struct {cod1ActorTurretMount_t turretMount;} cod1Actors[1];
static GscAnimationCatalogEntry cod1TurretAnimationDeclarations[2][2];
static uint64_t cod1EntityEpoch=4,cod1TurretAnimationReceipt=9,cod1TurretAnimationSerial=10;
static struct {uint64_t epoch,serial;int busy,cancelled;} cod1TurretAnimationOperation;
static int calls,refuse,advance,publish,changed,kind=-1,live=1,receipt=8;
static int current(void *ctx){++calls;return calls!=refuse;}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int TurretAnimationMapCurrent(uint64_t s){return s==9;}
static int TrainingRigKind(const GscEntityRef*r){return kind;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return live;}
static int TurretAnimationRow(const GscEntityRef*r,C1TRecord**p,int*ai){
 *p=&pair;*ai=ActorRefEqual(r,&pair.actor);return *ai||ActorRefEqual(r,&pair.owner)?0:-1;
}
static int TurretAnimationBuffers(const void*i,size_t n,char*e,size_t c){return !!i;}
static int ActorLeaseValid(const cod1ActorLease_t*l){return l->serial==1;}
static int TurretAnimationInitialize(C1TARecord*n,C1TRecord*r,int t,uint64_t u,uint64_t c){return 0;}
static int TurretAnimationLive(C1TARecord*n,C1TRecord*r,int t){return t==level.time&&live;}
static C1TRecord*TurretFind(const GscEntityRef*r){return ActorRefEqual(r,&pair.owner)?&pair:NULL;}
static int TurretAnimationAdvance(C1TARecord*n,int t){++advance;n->gunTick=t;return 1;}
static int ActorGenericTurretCommit(const GscTurretAnimationRequest*q,const C1TARecord*n){++publish;return 1;}
static void TurretActorClockChanged(C1TARecord*n){++changed;}
static int TurretAnimationGunRestart(c1atl14Node_t*n,int w,float a,float b,float c){n[w].phase=0;return 1;}
int G_Cod1StartOriginResourceRef(const char*t,const char*n,cod1StartOriginRef_t*out,char*e,size_t cap){
 memset(out,0,sizeof(*out));out->epoch=4;out->receipt=receipt;out->ordinal=1;out->row=kind;
 strcpy(out->tree,t);strcpy(out->name,n);return 1;
}
void QDECL G_Printf(const char*fmt,...){}
#include "production.inc"
static GscTurretAnimationRequest q;
static int invoke(int fail){
 char error[128]={0};int ok;
 refuse=fail;calls=0;level.time=q.now_ms;
 ok=TurretAnimationInvoke(NULL,&q,error,sizeof(error),current,NULL);
 CHECK(!cod1TurretAnimationOperation.busy);
 return ok;
}
int main(void){
 C1TARecord *n=cod1TurretAnimations,old;
 cod1ActorCriticalState_t state={0};
 int i;
 state.native_cell02a4=1;state.stack[0]=4;
 CHECK(Cod1ActorScriptedQueuePush(&state)==1&&state.top==1&&state.command_count==1&&state.commands[0].operation==2&&state.commands[0].state==9);
 state.command_count=0;
 CHECK(Cod1ActorScriptedQueuePush(&state)==1&&state.top==1&&state.command_count==1&&state.commands[0].operation==1&&state.commands[0].state==9);
 state.command_count=0;
 CHECK(Cod1ActorScriptedQueuePop(&state)==1&&state.top==0&&state.command_count==1&&state.commands[0].operation==3&&!state.commands[0].state);
 state.command_count=0;state.top=1;state.stack[1]=0;
 CHECK(Cod1ActorScriptedQueuePush(&state)==0&&state.top==1&&!state.command_count);
 puts("queue push=2,9 replace=1,9 pop=3,0 denied=empty");
 q.entity.epoch=4;q.entity.slot=1;q.entity.generation=3;
 pair.owner=n->gun=q.entity;pair.actor=q.entity;pair.actor.slot=2;n->actor=pair.actor;
 n->used=1;n->runtime=q.animation.runtime_identity=8;n->catalog=q.catalog_identity=12;
 n->lease.serial=1;n->actorClockIdentity=2;q.precision_bits=53;
 q.now_ms=50;q.method=GSC_ANIMATION_USE_TREE;strcpy(q.tree,"mg42");
 CHECK(invoke(0)&&calls==2&&n->gunActive&&n->treeSerial&&advance==1&&publish==1);
 n->gunNode[1].phase=.5f;n->gunNode[1].currentWeight=.75f;old=*n;
 q.now_ms=100;CHECK(invoke(0)&&calls==2);
 printf("same definition preserved=%d advances=%d publishes=%d\n",!memcmp(&old,n,sizeof(old)),advance,publish);
#if ORIGINAL_PORT
 CHECK(memcmp(&old,n,sizeof(old))&&n->treeSerial!=old.treeSerial&&!n->gunNode[1].phase);
#else
 CHECK(!memcmp(&old,n,sizeof(old))&&advance==1&&publish==1&&!changed);
 CHECK(!invoke(2)&&calls==2&&!memcmp(&old,n,sizeof(old)));
 q.weight_bits=1;CHECK(!invoke(0));q.weight_bits=0;
 ++q.catalog_identity;CHECK(!invoke(0));--q.catalog_identity;
 q.tree[0]='x';CHECK(!invoke(0));q.tree[0]='m';
 q.entity=pair.actor;CHECK(!invoke(0));q.entity=pair.owner;
 q.now_ms=49;CHECK(!invoke(0));q.now_ms=100;
 CHECK(!memcmp(&old,n,sizeof(old)));
#endif
 n->gunNode[1].phase=.25f;
 q.method=GSC_ANIMATION_SET_KNOB_RESTART;
 strcpy(q.animation.tree,q.tree);strcpy(q.animation.name,"sample");q.animation.ordinal=7;
 strcpy(cod1TurretAnimationDeclarations[1][1].name,"sample");cod1TurretAnimationDeclarations[1][1].ordinal=7;
 CHECK(invoke(0)&&!n->gunNode[1].phase&&advance==2+ORIGINAL_PORT&&publish==2+ORIGINAL_PORT);
 q.animation.tree[0]=q.animation.name[0]=0;q.animation.ordinal=0;
 q.method=GSC_ANIMATION_STOP_USE_TREE;q.tree[0]=0;
 CHECK(invoke(0)&&!n->gunActive&&!n->treeSerial);
 old=*n;
 CHECK(invoke(0)==!ORIGINAL_PORT&&!memcmp(&old,n,sizeof(old)));
 printf("empty detach accepted=%d advances=%d publishes=%d\n",!ORIGINAL_PORT,advance,publish);
 CHECK(advance==3+2*ORIGINAL_PORT&&publish==3+ORIGINAL_PORT);
 for(i=0;i<2;++i){
  TrainingRigTree *r=trainingRigTrees+i,snapshot;
  kind=i;q.method=GSC_ANIMATION_USE_TREE;strcpy(q.tree,trainingRigNames[i]);q.now_ms=100;
  g_entities[q.entity.slot].s.modelindex=71;
  CHECK(invoke(0)&&r->assignedTick==100);
  r->nodes[1].phase=.625f;r->nodes[1].goalWeight=1;snapshot=*r;
  q.now_ms=200;CHECK(invoke(0));
  printf("model %d preserved=%d assigned=%d\n",i,!memcmp(r,&snapshot,sizeof(snapshot)),r->assignedTick);
#if ORIGINAL_PORT
  CHECK(r->assignedTick==200&&!r->nodes[1].phase);
#else
  CHECK(!memcmp(r,&snapshot,sizeof(snapshot)));
  CHECK(!invoke(1));
  ++q.animation.runtime_identity;CHECK(!invoke(0));--q.animation.runtime_identity;
  ++q.catalog_identity;CHECK(!invoke(0));--q.catalog_identity;
  ++receipt;CHECK(!invoke(0));--receipt;
  ++g_entities[q.entity.slot].s.modelindex;CHECK(!invoke(0));--g_entities[q.entity.slot].s.modelindex;
  ++q.entity.generation;CHECK(!invoke(0));
  CHECK(!memcmp(r,&snapshot,sizeof(snapshot)));
  live=0;CHECK(invoke(0)&&r->assignedTick==200&&r->owner.generation==q.entity.generation&&!r->nodes[1].phase);
  live=1;--q.entity.generation;
#endif
 }
#if !ORIGINAL_PORT
 CHECK(EntityTreeChange(1,1,0)==C1_TREE_REPLACE);
#endif
 puts("PASS");return 0;
}
