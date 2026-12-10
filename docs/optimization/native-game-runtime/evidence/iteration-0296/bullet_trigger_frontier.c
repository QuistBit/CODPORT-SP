/* Include the actual production producer. Services below are observable
 * fixtures, not a VM, collision implementation or native GAME authority. */
#include "game/cod1_gsc/gsc_fixture.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <stdint.h>
#ifndef EXPECT_DAMAGE
#define EXPECT_DAMAGE 1
#endif
#define CHECK(x) do { if(!(x)){fprintf(stderr,"line %d: %s\n",__LINE__,#x);exit(1);} } while(0)
enum {MAX_GENTITIES=8,MAX_CLIENTS=1,CONTENTS_TRIGGER=1,ET_INVISIBLE=2,
 SVF_NOCLIENT=4,qtrue=1,qfalse=0,GT_SINGLE_PLAYER=2,C1CP47_F_GRENADES=1,
 DAMAGE_RADIUS=8,MOD_GRENADE_SPLASH=9,CON_CONNECTED=1,ET_MISSILE=3,
 WP_GRENADE_PINEAPPLE=4};
typedef float vec3_t[3];
typedef struct {struct {int connected;}pers;} gclient_t;
typedef struct gentity_s {
 struct {int number,eType,modelindex,weapon;}s;
 struct {int linked,bmodel,contents,svFlags,ownerNum;vec3_t currentOrigin,currentAngles;}r;
 const char *classname,*targetname;
 void (*touch)(void),(*use)(void);
 int takedamage,spawnflags,health,damage;
 float wait;
 gclient_t *client;
} gentity_t;
typedef struct {float fraction;int startsolid,allsolid;}trace_t;
static gentity_t g_entities[MAX_GENTITIES];
static uint32_t generations[MAX_GENTITIES];
static uint64_t epoch;
static struct {int time,spawning,restarted,maxclients,num_entities;gclient_t *clients;}level;
static struct {int integer;}g_gametype,g_debugMove;
static int selected,traces,events,fault,eventCount;
static char eventName[32];static GscEventValue payload[2];
static GscEventValue firstPayload[2];static char firstEvent[32];
static float contact;
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){return r&&r->epoch==epoch&&r->slot<MAX_GENTITIES&&r->generation&&generations[r->slot]==r->generation;}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*r){
 if(!e||e<g_entities||e>=g_entities+MAX_GENTITIES)return 0;
 memset(r,0,sizeof(*r));r->epoch=epoch;r->slot=(uint32_t)(e-g_entities);r->generation=generations[r->slot];return G_Cod1EntitySameAllocation(r);
}
static uint64_t G_Cod1EntityMapEpoch(void){return epoch;}
static int G_Cod1MapEntities(void){return 1;}
static int G_Cod1GscTestEntityEventsEnabled(void){return selected;}
static int G_Cod1GscFeature47(int feature){(void)feature;return 1;}
static int G_Cod1GscTestGrenadeDamageActive(void){return selected;}
static int G_Cod1GscTestCarbineActive(void){return selected;}
static void G_Printf(const char*fmt,...){(void)fmt;}
static void G_FreeEntity(gentity_t*e){++generations[e-g_entities];}
static void G_SpawnFloat(const char*a,const char*b,float*c){(void)a;*c=(float)atof(b);}
static void InitTrigger(gentity_t*e){e->r.bmodel=1;}
static void trap_LinkEntity(gentity_t*e){e->r.linked=1;}
static void G_Cod1PathTriggerProjectedBorn(gentity_t*e,const GscEntityRef*r,int k){(void)e;(void)r;(void)k;}
#define VectorCopy(a,b) memcpy((b),(a),sizeof(vec3_t))
#define VectorCompare(a,b) (!memcmp((a),(b),sizeof(vec3_t)))
static void trap_TraceUseEntity(trace_t*t,const vec3_t a,const vec3_t b,int slot){
 (void)a;(void)b;++traces;memset(t,0,sizeof(*t));t->fraction=contact;
 if(fault==1)++generations[slot];
 if(fault==2)++generations[0];
 if(fault==3)++epoch;
 if(fault==4)++level.time;
 if(fault==5)++g_entities[slot].s.modelindex;
 if(fault==6)g_entities[slot].r.currentOrigin[0]+=1;
 if(fault==7)selected=0;
}
static int G_Cod1GscTestEntityEventWithPayload(gentity_t*e,const char*n,const GscEventValue*v,size_t count,int*awakened){
 CHECK(e==g_entities+2&&count<=2);++events;eventCount=(int)count;
 snprintf(eventName,sizeof(eventName),"%s",n);memcpy(payload,v,count*sizeof(*v));*awakened=0;
 if(events==1){snprintf(firstEvent,sizeof(firstEvent),"%s",n);memcpy(firstPayload,v,count*sizeof(*v));}
 if(!strcmp(n,"damage")){
  if(fault==8)++generations[2];
  if(fault==9)++generations[0];
  if(fault==10)++epoch;
  if(fault==11)++level.time;
  if(fault==12)++e->s.modelindex;
  if(fault==13)e->r.currentAngles[0]+=1;
  if(fault==14)selected=0;
  if(fault==15)return 0;
 }
 return 1;
}
#include "game/g_cod1_trigger_damage.inc"
static void reset(void){
 unsigned i;static gclient_t clients[1];memset(g_entities,0,sizeof(g_entities));
 memset(cod1DamageTriggerOwned,0,sizeof(cod1DamageTriggerOwned));memset(grenadeTouchOwner,0,sizeof(grenadeTouchOwner));
 for(i=0;i<MAX_GENTITIES;++i){generations[i]=10+i;g_entities[i].s.number=(int)i;}
 epoch=9;level.time=1000;level.spawning=level.restarted=0;level.maxclients=1;level.num_entities=3;level.clients=clients;
 g_entities[0].client=clients;g_entities[0].health=100;
 g_entities[2].classname="trigger_damage";g_entities[2].r.linked=g_entities[2].r.bmodel=1;
 g_entities[2].r.contents=CONTENTS_TRIGGER;g_entities[2].r.svFlags=SVF_NOCLIENT;
 g_entities[2].s.eType=ET_INVISIBLE;g_entities[2].s.modelindex=5;g_entities[2].wait=.5f;
 CHECK(G_Cod1EntityCapture(g_entities+2,cod1DamageTriggerRefs+2));cod1DamageTriggerOwned[2]=1;cod1DamageTriggerDeadline[2]=INT_MIN;
 selected=1;traces=events=eventCount=fault=0;contact=.5f;eventName[0]=firstEvent[0]=0;memset(payload,0,sizeof(payload));memset(firstPayload,0,sizeof(firstPayload));
}
static void shoot(void){vec3_t a={0,0,0},b={10,0,0};G_Cod1BulletDamageTriggers(a,b,g_entities,12);}
int main(void){
 int i,cases=0;
 reset();shoot();CHECK(traces==1&&events==1+EXPECT_DAMAGE&&!strcmp(eventName,"trigger")&&eventCount==2);
 CHECK(payload[0].kind==GSC_EVENT_ENTITY&&payload[0].entity.slot==0&&payload[1].kind==GSC_EVENT_NUMBER&&payload[1].number==12);
 if(EXPECT_DAMAGE){CHECK(!strcmp(firstEvent,"damage")&&firstPayload[0].kind==GSC_EVENT_NUMBER&&firstPayload[0].number==12&&firstPayload[1].kind==GSC_EVENT_ENTITY&&firstPayload[1].entity.slot==0);}
 CHECK(cod1DamageTriggerDeadline[2]==1500);++cases;
 level.time=1100;traces=events=0;shoot();CHECK(traces==EXPECT_DAMAGE&&events==EXPECT_DAMAGE);if(EXPECT_DAMAGE)CHECK(!strcmp(eventName,"damage"));CHECK(cod1DamageTriggerDeadline[2]==1500);++cases;
 level.time=1500;traces=events=0;shoot();CHECK(traces==1&&events==1+EXPECT_DAMAGE&&cod1DamageTriggerDeadline[2]==2000);++cases;
 reset();contact=1;shoot();CHECK(traces==1&&!events&&cod1DamageTriggerDeadline[2]==INT_MIN);++cases;
 for(i=1;i<=7;++i){reset();fault=i;shoot();CHECK(traces==1&&!events&&cod1DamageTriggerDeadline[2]==INT_MIN);++cases;}
 reset();g_entities[2].spawnflags=3;g_entities[2].takedamage=qtrue;shoot();CHECK(!traces&&!events);++cases;
 reset();selected=0;shoot();CHECK(!traces&&!events);++cases;
 if(EXPECT_DAMAGE)for(i=8;i<=15;++i){reset();fault=i;shoot();CHECK(traces==1&&events==1&&!strcmp(eventName,"damage")&&cod1DamageTriggerDeadline[2]==INT_MIN);++cases;}
 reset();g_entities[2].wait=0;shoot();CHECK(traces==1&&events==1+EXPECT_DAMAGE&&cod1DamageTriggerDeadline[2]==1000);++cases;
 reset();cod1DamageTriggerDeadline[2]=2000;g_entities[2].wait=-1;shoot();CHECK(traces==EXPECT_DAMAGE&&events==EXPECT_DAMAGE&&cod1DamageTriggerDeadline[2]==2000);++cases;
 printf("PASS production_bullet_damage cases=%d expected_damage=%d legacy_trigger2_retained=1 service_fixtures_only=1\n",cases,EXPECT_DAMAGE);
 return 0;
}
