#include "g_spawn.c"
void enable_map(int flag){g_cod1MapEntities=flag;}
#include <assert.h>
extern void SP_trigger_damage(gentity_t *);
void AreaForItems(gentity_t*e){
    GscEntityRef ref;
    level.spawning=qtrue;
    Cod1ContactBeginMap();
    if(e){
        assert(G_Cod1EntityCapture(e,&ref));
        level.numSpawnVars=2;
        level.spawnVars[0][0]="classname";level.spawnVars[0][1]="trigger_damage";
        level.spawnVars[1][0]="model";level.spawnVars[1][1]="*17";
        Cod1ContactRecord(1);
        assert(!cod1ContactMap.failed&&cod1ContactMap.pending);
        Cod1PathEntityMapBirth(e);
        e->classname="trigger_damage";e->model="*17";e->spawnflags=0;
        Cod1PathEntityDispatch(e);
        SP_trigger_damage(e);
        assert(e->inuse&&e->r.bmodel&&e->r.linked&&e->r.contents==CONTENTS_TRIGGER);
        assert(cod1PathEntities[ref.slot].birth==3&&cod1PathEntities[ref.slot].present);
        Cod1ContactOutcome(&ref,1);
        level.numSpawnVars=0;memset(level.spawnVars,0,sizeof(level.spawnVars));
    }
    Cod1ContactSealMap(!!e,1);
    level.spawning=qfalse;
    assert(cod1ContactMap.sealed);
}
int contactIdle(void){return !cod1ContactWorld.busy&&!cod1ContactWorld.pending&&!cod1ContactWorld.used;}
