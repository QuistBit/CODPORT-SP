"""Verify typed Actor flag reads and lossless int32 writes through both field setters."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
BASE = ROOT / "src/game"

CHECK = r"""
#include <assert.h>
#include <fenv.h>
#include <limits.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gsc_fixture.h"

#pragma fenv_access(on)

/* One allocated Actor and its Sentient. Keep the actual field selectors,
 * write callbacks and topology checks. No weapons, team or model changes. */
enum { V_UNDEFINED,V_STRING,V_LOCALIZED_STRING,V_VECTOR,V_NUMBER,V_ENTITY,V_ARRAY,V_STRUCT,V_FUNCTION };
typedef struct {
 int kind,integer,integer_exact;
 int32_t integer_value;
 float number,vector[3];
 char str[128];
} Value;
#define Cod1ModelLegacyInt(n,i) 0
@EXPORT@
@PROMOTION@
enum { COD1_ACTOR_CAPACITY=1,COD1_ACTOR_LEASE_ACTOR=1,SVF_NOCLIENT=1,
       SVF_CASTAI=2,SVF_BOT=4,CONTENTS_BODY=8,MASK_PLAYERSOLID=12 };
typedef struct {
 GscEntityRef entity;
 uint64_t serial;
 unsigned actorIndex,sentientIndex,kind;
} cod1ActorLease_t;
typedef struct { char name[128],weapon[128]; int namePresent,weaponPresent; } cod1ActorScriptStrings_t;
typedef struct { int health,maxhealth; } cod1ActorNativeEntityDefaults_t;
typedef struct {
  cod1ActorNativeEntityDefaults_t entity;
  struct { float lookforward[3],lookright[3],lookup[3]; } orientation;
  struct {
   float accuracy,accuracystationarymod;
   int pacifist,dropweapon,dontavoidplayer,drawoncompass;
   uint8_t useable;
   uint16_t chainfallback;
  } actor;
} cod1ActorNativeData_t;
typedef struct {
 uint64_t serial;
 unsigned sentientIndex;
 int alive,initialized,nativeDataInitialized,modelBusy,modelMethodBusy,allowDeathCC;
 int damageStateUnavailable,damageLocation230;
 GscEntityRef grenade1164;
 struct { int linked,busy; } spatial;
 struct { int busy,active,model; } motion;
 struct { int mounted,currentStack[2]; } turretMount;
 struct { unsigned command_count; } critical;
 struct { uint64_t frame; } mapPath;
 struct { int timer28,currentSource,entered,invalid;uint64_t lastSelectionFrame,selectionSerial,actorSerial; } scriptedController;
 int pathPlanning;
 struct { int busy; } dobj;
 struct { struct {
  float maxsightdistsqrd,grenadeawareness,walkdist,interval;
  int suppressionwait,followmin,followmax;
 } allocation; int lifeWords[16]; } defaults;
 cod1ActorNativeData_t nativeData;
 struct { float bravery; int grenadeAmmo; unsigned grenadeWeaponIndex; } trainingFields;
 cod1ActorScriptStrings_t scriptStrings;
} cod1ActorRecord_t;
typedef struct {
 int ignoreMe30;
 struct { unsigned node0040,node004c; } rawGoal;
 uint64_t chainGraph,claimGraph;
 struct { float scariness,goalradius,goalradiusSquared; int threatbias;unsigned team; } defaults;
} cod1SentientRecord_t;
typedef struct {
 float delay;
 int client,neverFree,health,clipmask,physicsObject,spawnflags,radius;
 char *targetname;
 struct { int linked,svFlags,contents,bmodel; } r;
 struct { int solid; } s;
} gentity_t;
typedef struct { char string[128]; } cod1ActorModelString_t;
typedef struct { int namePresent,definitionPresent; char name[32]; } cod1ActorRegisteredWeaponRow_t;
static struct { uint64_t receipt; struct {
 unsigned rowCount; cod1ActorRegisteredWeaponRow_t rows[1];
} table; } cod1ActorWeaponFields;
static struct { int spawning,restarted; } level;
static int cod1ActorWeaponFieldsBusy,cod1EntityReady=1;
static uint64_t cod1EntityEpoch=100,cod1ActorWeaponFieldsEpoch,cod1ActorEngineSceneBusyEpoch;
static const GscEntityRef owner={100,1,7};
static int cod1ActorByEntity[2]={0,1};
static cod1ActorRecord_t cod1Actors[1];
static cod1SentientRecord_t cod1Sentients[1];
static gentity_t g_entities[2];
typedef struct {
 int kind,loading,releasing,editing;
 float angleLerpRate;
 struct {int pending;} playback;
} ScriptModelThreadOwner;
#define MAX_GENTITIES 2
static ScriptModelThreadOwner scriptModelThreads[MAX_GENTITIES];
static int recordVisiting;
static const GscEntityRef model={100,0,9};
static int ScriptModelThreadCurrent(const GscEntityRef*ref,uint64_t serial){
 return !memcmp(ref,&model,sizeof(model))&&serial==model.generation;
}

