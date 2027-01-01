"""Exercise placed guns, spawnTurret, linkto and .angles through both map VMs."""
import argparse
import run_campaign_trigger_link_test as trigger
from pathlib import Path
import subprocess
import tempfile

import run_campaign_player_link_test as player
from run_campaign_player_link_test import ROOT, GAME, span, stage

OWNER = r"""
#include <limits.h>
#include "bg_cod1_weapondef.h"
#include "bg_cod1_turret_constructor14.h"
#include "bg_cod1_turret_target.h"
#include "cod1_precache.h"
typedef struct {
 unsigned epoch,incarnation,id,failed,registered[2],complete[2];
 GscSession*session;
}GscTestItemScene;
static GscTestItemScene gscTestItem;
static int gscTestStopRequested,gscTestCompleted;
static GscSession*gscTestSession;
static uint64_t gscTestId;
static unsigned revision;
static cwDef_t def;
unsigned CW_RegistryRevision(void){return revision;}
const cwDef_t*CW_Get(int i){return i?NULL:&def;}
static int GscTurretPrecachePrivate(const void*p,size_t n){return 0;}
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int G_Cod1EntityCapture(gentity_t*e,GscEntityRef*r){
 if(e!=g_entities+DUMMY)return 0;*r=dummy;return e->inuse;
}
static int EntityPlayerAngles(const GscEntityRef*r,const float*angles,char*error,size_t n){abort();return 0;}
#define EntityBrushPose(...) (abort(),0)
#define G_Cod1ItemLifecycleOwns(q) 0
#define G_Cod1ItemLifecycleSetAngles(...) 0
/* Any ET_ITEM health dispatch here is a failed turret/brush test. */
#define G_Cod1ScriptHealthOwner(...) (abort(),0)
#define G_Cod1ScriptHealthPose(...) (abort(),0)
#define G_Cod1PathTriggerRelink(...) (abort(),0)
#define G_Cod1GscTestCarbineSpawnAllowed(...) 0
#define cod1CarbineSpawn 0
#define cod1CarbineSpawnEpoch 0
#define cod1EntityEpoch 51
#define EntityValidate(u,r) G_Cod1EntitySameAllocation(r)
#define EntityDiagnosticsEnabled() 0
#define G_Cod1EntityStorageProtected(p,n) 0
#define EntityControlSetOrigin(...) (abort(),0)
#define G_Cod1VehicleOriginField(...) (abort(),0)
#define G_Cod1PlayerSetOrigin(...) (abort(),0)
int G_Cod1TurretPlacedOwner(const GscEntityRef*);
int G_Cod1TurretFactorySetOrigin(const GscEntityRef*,const float[3]);
#define ActorTeleportPublish(r) 1
#define G_Cod1PlayerLinkScale(...) 0
int G_Cod1PlayerLinkReady(const GscEntityRef*r){return 0;}
void trap_LinkEntity(gentity_t*e){
 assert(e==g_entities+DUMMY);
 updates++;e->r.linked=qtrue;
 if(scenario==5)dummy.generation++;
 if(scenario>=35){
  ++e->r.linkcount;e->s.solid=0;
  for(int k=0;k<3;k++){
   e->r.absmin[k]=(e->r.currentOrigin[k]+e->r.mins[k])-1;
   e->r.absmax[k]=(e->r.currentOrigin[k]+e->r.maxs[k])+1;
  }
  if(updates==1){
   float other[3]={5,6,7};
   assert(e->s.apos.trType==TR_INTERPOLATE&&e->s.pos.trType==TR_STATIONARY);
   assert(e->r.currentOrigin[1]==8&&e->s.origin[2]==7);
   assert(!G_Cod1TurretFactorySetOrigin(&dummy,other));
   if(scenario==36){++dummy.generation;e->r.currentOrigin[1]=123;}
   if(scenario==37)e->s.apos.trBase[0]++;
   if(scenario==38)e->r.absmin[0]++;
   if(scenario==39)e->r.linked=qfalse;
   if(scenario==40)++revision;
  }
 }
}
"""
PLACED = r"""
int Q_stricmpn(const char*a,const char*b,int n){return _strnicmp(a,b,n);}
static int gscTestItemInitialization,modelChecks;
#define GscTestItemCurrent(s) ((s)->session==gscTestSession&&(s)->id==gscTestId)
#define GscTestError(...) abort()
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t*p){abort();return 0;}
int trap_Cod1ModelResourceReference(const cod1ModelResourceReference_t*in,cod1ModelResourceReference_t*out){
 assert(!strcmp(in->name,"xmodel/probe_bipod"));
 *out=*in;
 if(in->operation==COD1_MODEL_RESOURCE_QUERY){
  assert(!in->slot);out->slot=5;out->scene=7;
 }else assert(in->operation==COD1_MODEL_RESOURCE_VALIDATE&&in->slot==5&&in->scene==7);
 modelChecks++;
 return 1;
}
int G_Cod1ScriptModelResolve(const char*name,const char**path){
 assert(!strcmp(name,"xmodel/probe_bipod"));*path="xmodel/probe_bipod";return 7;
}
#include "gsc_host/g_cod1_turret_factory_model.inc"
#include "bg_cod1_turret_pose.h"
#include "bg_cod1_turret_bipod.h"
#include "bg_cod1_turret_wire.h"
typedef struct {uint64_t serial;GscEntityRef owner;} Cod1ObservationTarget;
@RECORD@
static C1TRecord cod1Turrets[C1T_CAPACITY];
static unsigned cod1TurretResourceEpoch,cod1TurretAnimatedSkeleton;
static unsigned cod1TurretBusy,cod1TurretFrameBusyEpoch,cod1TurretMountBusyEpoch;
static int cod1SentientByEntity[MAX_GENTITIES];
static struct { int busy; }cod1TurretAnimationOperation;
typedef struct {GscEntityRef entity;int actorIndex;} cod1ActorLease_t;
typedef struct {
 int mounted,currentTop,currentStack[2];GscEntityRef occupiedGun,requestedGun;
 float parentOrigin[3],parentAngles[3],actorOrigin[3],actorAngles[3],relativeOrigin[3];
} cod1ActorTurretMount_t;
static struct { cod1ActorTurretMount_t turretMount; }cod1Actors[1];
static const GscEntityRef shooter={51,DUMMY+1,19};
static int TurretMountOccupantLease(const GscEntityRef*ref,cod1ActorLease_t*lease){
 if(!EntityLinkSame(ref,&shooter)||!g_entities[shooter.slot].inuse)return 0;
 lease->entity=shooter;lease->actorIndex=0;return 1;
}
#define TurretStoragePrivate(p,n) 0
#define G_Cod1ActorPresenceRead(r,a,b,n) (*(a)=cod1ActorByEntity[(r)->slot],1)
#define Q_stricmp _stricmp
#define ActorRefEqual(a,b) EntityLinkSame(a,b)
/* Only an NPC participates in the link transactions in this fixture. */
static int TurretPlayerOwnerCurrent(C1TRecord*r,int now,GscEntityRef*out){
 assert(0);return 0;
}
@FIND@
@BODYCLASS@
@OWNER@
@MASK@
@MOUNT@
@VISIBILITY@
@LINK@
static void placed(void){
 C1TRecord*r=cod1Turrets;
 gentity_t*e=g_entities+DUMMY;
 memset(cod1Actors,0,sizeof(cod1Actors));
 cod1TurretResourceEpoch=dummy.epoch;cod1TurretAnimatedSkeleton=1;
 cod1TurretBusy=cod1TurretFrameBusyEpoch=cod1TurretMountBusyEpoch=cod1TurretAnimationOperation.busy=0;
 memset(r,0,sizeof(*r));r->owner=dummy;r->used=1;r->modelIndex=5;r->nativeContents=0x200004;
 r->poseTick=scenario==24?level.time:level.time-50;r->pose.bones=13;r->pose.flash=5;r->pose.q[5][3]=1;r->pose.p[5][0]=4;
 r->tracking.flags=0x1003u;r->handler=12;r->due=level.time+50;
 e->s.number=DUMMY;e->inuse=qtrue;e->s.eType=ET_GENERAL;e->s.modelindex=r->modelIndex;
 e->classname="misc_mg42";e->scriptStatus.scriptEventIndex=-1;e->r.linked=qtrue;
 e->r.svFlags=SVF_USE_CURRENT_ORIGIN;e->s.cod1TurretVersion=COD1_TURRET_WIRE_VERSION;
 e->s.cod1TurretGeneration=dummy.generation;e->s.cod1TurretEpochLo=dummy.epoch;e->s.cod1TurretTick=r->poseTick;
 e->s.origin[0]=2;e->s.origin[1]=2;e->s.origin[2]=3;G_SetOrigin(e,e->s.origin);G_SetAngle(e,e->s.angles);
 assert(C1TP_WorldFlash(&r->pose,e->r.currentOrigin,e->r.currentAngles,&r->flash));
 if(scenario!=9&&scenario!=10){
  g_entities[CAR].s.density=COD1_SCRIPT_MODEL_NET_MARKER;
  g_entities[CAR].classname="script_model";
 }
 if(scenario==24){r->turretClass=1;e->classname="misc_turret";}
 assert(EntityLinkCapable(&dummy)&&!G_Cod1TurretFactoryOwns(&dummy));
 switch(scenario){
  case 11:e->classname="misc_turret";break;
  case 12:r->owner.generation++;break;
  case 13:e->s.cod1TurretEpochLo++;break;
  case 14:e->s.modelindex++;break;
  case 15:e->s.cod1TurretVersion=0;break;
  case 16:gscFactoryTurretSerial=4;gscFactoryTurrets->present=1;gscFactoryTurrets->owner=dummy;break;
  case 25:e->s.pos.trBase[0]++;break;
  case 26:cod1TurretBusy=1;break;
  case 27:e->s.cod1TurretTick++;break;
  case 28:cod1TurretMountBusyEpoch=1;break;
  case 29:cod1TurretAnimationOperation.busy=1;break;
  case 30:cod1TurretFrameBusyEpoch=1;break;
  case 31:r->nativeContents=0;break;
  case 32:e->tagName="tag_other";break;
 }
}
"""
CHECK = r"""
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/trip.gsc"))
  text="main(){m=getent(\"m\",\"targetname\");d=getent(\"d\",\"targetname\");maps\\vehicle::mount(d,m);}";
 if(!strcmp(path,"maps/vehicle.gsc"))
  text=scenario>=8&&scenario<=32&&scenario!=9&&scenario!=10?"mount(d,m){d linkto(m);wait 0.05;d unlink();}":
   scenario>=35?"mount(d,m){d.origin=(0,8,7);d.angles=m.angles;d linkto(m,\"tag_test\");wait 0.05;d unlink();}":
   scenario==9?"mount(d,m){d linkto(m,\"tag_test\",(2,0,0),(0,0,0));wait 0.05;d unlink();}":
   scenario==1||scenario==10?"mount(d,m){d linkto(m,\"absent\",(0,0,0),(0,0,0));}":
   "mount(d,m){d linkto(m,\"tag_test\",(2,0,0),(0,0,0));d.angles=(1,2,3);"
   "d.angles=m.angles;wait 0.05;d unlink();}";
 if(!text)return 0;src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static void setup(GscSession*s,uint64_t id){
 GscTurretFactoryRow*r=gscFactoryTurrets;
 C1TS14Weapon weapon={0};C1TS14EntityInput q={0};gentity_t*e=g_entities+DUMMY;
 memset(g_entities,0,sizeof(g_entities));memset(gscFactoryTurrets,0,sizeof(gscFactoryTurrets));
 EntityLinksReset();reads=updates=0;tagX=4;
 level.time=700;level.framenum=20;
 dummy.generation=15;car.generation=12;revision=1;
 gscTestItem.session=gscTestSession=s;gscTestItem.id=gscTestId=id;
 gscTestItem.epoch=42;gscTestItem.incarnation=1;gscTestItem.complete[1]=gscTestItem.registered[1]=1;
 g_entities[CAR].s.density=COD1_VEHICLE_NET_MARKER;
 g_entities[CAR].r.currentOrigin[1]=2;g_entities[CAR].r.currentAngles[1]=90;
 memset(cod1Turrets,0,sizeof(cod1Turrets));
 if(scenario>=8&&scenario<=32){placed();return;}
 r->owner=dummy;r->session=s;r->sessionId=id;r->program=11;r->serial=gscFactoryTurretSerial=9;
 r->itemIncarnation=1;r->itemEpoch=42;r->present=r->committed=1;r->registry=1;r->resource=&def;
 weapon.weaponId=1;q.time=level.time;
 assert(C1TS14_Construct(&weapon,&q,&r->record,&r->spawn));
 r->handler=r->spawn.handler;r->due=r->spawn.nextThink;
 e->classname="misc_turret";e->inuse=e->takedamage=qtrue;
 e->s.eType=ET_GENERAL;e->r.contents=r->spawn.contents;e->r.svFlags=SVF_USE_CURRENT_ORIGIN;
 e->health=r->spawn.health;e->damage=r->spawn.damage;e->r.linked=qtrue;
 VectorCopy(r->spawn.mins,e->r.mins);VectorCopy(r->spawn.maxs,e->r.maxs);
 G_SetOrigin(e,r->spawn.origin);G_SetAngle(e,r->spawn.angles);e->s.apos.trType=TR_INTERPOLATE;
 r->pos=e->s.pos;r->apos=e->s.apos;
 r->modelIndex=e->s.modelindex=6;e->model="xmodel/gun";r->modelPath=e->model;
 strcpy(r->model,e->model);strcpy(r->modelResource.name,e->model);
 r->modelResource.version=COD1_MODEL_RESOURCE_REFERENCE_VERSION;r->modelResource.bytes=sizeof(r->modelResource);
 r->modelResource.operation=COD1_MODEL_RESOURCE_QUERY;r->modelResource.scene=3;r->modelResource.slot=4;
 assert(GscTurretFactoryBody(r)&&EntityLinkCapable(&dummy));
 assert(G_Cod1TurretFactoryNavigation(&dummy)==9);
 if(!scenario){
  GscEntityRef other=dummy;
  GscTurretFactoryRow saved=*r;
  ++other.generation;
  assert(!G_Cod1TurretFactoryNavigation(&other));
  ++r->sessionId;assert(!G_Cod1TurretFactoryNavigation(&dummy));--r->sessionId;
  ++r->itemIncarnation;assert(!G_Cod1TurretFactoryNavigation(&dummy));--r->itemIncarnation;
  gscFactoryTurretBusy=1;assert(!G_Cod1TurretFactoryNavigation(&dummy));gscFactoryTurretBusy=0;
  gscFactoryTurretCancelled=1;assert(!G_Cod1TurretFactoryNavigation(&dummy));gscFactoryTurretCancelled=0;
  r->spawn.contents=e->r.contents=4;assert(!G_Cod1TurretFactoryNavigation(&dummy));
  r->spawn.contents=e->r.contents=saved.spawn.contents;
  e->r.linked=qfalse;assert(!G_Cod1TurretFactoryNavigation(&dummy));e->r.linked=qtrue;
  cod1Turrets[0].owner=dummy;cod1Turrets[0].used=1;
  assert(!G_Cod1TurretFactoryNavigation(&dummy));memset(cod1Turrets,0,sizeof(cod1Turrets));
  r->modelIndex=e->s.modelindex=0;r->modelPath=e->model=NULL;
  r->model[0]=0;r->modelResource.scene=0;
  assert(G_Cod1TurretFactoryNavigation(&dummy)==9);
  *r=saved;e->model=r->modelPath;e->s.modelindex=r->modelIndex;
  /* The rocket's splash can hit the mounted gun as well as the
   * vehicle. It changes neither the constructor nor the other row. */
  assert(e->health==100&&!r->healthLost);
  gscFactoryTurrets[1]=saved;gscFactoryTurrets[1].owner=car;
  e->health-=57;
  assert(!GscTurretFactoryBody(r));
  assert(GscTurretFactoryDamage(&other,e,57)&&!r->healthLost);
  assert(!GscTurretFactoryDamage(&dummy,e,56));
  assert(!GscTurretFactoryDamage(&dummy,e,0));
  assert(!GscTurretFactoryDamage(&dummy,e,-57));
  assert(!GscTurretFactoryDamage(&dummy,g_entities+CAR,57));
  gscFactoryTurretBusy=1;assert(!GscTurretFactoryDamage(&dummy,e,57));gscFactoryTurretBusy=0;
  ++e->damage;assert(!GscTurretFactoryDamage(&dummy,e,57));--e->damage;
  ++r->sessionId;assert(!GscTurretFactoryDamage(&dummy,e,57));--r->sessionId;
  ++e->s.pos.trTime;assert(!GscTurretFactoryDamage(&dummy,e,57));--e->s.pos.trTime;
  assert(!r->healthLost&&e->health==43&&GscTurretFactoryDamage(&dummy,e,57));
  assert(r->healthLost==57&&GscTurretFactoryBody(r)&&G_Cod1TurretFactoryNavigation(&dummy)==9);
  assert(!GscTurretFactoryDamage(&dummy,e,57)&&r->healthLost==57);
  e->health-=43;
  assert(GscTurretFactoryDamage(&dummy,e,43)&&GscTurretFactoryBody(r)&&!e->health);
  e->health-=1250;
  assert(GscTurretFactoryDamage(&dummy,e,1250)&&e->health==-999&&GscTurretFactoryBody(r));
  assert(r->healthLost==1099&&r->spawn.health==100&&!gscFactoryTurrets[1].healthLost);
  assert(!memcmp(&r->spawn,&saved.spawn,sizeof(r->spawn)));
  ++e->health;assert(!GscTurretFactoryBody(r));
  memset(gscFactoryTurrets+1,0,sizeof(*r));*r=saved;e->health=r->spawn.health;
  assert(GscTurretFactoryBody(r));
  puts("PASS mounted turret splash, repeated and lethal damage, overkill, stale and mixed owners");
 }
}
static int deleteGun;
static void trial(int stack,int bad){
 char error[1024]={0};uint64_t id,generation;int ok;
 GscEntityExecutionCertificate proof;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={NULL,NULL,EntityGetOrigin,EntityGetAngles,EntitySetAngles};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={51,cert};
 GscTurretFactoryRow*r=gscFactoryTurrets;gentity_t*e=g_entities+DUMMY;
 GscSession*s;scenario=bad;controls.setorigin=entity_write;g_gametype.integer=GT_SINGLE_PLAYER;
 controls.setorigin_field=EntityControlOriginField;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d case=%d t=%d %s\n",#call,stack,bad,level.time,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 MUST(gsc_session_select_entity_links(s,G_Cod1EntityLinkHost(),error,sizeof(error)));
 MUST(gsc_session_load(s,"maps/trip.gsc",1,&id,error,sizeof(error)));
 if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 setup(s,id);
 if(bad>=8&&bad<=32){
  C1TRecord *gun=cod1Turrets,old;
  C1EntityLink *edge=cod1EntityLinks+DUMMY;
  cod1ActorTurretMount_t *mount=&cod1Actors->turretMount;
  GscEntityRef actor;
  ok=gsc_session_start(s,id,level.time,error,sizeof(error));
  if((bad>=10&&bad<=16)||bad>=25){
   MUST(!ok&&!edge->parent.epoch&&!edge->placed&&!updates);
  }else{
   MUST(ok&&edge->parent.epoch&&edge->placed&&edge->named==(bad==9)&&!updates);
   old=*gun;
   if(bad==19)gun->flash.position[0]++;
   if(bad==20)car.generation++;
   if(bad==21)e->s.cod1TurretVersion=0;
   if(bad==22)gun->pose.bones--;
   if(bad==23)edge->placed=0;
   if(bad>=19&&bad<=23){
    MUST(!G_Cod1EntityLinkRunEntity(e)&&!updates&&e->s.pos.trType==TR_STATIONARY);
   }else{
    MUST(G_Cod1EntityLinkRunEntity(e)&&updates==1&&e->s.pos.trType==TR_INTERPOLATE);
    MUST(fabsf(e->r.currentOrigin[1]-(bad==9?8:2))<0.001f);
    MUST(fabsf(e->r.currentOrigin[0]-(bad==9?0:2))<0.001f);
    gun->actor=shooter;g_entities[shooter.slot].inuse=bad!=18;
    mount->mounted=1;mount->currentStack[0]=3;mount->requestedGun=mount->occupiedGun=dummy;
    memcpy(mount->parentOrigin,e->r.currentOrigin,12);memcpy(mount->parentAngles,e->r.currentAngles,12);
    mount->relativeOrigin[2]=-37;
    if(bad==17)mount->parentOrigin[1]++;
    tagX=13;g_entities[CAR].r.currentOrigin[1]=9;
    if(bad!=9)g_entities[CAR].r.currentAngles[1]=180;
    if(bad==17||bad==18){
     MUST(!G_Cod1EntityLinkRunEntity(e)&&updates==1);
    }else{
     MUST(G_Cod1EntityLinkRunEntity(e)&&updates==2);
     MUST(fabsf(e->r.currentOrigin[1]-(bad==9?24:11))<0.001f);
     MUST(fabsf(gun->flash.position[1]-(bad==9?28:15))<0.001f);
     MUST(fabsf(gun->flash.forward[1]-1)<0.001f&&mount->relativeOrigin[2]==-37);
     MUST(TurretMountOwnerCurrent(gun,level.time,&actor)&&EntityLinkSame(&actor,&shooter));
     MUST(!memcmp(mount->parentOrigin,e->r.currentOrigin,12)&&!memcmp(mount->parentAngles,e->r.currentAngles,12));
     MUST(!memcmp(g_entities[shooter.slot].r.currentOrigin,(float[]){0,0,0},12));
     {
      entityState_t wire=e->s;
      c1tpWorldFlash_t sample;
      MUST(C1TW_Valid(&wire,level.time)&&wire.cod1TurretTick==old.poseTick);
      MUST(C1TP_WorldFlash(&gun->pose,wire.pos.trBase,wire.apos.trBase,&sample));
      MUST(!memcmp(&gun->flash,&sample,sizeof(sample)));
      if(bad==24)MUST(old.poseTick==level.time);
      wire.apos.trType=TR_STATIONARY;MUST(!C1TW_Valid(&wire,level.time));
      wire=e->s;wire.pos.trDelta[1]=1;MUST(!C1TW_Valid(&wire,level.time));
      wire=e->s;wire.apos.trTime=1;MUST(!C1TW_Valid(&wire,level.time));
      wire=e->s;wire.pos.trDuration=1;MUST(!C1TW_Valid(&wire,level.time));
      wire=e->s;wire.apos.trType=wire.pos.trType=TR_LINEAR;MUST(!C1TW_Valid(&wire,level.time));
     }
     for(int i=0;i<2;i++){
      level.time+=50;level.framenum++;
      MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
      MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
      MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
     }
     MUST(!edge->parent.epoch&&!edge->named&&edge->placed&&e->s.pos.trType==TR_STATIONARY);
     MUST(EntityLinkCapable(&dummy)&&G_Cod1EntityLinkRunEntity(e)&&updates==2);
     old.flash=gun->flash;old.actor=shooter;
     MUST(!memcmp(gun,&old,sizeof(old))&&C1TW_Valid(&e->s,level.time));
     MUST(TurretMountOwnerCurrent(gun,level.time,&actor)&&EntityLinkSame(&actor,&shooter));
     MUST(mount->relativeOrigin[2]==-37&&fabsf(gun->flash.position[1]-(bad==9?28:15))<0.001f);
     MUST(EntityLinksRetire(&dummy,0)&&!edge->placed&&!edge->owner.epoch);
    }
   }
  }
  MUST(gsc_session_destroy(s,error,sizeof(error)));return;
 }
 if(bad>=33){
  entityState_t previous;
  char model[MAX_QPATH]="xmodel/probe_bipod";
  /* Exercise the unmodelled constructor and the real model adoption path.
   * A nonzero version cannot turn a factory owner into a placed owner. */
  r->modelIndex=e->s.modelindex=0;r->modelPath=e->model=NULL;r->model[0]=0;
  memset(&r->modelResource,0,sizeof(r->modelResource));modelChecks=0;
  if(bad==34)e->s.cod1TurretVersion=COD1_TURRET_WIRE_VERSION;
  MUST(!G_Cod1TurretPlacedOwner(&dummy)&&EntityLinkCapable(&dummy));
  previous=e->s;previous.modelindex=7;
  MUST(G_Cod1TurretFactorySetModel(&dummy,model,error,sizeof(error))==1&&modelChecks==2);
  MUST(!memcmp(&e->s,&previous,sizeof(previous))&&GscTurretFactoryBody(r)&&EntityLinkCapable(&dummy));
 }
 MUST(G_Cod1TurretFactoryThreadRead(&dummy,&proof));
 if(bad>=35){
  trajectory_t angles=e->s.apos;
  MUST(!G_Cod1TurretFactorySetOrigin(&dummy,(float[]){1,2,NAN})&&!updates);
  MUST(!G_Cod1TurretFactorySetOrigin(&dummy,r->spawn.origin)&&!updates);
  MUST(!memcmp(&angles,&e->s.apos,sizeof(angles)));
  if(bad==41)r->committed=0;
  ok=gsc_session_start(s,id,level.time,error,sizeof(error));
  if(bad!=35){
   MUST(!ok&&updates==(bad==41?0:1)&&!cod1EntityLinks[DUMMY].parent.epoch);
   if(bad==36)MUST(e->r.currentOrigin[1]==123&&!proof.current(&proof.owner,proof.serial));
  }else{
   MUST(ok&&updates==2&&reads==2&&cod1EntityLinks[DUMMY].named);
   MUST(e->r.currentOrigin[1]==8&&e->r.currentOrigin[2]==7&&e->r.currentAngles[1]==90);
   MUST(!memcmp(&e->s.pos,&r->pos,sizeof(r->pos))&&proof.current(&proof.owner,proof.serial));
   MUST(G_Cod1EntityLinkRunEntity(e)&&updates==3&&reads==3);
   MUST(fabsf(e->r.currentOrigin[1]-8)<0.001f&&e->s.pos.trType==TR_INTERPOLATE);
   tagX=13;g_entities[CAR].r.currentOrigin[1]=9;
   MUST(G_Cod1EntityLinkRunEntity(e)&&updates==4&&reads==4);
   MUST(fabsf(e->r.currentOrigin[1]-24)<0.001f&&e->r.currentOrigin[2]==7);
   MUST(r->spawn.origin[1]==0&&proof.current(&proof.owner,proof.serial));
   for(int i=0;i<2;i++){
    level.time+=50;level.framenum++;
    MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
    MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
    MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
   }
   MUST(!cod1EntityLinks[DUMMY].parent.epoch&&e->s.pos.trType==TR_STATIONARY);
   MUST(fabsf(e->r.currentOrigin[1]-24)<0.001f&&proof.current(&proof.owner,proof.serial));
  }
  MUST(gsc_session_destroy(s,error,sizeof(error)));return;
 }
 if(bad==2)r->committed=0;
 if(bad==3)revision++;
 if(bad==4)e->s.apos.trBase[1]++;
 if(bad>=2&&bad<=4)MUST(!G_Cod1TurretFactoryNavigation(&dummy));
 ok=gsc_session_start(s,id,level.time,error,sizeof(error));
 if(bad>=1&&bad<=5){
  MUST(!ok&&updates==(bad==5));
  if(bad!=1)MUST(!proof.current(&proof.owner,proof.serial));
 }else{
  MUST(ok&&reads==1&&updates==2&&cod1EntityLinks[DUMMY].named&&!cod1EntityLinks[DUMMY].placed);
  MUST(e->r.currentAngles[1]==90&&e->s.apos.trType==TR_STATIONARY&&proof.current(&proof.owner,proof.serial));
  MUST(!G_Cod1TurretFactoryMove(&dummy,NULL,(float[]){1,NAN,3},0)&&e->r.currentAngles[1]==90);
  if(bad==6)car.generation++;
  if(bad==7)r->modelResource.scene=0;
  if(bad==6||bad==7){
   MUST(!G_Cod1EntityLinkRunEntity(e)&&updates==2);
  }else{
   MUST(G_Cod1EntityLinkRunEntity(e)&&updates==3&&reads==2);
   MUST(fabsf(e->r.currentOrigin[1]-8)<0.001f&&e->s.pos.trType==TR_INTERPOLATE);
   tagX=13;g_entities[CAR].r.currentOrigin[1]=9;
   MUST(G_Cod1EntityLinkRunEntity(e)&&updates==4&&reads==3);
   MUST(fabsf(e->r.currentOrigin[1]-24)<0.001f&&r->spawn.origin[1]==0);
   MUST(G_Cod1TurretFactoryNavigation(&dummy)==proof.serial);
   if(deleteGun){
    Cod1DeleteTriggerLink snap;
    gentity_t before;
    e->health-=77;
    MUST(!DeleteTriggerCapture(&dummy,&snap));
    MUST(GscTurretFactoryDamage(&dummy,e,77));
    MUST(DeleteTriggerCapture(&dummy,&snap)&&snap.factoryGun==proof.serial);
    MUST(snap.edge.named&&snap.edge.parent.slot==CAR&&DeleteTriggerBefore(&dummy,&snap));
    ++r->serial;MUST(!DeleteTriggerBefore(&dummy,&snap));--r->serial;
    ++car.generation;MUST(!DeleteTriggerBefore(&dummy,&snap));--car.generation;
    ++cod1EntityLinks[DUMMY].local[0];MUST(!DeleteTriggerBefore(&dummy,&snap));
    cod1EntityLinks[DUMMY]=snap.edge;
    MUST(DeleteTriggerBefore(&dummy,&snap));
    before=*e;memset(&cod1DeleteFreeFence,0,sizeof(cod1DeleteFreeFence));
    DeleteTriggerFence(&before,&snap);
    MUST(!DeleteTransactionOrdinaryGuard(&dummy,0)&&G_Cod1EntityLinksBeforeFree(&dummy));
    MUST(DeleteTriggerDetached(&dummy,&snap)&&!DeleteTransactionOrdinaryGuard(&dummy,0));
    e->r.linked=qfalse;
    MUST(!G_Cod1TurretFactoryDeleteStage(&dummy,proof.serial+1,0));
    MUST(!G_Cod1TurretFactoryDeleteStage(&dummy,proof.serial,1));
    ++e->health;MUST(!DeleteTransactionOrdinaryGuard(&dummy,1));--e->health;
    ++r->apos.trTime;MUST(!DeleteTransactionOrdinaryGuard(&dummy,1));--r->apos.trTime;
    MUST(DeleteTransactionOrdinaryGuard(&dummy,0)&&DeleteTransactionOrdinaryGuard(&dummy,1));
    MUST(!DeleteTransactionOrdinaryGuard(&dummy,1)&&G_Cod1TurretFactoryBeforeFree(&dummy));
    MUST(!G_Cod1TurretFactoryOwns(&dummy)&&!proof.current(&proof.owner,proof.serial));
    ++e->s.pos.trTime;MUST(!DeleteTransactionOrdinaryGuard(&dummy,1));--e->s.pos.trTime;
    MUST(DeleteTransactionOrdinaryGuard(&dummy,1)&&!DeleteTransactionOrdinaryGuard(&dummy,0));
    MUST(cod1DeleteFreeFence.stage==2&&DeleteTriggerDetached(&dummy,&snap));
    MUST(gsc_session_destroy(s,error,sizeof(error)));return;
   }
   for(int i=0;i<2;i++){
    level.time+=50;level.framenum++;
    MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
    MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
    MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
   }
   MUST(!cod1EntityLinks[DUMMY].parent.epoch&&!cod1EntityLinks[DUMMY].named&&
        e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY);
   MUST(proof.current(&proof.owner,proof.serial)&&G_Cod1EntityLinkRunEntity(e)&&updates==4);
   MUST(G_Cod1TurretFactoryBeforeFree(&dummy)&&!proof.current(&proof.owner,proof.serial));
   MUST(!G_Cod1TurretFactoryNavigation(&dummy));
  }
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
}
int main(void){
 for(int i=0;i<2;i++)for(int j=0;j<42;j++)trial(i,j);
 deleteGun=1;
 for(int i=0;i<2;i++)trial(i,0);
 puts("PASS delete damaged factory gun on live vehicle tag, detach and two owner guards in both VMs");
 puts("PASS placed MG42 and misc_turret, link and unlink, gunner, muzzle, stale resources and leases, both VMs");
 puts("PASS factory origin field, implicit tag offset, relink faults and slot reuse in both VMs");
 puts("PASS turret owner, linkto, angles, moving vehicle tag, detach and stale state in two VMs");
}
"""

