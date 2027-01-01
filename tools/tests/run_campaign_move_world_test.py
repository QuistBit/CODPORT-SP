"""Exercise physical rows for navigation, including live script weapons."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
FIXTURE = r"""
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <stdio.h>
#include <stddef.h>
#include "bg_cod1_script_entity.h"
#include "../qcommon/cod1_exact_bytes_r242.h"
#define MAX_GENTITIES 2
#define MAX_CLIENTS 2
#define MAX_QPATH 64
#define IT_HEALTH 5
#define MAX_ITEMS 3
#define MAX_MODELS 256
#define bg_numItems 3
#define IT_WEAPON 1
typedef struct {int giType;const char *classname;} gitem_t;
static gitem_t bg_itemlist[3];
#define Cod1WeaponMaskCurrent(slot) 0
#define CON_CONNECTED 1
#define CONTENTS_BODY 0x02000000
#define CONTENTS_CORPSE 0x04000000
#define ET_GENERAL 0
#define ET_CAMERA 15
#define SVF_BOT 8
#define SVF_CASTAI 16
#define ET_ITEM 2
#define ET_MISSILE 3
#define PM_DEAD 3
#define CONTENTS_SOLID 1
#define ET_MOVER 4
#define ET_INVISIBLE 10
#define SVF_NOCLIENT 1

/* Match the live x86 state and the adjacent collision fields. */
typedef struct {int number,eType,modelindex,modelindex2;unsigned char head[288];
 int cod1TurretTick,density,eFlags,solid;unsigned char tail[808];} entityState_t;
typedef struct {int linked,linkcount,svFlags,singleClient,bmodel;float mins[3],maxs[3];int contents;
 float absmin[3],absmax[3],currentOrigin[3],currentAngles[3];int ownerNum,eventTime;} entityShared_t;
typedef struct {struct {int clientNum,pm_type;} ps;struct {int connected;}pers;} gclient_t;
typedef struct {entityState_t s;entityShared_t r;int inuse,spawnflags,health,cod1DroppedAmmo;float wait,random;
 gclient_t*client;const char *classname,*model,*target;int nextthink;void(*touch)(void),(*use)(void),(*think)(void),(*die)(void);
 int neverFree,freeAfterEvent,aiCharacter,takedamage;gitem_t *item;void *tagParent;const char *targetname;
 struct {int scriptEventIndex;} scriptStatus,scriptStatusCurrent;
 int numScriptEvents;void *scriptEvents;} gentity_t;
typedef struct {unsigned slot,generation,epoch;} GscEntityRef;
typedef struct {int linked;unsigned contents,flags;} cod1ActorPathView_t;
typedef struct {int completion;} cod1PlayerLifetime_t;
typedef struct {GscEntityRef entity;int present,kind,projected,model,spawnflags,birth,flags;unsigned nativeContents;float multipleWait,multipleRandom;
 int once,implicitModel;entityShared_t shape;const char*modelName;uint64_t spawnerIntake;} C1PathEntityRecord;
static gentity_t g_entities[2];
static C1PathEntityRecord cod1PathEntities[2];
static gclient_t g_clients[2];
static struct {int maxclients,time,restarted,spawning,num_entities;gclient_t*clients;}level;
static int current,reciprocal,itemLive,vehicle,loop;
static unsigned capturedGeneration=2;
static unsigned navigationRole[2],spanVisit,spanFault;
#define CONTENTS_ITEM 256
#define CONTENTS_TRIGGER 0x40000000
typedef struct {uint64_t selection,serial,registry;int index;} C1CWItem;
static C1CWItem G_Cod1ContactItemValue(GscEntityRef ref){
 C1CWItem item={0};
 if(itemLive&&ref.slot==1){item.selection=3;item.serial=itemLive;}
 return item;
}
static int Cod1PathVehicle(const GscEntityRef*q){return q->slot==1?vehicle:0;}
static void G_Cod1TriggerMultipleTouch(void){}
static void G_FreeEntity(void){}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*out){
 if(spanFault&&e==g_entities+1&&++spanVisit==spanFault)g_entities[spanFault-1].s.eFlags^=8;
 out->slot=(unsigned)(e-g_entities);if(loop){out->generation=capturedGeneration;out->epoch=3;}return e->inuse;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*q){return current&&q&&q->slot<2;}
