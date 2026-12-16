/* Real GAME map generation, V7 node parser and provider. Other entity
 * classes, world placement and presentation are outside this component. */
#include "g_spawn.c"
#include <assert.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include "gsc_host/g_cod1_campaign_config47.h"
void dllEntry(int(QDECL*)(int,...));
static char data[262144],*cursor;
static int QDECL engine(int cmd,...){
    va_list ap;int ok=0;
    va_start(ap,cmd);
    switch(cmd){
    case G_CVAR_VARIABLE_INTEGER_VALUE:{
        const char *k=va_arg(ap,const char*);
        if(!strcmp(k,C1CP47_FeatureName(C1CP47_F_ENABLE)))ok=1;
        else if(!strcmp(k,C1CP47_FeatureName(C1CP47_F_MODE)))ok=43;
        else assert(!strcmp(k,"savegame_loading"));
        break;}
    case G_GET_ENTITY_TOKEN:{
        char *out=va_arg(ap,char*);int cap=va_arg(ap,int);
        char *t=COM_Parse(&cursor);
        assert(cap>0&&strlen(t)<(unsigned)cap);Q_strncpyz(out,t,cap);ok=*t!=0;
        break;}
    case G_PRINT:break;
    case G_ERROR:fprintf(stderr,"%s\n",va_arg(ap,const char*));exit(2);
    default:fprintf(stderr,"unhandled service %d\n",cmd);exit(2);
    }
    va_end(ap);return ok;
}
void reload(void){
    cursor=data;level.spawning=qtrue;VehicleBegin();
    assert(vehicleConsume);
    while(G_ParseSpawnVars()){assert(VehicleIntake()&&!vehicleInvalid);}
    level.spawning=qfalse;VehicleFinish();
    assert(vehicleCount==199&&VehicleAvailable()&&!vehicleBusy);
    assert(!strcmp(VehicleRaw(vehicleNodes+104,"targetname"),"player plane"));
}
void boot(void){
    FILE *f=fopen("vehicle-local.txt","rb");
    assert(f&&fread(data,1,sizeof(data),f)>0&&feof(f)&&fclose(f)==0);
    dllEntry(engine);g_cod1MapEntities=qtrue;g_gametype.integer=GT_SINGLE_PLAYER;
    level.gentities=g_entities;level.clients=g_clients;level.num_entities=MAX_CLIENTS;
    G_Cod1EntityMapBegin();G_Cod1EntityMapReady();reload();
}
void gameTime(int n){level.previousTime=level.time;level.time=n;}
void endMap(void){
    G_Cod1EntityMapEnd();assert(!VehicleAvailable()&&!G_Cod1EntityMapEpoch());
}
