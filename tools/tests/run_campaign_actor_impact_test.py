"""Exercise player impact ownership between a lethal hit and the next actor update."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "gsc_host/g_cod1_script_damage_plan.h"
#include "../qcommon/cod1_actor_damage_yaw14.h"
enum {MAX_CLIENTS=1,ENTITYNUM_WORLD=22,ENTITYNUM_NONE=23,COD1_ACTOR_LEASE_PLAYER=1,COD1_ACTOR_LEASE_ACTOR=2,
 COD1_LOCATION_TRACE_VERSION=4,COD1_LOCATION_BOX=1,COD1_LOCATION_SURFACE=2,
 C1_DAMAGE_LOCATION_COUNT=19};
#include "g_cod1_world_shot.h"
typedef struct {GscEntityRef entity;unsigned actorIndex,sentientIndex,kind;uint64_t serial;} cod1ActorLease_t;
typedef struct {unsigned slot;uint64_t serial;} cod1SpatialActorKey_t;
typedef struct {unsigned kind,model,bone,topology,hitGroup;cod1SpatialActorKey_t actor;} cod1LocationPart_t;
typedef float vec3_t[3];
typedef struct {int entityNum;vec3_t endpos;float fraction;int surfaceFlags,startsolid,allsolid,contents;}trace_t;
typedef struct {
 unsigned version,bytes;trace_t trace;cod1LocationPart_t part;
} cod1LocationTraceResult_t;
#define CONTENTS_CORPSE 0x04000000
typedef struct {int weapon;vec3_t viewangles;}playerState_t;
typedef struct {playerState_t ps;}gclient_t;
typedef struct {int health;gclient_t*client;struct {float currentAngles[3];int svFlags;}r;
 struct {int number;}s;int takedamage;}gentity_t;
typedef struct {int currentTop,currentStack[6],initialized;uint64_t serial;}cod1ActorTurretMount_t;
typedef struct {int used;uint64_t runtime;cod1ActorLease_t lease;} C1GARecord;
typedef struct {
 GscEntityRef owner;uint64_t serial;unsigned sentientIndex;int alive,modelBusy,modelMethodBusy,nativeDataInitialized,dataInitialized;
 int damageTaken21c,damageStateUnavailable,damageLocation230,allowDeathCC,deathPendingD0;
 int damageYaw220,damageDirectionUnavailable;float damageDirection224[3];
 int deferredDirectionValid;float deferredDirection[3];
 uint64_t damageWorldEpoch,damageReportedEpoch;
 struct {GscEntityRef owner;uint64_t serial;} damageAttacker;
 struct {int busy,linked;}spatial;
 struct {int busy,present;struct {unsigned topologySerial,modelCount,boneCount;}summary;}dobj;
 struct {struct {int health,takedamage,cell01bc,cell01c0;unsigned cell0010,nativeEntityFlags,nativeContents;}entity;}nativeData;
 cod1ActorTurretMount_t turretMount;
 struct {int lifeWords[32];}defaults;
 cod1ActorCriticalState_t critical;
} cod1ActorRecord_t;
typedef struct {GscEntityRef owner;int tracked,world;struct {int kind;GscEntityRef entity;}attacker;}GscCombatEventTicket;
enum {C1PER14_SLOTS=4};
static cod1ActorRecord_t cod1Actors[2];
static struct {struct {unsigned team;}defaults;} cod1Sentients[4];
static C1GARecord cod1GenericActors[1];
static const cod1ActorLease_t source={{9,0,1},0,0,1,7},victim={{9,4,2},0,1,2,10};
static gentity_t g_entities[ENTITYNUM_WORLD+1];
static struct {int time,num_entities,spawning,restarted;}level={149800,6};
static int cod1EntityReady=1,cod1ActorByEntity[22]={[4]=1};
static uint64_t cod1EntityEpoch=9;
static struct {uint64_t epoch;}cod1LocoResources={9};
static struct {int integer;}g_reloading,g_debugMove;
static struct {float values[19];}cod1DamageTable={{1,.25f,4}};
static int fault,events,finishes;
static GscEntityRef vehicle={9,11,13};
static unsigned lastGroup;
#define G_Printf(...) ((void)0)
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*a));}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return ActorRefEqual(r,&victim.entity)||ActorRefEqual(r,&source.entity)||(ActorRefEqual(r,&vehicle)&&fault!=36);}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*q){
 if(e==g_entities){*q=source.entity;return 1;}
 *q=victim.entity;return e==g_entities+4;
}
static int ActorMapAvailable(void){return 1;}
static int ActorLeaseValid(const cod1ActorLease_t*l){
 if(l->kind==1)return l->serial==7;
 return l->actorIndex==1?l->entity.slot==5&&l->sentientIndex==2&&l->serial==11:l->serial==10;
}
static int G_Cod1PlayerLifetimeOwnsSentient(const GscEntityRef*r,uint64_t serial){return ActorRefEqual(r,&source.entity)&&serial==7;}
static int SentientLeaseForEntity(const GscEntityRef*r,cod1ActorLease_t*p){*p=source;return ActorRefEqual(r,&source.entity);}
static cod1ActorRecord_t* ActorDamageRecord(GscEntityRef q,uint64_t s){
 return ActorRefEqual(&q,&victim.entity)&&(!s||s==10)?cod1Actors:NULL;
}
static cod1ActorRecord_t*ActorDamageCapture(GscEntityRef q,uint64_t s,cod1ActorLease_t*l){
 *l=victim;return ActorDamageRecord(q,s);
}
static uint64_t G_Cod1ActorDamageIdentity(GscEntityRef q){
 const cod1ActorRecord_t*a=ActorDamageRecord(q,0);return a?a->serial:0;
}
static int DamageSourceWorldCurrent(uint64_t epoch){return epoch==9&&fault!=5;}
static int G_Cod1DamageTableCurrent(uint64_t e){return e==9;}
static cod1SpatialActorKey_t ActorSpatialKey(const cod1ActorLease_t*l){
 cod1SpatialActorKey_t k={0};k.slot=l->entity.slot;k.serial=l->serial;return k;
}
/* lifetime */
static int ActorPoseLease(const GscEntityRef*r,cod1ActorLease_t*l){
 *l=victim;return cod1Actors->alive&&ActorRefEqual(&l->entity,r);
}
static int ActorMapPendingCommand(const cod1ActorRecord_t*a,const void*q){
 return !q&&a==cod1Actors+1&&a->turretMount.currentStack[0]==2&&ActorDeathLifetime(a);
}
static int ActorMapPendingTagLease(const GscEntityRef*r,cod1ActorLease_t*l){
 if(r->slot==5){
  *l=(cod1ActorLease_t){{9,5,3},1,2,2,11};
  return ActorRefEqual(r,&l->entity)&&ActorDeathLifetime(cod1Actors+1);
 }
 *l=victim;if(fault==1)l->serial++;
 return ActorDeathLifetime(cod1Actors)&&cod1Actors->turretMount.currentStack[0]==1&&
        ActorRefEqual(&l->entity,r)&&fault!=2;
}
static int ActorMapDeathHitLease(const GscEntityRef*r,cod1ActorLease_t*l){
 *l=victim;return ActorDeathLifetime(cod1Actors)&&cod1Actors->turretMount.currentStack[0]==6&&
        ActorRefEqual(&l->entity,r)&&fault!=3;
}
static int EntityValidate(void*ctx,const GscEntityRef*r){return G_Cod1EntitySameAllocation(r);}
/* impact scope */
static cod1ActorCriticalState_t ActorStateQueueKernel(cod1ActorRecord_t*a){return a->critical;}
/* gun pain */
static int ActorDamageProjection(cod1ActorRecord_t*a,uint64_t runtime,int killed,
 const cod1ActorLease_t*p,const GscEntityRef*launcher,int physical,cod1ActorCriticalState_t*out,C1GunPain*gun){
 if(gun)memset(gun,0,sizeof(*gun));
 int active=a->turretMount.currentStack[0];cod1ActorLease_t l;
 if(active!=6&&!ActorDamageImpactLease(&a->owner,&l,killed))return SD_INVALID;
 return SDQueuePlan(&a->critical,killed,active,0,out);
}
static void G_Cod1GscTestCombatCapture(gentity_t*e,gentity_t*p,GscCombatEventTicket*t){
 assert(e==g_entities+4);
 t->tracked=1;t->owner=victim.entity;
 if(p==g_entities+ENTITYNUM_WORLD){t->world=1;return;}
 if(p==g_entities+vehicle.slot){t->attacker.kind=GSC_EVENT_ENTITY;t->attacker.entity=vehicle;return;}
 assert(p==g_entities);
 t->attacker.kind=GSC_EVENT_ENTITY;t->attacker.entity=source.entity;
}
static int G_Cod1GscBlastActorCurrent(const GscCombatEventTicket*t,uint64_t serial,uint64_t runtime,int now){
 assert(t->tracked&&t->world&&ActorRefEqual(&t->owner,&victim.entity));
 return fault!=30&&serial==10&&runtime==66&&now==level.time;
}
static int blastLog[8];
static int G_Cod1GscTestCombatDamageEvent(const GscCombatEventTicket*t,int take){
 assert(t->world&&take>0&&events<8);blastLog[events++]=take;
 if(fault==31)cod1GenericActors->runtime++;
 if(fault==32)cod1Actors->nativeData.entity.health=g_entities[4].health=11;
 return fault!=33;
}
static int G_Cod1GscTestCombatDeathEvent(const GscCombatEventTicket*t){
 assert(t->world&&events<8&&events>=1&&blastLog[events-1]>0);
 blastLog[events++]=0;return fault!=34;
}
static int G_Cod1GscVehicleImpactEvent(GscCombatEventTicket*t,int take,int damage){
 assert(t->tracked&&!t->world&&ActorRefEqual(&t->attacker.entity,&vehicle));
 assert(damage==(take>0)&&events<8);blastLog[events++]=take;
 if(fault==35)fault=36;
 return fault!=37;
}
static int G_Cod1GscPlayerImpactEvent(GscCombatEventTicket*t,int take,int damage){
 assert(t->tracked&&ActorRefEqual(&t->attacker.entity,&source.entity));
 assert(damage==(take>0));assert(damage==!(events&1));++events;
 if(fault==4&&damage)cod1GenericActors->runtime++;
 return 1;
}
static int G_Cod1GscPlayerGunRelease(const GscCombatEventTicket*t,const GscEntityRef*g){
 assert(0);return 0;
}
/* damage attacker */
static int ActorDamageFinish(GscEntityRef r,uint64_t serial,uint64_t runtime,const float*point,
 const C1ScriptDamage*plan,int killed,const cod1ActorLease_t*p,const GscEntityRef*launcher,unsigned group,int physical,C1GunPain*gun){
 cod1ActorRecord_t*a=cod1Actors;cod1ActorCriticalState_t after;
 assert(point&&physical&&runtime==66&&serial==10&&ActorRefEqual(&r,&victim.entity));
 int result=ActorDamageProjection(a,runtime,killed,p,launcher,physical,&after,gun);
 assert(result!=SD_INVALID);if(result==SD_PENDING)a->critical=after;
 ActorDamageAttacker(a,p,launcher);if(killed)a->alive=0;
 a->damageTaken21c=plan->take;a->damageLocation230=1+group;lastGroup=group;finishes++;
 return 1;
}
/* blast API */
static int TurretUnmannedFiring(const GscEntityRef*r,unsigned team){
 return ActorRefEqual(r,&vehicle)&&team==1&&fault!=36;
}
/* typed strike */
static int draws,draw;
int G_Cod1MapTriggerRandom(uint32_t*out){
 assert(!draws++);*out=draw;return fault!=54;
}
/* player damage */
/* eye cache type */
static C1ActorEyeCache cod1ActorEyes[1];
static int samples,calls;
static int ActorGoalBuffers(const void*p,size_t n,void*o,size_t m,char*e,size_t c){return p!=o;}
static int ActorLookPrivate(void*p,size_t n){return p==cod1ActorEyes->origin;}
static int ActorClockLease(const GscEntityRef*ref,cod1ActorLease_t*l){*l=victim;return ActorRefEqual(ref,&l->entity);}
static int C1TeleportFinite(const float*v){return isfinite(v[0])&&isfinite(v[1])&&isfinite(v[2]);}
static int ActorEyeInvoke(void*u,const GscSpatialNativeRequest*q,GscSpatialNativeResult*out,
 char*error,size_t n,int(*current)(void*),void*ctx){
 assert(q->kind==GSC_SPATIAL_GET_EYE&&ActorRefEqual(&q->receiver,&victim.entity)&&q->now_ms==level.time);
 samples++;if(!current(ctx)||fault==20)return 0;
 out->kind=GSC_SPATIAL_RESULT_VECTOR;
 out->vector[0]=10;out->vector[1]=7;out->vector[2]=56;
 cod1ActorEyes->lease=victim;cod1ActorEyes->tick=q->now_ms;cod1ActorEyes->valid=1;
 memcpy(cod1ActorEyes->origin,out->vector,12);
 if(fault==21)cod1ActorEyes->tick--;
 if(fault==22)cod1ActorEyes->lease.serial++;
 if(fault==23)out->vector[0]=NAN;
 if(fault==24)out->vector[1]++;
 return 1;
}
/* player eye */
static int eye_owner(void*ctx){calls++;return ctx==&samples&&(fault!=25||calls<3);}
static void reset(void){
 cod1ActorRecord_t*a=cod1Actors;memset(cod1Actors,0,sizeof(cod1Actors));fault=events=finishes=0;
 *cod1GenericActors=(C1GARecord){1,66,victim};a->owner=victim.entity;a->serial=10;
 a->nativeData.entity.health=g_entities[4].health=1;a->allowDeathCC=1;
 a->nativeData.entity.takedamage=a->nativeData.entity.cell01bc=a->nativeData.entity.cell01c0=1;
 a->spatial.linked=a->alive=a->nativeDataInitialized=a->dataInitialized=1;
 a->critical.stack[0]=a->turretMount.currentStack[0]=1;
 a->turretMount.initialized=1;a->turretMount.serial=victim.serial;
 a->dobj.present=1;a->dobj.summary.topologySerial=37;a->dobj.summary.modelCount=3;a->dobj.summary.boneCount=9;
 a=cod1Actors+1;
 a->owner=(GscEntityRef){9,5,3};a->serial=11;a->sentientIndex=2;
 a->alive=a->nativeDataInitialized=a->dataInitialized=1;
 a->nativeData.entity.health=g_entities[5].health=100;
 a->critical.stack[0]=a->turretMount.currentStack[0]=2;
}
static void queueShooterDeath(void){
 cod1ActorRecord_t*a=cod1Actors+1;
 cod1ActorCriticalState_t next;
 assert(a->alive&&SDQueuePlan(&a->critical,1,a->turretMount.currentStack[0],0,&next)==SD_PENDING);
 a->critical=next;a->alive=0;
 a->nativeData.entity.health=g_entities[5].health=-36;
 a->damageTaken21c=136;a->damageLocation230=1;
 ActorDamageAttacker(a,&source,NULL);
 assert(ActorDeathLifetime(a));
}
static void eye_query(void){
 cod1ActorBlastTarget_t t;
 float eye[3]={0};
 reset();assert(G_Cod1ActorBlastTarget(4,&t)==1);
 assert(G_Cod1ActorBlastEye(&t,eye,eye_owner,&samples)&&samples==1&&eye[2]==56);
 assert(G_Cod1ActorBlastEye(&t,eye,eye_owner,&samples)&&samples==1);
 cod1ActorEyes->lease.serial++;
 assert(G_Cod1ActorBlastEye(&t,eye,eye_owner,&samples)&&samples==2);
 level.time++;
 assert(G_Cod1ActorBlastEye(&t,eye,eye_owner,&samples)&&samples==3);
 level.time--;
 for(fault=20;fault<=25;fault++){
  calls=0;cod1ActorEyes->valid=0;eye[0]=99;
  assert(!G_Cod1ActorBlastEye(&t,eye,eye_owner,&samples)&&eye[0]==99);
 }
 fault=0;t.serial++;assert(!G_Cod1ActorBlastEye(&t,eye,eye_owner,&samples));
 t.serial--;assert(!G_Cod1ActorBlastEye(&t,cod1ActorEyes->origin,eye_owner,&samples));
 puts("PASS actor blast eye, live tag reuse, new time, replacement and 8 refusals");
}
static void physical(void){
 int n=0;
 static const unsigned pair[][2]={{1,2},{2,1},{1,3},{2,3},{3,1},{3,2}};
 for(int pending=0;pending<=1;pending++)
 for(unsigned i=0;i<sizeof(pair)/sizeof(pair[0]);i++)for(int amount=1;amount<=201;amount+=4)
 for(int group=0;group<=2;group++)for(int helmet=0;helmet<=1;helmet++){
  C1ActorBulletStrike h={0},bad;
  const unsigned from=pair[i][0],side=pair[i][1],other=6u-side-from;
  cod1ActorRecord_t*a=cod1Actors;
  int location=helmet&&group==1?2:group;
  int take=(int)((double)amount*cod1DamageTable.values[location]);if(!take)take=1;
  reset();
  a->sentientIndex=1;a->nativeData.entity.health=g_entities[4].health=100;
  a->nativeData.entity.cell0010=helmet?0x2000:0;
  cod1Sentients[1].defaults.team=side;
  cod1Sentients[2].defaults.team=from;
  h.source=(cod1ActorLease_t){{9,5,3},1,2,2,11};h.victim=victim;
  h.part=(cod1LocationPart_t){1,2,0,37,group};h.part.actor=ActorSpatialKey(&victim);
  h.direction[0]=3;h.direction[1]=4;h.incident=amount;
  assert(ActorBulletStrikePlan(&h)&&!h.sourcePending&&ActorBulletStrikeCurrent(&h));
  assert(h.location==location&&h.plan.take==take&&h.health==100&&!finishes&&!events);
  if(from==1){
   C1ActorBulletStrike tank=h;tank.turret=vehicle;
   assert(!ActorBulletStrikePlan(&tank));
   memset(&tank.source,0,sizeof(tank.source));
   assert(ActorBulletStrikePlan(&tank)&&!tank.sourcePending&&ActorBulletStrikeCurrent(&tank));
   assert(tank.plan.take==take&&tank.location==location);
   bad=tank;bad.turret.generation++;assert(!ActorBulletStrikeCurrent(&bad));
   bad=tank;bad.sourceTeam=2;assert(!ActorBulletStrikeCurrent(&bad));
   fault=36;assert(!ActorBulletStrikeCurrent(&tank));fault=0;
  }
  bad=h;bad.gunPain.stop++;assert(!ActorBulletStrikeCurrent(&bad));
  bad=h;bad.gunPain.gun.generation++;assert(!ActorBulletStrikeCurrent(&bad));
  bad=h;bad.part.topology++;assert(!ActorBulletStrikeCurrent(&bad));
  bad=h;bad.source.serial++;assert(!ActorBulletStrikeCurrent(&bad));
  bad=h;bad.source.entity.epoch++;assert(!ActorBulletStrikeCurrent(&bad));
  bad=h;bad.source.entity.slot=4;assert(!ActorBulletStrikeCurrent(&bad));
  bad=h;bad.victim.serial++;assert(!ActorBulletStrikeCurrent(&bad));
  bad=h;bad.part.kind=0;assert(!ActorBulletStrikeCurrent(&bad));
  bad=h;bad.runtime++;assert(!ActorBulletStrikeCurrent(&bad));
  ++level.time;assert(!ActorBulletStrikeCurrent(&h));--level.time;
  cod1Sentients[2].defaults.team=side;assert(!ActorBulletStrikeCurrent(&h));
  assert(h.sourceTeam==from&&h.victimTeam==side);
  /* The third team would permit a fresh strike, but cannot take ownership
   * of the original request between event reservation and commit. */
  cod1Sentients[2].defaults.team=other;
  assert(!ActorBulletStrikeCurrent(&h)&&!ActorBulletStrikeCommit(&h));
  cod1Sentients[2].defaults.team=from;
  cod1Sentients[1].defaults.team=other;
  assert(!ActorBulletStrikeCurrent(&h)&&!ActorBulletStrikeCommit(&h));
  cod1Sentients[1].defaults.team=side;
  cod1ActorRecord_t live=cod1Actors[1];
  cod1Actors[1].alive=0;assert(!ActorBulletStrikeCurrent(&h));cod1Actors[1]=live;
  queueShooterDeath();
  assert(!ActorBulletStrikeCurrent(&h)&&!ActorBulletStrikeCommit(&h));
  bad=h;assert(ActorBulletStrikePlan(&bad)&&bad.sourcePending&&ActorBulletStrikeCurrent(&bad));
  cod1ActorRecord_t dying=cod1Actors[1];
  cod1Actors[1].critical.commands[0].state=7;
  assert(!ActorBulletStrikeCommit(&bad));
  /* A consumed SET 6 keeps the allocation but ends the outgoing volley. */
  cod1Actors[1].turretMount.currentStack[0]=6;cod1Actors[1].critical.command_count=0;
  assert(ActorDeathLifetime(cod1Actors+1)&&!ActorBulletStrikeCommit(&bad));
  cod1Actors[1]=live;g_entities[5].health=live.nativeData.entity.health;
  assert(!ActorBulletStrikeCommit(&bad));
  if(pending){cod1Actors[1]=dying;g_entities[5].health=dying.nativeData.entity.health;h=bad;}
  a->nativeData.entity.health=90;assert(!ActorBulletStrikeCommit(&h));a->nativeData.entity.health=100;
  assert(!events&&!finishes&&g_entities[4].health==100);
  assert(ActorBulletStrikeCommit(&h)&&finishes==1&&!events&&lastGroup==location);
  assert(a->nativeData.entity.health==100-take&&g_entities[4].health==100-take&&a->alive==(take<100));
  assert(!memcmp(cod1Actors+1,pending?&dying:&live,sizeof(live)));
  if(take>=100)assert(a->damageAttacker.serial==11&&a->damageAttacker.owner.slot==5);
  assert(!ActorBulletStrikeCommit(&h)&&finishes==1);
  n++;
 }
 for(int pending=0;pending<=1;pending++){
  /* The 30,15,7 penetration in Burnville crosses the same actor twice.
   * Plan the second injury on the first one's queue, and reject replays. */
  C1ActorBulletStrike first={0},again,bad,third;
  reset();cod1Actors->sentientIndex=1;
  cod1Actors->nativeData.entity.health=g_entities[4].health=116;
  if(pending)queueShooterDeath();
  cod1Sentients[1].defaults.team=2;cod1Sentients[2].defaults.team=1;
  first.source=(cod1ActorLease_t){{9,5,3},1,2,2,11};first.victim=victim;
  first.part=(cod1LocationPart_t){1,2,0,37,4};first.part.actor=ActorSpatialKey(&victim);
  first.direction[0]=1;first.incident=30;first.segment=1;
  cod1DamageTable.values[4]=0.4f;
  assert(ActorBulletStrikePlan(&first)&&first.plan.take==12&&first.plan.after==104);
  again=first;again.part.bone=3;again.incident=7;again.segment=3;
  assert(ActorBulletStrikePredict(&again,&first)&&ActorBulletStrikePending(&again,&first));
  assert(again.health==104&&again.plan.take==2&&again.plan.after==102);
  assert(!ActorBulletStrikeCurrent(&again)&&!ActorBulletStrikeCommit(&again));
  bad=again;bad.segment=2;assert(!ActorBulletStrikePredict(&bad,&first));
  bad=again;bad.segment=14;assert(!ActorBulletStrikePredict(&bad,&first));
  bad=again;bad.incident=16;assert(!ActorBulletStrikePredict(&bad,&first));
  bad=first;bad.victim.serial++;assert(!ActorBulletStrikePending(&again,&bad));
  bad=first;bad.runtime++;assert(!ActorBulletStrikePending(&again,&bad));
  bad=first;bad.sourcePending^=1;assert(!ActorBulletStrikePending(&again,&bad));
  bad=again;bad.sourcePending^=1;assert(!ActorBulletStrikePending(&bad,&first));
  bad=first;bad.plan.after++;assert(!ActorBulletStrikePending(&again,&bad));
  bad=first;bad.segment=UINT32_MAX;assert(!ActorBulletStrikePending(&again,&bad));
  bad=first;bad.pending.top++;assert(!ActorBulletStrikePending(&bad,NULL));
  bad=again;bad.dismounted=1;assert(!ActorBulletStrikePending(&bad,&first));
  third=again;third.incident=1;third.segment=5;
  assert(ActorBulletStrikePredict(&third,&again)&&third.health==102&&third.plan.after==101);
  assert(!finishes&&!events&&g_entities[4].health==116);
  assert(ActorBulletStrikeCommit(&first)&&finishes==1&&g_entities[4].health==104);
  assert(!ActorBulletStrikeCommit(&third)&&finishes==1);
  assert(ActorBulletStrikeCommit(&again)&&finishes==2&&g_entities[4].health==102);
  assert(ActorBulletStrikeCommit(&third)&&finishes==3&&g_entities[4].health==101);
  assert(!ActorBulletStrikeCommit(&again)&&!ActorBulletStrikeCommit(&third));
  cod1DamageTable.values[4]=0;
 }
 puts("PASS live and pending three-hit sequences, no writes before commit and stale contacts");
 {
  /* A captured MG contact sent 100 incident damage to hit group 4.
   * Use a controlled multiplier and verify the original team change. */
  C1ActorBulletStrike h={0};
  reset();cod1Actors->sentientIndex=1;
  cod1Actors->nativeData.entity.health=g_entities[4].health=5;
  cod1Sentients[1].defaults.team=cod1Sentients[2].defaults.team=2;
  h.source=(cod1ActorLease_t){{9,5,3},1,2,2,11};h.victim=victim;
  cod1DamageTable.values[4]=1.0f;
  h.part=(cod1LocationPart_t){1,2,0,37,4};h.part.actor=ActorSpatialKey(&victim);
  h.direction[0]=1;h.incident=100;
  assert(!ActorBulletStrikePlan(&h)&&!finishes&&!events&&g_entities[4].health==5);
  cod1Sentients[1].defaults.team=3;
  assert(ActorBulletStrikePlan(&h)&&h.location==4&&h.plan.take==100&&h.plan.after==-95);
  assert(ActorBulletStrikeCommit(&h)&&!cod1Actors->alive&&g_entities[4].health==-95);
  assert(cod1Actors->damageAttacker.serial==11&&cod1Actors->damageAttacker.owner.slot==5);
  assert(!ActorBulletStrikeCommit(&h)&&finishes==1&&!events);
  cod1DamageTable.values[4]=0;
 }
 assert(n==3672);
 printf("PASS %d physical strikes, live and pending shooters, armor, stale teams and no player tickets\n",n);
}
static int worldDamage,worldDeath,worldAmount;
static int worldActive(void*ctx){return ctx==&worldDamage&&fault!=6;}
static int worldPost(uintptr_t token,const GscShotRequest*q,int action,GscEntityRef ref,int32_t take,
                     GscDamageFence current,void*user){
 assert(token==11);
 if(!current(user))return 0;
 if(action==SH_CHECK)return 1;
 assert(ActorRefEqual(&ref,&victim.entity));
 if(action==SH_DAMAGE){
  ++worldDamage;
  assert(take>0);worldAmount=take;
  if(fault==7)cod1GenericActors->runtime++;
  if(fault==8)cod1Actors->dobj.summary.topologySerial++;
  if(fault==9)g_entities[4].health=cod1Actors->nativeData.entity.health=33;
 }else{
  ++worldDeath;
  assert(action==SH_DEATH&&worldDamage==worldDeath&&!take);
  if(fault==10)level.time++;
 }
 return current(user);
}
static void world(void){
 const float dir[3]={3,4,0};
 cod1ActorRecord_t*a=cod1Actors;
 cod1LocationTraceResult_t h={4,sizeof(h),{4,{1,2,3}},{1,2,0,37,2}};
 GscShotRequest q={0};
 cod1WorldShot_t w={&q,worldPost,11,worldActive,&worldDamage,NULL};
 q.epoch=9;q.runtime=66;q.now_ms=level.time;
 h.part.actor=ActorSpatialKey(&victim);
 for(int group=1;group<=2;group++)for(int armor=0;armor<=1;armor++)
 for(int hp=1;hp<=117;hp+=4)for(int repeat=0;repeat<2;repeat++){
  reset();worldDamage=worldDeath=0;
  a->nativeData.entity.health=g_entities[4].health=hp;
  a->nativeData.entity.cell0010=armor?0x2000:0;h.part.hitGroup=group;
  int amount=(armor||group==2)?420:26;
  assert(ActorDirectHit(NULL,&w,&h,dir,105)&&!events&&finishes==1);
  assert(worldDamage==1&&worldAmount==amount&&worldDeath==(hp<=amount));
  assert(a->damageWorldEpoch==9&&!a->damageAttacker.serial&&g_entities[4].health==hp-amount);
  if(hp<=amount){
   assert(ActorDeathLifetime(a));
   if(repeat){
    assert(ActorDirectHit(NULL,&w,&h,dir,105)&&worldDamage==2&&worldDeath==2&&finishes==2);
    assert(a->critical.command_count==1&&!a->damageAttacker.serial);
   }
  }
 }
 for(int code=5;code<=10;code++){
  reset();worldDamage=worldDeath=0;fault=code;
  int result=ActorDirectHit(NULL,&w,&h,dir,105);
  assert(result==(code==9)&&finishes==result&&!events);
  assert(worldDamage==(code>=7)&&worldDeath==(code==10));
  if(code==9)assert(g_entities[4].health==33&&a->alive);
  level.time=q.now_ms;
 }
 reset();worldDamage=worldDeath=0;
 ++q.runtime;assert(!ActorDirectHit(NULL,&w,&h,dir,105));--q.runtime;
 ++q.epoch;assert(!ActorDirectHit(NULL,&w,&h,dir,105));--q.epoch;
 ++q.now_ms;assert(!ActorDirectHit(NULL,&w,&h,dir,105));--q.now_ms;
 assert(!ActorDirectHit(&source.entity,&w,&h,dir,105)&&!ActorDirectHit(NULL,NULL,&h,dir,105));
 assert(!ActorPhysicalImpact(NULL,&w,victim.entity,10,NULL,h.trace.endpos,dir,105,0));
 assert(!ActorPhysicalImpact(NULL,&w,victim.entity,10,NULL,h.trace.endpos,dir,105,1));
 assert(!ActorPhysicalImpact(&source.entity,NULL,victim.entity,10,NULL,h.trace.endpos,dir,105,1));
 assert(!ActorPhysicalImpact(NULL,NULL,victim.entity,0,&h.part,h.trace.endpos,dir,105,1));
 assert(!worldDamage&&!worldDeath&&!events&&!finishes);
 q.vehicle=vehicle;q.program=17;
 for(int k=0;k<2;k++)for(int hp=1;hp<=210;hp+=2){
  reset();worldDamage=worldDeath=0;fault=5;
  a->nativeData.entity.health=g_entities[4].health=hp;
  int amount=k?105:420;
  if(k){
   cod1ActorBlastTarget_t area={victim.entity,10,1};
   assert(G_Cod1ActorVehicleImpact(&vehicle,&area,h.trace.endpos,dir,105));
   assert(!worldDamage&&!worldDeath&&events==1+(hp<=amount)&&blastLog[0]==105);
   if(events==2)assert(!blastLog[1]);
  }else{
   h.part.hitGroup=2;
   assert(ActorDirectHit(NULL,&w,&h,dir,105)&&!events&&worldDamage==1&&worldDeath==(hp<=amount));
  }
  assert(finishes==1&&!a->damageWorldEpoch&&!a->damageAttacker.serial);
  assert(ActorRefEqual(&a->damageAttacker.owner,&vehicle)&&g_entities[4].health==hp-amount);
  assert(lastGroup==(k?0:2)&&ActorDeathLifetime(a)==(hp<=amount));
 }
 for(int code=35;code<=37;code++){
  cod1ActorBlastTarget_t area={victim.entity,10,1};
  reset();fault=code;
  assert(!G_Cod1ActorVehicleImpact(&vehicle,&area,h.trace.endpos,dir,105)&&!finishes&&events==(code!=36));
 }
 reset();worldDamage=worldDeath=0;q.program=0;
 assert(!ActorDirectHit(NULL,&w,&h,dir,105)&&!worldDamage&&!finishes);
 q.program=17;q.vehicle.generation++;
 assert(!ActorDirectHit(NULL,&w,&h,dir,105)&&!worldDamage&&!finishes);
 puts("PASS 210 vehicle hits independent of WORLD, lethal and surviving, 5 stale or failed dispatches");
 puts("PASS 240 WORLD hits with location and armor, pending death, callbacks and 11 refusals");
}
#define COD1_PLAYER_LOCATION_SHOTS 1
#define VectorMA(a,b,c,d) do{for(int j=0;j<3;j++)(d)[j]=(a)[j]+(b)*(c)[j];}while(0)
#define trap_Trace(t,...) do{memset((t),0,sizeof(*(t)));assert(0);}while(0)
#define G_Damage(...) assert(0)
enum {SVF_CASTAI=1,COD1_LOCATION_PRIORITIES=20,COD1_SPATIAL_OK=1,SURF_NOIMPACT=0x10};
typedef struct {unsigned version,bytes,mask;int owner,suppressedEntity;
 unsigned char priorities[20];vec3_t start,end;}cod1LocationTraceRequest_t;
#include "bg_cod1_bullet_priority14.h"
typedef struct {double amount;}cwDef_t;
static cwDef_t meleeDef;
static const cwDef_t*CW_Get(int i){return i==11?&meleeDef:NULL;}
static double CW_Number(const cwDef_t*d,const char*k){assert(!strcmp(k,"meleeDamage"));return d->amount;}
static int CW_Active(const playerState_t*ps){return ps->weapon==9;}
static int CW_FamilyRoot(int i){return i==11?6:-1;}
static int CW_WeaponRoot(int weapon){return weapon==9?6:-1;}
static void G_Cod1WeaponAngles(gentity_t*g,int weapon,vec3_t angles){
 assert(g==g_entities&&weapon==9);angles[0]=angles[1]=angles[2]=0;
}
static void AngleVectors(const vec3_t angles,vec3_t dir,vec3_t right,vec3_t up){
 assert(!angles[0]&&!angles[1]);dir[0]=1;dir[1]=dir[2]=0;
}
static void CalcMuzzlePointForActivate(gentity_t*g,vec3_t dir,vec3_t right,vec3_t up,vec3_t start){
 start[0]=3;start[1]=4;start[2]=43;
}
static cod1LocationTraceResult_t contact;
static int traces,segments;
static int trap_Cod1LocationTrace(cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*result){
 assert(!traces++&&q->version==4&&q->bytes==sizeof(*q)&&!q->owner&&q->suppressedEntity==ENTITYNUM_NONE);
 assert(q->mask==0x0280e031&&q->start[0]==3&&q->end[0]==67&&q->start[1]==4&&q->end[2]==43);
 for(int i=0;i<20;i++)assert(q->priorities[i]==(!i?1:i<18?3:0));
 *result=contact;
 if(fault==51)q->owner++;
 return fault!=50;
}
int G_Cod1PlayerMeleeTriggers(const GscEntityRef*p,const vec3_t start,const vec3_t end,int base){
 assert(traces==1&&!segments++&&!draws&&!events&&ActorRefEqual(p,&source.entity));
 assert(base==40&&start[0]==3&&!memcmp(end,contact.trace.endpos,12));
 if(fault==52)++level.time;
 if(fault==53)++cod1Actors->dobj.summary.topologySerial;
 return fault!=55;
}
/* player swing */
static void prepareSwing(void){
 static gclient_t client={{9,{37,63,0}}};
 reset();draws=traces=segments=0;draw=12;meleeDef.amount=40;
 g_entities[0].client=&client;g_entities[0].health=100;
 g_entities[4].takedamage=0; /* The shell must not control the Actor. */
 g_entities[4].health=cod1Actors->nativeData.entity.health=90;
 contact=(cod1LocationTraceResult_t){4,sizeof(contact),{4,{35,4,43},.5f},{1,2,3,37,0}};
 contact.part.actor=ActorSpatialKey(&victim);
}
static void melee(void){
 cod1ActorRecord_t*a=cod1Actors;
 for(int kind=1;kind<=2;kind++)for(int group=0;group<=2;group++)for(int mod=0;mod<5;mod++){
  int take=(int)((40+mod)*cod1DamageTable.values[group]),killed=take>=90;
  prepareSwing();contact.part.kind=kind;contact.part.hitGroup=group;draw=200+mod;
  G_Cod1MeleeAttack(g_entities,11);
  assert(traces==1&&segments==1&&draws==1&&events==1+killed&&finishes==1);
  assert(g_entities[4].health==90-take&&a->nativeData.entity.health==90-take);
  assert(a->damageTaken21c==take&&lastGroup==group&&a->alive==!killed);
  assert(ActorRefEqual(&a->damageAttacker.owner,&source.entity)&&a->damageAttacker.serial==source.serial);
  assert(killed?ActorDeathLifetime(a):a->critical.stack[a->critical.top]==7);
 }
 prepareSwing();contact.part.hitGroup=1;a->nativeData.entity.cell0010=0x2000;
 G_Cod1MeleeAttack(g_entities,11);assert(lastGroup==2&&ActorDeathLifetime(a)&&events==2);
 prepareSwing();a->allowDeathCC=0;contact.part.hitGroup=2;
 a->critical.stack[0]=a->turretMount.currentStack[0]=9;
 G_Cod1MeleeAttack(g_entities,11);assert(a->deathPendingD0&&g_entities[4].health==1&&events==1);
 for(int code=0;code<=22;code++){
  prepareSwing();
  switch(code){
   case 0:case 1:case 2: /* World, glass, miss all terminate the swing. */
    memset(&contact.part,0,sizeof(contact.part));
    contact.trace.entityNum=code==0?ENTITYNUM_WORLD:code==1?3:ENTITYNUM_NONE;
    if(code==1)contact.trace.contents=0x10;
    if(code==2){contact.trace.fraction=1;contact.trace.endpos[0]=67;}
    break;
   case 3:contact.trace.surfaceFlags=SURF_NOIMPACT;break;
   case 4:a->nativeData.entity.takedamage=0;g_entities[4].takedamage=1;break;
   case 5:contact.trace.allsolid=1;break;
   case 6:contact.part.actor.serial++;break;
   case 7:contact.part.actor.slot++;break;
   case 8:contact.part.topology++;break;
   case 9:contact.trace.endpos[0]++;break;
   case 10:contact.trace.fraction=NAN;break;
   case 11:contact.trace.entityNum=-1;break;
   case 12:contact.trace.entityNum=ENTITYNUM_NONE;break;
   case 13:contact.bytes--;break;
   case 14:contact.version++;break;
   case 15:contact.part.kind=7;break;
   case 16:a->spatial.linked=0;break;
   default:fault=code-17+50;break;
  }
  G_Cod1MeleeAttack(g_entities,11);
  if(fault==52)--level.time;
  assert(traces==1&&!events&&!finishes&&draws==(fault==54)&&g_entities[4].health==90);
  if(code<=4)assert(segments==1);
 }
 prepareSwing();
 G_Cod1MeleeAttack(g_entities,-1);G_Cod1MeleeAttack(g_entities,12);
 g_entities->client->ps.weapon=10;G_Cod1MeleeAttack(g_entities,11);g_entities->client->ps.weapon=9;
 meleeDef.amount=0;G_Cod1MeleeAttack(g_entities,11);
 meleeDef.amount=NAN;G_Cod1MeleeAttack(g_entities,11);
 meleeDef.amount=INT_MAX;G_Cod1MeleeAttack(g_entities,11);
 assert(!traces&&!segments&&!events&&!draws);
 g_entities->client=NULL;
 puts("PASS player melee event to Actor, 30 location hits, armor and death protection, obstacles and stale contacts");
}
int main(void){
 eye_query();physical();world();melee();
 const float dir[3]={3,4,0};cod1ActorRecord_t*a=cod1Actors;cod1ActorLease_t l;
 cod1LocationTraceResult_t h={4,sizeof(h),{4,{1,2,3}},{1,2,0,37,2}};
 reset();h.part.actor=ActorSpatialKey(&victim);
 assert(G_Cod1ActorShotDamage(&source.entity,&h,dir,105)&&g_entities[4].health==-419);
 assert(!a->alive&&events==2&&ActorDeathLifetime(a));
 assert(G_Cod1ActorShotDamage(&source.entity,&h,dir,105)&&g_entities[4].health==-839);
 assert(events==4&&finishes==2&&a->critical.command_count==1&&ActorDeathLifetime(a));
 assert(!ActorDamageImpactLease(&a->owner,&l,0));
 {
  /* The blast ran before the script enumerated actors in the same frame.
   * A second, signed DoDamage still observes a pending death. */
  const float pos[]={20,80,40};C1ScriptDamage plan;int32_t after;
  cod1ActorRecord_t saved=*a;cod1ActorCriticalState_t projected;
  assert(SDPlan(SD_ACTOR,-949,pos,pos,-999,1,4,&a->critical,&plan));
  assert(plan.take==1&&SDDeath(plan.after,&after)==1&&after==-999);
  SDInlineOrigin(&plan,1,-949,pos,pos);
  assert(!plan.hasDirection&&plan.hasActorVector);
  assert(ActorDamageProjection(a,66,1,NULL,NULL,0,&projected,NULL)==SD_PENDING);
  assert(projected.command_count==1&&projected.commands[0].state==6&&projected.stack[0]==6);
  assert(!ActorDamageRecordFields(&a->owner,dir,1,0,1,0));
  assert(!G_Cod1ActorRecordDamageState(&a->owner,dir,1,1));
  fault=2;assert(!ActorDamageRecordFields(&a->owner,dir,1,1,1,0));fault=0;
  assert(!memcmp(&saved,a,sizeof(saved)));
  ActorDamageAttacker(a,NULL,NULL);
  assert(ActorDamageRecordFields(&a->owner,plan.direction,plan.take,1,1,0));
  assert(!a->damageLocation230&&!ActorDeathLifetime(a));
  a->damageLocation230=1;
  ActorDamageAttacker(a,NULL,NULL);
  assert(a->damageTaken21c==1&&!memcmp(a->damageDirection224,plan.direction,12)&&ActorDeathLifetime(a));
  *a=saved;fault=1;
  assert(!ActorDamageRecordFields(&a->owner,dir,1,1,1,0)&&a->damageStateUnavailable);
  *a=saved;fault=0;
  puts("PASS repeated lethal script hit, one death command, signed amount, legacy and stale owner refusals");
 }
 for(fault=1;fault<=2;fault++)assert(!G_Cod1ActorShotDamage(&source.entity,&h,dir,105));
 fault=0;h.part.topology++;assert(!G_Cod1ActorShotDamage(&source.entity,&h,dir,105));h.part.topology--;
 a->critical.commands[0].state=7;assert(!G_Cod1ActorShotDamage(&source.entity,&h,dir,105));
 a->critical.commands[0].state=6;a->turretMount.currentStack[0]=6;a->critical.command_count=0;
 assert(G_Cod1ActorShotDamage(&source.entity,&h,dir,105)&&g_entities[4].health==-999);
 assert(!a->critical.command_count&&events==6);
 fault=3;assert(!G_Cod1ActorShotDamage(&source.entity,&h,dir,105));
 reset();fault=4;assert(!G_Cod1ActorShotDamage(&source.entity,&h,dir,105)&&!finishes&&events==1);
 cod1ActorBlastTarget_t area={0};
 reset();assert(G_Cod1ActorBlastTarget(4,&area)==1&&area.serial==10);
 assert(G_Cod1ActorBlastTarget(0,&area)==0&&G_Cod1ActorBlastTarget(6,&area)<0);
 a->nativeData.entity.health=g_entities[4].health=100;
 assert(G_Cod1ActorBlastDamage(&source.entity,&area,h.trace.endpos,dir,236));
 assert(events==2&&finishes==1&&lastGroup==0&&a->damageTaken21c==236&&
        g_entities[4].health==-136&&ActorDeathLifetime(a));
 reset();area.serial++;assert(!G_Cod1ActorBlastDamage(&source.entity,&area,h.trace.endpos,dir,236));
 area.serial--;area.entity.generation++;
 assert(!G_Cod1ActorBlastDamage(&source.entity,&area,h.trace.endpos,dir,236)&&!events&&!finishes);
 area.entity.generation--;a->nativeData.entity.takedamage=0;
 assert(G_Cod1ActorBlastDamage(&source.entity,&area,h.trace.endpos,dir,236)&&!events&&!finishes);
 reset();a->nativeData.entity.health=g_entities[4].health=100;
 assert(G_Cod1ActorBlastDamage(&source.entity,&area,h.trace.endpos,dir,20));
 assert(g_entities[4].health==80&&events==1&&finishes==1&&lastGroup==0&&a->alive);
 for(int hp=1;hp<=117;hp+=4)for(int amount=1;amount<=270;amount+=23){
  reset();a->nativeData.entity.health=g_entities[4].health=hp;
  assert(G_Cod1ActorScriptBlastDamage(&area,h.trace.endpos,dir,amount));
  assert(finishes==1&&lastGroup==0&&a->damageWorldEpoch==9&&!a->damageAttacker.serial);
  assert(g_entities[4].health==hp-amount&&a->nativeData.entity.health==hp-amount);
  assert(events==1+(hp<=amount)&&blastLog[0]==amount&&(hp>amount||blastLog[1]==0));
  assert(hp>amount?a->alive:ActorDeathLifetime(a));
 }
 for(int active=9;active<=11;active+=2){
  reset();a->nativeData.entity.health=g_entities[4].health=100;a->allowDeathCC=0;
  a->critical.stack[0]=a->turretMount.currentStack[0]=active;
  assert(G_Cod1ActorScriptBlastDamage(&area,h.trace.endpos,dir,236));
  assert(a->deathPendingD0&&g_entities[4].health==1&&events==1&&finishes==1&&blastLog[0]==99);
  assert(G_Cod1ActorScriptBlastDamage(&area,h.trace.endpos,dir,236)&&events==1&&finishes==1);
 }
 for(int code=30;code<=34;code++){
  reset();fault=code;
  int ok=G_Cod1ActorScriptBlastDamage(&area,h.trace.endpos,dir,236);
  assert(ok==(code==32)&&finishes==ok&&events==(code==30?0:code==34?2:1));
  assert(g_entities[4].health==(ok?11:code==30?1:-235));
 }
 reset();area.serial++;assert(!G_Cod1ActorScriptBlastDamage(&area,h.trace.endpos,dir,236));
 area.serial--;area.entity.generation++;assert(!G_Cod1ActorScriptBlastDamage(&area,h.trace.endpos,dir,236));
 area.entity.generation--;assert(!G_Cod1ActorBlastDamage(NULL,&area,h.trace.endpos,dir,236));
 fault=5;assert(!G_Cod1ActorScriptBlastDamage(&area,h.trace.endpos,dir,236)&&!events&&!finishes);
 reset();cod1ActorBlastTarget_t disabled;
 assert(G_Cod1ActorBlastTarget(4,&disabled)==1&&disabled.damageable);
 a->nativeData.entity.takedamage=0;
 assert(G_Cod1ActorBlastTarget(4,&disabled)==1&&!disabled.damageable);
 reset();cod1Actors->alive=0;cod1Actors->nativeData.entity.health=g_entities[4].health=-10;
 assert(G_Cod1ActorBlastTarget(4,&disabled)==1&&disabled.damageable);
 cod1Actors->nativeData.entity.nativeContents=CONTENTS_CORPSE;
 assert(G_Cod1ActorBlastTarget(4,&disabled)==1&&!disabled.damageable);
 reset();
 for(int amount=-5;amount<=0;amount++){
  float zero[3]={0};C1ScriptDamage probe;
  reset();a->nativeData.entity.health=g_entities[4].health=80;
  assert(SDAreaPlan(amount,zero,1,80,1,&a->critical,&probe)&&probe.hasDirection&&
      probe.take==1&&!memcmp(probe.direction,zero,sizeof(zero)));
  assert(G_Cod1ActorScriptBlastDamage(&area,h.trace.endpos,zero,amount));
  assert(g_entities[4].health==79&&events==1&&blastLog[0]==1);
 }
 puts("PASS 360 WORLD radius hits, protected states, stale ACTOR/VM, healing and callback refusals");
 puts("PASS same-tick player impacts, single SET 6, selected death, health floor, blast without a bone and stale receivers");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    live = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
    host = ROOT / "src/game/gsc_host"
    reg = (live / "g_cod1_actor_registry.inc").read_text(encoding="utf-8")
    a = reg.index("static int ActorDeathLifetime(")
    code = FIXTURE.replace("/* lifetime */", reg[a:reg.index("\n}", a) + 2])
    writer = (live / "g_cod1_actor_damage_direction.inc").read_text(encoding="utf-8")
    a = writer.index("static int ActorDamageImpactLease(")
    code = code.replace("/* impact scope */", writer[a:])
    api = (host / "g_cod1_actor_bullet.h").read_text(encoding="utf-8")
    code = code.replace("/* blast API */", api[api.index("typedef struct {"):api.index("int G_Cod1ActorBlastTarget")])
    look = (live / "g_cod1_actor_look_host.inc").read_text(encoding="utf-8")
    a = look.index("} C1ActorEyeCache;")
    code = code.replace("/* eye cache type */", look[look.rindex("typedef struct", 0, a):a+len("} C1ActorEyeCache;")])
    a = look.index("/* 18D2C uses")
    code = code.replace("/* player eye */", look[a:look.index("const GscSpatialNativeHost*G_Cod1ActorSpatialNativeHost", a)])
    damage = (host / "g_cod1_actor_bullet.inc").read_text(encoding="utf-8")
    shot = (live / "g_cod1_actor_shoot.inc").read_text(encoding="utf-8")
    a = shot.index("typedef struct {\n cod1ActorLease_t source,victim;")
    b = shot.index("} C1ActorBulletStrike;", a) + len("} C1ActorBulletStrike;")
    finish = (ROOT / "src/game/gsc_host/g_cod1_actor_damage_finish.inc").read_text(encoding="utf-8")
    gun_def = finish[finish.index("typedef struct { GscEntityRef gun; int stop;"):finish.index("} C1GunPain;")+len("} C1GunPain;")]
    code = code.replace("/* gun pain */", gun_def)
    start = finish.index("static void ActorDamageAttacker(")
    code = code.replace("/* damage attacker */", finish[start:finish.index("\n}", start) + 2])
    x = finish.index("static int ActorDamageFoe(")
    y = finish.index("\n}", x) + 2
    code = code.replace("/* typed strike */", shot[a:b] + "\n" + finish[x:y])
    code = code.replace("/* player damage */", damage[damage.index("int G_Cod1ActorShotActive("):])
    weapon = (ROOT / "src/game/g_weapon.c").read_text(encoding="utf-8")
    start = weapon.index("#define COD1_MELEE_RANGE")
    end = weapon.index("\n}", weapon.index("void G_Cod1MeleeAttack(", start)) + 2
    code = code.replace("/* player swing */", weapon[start:end])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(live.parent), "/I" + str(ROOT / "src/game"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
