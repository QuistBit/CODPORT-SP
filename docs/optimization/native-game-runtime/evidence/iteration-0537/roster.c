#include "g_spawn.c"
#include <assert.h>
void setup_spawner(int previous){
    g_cod1MapEntities=qtrue;level.spawning=qtrue;G_Cod1SpawnerMapBegin();
    level.numSpawnVars=1;level.numSpawnVarChars=0;
    level.spawnVars[0][0]=G_AddSpawnVarToken("count");
    char value[24];snprintf(value,sizeof(value),"%d",g_entities[144].count);
    level.spawnVars[0][1]=G_AddSpawnVarToken(value);
    assert(G_Cod1SpawnerIntake(g_entities+144));
    cod1Spawners[144].snapshot.lastSpawnTime=previous;
    level.spawning=qfalse;level.numSpawnVars=level.numSpawnVarChars=0;
    level.spawnVars[0][0]=level.spawnVars[0][1]=NULL;
}
int stamp(void){return cod1Spawners[144].snapshot.lastSpawnTime;}
void retire_stamp(void){cod1Spawners[144].snapshot.lastSpawnTime=5000;}
/* Supply just the BSP bookkeeping around the real prepared Actor.
 * Only the local component owns this row. It cannot issue a mission receipt. */
void start_row(const cod1ActorPlacedEntryResult_t*run){
    assert(!cod1ActorPrefixBusy&&run->stage==COD1_ACTOR_ENTRY_LINKED&&run->startupConsumed);
    memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));
    memset(cod1ActorDeletes,0,sizeof(cod1ActorDeletes));
    cod1ActorPrefix.epoch=G_Cod1EntityMapEpoch();cod1ActorPrefix.receipt=cod1ActorPrefix.epoch+1024;
    cod1ActorPrefix.enabled=cod1ActorPrefix.declarationsReady=cod1ActorPrefix.sealed=1;
    cod1ActorPrepassRecords.complete=1;
    cod1ActorPrefix.runAttempted=cod1ActorPrefix.accountedRows=cod1ActorPrefix.placedRows=1;
    cod1ActorBootstrapRow_t*r=&cod1ActorPrefix.rows[0];
    r->entity=run->lease.entity;r->lease=run->lease;r->stage=run->stage;
    r->startupConsumed=run->startupConsumed;r->accounted=1;
    cod1ActorPrefixBusy=1;
    assert(G_Cod1ActorBootstrapConstructedCurrent(&r->entity));
}
void enter_row(unsigned count){
    assert(count==2&&cod1ActorPrefixBusy);
    cod1ActorPrefix.hookCount=count;
    assert(G_Cod1ActorBootstrapEntryCurrent(&cod1ActorPrefix.rows[0].lease));
}
void post_row(const GscEntityScriptRun*run){
    cod1ActorBootstrapRow_t*r=cod1ActorPrefix.rows;
    assert(run->status==GSC_ENTITY_ENTRY_RETURNED&&run->task_serial&&Cod1AiRefEqual(&r->entity,&run->entity));
    r->entryStatus=run->status;r->stage=COD1_ACTOR_ENTRY_ENTERED;
    assert(G_Cod1ActorBootstrapPostinitCurrent(&r->lease));
}
void drop_row(void){
    cod1ActorPrefixBusy=0;
    memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));cod1ActorPrepassRecords.complete=0;
}
