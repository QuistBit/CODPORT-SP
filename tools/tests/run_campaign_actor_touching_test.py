"""Check both isTouching orders through the spatial host and an inline brush."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
PORT = ROOT / "tools/source-revisions/campaign/src"

HOST = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <float.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_spawner.h"
#include "bg_cod1_script_entity.h"
#include "g_cod1_path_entity_host.h"

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
vmCvar_t g_gametype;
static qboolean g_cod1MapEntities=qtrue;
static int cod1EntityReady=1,cod1EntityActive=1;
static uint64_t cod1EntityEpoch=19;
static unsigned cod1EntityGeneration[MAX_GENTITIES],cod1EntityRetired[MAX_GENTITIES];
static unsigned cod1ScriptReservation[MAX_GENTITIES];
typedef struct {
 GscEntityRef owner;
 uint64_t serial;
 int activation,alive,dataInitialized,nativeDataInitialized,initialized,modelBusy,modelMethodBusy;
 unsigned sentientIndex;
 struct {cod1ActorNativeEntityDefaults_t entity;} nativeData;
 struct {int linked,busy;} spatial;
 struct {int busy;} dobj;
 struct {int active;float standingTop;} motion;
 cod1ActorLocalDefaults_t defaults;
 cod1ActorTurretMount_t turretMount;
 int damageStateUnavailable,damageLocation230,damageTaken21c;
 uint64_t damageWorldEpoch;
 struct {GscEntityRef owner;uint64_t serial;} damageAttacker;
 struct {int top,stack[6],command_count;struct {int operation,state;} commands[2];} critical;
} cod1ActorRecord_t;
typedef struct {
 GscEntityRef owner;uint64_t serial;int activation;unsigned kind,actorIndex;
 struct {unsigned team;} defaults;
} cod1SentientRecord_t;
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
static cod1SentientRecord_t cod1Sentients[COD1_SENTIENT_CAPACITY];
static unsigned cod1ActorByEntity[MAX_GENTITIES],cod1SentientByEntity[MAX_GENTITIES];
enum {ACTOR=MAX_CLIENTS+1, MODEL=ACTOR+1, INDEX=3, MIND=7};
static int ActorMapAvailable(void){return cod1EntityActive;}
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int G_Cod1VehicleBodyPublished(const GscEntityRef*r){return 0;}
enum { COD1_CRITICAL_STATE=8 };
static GscTreeModel vehicle;
static int G_Cod1VehicleScriptSnapshot(const GscEntityRef*r,GscTreeModel*out,float*speed){
 assert(!speed);
 if(!vehicle.key.lease||r->epoch!=vehicle.key.epoch||
    r->slot!=vehicle.key.slot||r->generation!=vehicle.key.generation)return 0;
 *out=vehicle;return 1;
}
qboolean G_Cod1MapEntities(void){return g_cod1MapEntities;}
void Q_strncpyz(char*d,const char*s,int n){assert(n>0&&strlen(s)<(size_t)n);strcpy_s(d,n,s);}
uint64_t G_Cod1EntityMapEpoch(void){return cod1EntityEpoch;}
void G_Cod1TriggerMultipleTouch(gentity_t*a,gentity_t*b,trace_t*t){assert(0);}
void G_Cod1TriggerUse(gentity_t*a,gentity_t*b,gentity_t*c){assert(0);}
void G_FreeEntity(gentity_t*a){assert(0);}
int G_Cod1TriggerUseEligible(const gentity_t*e){return 0;}
int G_Cod1PathTriggerHurtCurrent(const GscEntityRef*r){return 0;}
int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef*r,uint64_t serial){return 0;}
void CalcMuzzlePointForActivate(gentity_t*e,vec3_t x,vec3_t y,vec3_t z,vec3_t out){assert(0);}
@OWNERS@
static int ActorOwnerAllowed(const GscEntityRef*r,int player){
 return !player&&r->slot>=MAX_CLIENTS&&!g_entities[r->slot].client&&
        !cod1ActorByEntity[r->slot]&&!cod1SentientByEntity[r->slot];
}
static int EntityLinkCapable(const GscEntityRef*r){return 1;}
static int ScriptMotionParent(const GscEntityRef*r){return 0;}
static int PlayerNativePlayer(const GscEntityRef*r){
 return !r->slot&&EntityValidate(NULL,r)&&g_entities->client;
}
static gentity_t *localOwner;
#define G_Cod1CompletedLocalPlayer() localOwner
@FREEZE@
@SPATIAL@
static clipHandle_t SV_ClipHandleForEntity(const sharedEntity_t*e){
 assert(e->r.linked&&e->r.bmodel);return e->s.modelindex;
}
void CM_TransformedBoxTrace(trace_t*,const vec3_t,const vec3_t,const vec3_t,const vec3_t,
                             clipHandle_t,int,const vec3_t,const vec3_t,int);
@CONTACT@
static GscSpatialNativeRequest request;
static GscSpatialNativeResult reply;
static int calls,visits,fault,expectedShape,tests,modelQueries;
static gclient_t client;
int trap_Cod1InlineBrushModel(int model){
 assert(!modelQueries++&&model==3&&!calls&&visits==1&&expectedShape==1);
 switch(fault){
  case 67:return 0;
  case 68:return -1;
  case 69:++cod1EntityGeneration[MODEL];break;
  case 70:g_entities[MODEL].r.currentAngles[PITCH]+=1;break;
  case 71:++g_entities[MODEL].s.modelindex;break;
  case 72:++client.ps.origin[0];break;
  case 73:++request.now_ms;break;
  case 74:++cod1EntityGeneration[0];break;
 }
 return 1;
}
static int current(void*ctx){
 assert(ctx==&request);visits++;
 if(fault==1&&visits==1)return 0;
 if(fault==2&&visits==2)return 0;
 if(fault==3&&visits==1)++cod1EntityGeneration[MODEL];
 if(fault==4&&visits==2)++cod1Actors[INDEX].serial;
 return 1;
}
static int invoke(void){
 const GscSpatialNativeHost*h=G_Cod1SpatialNativeHost();
 char error[160]={0};
 int ok=h->invoke(NULL,&request,&reply,error,sizeof(error),current,&request);
 if(!ok&&!fault)fprintf(stderr,"isTouching refused before publication: %s\n",error);
 return ok;
}
static void death(void){
 cod1ActorRecord_t*a=cod1Actors+INDEX;
 a->alive=0;a->damageWorldEpoch=a->owner.epoch;
 a->damageLocation230=1;a->damageTaken21c=100;
 a->turretMount.currentStack[0]=4;
 a->critical.stack[0]=6;a->critical.command_count=1;
 a->critical.commands[0].operation=1;a->critical.commands[0].state=6;
 a->nativeData.entity.health=g_entities[ACTOR].health=0;
}
static int query(const vec3_t lo,const vec3_t hi,const gentity_t*e,int capsule){
 cod1ActorRecord_t*a=cod1Actors+INDEX;
 gentity_t*actor=g_entities+ACTOR;
 const gentity_t*source=g_entities->client?g_entities:actor;
 const float*origin=source->client?source->client->ps.origin:source->r.currentOrigin;
 int hit;
 assert(calls++==0&&e==g_entities+MODEL&&capsule==expectedShape);
 for(int i=0;i<3;i++){
  assert(lo[i]==origin[i]+source->r.mins[i]);
  assert(hi[i]==origin[i]+source->r.maxs[i]);
 }
 hit=SV_EntityContact(lo,hi,(const sharedEntity_t*)e,capsule);
 switch(fault){
 case 5:++cod1EntityGeneration[ACTOR];break;
 case 6:++cod1EntityGeneration[MODEL];break;
 case 7:++a->serial;++cod1Sentients[MIND].serial;break;
 case 8:a->nativeData.entity.nativeServerFlags^=COD1_SPATIAL_NATIVE_CAPSULE_FLAG;break;
 case 9:++actor->r.currentOrigin[1];++a->nativeData.entity.origin[1];break;
 case 10:++actor->r.maxs[2];++a->nativeData.entity.maxs[2];break;
 case 11:++g_entities[MODEL].r.currentAngles[1];break;
 case 12:++cod1PathEntities[MODEL].entity.generation;break;
 case 13:++cod1EntityEpoch;break;
 case 14:++level.time;break;
 case 15:++request.now_ms;break;
 case 16:((float*)lo)[1]+=1;break;
 case 17:((float*)hi)[2]+=1;break;
 case 18:return 2;
 case 19:return -1;
 case 20:assert(!invoke());break;
 case 21:death();break;
 case 22:cod1Sentients[MIND].defaults.team=4;break;
 case 23:a->spatial.linked=0;break;
 case 24:++cod1SentientByEntity[ACTOR];break;
 case 25:a->dobj.busy=1;break;
 case 26:cod1EntityRetired[ACTOR]=1;break;
 case 27:++g_entities[MODEL].r.currentOrigin[0];break;
 case 28:++g_entities[MODEL].r.mins[1];break;
 case 29:cod1EntityReady=0;break;
 case 30:level.restarted=1;break;
 case 31:++a->nativeData.entity.nativeContents;break;
 case 60:++cod1Spawners[ACTOR].intakeIdentity;break;
 case 61:++cod1Spawners[ACTOR].snapshot.origin[2];break;
 case 62:++cod1Spawners[ACTOR].snapshot.team;break;
 case 63:++cod1Spawners[ACTOR].snapshot.entity.generation;break;
 case 64:actor->r.linked=qtrue;break;
 case 65:cod1ActorByEntity[ACTOR]=INDEX+1;break;
 case 80:++vehicle.key.lease;break;
 case 81:++vehicle.topology;break;
 case 82:++vehicle.revision;break;
 case 83:vehicle.key.lease=0;break;
 }
 return hit;
}
qboolean trap_EntityContact(const vec3_t lo,const vec3_t hi,const gentity_t*e){
 return (qboolean)query(lo,hi,e,0);
}
qboolean trap_EntityContactCapsule(const vec3_t lo,const vec3_t hi,const gentity_t*e){
 return (qboolean)query(lo,hi,e,1);
}
static void setup(int reverse,int capsule,int channels,float x,float y){
 cod1ActorRecord_t*a=cod1Actors+INDEX;
 cod1ActorNativeEntityDefaults_t*d=&a->nativeData.entity;
 cod1SentientRecord_t*s=cod1Sentients+MIND;
 gentity_t*e=g_entities+ACTOR,*b=g_entities+MODEL;
 C1PathEntityRecord*r=cod1PathEntities+MODEL;
 GscEntityRef body={19,ACTOR,6},model={19,MODEL,8};
  calls=visits=fault=modelQueries=0;expectedShape=capsule;
 memset(&reply,0xa5,sizeof(reply));memset(&request,0,sizeof(request));
 request.receiver=reverse?model:body;request.other=reverse?body:model;
 request.now_ms=3150;request.kind=GSC_SPATIAL_IS_TOUCHING;
 memset(g_entities,0,sizeof(*g_entities)*(MODEL+1));
 memset(a,0,sizeof(*a));memset(s,0,sizeof(*s));memset(r,0,sizeof(*r));
 cod1EntityReady=1;cod1EntityEpoch=19;
 level.num_entities=MODEL+1;level.time=17050;level.restarted=0;
 g_gametype.integer=GT_SINGLE_PLAYER;
 cod1EntityGeneration[ACTOR]=6;cod1EntityGeneration[MODEL]=8;cod1EntityRetired[ACTOR]=0;
 e->s.number=ACTOR;b->s.number=MODEL;e->inuse=b->inuse=qtrue;
 e->r.linked=b->r.linked=b->r.bmodel=qtrue;
 b->model="*3";b->s.modelindex=3;b->classname="trigger_multiple";
 b->r.svFlags=SVF_NOCLIENT;b->s.eType=ET_INVISIBLE;
 b->spawnflags=channels;b->r.contents=(int)G_Cod1TriggerMultipleContents(channels);
 if(!(channels&8))b->touch=G_Cod1TriggerMultipleTouch;
 VectorSet(b->r.currentOrigin,100.25f,-300.5f,20);
 VectorSet(b->r.mins,-20,-20,-20);VectorSet(b->r.maxs,20,20,60);
 r->present=r->zeroAngles=1;r->birth=3;r->kind=2;r->model=3;
 strcpy_s(r->modelName,sizeof(r->modelName),b->model);r->entity=model;
 r->nativeContents=b->r.contents;r->shape=b->r;r->spawnflags=channels;
 assert(G_Cod1PathTriggerRole(&model)==2);
 cod1ActorByEntity[ACTOR]=INDEX+1;cod1SentientByEntity[ACTOR]=MIND+1;
 a->owner=s->owner=body;a->serial=s->serial=933;
 a->sentientIndex=MIND;s->actorIndex=INDEX;s->kind=COD1_ACTOR_LEASE_ACTOR;s->defaults.team=1;
 a->alive=a->nativeDataInitialized=a->dataInitialized=a->spatial.linked=1;
 d->health=e->health=100;d->nativeKind=11;
 d->nativeServerFlags=8|(capsule?COD1_SPATIAL_NATIVE_CAPSULE_FLAG:0);
 e->r.svFlags=SVF_NOCLIENT|(capsule?0:SVF_CAPSULE);
 VectorSet(d->origin,b->r.currentOrigin[0]+x,b->r.currentOrigin[1]+y,20.125f);
 VectorSet(d->mins,-15,-15,0);VectorSet(d->maxs,15,15,72);
 VectorCopy(d->origin,e->r.currentOrigin);VectorCopy(d->mins,e->r.mins);VectorCopy(d->maxs,e->r.maxs);
}
static void expect(int value){
 GscSpatialNativeResult before=reply,expected={0};
 int ok=invoke();tests++;
 if(value<0){
  if(ok||memcmp(&reply,&before,sizeof(reply))){fprintf(stderr,"unexpected publication, fault %d\n",fault);exit(3);}
 }else{
  expected.kind=GSC_SPATIAL_RESULT_INT;expected.value=value;
  if(!ok||memcmp(&reply,&expected,sizeof(reply))||calls!=1||visits!=2+modelQueries){
   fprintf(stderr,"case %d: wanted %d, got %d,%d, calls %d, leases %d\n",tests,value,ok,reply.value,calls,visits);exit(2);
  }
 }
 assert(!cod1SpatialNativeBusy);
}
static void vehicleHull(int reverse,int channels,float offset){
 gentity_t*e=g_entities+ACTOR;
 setup(reverse,0,channels,offset,offset);
 cod1ActorByEntity[ACTOR]=cod1SentientByEntity[ACTOR]=0;
 e->classname="script_vehicle";e->r.contents=0x2080;e->r.svFlags=0;
 VectorSet(e->r.mins,-42,-26,-12);VectorSet(e->r.maxs,42,26,48);
 vehicle.key.epoch=19;vehicle.key.slot=ACTOR;vehicle.key.generation=6;
 vehicle.key.lease=341;vehicle.topology=13;vehicle.revision=7;
}
static void spawnerPoint(int reverse,int channels,float offset){
 gentity_t*e=g_entities+ACTOR;
 cod1SpawnerRecord_t*row=cod1Spawners+ACTOR;
 setup(reverse,0,channels,offset,offset);
 cod1ActorByEntity[ACTOR]=cod1SentientByEntity[ACTOR]=0;
 e->classname="actor_axis_soldier";e->spawnflags=1;
 e->r.svFlags=SVF_USE_CURRENT_ORIGIN|SVF_NOCLIENT;e->r.linked=qfalse;
 VectorClear(e->r.mins);VectorClear(e->r.maxs);
 cod1SpawnerEpoch=cod1EntityEpoch;
 memset(row,0,sizeof(*row));row->intakeIdentity=2;
 row->snapshot.entity=reverse?request.other:request.receiver;row->snapshot.team=1;
 VectorCopy(e->r.currentOrigin,row->snapshot.origin);
 assert(G_Cod1SpawnerIntakeIdentity(&row->snapshot.entity)==2);
}
static void playerTouch(int reverse,float pos,float pitch,float roll){
 gentity_t*e=g_entities+ACTOR;
 setup(reverse,1,0,pos,pos);
 *g_entities=*e;g_entities->s.number=0;g_entities->client=&client;
 cod1EntityGeneration[0]=6;
 VectorCopy(e->r.currentOrigin,client.ps.origin);VectorClear(g_entities->r.currentOrigin);
 (reverse?&request.other:&request.receiver)->slot=0;
 VectorSet(g_entities[MODEL].r.currentAngles,pitch,0,roll);
}
int main(void){
 gentity_t*e=g_entities+ACTOR,*b=g_entities+MODEL;
 cod1ActorRecord_t*a=cod1Actors+INDEX;
 cod1ActorNativeEntityDefaults_t*d=&a->nativeData.entity;
 C1PathEntityRecord*r=cod1PathEntities+MODEL;
 for(int reverse=0;reverse<2;reverse++){
  for(int channels=0;channels<=31;channels++){
   spawnerPoint(reverse,channels,-1);expect(1);
   spawnerPoint(reverse,channels,1);expect(0);
  }
  for(int i=60;i<=65;i++){
   spawnerPoint(reverse,0,-1);fault=i;expect(-1);assert(calls==1);
  }
#define BAD_SPAWNER(edit) do{spawnerPoint(reverse,0,-1);fault=66;edit;expect(-1);assert(!calls);}while(0)
  BAD_SPAWNER(cod1Spawners[ACTOR].intakeIdentity=0);
  BAD_SPAWNER(++cod1SpawnerEpoch);
  BAD_SPAWNER(++cod1Spawners[ACTOR].snapshot.origin[2]);
  BAD_SPAWNER(e->r.maxs[2]=1);
  BAD_SPAWNER(e->r.svFlags|=SVF_CAPSULE);
  BAD_SPAWNER(e->r.contents=CONTENTS_BODY);
  BAD_SPAWNER(e->r.linked=qtrue);
  BAD_SPAWNER(cod1SentientByEntity[ACTOR]=MIND+1);
  BAD_SPAWNER(r->present=0);
#undef BAD_SPAWNER
 }
 memset(cod1Spawners+ACTOR,0,sizeof(cod1Spawners[ACTOR]));
 for(int reverse=0;reverse<2;reverse++){
  const int faults[]={5,6,9,10,11,12,13,14,15,16,17,18,19,20,24,26,27,28,29,30,80,81,82,83};
  for(int channels=0;channels<=31;channels++){
   vehicleHull(reverse,channels,8);expect(1);
   vehicleHull(reverse,channels,100);expect(0);
  }
  for(unsigned i=0;i<sizeof(faults)/sizeof(*faults);i++){
   vehicleHull(reverse,16,8);fault=faults[i];expect(-1);assert(calls==1);
  }
#define BAD_VEHICLE(edit) do{vehicleHull(reverse,16,8);edit;expect(-1);assert(!calls);}while(0)
  BAD_VEHICLE(vehicle.key.lease=0);
  BAD_VEHICLE(++vehicle.key.generation);
  BAD_VEHICLE(e->classname="script_vehicle_corpse");
  BAD_VEHICLE(e->r.svFlags=SVF_CAPSULE);
  BAD_VEHICLE(e->r.linked=qfalse);
  BAD_VEHICLE(e->r.maxs[2]=e->r.mins[2]);
  BAD_VEHICLE(e->r.currentOrigin[1]=NAN);
  BAD_VEHICLE(cod1SentientByEntity[ACTOR]=MIND+1);
  BAD_VEHICLE(r->present=0);
#undef BAD_VEHICLE
 }
 memset(&vehicle,0,sizeof(vehicle));
 for(int reverse=0;reverse<2;reverse++){
  setup(reverse,0,0,-1,-1);
  cod1ActorByEntity[ACTOR]=cod1SentientByEntity[ACTOR]=0;
  e->classname="script_origin";e->r.svFlags=0;
  VectorClear(e->r.mins);VectorClear(e->r.maxs);expect(1);
  playerTouch(reverse,-1,0,0);expect(1);assert(!modelQueries);
  for(int stance=0;stance<3;stance++){
   pmove_t move={0};
   playerTouch(reverse,-1,0,0);
   move.ps=&client.ps;
   localOwner=g_entities;
   g_entities->r.maxs[2]=stance==0?46:stance==1?26:6;
   move.ps->pm_type=PM_NORMAL;G_Cod1FrozenBounds(&move,g_entities);
   assert(!move.mins[2]&&!move.maxs[2]);
   move.ps->pm_type=PM_FREEZE;
   localOwner=NULL;G_Cod1FrozenBounds(&move,g_entities);
   assert(!move.mins[2]&&!move.maxs[2]);
   localOwner=g_entities;g_entities->r.linked=qfalse;G_Cod1FrozenBounds(&move,g_entities);
   assert(!move.mins[2]&&!move.maxs[2]);g_entities->r.linked=qtrue;
   G_Cod1FrozenBounds(&move,g_entities);
   assert(!memcmp(move.mins,g_entities->r.mins,12)&&!memcmp(move.maxs,g_entities->r.maxs,12));
   VectorCopy(move.mins,g_entities->r.mins);VectorCopy(move.maxs,g_entities->r.maxs);
   expect(1);assert(!modelQueries);
   move.ps->pm_type=PM_NORMAL;
  }
  playerTouch(reverse,-1,360,1.34e-12f);expect(1);assert(modelQueries==1);
  playerTouch(reverse,120,-32,41);expect(0);assert(modelQueries==1);
  playerTouch(reverse,-1,0,21);expect(1);assert(modelQueries==1);
  for(int i=67;i<=74;i++){
   playerTouch(reverse,-1,15,0);fault=i;expect(-1);assert(modelQueries==1&&!calls);
  }
  playerTouch(reverse,-1,15,0);fault=2;expect(-1);assert(modelQueries==1&&!calls);
  playerTouch(reverse,-1,15,0);fault=11;expect(-1);assert(modelQueries==1&&calls==1);
  playerTouch(reverse,-1,15,0);fault=75;g_entities->r.maxs[2]=0;expect(-1);assert(!modelQueries&&!calls);
  playerTouch(reverse,-1,15,0);fault=76;b->r.currentAngles[ROLL]=NAN;expect(-1);assert(!modelQueries&&!calls);
 }
 for(int reverse=0;reverse<2;reverse++)for(int capsule=0;capsule<2;capsule++){
  for(int flags=0;flags<=31;flags++){
   setup(reverse,capsule,flags,0,0);expect(1);
   setup(reverse,capsule,flags,14,14);expect(!capsule);
   setup(reverse,capsule,flags,19,19);expect(0);
   setup(reverse,capsule,flags,36,0);expect(0);
  }
  setup(reverse,capsule,0,19,19);b->r.currentAngles[YAW]=90;expect(1);
  setup(reverse,capsule,0,-10,-10);death();expect(1);
  setup(reverse,capsule,0,0,0);r->present=0;b->classname="script_brushmodel";
  b->s.eType=ET_MOVER;b->s.solid=SOLID_BMODEL;b->r.contents=CONTENTS_SOLID;expect(1);
  setup(reverse,capsule,0,0,0);b->classname="trigger_once";r->once=1;r->multipleWait=b->wait=-1;expect(1);
  setup(reverse,capsule,0,0,0);r->kind=14;b->classname="trigger_friendlychain";b->target="next";expect(1);
  setup(reverse,capsule,0,0,0);d->origin[2]=e->r.currentOrigin[2]=-25;expect(1);
  setup(reverse,capsule,0,0,0);d->origin[2]=e->r.currentOrigin[2]=-25;
  a->motion.active=1;a->motion.standingTop=72;e->r.maxs[2]=24;expect(0);
  for(int i=1;i<=31;i++){
   setup(reverse,capsule,0,i%2?0:19,i%2?0:19);
   fault=i;expect(-1);assert(calls==(i!=1&&i!=3));
  }
  for(int i=1;i<=27;i++){
   setup(reverse,capsule,0,0,0);fault=31+i;
   switch(i){
   case 1:a->alive=0;break;
   case 2:a->spatial.linked=0;break;
   case 3:e->r.linked=qfalse;break;
   case 4:b->r.linked=qfalse;break;
   case 5:++cod1Sentients[MIND].serial;break;
   case 6:++cod1ActorByEntity[ACTOR];break;
   case 7:++cod1EntityGeneration[MODEL];break;
   case 8:++cod1EntityGeneration[ACTOR];break;
   case 9:r->present=0;break;
   case 10:++r->spawnflags;break;
   case 11:b->r.currentAngles[PITCH]=1;break;
   case 12:r->model=b->s.modelindex=0;r->implicitModel=1;r->modelName[0]=0;b->model=NULL;break;
   case 13:e->r.currentOrigin[0]=d->origin[0]=NAN;break;
   case 14:e->r.maxs[2]=d->maxs[2]=0;break;
   case 15:e->health=0;break;
   case 16:a->spatial.busy=1;break;
   case 17:++d->origin[2];break;
   case 18:++d->mins[0];break;
   case 19:request.other=request.receiver;break;
   case 20:request.receiver.slot=UINT32_MAX;break;
   case 21:e->r.maxs[0]=d->maxs[0]=e->r.currentOrigin[0]=d->origin[0]=FLT_MAX;break;
   case 22:request.now_ms=-1;break;
   case 23:e->r.maxs[0]=d->maxs[0]=FLT_MAX;e->r.mins[0]=d->mins[0]=-FLT_MAX;break;
   case 24:e->r.maxs[0]=d->maxs[0]=FLT_MAX;e->r.mins[0]=d->mins[0]=FLT_MAX*0.75f;break;
   case 25:a->motion.standingTop=72;e->r.maxs[2]=24;break;
   case 26:a->motion.active=1;a->motion.standingTop=70;e->r.maxs[2]=24;break;
   case 27:++r->entity.generation;break;
   }
   expect(-1);assert(!calls);
  }
 }
 setup(0,0,0,0,0);e->r.mins[1]=d->mins[1]=-10;expect(1);
 setup(1,1,0,0,0);e->r.mins[1]=d->mins[1]=-10;fault=59;expect(-1);assert(!calls);
 printf("PASS %d isTouching cases, actor/brush orders, box/capsule, sloped plane, leases, player, spawner and point\n",tests);
 return 0;
}
"""

