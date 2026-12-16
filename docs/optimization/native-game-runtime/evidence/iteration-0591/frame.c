/* Synchronous tail inside a physical GAME entry. */
#include "g_main.c"
void beginTail(GscEntityRef child){
 g_linkReadPhysical=51+level.framenum;g_linkSliceRunning=1;
 g_linkTailClient=0;g_linkTailOwner=child;
 g_frameSliceEntity=-1;g_scriptSliceEntered=0;
 g_frameSliceStage=G_FRAME_TAIL;g_frameSliceTime=level.time;
}
extern animScriptData_t *globalScriptData;
static animModelInfo_t testModel;
void beginMovement(int reload,int fixed,int sync){
 g_syncronousClients.integer=sync;g_reloading.integer=reload;
 pmove_msec.integer=8;pmove_fixed.integer=fixed;g_playerTrailTime.integer=500;
 bg_prone_yawcap.integer=85;bg_prone_softyawedge.integer=1;
 g_gravity.value=800;g_speed.value=320;
 globalScriptData=&level.animScriptData;
 globalScriptData->clientModels[0]=1;globalScriptData->modelInfo[0]=&testModel;
}
