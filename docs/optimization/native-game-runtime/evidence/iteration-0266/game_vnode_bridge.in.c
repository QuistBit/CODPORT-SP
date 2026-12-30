#include "@SPAWN@"
void component_map_prefix(void){char name[MAX_QPATH];G_Cod1MapSpawnBegin(name);}
/* Isolated production parser/catalog phases. Every input is a class3 vehicle-node record;
 * no private catalog row, epoch or ready bit is manufactured. This is not
 * SP_worldspawn, Actor/BSP replay, navigation graph or full GAME_INIT. */
void component_node_intake(void){
 VehicleBegin();level.spawning=qtrue;level.numSpawnVars=0;
 while(G_ParseSpawnVars()){if(!VehicleIntake())G_Error("component node intake refused");}
 level.spawning=qfalse;VehicleFinish();
}