#include "channels.inc"
#define MAX_STRING_CHARS 64
#define CS_MODELS 1
typedef struct {unsigned type;int integer;float number;char string[64];} GscStringCastValue;
typedef struct {int version;} GscMapExecutionCertificate;
static struct {GscMapExecutionCertificate map_certificate;} cod1ActorPrefixHost={{1}};
static int checks,fault,fields;
static int checkMap(GscMapExecutionCertificate*map){
 ++checks;
 if(fault==1&&checks==2)g_entities[1].spawnflags^=8;
 if(fault==7&&checks==2)g_entities[1].wait=3;
 if(fault==8&&checks==2)g_entities[1].random=3;
 if(fault==6&&checks==2)current=0;
 if(fault==2&&checks==2)cod1PathEntities[1].entity.generation++;
 return fault!=3&&map->version==1;
}
#define Cod1CampaignFieldCurrent(map) checkMap(map)
static int validate(void*p,const GscEntityRef*q){return fault!=4&&q->slot==1;}
static struct {int(*validate)(void*,const GscEntityRef*);} host={validate};
#define G_Cod1EntityHost() (&host)
#define G_Cod1ScriptBlastNonActor(e) (fault!=5)
#define Cod1CampaignInlineOwner(q,e) 0
#define G_Cod1EntityReadModelField(a,b,c,d) 0
#define Cod1AiOverlap(p,n,q,m) ((p)==(const void*)(q)&&(n)&&(m))
#define Cod1PathEntityOverlap(p,n) 0
#define Cod1ActorPrefixPrivate(p,n) 0
#define Cod1AiPrivate(p,n) 0
#define G_Cod1EntityStorageProtected(p,n) ((p)==(const void*)(g_entities+1))
#define trap_GetConfigstring(i,t,n) assert(0)
static uint64_t intake,testActorId;
#define G_Cod1SpawnerIntakeIdentity(q) (intake)
#define G_Cod1ActorPresenceRead(q,p,e,n) ((*(p)=testActorId),1)
#define Cod1CampaignPlayerHealthName(...) NULL
#define G_Cod1PlayerHealthFieldRead(...) 0
#define G_Cod1EntityReadClassnameField(...) 0
#define G_Cod1SpawnerCountRead(...) 0
#define Cod1CampaignVehicleField(...) 0
#define G_Cod1ActorReadMapModelField(...) 0
#define G_Cod1ActorReadMapPoseField(...) 0
#define G_Cod1ActorReadRuntimeField(...) 0
static int fallback;
static int reject(void*u,const GscEntityRef*q,const char*n,GscStringCastValue*v,char*msg,size_t cap){
 ++fallback;return 0;
}
static struct {int(*read)(void*,const GscEntityRef*,const char*,GscStringCastValue*,char*,size_t);} others={reject};
#define G_Cod1ActorTrainingFieldHost() (&others)
#define Q_stricmp _stricmp
#include "fields.inc"
static int reads,rejects;
static void timing(const char*name,float number,int expected){
 GscStringCastValue out,before;
 GscEntityRef ref={1,2,3};
 checks=fallback=0;
 memset(&out,0x55,sizeof(out));before=out;
 assert(Cod1CampaignFieldRead(NULL,&ref,name,&out,NULL,0)==expected);
 assert(!cod1MapModelReading&&!fallback);
 if(expected){
  GscStringCastValue want={0};want.type=4;want.number=number;
  assert(checks==2&&!memcmp(&want,&out,sizeof(want)));++reads;
 }else{assert(!memcmp(&out,&before,sizeof(out)));++rejects;}
}
static void triggerTime(void){
 C1PathEntityRecord*r=cod1PathEntities+1;
 gentity_t*e=g_entities+1;
 GscEntityRef saved=r->entity;
 float w=e->wait,v=e->random;
 int i;
 r->present=1;r->birth=3;r->entity=(GscEntityRef){1,2,3};
 timing("Wait",w,1);timing("RANDOM",v,1);
 if(!r->once&&r->kind==2){
  r->multipleWait=e->wait=.5f;r->multipleRandom=e->random=.125f;
  e->nextthink=123456;
  timing("Wait",.5f,1);timing("wait",.5f,1);timing("Random",.125f,1);
  e->nextthink=0;
  e->wait=.75f;timing("wAiT",0,0);e->wait=.5f;
  e->random=.25f;timing("wait",0,0);e->random=.125f;
  r->multipleWait=e->wait=INFINITY;timing("Wait",0,0);
  r->multipleWait=e->wait=-.25f;timing("WAIT",-.25f,1);
  r->multipleRandom=e->random=INFINITY;timing("random",0,0);
  r->multipleRandom=e->random=-99.5f;timing("random",-99.5f,1);
  r->multipleWait=e->wait=w;r->multipleRandom=e->random=v;
 }
 for(i=1;i<=8;i++){
  fault=i;timing("Wait",0,0);
  current=1;e->wait=w;e->random=v;e->spawnflags=r->spawnflags;r->entity.generation=2;
  timing("Random",0,0);
  current=1;e->wait=w;e->random=v;e->spawnflags=r->spawnflags;r->entity.generation=2;
  fault=0;
 }
 r->present=0;timing("Wait",0,0);r->birth=0;r->entity=saved;
}
static void fieldValue(int kind,int expected){
 GscStringCastValue result,before;
 GscEntityRef ref={1,2,3};
 checks=0;
 memset(&result,0x55,sizeof(result));before=result;
 assert(Cod1MapModelRead(&ref,&result,NULL,0,kind)==expected);
 assert(!cod1MapModelReading);
 if(expected){assert(checks==2&&result.type==5&&result.integer==g_entities[1].spawnflags);++fields;}
 else assert(!memcmp(&before,&result,sizeof(result)));
}
static void flags(int expected){fieldValue(C1_FIELD_TRIGGER_FLAGS,expected);}
static void modelFields(void){
 GscEntityRef ref={1,2,3};
 gentity_t*e=g_entities+1;
 int i,kind;
 memset(e,0,sizeof(*e));current=1;intake=0;
 e->inuse=1;e->classname="script_model";e->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
 kind=Cod1MapFlagKind(&ref,e->classname);assert(kind==C1_FIELD_MODEL_FLAGS);
 assert(Cod1MapFlagKind(&ref,"script_brushmodel")==C1_FIELD_BRUSH_FLAGS);
 assert(Cod1MapFlagKind(&ref,"trigger_once")==C1_FIELD_TRIGGER_FLAGS);
 assert(Cod1MapFlagKind(&ref,"script_origin")==-1);
 intake=7;assert(Cod1MapFlagKind(&ref,"actor_spawner")==C1_FIELD_SPAWNER_FLAGS);intake=0;
 for(i=0;i<256;i++){e->spawnflags=i;fieldValue(kind,1);}
 e->s.modelindex=17;e->spawnflags=-1;fieldValue(kind,1);
 for(i=1;i<=6;i++){
  if(i==2)continue; /* Changes the trigger registry, independent of script models. */
  fault=i;fieldValue(kind,0);fault=0;current=1;
 }
 ++level.restarted;fieldValue(kind,0);--level.restarted;
 e->s.eType=ET_MOVER;fieldValue(kind,0);e->s.eType=ET_GENERAL;
 e->r.bmodel=1;fieldValue(kind,0);e->r.bmodel=0;
 e->r.contents=CONTENTS_BODY;fieldValue(kind,0);e->r.contents=0;
 e->inuse=0;fieldValue(kind,0);e->inuse=1;
 e->s.density=0;fieldValue(kind,0);e->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
 e->classname="script_brushmodel";fieldValue(kind,0);e->classname="script_model";
 assert(!Cod1MapModelRead(&ref,(GscStringCastValue*)e,NULL,0,kind));
 puts("PASS script_model spawnflags, 257 values, class dispatch, live identity and independent model index");
}
static void healthFields(void){
 static const char *names[]={"item_health_small","item_health","item_health_large"};
 C1PathEntityRecord*r=cod1PathEntities+1;
 C1HealthMask*h=cod1HealthMasks+1;
 gentity_t*e=g_entities+1;
 int i,j,kind;
 current=1;intake=0;memset(r,0,sizeof(*r));
 r->entity=(GscEntityRef){1,2,3};r->present=1;r->birth=3;r->kind=8;
 for(i=0;i<3;i++)for(j=0;j<2;j++){
  memset(e,0,sizeof(*e));memset(h,0,sizeof(*h));
  e->inuse=1;e->s.eType=j?ET_ITEM:ET_GENERAL;e->spawnflags=j;
  e->classname=names[i];e->model=Cod1HealthModel(e->classname);e->item=bg_itemlist+1;
  e->item->giType=IT_HEALTH;e->item->classname=e->classname;
  h->phase=j?4:2;h->itemIndex=1;h->item=*e->item;h->snapshot=*e;
  memcpy(h->classText,e->classname,strlen(e->classname)+1);
  memcpy(h->modelText,e->model,strlen(e->model)+1);
  kind=Cod1MapFlagKind(&r->entity,e->classname);
  assert(kind==C1_FIELD_HEALTH_FLAGS);fieldValue(kind,1);
  r->kind=9;fieldValue(kind,0);r->kind=8;
  --r->birth;fieldValue(kind,0);++r->birth;
  r->present=0;fieldValue(kind,0);r->present=1;
  ++r->entity.generation;fieldValue(kind,0);--r->entity.generation;
  ++h->phase;fieldValue(kind,0);--h->phase;
  e->item->giType=IT_WEAPON;fieldValue(kind,0);e->item->giType=IT_HEALTH;
  ++e->spawnflags;fieldValue(kind,0);--e->spawnflags;
  e->item=bg_itemlist+2;fieldValue(kind,0);e->item=bg_itemlist+1;
  fault=2;fieldValue(kind,0);fault=0;--r->entity.generation;
  fieldValue(kind,1);
 }
 puts("PASS BSP aid kit flags, 3 sizes, pending and spawned, 54 invalid owners or snapshots");
}
static void spawnerFields(void){
 C1PathEntityRecord*r=cod1PathEntities+1;
 gentity_t*e=g_entities+1;
 int i;
 memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));current=1;
 r->kind=11;r->birth=3;r->present=1;r->entity=(GscEntityRef){1,2,3};
 e->inuse=1;e->classname="actor_spawner";
 r->spawnerIntake=intake=UINT64_C(0x100000005);
 for(i=0;i<256;i++){
  e->spawnflags=1|(i<<1);fieldValue(C1_FIELD_SPAWNER_FLAGS,1);
 }
 e->spawnflags=-1;fieldValue(C1_FIELD_SPAWNER_FLAGS,1);
 intake=5;fieldValue(C1_FIELD_SPAWNER_FLAGS,0);intake=r->spawnerIntake;
 testActorId=4;fieldValue(C1_FIELD_SPAWNER_FLAGS,0);testActorId=0;
 level.spawning=1;fieldValue(C1_FIELD_SPAWNER_FLAGS,0);level.spawning=0;
 e->touch=G_Cod1TriggerMultipleTouch;fieldValue(C1_FIELD_SPAWNER_FLAGS,0);e->touch=NULL;
 ++r->entity.epoch;fieldValue(C1_FIELD_SPAWNER_FLAGS,0);--r->entity.epoch;
 for(i=1;i<=5;i++){
  fault=i;fieldValue(C1_FIELD_SPAWNER_FLAGS,0);fault=0;r->entity.generation=2;
 }
 r->kind=2;fieldValue(C1_FIELD_SPAWNER_FLAGS,0);
 assert(!Cod1MapModelRead(&r->entity,(GscStringCastValue*)(g_entities+1),NULL,0,C1_FIELD_SPAWNER_FLAGS));
}
static void triggerFields(void){
 C1PathEntityRecord*r=cod1PathEntities+1;
 GscEntityRef saved=r->entity;
 int i;
 r->present=1;r->birth=3;r->entity=(GscEntityRef){1,2,3};
 flags(1);
 r->entity.epoch++;flags(0);r->entity.epoch--;
 ++r->birth;flags(0);--r->birth;
 r->flags=1;flags(0);r->flags=0;
 ++r->spawnflags;flags(0);--r->spawnflags;
 ++level.restarted;flags(0);--level.restarted;
 for(i=1;i<=5;i++){
  fault=i;flags(0);fault=0;
  g_entities[1].spawnflags=r->spawnflags;r->entity.generation=2;
 }
 current=0;flags(0);current=1;
 assert(!Cod1MapModelRead(&r->entity,(GscStringCastValue*)(g_entities+1),NULL,0,C1_FIELD_TRIGGER_FLAGS));
 r->present=r->birth=0;r->entity=saved;
}
static int G_Cod1PathEntityRead(const GscEntityRef*q,unsigned*out){
 const C1PathEntityRecord*r=cod1PathEntities+q->slot;
 *out=r->kind==12?0x1000u:0;
 if(r->kind==2||r->kind==14)return Cod1MultipleBound(r,g_entities+q->slot);
 return (r->kind==12||r->kind==13)&&reciprocal;
}
static int role;
#define G_Cod1BodyReserveCurrent(q) (role==1 && g_entities[(q)->slot].neverFree)
#define Cod1NavigationEvent(e) 0
#define Cod1NavigationGrenade(e,q) 0
#define G_Cod1RocketNavigation(q) 0
#define G_Cod1MapDroppedWeapon(q) 0
#define G_Cod1MapBodyPhysical(q) 0
#define G_Cod1DeadPlayer(e) 0
static unsigned cameraReads,teleportReads;
#define G_Cod1ScriptHelperCurrent(q) (++cameraReads,role==2)
#define G_Cod1TeleportEffectCurrent(q) (++teleportReads,role==3)
static int G_Cod1ActorPathRead(const GscEntityRef*q,cod1ActorPathView_t*v){
 if(navigationRole[q->slot]!=2)return 0;
 v->linked=1;v->flags=0x1000|q->slot;v->contents=CONTENTS_BODY;
 return 1;
}
#define G_Cod1PlayerLifetimeValue(q) ((cod1PlayerLifetime_t){navigationRole[(q)->slot]==3?17:0})
#define G_Cod1PlayerLifetimeSameCompleted(p) ((p)->completion==17)
#define Cod1PathEntityTurretCurrent(q) (role==6 && cod1PathEntities[(q)->slot].kind==10)
#define Cod1NavigationTriggerMask(q,m,out) 0
#define Cod1NavigationModelMask(q,m,out) 0
#define G_Cod1ScriptBrushNonsolidOwned(q) (role==11 && !g_entities[(q)->slot].r.contents)
#define Cod1PathProjectionRecord(q) 0
#define qtrue 1
#define qfalse 0
typedef struct { unsigned map_epoch,incarnation; } GscTestFxScene;
typedef struct {
 GscEntityRef entity;GscTestFxScene scene;struct { uint64_t runtime,operation; } request;
 gentity_t body;int present,committed,published,retiring,death;
} GscTestLoopFxRow;
static GscTestLoopFxRow gscTestLoops[MAX_GENTITIES];
static int gscTestLoopBusy,gscTestLoopFreeBusy;
static int GscTestLoopScene(const GscTestFxScene*r){return r->incarnation==4;}
#include "loop.inc"
typedef struct { int kind,born,broken;unsigned nativeContents;GscEntityRef owner; } ScriptModelThreadOwner;
static ScriptModelThreadOwner scriptModelThreads[2];
static int runtimeKind;
static int ScriptModelThreadBody(const GscEntityRef*ref){return runtimeKind;}
static int ScriptBlendBody(const GscEntityRef*ref){return runtimeKind==3;}
static int ActorOverlap(const void*out,size_t bytes,const void*rows,size_t count){
 return (uintptr_t)out-(uintptr_t)rows<count;
}
typedef struct { int poseTick,modelIndex;unsigned nativeContents;int turretClass; } C1TRecord;
static C1TRecord turret;
static int cod1EntityReady=1,cod1TurretBusy,cod1TurretFrameBusyEpoch,cod1TurretAnimatedSkeleton=1;
static int turretLive,turretChecks;
/* The actual factory and link are exercised in turret_link. Vary only the
 * serial here while both copies of the collision image remain identical. */
