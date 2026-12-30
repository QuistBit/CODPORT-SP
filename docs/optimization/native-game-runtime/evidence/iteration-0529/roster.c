/* Real GAME census. The test map has no BSP actor rows. The synthetic
 * cohort is allocated separately by the entity host after map admission. */
#define G_Cod1ActorCollectReservations CountCollect
#define G_Cod1EntityCollectionReady CountReady
#include "g_spawn.c"
#undef G_Cod1ActorCollectReservations
#undef G_Cod1EntityCollectionReady
#include <assert.h>
unsigned readyCheck,collect,returned;
int G_Cod1EntityCollectionReady(uint64_t,int);
int G_Cod1ActorCollectReservations(cod1ActorReservationView_t*,size_t,size_t*,char*,size_t);
int CountReady(uint64_t epoch,int entities){
    ++readyCheck;return G_Cod1EntityCollectionReady(epoch,entities);
}
int CountCollect(cod1ActorReservationView_t*rows,size_t capacity,size_t*count,char*reason,size_t cap){
    ++collect;
    int ok=G_Cod1ActorCollectReservations(rows,capacity,count,reason,cap);
    if(ok)returned+=(unsigned)*count;
    return ok;
}
void begin_census(void){
    g_cod1MapEntities=qtrue;
    assert(level.spawning);
    G_Cod1SpawnerMapBegin();
    Cod1AiDomainBegin();
}
void end_census(void){
    assert(!level.spawning);
    Cod1AiDomainFinish();
    assert(cod1AiDomain.complete&&cod1AiDomain.sealed&&!cod1AiDomain.invalid);
}
void spoil_census(void){cod1AiDomain.invalid=1;}
