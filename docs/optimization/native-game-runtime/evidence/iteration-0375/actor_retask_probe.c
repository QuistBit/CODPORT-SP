/* Actual GAME registry, predictor publication, retask proposal, map hint
 * owner and arc solver. Engine reply and outer lifecycle are bounded controls. */
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_actor_grenade.h"
#include "g_cod1_native_grenade.h"
#include "bg_cod1_weapondef.h"
#include "gsc_host/g_cod1_actor_grenade_arc.h"
#include <assert.h>

gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
level_locals_t level;
vmCvar_t g_gametype,g_gravity;
static qboolean g_cod1MapEntities;
static uint64_t cod1EntityEpoch,cod1ActorEngineSceneBusyEpoch;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityReady,cod1EntityActive;
static cod1ActorWeaponFieldHost_t cod1ActorWeaponFields;
static uint64_t cod1ActorWeaponFieldsEpoch;
static int NativeGrenadePredict(const GscEntityRef *,qboolean,cod1NativeGrenadeForecast_t *);

#include "actor_retask_bodies.inc"
#include "g_cod1_grenade_hints.inc"

enum {
    DIRECT, LIVE_ENEMY, OUTSIDE_XY, Z_NOT_RADIUS, TEAM_MISMATCH, UNPUBLISHED,
    REAL_ZERO_FORECAST, FALLBACK_TARGET, FALLBACK_SECOND, OUT_OF_HINTS,
    SORT_REENTERED, FORECAST_REPLACED, LAUNCHER_REPLACED, MISSILE_REPLACED, CASE_COUNT
};

static const GscEntityRef actor={5,MAX_CLIENTS+13,11},missile={5,MAX_CLIENTS+21,23},launcher={5,1,25},enemy={5,2,27};
static vec3_t forecastOrigin={101,6,20};
static const vec3_t hintA={77,6,58},hintB={111,14,55};
static const vec3_t launchExpected={69,6,80},aimExpected={36,21,40.25f};
static const cod1ActorGrenadeRetaskPlan_t sentinel={{-1,-2,-3},{-4,-5,-6},{-7,-8,-9}};
static int scenario,forecastCalls,sights,traces,forceSortAt;
static vec3_t terminalTargets[3];

void QDECL G_Error(const char *msg,...) { (void)msg; assert(0); }
unsigned CW_RegistryRevision(void) { assert(0);return 0; }
int G_Cod1EntityStorageProtected(const void *p,size_t size) {
    return NativeGrenadeOverlap(p,size,cod1Actors,sizeof(cod1Actors)) ||
        NativeGrenadeOverlap(p,size,nativeGrenadeForecasts,sizeof(nativeGrenadeForecasts));
}
void G_FreeEntity(gentity_t *entity) { entity->inuse=qfalse; }

static void SetEntity(const GscEntityRef *ref,int type,float x,float y,float z) {
    gentity_t *entity=g_entities+ref->slot;
    cod1EntityGeneration[ref->slot]=ref->generation;
    entity->inuse=qtrue;entity->s.number=ref->slot;entity->s.eType=type;
    VectorSet(entity->r.currentOrigin,x,y,z);
}
static void RegisterSentient(unsigned index,const GscEntityRef *ref,unsigned kind,unsigned pool,unsigned team) {
    cod1SentientRecord_t *sentient=cod1Sentients+index;
    sentient->owner=*ref;sentient->serial=101+index;
    sentient->kind=kind;sentient->actorIndex=pool;sentient->defaults.team=team;
    cod1SentientByEntity[ref->slot]=index+1;
}

static void Setup(int test) {
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));
    memset(cod1ActorByEntity,0,sizeof(cod1ActorByEntity));memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
    memset(cod1EntityRetired,0,sizeof(cod1EntityRetired));
    cod1EntityReady=cod1EntityActive=1;cod1EntityEpoch=actor.epoch;cod1ActorEngineSceneBusyEpoch=0;
    g_cod1MapEntities=qtrue;g_gametype.integer=GT_SINGLE_PLAYER;g_gravity.value=800;
    level.num_entities=missile.slot+2;level.time=550;
    scenario=test;forecastCalls=sights=traces=forceSortAt=0;
    memset(terminalTargets,0,sizeof(terminalTargets));
    VectorSet(forecastOrigin,101,6,20);
    SetEntity(&actor,ET_GENERAL,5,6,7);
    SetEntity(&launcher,ET_PLAYER,25,26,27);
    SetEntity(&enemy,ET_PLAYER,60,6,7);
    SetEntity(&missile,ET_MISSILE,100,6,20);
    g_entities[missile.slot].parent=g_entities+launcher.slot;
    g_entities[missile.slot].r.ownerNum=launcher.slot;
    NativeGrenadeRegister(&missile);
    NativeGrenadeRecordLauncher(&missile,&launcher);
    RegisterSentient(0,&actor,COD1_ACTOR_LEASE_ACTOR,0,2);
    RegisterSentient(1,&launcher,COD1_ACTOR_LEASE_PLAYER,COD1_ACTOR_NO_INDEX,1);
    RegisterSentient(2,&enemy,COD1_ACTOR_LEASE_PLAYER,COD1_ACTOR_NO_INDEX,1);
    cod1Actors[0].owner=actor;cod1Actors[0].sentientIndex=0;
    cod1Actors[0].serial=cod1Sentients[0].serial;
    cod1Actors[0].alive=cod1Actors[0].nativeDataInitialized=1;
    cod1ActorByEntity[actor.slot]=1;
    cod1Sentients[0].enemyKnown=1;
    cod1Actors[0].grenade1164=missile;
    cod1Actors[0].nativeInteraction1170=1;
    g_entities[missile.slot].nextthink=775;
    level.spawning=qtrue;Cod1GrenadeHintsBegin();
}

