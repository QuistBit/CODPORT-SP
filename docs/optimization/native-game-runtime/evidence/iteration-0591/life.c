/* Real pending, spawn, dimensions and completion. Simulate an existing
 * allocation on entry to ClientSpawn. This does not execute ClientConnect. */
#include "g_client.c"
#include <assert.h>
static uint64_t currentSpawn;
void beginSpawn(GscEntityRef child){
 gentity_t *e=g_entities;C1PlayerLife *r=cod1PlayerLife;
 uint64_t t=Cod1PlayerLifeBegin(e);
 assert(t);r->born=child;r->birth_done=1;
 Cod1PlayerLifeBind(e,t);currentSpawn=Cod1PlayerLifeSpawnEntered(e);
 assert(currentSpawn==t);
 ++e->client->ps.persistant[PERS_SPAWN_COUNT];
 Cod1LinkPlayerSpawn(e,t);G_PlayerSpawnDimensions(e,e->client);
 assert(r->link.revision==1&&r->pending&&!r->receipt.completion);
 assert(e->client->ps.cod1EyeTarget==60&&e->client->ps.cod1EyeHeight==60);
}
void finishSpawn(void){
 gentity_t *e=g_entities;
 Cod1PlayerLifeSpawnReturned(e,currentSpawn);
 Cod1PlayerLifeComplete(e,currentSpawn);
 assert(cod1PlayerLife->receipt.completion&&!cod1PlayerLife->pending);
}
#if CANDIDATE
int selectionTests(void){
 gentity_t *e=g_entities;gclient_t *c=e->client;C1PlayerLife *r=cod1PlayerLife;
 int yes=0;
 #define ALLOW() G_Cod1PlayerPauseMovement(e)
 #define DENY(field,value) do{int prior=(int)(field);field=(value);assert(!ALLOW());field=prior;yes++;}while(0)
 assert(ALLOW());
 DENY(g_reloading.integer,0);DENY(g_reloading.integer,RELOAD_FAILED);
 DENY(g_gametype.integer,GT_SINGLE_PLAYER+1);DENY(level.spawning,1);DENY(level.restarted,1);
 DENY(c->pers.connected,CON_CONNECTING);DENY(c->sess.sessionTeam,TEAM_SPECTATOR);
 DENY(c->ps.pm_type,PM_FREEZE);DENY(c->noclip,1);DENY(e->health,0);
 DENY(c->ps.stats[STAT_HEALTH],0);DENY(c->ps.aiChar,1);DENY(e->r.svFlags,SVF_CASTAI);
 DENY(e->r.svFlags,SVF_BOT);DENY(r->link.revision,0);
 c->cameraPortal=e;assert(!ALLOW());c->cameraPortal=NULL;yes++;
 if(r->pending){
  DENY(r->bound,0);DENY(r->birth_done,0);DENY(r->spawn_entered,0);DENY(r->spawn_returned,1);
  DENY(r->expected_spawn,99);
 }
 assert(ALLOW());
 #undef DENY
 #undef ALLOW
 return yes;
}
#endif
