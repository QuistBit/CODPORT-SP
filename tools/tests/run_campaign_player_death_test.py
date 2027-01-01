"""Exercise player death on the current GAME types with isolated world callbacks."""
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
#include "g_cod1_gsc_combat.h"
#include "g_cod1_dropped_item.h"
#include "bg_cod1_actor_bullet14.h"
#include "bg_cod1_stance.h"
#include "gsc_actor_hit14.h"
#include "gsc_host/g_cod1_vehicle_bullet.h"
#include "gsc_host/g_cod1_script_damage_plan.h"

level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static gclient_t client;
static int fence=1,selected=1,deny,events,links,created,owned=1;
static cod1DroppedItemRequest_t request;
static GscEntityRef drop={17,8,2};
typedef struct { int now; GscEntityRef entity; } C1ALCall;
typedef struct { unsigned serial; GscEntityRef entity; int kind; } cod1ActorLease_t;
#define COD1_ACTOR_LEASE_PLAYER 1
static int current=1,same=1,lifetime=1,campaign=1,leaseOK=1;
static vmCvar_t knock;
vmCvar_t g_reloading;
#define g_knockback knock
#define G_Cod1GscTestCombatCurrent(q) (current)
#define G_Cod1EntitySameAllocation(q) (same)
#define G_Cod1PlayerLifetimeOwnsSentient(e,s) (lifetime&&(s)==7)
#define ActorRefEqual(a,b) (!memcmp(a,b,sizeof(*(a))))
int G_Cod1GscNativeCampaignActive(void){return campaign;}
static int TurretShotSentient(const GscEntityRef*q,cod1ActorLease_t*l,int*team){
 l->entity=*q;l->kind=COD1_ACTOR_LEASE_PLAYER;l->serial=7;*team=2;return leaseOK;
}
#include "gsc_host/g_cod1_bullet_brush.h"
@CONTACT@
#define ActorLookFence(c) (fence)
#define ActorBulletContactCurrent(c) (fence)
#define BG_PlayerAmmoIndex(p,w) (3)
#define CW_WeaponRoot(w) ((w)==WP_COLT?12:-1)
#define CW_Get(i) ((i)==12)
#define COM_BitCheck(wp,n) (owned)
#define trap_PointContents(p,pass) (deny)
#define G_Printf(...) ((void)0)
static vmCvar_t debug;
#define g_debugMove debug
void G_AddEvent(gentity_t *p,int ev,int n){
 assert(p==g_entities&&ev==EV_DEATH1&&n==0&&p->client->ps.pm_type==PM_DEAD);
 ++events;
}
void trap_LinkEntity(gentity_t *p){
 assert(p==g_entities&&p->r.contents==CONTENTS_CORPSE&&p->die==NULL);
 ++links;
}
static uint64_t cod1EntityEpoch=17;
static int cod1EntityActive=1,cod1EntityReady=1,retireWorld;
int G_Cod1MapDropsReady(uint64_t epoch,int time){
 if(retireWorld)cod1EntityReady=0;
 return selected&&epoch==17&&time==level.time;
}
int G_Cod1DroppedItemSpawn(const cod1DroppedItemRequest_t*q,GscEntityRef*out,char*e,size_t cap){
 assert(q->cwIndex==12&&q->reserve==0&&q->clip==0);request=*q;*out=drop;++created;return 1;
}
static int projected,projectileNotes,rejectVehicle;
static GscEntityRef vehicle={17,178,4},player={17,0,3};
static int captureLife(const gentity_t*t,GscEntityRef*out){
 *out=player;return t==g_entities;
}
#define G_Cod1EntityCapture captureLife
#include "gsc_host/g_cod1_damage_source.inc"
@DAMAGE@
void G_Cod1GscTestCombatCapture(gentity_t*t,gentity_t*shooter,GscCombatEventTicket*q){
 assert(t==g_entities);
 if(shooter==g_entities||shooter==g_entities+ENTITYNUM_WORLD){
  memset(q,0,sizeof(*q));q->tracked=1;q->owner=player;q->ownerAddress=t;q->attackerAddress=shooter;
  q->sourceTracked=G_Cod1DamageSourceCapture(shooter,&q->source)?1:-1;
  q->attacker.kind=GSC_EVENT_UNDEFINED;
  if(shooter==g_entities){q->attacker.kind=GSC_EVENT_ENTITY;q->attacker.entity=q->source.entity;}
  return;
 }
 assert(shooter==g_entities+178);
 q->tracked=1;q->owner=player;q->ownerAddress=t;q->attacker.kind=GSC_EVENT_ENTITY;
 q->attacker.entity=vehicle;q->attackerAddress=shooter;
}
int G_Cod1GscVehicleImpactEvent(const GscCombatEventTicket*q,int take,int damage){
 assert(ActorRefEqual(&q->attacker.entity,&vehicle)&&ActorRefEqual(&q->owner,&player));
 assert(!projectileNotes?(damage&&take==projected):(!damage&&!take));
 return ++projectileNotes!=rejectVehicle;
}
@PLAYER_HOST@
@COMMIT@
static int scriptCount,scriptState[4],scriptAmount[4],retireAtDamage;
static int inScript(void *ctx){return ctx==&scriptCount&&current;}
static int postScript(uintptr_t token,const GscDamageRequest *q,int action,int32_t take,
                      GscDamageFence valid,void *ctx){
 assert(token==8&&ActorRefEqual(&q->owner,&player));
 if(!valid(ctx))return 0;
 if(action==DD_CHECK)return take==0;
 assert(scriptCount<4);
 scriptState[scriptCount]=action;scriptAmount[scriptCount++]=take;
 if(action==DD_DAMAGE&&retireAtDamage)lifetime=0;
 return 1;
}
static void scriptPlayerTests(void){
 gentity_t*t=g_entities;
 GscDamageRequest q={0};
 int before=events;
 q.now_ms=level.time;q.owner=player;q.amount=45.75f;
 memset(&client,0,sizeof(client));client.ps.pm_type=PM_NORMAL;
 client.ps.stats[STAT_HEALTH]=t->health=100;t->flags=0;
 t->takedamage=qtrue;t->r.maxs[2]=48;t->r.contents=CONTENTS_BODY;
 t->s.eType=ET_PLAYER;t->s.weapon=WP_COLT;t->enemy=NULL;client.ps.ammo[3]=30;
 #define RunScriptDamage() G_Cod1ScriptPlayerDamage(&q,postScript,8,inScript,&scriptCount)
 current=0;assert(!RunScriptDamage());current=1;
 same=0;assert(!RunScriptDamage());same=1;
 lifetime=0;assert(!RunScriptDamage());lifetime=1;
 ++q.now_ms;assert(!RunScriptDamage());--q.now_ms;
 assert(!scriptCount&&t->health==100);
 assert(RunScriptDamage()&&scriptCount==1&&scriptState[0]==DD_DAMAGE&&scriptAmount[0]==45);
 assert(t->health==55&&client.ps.stats[STAT_HEALTH]==55&&!client.ps.pm_time&&events==before);
 t->flags=FL_GODMODE;q.point[0]=-32;
 assert(RunScriptDamage()&&scriptCount==2&&scriptState[1]==DD_IGNORED&&t->health==55);
 t->flags=0;q.amount=60;scriptCount=0;
 assert(RunScriptDamage()&&scriptCount==2&&scriptState[0]==DD_DAMAGE&&scriptAmount[0]==60&&scriptState[1]==DD_DEATH);
 assert(t->health==-5&&client.ps.pm_type==PM_DEAD&&events==before+1&&t->enemy==g_entities+ENTITYNUM_WORLD);
 assert(RunScriptDamage()&&scriptCount==3&&scriptState[2]==DD_IGNORED&&events==before+1);
 client.ps.pm_type=PM_NORMAL;t->r.contents=CONTENTS_BODY;client.ps.stats[STAT_HEALTH]=t->health=80;
 t->flags=0;scriptCount=0;retireAtDamage=1;
 assert(!RunScriptDamage()&&scriptCount==1&&t->health==20&&!lifetime);
 lifetime=1;retireAtDamage=0;
 #undef RunScriptDamage
 puts("PASS player DoDamage, directed and coincident sources, life, world, god, lethal and repeat");
}
#define G_Cod1MapEntities() campaign
#define g_gametype testGametype
static vmCvar_t testGametype={.integer=GT_SINGLE_PLAYER};
@DEAD_PLAYER@
@OWNER_TYPE@
static void project(playerState_t*ps,entityState_t*s){
@PROJECT_TYPE@
}
static int legacy,damageNotes,deathNotes,deathDenied,deathErrors,skipSource;
static int TestDamageEvent(const GscCombatEventTicket*t,int take){
 assert(t->tracked&&take==160&&!damageNotes&&!deathNotes);damageNotes++;
 if(skipSource)((GscCombatEventTicket*)t)->sourceTracked=0;
 return 1;
}
static int TestDeathEvent(const GscCombatEventTicket*t){
 assert(t->tracked&&!deathNotes&&t->ownerAddress==g_entities);
 deathNotes++;return !deathDenied;
}
#define G_Cod1GscTestCombatDamageEvent TestDamageEvent
#define G_Cod1GscTestCombatDeathEvent TestDeathEvent
#define G_Error(...) (++deathErrors)
static float TestYaw(const float d[3]){
 float yaw=(float)(atan2((double)d[1],(double)d[0])*180.0/3.141592653589793);
 return yaw<0?yaw+360.0f:yaw;
}
#define vectoyaw TestYaw
#ifndef COD1_LOCATION_TRACE_VERSION
#define COD1_LOCATION_TRACE_VERSION 1
#endif
@CONTEXT@
#define g_gameskill testDifficulty
static vmCvar_t testDifficulty;
static int TestExplosiveDamage(gentity_t*targ,int mod,int damage){
@SKILL@
 return damage;
}
static void TestDifficulty(void){
 static const int type[]={MOD_ROCKET,MOD_ROCKET_SPLASH,MOD_GRENADE,MOD_GRENADE_SPLASH};
 static const int expected[]={250,750,900,900};
 gentity_t*tank=g_entities+MAX_CLIENTS;
 for(unsigned i=0;i<sizeof(type)/sizeof(type[0]);i++){
  for(int skill=GSKILL_EASY;skill<=GSKILL_MAX;skill++){
   g_gameskill.integer=skill;
   assert(TestExplosiveDamage(g_entities,type[i],1000)==expected[skill]);
   assert(TestExplosiveDamage(tank,type[i],1000)==1000);
   assert(TestExplosiveDamage(tank,type[i],800)==800);
   assert(TestExplosiveDamage(g_entities,MOD_UNKNOWN,1000)==1000);
   campaign=0;
   assert(TestExplosiveDamage(tank,type[i],1000)==expected[skill]);
   tank->r.svFlags=SVF_CASTAI;assert(TestExplosiveDamage(tank,type[i],1000)==1000);
   tank->r.svFlags=0;
   g_gametype.integer=GT_TEAM;
   assert(TestExplosiveDamage(g_entities,type[i],1000)==1000);
   g_gametype.integer=GT_SINGLE_PLAYER;campaign=1;
  }
 }
 puts("PASS player difficulty, original nonplayer direct and splash damage, legacy and multiplayer");
}
static void TestPlayerDie(gentity_t*self,gentity_t*inflictor,gentity_t*attacker,int damage,int meansOfDeath){
@ENTRY@
 ++legacy;
}
static void TestLethalDamage(gentity_t*inflictor,gentity_t*attacker,int dflags){
 gentity_t*targ=g_entities;int mod=MOD_GRENADE,take=160;
@CAPTURE@
 (void)sizeof(cod1HeadShot);
@SOURCE@
 targ->health-=take;
 if(!G_Cod1GscTestCombatDamageEvent(&ticket,take))return;
@DISPATCH@
}
static void ResetSource(void){
 gentity_t*t=g_entities,*world=g_entities+ENTITYNUM_WORLD;
 memset(t,0,sizeof(*t));memset(&client,0,sizeof(client));
 client.pers.connected=CON_CONNECTED;client.ps.pm_type=PM_NORMAL;client.ps.ammo[3]=30;
 client.ps.stats[STAT_HEALTH]=100;client.ps.persistant[PERS_SPAWN_COUNT]=3;
 t->health=100;t->client=&client;t->inuse=t->takedamage=qtrue;
 t->r.linked=qtrue;t->r.maxs[2]=48;t->r.mins[2]=-24;t->r.currentOrigin[2]=11;
 t->r.currentAngles[YAW]=90;t->s.angles[YAW]=43;t->r.contents=CONTENTS_BODY;
 t->s.eType=ET_PLAYER;t->s.weapon=WP_COLT;t->die=TestPlayerDie;
 world->s.number=ENTITYNUM_WORLD;world->classname="worldspawn";world->r.currentOrigin[1]=80;
 legacy=damageNotes=deathNotes=deathDenied=deathErrors=skipSource=retireWorld=0;
 cod1EntityReady=selected=lifetime=fence=same=campaign=1;
 events=links=created=deny=0;
}
static void SourceDeathTests(void){
 gentity_t*t=g_entities,*world=g_entities+ENTITYNUM_WORLD,*projectile=g_entities+41;
 for(int radius=0;radius<2;radius++){
  int flags=radius?DAMAGE_RADIUS:0;
  ResetSource();TestLethalDamage(NULL,NULL,flags);
  printf("WORLD radius=%d legacy=%d damage=%d death=%d events=%d drops=%d\n",radius,legacy,damageNotes,deathNotes,events,created);fflush(stdout);
  assert(!legacy&&!deathErrors&&damageNotes==1&&deathNotes==1&&events==1&&created==1&&links==1);
  assert(t->enemy==world&&t->s.weapon==WP_NONE&&client.ps.stats[STAT_DEAD_YAW]==90);
  assert(client.ps.stats[STAT_HEALTH]==-60&&client.respawnTime==level.time+1700&&G_Cod1DeadPlayer(t));
  assert(t->r.contents==CONTENTS_CORPSE&&t->r.linked&&t->r.maxs[2]==16);
  project(&client.ps,&t->s);assert(GscTestStartupPlayerType(t,3));
  assert(!gscCombatContext);
  ResetSource();projectile->s.pos.trBase[0]=-40;TestLethalDamage(projectile,t,flags);
  assert(!legacy&&!deathErrors&&damageNotes==1&&deathNotes==1&&events==1&&created==1&&links==1);
  assert(t->enemy==t&&client.ps.stats[STAT_DEAD_YAW]==180&&G_Cod1DeadPlayer(t));
  ResetSource();deny=CONTENTS_NODROP;TestLethalDamage(world,world,flags);
  assert(!legacy&&!created&&events==1&&links==1&&G_Cod1DeadPlayer(t));
  ResetSource();client.ps.ammo[3]=0;TestLethalDamage(t,t,flags);
  assert(!legacy&&!created&&events==1&&links==1&&client.ps.stats[STAT_DEAD_YAW]==43);
  ResetSource();deathDenied=1;TestLethalDamage(NULL,NULL,flags);
  assert(deathNotes==1&&!legacy&&!events&&!links&&!created&&!deathErrors);
  ResetSource();retireWorld=1;TestLethalDamage(NULL,NULL,flags);
  assert(deathErrors==1&&!legacy&&!created&&!links&&!events);
  ResetSource();lifetime=0;TestLethalDamage(t,t,flags);
  assert(deathErrors==1&&!legacy&&!created&&!links&&!events);
  ResetSource();skipSource=1;TestLethalDamage(t,t,flags);
  assert(legacy==1&&!deathErrors&&!created&&!links&&!events);
 }
 ResetSource();t->health=client.ps.stats[STAT_HEALTH]=0;
 TestPlayerDie(t,t,t,100000,MOD_SUICIDE);
 assert(!damageNotes&&deathNotes==1&&!legacy&&created==1&&links==1&&events==1);
 assert(client.ps.stats[STAT_DEAD_YAW]==43&&t->enemy==t&&G_Cod1DeadPlayer(t));
 TestPlayerDie(t,t,t,100000,MOD_SUICIDE);
 assert(deathNotes==1&&links==1&&events==1&&created==1);
 ResetSource();campaign=0;TestLethalDamage(NULL,NULL,0);assert(legacy==1&&!created&&!events);
 ResetSource();g_gametype.integer=GT_TEAM;TestLethalDamage(t,t,0);assert(legacy==1&&!created&&!events);
 g_gametype.integer=GT_SINGLE_PLAYER;
 ResetSource();client.ps.persistant[PERS_HWEAPON_USE]=1;TestLethalDamage(t,t,0);assert(legacy==1&&!created&&!events);
 ResetSource();TestPlayerDie(t,t,t,5,MOD_GRENADE);assert(legacy==1&&!created&&!events);
 puts("PASS WORLD, self and direct suicide: one GSC death, map weapon, menu, stale, unsupported and multiplayer routes");
}
static int reports,blocked,steps;
static int stillActive(void*ctx){return ctx==&steps&&++steps!=blocked;}
static int playerPost(uintptr_t token,const GscShotRequest*q,int action,GscEntityRef ref,int32_t take,
                     GscDamageFence check,void*user){
 assert(token==8&&q->epoch==17);
 if(!check(user))return 0;
 if(action==SH_CHECK)return 1;
 assert(!ref.slot&&ref.epoch==17&&ref.generation==3);
 assert(!reports?(action==SH_DAMAGE&&take==125):(action==SH_DEATH&&!take));
 ++reports;return check(user);
}
static int guardChecks;
static int gunShotCurrent(void*ctx){
 assert(ctx==&guardChecks);++guardChecks;return guardChecks<=1;
}
int main(void){
 C1ALCall c={27050,{17,178,4}};
 C1ActorBulletContact v={0};
 GscActorLookReply result={0};
 GscEntityRef received={0};
 gentity_t*t=g_entities;
 int amount;
 float dir[3]={1,0,0};
 level.clients=&client;level.time=c.now;
 TestDifficulty();
 t->r.linked=qtrue;t->r.maxs[2]=48;t->r.mins[2]=-24;t->r.currentOrigin[2]=11;
 t->r.currentAngles[YAW]=90;t->r.contents=CONTENTS_BODY;t->s.weapon=WP_COLT;
 t->client=&client;client.ps.ammo[3]=30;
 client.ps.pm_type=PM_NORMAL;v.client=&client;v.player.serial=7;
 v.player.entity.epoch=17;v.player.entity.generation=3;
 v.damage=125;t->health=client.ps.stats[STAT_HEALTH]=100;
 assert(C1AB14_Player(dir,client.ps.velocity,1000,0,0,0,0,125,100,&v.after));
 assert(v.after.remaining==-25);
 assert(!ActorPlayerDeathOwned(&v,&c.entity,c.now,gunShotCurrent,&guardChecks,NULL,NULL));
 assert(guardChecks==2&&!created&&t->health==100&&!v.dropped.epoch);
 selected=0;assert(!ActorBulletPlayerDeath(&c,&v));selected=1;
 fence=0;assert(!ActorBulletPlayerDeath(&c,&v));fence=1;
 ++c.now;assert(!ActorBulletPlayerDeath(&c,&v));--c.now;
 t->r.linked=qfalse;assert(!ActorBulletPlayerDeath(&c,&v));t->r.linked=qtrue;
 client.ps.persistant[PERS_HWEAPON_USE]=1;assert(!ActorBulletPlayerDeath(&c,&v));client.ps.persistant[PERS_HWEAPON_USE]=0;
 owned=0;assert(ActorBulletPlayerDeath(&c,&v));owned=1;
 deny=CONTENTS_NODROP;assert(ActorBulletPlayerDeath(&c,&v));deny=0;
 v.flags=FL_GODMODE;assert(ActorBulletPlayerDeath(&c,&v));v.flags=0;
 client.ps.ammo[3]=0;assert(ActorBulletPlayerDeath(&c,&v));client.ps.ammo[3]=30;
 client.ps.weaponstate=WEAPON_DROPPING;client.pers.cmd.weapon=WP_NONE;
 assert(ActorBulletPlayerDeath(&c,&v));
 assert(!created&&!links&&!events&&client.ps.pm_type==PM_NORMAL&&t->health==100);
 g_entities[178].r.currentOrigin[0]=100;g_entities[178].r.currentOrigin[1]=-100;
 client.pers.cmd.weapon=WP_COLT;
 assert(ActorBulletPlayerDeath(&c,&v));
 assert(created==1&&!memcmp(&drop,&v.dropped,sizeof(drop)));
 assert(request.origin[2]==47&&fabsf(request.velocity[0])<.001f&&request.velocity[1]==150);
 assert(request.velocity[2]>=150&&request.velocity[2]<250);
 ActorBulletContactCommit(&v,&c.entity,&result);
 assert(links==1&&events==1&&t->s.weapon==WP_NONE&&t->r.maxs[2]==16);
 assert(t->enemy==g_entities+178&&t->flags&FL_NO_KNOCKBACK&&t->health==-25);
 assert(client.ps.stats[STAT_HEALTH]==-25&&client.ps.stats[STAT_DEAD_YAW]==315);
 assert(client.respawnTime==c.now+1700&&client.damage_blood==125);
 assert(result.kind==GSC_ACTOR_LOOK_RESULT_LETHAL);
 assert(GscActorHit14Read(&result,&c.entity,&received,&amount)&&amount==125&&!memcmp(&received,&v.player.entity,sizeof(received)));
 assert(!ActorBulletPlayerDeath(&c,&v)&&events==1&&created==1);
 {
  GscCombatEventTicket q={0};
  q.owner=v.player.entity;q.ownerAddress=t;q.tracked=1;
  q.attackerAddress=g_entities+178;q.attacker.kind=GSC_EVENT_ENTITY;q.attacker.entity=c.entity;
  t->health=-180;t->r.maxs[2]=48;t->r.contents=CONTENTS_BODY;t->s.eType=ET_PLAYER;
  t->s.weapon=WP_COLT;client.ps.pm_type=PM_NORMAL;client.ps.stats[STAT_HEALTH]=100;
  campaign=0;assert(!G_Cod1PlayerRadiusDeath(&q));campaign=1;
  q.tracked=0;assert(!G_Cod1PlayerRadiusDeath(&q));q.tracked=1;
  q.attacker.kind=GSC_EVENT_UNDEFINED;assert(!G_Cod1PlayerRadiusDeath(&q));q.attacker.kind=GSC_EVENT_ENTITY;
#define BAD(x,bad,good) do{x=bad;assert(G_Cod1PlayerRadiusDeath(&q)==-1);x=good;}while(0)
  BAD(lifetime,0,1);BAD(leaseOK,0,1);BAD(current,0,1);BAD(same,0,1);
  BAD(q.attacker.entity.slot,177,178);BAD(q.attacker.entity.epoch,18,17);
  BAD(t->health,1,-180);BAD(t->s.eType,ET_INVISIBLE,ET_PLAYER);BAD(t->r.linked,0,1);
  BAD(t->enemy,NULL,g_entities+178);BAD(fence,0,1);
#undef BAD
  assert(created==1&&links==1&&events==1&&client.ps.stats[STAT_HEALTH]==100);
  assert(G_Cod1PlayerRadiusDeath(&q)==1&&client.ps.pm_type==PM_DEAD);
  assert(client.ps.stats[STAT_HEALTH]==-180&&client.ps.stats[STAT_DEAD_YAW]==315);
  assert(client.respawnTime==c.now+1700&&t->r.maxs[2]==16);
  assert(t->s.eType==ET_PLAYER&&t->r.contents==CONTENTS_CORPSE&&t->r.linked);
  assert(!G_Cod1PlayerRadiusDeath(&q)&&created==2&&links==2&&events==2);
  t->inuse=qtrue;client.pers.connected=CON_CONNECTED;
  project(&client.ps,&t->s);
  assert(t->s.eType==ET_INVISIBLE&&GscTestStartupPlayerType(t,3));
  assert(!GscTestStartupPlayerType(t,2));
  client.ps.stats[STAT_HEALTH]=-71;assert(!GscTestStartupPlayerType(t,3));
  t->health=-71;assert(GscTestStartupPlayerType(t,3));
  client.ps.pm_flags|=PMF_LIMBO;assert(!GscTestStartupPlayerType(t,3));client.ps.pm_flags&=~PMF_LIMBO;
  client.ps.pm_type=PM_NORMAL;assert(!GscTestStartupPlayerType(t,3));client.ps.pm_type=PM_DEAD;
  t->r.contents=CONTENTS_BODY;assert(!GscTestStartupPlayerType(t,3));t->r.contents=CONTENTS_CORPSE;
  client.pers.connected=CON_DISCONNECTED;assert(!GscTestStartupPlayerType(t,3));client.pers.connected=CON_CONNECTED;
  t->health=client.ps.stats[STAT_HEALTH]=GIB_HEALTH;assert(GscTestStartupPlayerType(t,3));
  t->health=client.ps.stats[STAT_HEALTH]=GIB_HEALTH+1;assert(!GscTestStartupPlayerType(t,3));
  project(&client.ps,&t->s);assert(t->s.eType==ET_PLAYER&&GscTestStartupPlayerType(t,3));
 }
 {
  GscShotRequest q={0};cod1WorldShot_t w={&q,playerPost,8,stillActive,&steps,NULL};
  q.epoch=17;q.now_ms=level.time;
  client.ps.pm_type=PM_NORMAL;client.ps.stats[STAT_HEALTH]=t->health=100;t->flags=0;
  t->r.maxs[2]=48;t->r.contents=CONTENTS_BODY;t->s.weapon=WP_COLT;t->enemy=NULL;
  v.flags=FL_GODMODE;steps=0;
  assert(ActorWorldPlayerCommit(&w,&v)&&!reports&&t->health==100&&events==2);
  v.flags=0;steps=0;
  blocked=1;assert(!ActorWorldPlayerCommit(&w,&v)&&!reports&&t->health==100);
  blocked=0;lifetime=0;assert(!ActorWorldPlayerCommit(&w,&v));lifetime=1;
  ++q.now_ms;assert(!ActorWorldPlayerCommit(&w,&v)&&!reports);--q.now_ms;
  client.ps.weaponstate=WEAPON_READY;client.ps.ammo[3]=30;
  assert(ActorWorldPlayerCommit(&w,&v)&&reports==2&&t->health==-25);
  assert(t->enemy==g_entities+ENTITYNUM_WORLD&&events==3&&links==3&&created==3);
  assert(client.ps.pm_type==PM_DEAD&&client.respawnTime==c.now+1700);
  puts("PASS WORLD shot, god mode, stale life, time, damage then death and weapon drop");
 }
 {
  GscShotRequest q={0};cod1WorldShot_t w={&q,playerPost,8,stillActive,&steps,NULL};
  q.epoch=17;q.now_ms=level.time;q.vehicle=vehicle;q.program=4;
  t->flags=0;t->health=client.ps.stats[STAT_HEALTH]=100;client.ps.pm_type=PM_NORMAL;
  t->r.maxs[2]=48;t->r.contents=CONTENTS_BODY;t->s.weapon=WP_COLT;t->enemy=NULL;
  reports=steps=0;
  assert(ActorWorldPlayerCommit(&w,&v)&&reports==2&&t->health==-25);
  assert(t->enemy==g_entities+178&&client.ps.stats[STAT_DEAD_YAW]==315&&created==4);
 }
 knock.value=1000;
 for(int splash=0;splash<=1;splash++)for(int god=0;god<=1;god++)for(int d=0;d<1500;d+=3){
  int beforeDrops=created,beforeDeaths=events;
  memset(&client,0,sizeof(client));client.ps.pm_type=PM_NORMAL;
  client.ps.stats[STAT_HEALTH]=t->health=100;t->flags=god?FL_GODMODE:0;
  t->takedamage=qtrue;t->r.maxs[2]=48;t->r.contents=CONTENTS_BODY;
  t->s.eType=ET_PLAYER;t->s.weapon=WP_COLT;t->enemy=NULL;client.ps.ammo[3]=30;
  projectileNotes=0;projected=d*3/4;if(!projected)projected=1;
  int death=!god&&projected>=100;
  assert(G_Cod1VehiclePlayerImpact(&vehicle,&player,dir,d,splash));
  assert(t->health==(god?100:projected>1099?-999:100-projected)&&client.damage_blood==(god?0:projected));
  assert(events==beforeDeaths+death&&created==beforeDrops+death&&projectileNotes==(god?0:1+death));
  if(death)assert(t->enemy==g_entities+178&&client.ps.stats[STAT_DEAD_YAW]==315);
  if(splash)assert(!client.ps.pm_time&&!client.ps.velocity[0]);
  else if(projected>=20)assert(client.ps.velocity[0]>0&&client.ps.pm_time>=50);
 }
 {
  const float zero[3]={0};
  t->flags=0;t->health=100;client.ps.pm_type=PM_NORMAL;projected=75;projectileNotes=0;
  ++vehicle.epoch;assert(!G_Cod1VehiclePlayerImpact(&vehicle,&player,dir,100,0));--vehicle.epoch;
  same=0;assert(!G_Cod1VehiclePlayerImpact(&vehicle,&player,dir,100,0));same=1;
  assert(!G_Cod1VehiclePlayerImpact(&vehicle,&player,zero,100,0)&&t->health==100);
  rejectVehicle=1;
  assert(!G_Cod1VehiclePlayerImpact(&vehicle,&player,zero,100,1)&&projectileNotes==1&&t->health==25);
 }
 puts("PASS vehicle bullet and 2000 projectile hits, three-quarter damage, direct impulse, splash, yaw and god");
 scriptPlayerTests();
 SourceDeathTests();
 puts("PASS bullet and radius death, view, drop, player event, receipt, stale and excluded causes");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    source = (GAME / "gsc_host/g_cod1_actor_shoot.inc").read_text(encoding="utf-8")
    a = source.index("typedef struct {\n cod1ActorLease_t player;")
    b = source.index("static int ActorPlayerImpactApply(")
    strike = source.index("typedef struct {\n cod1ActorLease_t source,victim;")
    types = source[strike:source.index("} C1ActorBulletStrike;", strike) + len("} C1ActorBulletStrike;")]
    finish = (ROOT / "src/game/gsc_host/g_cod1_actor_damage_finish.inc").read_text(encoding="utf-8")
    gun_def = finish[finish.index("typedef struct { GscEntityRef gun; int stop;"):finish.index("} C1GunPain;")+len("} C1GunPain;")]
    code = CHECK.replace("@CONTACT@", gun_def+"\n"+types+"\n"+source[a:source.index("} C1ActorBulletContact;", a) + len("} C1ActorBulletContact;")])
    funcs = []
    for name in ("ActorPlayerFadeContact", "ActorPlayerContactRead", "ActorPlayerContactCapture", "ActorPlayerImpactDamage"):
        at = source.index("static int " + name + "(")
        funcs.append(source[at:source.index("\n}", at)+2])
    code = code.replace("@DAMAGE@", "\n".join(funcs))
    code = code.replace("@COMMIT@", source[b:source.index("\n}", source.index("static void ActorBulletContactCommit(", b)) + 2])
    for file, method, label in [
        ("g_client.c", "qboolean G_Cod1DeadPlayer(", "@DEAD_PLAYER@"),
        ("gsc_host/g_cod1_client_startup.inc", "static int GscTestStartupPlayerType(", "@OWNER_TYPE@"),
    ]:
        text = (GAME / file).read_text(encoding="utf-8")
        start = text.index(method)
        code = code.replace(label, text[start:text.index("\n}", start) + 2])
    bg = (GAME / "bg_misc.c").read_text(encoding="utf-8")
    projection = []
    for name in ("BG_PlayerStateToEntityState", "BG_PlayerStateToEntityStateExtraPolate"):
        start = bg.index("if ( ps->pm_type", bg.index("void " + name + "("))
        projection.append(bg[start:bg.index("s->number =", start)].strip())
    assert projection[0] == projection[1]
    code = code.replace("@PROJECT_TYPE@", projection[0])
    base = ROOT / "src/game"
    host = (base / "gsc_host/g_cod1_actor_player_death.inc").read_text(encoding="utf-8")
    combat = (base / "g_combat.c").read_text(encoding="utf-8")
    def part(begin, end, after=""):
        start = combat.index(begin, combat.index(after))
        return combat[start:combat.index(end, start)]
    code = code.replace("@PLAYER_HOST@", host)
    code = code.replace("@CONTEXT@", part("typedef struct GscCombatContext_s", "#if defined(COD1_LOCATION_TRACE_VERSION)"))
    code = code.replace("@SKILL@", part("/* Difficulty scales explosive hits", "if ( !inflictor )", "void G_Damage("))
    code = code.replace("@ENTRY@", part("#if defined(COD1_GSC_TEST_WIP)", "//----(SA) commented out as we have no hook", "void player_die("))
    code = code.replace("@CAPTURE@", part("#if defined(COD1_GSC_TEST_WIP)", "if ( !targ->takedamage", "void G_Damage("))
    code = code.replace("@SOURCE@", part("if ( !inflictor )", "// shootable doors", "void G_Damage("))
    code = code.replace("@DISPATCH@", part("targ->enemy = attacker;", "// if we freed ourselves", "void G_Damage("))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "target.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME / "cod1_gsc"), "/I" + str(GAME),
                        "/I" + str(base / "gsc_host"), "/I" + str(ROOT / "src/game/cod1_gsc"), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "target.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "target.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