#define Q_stricmp _stricmp
#define EntityError(e,n,s) snprintf(e,n,"%s",s)
#define ActorArguments(a,...) ((a)!=NULL)
#define NativeStaticWriteTextField(...) (abort(),0)
typedef struct {
 int extrasPresent,sourceCertified,everChanged;
 struct {uint32_t anglelerprateBits;} stored;
} cod1EntityNativeStaticRecord_t;
static cod1EntityNativeStaticRecord_t rate;
static cod1EntityNativeStaticRecord_t *NativeStaticFind(const GscEntityRef*r){
 return !memcmp(r,&owner,sizeof(owner))?&rate:NULL;
}
#define ActorMapAvailable() 1
static int deathLifetime,deathSource,faceBound;
#define ActorDeathLifetime(a) (deathLifetime&&!(a)->alive)
#define ActorMapDeathSource(a) (deathSource&&ActorDeathLifetime(a))
#define ActorMapFaceBound(i) (faceBound&&(i)==0)
#define ActorMapPendingCommand(...) 0
#define ActorMapInitDeath(...) 0
#define ActorMapCustomDeathPose(...) 0
#define ActorMapScriptedDeathPose(...) 0
#define ActorMapGunnerDeath(...) 0
#define GSC_MAP_DEATH 17
static const void *protectedCell;
#define ScriptSentientProtected(p,n) (protectedCell&&(const void*)(p)==protectedCell)
#define ActorOverlap(...) 0
#define ScriptSentientOwner(x) cod1Sentients
#define G_Printf(...) ((void)0)
#define G_Cod1ActorConvertModelValue(v,t,e,n) ((void)(t),0)
#define G_Cod1ActorSetTeam(...) 0
#define ActorWeaponAuthorityCurrent(...) 0
#define ActorWeaponTextEqual(...) 0
#define ActorTrainingCurrent(...) 0
#define G_Cod1EntitySameAllocation(r) EntityValidate(NULL,r)
static int EntityValidate(void *u,const GscEntityRef*r){
 return r->epoch==cod1EntityEpoch&&r->slot==owner.slot&&r->generation==owner.generation;
}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 return l->serial==42&&!l->actorIndex&&!l->sentientIndex&&EntityValidate(NULL,&l->entity);
}
/* Keep the actual read dispatcher and both topologies. The unrelated
 * damage, node, surface, orientation and string providers are inert. */
