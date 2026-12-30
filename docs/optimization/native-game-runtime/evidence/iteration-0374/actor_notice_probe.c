/* Actual GAME observation functions and real GSC VM/Session.
 * The forecast's geometry, outer clock and registry population are controls. */
#define COD1_GSC_TEST_WIP 1
#include "g_local.h"
#include "g_cod1_actor_grenade.h"
#include "g_cod1_native_grenade.h"
#include "g_cod1_gsc_event_payload.h"
#include "g_cod1_gsc_test.h"
#include "g_cod1_item_lifecycle.h"
#include "g_cod1_player_lifetime.h"
#include "g_cod1_vehicle.h"
#include "cod1_gsc/gsc_session.h"
#include <assert.h>

gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
level_locals_t level;
vmCvar_t g_gametype;
static qboolean g_cod1MapEntities;
static uint64_t cod1EntityEpoch,cod1ActorEngineSceneBusyEpoch;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityReady,cod1EntityActive;
static GscSession *gscTestSession;
static uint64_t gscTestId,gscTestActorPrefixEpoch;
static int gscTestBusy,gscTestCompleted,gscTestStopRequested;
static int NativeGrenadePredict(const GscEntityRef *,qboolean,cod1NativeGrenadeForecast_t *);
static void GscTestDrop(void);

#include "actor_notice_bodies.inc"

void QDECL Com_Printf(const char *msg,...) { (void)msg; assert(0); }
void QDECL Com_Error(int code,const char *msg,...) { (void)code; (void)msg; assert(0); }
void QDECL G_Printf(const char *msg,...) { (void)msg; assert(0); }
int G_Cod1GscNativeCampaignActive(void) { return 1; }
static void GscTestDrop(void) { assert(0); }

enum {
    TIMER, ROSTER, ZERO_EQUAL, HALF_INCLUDED, HALF_EXCLUDED, OCCUPIED, VERTICAL_OUT,
    BLAST_EDGE, WALL, FRIENDLY, FRIENDLY_BLOCKED, WRONG_CLOCK, MISSILE_RETIRED,
    ACTOR_REPLACED, FINAL_FREE, EXACT_REPLACEMENT, NEXT_EVENT, LAUNCHER_MISMATCH, CASE_COUNT
};

static const GscEntityRef actorRefs[]={
    {5,MAX_CLIENTS+13,11},{5,MAX_CLIENTS+8,12},{5,MAX_CLIENTS+17,13},
    {5,MAX_CLIENTS+4,14},{5,MAX_CLIENTS+2,15}
};
static const GscEntityRef grenade={5,MAX_CLIENTS+21,23},other={5,MAX_CLIENTS+22,24},launcher={5,1,25};
static const GscEntityRef empty={0,0,0};
static int scenario, draws, sights, estimates, notifySeen, reports, guardRefused, shaft[COD1_ACTOR_CAPACITY];
static uint32_t randomDraw;
static vec3_t estimate={100,50,12};

qboolean G_Cod1RngDraw15(uint32_t *out) { ++draws;*out=randomDraw;return qtrue; }
int G_Cod1EntityStorageProtected(const void *p,size_t bytes) { return G_Cod1NativeGrenadeStorageProtected(p,bytes); }
int G_Cod1VehicleFreePhase(const GscEntityRef *ref,int phase) {
    assert(G_Cod1EntitySameAllocation(ref)==(phase!=3));return 1;
}
void G_Cod1PlayerLifetimeRetire(gentity_t *entity) { assert(entity==g_entities+grenade.slot); }
int G_Cod1EntityLinksBeforeFree(const GscEntityRef *ref) { return G_Cod1EntitySameAllocation(ref); }
int G_Cod1ItemLifecyclePreparedFreeGuard(const GscEntityRef *ref) { return G_Cod1EntitySameAllocation(ref); }
int G_Cod1EntityFree(const GscEntityRef *ref) { return G_Cod1EntitySameAllocation(ref); }
int G_Cod1LoopSoundBeforeFree(const GscEntityRef *ref) { return G_Cod1EntitySameAllocation(ref); }
int G_Cod1LoopFxBeforeFree(const GscEntityRef *ref) { return G_Cod1EntitySameAllocation(ref); }
void G_Cod1LoopFxAfterFree(const GscEntityRef *ref) { assert(!NativeGrenadeForecastOwner(ref)); }
void trap_UnlinkEntity(gentity_t *entity) { entity->r.linked=qfalse; }