# Retain the port's transform, support offsets and stationary plane test.
# Replace world/model lookup and the native v59 solver with one synthetic
# stationary brush clipped by x*0.6+y*0.8 <= 0. Check the actual trap selection separately.
TRACE = r"""
#include <assert.h>
#include <string.h>
#include "q_shared.h"
#include "cm_local.h"
vec3_t vec3_origin={0};
@MATH@
@BRUSH@
@TRACE_HEAD@
 cbrush_t brush={0};
 cbrushside_t sides[7]={0};
 cplane_t plane={0};
 assert(model==3&&brushmask==-1&&!geometryOnly&&!nativeRaw);
 assert(sphere&&capsule==sphere->use&&VectorCompare(start,end));
 memset(&tw,0,sizeof(tw));tw.trace.fraction=1;
@OFFSETS@
 VectorSet(brush.bounds[0],-20,-20,-20);VectorSet(brush.bounds[1],20,20,60);
 brush.numsides=7;brush.contents=CONTENTS_TRIGGER;brush.sides=sides;
 VectorSet(plane.normal,0.6f,0.8f,0);sides[6].plane=&plane;
 CM_TestBoxInBrush(&tw,&brush,!capsule&&!tw.maxOffset);
 *results=tw.trace;
}
@TRANSFORM@
"""