typedef struct { unsigned index; } C1AC14Node;
#define ActorDamageFieldOwner(...) 0
#define NativeStaticReadTextField(...) 0
#define C1_DAMAGE_LOCATION_COUNT 1
#define G_Cod1DamageTableCurrent(...) 0
#define cod1DamageNames ((const char*const[]){"unused"})
#define ActorDamageTakenRead(...) 0
#define ActorDamageYawRead(...) 0
#define ActorDamageDirectionRead(...) 0
#define C1Surface14_Name(...) ""
#define ActorDesiredAngleRead(...) 0
#define GscFieldNode14Name(...) 0
#define ActorClaimRead(...) 0
#define G_Cod1SentientNodeRef(...) ((GscNodeRef){0})
#define GSC_FIELD_NODE14 11
#define ActorScriptTeamName(...) NULL
@HOST@

static const struct { const char *name;float *cell; } fields[]={
 {"bravery",&cod1Actors->trainingFields.bravery},
 {"maxsightdistsqrd",&cod1Actors->defaults.allocation.maxsightdistsqrd},
 {"interval",&cod1Actors->defaults.allocation.interval},
 {"walkDist",&cod1Actors->defaults.allocation.walkdist},
 {"accuracy",&cod1Actors->nativeData.actor.accuracy},
 {"accuracystationarymod",&cod1Actors->nativeData.actor.accuracystationarymod},
 {"scariness",&cod1Sentients->defaults.scariness},
 {"delay",&g_entities[1].delay}
};
static unsigned accepted,refused;
static uint32_t bits(float *p){
 uint32_t result;memcpy(&result,p,sizeof(result));return result;
}
static int write_field(const GscEntityRef*r,const char *name,const GscStringCastValue*v){
 char error[128]={0};
 GscStringCastValue before=*v;
 int result=ActorTrainingWrite(NULL,r,name,v,error,sizeof(error));
 assert(!memcmp(v,&before,sizeof(*v)));
 return result;
}
static GscStringCastValue integer_value(int32_t n){
 Value vm={0};GscStringCastValue value;
 vm.kind=V_NUMBER;vm.integer=vm.integer_exact=1;vm.integer_value=n;
 assert(entity_field_export(&vm,&value)&&value.type==5&&value.integer==n);
 return value;
}
/* An integer is exact iff its odd part fits the binary32 significand.
 * Compare the payload against E0081 in all four declared rounding modes. */