static uint64_t factorySerial;
static uint64_t G_Cod1TurretFactoryNavigation(const GscEntityRef*ref){
 assert(ref->slot==1&&ref->epoch==3&&ref->generation==2);
 return factorySerial;
}
static unsigned cod1TurretResourceEpoch=3;
static C1TRecord*TurretFind(const GscEntityRef*ref){return turretLive&&ref->slot==1&&ref->generation==2?&turret:NULL;}
static int TurretStoragePrivate(const void*out,size_t n){turretChecks++;return out==&turret.nativeContents;}
#include "masks.inc"
#define G_Printf(...) ((void)0)
static int g_cod1MapEntities=1,cod1PathWorldPhase;
static uint64_t navigationEpoch=3;
static uint64_t G_Cod1EntityMapEpoch(void){return navigationEpoch;}
static int Cod1PathWorldOverlap(const void *p,size_t n,const void *q,size_t m){
 uintptr_t a=(uintptr_t)p,b=(uintptr_t)q;
 return a<=b?b-a<n:a-b<m;
}
#include "row.inc"

/* A prefix may prove that a span is nonzero, but every byte can
 * distinguish an all-zero span, even after an unaligned start. */
static void checkClearAt(const unsigned char*p,int expected){
 assert(C1NW_SpanClear(p)==expected);
#if C1EXACT242_VECTOR_PATH && defined(_MSC_VER) && _MSC_VER >= 1800 && (defined(_M_X64) || defined(_M_IX86))
 if(R325_HasAvx2())assert(C1NW_SpanClear256(p)==expected);
#endif
}
static void checkNavigationSpan(void){
 unsigned char bytes[C1NW_SPAN+33];
 unsigned i,j,pass=0;
 memset(bytes,0,sizeof(bytes));
 for(i=0;i<32;i++){
  unsigned char*p=bytes+1+i;
  bytes[i]=0x40;
  p[C1NW_SPAN]=0x20;
  checkClearAt(p,1);
  for(j=0;j<C1NW_SPAN;j++){
   p[j]=(unsigned char)(1u<<(j&7));
   checkClearAt(p,0);p[j]=0;++pass;
  }
  checkClearAt(p,1);
  bytes[i]=0;
  p[C1NW_SPAN]=0;
 }
 printf("PASS %u live navigation span mutations at 32 byte offsets\n",pass);
}

/* Exercise the retained navigation representation independently of the
 * full contact row oracle. Include nonzero data in both halves of the
 * omitted span and force repeated transitions through the same slot. */
