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