static void check(int32_t n,unsigned count){
 GscStringCastValue v=integer_value(n);
 uint64_t odd=n<0?-(int64_t)n:(int64_t)n;
 uint32_t expected,rounded;
 while(odd&&!(odd&1))odd>>=1;
 const int exact=odd<UINT64_C(0x1000000);
 assert(native_getfloat_int32_bits(n,GSC_FLOAT_ROUND_NEAREST,&expected));
 int same=1;
 for(unsigned rc=1;rc<=3;rc++){
  assert(native_getfloat_int32_bits(n,rc,&rounded));
  if(rounded!=expected)same=0;
 }
 assert(same==exact);
 for(unsigned i=0;i<count;i++){
  float *cell=fields[i].cell;
  *cell=-0.25f;
  uint32_t before=bits(cell);
  int ok=write_field(&owner,fields[i].name,&v);
  assert(ok==exact);
  assert(bits(cell)==(exact?expected:before));
  if(exact)++accepted;else ++refused;
 }
}
static void flags(void){
 static const int32_t masks[]={0,4,0x01000002,INT32_MIN,INT32_MAX,-1};
 const GscStringCastValue before=integer_value(301);
 char error[128]={0};
 for(int runtime=0;runtime<=1;runtime++){
  GscStringCastValue out=before;
  GscEntityRef stale=owner;
  #define READ_FLAGS(who) ActorScriptFieldReadSelected(runtime,NULL,&(who),"sPawnFlags",&out,error,sizeof(error))
  for(unsigned i=0;i<sizeof(masks)/sizeof(*masks);i++){
   g_entities[0].spawnflags=1;
   g_entities[owner.slot].spawnflags=masks[i];
   assert(READ_FLAGS(owner)&&out.type==5&&out.integer==masks[i]);
   assert(!write_field(&owner,"spawnflags",&before));
   assert(g_entities[owner.slot].spawnflags==masks[i]);
  }
  out=before;
  stale.generation++;assert(!READ_FLAGS(stale));
  stale=owner;stale.epoch++;assert(!READ_FLAGS(stale));
  assert(!READ_FLAGS(model));
  level.restarted=1;assert(!READ_FLAGS(owner));level.restarted=0;
  level.spawning=1;assert(!READ_FLAGS(owner));level.spawning=0;
  cod1ActorByEntity[1]=0;assert(!READ_FLAGS(owner));cod1ActorByEntity[1]=1;
  cod1Actors->serial++;assert(!READ_FLAGS(owner));cod1Actors->serial--;
  cod1Actors->alive=0;assert(!READ_FLAGS(owner));cod1Actors->alive=1;
  cod1Actors->modelBusy=1;assert(!READ_FLAGS(owner));cod1Actors->modelBusy=0;
  protectedCell=&out;assert(!READ_FLAGS(owner));
  protectedCell=error;assert(!READ_FLAGS(owner));protectedCell=NULL;
  assert(!memcmp(&out,&before,sizeof(out)));
  #undef READ_FLAGS
 }
}
static void entityRadius(void){
 const int32_t values[]={8,0,-1,INT32_MIN,INT32_MAX};
 GscEntityRef stale=owner;char error[128]={0};
 ++stale.generation;
 cod1Sentients->defaults.goalradius=16;
 cod1Sentients->defaults.goalradiusSquared=256;
 g_entities[0].radius=71;
 for(unsigned i=0;i<sizeof(values)/sizeof(values[0]);i++){
  GscStringCastValue v=integer_value(values[i]),out={0};
  assert(write_field(&owner,"RaDius",&v));
  for(int mode=0;mode<=1;++mode){
   assert(ActorScriptFieldReadSelected(mode,NULL,&owner,"radius",&out,error,sizeof(error)));
   assert(out.type==5&&out.integer==values[i]);
   assert(!ActorScriptFieldReadSelected(mode,NULL,&stale,"radius",&out,error,sizeof(error)));
  }
  v.integer=17;assert(!write_field(&stale,"radius",&v));
  v.type=4;v.number=1.5f;assert(!write_field(&owner,"radius",&v));
  assert(g_entities[owner.slot].radius==values[i]&&g_entities[0].radius==71);
  assert(cod1Sentients->defaults.goalradius==16&&cod1Sentients->defaults.goalradiusSquared==256);
 }
}
static void controls(void){
 flags();entityRadius();
 const uint32_t fp[]={0,0x80000000u,0x3e800000u,0x4f000000u,0xff7fffffu,0x7f800000u,0xff800000u,0x7fc00000u};
 GscStringCastValue v={0};
 for(unsigned i=0;i<sizeof(fields)/sizeof(fields[0]);i++){
  float *cell=fields[i].cell;
  *cell=1.5f;
  for(unsigned k=0;k<sizeof(fp)/sizeof(fp[0]);k++){
   int valid=(fp[k]&0x7f800000u)!=0x7f800000u;
   uint32_t before=bits(cell);
   v.type=4;memcpy(&v.number,fp+k,4);
   assert(write_field(&owner,fields[i].name,&v)==valid);
   assert(bits(cell)==(valid?fp[k]:before));
  }
  for(unsigned tag=0;tag<=9;tag++){
   if(tag==4||tag==5)continue;
   uint32_t before=bits(cell);
   v.type=tag;assert(!write_field(&owner,fields[i].name,&v)&&bits(cell)==before);
  }
  GscEntityRef stale=owner;stale.generation++;
  v=integer_value(100000000);
  uint32_t before=bits(cell);
  assert(!write_field(&stale,fields[i].name,&v));
  cod1ActorWeaponFieldsBusy=1;assert(!write_field(&owner,fields[i].name,&v));cod1ActorWeaponFieldsBusy=0;
  cod1Actors->serial++;assert(!write_field(&owner,fields[i].name,&v));cod1Actors->serial--;
  level.restarted=1;assert(!write_field(&owner,fields[i].name,&v));level.restarted=0;
  cod1Actors->alive=0;assert(!write_field(&owner,fields[i].name,&v));cod1Actors->alive=1;
  assert(bits(cell)==before);
 }
 {
  GscEntityRef stale=owner;stale.generation++;
  v=integer_value(150);rate.sourceCertified=1;
  assert(!write_field(&owner,"angleLerpRate",&v));
  rate.extrasPresent=1;
  assert(!write_field(&stale,"angleLerpRate",&v)&&!rate.everChanged&&rate.sourceCertified);
  assert(write_field(&owner,"angleLerpRate",&v)&&rate.everChanged&&!rate.sourceCertified);
  assert(rate.stored.anglelerprateBits==UINT32_C(0x43160000));
  v=integer_value(-1);assert(!write_field(&owner,"anglelerprate",&v));
  v=integer_value(10001);assert(!write_field(&owner,"anglelerprate",&v));
  assert(rate.stored.anglelerprateBits==UINT32_C(0x43160000));
  v.type=4;v.number=540.f;
  assert(write_field(&owner,"anglelerprate",&v)&&rate.stored.anglelerprateBits==UINT32_C(0x44070000));
  ScriptModelThreadOwner*m=scriptModelThreads+model.slot;
  stale=model;stale.generation++;
  m->kind=1;m->angleLerpRate=540;
  v=integer_value(150);
  assert(write_field(&model,"angleLerpRate",&v)&&m->angleLerpRate==150);
  assert(rate.stored.anglelerprateBits==UINT32_C(0x44070000));
  v=integer_value(30);
  assert(!write_field(&stale,"anglelerprate",&v));
  recordVisiting=1;assert(!write_field(&model,"anglelerprate",&v));recordVisiting=0;
  m->editing=1;assert(!write_field(&model,"anglelerprate",&v));m->editing=0;
  m->playback.pending=1;assert(!write_field(&model,"anglelerprate",&v));m->playback.pending=0;
  m->kind=2;assert(!write_field(&model,"anglelerprate",&v));m->kind=1;
  v=integer_value(-1);assert(!write_field(&model,"anglelerprate",&v));
  assert(m->angleLerpRate==150);
  v=integer_value(0);assert(write_field(&model,"anglelerprate",&v)&&!m->angleLerpRate);
  v=integer_value(100000000);
 }
 /* Sight, travel and firing parameters follow the live actor. */
 cod1Actors->motion.active=cod1Actors->spatial.linked=g_entities[1].r.linked=1;
 g_entities[1].r.contents=CONTENTS_BODY;g_entities[1].clipmask=MASK_PLAYERSOLID;
 flags();
 for(unsigned i=0;i<sizeof(fields)/sizeof(fields[0]);i++){
  assert(write_field(&owner,fields[i].name,&v)==(i>=1&&i<=5));
  cod1Actors->motion.busy=1;assert(!write_field(&owner,fields[i].name,&v));cod1Actors->motion.busy=0;
 }
 for(unsigned i=4;i<=5;++i){
  GscEntityRef stale=owner;++stale.generation;
  v=integer_value(0);
  *fields[i].cell=.5f;
  assert(!write_field(&stale,fields[i].name,&v));
  g_entities[1].r.linked=0;assert(!write_field(&owner,fields[i].name,&v));g_entities[1].r.linked=1;
  assert(*fields[i].cell==.5f&&write_field(&owner,fields[i].name,&v)&&*fields[i].cell==0.f);
 }
 v=integer_value(1);
 assert(write_field(&owner,"health",&v)&&g_entities[1].health==1);
 assert(cod1Actors->nativeData.entity.health==1&&cod1Actors->nativeData.entity.maxhealth==1);
 v=integer_value(50);
 assert(write_field(&owner,"maxhealth",&v)&&cod1Actors->nativeData.entity.maxhealth==50&&g_entities[1].health==1);
 cod1Actors->motion.busy=1;assert(!write_field(&owner,"health",&v));cod1Actors->motion.busy=0;
 g_entities[1].r.linked=0;assert(!write_field(&owner,"health",&v));g_entities[1].r.linked=1;
 v=integer_value(0);assert(!write_field(&owner,"health",&v)&&g_entities[1].health==1);
 cod1Actors->motion.active=cod1Actors->spatial.linked=g_entities[1].r.linked=0;
 g_entities[1].r.contents=0;
 /* Health, ammo and special fields must keep their own conversions. */
 v=integer_value(INT32_MAX);
 assert(write_field(&owner,"health",&v)&&g_entities[1].health==INT32_MAX);
 assert(write_field(&owner,"grenadeammo",&v)&&cod1Actors->trainingFields.grenadeAmmo==INT32_MAX);
 assert(!write_field(&owner,"grenadeawareness",&v));
 v.type=4;v.number=2147483648.0f;
 assert(!write_field(&owner,"health",&v)&&g_entities[1].health==INT32_MAX);
 v.number=4.75f;assert(write_field(&owner,"health",&v)&&g_entities[1].health==4);
}
static void pending_useable(void){
 cod1ActorRecord_t*a=cod1Actors,expected;
 GscEntityRef stale=owner;
 GscStringCastValue v=integer_value(0);
 memset(a,0,sizeof(*a));a->nativeDataInitialized=a->spatial.linked=1;
 a->serial=42;a->turretMount.currentStack[0]=2;
 a->critical.command_count=1;a->nativeData.actor.useable=1;
 deathLifetime=1;expected=*a;
 ++stale.generation;
 assert(!write_field(&stale,"useable",&v));
 assert(!write_field(&owner,"chainfallback",&v)&&!write_field(&owner,"health",&v));
#define REJECT(field,bad) do{unsigned char save[sizeof(field)];memcpy(save,&(field),sizeof(field)); \
 (field)=(bad);assert(!write_field(&owner,"useable",&v));memcpy(&(field),save,sizeof(field)); \
 assert(!memcmp(&expected,a,sizeof(expected)));}while(0)
 REJECT(deathLifetime,0);REJECT(a->critical.command_count,0);
 REJECT(a->turretMount.mounted,1);REJECT(a->spatial.linked,0);REJECT(a->motion.busy,1);
 REJECT(a->dobj.busy,1);REJECT(a->modelBusy,1);REJECT(a->serial,43);REJECT(cod1ActorByEntity[1],0);
 REJECT(cod1ActorEngineSceneBusyEpoch,owner.epoch);REJECT(level.restarted,1);REJECT(level.spawning,1);
 REJECT(v.integer,1);REJECT(v.integer,256);REJECT(v.integer,-1);REJECT(v.type,4);
