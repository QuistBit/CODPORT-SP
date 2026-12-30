/* Drive the internal lifetime transaction with controlled spawn outputs. */
#define G_Cod1MapEntities ProbeMapEntities
#include "g_client.c"
#include <assert.h>
void setup_player(void){
    gentity_t*e=g_entities;
    G_Cod1PlayerLifetimeMapReset();
    memset(e,0,sizeof(*e));memset(g_clients,0,sizeof(*g_clients));
    level.gentities=g_entities;level.clients=g_clients;level.maxclients=1;
    e->client=g_clients;e->client->pers.connected=CON_CONNECTING;
    assert(Cod1PlayerLifeConnect(e));
    uint64_t token=Cod1PlayerLifeContinue(e);
    assert(token);
    e->client->pers.connected=CON_CONNECTED;
    assert(Cod1PlayerLifeSpawnEntered(e)==token);
    ++e->client->ps.persistant[PERS_SPAWN_COUNT];
    e->client->ps.pm_type=PM_NORMAL;e->health=33;e->s.eType=ET_PLAYER;e->r.linked=qtrue;
    Cod1PlayerLifeSpawnReturned(e,token);Cod1PlayerLifeComplete(e,token);
    cod1PlayerLifetime_t life;
    GscEntityRef ref={77,0,1};
    assert(G_Cod1PlayerLifetimeRead(&ref,&life)&&life.completion&&life.spawn_count==1);
    assert(G_Cod1PlayerLifetimeSameCompleted(&life));
    assert(!cod1PlayerLife->shock.index&&!cod1PlayerLife->shock.duration&&!cod1PlayerLife->shock.start);
}
cod1PlayerShock_t read_player_shock(void){return cod1PlayerLife->shock;}
