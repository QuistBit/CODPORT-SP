#include "g_spawn.c"
#include <assert.h>
#include "sample.h"
char raw[1024][24];
int asset_for(int i){return i%resources;}
void choose_fields(GscSessionActorBootstrapHost*a){
    a->fields=Cod1CampaignFields();
    cod1ActorPrefixHost=*a;
}
void clip_current(void){++cod1ActorPrefixHost.map_certificate.receipt;}
int capture_map(char*error,size_t cap){
    int i,slot;
    g_cod1MapEntities=qtrue;level.spawning=qtrue;G_Cod1SpawnerMapBegin();
    memset(&cod1AiDomain,0,sizeof(cod1AiDomain));memset(cod1AiDomainSpawners,0,sizeof(cod1AiDomainSpawners));
    for(i=nentities-1;i>=0;i--){
        slot=firstslot+i;gentity_t*sp=g_entities+slot;
        sprintf(raw[slot],"actor_probe%02d",asset_for(i));sp->classname=raw[slot];
        if(slot==143)continue;
        sp->spawnflags=1;sp->count=3;
        level.numSpawnVars=1;level.numSpawnVarChars=0;
        level.spawnVars[0][0]=G_AddSpawnVarToken("count");level.spawnVars[0][1]=G_AddSpawnVarToken("3");
        assert(G_Cod1SpawnerIntake(sp));
        Cod1AiDomainSpawner*row=cod1AiDomainSpawners+cod1AiDomain.spawnerRows++;
        assert(G_Cod1EntityCapture(sp,&row->entity));
        row->intake=G_Cod1SpawnerIntakeIdentity(&row->entity);assert(row->intake);
    }
    level.spawning=qfalse;level.numSpawnVars=level.numSpawnVarChars=0;
    level.spawnVars[0][0]=level.spawnVars[0][1]=NULL;
    return cod1AiDomain.spawnerRows+1==nentities;
}
int start_hooks(const GscActorBootstrapServices*svc,unsigned*count,char*error,size_t cap){
    return Cod1ActorHookStart(svc,count,error,cap);
}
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
    assert(count==nentities-1+resources&&cod1ActorPrefixBusy);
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
/* Actual BSP constructor. Its two engine calls are supplied by probe.c. */
void bind_brush(gentity_t *e){
    int prev=level.spawning;
    level.spawning=qtrue;SP_cod1_script_brushmodel(e);level.spawning=prev;
    assert(cod1PathEntities[e->s.number].present);
}
void alter_brush(int mode){
    C1PathEntityRecord *r=cod1PathEntities+155;
    switch(mode){
        case 1:r->present=0;break;
        case 2:r->kind=2;break;
        case 3:r->birth=4;break;
        case 4:r->projected=1;break;
        case 5:assert(r->entity.generation>1);--r->entity.generation;break;
        case 6:++r->entity.epoch;break;
        case 7:++r->entity.slot;break;
        case 8:++r->model;break;
        case 9:r->modelName[1]='9';break;
        case 10:++r->spawnflags;break;
        case 11:r->flags^=0x3000u;break;
        default:abort();
    }
}
GscStringCastValue *path_alias(void){return (GscStringCastValue*)(cod1PathEntities+155);}