#undef REJECT
 expected.nativeData.actor.useable=0;
 assert(write_field(&owner,"UseAble",&v)&&!memcmp(&expected,a,sizeof(expected)));
 assert(write_field(&owner,"useable",&v)&&!memcmp(&expected,a,sizeof(expected)));
 v=integer_value(32);
 assert(write_field(&owner,"goalradius",&v)&&cod1Sentients->defaults.goalradius==32.f&&
        cod1Sentients->defaults.goalradiusSquared==1024.f&&!memcmp(&expected,a,sizeof(expected)));
 deathLifetime=0;
 puts("PASS clear detached useable byte before queued death, unchanged actor and separate radius store");
}
static void falling_interval(void){
 cod1ActorRecord_t*a=cod1Actors,expected;
 GscEntityRef stale=owner;
 GscStringCastValue v=integer_value(8),out=v;
 char error[128]={0};
 memset(a,0,sizeof(*a));a->nativeDataInitialized=a->spatial.linked=1;
 a->serial=a->scriptedController.actorSerial=42;
 a->turretMount.currentStack[0]=6;
 a->scriptedController.timer28=400;a->scriptedController.currentSource=GSC_MAP_DEATH;
 a->scriptedController.lastSelectionFrame=a->mapPath.frame=331;
 a->scriptedController.entered=1;a->scriptedController.selectionSerial=2;
 deathLifetime=deathSource=faceBound=1;
 for(unsigned team=0;team<=4;++team){
  cod1Sentients->defaults.team=team;
  a->defaults.allocation.interval=96.f;expected=*a;
  if(team>=1&&team<=3)expected.defaults.allocation.interval=8.f;
  assert(write_field(&owner,"InTeRvAl",&v)==(team>=1&&team<=3));
  assert(!memcmp(&expected,a,sizeof(expected)));
 }
 cod1Sentients->defaults.team=2;
 v.type=4;v.number=8.25f;expected=*a;expected.defaults.allocation.interval=v.number;
 assert(write_field(&owner,"interval",&v)&&!memcmp(&expected,a,sizeof(expected)));
 v=integer_value(8);++stale.generation;
 assert(!write_field(&stale,"interval",&v));
 assert(!ActorScriptFieldReadSelected(1,NULL,&owner,"interval",&out,error,sizeof(error)));
 assert(!write_field(&owner,"walkdist",&v)&&!write_field(&owner,"maxsightdistsqrd",&v));
 assert(!write_field(&owner,"accuracy",&v)&&!write_field(&owner,"health",&v));
#define DENY(field,bad) do{unsigned char save[sizeof(field)];memcpy(save,&(field),sizeof(field)); \
 (field)=(bad);assert(!write_field(&owner,"interval",&v));memcpy(&(field),save,sizeof(field)); \
 assert(!memcmp(&expected,a,sizeof(expected)));}while(0)
 DENY(cod1EntityReady,0);DENY(level.spawning,1);DENY(level.restarted,1);
 DENY(cod1ActorEngineSceneBusyEpoch,owner.epoch);DENY(cod1ActorByEntity[1],0);
 DENY(a->serial,43);DENY(a->sentientIndex,1);DENY(a->nativeDataInitialized,0);
 DENY(a->spatial.linked,0);DENY(a->spatial.busy,1);DENY(a->modelBusy,1);DENY(a->dobj.busy,1);
 DENY(a->motion.active,1);DENY(a->motion.model,1);DENY(a->motion.busy,1);DENY(a->pathPlanning,1);
 DENY(a->turretMount.currentStack[0],4);DENY(a->turretMount.mounted,1);
 DENY(a->scriptedController.timer28,401);DENY(a->scriptedController.currentSource,2);
 DENY(a->scriptedController.selectionSerial,0);DENY(a->scriptedController.lastSelectionFrame,332);
 DENY(a->scriptedController.actorSerial,43);DENY(a->scriptedController.invalid,1);DENY(a->scriptedController.entered,0);
 DENY(deathSource,0);DENY(deathLifetime,0);DENY(faceBound,0);
 DENY(v.integer,16777217);DENY(v.type,1);
 v.type=4;DENY(v.number,NAN);DENY(v.number,INFINITY);