static void SetEntity(const GscEntityRef *ref,int type,float x,float y,float z) {
    gentity_t *entity=g_entities+ref->slot;
    cod1EntityGeneration[ref->slot]=ref->generation;
    entity->inuse=qtrue;entity->s.number=ref->slot;entity->s.eType=type;
    VectorSet(entity->r.currentOrigin,x,y,z);
}
static void RegisterActor(unsigned index,int team,float x,float y,float z) {
    const GscEntityRef *ref=actorRefs+index;
    cod1ActorRecord_t *actor=cod1Actors+index;
    cod1SentientRecord_t *sentient=cod1Sentients+index;

    SetEntity(ref,ET_GENERAL,x,y,z);
    actor->owner=sentient->owner=*ref;
    actor->serial=sentient->serial=101+index;
    actor->sentientIndex=index;
    actor->activation=sentient->activation=0;
    actor->defaults.allocation.grenadeawareness=0.5f;
    sentient->kind=COD1_ACTOR_LEASE_ACTOR;sentient->actorIndex=index;sentient->defaults.team=team;
    cod1ActorByEntity[ref->slot]=cod1SentientByEntity[ref->slot]=index+1;
}

static void Setup(int test) {
    unsigned i;
    cod1SentientRecord_t *team=cod1Sentients+8;
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    memset(cod1Actors,0,sizeof(cod1Actors));memset(cod1Sentients,0,sizeof(cod1Sentients));
    memset(cod1ActorByEntity,0,sizeof(cod1ActorByEntity));memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
    memset(cod1EntityRetired,0,sizeof(cod1EntityRetired));
    for (i=0;i<COD1_ACTOR_CAPACITY;++i)cod1Actors[i].activation=-1;
    cod1EntityReady=cod1EntityActive=1;cod1EntityEpoch=grenade.epoch;cod1ActorEngineSceneBusyEpoch=0;
    g_cod1MapEntities=qtrue;g_gametype.integer=GT_SINGLE_PLAYER;
    level.num_entities=other.slot+1;level.time=500;
    gscTestActorPrefixEpoch=grenade.epoch;
    scenario=test;randomDraw=100;
    draws=sights=estimates=notifySeen=reports=guardRefused=0;
    SetEntity(&grenade,ET_MISSILE,100,50,12);
    SetEntity(&other,ET_MISSILE,99,51,13);
    SetEntity(&launcher,ET_PLAYER,100,50,12);
    g_entities[grenade.slot].splashRadius=100;
    g_entities[grenade.slot].parent=g_entities+launcher.slot;
    g_entities[grenade.slot].r.ownerNum=launcher.slot;
    NativeGrenadeRegister(&grenade);NativeGrenadeRegister(&other);
    NativeGrenadeRecordLauncher(&grenade,&launcher);
    NativeGrenadeRecordLauncher(&other,&launcher);
    team->owner=launcher;team->serial=500;team->activation=0;
    team->actorIndex=COD1_ACTOR_NO_INDEX;team->kind=COD1_ACTOR_LEASE_PLAYER;team->defaults.team=1;
    cod1SentientByEntity[launcher.slot]=9;
    RegisterActor(0,2,100,50,12);
}

static int NativeGrenadePredict(const GscEntityRef *ref,qboolean bounce,cod1NativeGrenadeForecast_t *out) {
    assert(bounce && ActorRefEqual(ref,&grenade));
    assert(NativeGrenadeForecastOwner(ref)->calculating && NativeGrenadeForecastOwner(ref)->noticing);
    if (scenario==FRIENDLY || scenario==FRIENDLY_BLOCKED)assert(notifySeen==1);
    ++estimates;
    if (scenario==MISSILE_RETIRED) {
        G_FreeEntity(g_entities+ref->slot);
        assert(ActorRefEqual(&cod1Actors[0].grenade1164,&empty));
    }
    if (scenario==NEXT_EVENT) {
        guardRefused+=!G_Cod1NativeGrenadeNotifyObservers(ref);
        assert(guardRefused==1);
    }
    VectorCopy(estimate,out->origin);
    out->returnTime=750;out->sampleTime=700;
    return 1;
}