static void AddHint(const vec3_t hint,unsigned i) {
    GscEntityRef ref={actor.epoch,missile.slot+1,i+101};
    SetEntity(&ref,ET_GENERAL,hint[0],hint[1],hint[2]);
    assert(Cod1GrenadeHintSpawn(g_entities+ref.slot));
}
static void FinishHints(void) { level.spawning=qfalse;Cod1GrenadeHintsFinish(); }

static int NativeGrenadePredict(const GscEntityRef *ref,qboolean bounce,cod1NativeGrenadeForecast_t *out) {
    assert(bounce && ActorRefEqual(ref,&missile));
    ++forecastCalls;
    VectorCopy(forecastOrigin,out->origin);
    out->returnTime=750;out->sampleTime=700;
    return 1;
}

int trap_Cod1SpatialBoxSight(const cod1SpatialTraceQuery_t *query,int *blocked) {
    assert(query->version==COD1_SPATIAL_VERSION && query->bytes==sizeof(*query));
    assert(query->contentsMask==COD1_ACTOR_GRENADE_MASK);
    assert(query->passEntity[0]==actor.slot && query->passEntity[1]==ENTITYNUM_NONE);
    ++sights;
    if (scenario==FORECAST_REPLACED)++NativeGrenadeForecastOwner(&missile)->forecast.returnTime;
    if (scenario==LAUNCHER_REPLACED)++cod1EntityGeneration[launcher.slot];
    if (scenario==MISSILE_REPLACED)++cod1EntityGeneration[missile.slot];
    *blocked=0;
    return COD1_SPATIAL_OK;
}

int trap_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t *query,trace_t *result) {
    int block=0;
    assert(query->contentsMask==COD1_ACTOR_GRENADE_MASK);
    assert(query->passEntity[0]==actor.slot && query->passEntity[1]==ENTITYNUM_NONE);
    assert(traces<3);
    VectorCopy(query->end,terminalTargets[traces]);++traces;
    switch(scenario) {
    case FALLBACK_TARGET:case SORT_REENTERED:block=traces==1;break;
    case FALLBACK_SECOND:block=traces<3;break;
    case OUT_OF_HINTS:block=1;break;
    }
    if (forceSortAt==traces) {
        cod1GrenadeHintView_t changed;
        assert(G_Cod1GrenadeHintOrderByDistance(hintB,&changed));
    }
    memset(result,0,sizeof(*result));
    result->fraction=block?0.35f:1.0f;
    result->entityNum=block?(int)enemy.slot:ENTITYNUM_NONE;
    return COD1_SPATIAL_OK;
}

