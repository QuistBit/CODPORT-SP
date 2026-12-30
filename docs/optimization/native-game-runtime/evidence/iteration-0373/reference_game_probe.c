/* Actual GAME field, registry lease, and allocation predicates. */
#include "g_local.h"
#include <assert.h>

gentity_t g_entities[MAX_GENTITIES];
level_locals_t level;
vmCvar_t g_gametype;
static qboolean g_cod1MapEntities;
static uint64_t cod1EntityEpoch,cod1ActorEngineSceneBusyEpoch;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityReady,cod1EntityActive;

#include "reference_game_bodies.inc"

void QDECL Com_Printf(const char *msg,...) { (void)msg; assert(0); }
void QDECL Com_Error(int level,const char *error,...) { (void)level; (void)error; assert(0); }

enum {
    LIVE_MISSILE, LIVE_EVENT, EMPTY, TARGET_FREED, SLOT_REUSED, FOREIGN_MAP, OWNER_FREED,
    OWNER_REPLACED, SENTIENT_REPLACED, ACTOR_RETIRED, USE_DURING_LOAD, SCENE_BUSY,
    MODEL_BUSY, WRONG_FIELD, MISALIGNED_OUTPUT_OWNER, STALE_OBSERVATION,
    TIMED_CLEAR, OTHER_GENERATION_PRESERVED, CASE_COUNT
};

static const GscEntityRef actorRef={5,MAX_CLIENTS+1,19};
static const GscEntityRef grenadeRef={5,MAX_CLIENTS+2,23};

static void Reset(void) {
    cod1ActorRecord_t *actor=cod1Actors;
    cod1SentientRecord_t *sentient=cod1Sentients;
    gentity_t *entity=g_entities+actorRef.slot,*grenade=g_entities+grenadeRef.slot;

    memset(actor,0,sizeof(*actor));
    memset(sentient,0,sizeof(*sentient));
    memset(entity,0,sizeof(*entity));
    memset(grenade,0,sizeof(*grenade));
    memset(&level,0,sizeof(level));
    cod1EntityReady=cod1EntityActive=1;
    cod1EntityEpoch=actorRef.epoch;
    cod1ActorEngineSceneBusyEpoch=0;
    g_cod1MapEntities=qtrue;
    g_gametype.integer=GT_SINGLE_PLAYER;
    level.num_entities=grenadeRef.slot+1;
    cod1EntityGeneration[actorRef.slot]=actorRef.generation;
    cod1EntityGeneration[grenadeRef.slot]=grenadeRef.generation;
    entity->inuse=grenade->inuse=qtrue;
    entity->s.number=actorRef.slot;
    grenade->s.number=grenadeRef.slot;
    grenade->s.eType=ET_MISSILE;
    actor->owner=sentient->owner=actorRef;
    actor->serial=sentient->serial=113;
    sentient->kind=COD1_ACTOR_LEASE_ACTOR;
    cod1ActorByEntity[actorRef.slot]=cod1SentientByEntity[actorRef.slot]=1;
    actor->grenade1164=grenadeRef;
}

static void RunCase(int test) {
    GscEntityRef receiver=actorRef;
    const GscEntityRef sentinel={13,16,19},empty={0,0,0};
    GscEntityRef result=sentinel,*out=&result;
    char error[128]={0};
    const char *name="grenade";
    int valid=test==LIVE_MISSILE||test==LIVE_EVENT||test==EMPTY||
        test==TIMED_CLEAR||test==OTHER_GENERATION_PRESERVED;
    int undefined=test==EMPTY||test==TIMED_CLEAR;
    Reset();

    switch(test){
    case LIVE_EVENT:g_entities[grenadeRef.slot].s.eType=ET_GENERAL;break;
    case EMPTY:cod1Actors[0].grenade1164=empty;break;
    case TARGET_FREED:g_entities[grenadeRef.slot].inuse=qfalse;break;
    case SLOT_REUSED:++cod1EntityGeneration[grenadeRef.slot];break;
    case FOREIGN_MAP:++cod1Actors[0].grenade1164.epoch;break;
    case OWNER_FREED:g_entities[actorRef.slot].inuse=qfalse;break;
    case OWNER_REPLACED:++cod1EntityGeneration[actorRef.slot];break;
    case SENTIENT_REPLACED:++cod1Sentients[0].serial;break;
    case ACTOR_RETIRED:cod1Actors[0].activation=-1;break;
    case USE_DURING_LOAD:level.spawning=1;break;
    case SCENE_BUSY:cod1ActorEngineSceneBusyEpoch=actorRef.epoch;break;
    case MODEL_BUSY:cod1Actors[0].modelBusy=1;break;
    case WRONG_FIELD:name="grenadeammo";break;
    case MISALIGNED_OUTPUT_OWNER:out=&receiver;break;
    case STALE_OBSERVATION:cod1Actors[0].grenade1164.generation=0;break;
    case TIMED_CLEAR:assert(G_Cod1ActorGrenadeClearObserved(&grenadeRef));break;
    case OTHER_GENERATION_PRESERVED:
        ++cod1EntityGeneration[grenadeRef.slot];
        ++cod1Actors[0].grenade1164.generation;
        assert(!G_Cod1ActorGrenadeClearObserved(&grenadeRef));break;
    }
    assert(ActorScriptReadReference(NULL,&receiver,name,out,error,sizeof(error))==valid);
    assert(ActorRefEqual(&receiver,&actorRef));
    if(!valid)assert(ActorRefEqual(&result,&sentinel));
    if(undefined)assert(ActorRefEqual(&result,&empty));
    if(valid&&!undefined)assert(result.epoch==grenadeRef.epoch&&result.slot==grenadeRef.slot&&
        result.generation==grenadeRef.generation+(test==OTHER_GENERATION_PRESERVED));
    printf("ACTOR_REF_CASE case=%d valid=%d undefined=%d\n",test,valid,undefined);
}

int main(void) {
    int test;
    for(test=0;test<CASE_COUNT;++test)RunCase(test);
    printf("PASS GAME reference owner cases=%d\n",CASE_COUNT);
    return 0;
}
