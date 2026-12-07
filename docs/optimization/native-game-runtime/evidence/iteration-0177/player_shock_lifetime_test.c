/* Admission diagnostic: unmodified GAME-private lifetime implementation.
 * Entity/client layouts, allocation capture, map domain and constants below
 * are authored leaves. This does not execute ClientBegin, GAME VM or audio.
 * Private issuance follows the production ClientBegin call order; it cannot
 * prove the real outer lifecycle hooks executed on a user's machine. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#define MAX_CLIENTS 2
#define MAX_GENTITIES 4
enum {GT_SINGLE_PLAYER=2,CON_CONNECTED=1,TEAM_SPECTATOR=3,PM_NORMAL=0,
 PM_DEAD=2,ET_PLAYER=1,ET_EVENTS=100,EV_PLAYER_TELEPORT_IN=2,
 SVF_CASTAI=1,SVF_BOT=2,PERS_SPAWN_COUNT=0};
typedef struct {struct {int persistant[1],aiChar,pm_type;}ps;
 struct {int connected;}pers;struct {int sessionTeam;}sess;}gclient_t;
typedef struct {gclient_t*client;struct {int svFlags,linked,eventTime,contents;}r;
 struct {int eType,clientNum;}s;int aiCharacter,aiAttributes,aiInactive,health;
 void*AIScript_AlertEntity;const char*aiName;int freeAfterEvent,eventTime;}gentity_t;
static gentity_t g_entities[MAX_GENTITIES];static gclient_t g_clients[MAX_CLIENTS];
static struct {gclient_t*clients;int maxclients,spawning,restarted,time;}level;
static struct {int integer;}g_gametype;
#include "g_cod1_player_lifetime.h"
static uint64_t mapEpoch=7;static unsigned generations[MAX_GENTITIES];
static int live[MAX_GENTITIES],mapReady=1,protectedOutput;
static int G_Cod1MapEntities(void){return mapReady;}
static uint64_t G_Cod1EntityMapEpoch(void){return mapEpoch;}
static int G_Cod1EntityStorageProtected(const void*p,size_t n){(void)p;(void)n;return protectedOutput;}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*out){uintptr_t p=(uintptr_t)e,b=(uintptr_t)g_entities;size_t off;unsigned slot;
 if(!out||p<b||(off=(size_t)(p-b))>=sizeof(g_entities)||off%sizeof(gentity_t))return 0;
 slot=(unsigned)(off/sizeof(gentity_t));if(!mapEpoch||!live[slot]||!generations[slot])return 0;
 *out=(GscEntityRef){mapEpoch,slot,generations[slot]};return 1;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*q){GscEntityRef now;
 return q&&q->slot<MAX_GENTITIES&&G_Cod1EntityCapture(g_entities+q->slot,&now)&&
 q->epoch==now.epoch&&q->slot==now.slot&&q->generation==now.generation;
}
/* Unexercised startup-event path refuses. It is not a fabricated path grant. */
int G_Cod1StartupPlayerPath(const GscEntityRef*q,cod1PlayerLifetime_t*out){(void)q;(void)out;return 0;}
#include "g_cod1_player_lifetime.inc"
static void domain(void){level.clients=g_clients;level.maxclients=MAX_CLIENTS;
 level.spawning=level.restarted=0;level.time=100;g_gametype.integer=GT_SINGLE_PLAYER;
 mapReady=1;protectedOutput=0;}