int trap_Cod1SpatialBoxSight(const cod1SpatialTraceQuery_t *query,int *blocked) {
    const gentity_t *entity=g_entities+query->passEntity[0];
    const vec3_t zero={0};
    assert(query->version==COD1_SPATIAL_VERSION && query->bytes==sizeof(*query));
    assert(query->contentsMask==0x11 && query->passEntity[1]==ENTITYNUM_NONE);
    assert(query->start[0]==estimate[0] && query->start[1]==estimate[1] && query->start[2]==estimate[2]+36);
    assert(query->end[0]==entity->r.currentOrigin[0] && query->end[1]==entity->r.currentOrigin[1] &&
        query->end[2]==entity->r.currentOrigin[2]+36);
    assert(VectorCompare(query->mins,zero)&&VectorCompare(query->maxs,zero));
    assert(sights<COD1_ACTOR_CAPACITY);
    shaft[sights++]=query->passEntity[0];
    if (scenario==ACTOR_REPLACED) {
        ++cod1EntityGeneration[actorRefs[0].slot];
        cod1Actors[0].grenade1164=other;
    }
    *blocked=scenario==WALL || scenario==FRIENDLY_BLOCKED;
    return COD1_SPATIAL_OK;
}

static const char script[]=
    "main(){e=getent(\"observer\",\"targetname\");e waittill(\"grenade danger\",bomb);"
    "if (bomb==getent(\"missile\",\"targetname\")) e setorigin((7,0,0));}";
static int ReadSource(void *user,const char *path,GscSessionSource *out,char *err,size_t cap) {
    (void)user;(void)path;(void)err;(void)cap;
    out->data=script;out->size=sizeof(script)-1;out->token=(void*)script;return 1;
}
static void ReleaseSource(void *user,const GscSessionSource *source) {
    (void)user;assert(source->token==(void*)script);
}
static int Fog(void *user,uint64_t id,int time,const GscFogEvent *fog) {
    (void)user;(void)id;(void)time;(void)fog;assert(0);return 0;
}
static int Lookup(void *user,const char *name,const char *key,GscEntityRef *out,int *found,char *err,size_t cap) {
    (void)user;(void)err;(void)cap;
    assert(!strcmp(key,"targetname"));
    *found=1;
    if (!strcmp(name,"observer"))*out=actorRefs[0];
    else if (!strcmp(name,"missile"))*out=grenade;
    else *found=0;
    return 1;
}
static int Validate(void *user,const GscEntityRef *ref) {
    (void)user;
    if (gscTestBusy && ActorRefEqual(ref,actorRefs)) {
        GscEntityRef value;
        assert(ActorScriptReadReference(NULL,ref,"grenade",&value,NULL,0));
        assert(ActorRefEqual(&value,&grenade) && estimates==0);
        notifySeen=1;
    }
    return G_Cod1EntitySameAllocation(ref);
}
static int SetOrigin(void *user,const GscEntityRef *ref,const float point[3],char *err,size_t cap) {
    (void)user;(void)err;(void)cap;
    assert(ActorRefEqual(ref,actorRefs) && point[0]==7 && point[1]==0 && point[2]==0);
    ++reports;return 1;
}