static void checkNavigation(void){
 const unsigned mask=0x820011;
 gentity_t*e=g_entities+1;
 uint64_t receipt=0,stale;
 unsigned k,n,mutations=0;
 memset(g_entities,0,sizeof(g_entities));memset(cod1PathEntities,0,sizeof(cod1PathEntities));
 current=1;role=1;loop=1;level.num_entities=2;
 e->inuse=e->neverFree=1;e->s.number=1;
 for(k=0;k<8;k++){
  C1NWView*view=cod1NavigationWorld.rows+1;
  unsigned char*head=(unsigned char*)e+offsetof(gentity_t,s);
  const unsigned char marker=(unsigned char)((k&1)?0xa5:0);
  unsigned char*p=(unsigned char*)view;
  e->s.cod1TurretTick=marker;e->s.tail[sizeof(e->s.tail)-1]=marker;
  stale=receipt;
  assert(G_Cod1NavigationWorldBegin(mask,&receipt)&&receipt&&receipt!=stale);
  assert(!G_Cod1NavigationWorldCurrent(stale)&&G_Cod1NavigationWorldCurrent(receipt));
  assert(view->full==(k&1));
  assert(C1NW_HEAD==304&&C1NW_SPAN==824&&C1NW_TAIL==0&&sizeof(view->shape)==104);
  assert(head+C1NW_HEAD+C1NW_SPAN==(unsigned char*)&e->r.linked);
  if(!view->full){
   /* A stale full image equal to a live all-zero span cannot assert full. */
   memset(cod1NavigationWorld.span[1],0,C1NW_SPAN);
   view->full=1;
   assert(!Cod1NavigationObserve(1,mask,NULL,NULL,C1NW_CURRENT));
   view->full=0;
  }
  assert(!G_Cod1NavigationWorldBegin(mask,&stale));
  for(n=0;n<sizeof(e->s)+sizeof(e->r);n++){
   head[n]^=1;
   assert(!Cod1NavigationObserve(1,mask,NULL,NULL,C1NW_CURRENT));
   head[n]^=1;++mutations;
  }
  for(n=0;n<sizeof(*view);n++){
   p[n]^=1;
   assert(!Cod1NavigationObserve(1,mask,NULL,NULL,C1NW_CURRENT));
   p[n]^=1;++mutations;
  }
  if(view->full)for(n=0;n<C1NW_SPAN;n++){
   cod1NavigationWorld.span[1][n]^=1;
   assert(!Cod1NavigationObserve(1,mask,NULL,NULL,C1NW_CURRENT));
   cod1NavigationWorld.span[1][n]^=1;++mutations;
  }
  assert(G_Cod1NavigationWorldCurrent(receipt));
  if(k==0)e->r.linked^=1;
  if(k==1)e->s.cod1TurretTick++;
  if(k==2)++navigationEpoch;
  if(k==3)++level.time;
  if(k==4)current=0;
  if(k==5)e->inuse=0;
  if(k==6)cod1NavigationWorld.rows[0].owner[0]^=1;
  if(k==7)role=0;
  assert(!G_Cod1NavigationWorldCurrent(receipt));
  current=1;role=1;e->inuse=1;e->r.linked=0;
  assert(!G_Cod1NavigationWorldCurrent(receipt));
 }
 {
  unsigned char*stored=cod1NavigationWorld.span[0];
  stored+=(8-((uintptr_t)stored&7))&7;
  assert(!G_Cod1NavigationWorldBegin(mask,(uint64_t*)(void*)stored));
 }
 printf("PASS %u navigation byte mutations, zero and nonzero spans, slot and epoch changes\n",mutations);
}

/* The unused bytes after an empty header are not a previous lease.
 * A new active lifetime must supply a fresh allocation, body and span. */
static void checkEmptyRecords(void){
 const unsigned mask=0x820011;
 uint64_t receipt=0,stale;
 C1NWView*view=cod1NavigationWorld.rows+1,active,blank;
 gentity_t*e=g_entities+1;
 C1NWRow contact,zero;
 memset(&zero,0,sizeof(zero));
 unsigned char*bytes=(unsigned char*)view;
 memset(g_entities,0,sizeof(g_entities));memset(cod1PathEntities,0,sizeof(cod1PathEntities));
 current=1;role=1;loop=1;level.num_entities=2;
 e->inuse=e->neverFree=1;e->s.number=1;
 e->s.cod1TurretTick=113;e->s.tail[sizeof(e->s.tail)-1]=29;
 assert(G_Cod1NavigationWorldBegin(mask,&receipt));
 active=*view;assert(active.full==1);
 G_Cod1NavigationWorldEnd(receipt);e->inuse=0;
 memset(view,0x6d,sizeof(*view));
 assert(G_Cod1NavigationWorldBegin(mask,&receipt));
 blank=*view;assert(blank.full==~0u);
 assert(C1NW_EMPTY_BYTES==sizeof(unsigned)+offsetof(C1NWRow,flags));
 for(unsigned i=sizeof(unsigned);i<C1NW_EMPTY_BYTES;i++)assert(!bytes[i]);
 for(unsigned i=0;i<C1NW_EMPTY_BYTES;i++){
  bytes[i]^=1;assert(!Cod1NavigationObserve(1,mask,NULL,NULL,C1NW_CURRENT));bytes[i]^=1;
 }
 *view=active;assert(!Cod1NavigationObserve(1,mask,NULL,NULL,C1NW_CURRENT));
 memcpy(view,&blank,C1NW_EMPTY_BYTES);
 assert(G_Cod1NavigationWorldCurrent(receipt));
 memset(&contact,0xcc,sizeof(contact));
 assert(Cod1NavigationWorldRow(1,mask,&contact)&&!memcmp(&contact,&zero,sizeof(zero)));
 /* Even a matching stale payload and a forged selection bit cannot
  * turn a retired identity into a live one. */
 e->inuse=1;view->full=active.full;
 assert(!G_Cod1NavigationWorldCurrent(receipt));
 e->inuse=0;assert(G_Cod1NavigationWorldBegin(mask,&receipt));
 *view=active;view->full=~0u;
 assert(!G_Cod1NavigationWorldCurrent(receipt));
 stale=receipt;
 level.num_entities=1;
 assert(G_Cod1NavigationWorldBegin(mask,&receipt)&&!G_Cod1NavigationWorldCurrent(stale));
 G_Cod1NavigationWorldEnd(receipt);
 level.num_entities=2;e->inuse=1;current=0;stale=receipt;
 assert(!G_Cod1NavigationWorldBegin(mask,&receipt)&&receipt==stale);
 current=1;e->s.cod1TurretTick++;e->r.mins[0]=42;
 assert(G_Cod1NavigationWorldBegin(mask,&receipt)&&receipt!=stale);
 assert(G_Cod1NavigationWorldCurrent(receipt)&&memcmp(view,&active,sizeof(active)));
 assert(!memcmp(cod1NavigationWorld.span[1],(const unsigned char*)e+C1NW_HEAD,C1NW_SPAN));
 ++capturedGeneration;
 assert(!G_Cod1NavigationWorldCurrent(receipt));
 assert(G_Cod1NavigationWorldBegin(mask,&receipt));
 assert(Cod1NavigationWorldRow(1,mask,&contact)&&contact.ref.generation==capturedGeneration);
 assert(!memcmp(view->owner,&contact,sizeof(view->owner)));
 memcpy(view->owner,active.owner,C1NW_EMPTY_BYTES-sizeof(unsigned));
 assert(!G_Cod1NavigationWorldCurrent(receipt));
 capturedGeneration=2;
 printf("PASS %u protected empty header bytes, retired payload, tag replacement, shrink and failed growth\n",
        (unsigned)C1NW_EMPTY_BYTES);
}

/* The simulated providers intentionally check identity only. Reject
 * impossible shapes before the call and revalidate every possible one. */
