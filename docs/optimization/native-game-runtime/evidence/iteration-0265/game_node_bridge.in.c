#include "@SPAWN@"
void component_map_prefix(void){char name[MAX_QPATH];G_Cod1MapSpawnBegin(name);}
/* Isolated production parser/registry phases. Every input is a node record;
 * no private registry row, epoch or ready bit is manufactured. This is not
 * SP_worldspawn, Actor/BSP replay, navigation graph or full GAME_INIT. */
void component_node_intake(void){
 Cod1NodeRegistryBegin();level.spawning=qtrue;level.numSpawnVars=0;
 while(G_ParseSpawnVars()){if(!Cod1NodeRegistryIntake())G_Error("component node intake refused");}
 level.spawning=qfalse;Cod1NodeRegistryFinish();
}