static void StartSession(int time) {
    GscSessionHost source={1,NULL,ReadSource,ReleaseSource,Fog};
    GscEntityHost entities={NULL,Lookup,SetOrigin,Validate};
    GscEntityAccessHost access={0};
    GscEntityControlHost controls={0};
    char error[GSC_SESSION_ERROR_CAP]={0};
    controls.setorigin=SetOrigin;
    gscTestSession=gsc_session_create_with_event_payloads(&source,&entities,&access,&controls,NULL,error,sizeof(error));
    if(!gscTestSession || !gsc_session_prepare_program(gscTestSession,"diagnostic/notice.gsc",1,&gscTestId,error,sizeof(error)) ||
       !gsc_session_prepare_runtime(gscTestSession,gscTestId,error,sizeof(error)) ||
       !gsc_session_start(gscTestSession,gscTestId,0,error,sizeof(error)) ||
       !gsc_session_advance(gscTestSession,gscTestId,time,error,sizeof(error))){
        fprintf(stderr,"Session setup: %s\n",error);abort();
    }
}

static void EndSession(int expectWake) {
    char error[GSC_SESSION_ERROR_CAP]={0};
    assert(!reports);
    if(!gsc_session_advance(gscTestSession,gscTestId,550,error,sizeof(error))){
        fprintf(stderr,"Session resume: %s\n",error);abort();
    }
    assert(reports==expectWake);
    assert(gsc_session_destroy(gscTestSession,error,sizeof(error)));
    gscTestSession=NULL;gscTestId=0;
}

static int Observes(unsigned n,const GscEntityRef *ref) {
    return ActorRefEqual(&cod1Actors[n].grenade1164,ref);
}

