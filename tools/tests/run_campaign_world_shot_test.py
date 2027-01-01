"""Exercise 32090 from linked GSC down to the actual WORLD ray and back.

Use the campaign VM, Session command, GAME dispatch, weapon reader, endpoint
and traversal. Supply controlled trace, trigger, target and publication services.
The separate impact, player and melee_trigger tests exercise these endpoints.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_script_chain_test import WORLD, source as linked
from run_campaign_vehicle_event_test import ROOT, CAMPAIGN, stage

GAME = ROOT / "src/game"
HOST = GAME / "gsc_host"
LANE = CAMPAIGN / "src/game"
DRIVER = r"""
extern void setup_world(GscSession *);
extern void expect_world(void);
extern void setup_vehicle(GscSession *,uint64_t,int);
extern void expect_vehicle(int);
extern int fire_world(void*,const GscShotRequest*,GscShotGate,uintptr_t,char*,size_t);
int main(void){
 for(int stack=0;stack<2;stack++){
    Trial t;shots=1;
    start(&t,stack,0,
       "main(){a=getent(\"actor\",\"targetname\");s=getent(\"source\",\"targetname\");"
       "level thread shared\\listener::wound(a);level thread shared\\listener::end(a);"
       "level thread shared\\listener::brush(s);wait 0.05;shared\\helper::fire();shared\\record::emit(4);}",
       "wound(a){a waittill(\"damage\",n,w);if(isdefined(w))shared\\record::emit(n);}"
       "end(a){a waittill(\"death\",w);if(isdefined(w))shared\\record::emit(5);}"
       "brush(s){s waittill(\"damage\",n,w);if(isdefined(w))shared\\record::emit(n+1);}",
       "fire(){magicbullet(\"bar\",(2,3,4),(5,7,4));}");
    setup_actor(&t);session.magicbullet=(GscShotHost){&session,fire_world};
    setup_world(&session);
    bucket(&t,50);assert(!t.count);
    session.busy=1;bucket(&t,100);session.busy=0;
    expect_world();
    expect(&t,0,4);expect(&t,1,5);expect(&t,2,125);expect(&t,3,126);finish(&t,4);
    printf("PASS mode=%d linked magicbullet, trigger damage, Actor, death, penetration, impact, source event\n",stack);
 }
 for(int stack=0;stack<2;stack++)for(int rocket=0;rocket<2;rocket++){
    Trial t;shots=2;
    start(&t,stack,0,rocket?
       "main(){wait .05;shared\\helper::fire();shared\\record::emit(4);}":
       "main(){a=getent(\"actor\",\"targetname\");s=getent(\"source\",\"targetname\");"
       "v=getent(\"truck\",\"targetname\");"
       "level thread shared\\listener::wound(a,v);level thread shared\\listener::end(a,v);"
       "level thread shared\\listener::brush(s,v);wait .05;shared\\helper::fire();shared\\record::emit(4);}",
       "wound(a,v){a waittill(\"damage\",n,w);if(w==v)shared\\record::emit(n);}"
       "end(a,v){a waittill(\"death\",w);if(w==v)shared\\record::emit(5);}"
       "brush(s,v){s waittill(\"damage\",n,w);if(w==v)shared\\record::emit(n+1);}",
       "fire(){v=getent(\"truck\",\"targetname\");v fireTurret();}");
    setup_actor(&t);session.magicbullet=(GscShotHost){&session,fire_world};
    setup_vehicle(&session,gsc_runtime_program_identity(t.vm),rocket);
    bucket(&t,50);assert(!t.count);
    session.busy=1;bucket(&t,100);session.busy=0;
    expect_vehicle(rocket);expect(&t,0,4);
    if(rocket)finish(&t,1);
    else{expect(&t,1,5);expect(&t,2,125);expect(&t,3,126);finish(&t,4);}
    printf("PASS mode=%d linked fireTurret, 649 owner, physical %s, single fire event\n",stack,rocket?"launch":"bullet");
 }
 return 0;
}
"""

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <string.h>
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "g_local.h"
#include "cod1_point_capsule.h"
#include "bg_cod1_script_entity.h"
#include "gsc_fixture.h"
#include "gsc_session.h"
#include "bg_cod1_weapondef.h"
#include "bg_cod1_inventory.h"
#include "bg_cod1_bullet_priority14.h"
#include "bg_cod1_impact.h"
#include "bg_cod1_turret_bullet.h"
#include "bg_cod1_actor_bullet14.h"
#include "g_cod1_damage_source.h"
#include "g_cod1_world_shot.h"
#include "bg_cod1_vehicle_flash.h"
#include "gsc_host/g_cod1_script_damage_plan.h"
#include "gsc_host/g_cod1_vehicle_bullet.h"

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static uint64_t cod1EntityEpoch=44,cod1ActorWeaponFieldsEpoch=44,cod1TurretShotBusyEpoch;
static int cod1ActorWeaponFieldsBusy;
@TABLE@
static cod1ActorWeaponFieldHost_t cod1ActorWeaponFields;
static struct {uint32_t crt;}cod1TurretShotRandom;
static GscSession *gscTestSession;
static int gscTestBusy=1;
static uint64_t gscTestId=17;
#define g_gametype testGametype
static vmCvar_t testGametype={.integer=GT_SINGLE_PLAYER};
static GscEntityRef actor={44,541,7},brush={44,71,3},vehicle={44,143,1},player={44,0,5};
static int firing,created,freed;
static GscEntityRef shell={44,712,5};
static int fault,scenario,passes,triggered,targets,events,links,shotNotes,cancelled;
static int progress[96],used;
static void record(int step){assert(used<96);progress[used++]=step;}
enum { TRACE=1,BRUSH,ACTOR,IMPACT,SHOT,PLAYER,VEHICLE };
static int GscMapTriggerSelected(void){return cod1EntityEpoch==44;}
static int G_Cod1DamageTableCurrent(uint64_t e){return e==44;}
static int G_Cod1MapEntities(void){return 1;}
static int GscTestModuleReadCurrent(void){return fault!=13;}
static int DamageSourceWorldCurrent(uint64_t e){return e==44&&fault!=12;}
int G_Cod1DamageSourceCapture(const struct gentity_s*e,cod1DamageSource_t*out){
 if(e==g_entities+649&&firing==2){
  *out=(cod1DamageSource_t){COD1_DAMAGE_SOURCE_ENTITY,0,{44,649,7}};return 1;
 }
 if(e!=g_entities+ENTITYNUM_WORLD)return 0;
 *out=(cod1DamageSource_t){COD1_DAMAGE_SOURCE_WORLD,44};return 1;
}
int G_Cod1DamageSourceCurrent(const cod1DamageSource_t*s){
 if(s->kind==COD1_DAMAGE_SOURCE_ENTITY)return firing==2&&s->entity.slot==649&&s->entity.generation==7;
 return s->kind==COD1_DAMAGE_SOURCE_WORLD&&DamageSourceWorldCurrent(s->worldEpoch);
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*ref){
 return ref->epoch==44&&ref->generation&&ref->slot<ENTITYNUM_WORLD&&
    (ref->slot!=712||(ref->generation==shell.generation&&created&&!freed))&&
    !(ref->slot==541&&triggered&&fault==5)&&!(ref->slot==801&&events&&fault==8);
}
static int G_Cod1EntityCapture(const gentity_t*t,GscEntityRef*r){
 *r=t==g_entities?player:t==g_entities+143?vehicle:t==g_entities+712?shell:actor;
 if(scenario==5||t==g_entities+141)r->slot=(unsigned)(t-g_entities);
 return (g_entities+r->slot)==t;
}
@EQUAL@
#include "gsc_host/g_cod1_bullet_brush.h"
@LOCATION@
static int weaponCurrent(uint64_t n){return n==CW_RegistryRevision()&&fault!=1;}
static void weapon(const char*name,const char*type,int damage,int rifle){
 char text[512];
 int n=snprintf(text,sizeof(text),"WEAPONFILE\\weaponType\\%s\\damage\\%d\\rifleBullet\\%d\\fireSound\\%s\\worldFlashEffect\\fx/test.efx\\fireTime\\0.2",type,damage,rifle,name);
 if(!strcmp(name,"cannon")){
  int added=snprintf(text+n,sizeof(text)-n,"\\projExplosionType\\rocket\\projImpactExplode\\1"
     "\\projectileSpeed\\10000\\projectileTrail\\none\\explosionRadius\\200"
     "\\explosionInnerDamage\\800\\explosionOuterDamage\\400");
  assert(added>0&&n+added<sizeof(text));n+=added;
 }
 int i=cwCount++;
 assert(n>0&&CW_Parse(cwDefs+i,name,text,n)>=0);
 cwFamilyRoot[i]=i;
 cod1ActorRegisteredWeaponRow_t *row=cod1ActorWeaponFields.table.rows+i+1;
 row->definitionPresent=row->namePresent=1;strcpy(row->name,name);row->resourceReceipt=cwDefs[i].hash;
 cod1ActorWeaponFields.table.rowCount=cwCount+1;
}
#include "bg_cod1_soundalias.h"
static struct {char mapname[MAX_QPATH];qboolean cod1MapEntities;}cgs={"maps/a.bsp",qtrue};
static int plays,opens,aliasHandle,mutate;
static const char table[]=
 "name,file,loadspec\n"
 "bar,guns/one.wav\n"
 "mp40,guns/two.wav\n"
 "cannon,guns/large.wav\n"
 "range_only,guns/three.wav,a\n"
 "range_only,guns/four.wav,b\n";
static int testsOpen(const char*name,fileHandle_t*h,int mode){
 assert(mode==FS_READ&&!strcmp(name,"soundaliases/iw_sound.csv"));*h=77;++opens;return sizeof(table)-1;
}
static void testsRead(void*p,int n,fileHandle_t h){
 assert(h==77&&n==sizeof(table)-1);memcpy(p,table,n);
}
static int testsRegister(const char*name){
 if(mutate)CW_RegistryChanged();
 if(!strcmp(name,"sound/guns/one.wav"))return 81;
 if(!strcmp(name,"sound/guns/two.wav"))return 82;
 if(!strcmp(name,"sound/guns/large.wav"))return 85;
 if(!strcmp(name,"sound/guns/three.wav"))return 83;
 assert(!strcmp(name,"sound/guns/four.wav"));return 84;
}
static void testsPlay(const float*o,int ent,int chan,int handle,float gain,float pitch,float lo,float hi){
 assert(o&&o[0]==2&&o[1]==3&&o[2]==4&&ent>=801&&ent<=803&&chan==CHAN_WEAPON);
 assert(gain==.8f&&pitch==1&&lo==120&&hi==0);
 ++plays;aliasHandle=handle;
}
#define trap_FS_FOpenFile testsOpen
#define trap_FS_Read testsRead
#define trap_FS_FCloseFile(h) assert((h)==77)
#define trap_S_RegisterSound testsRegister
#define trap_Cod1StartAliasSound testsPlay
#define CG_Cod1AliasUnit() .5f
@SOUND@
static int flashes,registered,change;
static C1VFire14Muzzle expected[2];
static int CG_Cod1EfxScriptRegister(const char*path,int(*ok)(void*),void*u){
 assert(ok(u)&&!strcmp(path,"fx/test.efx"));registered++;
 return 11;
}
static int CG_Cod1EfxScriptPlayBasis(int id,const float*origin,const float a[3][3],int(*ok)(void*),void*u){
 assert(ok(u)&&id==11&&flashes<2&&!memcmp(expected[flashes].origin,origin,12));
 assert(!memcmp(expected[flashes].axis,a,36));flashes++;
 if(change)CW_RegistryChanged();
 return ok(u);
}
@FLASH@
@CLIENT@
static void snapshotCheck(entityState_t e){
 int n=plays;
 /* clientNum is an unsigned byte on the wire. */
 e.clientNum&=255;
 assert(CG_Cod1WorldFire(&e)&&plays==n+1);
 assert(aliasHandle==(e.eventParm==1?81:e.eventParm==2?82:83));
 int i=opens;
 assert(CG_Cod1WorldFire(&e)&&opens==i&&plays==n+2);
 e.eventParm=3;assert(CG_Cod1WorldFire(&e)&&plays==n+2);
 e.eventParm=0;assert(CG_Cod1WorldFire(&e)&&plays==n+2);
 e.eventParm=255;assert(CG_Cod1WorldFire(&e)&&plays==n+2);
 e.eventParm=1;e.otherEntityNum=0;assert(!CG_Cod1WorldFire(&e));
 e.otherEntityNum=ENTITYNUM_WORLD;e.eType=ET_PLAYER;assert(!CG_Cod1WorldFire(&e)&&plays==n+2);
 e.eType=ET_EVENTS+EV_FIRE_WEAPON;cgs.cod1MapEntities=qfalse;
 assert(!CG_Cod1WorldFire(&e));cgs.cod1MapEntities=qtrue;
}
static void reloadCheck(void){
 entityState_t e={0};
 int n=plays;
 e.pos.trBase[0]=2;e.pos.trBase[1]=3;e.pos.trBase[2]=4;
 e.otherEntityNum=ENTITYNUM_WORLD;e.number=801;e.eType=ET_EVENTS+EV_FIRE_WEAPON;e.eventParm=5;
 strcpy(cgs.mapname,"maps/b.bsp");
 assert(CG_Cod1WorldFire(&e)&&plays==n+1&&aliasHandle==84);
 int i=opens;CW_RegistryChanged();mutate=1;
 assert(CG_Cod1WorldFire(&e)&&plays==n+1&&opens==i+1);
 mutate=0;
 assert(CG_Cod1WorldFire(&e)&&plays==n+2&&opens==i+2);
 strcpy(cgs.mapname,"maps/a.bsp");
 assert(CG_Cod1WorldFire(&e)&&aliasHandle==83&&plays==n+3);
 cod1ActorWeaponFields.receipt=CW_RegistryRevision();
 puts("PASS WORLD fire aliases, 8-bit client, no slot, map and table changes");
}
static gentity_t *TurretShotAllocate(const float p[3],GscEntityRef*r){
 if(fault==6)return NULL;
 *r=(GscEntityRef){44,801+events,1};++events;
 gentity_t*t=g_entities+r->slot;
 memset(t,0,sizeof(*t));memcpy(t->r.currentOrigin,p,12);
 t->s.number=r->slot;memcpy(t->s.pos.trBase,p,12);
 t->r.svFlags=SVF_NOCLIENT;
 if(fault==7)cod1TurretShotRandom.crt++;
 if(fault==32)g_entities[141].r.linkcount++;
 return t;
}
static void TurretShotDrop(const GscEntityRef*r){if(r->epoch&&G_Cod1EntitySameAllocation(r))++cancelled;}
static void wall(entityState_t *s,const trace_t*t,const vec3_t p,const vec3_t from,
                  const vec3_t to,int wp,int rifle){
 assert(t->fraction<1&&t->endpos[0]==p[0]&&to[0]!=from[0]);
 s->weapon=wp;s->time2=rifle;
}
#define CI_WriteEvent wall
qboolean G_EntitiesFree(void){return qfalse;}
gentity_t*G_Spawn(void){
 assert(!created);
 gentity_t*e=g_entities+712;memset(e,0,sizeof(*e));e->s.number=712;e->inuse=qtrue;
 ++shell.generation;++created;
 if(fault==17)++level.framenum;
 return e;
}
void G_FreeEntity(gentity_t*e){
 assert(created&&!freed&&e==g_entities+712&&e->inuse);
 e->inuse=qfalse;++freed;
}
void trap_LinkEntity(gentity_t*t){
 if(t==g_entities+712){
  assert(created&&!freed&&t->r.ownerNum==(firing==2?649:149)&&t->parent==g_entities+t->r.ownerNum);
  assert(t->s.eType==ET_MISSILE&&t->s.weapon==WP_NONE&&t->s.otherEntityNum==t->r.ownerNum);
  assert(t->damage==1000&&t->splashDamage==800&&t->cod1ExplosionOuterDamage==400&&t->splashRadius==200);
  assert(t->s.pos.trType==TR_LINEAR&&t->s.pos.trTime==950&&t->nextthink==31000);
  assert(fabsf(t->s.pos.trDelta[0]-6000)<.01f&&fabsf(t->s.pos.trDelta[1]-8000)<.01f);
  t->r.linked=qtrue;++links;
  if(fault==18)shell.generation++;
  if(fault==19)t->nextthink++;
  if(fault==20)t->s.time2=0;
  if(fault==21)t->r.currentOrigin[1]++;
  if(fault==22)t->r.linked=qfalse;
  if(fault==23)level.time++;
  return;
 }
 assert(t->s.otherEntityNum==(firing==2?649:firing?149:ENTITYNUM_WORLD)&&!(t->r.svFlags&SVF_NOCLIENT));
 ++links;
 if(t->s.eType==ET_EVENTS+EV_BULLET_HIT_WALL){
  if(scenario==8)assert((t->s.time2&CI_NOMARKS)&&t->s.otherEntityNum2==141);
  record(IMPACT);
 }
 else{
  if(firing){
   assert(t->s.eType==ET_EVENTS+EV_FIRE_WEAPON&&t->s.weapon==WP_NONE);
   if(fault==25)t->s.angles[2]=NAN;
   if(fault==26)t->s.time2=0;
   if(fault==27)t->s.otherEntityNum++;
   return;
  }
  assert(t->s.eType==ET_EVENTS+EV_FIRE_WEAPON&&t->s.clientNum==ENTITYNUM_WORLD);
  assert(t->r.currentOrigin[0]==2&&t->r.currentOrigin[1]==3&&t->r.currentOrigin[2]==4);
  assert(t->s.eventParm==1||t->s.eventParm==2||t->s.eventParm==5);
  if(t->s.eventParm==5)assert(t->s.weapon==WP_NONE);
  snapshotCheck(t->s);record(SHOT);
 }
 if(fault==9)level.time++;
}
int trap_Cod1LocationTrace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*out){
 assert(q->version==COD1_LOCATION_TRACE_VERSION&&q->bytes==sizeof(*q));
 assert(q->mask==0x0280e031&&q->suppressedEntity==ENTITYNUM_NONE);
 if(!passes)assert(q->owner==(firing==2?649:firing?149:ENTITYNUM_NONE)&&q->start[0]==2);
 else assert(q->owner==(scenario==11?141:scenario==5?540+passes:scenario==3||scenario==4?0:541));
 if(scenario==6)assert(q->end[0]==2&&q->end[1]==3&&q->end[2]==4);
 else assert(fabsf(q->end[0]-4917.2f)<0.001f&&fabsf(q->end[1]-6556.6f)<0.001f&&q->end[2]==4);
 if(passes)assert(q->start[0]==2+passes*3);
 if(scenario==0)assert(q->priorities[1]==9);
 if(scenario==7)assert(q->priorities[1]==3);
 record(TRACE);++passes;
 out->version=COD1_LOCATION_TRACE_VERSION;out->bytes=sizeof(*out);
 trace_t*t=&out->trace;
 t->fraction=.1f;t->entityNum=ENTITYNUM_WORLD;
 t->endpos[0]=2+passes*3;t->endpos[1]=3+passes*4;t->endpos[2]=4;
 if(scenario==1||scenario==6){t->fraction=1;t->entityNum=ENTITYNUM_NONE;memcpy(t->endpos,q->end,12);}
 else if(scenario==10){
  t->fraction=1;t->startsolid=qtrue;t->contents=CONTENTS_SOLID;t->plane.type=3;
  for(unsigned k=0;k<3;++k){
   volatile float delta=q->end[k]-q->start[k];
   t->endpos[k]=q->start[k]+delta;
  }
  if(fault>=60){t->entityNum=ENTITYNUM_NONE;t->contents=0;}
  switch(fault){
   case 60:break;
   case 61:t->plane.normal[0]=1;break;
   case 62:t->endpos[2]+=1;break;
   case 63:t->contents=CONTENTS_SOLID;break;
   case 64:out->part.actor.slot=2;break;
   case 65:t->fraction=.5f;break;
   case 66:t->allsolid=qtrue;break;
   case 40:t->allsolid=qtrue;break;
   case 41:t->plane.normal[1]=1;break;
   case 42:t->plane.type=0;break;
   case 43:t->plane.signbits=1;break;
   case 44:t->surfaceFlags=1;break;
   case 45:t->plane.dist=1;break;
   case 46:t->entityNum=0;break;
   case 47:t->entityNum=ENTITYNUM_NONE;break;
   case 48:t->contents=CONTENTS_BODY;break;
   case 49:t->contents=0;break;
   case 50:out->part.actor.slot=2;break;
   case 51:t->endpos[2]+=0.01f;break;
   case 52:t->fraction=0;break;
   case 53:t->endpos[0]=NAN;break;
   case 54:t->fraction=.9f;break;
   case 55:t->entityNum=143;break;
   case 56:t->contents|=COD1_SPATIAL_ACTOR_CONTENTS;break;
   case 57:t->startsolid=(qboolean)2;break;
  }
 }
 else if(scenario==9){
  t->fraction=.5f;t->startsolid=qtrue;t->contents=CONTENTS_SOLID;
  t->plane.normal[0]=-1;
  for(unsigned k=0;k<3;++k)t->endpos[k]=q->start[k]+(q->end[k]-q->start[k])*t->fraction;
 }
 else if(scenario==2)t->entityNum=143;
 else if(scenario==8){t->entityNum=141;t->contents=CONTENTS_SOLID;}
 else if(scenario==11&&passes==1){t->entityNum=141;t->contents=0x08000010;t->plane.normal[0]=-1;}
 else if((scenario==3||scenario==4)&&passes==1)t->entityNum=0;
 else if(scenario==5||passes==1){
  t->entityNum=scenario==5?540+passes:541;
  out->part.kind=COD1_LOCATION_BOX;out->part.actor.slot=t->entityNum;
 }
 if(fault==3)out->version++;
 if(fault==4)((cod1LocationTraceRequest_t*)q)->owner=55;
 if(fault==10)t->fraction=1.5f;
 if(fault==11)t->allsolid=qtrue;
 return fault==2?COD1_SPATIAL_INVALID:COD1_SPATIAL_OK;
}
int G_Cod1WorldShotTriggers(const cod1WorldShot_t*w,const float*start,const float*end,int amount,int rifle){
 assert(passes==triggered+1&&start[0]==2+triggered*3);
 if(scenario==0)assert(amount==(passes==1?125:62)&&rifle);
 if(scenario==5)assert(amount==(16384>>(passes-1)));
 if(scenario==7)assert(amount==85&&!rifle);
 if(scenario==11)assert(amount==(rifle?125:85));
 ++triggered;record(BRUSH);
 if(fault==30)g_entities[141].r.currentAngles[0]++;
 if(fault==31)g_entities[141].r.contents=0;
 if(fault==14)return 0;
 if(scenario==0&&passes==1){
  uint32_t draw;
  if(!C1WSPost(w,SH_DAMAGE,&brush,amount)||!w->draw(w->user,&draw))return 0;
  assert(draw<=32767);
 }
 return 1;
}
static int ActorDirectHit(const GscEntityRef*playerRef,const cod1WorldShot_t*s,const cod1LocationTraceResult_t*hit,
                          const float *dir,int damage){
 assert(!playerRef&&hit->part.actor.slot==hit->trace.entityNum&&dir[0]>.59f&&dir[1]>.79f);
 assert(used>0&&progress[used-1]==BRUSH);
 ++targets;record(ACTOR);
 if(fault==15)return 0;
 return C1WSPost(s,SH_DAMAGE,&actor,damage)&&C1WSPost(s,SH_DEATH,&actor,0);
}
typedef struct {struct {float origin[3];}before;int amount;} C1ActorBulletContact;
static int ActorPlayerContactCapture(uint64_t e,C1ActorBulletContact*v,int slot){
 assert(!slot&&e==44);
 if(scenario==4)v->before.origin[0]=100;
 return 1;
}
static int ActorBulletContactCurrent(const C1ActorBulletContact*v){return 1;}
static int ActorPlayerContactDamage(C1ActorBulletContact*v,const float dir[3],int amount){
 v->amount=amount;return 1;
}
static int ActorWorldPlayerCommit(const cod1WorldShot_t*w,C1ActorBulletContact*v){
 ++targets;record(PLAYER);return C1WSPost(w,SH_DAMAGE,&player,v->amount);
}
int G_Cod1VehicleBulletRead(const GscEntityRef*r,int amount,cod1VehicleBullet_t*v){
 assert(r->slot==143);
 memset(v,0,sizeof(*v));v->owner=*r;v->before=g_entities[143].health;
 v->after=v->before-amount;v->damage=amount;v->serial=8;v->topology=7;
 if(v->before==100){record(VEHICLE);++targets;}
 return 1;
}
int G_Cod1VehicleAfterDeath(const GscEntityRef*r){
 assert(r->slot==143&&g_entities[143].health<=0);return 1;
}
int G_Cod1VehicleBulletCurrent(const cod1VehicleBullet_t*v){
 return v->before==g_entities[143].health&&v->serial==8&&v->topology==7;
}
enum { COD1_GRENADE_TRACE_MASK=0x0280e091 };
@COMPARE@
@INT@
static int NativeGrenadeVector(const vec3_t v){return isfinite(v[0])&&isfinite(v[1])&&isfinite(v[2]);}
#include "bg_cod1_vehicle14.h"
#include "bg_cod1_vehicle_frame14.h"
#include "g_cod1_vehicle_projectile.inc"
#include "gsc_host/g_cod1_world_shot.inc"
typedef struct {
 GscEntityRef owner,driver;
 uint64_t serial,program;
 int weaponItem,deleteAttempted;
 unsigned weaponHash;
 C1V14Record record;
} GscVehicleRow;
static struct {unsigned count;C1V14Definition definitions[1];}gscVehicleBank;
static GscVehicleRow row;
static const char *gscVehicleTagName[C1VT14_COUNT]={"","","","","","barrel","flash","a1","c","c2"};
static uint64_t gscVehicleBankEpoch=44;
static int gscVehicleBusy,gscVehicleCancelled,tagCount;
static uint64_t G_Cod1EntityMapEpoch(void){return 44;}
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return !memcmp(a,b,sizeof(*b));}
static GscVehicleRow *GscVehicleFind(const GscEntityRef*a){return GscVehicleRef(a,&row.owner)?&row:NULL;}
static int GscVehicleWeaponReady(const GscVehicleRow*r){return r->weaponItem==1||r->weaponItem==6;}
static int GscVehiclePrepared(const GscVehicleRow*r){return r==&row&&r->serial==1;}
static int GscVehicleHealth(const GscVehicleRow*r){return 100;}
static int GscVehiclePreparedAtHealth(const GscVehicleRow*r,int h){return GscVehiclePrepared(r)&&h==100;}
static int GscVehicleCommitted(GscVehicleRow*r,const GscEntityRef*e,uint64_t serial){
 return r==GscVehicleFind(e)&&r->serial==serial;
}
static void GscTestError(char*error,size_t n,const char*reason){if(n)snprintf(error,n,"%s",reason);}
static int GscVehicleDObjTag(const GscVehicleRow*r,const char*name,int index,cod1ScriptTagResult_t*out){
 const float m[4][3]={{.6f,.8f,0},{-.8f,.6f,0},{0,0,1},{2,3,4}};
 assert(index==C1VT14_BARREL+tagCount&&name==gscVehicleTagName[index]);
 memcpy(out->matrix,m,sizeof(m));out->frame=17;tagCount++;
 return 1;
}
static int GscVehicleSeatProof(const GscVehicleRow*r,uint64_t*a,uint64_t*b){
 return !r->driver.epoch&&!a&&!b;
}
#include "gsc_host/g_cod1_vehicle_fire.inc"
@DISPATCH@
static uint32_t seedAfter(int draws){
 uint32_t s=13;
 while(draws--)s=s*214013u+2531011u;
 return s;
}
static void reset(int mode,int bad){
 created=freed=firing=0;scenario=mode;fault=bad;
 if(mode==8||mode==11){
  gentity_t*t=g_entities+141;memset(t,0,sizeof(*t));
  t->inuse=qtrue;t->s.number=141;t->classname="script_brushmodel";
  t->s.eType=ET_MOVER;t->s.modelindex=14;t->s.solid=SOLID_BMODEL;
  t->r.linked=t->r.bmodel=qtrue;t->r.contents=CONTENTS_SOLID;
 }
 passes=triggered=targets=events=links=shotNotes=cancelled=used=0;
 level.time=1000;level.framenum=20;level.num_entities=900;g_entities[143].health=100;
 cod1TurretShotRandom.crt=13;
}
static int note(uintptr_t token,const GscShotRequest*q,int action,GscEntityRef ref,
                int32_t take,GscDamageFence current,void*user){
 assert(token==8&&q->epoch==44&&current&&user);
 if(!current(user))return 0;
 if(firing&&action!=SH_CHECK){
  assert(q->vehicle.slot==149&&q->program==99&&q->vehicle.epoch==44&&q->vehicle.generation==7);
  assert(action==SH_DAMAGE||action==SH_DEATH);
 }
 if(action==SH_DISCHARGE)assert(progress[used-1]==SHOT);
 if(action!=SH_CHECK)++shotNotes;
 return 1;
}
static int run(const char*name,int vectors,int zero,char*err){
 GscShotRequest q={0};
 q.epoch=44;q.session=17;q.runtime=8;q.now_ms=1000;q.valid_vectors=vectors;
 strcpy(q.weapon,name);
 q.start[0]=2;q.start[1]=3;q.start[2]=4;
 q.destination[0]=zero?2:5;q.destination[1]=zero?3:7;q.destination[2]=4;
 *err=0;
 return GscTestShotDispatch(gscTestSession,&q,note,8,err,192);
}
static int shotLive(void*user){
 return user==&firing&&level.time==1000&&firing&&!(fault==16&&passes);
}
static void vehicleEvents(void){
 GscShotRequest q={0};
 cod1WorldShot_t w={&q,note,8,shotLive,&firing,NULL};
 q.session=17;q.runtime=8;q.now_ms=1000;q.epoch=44;
 q.program=99;q.vehicle=(GscEntityRef){44,149,7};
 C1VFire14Muzzle pair[2]={{{{.6f,.8f,0},{-.8f,.6f,0},{0,0,1}},{2,3,4}},
                         {{{0,0,1},{1,0,0},{0,1,0}},{-2,9,47}}};
 memcpy(expected,pair,sizeof(pair));
 for(int k=0;k<3;k++){
  C1VFire14Muzzle reply[2]={0};
  int n=plays,j=registered,item=k?1:6,event=k?0xa8+k:0x9f,count=k?2:1;
  reset(1,0);firing=1;flashes=0;
  assert(G_Cod1VehicleFireEvent(&w,item,event,pair,count));
  assert(events==1&&links==1&&!cancelled&&!shotNotes&&cod1TurretShotRandom.crt==13);
  entityState_t e=g_entities[801].s;
  e.clientNum=255;
  assert(C1VO14_ReadFlash(&e,reply)==count&&!memcmp(reply,pair,count*sizeof(*reply)));
  assert(CG_Cod1WorldFire(&e)&&flashes==count&&registered==j+1&&plays==n+1&&aliasHandle==(k?81:85));
  for(int bad=0;bad<9;bad++){
   entityState_t invalid=e;
   if(bad==0)invalid.weapon=1;
   if(bad==1)invalid.eventParm++;
   if(bad==2)invalid.otherEntityNum=ENTITYNUM_WORLD;
   if(bad==3)invalid.time2=C1VO14_Word(item,0);
   if(bad==4)invalid.time2|=0x40;
   if(bad==5)invalid.number=invalid.otherEntityNum;
   if(bad==6)invalid.origin[1]=INFINITY;
   if(bad==7)invalid.angles[2]=-1;
   if(bad==8)invalid.pos.trType=TR_LINEAR;
   assert(!C1VO14_ReadFlash(&invalid,reply)&&CG_Cod1WorldFire(&invalid)&&plays==n+1&&flashes==count);
  }
  if(k==2){
   flashes=0;change=1;
   assert(CG_Cod1WorldFire(&e)&&flashes==1&&plays==n+1);
   change=0;cod1ActorWeaponFields.receipt=CW_RegistryRevision();
  }
 }
 for(int i=0;i<8;i++){
  const int faults[]={1,6,7,8,25,26,27,0};
  reset(1,faults[i]);firing=1;
  if(i==7)pair[1].axis[0][0]=NAN;
  assert(!G_Cod1VehicleFireEvent(&w,1,0xaa,pair,2));
  assert(!shotNotes&&cancelled==(i==2||i==4||i==5||i==6));
 }
 puts("PASS single and alternate paired flashes, one sound, 27 invalid snapshots, changed registry and 8 refusals");
}
static void vehicleRays(void){
 GscShotRequest q={0};
 cod1WorldShot_t w={&q,note,8,shotLive,&firing,NULL};
 const float axis[3][3]={{.6f,.8f,0},{-.8f,.6f,0},{0,0,1}},start[3]={2,3,4};
 q.session=17;q.runtime=8;q.now_ms=1000;q.epoch=44;
 q.program=99;q.vehicle=(GscEntityRef){44,149,7};
 for(int m=0;m<=8;m++){
  if(m==6)continue;
  reset(m,12);firing=1; /* WORLD is explicitly unavailable. */
  assert(G_Cod1VehicleBarrel(&w,m==7?2:m==5?5:1,axis,start));
  assert(passes==triggered&&events==links&&cod1TurretShotRandom.crt==seedAfter(m==0?3:2));
  switch(m){
   case 0:assert(passes==2&&targets==1&&shotNotes==3&&events==1);break;
   case 1:assert(passes==1&&!targets&&!shotNotes&&!events);break;
   case 2:assert(g_entities[143].health==-25&&targets==1&&shotNotes==2&&events==1);break;
   case 3:case 4:assert(passes==2&&targets==(m==3)&&shotNotes==targets&&events==1);break;
   case 5:assert(passes==13&&targets==13&&shotNotes==26&&!events);break;
   case 7:assert(passes==1&&targets==1&&shotNotes==2&&!events);break;
   case 8:assert(passes==1&&!targets&&!shotNotes&&events==1);break;
  }
 }
 reset(0,0);firing=1;
 assert(!G_Cod1WorldShotFire(&w,NULL,0));
 for(int i=0;i<9;i++){
  GscShotRequest save=q;
  switch(i){
   case 0:q.vehicle.epoch++;break;
   case 1:q.vehicle.slot=0;break;
   case 2:q.vehicle.generation=0;break;
   case 3:q.program=0;break;
   case 4:q.valid_vectors=1;break;
   case 5:q.weapon[0]='x';break;
  }
  assert(!G_Cod1VehicleBarrel(&w,i==6?3:i==7?0:i==8?4:1,axis,start));
  assert(!used&&!shotNotes&&cod1TurretShotRandom.crt==13);q=save;
 }
 reset(0,16);firing=1;
 assert(!G_Cod1VehicleBarrel(&w,1,axis,start)&&passes==1&&!triggered&&!events&&!targets);
 for(int i=0;i<9;i++){
  int bad=i?i+16:0;
  reset(0,bad);firing=1;
  if(bad==24)level.num_entities=ENTITYNUM_MAX_NORMAL;
  assert(G_Cod1VehicleBarrel(&w,6,axis,start)==!bad);
  assert(!passes&&!shotNotes&&cod1TurretShotRandom.crt==seedAfter(2)&&!cod1VehicleLaunching);
  assert(created==(bad!=24)&&links==(bad!=17&&bad!=24)&&freed==(bad&&bad!=18&&bad!=24));
  assert(VehicleRoundBody(cod1VehicleRounds+712)==!bad);
  if(!bad){
   C1VehicleProjectile *p=cod1VehicleRounds+712;
   assert(p->owner.slot==149&&p->item==6&&p->hash==cwDefs[5].hash&&p->revision==CW_RegistryRevision());
   assert(C1VO14_Item(g_entities[712].s.time2,0)==6&&!C1VO14_Item(g_entities[712].s.time2,0x9f));
  }
 }
 puts("PASS launcher, 50 ms prestep, lifetime, two CRT draws, splash fields and 8 launch refusals");
 puts("PASS 8 vehicle rays, physical owner, per-flash hits, no WORLD or weapon event, 11 refusals");
}
void setup_world(GscSession*s){
 char err[192];
 gscTestSession=s;CW_ResetRegistry();
 weapon("BAR","bullet",125,1);weapon("MP40","bullet",85,0);
 weapon("rock","projectile",45,0);weapon("frag","grenade",175,0);
 weapon("range_only","bullet",16384,1);weapon("cannon","projectile",1000,0);
 cod1ActorWeaponFields.current=weaponCurrent;
 cod1ActorWeaponFields.receipt=CW_RegistryRevision();
 reset(0,0);
 assert(!run("absent",0,0,err)&&strstr(err,"registered weapon"));
 assert(!run("frag",0,0,err)&&strstr(err,"vectors"));
 assert(!run("frag",1,0,err)&&strstr(err,"grenade"));
 assert(run("rock",1,0,err)&&!used&&shotNotes==1&&cod1TurretShotRandom.crt==13);
 for(int n=30;n<=32;n++){
  reset(8,n);
  assert(!run("bar",1,0,err)&&passes==1&&triggered==1&&!links&&!targets);
  assert(cancelled==(n==32)&&events==cancelled);
 }
 puts("PASS WORLD brush rotation, collision removal and relink during dispatch");
 for(int i=0;i<2;i++){
  reset(11,0);
  assert(run(i?"bar":"mp40",1,0,err)&&passes==2&&triggered==2&&!targets&&events==2&&links==2);
  assert(used==6&&progress[0]==TRACE&&progress[1]==BRUSH&&progress[2]==TRACE&&
      progress[3]==BRUSH&&progress[4]==IMPACT&&progress[5]==SHOT);
  reset(11,30+i);
  assert(!run(i?"bar":"mp40",1,0,err)&&passes==1&&triggered==1&&!links&&!targets);
 }
 puts("PASS WORLD glass, two trigger spans with unmodified damage, changed pane refused");
 reset(9,0);
 assert(run("bar",1,0,err)&&passes==1&&triggered==1&&!targets&&shotNotes==1&&events==2&&links==2);
 assert(used==4&&progress[0]==TRACE&&progress[1]==BRUSH&&progress[2]==IMPACT&&progress[3]==SHOT);
 puts("PASS WORLD overlap retains one trigger segment, wall impact and fire event");
 reset(10,0);
 assert(run("bar",1,0,err)&&passes==1&&triggered==1&&!targets&&shotNotes==1);
 assert(events==1&&links==1&&used==3&&progress[0]==TRACE&&progress[1]==BRUSH&&progress[2]==SHOT);
 assert(cod1TurretShotRandom.crt==seedAfter(2));
 for(int n=40;n<=57;n++){
  reset(10,n);
  assert(!run("bar",1,0,err)&&passes==1&&!triggered&&!targets&&!events&&!links&&!shotNotes);
 }
 reset(10,60);
 assert(run("bar",1,0,err)&&passes==1&&triggered==1&&!targets&&shotNotes==1);
 assert(events==1&&links==1&&used==3&&progress[0]==TRACE&&progress[1]==BRUSH&&progress[2]==SHOT);
 for(int n=61;n<=66;n++){
  reset(10,n);
  assert(!run("bar",1,0,err)&&passes==1&&!triggered&&!targets&&!events&&!links&&!shotNotes);
 }
 puts("PASS WORLD brush exit and merged entity overlap miss, 24 malformed results");
 for(int m=1;m<=8;m++){
  reset(m,0);
  assert(run(m==5?"range_only":m==7?"mp40":"bar",1,m==6,err));
  assert(progress[used-1]==SHOT&&events==links&&passes==triggered&&cod1TurretShotRandom.crt==seedAfter(2));
  switch(m){
   case 1:case 6:assert(passes==1&&!targets&&events==1);break;
   case 2:assert(g_entities[143].health==-25&&targets==1&&passes==1&&events==2);break;
   case 3:case 4:assert(passes==2&&targets==(m==3)&&events==2);break;
   case 5:assert(passes==13&&targets==13&&events==1);break;
   case 7:assert(passes==1&&targets==1&&events==1);break;
   case 8:assert(passes==1&&!targets&&events==2&&progress[2]==IMPACT);break;
  }
 }
 for(int n=1;n<=15;n++){
  reset(0,n);
  assert(!run("bar",1,0,err));
  if(n==1||n==12||n==13)assert(!used&&cod1TurretShotRandom.crt==13);
  else if(n==2||n==3||n==4||n==10||n==11||n==14)assert(cod1TurretShotRandom.crt==seedAfter(2));
  else assert(cod1TurretShotRandom.crt==seedAfter(3)+(n==7));
  if(n==7)assert(cancelled==1);
  if(n==8)assert(!cancelled&&!links);
 }
 reloadCheck();vehicleRays();vehicleEvents();
 puts("PASS paired ray requests, two CRT draws on misses, trigger draw, player width, vehicle, 13 segments, 18 refusals");
 reset(0,0);
}
void setup_vehicle(GscSession*s,uint64_t program,int rocket){
 gscTestSession=s;reset(0,12);firing=2;tagCount=0;
 memset(&row,0,sizeof(row));row.serial=1;row.program=program;row.owner=(GscEntityRef){44,649,7};
 row.weaponItem=rocket?6:1;row.weaponHash=cwDefs[row.weaponItem-1].hash;
 for(int k=0;k<C1VT14_COUNT;k++)row.record.tags[k]=k;
 gscVehicleBank.count=1;gscVehicleBank.definitions[0].maxBodyPitch=3;
}
void expect_vehicle(int rocket){
 assert(!gscVehicleShot&&tagCount==2&&row.record.barrelPair==1&&row.record.fireTime==200);
 assert(events==(rocket?1:2)&&links==2&&targets==!rocket&&passes==(rocket?0:2));
 assert(cod1TurretShotRandom.crt==seedAfter(rocket?2:3));
 entityState_t e=g_entities[800+events].s;C1VFire14Muzzle m[2];
 assert(e.otherEntityNum==649&&C1VO14_ReadFlash(&e,m)==1&&m[0].origin[1]==3);
 assert(C1VO14_Item(e.time2,0x9f)==(rocket?6:1));
 if(rocket)assert(created==1&&VehicleRoundBody(cod1VehicleRounds+712));
}
int fire_world(void*user,const GscShotRequest*q,GscShotGate gate,uintptr_t token,char*err,size_t cap){
 return GscTestShotDispatch(user,q,gate,token,err,cap);
}
void expect_world(void){
 const int want[]={TRACE,BRUSH,ACTOR,TRACE,BRUSH,IMPACT,SHOT};
 assert(used==7&&!memcmp(want,progress,sizeof(want))&&passes==2&&targets==1&&events==2&&links==2);
 assert(cod1TurretShotRandom.crt==seedAfter(3)&&g_entities[802].s.eventParm==1);
}
"""