static void checkHelperGates(void){
 C1NWRow row;uint64_t receipt;
 gentity_t*e=g_entities+1;
 const unsigned masks[]={0x820011,0x2820011};
 for(unsigned k=0;k<2;k++){
  const unsigned mask=masks[k];
  memset(g_entities,0,sizeof(g_entities));memset(cod1PathEntities,0,sizeof(cod1PathEntities));
  current=1;role=vehicle=runtimeKind=turretLive=0;
  loop=1;level.num_entities=2;
  e->s.number=1;e->inuse=1;e->classname="actor_friendly";e->r.svFlags=SVF_NOCLIENT;
  cameraReads=teleportReads=0;role=2;
  assert(!Cod1NavigationWorldRow(1,mask,&row));
  e->s.eType=ET_CAMERA;e->r.linked=1;
  assert(!Cod1NavigationWorldRow(1,mask,&row));
  e->r.linked=0;e->r.contents=CONTENTS_BODY;
  assert(!Cod1NavigationWorldRow(1,mask,&row));
  assert(!cameraReads&&!teleportReads);
  e->r.contents=0;
  assert(G_Cod1NavigationWorldBegin(mask,&receipt)&&G_Cod1NavigationWorldCurrent(receipt));
  assert(cameraReads==3&&!teleportReads);
  e->s.eType=ET_GENERAL;
  assert(!G_Cod1NavigationWorldCurrent(receipt)&&cameraReads==3);
  role=3;e->freeAfterEvent=1;
  assert(!Cod1NavigationWorldRow(1,mask,&row));
  e->r.linked=1;e->freeAfterEvent=0;
  assert(!Cod1NavigationWorldRow(1,mask,&row));
  e->freeAfterEvent=1;e->r.bmodel=1;
  assert(!Cod1NavigationWorldRow(1,mask,&row));
  e->r.bmodel=0;e->r.contents=CONTENTS_BODY;
  assert(!Cod1NavigationWorldRow(1,mask,&row));
  assert(!teleportReads);
  e->r.contents=0;
  assert(G_Cod1NavigationWorldBegin(mask,&receipt)&&G_Cod1NavigationWorldCurrent(receipt));
  assert(teleportReads==3);
  role=0;
  assert(!G_Cod1NavigationWorldCurrent(receipt)&&teleportReads==4);
  assert(!G_Cod1NavigationWorldCurrent(receipt)&&teleportReads==4);
 }
 loop=0;
 puts("PASS camera and teleport shape guards, owner loss, full replay and both masks");
}

/* Each Begin reclassifies the live entity. Flip every retained byte in
 * turn while no receipt is published, then replace the entire live body.
 * Neither a matching old payload nor an empty marker is a grant. */
static void checkFreshNavigationImage(void){
 C1NWView*view=cod1NavigationWorld.rows+1;
 C1NWRow row;
 gentity_t*e=g_entities+1;
 unsigned char*head=(unsigned char*)e+offsetof(gentity_t,s);
 unsigned char*stored=cod1NavigationWorld.span[1];
 unsigned char*tag=(unsigned char*)view;
 unsigned count=0;
 uint64_t id=0,stale;
 const unsigned masks[]={0x820011,0x2820011};
 memset(g_entities,0,sizeof(g_entities));memset(cod1PathEntities,0,sizeof(cod1PathEntities));
 current=1;role=1;loop=1;level.num_entities=2;
 e->inuse=e->neverFree=1;e->s.number=1;
 for(unsigned k=0;k<2;k++){
  unsigned mask=masks[k];
  for(unsigned j=0;j<sizeof(e->s)+sizeof(e->r);j++)head[j]=(unsigned char)(k?j:~j);
  e->s.number=1;
  for(unsigned i=0;i<sizeof(*view)+C1NW_SPAN;i++){
   if(i<sizeof(*view))tag[i]^=0x5a;
   else stored[i-sizeof(*view)]^=0xa5;
   stale=id;
   assert(G_Cod1NavigationWorldBegin(mask,&id)&&id!=stale&&view->full==1);
   assert(Cod1NavigationWorldRow(1,mask,&row));
   assert(!memcmp(view->owner,&row,sizeof(view->owner)));
   assert(!memcmp(view->state,&row.state,sizeof(view->state)));
   assert(!memcmp(view->shape,(unsigned char*)&row.shape+C1NW_TAIL,sizeof(view->shape)));
   assert(!memcmp(stored,head+C1NW_HEAD,C1NW_SPAN));
   assert(!G_Cod1NavigationWorldCurrent(stale)&&G_Cod1NavigationWorldCurrent(id));
   G_Cod1NavigationWorldEnd(id);count++;
  }
  /* Leave stale active bytes after an empty header. Change generation
   * while the physical body stays the same, then drop the entire span. */
  e->inuse=0;assert(G_Cod1NavigationWorldBegin(mask,&id)&&view->full==~0u);
  G_Cod1NavigationWorldEnd(id);e->inuse=1;++capturedGeneration;
  assert(G_Cod1NavigationWorldBegin(mask,&id)&&view->full==1);
  assert(Cod1NavigationWorldRow(1,mask,&row)&&row.ref.generation==capturedGeneration);
  assert(!memcmp(view->owner,&row,sizeof(view->owner)));
  G_Cod1NavigationWorldEnd(id);
  memset(head+C1NW_HEAD,0,C1NW_SPAN);assert(G_Cod1NavigationWorldBegin(mask,&id)&&!view->full);
  stored[0]^=1;assert(G_Cod1NavigationWorldCurrent(id));G_Cod1NavigationWorldEnd(id);
  stale=id;role=0;
  assert(!G_Cod1NavigationWorldBegin(mask,&id)&&id==stale);role=1;
 }
 capturedGeneration=2;loop=0;
 printf("PASS %u retained-byte repairs and full row changes, both masks\n",count);
}

/* Adjacent owner variants cannot leak an Actor or a completed player
 * into another allocation. The independent single-slot classifier and
 * the complete world must agree down to owner padding on every step. */