static void RunCase(int test) {
    cod1NativeGrenadeForecast_t published;
    cod1ActorGrenadeRetaskPlan_t plan=sentinel;
    cod1GrenadeHintView_t before,after;
    cod1ActorGrenadeResult_t status,expect=COD1_ACTOR_GRENADE_READY;
    vec3_t v;
    Setup(test);
    switch (test) {
    case LIVE_ENEMY:cod1Sentients[0].enemy=enemy;break;
    case OUTSIDE_XY:forecastOrigin[0]=102;expect=COD1_ACTOR_GRENADE_UNDEFINED;break;
    case Z_NOT_RADIUS:g_entities[actor.slot].r.currentOrigin[2]=907;break;
    case TEAM_MISMATCH:cod1Sentients[1].defaults.team=2;expect=COD1_ACTOR_GRENADE_UNDEFINED;break;
    case UNPUBLISHED:expect=COD1_ACTOR_GRENADE_UNAVAILABLE;break;
    case REAL_ZERO_FORECAST:VectorClear(forecastOrigin);break;
    case FALLBACK_TARGET:case FALLBACK_SECOND:case SORT_REENTERED:
        AddHint(hintB,0);AddHint(hintA,1);
        if (test==SORT_REENTERED){forceSortAt=2;expect=COD1_ACTOR_GRENADE_UNAVAILABLE;}
        break;
    case OUT_OF_HINTS:expect=COD1_ACTOR_GRENADE_UNDEFINED;break;
    case FORECAST_REPLACED:case LAUNCHER_REPLACED:case MISSILE_REPLACED:expect=COD1_ACTOR_GRENADE_UNAVAILABLE;break;
    }
    FinishHints();
    assert(G_Cod1GrenadeHintView(&before));
    if (test!=UNPUBLISHED)
        assert(G_Cod1NativeGrenadeCachedForecast(&missile,&published));
    status=G_Cod1ActorGrenadePlanRetask(&actor,&missile,&plan);
    assert(status==expect);
    assert(ActorRefEqual(&cod1Actors[0].grenade1164,&missile) && cod1Actors[0].nativeInteraction1170==1);
    assert(!cod1Actors[0].grenadePreparation.busy && !cod1Actors[0].grenadePreparation.mode);
    assert(g_entities[missile.slot].nextthink==775);
    assert(forecastCalls==(test!=UNPUBLISHED));
    if (status!=COD1_ACTOR_GRENADE_READY)
        assert(!memcmp(&plan,&sentinel,sizeof(plan)));
    if (test==DIRECT || test==Z_NOT_RADIUS) {
        assert(plan.pickup[0]==69 && plan.pickup[1]==6 && plan.pickup[2]==20);
        assert(VectorCompare(plan.launch,launchExpected)&&VectorCompare(terminalTargets[0],aimExpected));
        assert(traces==1 && G_Cod1GrenadeHintViewCurrent(&before));
    }
    if (test==LIVE_ENEMY) {
        assert(plan.pickup[0]==133 && plan.pickup[1]==6 && plan.pickup[2]==20);
        assert(plan.launch[0]==133 && plan.launch[2]==80 && terminalTargets[0][0]==52);
    }
    if (test==OUTSIDE_XY || test==TEAM_MISMATCH || test==UNPUBLISHED)
        assert(!sights&&!traces&&G_Cod1GrenadeHintViewCurrent(&before));
    if (test==FALLBACK_TARGET || test==FALLBACK_SECOND) {
        const float *target=test==FALLBACK_SECOND?hintB:hintA;
        assert(traces==(test==FALLBACK_SECOND?3:2) && VectorCompare(terminalTargets[1],hintA));
        assert(C1AG_Select(COD1_ARC_MIN_TIME,launchExpected,target,g_gravity.value,v));
        assert(VectorCompare(plan.launch,launchExpected)&&VectorCompare(plan.velocity,v));
        assert(!G_Cod1GrenadeHintViewCurrent(&before)&&G_Cod1GrenadeHintView(&after));
        assert(G_Cod1GrenadeHintRead(&after,0,v)&&VectorCompare(v,hintA));
        assert(G_Cod1GrenadeHintRead(&after,1,v)&&VectorCompare(v,hintB));
    }
    if (test==SORT_REENTERED)
        assert(traces==2 && !G_Cod1GrenadeHintViewCurrent(&before));
    if (test==FORECAST_REPLACED || test==LAUNCHER_REPLACED || test==MISSILE_REPLACED)
        assert(sights==1&&traces==0);
    printf("ACTOR_RETASK case=%d status=%d forecast=%d sight=%d trace=%d\n",test,status,forecastCalls,sights,traces);
    if (status==COD1_ACTOR_GRENADE_READY)
        printf("RETASK_VECTOR case=%d %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g %.9g\n",test,
            plan.pickup[0],plan.pickup[1],plan.pickup[2],plan.launch[0],plan.launch[1],plan.launch[2],
            plan.velocity[0],plan.velocity[1],plan.velocity[2]);
}

static void SortMatrix(void) {
    int i,count;
    vec3_t center,hint;
    cod1GrenadeHintView_t view;
    while(scanf("%d %f %f %f",&count,center,center+1,center+2)==4) {
        assert(count>=0&&count<=128);
        Setup(-1);
        for(i=0;i<count;++i){
            assert(scanf("%f %f %f",hint,hint+1,hint+2)==3);
            AddHint(hint,i);
        }
        FinishHints();
        assert(G_Cod1GrenadeHintOrderByDistance(center,&view));
        printf("%d",count);
        for(i=0;i<count;++i){
            assert(G_Cod1GrenadeHintRead(&view,i,hint));
            printf(" %.9g %.9g %.9g",hint[0],hint[1],hint[2]);
        }
        putchar('\n');
    }
}

int main(int argc,char **argv) {
    int i;
    setvbuf(stdout,NULL,_IONBF,0);
    if (argc==2&&!strcmp(argv[1],"--hints")){
        SortMatrix();
        return 0;
    }
    for(i=0;i<CASE_COUNT;++i)RunCase(i);
    printf("PASS native Actor retask cases=%d\n",CASE_COUNT);
    return 0;
}
