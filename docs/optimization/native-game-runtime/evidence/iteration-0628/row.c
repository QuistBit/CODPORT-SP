/* Controlled current prefix. Remain in the real TU owning the row. */
#include <assert.h>
#include "g_spawn.c"
extern void WorldStage(void*,int,int);
extern void WorldBrush(int,int);
extern int checkContacts,touchTrial;
extern int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef*,uint64_t);
int brushValid(const GscEntityRef*ref){return G_Cod1DamageTriggerThreadCurrent(ref,ref->generation);}
extern void SP_trigger_damage(gentity_t*);
static void spawnFields(char*name,int flags){
    level.numSpawnVars=flags?3:2;
    level.spawnVars[0][0]="classname";level.spawnVars[0][1]=name;
    level.spawnVars[1][0]="model";level.spawnVars[1][1]="*17";
    level.spawnVars[2][0]="spawnflags";level.spawnVars[2][1]="1";
}
static void modelBirth(int ordinal,int slot,char*name,int flags){
    gentity_t*e=g_entities+slot;
    GscEntityRef ref;
    assert(!e->inuse);
    memset(e,0,sizeof(*e));e->inuse=qtrue;e->s.number=slot;e->classname="noclass";
    assert(G_Cod1EntityCapture(e,&ref));
    spawnFields(name,0);
    if(flags){
        level.numSpawnVars=3;
        level.spawnVars[2][1]=flags==8?"8":"15";
    }
    Cod1ContactRecord(ordinal);
    assert(!cod1ContactMap.failed&&cod1ContactMap.pending);
    Cod1PathEntityMapBirth(e);
    e->classname=name;e->model="*17";e->spawnflags=flags;
    if(slot==140)e->target="test_node";
    Cod1PathEntityDispatch(e);
    if(slot<141){
        Cod1ContactOutcome(&ref,0);e->inuse=qfalse;
    }else if(touchTrial&&slot==141){
        SP_trigger_damage(e);
        assert(e->inuse&&e->r.bmodel&&e->r.linked&&e->r.contents==CONTENTS_TRIGGER);
        assert(e->s.modelindex==17&&!e->client&&!e->use&&!e->touch);
        assert(e->health==((touchTrial&1)?32000:0));
        assert(cod1PathEntities[slot].birth==3&&cod1PathEntities[slot].present);
        Cod1ContactOutcome(&ref,1);
    }else{
        e->r.bmodel=qtrue;e->r.svFlags=SVF_NOCLIENT;e->s.modelindex=17;e->s.eType=ET_INVISIBLE;
        VectorSet(e->r.mins,-4,-4,-4);VectorSet(e->r.maxs,4,4,4);
        VectorCopy(g_entities[144].r.currentOrigin,e->r.currentOrigin);
        if(slot==142)e->r.currentOrigin[1]-=8192;
        e->r.contents=slot==141?CONTENTS_TRIGGER:(int)G_Cod1TriggerMultipleContents(flags);
        WorldBrush(slot,1);
        if(slot==141)G_Cod1PathTriggerProjectedBorn(e,&ref,5);
        else G_Cod1PathTriggerMultipleBorn(e,&ref);
        assert(cod1PathEntities[slot].birth==3&&cod1PathEntities[slot].present);
        Cod1ContactOutcome(&ref,1);
    }
    assert(!cod1ContactMap.pending&&!cod1ContactMap.failed);
}
void contactSetup(void){
    assert(level.spawning&&!level.numSpawnVars);
    g_cod1MapEntities=qtrue;
    if(!checkContacts){
        Cod1ContactBeginMap();Cod1ContactSealMap(0,1);assert(cod1ContactMap.sealed);
        return;
    }
    WorldStage(g_entities,sizeof(g_entities[0]),level.num_entities);
    for(int f=1;f<=7;f++){
        Cod1ContactBeginMap();
        spawnFields(f==1?"trigger_unhandled":f==2?"trigger_friendlychain":f==3?"trigger_damage":"script_model",f==2);
        if(f>=4)level.numSpawnVars=1;
        if(f==6){level.numSpawnVars=2;level.spawnVars[1][0]="classname";}
        Cod1ContactRecord(f==7?2:1);Cod1ContactSealMap(f==5?2:1,f!=4);
        assert(!cod1ContactMap.sealed);
    }
    Cod1ContactBeginMap();
    modelBirth(1,139,"script_vehicle_collmap",0);
    modelBirth(2,140,"trigger_friendlychain",0);
    modelBirth(3,141,"trigger_damage",0);
    modelBirth(4,142,"trigger_multiple",15);
    modelBirth(5,143,"trigger_multiple",8);
    Cod1ContactSealMap(5,1);
    assert(cod1ContactMap.sealed&&cod1ContactMap.matched==5&&!cod1ContactMap.failed);
    level.numSpawnVars=0;memset(level.spawnVars,0,sizeof(level.spawnVars));
}
void contactIdle(void){
    assert(!cod1ContactWorld.busy&&!cod1ContactWorld.pending&&cod1ContactMap.sealed);
}
void contactClose(void){
    contactIdle();
    if(!checkContacts)return;
    for(int i=139;i<=143;i++){
        if(g_entities[i].r.linked)WorldBrush(i,0);
        memset(&g_entities[i],0,sizeof(g_entities[i]));
        memset(&cod1PathEntities[i],0,sizeof(cod1PathEntities[i]));
    }
}
void beginRow(cod1ActorLease_t lease){
    memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));
    memset(cod1ActorDeletes,0,sizeof(cod1ActorDeletes));
    cod1ActorPrefix.epoch=lease.entity.epoch;cod1ActorPrefix.receipt=37;
    cod1ActorPrefixBusy=cod1ActorPrefix.enabled=cod1ActorPrefix.declarationsReady=cod1ActorPrefix.sealed=1;
    cod1ActorPrepassRecords.complete=cod1ActorPrefix.runAttempted=cod1ActorPrefix.placedRows=1;
    cod1ActorBootstrapRow_t*row=cod1ActorPrefix.rows;
    row->accounted=row->startupConsumed=row->placedInitAttempted=1;
    row->entryStatus=GSC_ENTITY_ENTRY_RETURNED;row->stage=COD1_ACTOR_ENTRY_ENTERED;
    row->entity=lease.entity;row->lease=lease;
}
void endRow(void){
    cod1ActorPrefixBusy=0;
    memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));cod1ActorPrepassRecords.complete=0;
    g_cod1MapEntities=qfalse;
}
void publishRow(void){
    cod1ActorPrefixBusy=0;
    cod1ActorPrefix.selected=cod1ActorPrefix.runComplete=1;
}
void retireRow(int yes){cod1ActorPrefix.rows->retired=yes;}
/* Allocate the test solid outside the five inline map declarations. */
void PointBlocker(int active){
 gentity_t*e=g_entities+138;
 assert(!e->r.linked&&!!e->inuse==!active);
 memset(e,0,sizeof(*e));
 if(active){e->inuse=qtrue;e->s.number=138;e->classname="test_solid";}
}