#undef DENY
 puts("PASS active death interval through the team census, exact scalar only, 32 invalid inputs or owners");
}
int main(void){
 const int modes[]={FE_TONEAREST,FE_DOWNWARD,FE_UPWARD,FE_TOWARDZERO};
 const int32_t edges[]={INT32_MIN,INT32_MIN+1,INT32_MAX,INT32_MAX-127,-50000000,-16777217,
  -16777216,-1,0,1,16777215,16777216,16777217,16777218,50000000,100000000,1215752192,1410065407};
 int saved=fegetround();
 cod1Actors->serial=42;cod1Actors->alive=cod1Actors->nativeDataInitialized=1;
 g_entities[1].r.svFlags=SVF_NOCLIENT;
 GscStringCastValue first=integer_value(50000000),second=integer_value(100000000);
 int bravery=write_field(&owner,"bravery",&first);
 int sight=write_field(&owner,"maxsightdistsqrd",&second);
 if(!bravery||!sight){
  fprintf(stderr,"valid int32 field refused: bravery=%d maxsightdistsqrd=%d\n",bravery,sight);return 1;
 }
 for(unsigned i=0;i<4;i++){
  assert(fesetround(modes[i])==0&&fegetround()==modes[i]);
  for(unsigned k=0;k<sizeof(edges)/sizeof(edges[0]);k++)check(edges[k],sizeof(fields)/sizeof(fields[0]));
  for(unsigned p=0;p<=31;p++){
   int64_t center=INT64_C(1)<<p;
   for(int delta=-129;delta<=129;delta++){
    int64_t n=center+delta;
    if(n<=INT32_MAX)check((int32_t)n,2);
    if(-n>=INT32_MIN)check((int32_t)-n,2);
   }
  }
  assert(fegetround()==modes[i]);
 }
 assert(fesetround(saved)==0);
 controls();
 pending_useable();
 falling_interval();
 printf("PASS exact Actor floats: %u exact, %u inexact, 8 fields, 4 rounding modes and owner checks\n",accepted,refused);
 return 0;
}
"""


def function(text, name):
    start = re.search(r"^static [^;\n{}]*\b" + name + r"\([^;{}]*\)\s*\{", text, re.M).start()
    return text[start:text.index("\n}", start) + 2]


def source():
    def read(rel):
        path = GAME / rel
        return (path if path.exists() else BASE / rel).read_text(encoding="utf-8")

    fields = read("gsc_host/g_cod1_actor_script_fields.inc")
    weapons = read("gsc_host/g_cod1_actor_weapon_fields.inc")
    dobj = read("gsc_host/g_cod1_actor_dobj.inc")
    promotion = read("cod1_gsc/gsc_float_arithmetic.inc")
    vm = read("cod1_gsc/gsc_vm_entity_fields.inc")
    code = CHECK.replace("@EXPORT@", function(vm, "entity_field_export"))
    code = code.replace("@PROMOTION@", "\n".join(function(promotion, name) for name in (
        "float_arithmetic_round", "native_getfloat_int32_bits")))
    host = [function(dobj, name) for name in ("ActorHiddenTopology", "ActorTopologyStageValid")]
    goals = read("gsc_host/g_cod1_actor_goal.inc")
    host.extend(function(goals, name) for name in ("ActorClockLease", "ActorGoalLease"))
    host.append(function(read("gsc_host/g_cod1_actor_map_ready.inc"), "ActorMapFallingLease"))
    # No cover controller or death clock is installed in this scalar fixture.
    host.append("static int ActorMapPendingCoverRead(const GscEntityRef*r,const char*n,cod1ActorLease_t*l){return 0;}")
    host.extend(function(fields, name) for name in (
        "ActorScriptLease", "ActorPoseLease", "ActorScriptExactFloat", "ActorScriptFloat",
        "ActorScriptFlagCell", "ActorScriptInt32Cell", "ActorScriptShort16Cell", "ActorScriptByteCell",
        "ActorScriptInteger", "ActorScriptHealthWrite", "ActorRetainedFieldOwner", "ActorScriptFlagWrite", "ScriptModelAngleRate", "ActorScriptFieldReadSelected", "ActorScriptFieldWrite"))
    host.append(function(weapons, "ActorTrainingWrite"))
    return code.replace("@HOST@", "\n".join(host))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "field.c").write_text(source(), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        includes = ["/I" + str(p) for p in (GAME / "cod1_gsc", GAME, BASE / "cod1_gsc", BASE, BASE.parent / "qcommon")]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:strict",
                        "/D_CRT_SECURE_NO_WARNINGS", *flags, *includes, "field.c",
                        "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "field.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