def source(path):
    p = PORT / path
    return (p if p.exists() else SRC / path).read_text(encoding="utf-8")


def function(text, signature):
    start = text.index(signature)
    return text[start:text.index("\n}", start) + 2]


def sources():
    host = source("game/gsc_host/g_cod1_entity_host.c")
    actor = source("game/gsc_host/g_cod1_actor_registry.inc")
    path = source("game/g_cod1_path_entity_registry.inc")
    spawners = source("game/g_cod1_spawner_registry.inc")
    owners = [
        function(host, "static void EntityError( char *error"),
        function(host, "int G_Cod1EntitySameAllocation( const"),
        function(host, "static int EntityValidate( void *user"),
        spawners[spawners.index("typedef struct {"):spawners.index("static void Cod1SpawnerSpanInclude(")],
        "static uint64_t cod1SpawnerEpoch;",
        function(spawners, "static int Cod1SpawnerOverlap("),
        function(spawners, "static int Cod1SpawnerError("),
        function(spawners, "static int Cod1SpawnerMapCurrent("),
        function(spawners, "static const cod1SpawnerRecord_t *Cod1SpawnerFind("),
        function(spawners, "int G_Cod1SpawnerRead("),
        function(spawners, "uint64_t G_Cod1SpawnerIntakeIdentity("),
        function(host, "static int EntityControlInlineModel("),
        function(host, "static int EntityVisibilityEligible("),
        function(host, "static int EntityTriggerOriginEligible("),
        function(actor, "static int ActorLeaseRecordsValid("),
        function(actor, "static int ActorLeaseValid( const"),
        function(actor, "static int ActorDeathLifetime(const cod1ActorRecord_t*a){"),
        function(source("game/gsc_host/g_cod1_actor_goal.inc"), "static int ActorClockLease("),
        function(source("game/g_trigger.c"), "uint32_t G_Cod1TriggerMultipleContents("),
        path[path.index("typedef struct {"):path.index("static int Cod1PathProjectionActive(")],
        function(path, "static int Cod1MultipleBound("),
        path[path.index("static int Cod1TriggerRole("):path.index("int G_Cod1PathTriggerRelink(")],
    ]
    spatial = source("game/gsc_host/g_cod1_spatial_natives.inc")
    contact = function(source("server/sv_game.c"), "qboolean    SV_EntityContact(")
    test = HOST.replace("@OWNERS@", "\n".join(owners)).replace("@CONTACT@", contact)
    test = test.replace("@SPATIAL@", spatial)
    test = test.replace("@FREEZE@", function(source("game/g_active.c"), "static void G_Cod1FrozenBounds("))
    cm = source("qcommon/cm_trace.c")
    math = source("game/q_math.c")
    helpers = [function(math, name) for name in
               ("int VectorCompare(", "void VectorInverse(", "void AngleVectors(")]
    helpers.extend(function(cm, name) for name in
                   ("void RotatePoint(", "void TransposeMatrix(", "void CreateRotationMatrix("))
    trace = TRACE.replace("@MATH@", "\n".join(helpers))
    trace = trace.replace("@BRUSH@", function(cm, "static void CM_TestBoxInBrush("))
    start = cm.index("static void CM_TraceInternal(")
    trace = trace.replace("@TRACE_HEAD@", cm[start:cm.index("cmodel_t", start)])
    bounds = cm[cm.index("// adjust so that mins", start):cm.index("/* CoD1 world point traces", start)]
    trace = trace.replace("@OFFSETS@", bounds)
    trace = trace.replace("@TRANSFORM@", function(cm, "static void CM_TransformedBoxTraceInternal(")
                          + "\n" + function(cm, "void CM_TransformedBoxTrace("))
    return test, trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    includes = ["/I" + str(tree / folder) for tree in (PORT, SRC)
                for folder in ("game", "game/gsc_host", "game/cod1_gsc", "qcommon")]
    host, trace = sources()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "host.c").write_text(host, encoding="utf-8")
        (path / "trace.c").write_text(trace, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise",
                        *flags, *includes, "host.c", "trace.c", "/link", "/incremental:no"],
                       check=True, cwd=path)
        subprocess.run([path / "host.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