def engine():
    code = CHECK
    client = LANE.parent / "cgame"
    weapon = (client / "cg_weapons.c").read_text(encoding="utf-8")
    assert weapon.index("if(CG_Cod1WorldFire(ent))return;") < weapon.index("shotWeapon=CW_ProjectileFireEventWeapon(")
    view = (client / "cg_cod1_viewmodel.h").read_text(encoding="utf-8")
    a = view.index("#define CW_CGAME_ALIAS_VARIANTS")
    typ = view[a:view.index("static cgCod1AliasSet", a)]
    a = view.index("static int CG_Cod1AliasSetPick(")
    impl = view[a:view.index("typedef struct {qhandle_t model;", a)]
    code = code.replace("@SOUND@", typ+"@LOAD@\n"+impl)
    start = weapon.rindex("typedef struct {", 0, weapon.index("} cgVehicleFireLease_t;"))
    code = code.replace("@FLASH@", weapon[start:weapon.index("static qboolean CG_Cod1WorldFire(", start)])
    header = (LANE / "g_cod1_actor.h").read_text(encoding="utf-8")
    a = header.index("#define COD1_ACTOR_REGISTERED_WEAPONS_MAX")
    b = header.index("} cod1ActorWeaponFieldHost_t;", a)
    code = code.replace("@TABLE@", header[a:b+len("} cod1ActorWeaponFieldHost_t;")])
    for key, path, sig in [
        ("@COMPARE@", GAME / "q_math.c", "int VectorCompare("),
        ("@INT@", GAME / "g_cod1_native_grenade.inc", "static int NativeGrenadeInt("),
        ("@LOAD@", client / "cg_cod1_viewmodel.h", "static int CG_Cod1AliasSetLoad("),
        ("@CLIENT@", client / "cg_weapons.c", "static qboolean CG_Cod1WorldFire("),
        ("@EQUAL@", HOST / "g_cod1_actor_weapon_fields.inc", "static int ActorWeaponTextEqual("),
        ("@LOCATION@", LANE / "gsc_host/g_cod1_actor_shoot.inc", "static int ActorBulletLocation("),
    ]:
        text = path.read_text(encoding="utf-8")
        a = text.index(sig)
        code = code.replace(key, text[a:text.index("\n}", a) + 2])
    text = (HOST / "g_cod1_damage_command.inc").read_text(encoding="utf-8")
    a = text.rindex("typedef struct {", 0, text.index("} C1ShotCommand;"))
    return code.replace("@DISPATCH@", text[a:text.index("static int GscTestSelectScriptDamage(", a)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "driver.c").write_text(linked().split("int main(void){")[0]+DRIVER, encoding="utf-8")
        (path / "world.c").write_text(engine(), encoding="utf-8")
        # start_case uses the same display selector as the script-chain driver.
        (path / "fixture.c").write_text(WORLD, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", HOST, "/I", LANE, "/I", GAME, "/I", GAME.parent / "qcommon",
                        "driver.c", "world.c", "fixture.c",
                        "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "driver.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