static GscEntityRef issue(int stop){gentity_t*e=g_entities;GscEntityRef previous,current;uint64_t token,spawn;
 domain();token=Cod1PlayerLifeBegin(e);assert(token);Cod1PlayerLifeExpectBirth(e,token);
 if(!G_Cod1EntityCapture(e,&previous))previous=(GscEntityRef){mapEpoch,0,0};
 G_Cod1PlayerLifetimeBeforeBirth(e,&previous);assert(cod1PlayerLife[0].in_birth);
 memset(e,0,sizeof(*e));live[0]=1;generations[0]++;G_Cod1PlayerLifetimeAfterBirth(e);
 e->client=g_clients;Cod1PlayerLifeBind(e,token);assert(cod1PlayerLife[0].bound);
 e->client->pers.connected=CON_CONNECTED;e->client->sess.sessionTeam=0;
 e->client->ps.pm_type=PM_NORMAL;e->client->ps.aiChar=0;e->health=100;
 e->r.linked=1;e->s.eType=ET_PLAYER;e->aiName="player";
 assert(G_Cod1EntityCapture(e,&current));if(stop==1)return current;
 spawn=Cod1PlayerLifeSpawnEntered(e);assert(spawn==token);e->client->ps.persistant[PERS_SPAWN_COUNT]++;
 Cod1PlayerLifeSpawnReturned(e,spawn);assert(cod1PlayerLife[0].spawn_returned);
 if(stop==2)return current;Cod1PlayerLifeComplete(e,token);assert(cod1PlayerLife[0].receipt.completion);
 return current;
}
static void poison(cod1PlayerLifetime_t*q){memset(q,0xa5,sizeof(*q));}
static void untouched(const cod1PlayerLifetime_t*q){unsigned i;for(i=0;i<sizeof(*q);i++)assert(((const unsigned char*)q)[i]==0xa5);}
int main(void){GscEntityRef ref,oldRef;cod1PlayerLifetime_t q,old,after;uint64_t completion,transaction;int groups=0;
 domain();live[0]=generations[0]=1;ref=(GscEntityRef){mapEpoch,0,1};poison(&q);
 assert(G_Cod1EntitySameAllocation(&ref)&&!G_Cod1PlayerLifetimeRead(&ref,&q));untouched(&q);++groups;
 ref=issue(1);poison(&q);assert(!G_Cod1PlayerLifetimeRead(&ref,&q));untouched(&q);
 ref=issue(2);assert(!G_Cod1PlayerLifetimeRead(&ref,&q));untouched(&q);++groups;
 ref=issue(0);assert(G_Cod1PlayerLifetimeRead(&ref,&q)&&G_Cod1PlayerLifetimeSameCompleted(&q)&&G_Cod1PlayerLifetimeUnadvanced(&q));
 assert(G_Cod1CompletedLocalPlayer()==g_entities);++groups;
 G_Cod1PlayerLifetimeActivity(g_entities);level.time+=50;
 assert(G_Cod1PlayerLifetimeSameCompleted(&q)&&!G_Cod1PlayerLifetimeUnadvanced(&q)&&G_Cod1PlayerLifetimeRead(&ref,&after)&&!memcmp(&q,&after,sizeof(q)));++groups;
 g_entities[0].health=0;g_clients[0].ps.pm_type=PM_DEAD;g_entities[0].r.linked=0;
 assert(G_Cod1PlayerLifetimeSameCompleted(&q)&&G_Cod1PlayerLifetimeRead(&ref,&after)&&!memcmp(&q,&after,sizeof(q)));++groups;
 old=q;oldRef=ref;ref=issue(0);assert(!G_Cod1PlayerLifetimeSameCompleted(&old)&&!G_Cod1EntitySameAllocation(&oldRef));
 assert(G_Cod1PlayerLifetimeRead(&ref,&q)&&q.completion>old.completion&&q.entity.generation>old.entity.generation);++groups;
 g_clients[0].pers.connected=0;assert(!G_Cod1PlayerLifetimeSameCompleted(&q));g_clients[0].pers.connected=CON_CONNECTED;
 assert(!G_Cod1PlayerLifetimeSameCompleted(&q)&&!G_Cod1PlayerLifetimeRead(&ref,&after));++groups;
 ref=issue(0);assert(G_Cod1PlayerLifetimeRead(&ref,&q));g_clients[0].ps.persistant[0]++;
 assert(!G_Cod1PlayerLifetimeSameCompleted(&q));g_clients[0].ps.persistant[0]--;
 assert(!G_Cod1PlayerLifetimeSameCompleted(&q));++groups;
 ref=issue(0);assert(G_Cod1PlayerLifetimeRead(&ref,&q));g_entities[0].client=g_clients+1;
 assert(!G_Cod1PlayerLifetimeSameCompleted(&q));g_entities[0].client=g_clients;
 assert(!G_Cod1PlayerLifetimeSameCompleted(&q));++groups;
 ref=issue(0);assert(G_Cod1PlayerLifetimeRead(&ref,&q));completion=cod1PlayerLifeCompletion;transaction=cod1PlayerLifeTransaction;
 G_Cod1PlayerLifetimeMapReset();assert(!G_Cod1PlayerLifetimeSameCompleted(&q)&&cod1PlayerLifeCompletion==completion&&cod1PlayerLifeTransaction==transaction);
 mapEpoch++;ref=issue(0);assert(G_Cod1PlayerLifetimeRead(&ref,&after)&&after.completion>completion&&!G_Cod1PlayerLifetimeSameCompleted(&q));q=after;++groups;
 poison(&after);protectedOutput=1;assert(!G_Cod1PlayerLifetimeRead(&ref,&after));untouched(&after);protectedOutput=0;
 assert(!G_Cod1PlayerLifetimeRead(&ref,&cod1PlayerLife[0].receipt)&&G_Cod1PlayerLifetimeSameCompleted(&q));++groups;
 cod1PlayerLifeActivity=UINT64_MAX;G_Cod1PlayerLifetimeActivity(g_entities);
 assert(cod1PlayerLifeExhausted&&!G_Cod1PlayerLifetimeSameCompleted(&q));G_Cod1PlayerLifetimeMapReset();
 assert(cod1PlayerLifeExhausted&&!Cod1PlayerLifeBegin(g_entities));++groups;
 assert(groups==12);printf("PLAYER_SHOCK_LIFETIME groups=%d passed; unmodified private GAME lifetime; authored allocation/client/domain leaves; no VM/shock/class output acceptance\n",groups);return 0;
}