def source():
    def section(name, start, end):
        return span((GAME / name).read_text(encoding="utf-8"), start, end)

    host = "gsc_host/g_cod1_entity_host.c"
    tx = GAME / "gsc_host/g_cod1_entity_delete_transaction.inc"
    links = (GAME / "gsc_host/g_cod1_entity_links.inc").read_text(encoding="utf-8")
    pre = player.PRE.split("void G_SetOrigin(")[0]
    pre = pre.replace("@MODEL@", section("g_cod1_entity_host.h", "typedef struct {\n    cod1SpatialActorKey_t", "/* This state belongs"))
    pre = "\n".join(line for line in pre.splitlines() if not line.startswith(("#define G_Cod1TurretFactory", "#define EntityLinkPlacedGun", "#define G_Cod1TurretPlacedOwner")))
    utils = (GAME / "g_utils.c").read_text(encoding="utf-8")

    def routine(function):
        first = utils.index("void " + function + "(")
        return utils[first:utils.index("\n}", first) + 2]

    turret = "gsc_host/g_cod1_turret_host.inc"
    mount = "gsc_host/g_cod1_turret_mount_host.inc"
    placed = (PLACED.replace("@RECORD@", section(turret, "#define C1T_CAPACITY", "static int TurretAnimationGunSamples"))
              .replace("@FIND@", section(turret, "static C1TRecord *TurretFind(", "int G_Cod1TurretInitialMaskCurrent("))
              .replace("@BODYCLASS@", section(turret, "static int TurretBodyClass(const C1TRecord *r", "/* Placed entities"))
              .replace("@OWNER@", section(turret, "int G_Cod1TurretPlacedOwner(", "typedef struct {"))
              .replace("@MASK@", (GAME / "gsc_host/g_cod1_turret_navigation_mask.inc").read_text(encoding="utf-8"))
              .replace("@MOUNT@", section(mount, "static int TurretMountOwnerCurrent(", "/* Real CM movement"))
              .replace("@VISIBILITY@", section(host, "static int ScriptThreadTurretCurrent(const GscEntityRef *ref", '#include "g_cod1_actor_placed_init.inc"'))
              .replace("@LINK@", section(host, "static int EntityLinkPlacedGun(const GscEntityRef *ref", '#include "g_cod1_actor_map_clock.inc"')))
    return "\n".join([
        pre, routine("G_SetOrigin"), routine("G_SetAngle"), OWNER,
        "int G_Cod1TurretPlacedOwner(const GscEntityRef*);",
        section("gsc_host/g_cod1_turret_factory.inc", "typedef struct {\n int present,", "/* Only a committed native spawn"),
        section(host, "static int EntityControlOriginField(", "const GscEntityControlHost *G_Cod1EntityControlHost("),
        section(host, "static int EntityGetPose(", "/* Native GetOrigin is a method"),
        section(host, "static int EntityGetAngles(", "static int ScriptSetModelReady("),
        span(links, "typedef struct {GscEntityRef owner,parent;", "static void EntityVisitBorn("),
        span(links, "static int EntityLinkSame(", "void G_Cod1EntityLinkBrushBorn("),
        "static int EntityLinkPlacedGun(const GscEntityRef*,const float*,const float*,int);",
        span(links, "static int EntityLinkCapable(", "/* Scripted action state"),
        span(links, "static void EntityLinkPose(", "/* A normal record"),
        span(links, "static int EntityLinkDetachChecked(", "/* GAME 450C0"),
        span(links, "int G_Cod1TriggerLinkEnabled(", "/* Only a bound immediate item"),
        span(player.TEST, "static int lookup(", "static int script("),
        placed,
        "#define EntityDeleteOwnerAllowed(q) G_Cod1EntitySameAllocation(q)",
        "#define DeleteSpawnerCurrent(...) (abort(),0)",
        "#define EntityDeleteEligible(...) (abort(),0)",
        "#define EntityDeleteTriggerEligible(...) (abort(),0)",
        span(tx.read_text(encoding="utf-8"), "/* A bound brush is a structural child.", "static struct {"),
        trigger.DELETE_FENCE,
        trigger.motion.routine(tx, "static void DeleteTriggerFence("),
        trigger.motion.routine(tx, "static int DeleteTransactionOrdinaryCurrent("),
        trigger.motion.routine(tx, "static int DeleteTransactionOrdinaryGuard("),
        CHECK,
    ])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", GAME, "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "test.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