static void checkNavigationTransitions(void){
 const unsigned masks[]={0x820011,0x2820011};
 uint64_t id=0,stale;
 unsigned tested=0;
 uintptr_t start=(uintptr_t)&cod1NavigationWorld,end=start+sizeof(cod1NavigationWorld);
 assert(!Cod1PathWorldOverlap((void*)(start-8),8,(void*)start,end-start));
 assert(!Cod1PathWorldOverlap((void*)end,8,(void*)start,end-start));
 for(unsigned j=1;j<=8;j++){
  assert(Cod1PathWorldOverlap((void*)(start-8+j),8,(void*)start,end-start));
  assert(Cod1PathWorldOverlap((void*)(end-j),8,(void*)start,end-start));
 }
 level.num_entities=level.maxclients=2;level.clients=g_clients;
 loop=role=current=1;vehicle=runtimeKind=turretLive=0;
 for(unsigned k=0;k<2;k++){
  const unsigned mask=masks[k];
  assert(!G_Cod1NavigationWorldBegin(mask,&cod1NavigationWorld.epoch));
  assert(!G_Cod1NavigationWorldBegin(mask,(uint64_t*)(void*)(end-sizeof(id))));
  for(unsigned cycle=0;cycle<64;cycle++){
   memset(g_entities,0,sizeof(g_entities));memset(g_clients,0,sizeof(g_clients));
   memset(cod1PathEntities,0,sizeof(cod1PathEntities));++capturedGeneration;++level.time;
   for(unsigned i=0;i<2;i++){
    unsigned type=(cycle>>(i*2))&3;
    gentity_t*e=g_entities+i;
    navigationRole[i]=type;e->s.number=i;e->inuse=type!=0;
    if(type==1)e->neverFree=1;
    if(type==2||type==3){
     e->r.linked=1;e->r.contents=CONTENTS_BODY;
     if(cycle&16)e->s.cod1TurretTick=11+cycle;
     if(cycle&32)e->s.tail[sizeof(e->s.tail)-1]=(unsigned char)(55+cycle);
    }
    if(type==3){
     e->health=30;e->client=g_clients+i;
     e->client->ps.clientNum=i;e->client->pers.connected=CON_CONNECTED;
    }
   }
   stale=id;
   assert(G_Cod1NavigationWorldBegin(mask,&id)&&id!=stale&&G_Cod1NavigationWorldCurrent(id));
   for(unsigned i=0;i<2;i++){
    C1NWRow row;C1NWView*v=cod1NavigationWorld.rows+i;
    assert(Cod1NavigationWorldRow(i,mask,&row));
    if(!navigationRole[i]){assert(!row.active&&v->full==~0u);continue;}
    assert(row.kind==(navigationRole[i]==1?1:navigationRole[i]+2));
    assert(!memcmp(v->owner,&row,sizeof(v->owner)));
    assert(!memcmp(v->state,&row.state,sizeof(v->state)));
    assert(!memcmp(v->shape,(unsigned char*)&row.shape+C1NW_TAIL,sizeof(v->shape)));
    if(v->full)assert(!memcmp(cod1NavigationWorld.span[i],(unsigned char*)&g_entities[i]+C1NW_HEAD,C1NW_SPAN));
   }
   G_Cod1NavigationWorldEnd(id);++tested;
  }
  /* A later capture corrupts an earlier row. The second case changes
   * the current row on the independent replay inside Begin. */
  for(unsigned mode=1;mode<=2;mode++){
   stale=id;spanVisit=0;spanFault=mode;
   assert(!G_Cod1NavigationWorldBegin(mask,&id)&&id==stale&&!cod1NavigationWorld.receipt);
   assert(spanVisit==mode);spanFault=0;
   assert(G_Cod1NavigationWorldBegin(mask,&id)&&G_Cod1NavigationWorldCurrent(id));
   G_Cod1NavigationWorldEnd(id);
  }
 }
 capturedGeneration=2;navigationRole[0]=navigationRole[1]=0;loop=0;
 printf("PASS %u adjacent navigation roles, overlap edges and four capture faults\n",tested);
}

