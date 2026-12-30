#include "g_cod1_entity_host.c"
void begin_map(void){
    ActorPoolReset();NativeStaticMapReset();
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));
    ++cod1EntityEpoch;cod1EntityActive=cod1EntityReady=1;
    level.maxclients=1;level.clients=g_clients;level.gentities=g_entities;level.num_entities=145;
    g_gametype.integer=GT_SINGLE_PLAYER;level.framenum=100;level.time=5000;level.previousTime=4950;
    level.spawning=qtrue;
}
