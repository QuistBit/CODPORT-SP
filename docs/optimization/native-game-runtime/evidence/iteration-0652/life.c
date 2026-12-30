/* Replace the already-bound reservation inputs, not the GAME reader or
 * its successful completion. The session itself has no connected client. */
#include "header-609A/src/game/g_client.c"
#include <assert.h>
void TestCompletePlayer(const GscEntityRef*ref,uint64_t serial){
 C1PlayerLife*r=cod1PlayerLife;
 gentity_t*e=g_entities;
 assert(ref->slot==0&&level.clients==g_clients&&e->client==g_clients&&serial);
 G_Cod1PlayerLifetimeMapReset();
 r->epoch=ref->epoch;r->born=*ref;r->client=g_clients;r->connection=serial;
 r->pending=8;r->bound=r->birth_done=r->spawn_entered=r->spawn_returned=1;
 e->health=100;e->r.linked=qtrue;e->s.eType=ET_PLAYER;
 g_clients->ps.pm_type=PM_NORMAL;g_clients->sess.sessionTeam=TEAM_FREE;
 r->expected_spawn=g_clients->ps.persistant[PERS_SPAWN_COUNT]=1;
 assert(Cod1PlayerLifeBound(e,r,0)&&Cod1PlayerLifeNormal(e,0));
 Cod1PlayerLifeComplete(e,8);
 assert(r->receipt.completion&&G_Cod1MapSightLife(ref,serial)==r->receipt.completion);
 assert(G_Cod1PlayerLifetimeSameCompleted(&r->receipt));
}
void TestChangeLife(int what){
 C1PlayerLife*r=cod1PlayerLife;
 if(what==1)++r->receipt.completion;
 else if(what==2)++r->connection;
 else if(what==3)r->pending=1;
 else if(what==4)++r->receipt.spawn_count;
 else if(what==5)G_Cod1PlayerLifetimeRetire(g_entities);
 else abort();
}