static int passed,rejected;
static unsigned comparisons;
static void checkBytes(unsigned mask,const C1NWRow*row){
 C1NWRow modified;
 unsigned char*p=(unsigned char*)&modified;
 memcpy(&modified,row,sizeof(*row));
 assert(Cod1NavigationInspect(1,mask,NULL,row));
 for(size_t i=0;i<sizeof(*row);i++){
  p[i]^=0x40;
  assert(!Cod1NavigationInspect(1,mask,NULL,&modified));
  p[i]^=0x40;
  assert(!memcmp(row,&modified,sizeof(*row)));++comparisons;
 }
}
#define check(mask,expected) checkAt(mask,expected,__LINE__)
static void checkAt(unsigned mask,int expected,int line){
 C1NWRow row,before;
 memset(&row,0xa5,sizeof(row));before=row;
 int ok=Cod1NavigationWorldRow(1,mask,&row);
 if(ok!=expected)fprintf(stderr,"row case=%d role=%d flags=%d mask=%x expected=%d got=%d\n",
                        line,cod1PathEntities[1].kind,g_entities[1].spawnflags,mask,expected,ok);
 assert(ok==expected);
 assert(Cod1NavigationInspect(1,mask,NULL,&row)==expected);
 if(!expected){assert(!memcmp(&row,&before,sizeof(row)));++rejected;return;}
 assert(row.kind==10&&row.active&&row.ref.slot==1);
 assert(row.nativeContents==cod1PathEntities[1].nativeContents);
 assert(row.nativeContents==(unsigned)g_entities[1].r.contents);
 assert(!memcmp(&row.shape,&g_entities[1].r,sizeof(row.shape)));
 assert(!memcmp(&row.state,&g_entities[1].s,sizeof(row.state)));
 if(passed<2)checkBytes(mask,&row);
 ++passed;
}
int main(void){
 int i,j;
 gentity_t*e=g_entities+1;
 C1PathEntityRecord*r=cod1PathEntities+1;
 for(j=0;j<2;j++){
  unsigned mask=j?0x2820011u:0x820011u;
  for(i=0;i<32;i++){
   memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));current=1;
   r->kind=2;e->inuse=e->r.linked=e->r.bmodel=1;e->r.svFlags=SVF_NOCLIENT;
   r->model=e->s.modelindex=5;r->modelName=e->model="*5";
   r->spawnflags=e->spawnflags=i;e->s.eType=ET_INVISIBLE;e->classname="trigger_multiple";
   e->touch=(i&8)?NULL:G_Cod1TriggerMultipleTouch;
   r->nativeContents=G_Cod1TriggerMultipleContents(i);e->r.contents=(int)r->nativeContents;
   assert(!(mask&r->nativeContents));check(mask,1);triggerFields();triggerTime();
   r->kind=14;check(mask,0);
   e->classname="trigger_friendlychain";check(mask,0);
   e->target="";check(mask,0);e->target="chain_target";check(mask,1);triggerFields();triggerTime();
   ++e->s.modelindex;check(mask,0);--e->s.modelindex;
   e->touch=e->touch?NULL:G_Cod1TriggerMultipleTouch;check(mask,0);
   e->touch=(i&8)?NULL:G_Cod1TriggerMultipleTouch;
   r->kind=2;check(mask,0);e->classname="trigger_multiple";e->target=NULL;
   r->once=1;e->classname="trigger_once";check(mask,0);
   e->wait=r->multipleWait=-1;check(mask,1);triggerTime();
   r->once=0;e->classname="trigger_multiple";e->wait=r->multipleWait=0;
   ++e->spawnflags;check(mask,0);--e->spawnflags;
   e->r.contents^=1;check(mask,0);e->r.contents^=1;
   r->nativeContents^=1;check(mask,0);r->nativeContents^=1;
   e->r.mins[1]=1;check(mask,0);e->r.mins[1]=0;
   e->touch=e->touch?NULL:G_Cod1TriggerMultipleTouch;check(mask,0);
   if(!(i&8)){
    e->think=G_FreeEntity;check(mask,0);
    /* Player, team and vehicle touches can all schedule release. */
    e->nextthink=123;check(mask,!!(r->nativeContents&0x401c0008u));
    e->wait=r->multipleWait=.5f;check(mask,0);
    e->wait=r->multipleWait=0;e->nextthink=0;e->think=NULL;
   }
   e->touch=(i&8)?NULL:G_Cod1TriggerMultipleTouch;current=0;check(mask,0);
  }
  for(i=12;i<=13;i++){
   current=reciprocal=1;r->kind=i;
   r->nativeContents=i==12?0xffffffffu:0x1c0000u;e->r.contents=(int)r->nativeContents;
   assert(!!(r->nativeContents&mask)==(i==12));check(mask,1);
   reciprocal=0;check(mask,0);reciprocal=1;
   e->r.contents=0;check(mask,0);
   r->nativeContents=0;check(mask,0);
  }
  {
   C1NWRow a,b;
   memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));current=1;
   e->inuse=e->r.linked=1;e->s.eType=ET_ITEM;e->r.contents=CONTENTS_TRIGGER|CONTENTS_ITEM;
   itemLive=0;check(mask,0);itemLive=7;
   assert(Cod1NavigationWorldRow(1,mask,&a)&&a.kind==C1NW_SCRIPT_ITEM&&a.itemSelection==3&&a.itemSerial==7);
   checkBytes(mask,&a);
   assert(a.nativeContents==0x407c0108u && a.shape.contents==e->r.contents);
   ++itemLive;assert(Cod1NavigationWorldRow(1,mask,&b)&&memcmp(&a,&b,sizeof(b)));
   assert(!Cod1NavigationInspect(1,mask,NULL,&a)&&Cod1NavigationInspect(1,mask,NULL,&b));
   check(mask|0x8u,0);check(mask|CONTENTS_ITEM,0);
   r->present=1;r->entity.slot=1;check(mask,0);r->present=0;
   e->cod1DroppedAmmo=1;check(mask,0);e->cod1DroppedAmmo=0;
   e->r.linked=0;check(mask,0);e->r.linked=1;
   e->r.contents^=1;check(mask,0);
   e->s.eType=0;e->classname="script_vehicle";e->r.contents=0x2080;
   vehicle=0;check(mask,0);vehicle=1;
   assert(Cod1NavigationWorldRow(1,mask,&a)&&a.kind==C1NW_VEHICLE&&a.flags==0x1000);
   check(mask|0x2080u,0);
   e->classname="script_vehicle_corpse";vehicle=0;check(mask,0);vehicle=1;
   assert(Cod1NavigationWorldRow(1,mask,&b)&&b.kind==C1NW_VEHICLE&&b.flags==0x1000);
   check(mask|0x2080u,0);
   e->classname="sound_blend";e->r.contents=0;vehicle=2;
   assert(Cod1NavigationWorldRow(1,mask,&b)&&b.kind==C1NW_VEHICLE_SOUND&&!b.flags);
   memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));
   e->inuse=e->r.linked=1;e->r.svFlags=SVF_NOCLIENT;
   e->classname="cod1_loop_fx";
   {
    GscTestLoopFxRow*z=gscTestLoops+1,valid={0};
    loop=1;level.num_entities=2;e->classname=gscTestLoopClass;
    valid.entity=(GscEntityRef){1,2,3};valid.scene=(GscTestFxScene){3,4};
    valid.request.runtime=19;valid.request.operation=23;
    valid.present=valid.committed=1;valid.body=*e;*z=valid;
    assert(Cod1NavigationWorldRow(1,mask,&a)&&a.kind==C1NW_LOOP_FX&&a.loopOperation==23);
    assert(!a.nativeContents&&!memcmp(&a.shape,&e->r,sizeof(e->r))&&!memcmp(&a.state,&e->s,sizeof(e->s)));
    z->published=1;
    assert(Cod1NavigationWorldRow(1,mask,&b)&&!memcmp(&a,&b,sizeof(a)));
    z->request.operation++;
    assert(Cod1NavigationWorldRow(1,mask,&b)&&memcmp(&a,&b,sizeof(a)));
    for(i=0;i<20;i++){
     *z=valid;*e=valid.body;
     switch(i){
      case 0:z->present=0;break;
      case 1:z->committed=0;break;
      case 2:z->retiring=1;break;
      case 3:z->death=1;break;
      case 4:z->entity.generation++;break;
      case 5:z->scene.incarnation++;break;
      case 6:z->scene.map_epoch++;break;
      case 7:z->request.runtime=0;break;
      case 8:z->request.operation=0;break;
      case 9:gscTestLoopBusy=1;break;
      case 10:gscTestLoopFreeBusy=1;break;
      case 11:e->r.linked=0;break;
      case 12:e->r.contents=z->body.r.contents=CONTENTS_SOLID;break;
      case 13:e->r.bmodel=z->body.r.bmodel=1;break;
      case 14:e->takedamage=z->body.takedamage=1;break;
      case 15:e->touch=z->body.touch=G_Cod1TriggerMultipleTouch;break;
      case 16:e->r.svFlags=z->body.r.svFlags=0;break;
      case 17:e->s.modelindex++;break;
      case 18:g_entities[0].inuse=1;g_entities[0].tagParent=e;break;
      case 19:e->s.eType=z->body.s.eType=ET_MOVER;break;
     }
     check(mask,0);
     gscTestLoopBusy=gscTestLoopFreeBusy=0;memset(g_entities,0,sizeof(g_entities[0]));
    }
    loop=0;level.num_entities=0;memset(z,0,sizeof(*z));
    printf("PASS committed loop, operation and 20 invalid owners or bodies mask=%x\n",mask);
   }
  }
 }
 /* Absent turrets do not publish output. A live one still rejects
  * a private destination and a mismatched pose or actor. */
 {
  GscEntityRef ref={1,2,3};
  C1NWRow a;
  unsigned contents=0xdeadbeef;
  ScriptModelThreadOwner*m=scriptModelThreads+1;
  memset(r,0,sizeof(*r));memset(e,0,sizeof(*e));
  current=loop=1;level.time=14750;testActorId=0;
  e->inuse=e->r.linked=1;e->s.modelindex=17;e->s.cod1TurretTick=level.time;
  e->classname="misc_mg42";e->scriptStatus.scriptEventIndex=-1;
  turret=(C1TRecord){level.time,17,0x200004};
  for(i=0;i<4096;i++)assert(!G_Cod1TurretNavigationMask(&ref,&contents));
  assert(!turretChecks&&contents==0xdeadbeef);
  turretLive=1;
  assert(!G_Cod1TurretNavigationMask(&ref,&turret.nativeContents));
  assert(!G_Cod1TurretNavigationMask(&ref,(unsigned*)e));
  assert(G_Cod1TurretNavigationMask(&ref,&contents)&&contents==0x200004&&turretChecks==3);
  assert(Cod1NavigationWorldRow(1,0x2820011u,&a)&&a.kind==12&&a.nativeContents==contents);
  e->classname="misc_turret";
  assert(!G_Cod1TurretNavigationMask(&ref,&contents));
  turret.turretClass=1;
  assert(G_Cod1TurretNavigationMask(&ref,&contents)&&contents==0x200004);
  assert(Cod1NavigationWorldRow(1,0x2820011u,&a)&&a.kind==12&&a.nativeContents==contents);
  ++e->s.cod1TurretTick;check(0x2820011u,0);--e->s.cod1TurretTick;
  testActorId=1;check(0x2820011u,0);testActorId=0;
  check(4,0);turretLive=0;
  e->r.contents=0x200004;level.num_entities=2;
  for(j=0;j<2;j++){
   uint64_t receipt;
   unsigned mask=j?0x2820011u:0x820011u;
   check(mask,0);
   factorySerial=UINT64_C(0x100000013);
   assert(Cod1NavigationWorldRow(1,mask,&a)&&a.active&&a.kind==C1NW_FACTORY_TURRET);
   assert(a.nativeContents==0x200004&&a.turretSerial==factorySerial);
   checkBytes(mask,&a);
   check(4,0);check(0x200000,0);
   r->present=1;check(mask,0);r->present=0;
   /* A turret can reuse a freed script_model slot. The old BSP
    * registration stays pinned to its original generation. */
   {
    C1PathEntityRecord saved=*r;
    r->present=1;r->birth=3;r->kind=7;r->entity=ref;
    check(mask,0);
    ++r->entity.generation;check(mask,0);
    r->entity.generation=0;check(mask,0);
    r->entity.generation=1;
    ++r->entity.epoch;check(mask,0);--r->entity.epoch;
    ++r->entity.slot;check(mask,0);--r->entity.slot;
    assert(Cod1NavigationWorldRow(1,mask,&a)&&a.kind==C1NW_FACTORY_TURRET);
    assert(a.turretSerial==factorySerial&&a.ref.generation==2&&r->entity.generation==1);
    assert(G_Cod1NavigationWorldBegin(mask,&receipt)&&G_Cod1NavigationWorldCurrent(receipt));
    r->entity.generation=2;
    assert(!G_Cod1NavigationWorldCurrent(receipt));
    *r=saved;
   }
   e->freeAfterEvent=1;check(mask,0);e->freeAfterEvent=0;
   assert(G_Cod1NavigationWorldBegin(mask,&receipt)&&G_Cod1NavigationWorldCurrent(receipt));
   factorySerial=19;
   assert(!Cod1NavigationInspect(1,mask,NULL,&a)&&!G_Cod1NavigationWorldCurrent(receipt));
   factorySerial=0;
  }
  level.num_entities=0;
  puts("PASS factory gun, both movement masks, masked channels and changed 64-bit owner");
  memset(e,0,sizeof(*e));e->inuse=1;
  for(i=1;i<=3;i++){
   *m=(ScriptModelThreadOwner){i,1,0,i==1?0x2080u:0,ref};
    vehicle=0;
    e->classname=i==3?"sound_blend":NULL;
   runtimeKind=i;contents=0xffffffff;
   assert(G_Cod1RuntimeScriptMask(&ref,&contents)&&contents==m->nativeContents);
   assert(G_Cod1RuntimeScriptContents(&ref)==(int)contents);
   assert(Cod1NavigationWorldRow(1,0x2820011u,&a)&&a.kind==9&&a.nativeContents==contents);
    if(i==3){
     assert(!a.flags);e->r.contents=0x2080;check(0x2820011u,0);e->r.contents=0;
     e->classname="script_vehicle";check(0x2820011u,0);e->classname="sound_blend";
     vehicle=2;
     assert(Cod1NavigationWorldRow(1,0x2820011u,&a)&&a.kind==C1NW_VEHICLE_SOUND);
     vehicle=0;
    }
   if(i==1)check(0x2080,0);
   e->r.contents=1;check(1,0);e->r.contents=0;
   ++m->owner.generation;check(0x2820011u,0);--m->owner.generation;
   m->nativeContents^=1;check(0x2820011u,0);m->nativeContents^=1;
   runtimeKind=0;
   assert(!G_Cod1RuntimeScriptMask(&ref,&m->nativeContents)&&!m->broken);
   assert(!G_Cod1RuntimeScriptMask(&ref,(unsigned*)e)&&!m->broken);
   assert(G_Cod1RuntimeScriptContents(&ref)<0&&m->broken);
   runtimeKind=i;check(0x2820011u,0);
  }
  loop=0;memset(m,0,sizeof(*m));
  printf("PASS 4096 turret misses, live and stale masks, script origin, model and sound_blend storage\n");
 }
 {
  /* A row is fully deterministic even over a nonzero destination.
   * Shape alone must never replace a positive ownership check. */
  static const int roles[]={1,2,3,6,11};
  unsigned n;
  for(n=0;n<sizeof(roles)/sizeof(*roles);++n) {
   C1NWRow row,want={0},before;
   memset(e,0,sizeof(*e));memset(r,0,sizeof(*r));
   e->inuse=1;current=1;loop=1;
   role=roles[n];e->neverFree=role==1;
   if(role==6)r->kind=10;
   if(role==2)e->s.eType=ET_CAMERA;
   if(role==3)e->r.linked=e->freeAfterEvent=1;
   e->r.mins[0]=-17.f;e->s.modelindex=role;
   want.active=1;want.kind=role;want.shape=e->r;want.state=e->s;
   assert(G_Cod1EntityCapture(e,&want.ref));
   memset(&row,0xa5,sizeof(row));
   assert(Cod1NavigationWorldRow(1,0x820011u,&row));
   assert(!memcmp(&row,&want,sizeof(row)));
   checkBytes(0x820011u,&row);
   before=row;current=0;
   assert(!Cod1NavigationWorldRow(1,0x820011u,&row));
   assert(!memcmp(&row,&before,sizeof(row)));
   current=1;role=0;
   assert(!Cod1NavigationInspect(1,0x820011u,NULL,&row));
  }
  loop=0;
 }
 {
  C1NWRow inactive;
  e->inuse=0;
  memset(&inactive,0xa5,sizeof(inactive));
  assert(Cod1NavigationWorldRow(1,0x820011u,&inactive)&&!inactive.active);
  checkBytes(0x820011u,&inactive);
  e->inuse=1;assert(!Cod1NavigationInspect(1,0x820011u,NULL,&inactive));
  printf("PASS %u single-byte world changes including inactive rows\n",comparisons);
 }
 assert(fields==128);
 assert(reads==704&&rejects==3520);
 printf("PASS trigger seconds, %d reads and %d refused changes without actor fallback\n",reads,rejects);
 spawnerFields();assert(fields==128+257);
 modelFields();assert(fields==128+257+257);
 healthFields();assert(fields==128+257+257+12);
 checkNavigationSpan();
 checkNavigation();
 checkEmptyRecords();
 checkFreshNavigationImage();
 checkNavigationTransitions();
 checkHelperGates();
 printf("PASS world rows=%d refused=%d flags=%d\n",passed,rejected,fields);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    src = (GAME / "g_cod1_navigation_world.inc").read_text(encoding="utf-8")
    registry = (GAME / "g_cod1_path_entity_registry.inc").read_text(encoding="utf-8")
    trigger = (GAME / "g_trigger.c").read_text(encoding="utf-8")
    body = (trigger[trigger.index("uint32_t G_Cod1TriggerMultipleContents(int f)"):].split("\n}", 1)[0] + "\n}\n" +
            registry[registry.index("static int Cod1MultipleBound("):registry.index("void G_Cod1PathTriggerMultipleBorn(")])
    host = (GAME / "gsc_host/g_cod1_actor_bootstrap_host.inc").read_text(encoding="utf-8")
    health = (GAME / "g_cod1_health_mask.inc").read_text(encoding="utf-8")
    fields = (health[health.index("typedef struct {"):health.index("static int Cod1HealthResource(")] +
              registry[registry.index("static int Cod1PathEntitySpawnerCurrent("):registry.index("static int Cod1PathEntityBrushBorn(")] +
              host[host.index("static int Cod1CampaignModelValue("):host.index('#include "../g_cod1_vehicle.h"', host.index("static int Cod1MapModelRead("))])
    a = host.index("static int Cod1CampaignFieldRead(")
    fields += "\n" + host[a:host.index("\n}", a) + 2]
    row = (src[src.index("typedef struct {int active,kind;"):src.index("/* Keep the original constructor receipt.")] +
           src[src.index("enum { C1NW_TRIGGER="):].split(";", 1)[0] + ";\n" +
           src[src.index("static int Cod1NavigationObserveRun("):src.index('#include "g_cod1_contact_world.inc"')])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        fx = (GAME / "gsc_host/g_cod1_loop_fx_host.inc").read_text(encoding="utf-8")
        loop = fx[fx.index("static const char gscTestLoopClass"):fx.index("static int GscTestLoopScene(")]
        loop += fx[fx.index("static uint64_t GscTestLoopNavigation("):fx.index("static int GscTestLoopResource(")]
        (path / "loop.inc").write_text(loop, encoding="utf-8")
        runtime = (GAME / "gsc_host/g_cod1_script_model_thread.inc").read_text(encoding="utf-8")
        i = runtime.index("static int ScriptModelThreadCurrent(")
        masks = runtime[i:runtime.index("\n}", i) + 2] + "\n"
        masks += runtime[runtime.index("int G_Cod1RuntimeScriptContents("):]
        gun = (GAME / "gsc_host/g_cod1_turret_host.inc").read_text(encoding="utf-8")
        start = gun.index("static int TurretBodyClass(const C1TRecord *r,")
        masks += "\n#define Q_stricmp _stricmp\n" + gun[start:gun.index("\n}", start)+2] + "\n"
        masks += (GAME / "gsc_host/g_cod1_turret_navigation_mask.inc").read_text(encoding="utf-8")
        (path / "masks.inc").write_text(masks, encoding="utf-8")
        (path / "row.inc").write_text(row, encoding="utf-8")
        (path / "fields.inc").write_text(fields, encoding="utf-8")
        (path / "channels.inc").write_text(body, encoding="utf-8")
        (path / "world.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", *flags,
                        "/I"+str(ROOT / "src/game"), "world.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "world.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