static void RunCase(int test) {
    GscEntityRef replacement=grenade,result;
    int success=test!=WRONG_CLOCK&&test!=MISSILE_RETIRED&&test!=ACTOR_REPLACED&&test!=LAUNCHER_MISMATCH;
    Setup(test);
    switch (test) {
    case TIMER:
        level.time=499;
        assert(G_Cod1NativeGrenadeNotifyObservers(&grenade)&&draws==0);
        level.time=500;
        break;
    case ROSTER:
        g_entities[grenade.slot].splashRadius=500;
        RegisterActor(1,3,612,50,12);RegisterActor(2,2,100,50,525);
        RegisterActor(3,3,105,50,24);cod1Actors[3].activation=-1;
        RegisterActor(4,4,103,54,12);
        break;
    case ZERO_EQUAL:cod1Actors[0].defaults.allocation.grenadeawareness=0;randomDraw=0;break;
    case HALF_INCLUDED:randomDraw=16383;break;
    case HALF_EXCLUDED:randomDraw=16384;break;
    case OCCUPIED:cod1Actors[0].grenade1164=other;break;
    case VERTICAL_OUT:g_entities[actorRefs[0].slot].r.currentOrigin[2]+=121;break;
    case BLAST_EDGE:g_entities[actorRefs[0].slot].r.currentOrigin[2]+=120;break;
    case FRIENDLY:case FRIENDLY_BLOCKED:case WRONG_CLOCK:
        cod1Sentients[0].defaults.team=1;
        StartSession(test==WRONG_CLOCK?499:500);
        break;
    case FINAL_FREE:
        RegisterActor(1,3,103,54,13);
        RegisterActor(2,2,100,52,13);cod1Actors[2].activation=-1;
        cod1Actors[2].grenade1164=grenade;
        RegisterActor(3,3,103,59,13);cod1Actors[3].grenade1164=other;
        break;
    case LAUNCHER_MISMATCH:g_entities[grenade.slot].parent=g_entities+actorRefs[0].slot;break;
    }
    assert(G_Cod1NativeGrenadeNotifyObservers(&grenade)==success);
    switch (test) {
    case TIMER:
        assert(draws==1 && sights==1 && Observes(0,&grenade));
        assert(G_Cod1NativeGrenadeNotifyObservers(&grenade)&&draws==1);
        break;
    case ROSTER:
        assert(draws==3 && estimates==1 && sights==3);
        assert(shaft[0]==actorRefs[0].slot&&shaft[1]==actorRefs[1].slot&&shaft[2]==actorRefs[4].slot);
        assert(Observes(0,&grenade)&&Observes(1,&grenade)&&Observes(2,&empty)&&Observes(3,&empty)&&Observes(4,&grenade));
        break;
    case ZERO_EQUAL:case HALF_INCLUDED:case BLAST_EDGE:
        assert(draws==1 && estimates==1 && sights==1 && Observes(0,&grenade));break;
    case HALF_EXCLUDED:
        assert(draws==1 && estimates==0 && sights==0 && Observes(0,&empty));break;
    case OCCUPIED:
        assert(draws==0 && estimates==0 && sights==0 && Observes(0,&other));break;
    case VERTICAL_OUT:
        assert(draws==1 && estimates==1 && sights==0 && Observes(0,&empty));break;
    case WALL:
        assert(draws==1 && estimates==1 && sights==1 && Observes(0,&empty));break;
    case FRIENDLY:case FRIENDLY_BLOCKED:
        assert(draws==1 && estimates==1 && sights==1 && notifySeen==1);
        assert(ActorScriptReadReference(NULL,actorRefs,"grenade",&result,NULL,0));
        assert(ActorRefEqual(&result,test==FRIENDLY?&grenade:&empty));
        EndSession(1);
        break;
    case WRONG_CLOCK:
        assert(draws==1 && !estimates && !sights && Observes(0,&empty));
        assert(!G_Cod1NativeGrenadeNotifyObservers(&grenade)&&draws==1);
        EndSession(0);
        break;
    case MISSILE_RETIRED:
        assert(draws==1 && estimates==1 && !sights && Observes(0,&empty));
        assert(!NativeGrenadeForecastOwner(&grenade));break;
    case ACTOR_REPLACED:
        assert(draws==1 && estimates==1 && sights==1 && Observes(0,&other));break;
    case FINAL_FREE:
        assert(draws==2 && Observes(0,&grenade)&&Observes(1,&grenade));
        cod1Actors[1].critical.stack[0]=5;
        assert(G_Cod1ActorGrenadeHasBounceObservers(&grenade));
        g_entities[grenade.slot].s.eType=ET_GENERAL;
        G_FreeEntity(g_entities+grenade.slot);
        assert(Observes(0,&empty)&&Observes(1,&empty)&&Observes(2,&grenade)&&Observes(3,&other));
        assert(!NativeGrenadeForecastOwner(&grenade)&&!G_Cod1EntitySameAllocation(&grenade));
        assert(ActorScriptReadReference(NULL,actorRefs,"grenade",&result,NULL,0)&&ActorRefEqual(&result,&empty));
        break;
    case EXACT_REPLACEMENT:
        assert(Observes(0,&grenade));
        ++replacement.generation;
        ++cod1EntityGeneration[grenade.slot];
        NativeGrenadeRegister(&replacement);
        assert(G_Cod1NativeGrenadeMarkObserved(&replacement));
        cod1Actors[0].grenade1164=replacement;
        G_Cod1NativeGrenadeBeforeFree(&grenade);
        assert(Observes(0,&replacement) && NativeGrenadeForecastOwner(&replacement)->mayHaveObservers);
        G_Cod1NativeGrenadeBeforeFree(&replacement);
        assert(Observes(0,&empty));
        break;
    case NEXT_EVENT:
        assert(guardRefused==1 && draws==1 && sights==1);
        RegisterActor(1,2,104,50,12);
        level.time=999;
        assert(G_Cod1NativeGrenadeNotifyObservers(&grenade)&&draws==1&&Observes(1,&empty));
        level.time=1000;
        assert(G_Cod1NativeGrenadeNotifyObservers(&grenade)&&draws==2&&estimates==1&&sights==2);
        assert(Observes(0,&grenade)&&Observes(1,&grenade));break;
    case LAUNCHER_MISMATCH:
        assert(!draws&&!estimates&&!sights&&Observes(0,&empty));break;
    }
    printf("ACTOR_NOTICE case=%d rng=%d forecast=%d sight=%d notify=%d report=%d\n",
           test,draws,estimates,sights,notifySeen,reports);
}

int main(void) {
    int test;
    setvbuf(stdout,NULL,_IONBF,0);
    for (test=0;test<CASE_COUNT;++test)RunCase(test);
    printf("PASS native Actor grenade notice cases=%d\n",CASE_COUNT);
    return 0;
}
