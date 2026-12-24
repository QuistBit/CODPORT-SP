"""Exercise the campaign Actor ray with isolated traces and advancing owners."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "gsc_fixture.h"
#include "g_cod1_dropped_item.h"
#include "bg_cod1_actor_bullet14.h"
#include "gsc_actor_hit14.h"
#include "gsc_host/g_cod1_vehicle_bullet.h"
#include "g_cod1_gsc_combat.h"

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
#include "bg_cod1_bullet_priority14.h"
#include "bg_cod1_stance.h"
#include "bg_cod1_turret_shot.h"
vmCvar_t g_knockback;
static gclient_t client;
typedef struct { int kind,serial,actorIndex,sentientIndex; GscEntityRef entity; } cod1ActorLease_t;
typedef struct { int mapEye,now; GscEntityRef entity; int(*current)(void*); void*ctx;
 const void*source;size_t bytes; cod1ActorLease_t lease; } C1ALCall;
typedef struct {
 cod1ActorLease_t source,victim;
 cod1LocationPart_t part;
 int incident,afterPlayer;
 float point[3],direction[3];
} C1ActorBulletStrike;
typedef struct {
 int alive,nativeDataInitialized,modelBusy,modelMethodBusy;
 struct { struct { int takedamage; } entity; } nativeData;
 struct { int linked,busy; } spatial;
 struct { int busy,present;struct {unsigned topologySerial,modelCount,boneCount;} summary; } dobj;
} cod1ActorRecord_t;
enum { COD1_ACTOR_LEASE_ACTOR=1, COD1_ACTOR_LEASE_PLAYER=2 };
static cod1ActorRecord_t cod1Actors[1];
static struct {struct {int team;}defaults;} cod1Sentients[1];
static int calls,mode,rifle,valid,fence;
static cod1ActorLease_t lease,player;
static cod1SpatialActorKey_t key;
static int ActorLeaseValid(const cod1ActorLease_t*l){return valid&&!memcmp(l,&lease,sizeof(lease));}
static cod1SpatialActorKey_t ActorSpatialKey(const cod1ActorLease_t*l){assert(ActorLeaseValid(l));return key;}
static int ActorLookFence(C1ALCall*c){return fence;}
int G_Cod1EntityCapture(const gentity_t*t,GscEntityRef*out){
 if(t==g_entities+70){out->slot=70;out->generation=3;out->epoch=5;return 1;}
 if(t!=g_entities&&t!=g_entities+71)return 0;
 *out=t==g_entities?player.entity:lease.entity;return 1;
}
static int TurretShotSentient(const GscEntityRef*r,cod1ActorLease_t*l,int*team){
 assert(!r->slot);*l=player;*team=2;return 1;
}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*l){
 assert(r->slot==71);*l=lease;return 1;
}
static int rayOwner=72;
static int mountedFence(void*ctx){assert(ctx==&rayOwner&&rayOwner==69);return fence;}
int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*out){
 int n=calls++;
 assert(q->version==COD1_LOCATION_TRACE_VERSION&&q->bytes==sizeof(*q));
 assert(q->owner==(n==0?rayOwner:n==1?71:0)&&q->mask==0x0280e031&&q->suppressedEntity==ENTITYNUM_NONE);
 assert(q->start[0]==n*10&&q->end[0]==100);
 assert(q->priorities[0]==1&&q->priorities[1]==(rifle?9:3)&&q->priorities[10]==(rifle?5:3)&&
        q->priorities[17]==3&&!q->priorities[18]&&!q->priorities[19]);
 out->version=COD1_LOCATION_TRACE_VERSION;out->bytes=sizeof(*out);
 out->trace.fraction=0.1f;
 out->trace.entityNum=n==0?71:n==1?0:ENTITYNUM_WORLD;
 out->trace.endpos[0]=(float)((n+1)*10);
 if((mode==21&&!n)||(mode==22&&n==2)){out->trace.entityNum=70;return COD1_SPATIAL_OK;}
 if(!n){
  out->part.kind=COD1_LOCATION_BOX;out->part.model=2;out->part.bone=9;
  out->part.actor=key;out->part.topology=13;
  switch(mode){
  case 1:out->part.bone=10;break;
  case 2:out->part.model=3;break;
  case 3:out->part.topology++;break;
  case 4:out->part.actor.generation++;break;
  case 5:out->part.actor.slot=72;break;
  case 6:out->trace.fraction=NAN;break;
  case 7:out->bytes--;break;
  case 8:return COD1_SPATIAL_STALE;
  case 9:case 23:case 24:cod1Sentients[0].defaults.team=2;break;
  case 10:cod1Actors[0].alive=0;break;
  case 11:cod1Actors[0].spatial.busy=1;break;
  case 12:cod1Actors[0].nativeData.entity.takedamage=0;break;
  case 13:cod1Actors[0].dobj.busy=1;break;
  case 14:out->trace.startsolid=1;break;
  case 15:out->part.kind=0;break;
  case 16:out->part.kind=3;break;
  }
  if(mode>=25&&mode<=39){
   out->trace.startsolid=qtrue;out->trace.contents=COD1_SPATIAL_ACTOR_CONTENTS;
   switch(mode){
   case 26:out->part.kind=COD1_LOCATION_SURFACE;break;
   case 27:out->trace.allsolid=qtrue;break;
   case 28:out->trace.fraction=0;break;
   case 29:out->trace.fraction=1;break;
   case 30:out->trace.endpos[0]=0;break;
   case 31:out->part.kind=0;break;
   case 32:out->part.topology++;break;
   case 33:out->part.actor.generation++;break;
   case 34:out->trace.contents=CONTENTS_SOLID;break;
   case 35:out->trace.entityNum=ENTITYNUM_WORLD;break;
   case 36:cod1Sentients[0].defaults.team=2;break;
   case 37:out->trace.endpos[0]=-1;break;
   case 38:out->trace.endpos[0]=-0.0f;out->trace.endpos[1]=7;break;
   case 39:out->trace.endpos[0]=NAN;break;
   }
  }
 }else if(n==1){
  if(mode==17||mode==24)valid=0;
  if(mode==18)cod1Sentients[0].defaults.team=2;
  if(mode==19)cod1Actors[0].dobj.summary.topologySerial++;
  if(mode==20)fence=0;
 }
 return COD1_SPATIAL_OK;
}
/* The vehicle owner and its bank are separate from the client lease. */
static struct {unsigned count;struct {int bulletDamage,grenadeDamage,projectileDamage;} definitions[2];}gscVehicleBank={2,{{0},{1}}};
enum {C1V14_DEFINITIONS=2};
static int gscVehicleBusy,gscVehicleCancelled,gscTestSession=1,gscTestId=17,gscVehicleBankEpoch=5;
vmCvar_t g_gametype;
typedef struct {unsigned serial,program;int deleteAttempted;
 struct {int entity,definition;} record;struct {uint64_t topologySerial;} topology;} GscVehicleRow;
static GscVehicleRow truck={9,27,0,{70,1},{37}};
#define G_Cod1EntityMapEpoch() 5
#define G_Cod1MapEntities() 1
static GscEntityRef tank={5,84,11},truckRef={5,70,3};
static int hullNotices,hullFault,hullAmount,hullDeaths;
int G_Cod1VehicleAfterDeath(const GscEntityRef*owner){
 assert(hullNotices==2&&g_entities[owner->slot].health<=0);hullDeaths++;return 1;
}
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
#define G_Cod1EntitySameAllocation(r) (GscVehicleRef(r,&truckRef)||GscVehicleRef(r,&tank))
void G_Cod1GscTestCombatCapture(gentity_t*t,gentity_t*owner,GscCombatEventTicket*q){
 assert(t==g_entities+70&&owner==g_entities+84);
 q->tracked=1;q->owner=truckRef;q->attacker.kind=GSC_EVENT_ENTITY;q->attacker.entity=tank;
 if(hullFault==1)q->attacker.entity.generation++;
}
static int G_Cod1GscVehicleImpactEvent(const GscCombatEventTicket*q,int take,int damage){
 assert(GscVehicleRef(&q->owner,&truckRef)&&GscVehicleRef(&q->attacker.entity,&tank));
 assert(!hullNotices?(damage&&take==hullAmount):(!damage&&!take));
 ++hullNotices;
 if(hullFault==2)tank.generation++;
 if(hullFault==3)truck.topology.topologySerial++;
 return hullFault!=3+hullNotices;
}
static GscVehicleRow*GscVehicleFind(const GscEntityRef*r){return r->slot==70?&truck:NULL;}
static int GscVehicleCommitted(GscVehicleRow*r,const GscEntityRef*q,uint64_t serial){return r==&truck&&serial==9;}
static int GscVehiclePrepared(GscVehicleRow*r){return g_entities[70].r.linked&&g_entities[70].takedamage;}
@VEHICLE@
#undef G_Cod1EntitySameAllocation
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int ActorBulletStrikePlan(C1ActorBulletStrike*h){
 return (mode==23||mode==24||mode==36)&&h->source.entity.slot==72&&h->source.serial==9&&
  h->victim.entity.slot==71&&h->victim.serial==8&&h->incident==125&&
  !h->afterPlayer&&h->point[0]==10&&h->direction[0]==1&&h->part.topology==13;
}
static int ActorBulletStrikeCurrent(const C1ActorBulletStrike*h){
 C1ActorBulletStrike copy=*h;
 return ActorBulletStrikePlan(&copy)&&valid&&cod1Sentients[0].defaults.team==2;
}
@RAY@
/* Run the real contact, impact and commit path. Model resources,
 * spatial callbacks, notification and death cleanup are separate tests. */
typedef struct {
 int asset,definition;
 GscEntityRef enemy;
 float forward[3];
 struct {float origin[3];} focus,eye;
} C1ActorAction;
static struct {uint32_t crt;}cod1TurretShotRandom;
static int links,drops,prepared,died,areas,events;
static double baseDamage;
static const int fixtureWeapon=1;
static int ActorActionCurrent(C1ALCall*c,const C1ActorAction*s,unsigned id){
 return fence&&c->mapEye&&s->asset==(int)id;
}
static int areaFault,probed,notified;
static GscActorLookRequest swing;
static int G_Cod1MeleeBrushHit(int(*current)(void*),void*ctx,const GscActorLookRequest*q,
                              const GscEntityRef*trigger,int damage){
 assert(q==&swing&&trigger->slot==70&&damage==baseDamage&&events==0);
 ++notified;
 if(areaFault==23)fence=0;
 return areaFault!=22;
}
int trap_Cod1SpatialArea(const cod1SpatialAreaQuery_t*q,int*slots,int cap,int*count){
 gentity_t*t=g_entities+70;
 ++areas;
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->contentsMask==(0x400000u|CONTENTS_TRIGGER)&&cap==MAX_GENTITIES);
 assert(q->mins[0]==5&&q->maxs[0]==(mode==1?69:21));
 memset(t,0,sizeof(*t));t->s.number=70;t->inuse=qtrue;t->r.linked=qtrue;
 t->classname="trigger_damage";t->s.modelindex=17;
 slots[0]=70;*count=1;
 if(areaFault==1)t->inuse=qfalse;
 if(areaFault==2)t->r.linked=qfalse;
 if(areaFault==3)t->s.number=1;
 if(areaFault==4)t->classname=NULL;
 if(areaFault==5)*count=MAX_GENTITIES+1;
 if(areaFault==6)slots[0]=ENTITYNUM_WORLD;
 return mode==9?COD1_SPATIAL_STALE:COD1_SPATIAL_OK;
}
int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef*ref,uint64_t gen){
 return gen==3&&ref->generation==gen&&ref->slot==70&&areaFault!=7&&!(areaFault==8&&probed);
}
void trap_TraceUseEntity(trace_t*t,const vec3_t from,const vec3_t to,int n){
 assert(n==70&&from[0]==5&&to[0]==(mode==1?69:21));
 ++probed;
 t->fraction=1;t->entityNum=ENTITYNUM_NONE;VectorCopy(to,t->endpos);
 if(areaFault==9)g_entities[n].s.modelindex++;
 if(areaFault==10)g_entities[n].r.currentAngles[0]++;
 if(areaFault==11)g_entities[n].r.currentOrigin[1]++;
 if(areaFault==12)fence=0;
 if(areaFault==13)t->fraction=NAN;
 if(areaFault==14)t->fraction=.5f;
 if(areaFault==15)t->startsolid=qtrue;
 if(areaFault==16)t->allsolid=qtrue;
 if(areaFault==17)t->entityNum=n;
 if(areaFault==18)t->endpos[1]++;
 if(areaFault>=19){
  t->entityNum=n;
  if(areaFault==20)t->startsolid=qtrue;
  else if(areaFault==21)t->allsolid=qtrue;
  else t->fraction=.375f;
 }
}
#define Q_stricmp _stricmp
#define VectorCompare(x,y) (memcmp((x),(y),12)==0)
static gentity_t*TurretShotAllocate(const float*end,GscEntityRef*out){
 assert(end[0]==21);++events;
 if(mode==10)return NULL;
 out->epoch=5;out->generation=3;out->slot=73;
 if(mode==11)fence=0;
 if(mode==12)player.serial++;
 if(mode==13)g_entities[0].flags++;
 if(mode==14)client.ps.velocity[0]++;
 return &g_entities[73];
}
static void TurretShotDrop(const GscEntityRef*ref){++drops;}
static int ActorBulletPlayerDeath(C1ALCall*c,C1ActorBulletContact*v){
 assert(v->after.remaining<=0);++prepared;return mode!=15;
}
static void ActorBulletPlayerDie(const C1ActorBulletContact*v,const GscEntityRef*attacker){
 assert(attacker->slot==72&&v->after.remaining<=0);++died;
}
static int StrikeTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*out){
 assert(q->version==COD1_LOCATION_TRACE_VERSION&&q->bytes==sizeof(*q));
 assert(q->owner==72&&q->mask==0x0280e031&&q->suppressedEntity==ENTITYNUM_NONE);
 assert(q->start[0]==5&&q->end[0]==69&&q->priorities[0]==1&&!q->priorities[18]);
 ++calls;
 out->version=COD1_LOCATION_TRACE_VERSION;out->bytes=sizeof(*out);
 out->trace.fraction=mode==1?1.0f:.25f;out->trace.endpos[0]=mode==1?69:21;
 out->trace.entityNum=mode==1?ENTITYNUM_NONE:mode==2?ENTITYNUM_WORLD:mode==8?71:0;
 if(mode==3)out->trace.surfaceFlags=0x10;
 if(mode==4)out->trace.fraction=NAN;
 if(mode==5)out->trace.startsolid=1;
 if(mode==6)out->part.kind=COD1_LOCATION_BOX;
 if(mode==7)return COD1_SPATIAL_STALE;
 return COD1_SPATIAL_OK;
}
#define G_Cod1EntitySameAllocation(r) ((r)->slot==73&&mode!=16)
#define trap_Cod1LocationTrace StrikeTrace
#define CW_Get(i) ((i)==19?&fixtureWeapon:NULL)
#define CW_String(d,k) ("meleeDamage")
#define CW_Number(d,k) (baseDamage)
#define cwDef_t int
#define DirToByte(n) 9
#define trap_LinkEntity(e) (++links)
#define G_Printf(...) ((void)0)
vmCvar_t g_debugMove;
@MELEE@
static void strikes(void){
 unsigned i;
 for(mode=0;mode<=20;mode++)for(i=0;i<256;i++){
  C1ALCall c={0};
  C1ActorAction s={0};
  gentity_t*e=g_entities+73,*t=g_entities;
  GscActorLookReply out={0};
  uint32_t seed=1234567+i;
  const int base=i%2?40:150;
  const int damage=base+(int)(C1TB_Draw(&seed)%5);
  const int health=mode==15?1:i%4<2?100:38;
  int ok;
  memset(t,0,sizeof(*t));memset(e,0,sizeof(*e));memset(&client,0,sizeof(client));
  level.num_entities=74;t->client=&client;t->takedamage=qtrue;
  t->health=health;player.serial=1;player.entity.generation=3;
  c.entity.slot=72;c.entity.generation=2;c.entity.epoch=5;c.mapEye=2;
  s.asset=12;s.definition=19;s.eye.origin[0]=5;s.forward[0]=1;
  if(i%3){s.focus.origin[0]=25;s.enemy=player.entity;}
  calls=links=drops=prepared=died=areas=events=0;fence=1;
  cod1TurretShotRandom.crt=1234567+i;baseDamage=base;
  if(mode==17)baseDamage=34.5;
  if(mode==18)baseDamage=NAN;
  if(mode==19)t->takedamage=qfalse;
  if(mode==20)client.ps.pm_type=PM_DEAD;
  out.kind=GSC_ACTOR_LOOK_RESULT_VOID;
  ok=ActorActionWorld(&c,&s,&out);
  assert(ok==(mode<4)&&calls==1);
  assert(links==(mode==0||mode==2)&&(!links||!drops));
  if(links){
   assert(e->s.eType==ET_EVENTS+EV_COD1_MELEE_HIT&&e->s.eventParm==20);
   assert(e->s.otherEntityNum2==72&&e->s.otherEntityNum==(mode?ENTITYNUM_WORLD:0));
   assert(areas==1&&events==1);
  }
  if(mode==0){
   int amount;
   GscEntityRef victim;
   assert(cod1TurretShotRandom.crt==seed&&t->health==health-damage);
   assert(died==(health<=damage)&&prepared==died);
   assert(GscActorHit14Read(&out,&c.entity,&victim,&amount));
   assert(victim.generation==3&&!victim.slot&&amount==damage);
   assert(out.kind==(died?GSC_ACTOR_LOOK_RESULT_LETHAL:GSC_ACTOR_LOOK_RESULT_DAMAGE));
  }else{
   assert(!died&&t->health==health&&cod1TurretShotRandom.crt==1234567+i);
   assert(out.kind==GSC_ACTOR_LOOK_RESULT_VOID);
  }
 }
 for(areaFault=1;areaFault<=18;areaFault++){
  C1ALCall c={0};
  C1ActorAction s={0};
  GscActorLookReply out={0};
  mode=0;fence=1;probed=events=links=0;c.entity.slot=72;c.mapEye=2;
  s.asset=12;s.definition=19;s.eye.origin[0]=5;s.forward[0]=1;
  assert(!ActorActionWorld(&c,&s,&out)&&!events&&!links);
  assert(probed==(areaFault>=8));
 }
 for(areaFault=19;areaFault<=23;areaFault++){
  C1ALCall c={0};
  C1ActorAction s={0};
  GscActorLookReply out={0};
  mode=1;fence=1;notified=probed=events=links=0;c.entity.slot=72;c.mapEye=2;
  c.source=&swing;c.bytes=sizeof(swing);
  s.asset=12;s.definition=19;s.eye.origin[0]=5;s.forward[0]=1;
  baseDamage=40;
  assert(ActorActionWorld(&c,&s,&out)==(areaFault<22));
  assert(probed==1&&notified==1&&!events&&!links);
 }
 puts("PASS 18 brush and area refusals, clipped misses, 5 damage-trigger contacts including stale owners");
 puts("PASS 5376 melee traces, player and world contacts, misses, stale owners, event and RNG");
}

int main(void){
 level.num_entities=73;g_knockback.value=1000;
 lease.entity.slot=71;lease.entity.epoch=5;lease.entity.generation=3;
 lease.kind=COD1_ACTOR_LEASE_ACTOR;lease.serial=8;
 key.slot=71;key.epoch=5;key.generation=3;key.lease=8;
 player.serial=1;player.kind=COD1_ACTOR_LEASE_PLAYER;player.entity.epoch=5;
 g_entities[0].client=&client;g_entities[0].takedamage=qtrue;
 g_entities[0].health=600;client.ps.origin[0]=20;
 for(;rayOwner>=69;rayOwner-=3)for(rifle=0;rifle<=1;rifle++)for(mode=0;mode<=39;mode++){
  if(mode==21||mode==22)continue;
  C1ALCall c={0};C1ActorBulletContact v={0};
  cod1LocationTraceRequest_t q;
  trace_t trace={0};int stage=0,ok;
  float start[3]={0},end[3]={100,0,0},dir[3]={1,0,0};
  cod1ActorRecord_t*a=cod1Actors;
  memset(a,0,sizeof(*a));calls=0;valid=fence=1;
  c.entity.slot=72;c.entity.epoch=5;c.mapEye=1;
  a->nativeDataInitialized=a->alive=a->spatial.linked=a->dobj.present=a->nativeData.entity.takedamage=1;
  a->dobj.summary.topologySerial=13;a->dobj.summary.boneCount=10;a->dobj.summary.modelCount=3;
  cod1Sentients[0].defaults.team=1;
  C1B14TraceRequest(&q,rayOwner,rifle,start,end);
  c.lease.entity=c.entity;c.lease.serial=9;
  if(rayOwner==72)ok=ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage);
  else{
   C1ActorRay ray={c.entity,c.lease,1,mountedFence,&rayOwner};
   ok=ActorBulletRay(&ray,&v,&q,&trace,dir,1,rifle,125,&stage);
  }
  if(mode==23||mode==24||mode==36){
   assert(!v.allies&&v.strikes==1&&v.struck[0].incident==125&&g_entities[0].health==600);
   if(mode==24&&rifle)assert(!ok&&!ActorBulletContactCurrent(&v)&&calls==2);
   else{
    assert(ok&&ActorBulletContactCurrent(&v)&&calls==(rifle?3:1));
    assert(v.damage==(rifle?62:0)&&trace.entityNum==(rifle?ENTITYNUM_WORLD:71));
    v.struck[0].victim.serial++;assert(!ActorBulletContactCurrent(&v));
   }
   continue;
  }
  const int pass=!mode||mode==25||mode==26;
  assert(ok==pass&&g_entities[0].health==600);
  if(pass){
   assert(calls==2+rifle&&v.allies==1&&v.damage==125&&v.after.remaining==475);
   assert(ActorBulletContactCurrent(&v)&&trace.entityNum==(rifle?ENTITYNUM_WORLD:0));
   g_entities[0].flags++;assert(!ActorBulletContactCurrent(&v));g_entities[0].flags--;
   a->modelBusy=1;assert(!ActorBulletContactCurrent(&v));
  }
 }
 g_gametype.integer=GT_SINGLE_PLAYER;
 rayOwner=72;
 puts("PASS hand and mounted ray origins, 12 overlapping starts with forward Actor contacts and 48 blocked, stale or invalid traces");
 for(mode=21;mode<=22;mode++)for(rifle=0;rifle<=1;rifle++)
 for(int immune=0;immune<3;immune++)for(int hp=-999;hp<=603;hp+=71){
  C1ALCall c={0};C1ActorBulletContact v={0};
  cod1LocationTraceRequest_t q;
  trace_t trace={0};int stage=0;
  float start[3]={0},end[3]={100,0,0},dir[3]={1,0,0};
  int amount=mode==21?125:62;
  gentity_t*t=g_entities+70;
  /* The first contact of the penetrating vehicle fixture is an ally. */
  cod1Sentients[0].defaults.team=1;
  t->health=hp;t->r.linked=t->takedamage=qtrue;
  t->flags=immune==2?FL_GODMODE:0;truck.record.definition=immune==1?0:1;
  calls=0;valid=fence=1;
  c.entity.slot=72;c.entity.epoch=5;c.mapEye=1;
  C1B14TraceRequest(&q,72,rifle,start,end);
  assert(ActorBulletTrace(&c,&v,&q,&trace,dir,1,rifle,125,&stage));
  assert(ActorBulletContactCurrent(&v)&&g_entities[0].health==600&&t->health==hp);
  assert(v.damage==(mode==21?0:125));
  if(mode==22&&!rifle){assert(calls==2&&!v.hull.serial);continue;}
  assert(trace.entityNum==70&&v.hull.serial==9&&calls==(mode==21?1:3));
  assert(v.hull.damage==(immune?0:amount)&&v.hull.before==hp);
  assert(v.hull.after==(immune?hp:hp-amount< -999?-999:hp-amount));
  t->health++;assert(!ActorBulletContactCurrent(&v));t->health--;
  t->r.linkcount++;assert(!ActorBulletContactCurrent(&v));t->r.linkcount--;
  truck.topology.topologySerial++;assert(!ActorBulletContactCurrent(&v));truck.topology.topologySerial--;
  truck.deleteAttempted=1;assert(!ActorBulletContactCurrent(&v));truck.deleteAttempted=0;
  truck.serial++;assert(!ActorBulletContactCurrent(&v));truck.serial--;
  level.time++;assert(!ActorBulletContactCurrent(&v));level.time--;
  gscVehicleBusy=1;assert(!ActorBulletContactCurrent(&v));gscVehicleBusy=0;
  assert(ActorBulletContactCurrent(&v));
 }
 {
  gentity_t*t=g_entities+70;
  GscEntityRef launcher=tank;
  cod1VehicleBullet_t v;
  truck.record.definition=1;t->r.linked=t->takedamage=qtrue;
  for(int bits=0;bits<8;bits++)for(int god=0;god<=1;god++){
   gscVehicleBank.definitions[1].bulletDamage=bits&1;
   gscVehicleBank.definitions[1].grenadeDamage=(bits>>1)&1;
   gscVehicleBank.definitions[1].projectileDamage=(bits>>2)&1;
   t->flags=god?FL_GODMODE:0;t->health=400;
   for(int mod=0;mod<=25;mod++){
    int enabled=!god&&(mod==24||(mod>=1&&mod<=6&&(bits&(1<<((mod-1)/2)))));
    assert(GscVehicleHitRead(&truckRef,105,mod,&v)&&v.damage==(enabled?105:0));
   }
   for(int splash=0;splash<=1;splash++)for(int d=0;d<=2200;d+=100){
    int enabled=!god&&(bits&4);
    t->health=370;hullAmount=d?d:1;hullNotices=hullDeaths=0;
    assert(G_Cod1VehicleProjectileHit(&launcher,&truckRef,d,splash)==1);
    assert(t->health==(!enabled?370:hullAmount>1369?-999:370-hullAmount));
    assert(hullNotices==(!enabled?0:hullAmount>=370?2:1));
    assert(hullDeaths==(enabled&&hullAmount>=370));
   }
  }
  t->flags=0;hullAmount=105;
  for(hullFault=1;hullFault<=5;hullFault++){
   t->health=97;hullNotices=0;
   assert(G_Cod1VehicleProjectileHit(&launcher,&truckRef,105,0)==-1);
   assert(t->health==(hullFault==1?97:-8)&&hullNotices==(hullFault==1?0:hullFault==5?2:1));
   tank=launcher;truck.topology.topologySerial=37;
  }
  hullFault=0;
  assert(!G_Cod1VehicleProjectileHit(&launcher,&launcher,105,0));
  assert(G_Cod1VehicleProjectileHit(&launcher,&truckRef,105,INT_MAX)==-1);
  puts("PASS 416 hull class filters, 736 projectile contacts, 5 stale or failed combat callbacks");
 }
 puts("PASS terminal vehicle, 125/62 damage, shot immunity, clamp and changed hull owners");
 strikes();
 puts("PASS 2 player hits through an ally, 40 refused owners, poses, teams and trace replies");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (GAME / "gsc_host/g_cod1_actor_shoot.inc").read_text(encoding="utf-8")
    a = source.index("typedef struct {\n cod1ActorLease_t player;")
    b = source.index("static int ActorBulletTrace(")
    code = CHECK.replace("@RAY@", source[a:source.index("\n}", b) + 2])
    host = (GAME / "gsc_host/g_cod1_vehicle_host.inc").read_text(encoding="utf-8")
    a = host.index("static int GscVehicleHitRead(")
    b = host.index("extern int MapSessionVehicleBullet(", a)
    code = code.replace("@VEHICLE@", host[a:b])
    melee = (ROOT / "src/game/gsc_host/g_cod1_actor_action.inc").read_text(encoding="utf-8")
    a = source.index("static int ActorPlayerImpactApply(")
    b = source.index("\n}", source.index("static void ActorBulletContactCommit(", a)) + 2
    pieces = [source[a:b]]
    for fn in ("ActorActionRay", "ActorMeleeBase", "ActorActionArea", "ActorMeleeImpact", "ActorActionWorld"):
        c = melee.index("static int " + fn + "(")
        pieces.append(melee[c:melee.index("\n}", c) + 2])
    code = code.replace("@MELEE@", "\n".join(pieces))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
