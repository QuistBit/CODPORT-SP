/* Run the actual map constructor with ordinary configstring and link
 * services isolated in probe.c. The entity and path registries are real. */
#include "g_spawn.c"
#include <assert.h>
static void dummyUse(gentity_t*a,gentity_t*b,gentity_t*c){abort();}
void mapBirth(int k){
    gentity_t*e=g_entities+145;
    g_cod1MapEntities=k==5?qfalse:qtrue;
    Cod1PathEntitiesReset();
    level.numSpawnVars=0;
    assert(level.spawning&&!e->client);
    e->classname="noclass";
    if(k!=1)Cod1PathEntityMapBirth(e);
    if(k==2)Cod1PathEntityMapBirth(e);
    e->classname=k==3?"script_origin":"script_model";
    if(k!=4)Cod1PathEntityDispatch(e);
    e->classname="script_model";
    if(k==6)Cod1PathEntityDispatch(e);
    if(k==7)level.spawning=qfalse;
    if(k==8||k==9){
        level.numSpawnVars=1;
        level.spawnVars[0][0]="modelscale";
        level.spawnVars[0][1]=k==8?"2.5":"?";
    }
    e->model=k==10?NULL:"xmodel/test_01";
    if(k==11)e->spawnflags=1;
    if(k==12)e->neverFree=qtrue;
    if(k==13)e->r.bmodel=qtrue;
    if(k==14)e->use=dummyUse;
    SP_cod1_script_model(e);
    level.numSpawnVars=0;
    level.spawning=qtrue;
    g_cod1MapEntities=qtrue;
}
int placedRow(void){return cod1PathEntities[145].modelThread;}
int projected(void){return cod1PathEntities[145].present;}
void mapRetire(void){Cod1PathEntitiesReset();}
