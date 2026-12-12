#define COD1_GSC_TEST_WIP 1
#define COD1_DIRECT_FOG_WIP 1
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_actor_teleport.h"
#include "bg_cod1_direct_fog.h"

#define CHECK(test) do { if (!(test)) { fprintf(stderr,"teleport:%d: %s\n",__LINE__,#test); return 1; } } while (0)
gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
level_locals_t level;
vmCvar_t g_gametype;
static qboolean g_cod1MapEntities;
static uint64_t cod1EntityEpoch,cod1ActorEngineSceneBusyEpoch;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityReady,cod1EntityActive;
static int queries, seeingGoal, seeingActor, retireTrace, live;
static float samples[22][3];
static float expectedEye[3];
static const char *fogConfig;
static const GscEntityRef receiver={9,MAX_CLIENTS+3,11}, viewer={9,0,3};
static const vec3_t initial={5,6,7};

#include "actor_teleport_bodies.inc"

gentity_t *G_Cod1CompletedLocalPlayer(void) {
    return g_entities[viewer.slot].client == g_clients && g_clients[0].pers.connected == CON_CONNECTED ?
        g_entities + viewer.slot : NULL;
}

qboolean G_Cod1DirectFogVisibility(cod1DirectFogVisibility_t *out) {
    return Cod1DirectFogVisibilityFromCache(fogConfig,out) ? qtrue : qfalse;
}

int trap_Cod1SpatialBoxSight(const cod1SpatialTraceQuery_t *query,int *blocked) {
    float x = query->end[0];
    if (queries >= 22 || query->version != COD1_SPATIAL_VERSION || query->bytes != sizeof(*query) ||
        query->contentsMask != 1 || query->passEntity[0] != viewer.slot ||
        query->passEntity[1] != receiver.slot || !VectorCompare(query->start,expectedEye) ||
        DotProduct(query->mins,query->mins) || DotProduct(query->maxs,query->maxs))
        return COD1_SPATIAL_INVALID;
    VectorCopy(query->end,samples[queries]);
    ++queries;
    *blocked = !(x > 20 ? seeingGoal : seeingActor);
    if (retireTrace == queries)
        ++cod1EntityGeneration[receiver.slot];
    return COD1_SPATIAL_OK;
}

#include "gsc_host/g_cod1_actor_teleport.inc"

static int current(void *opaque) { return opaque == &live && live; }

static void reset(void) {
    cod1ActorRecord_t *actor = cod1Actors;
    gentity_t *body = g_entities+receiver.slot;
    memset(g_entities,0,sizeof(g_entities)); memset(g_clients,0,sizeof(g_clients));
    memset(&level,0,sizeof(level));
    memset(cod1Actors,0,sizeof(cod1Actors)); memset(cod1Sentients,0,sizeof(cod1Sentients));
    memset(cod1ActorByEntity,0,sizeof(cod1ActorByEntity));
    memset(cod1SentientByEntity,0,sizeof(cod1SentientByEntity));
    cod1EntityActive=cod1EntityReady=1; cod1EntityEpoch=receiver.epoch;
    cod1ActorEngineSceneBusyEpoch=0;
    cod1EntityGeneration[receiver.slot]=receiver.generation;
    cod1EntityGeneration[viewer.slot]=viewer.generation;
    cod1ActorByEntity[receiver.slot]=1;cod1SentientByEntity[receiver.slot]=1;
    g_cod1MapEntities=qtrue;g_gametype.integer=GT_SINGLE_PLAYER;
    level.time=450;level.previousTime=400;level.framenum=9;
    level.maxclients=1;level.clients=g_clients;level.num_entities=receiver.slot+1;
    body->inuse=qtrue;body->s.number=receiver.slot;body->r.linked=qtrue;body->s.eFlags=0x100;
    body->s.pos.trType=TR_LINEAR; VectorSet(body->s.pos.trDelta,3,4,5);
    VectorCopy(initial,body->r.currentOrigin);
    VectorCopy(initial,body->s.pos.trBase);
    actor->owner=receiver;actor->sentientIndex=0;actor->serial=21;
    actor->alive=actor->nativeDataInitialized=actor->spatial.linked=1;
    actor->defaults.allocation.cell025c=1;actor->defaults.cell0774=4;
    actor->defaults.lifeWords[(0x278-0x26c)/4]=2;
    actor->defaults.lifeWords[(0x298-0x26c)/4]=3;
    actor->nativeData.entity.cell0010=32;
    actor->motion.velocity[0]=4;
    actor->nativeData.orientation.history[2]=31;
    cod1Sentients[0].owner=receiver;cod1Sentients[0].serial=21;
    cod1Sentients[0].actorIndex=0;cod1Sentients[0].kind=COD1_ACTOR_LEASE_ACTOR;
    cod1Sentients[0].observation54=7;cod1Sentients[0].observation58=1;
    cod1Sentients[0].nearestGraphReceipt=12;
    g_entities[0].inuse=qtrue;g_entities[0].s.number=0;
    g_entities[0].classname="player";g_entities[0].client=g_clients;
    g_clients[0].pers.connected=CON_CONNECTED;
    g_clients[0].ps.viewheight=61;
    VectorSet(g_entities[0].r.currentOrigin,20,30,19);
    VectorSet(expectedEye,20,30,80);
    queries=seeingGoal=seeingActor=retireTrace=0; live=1; fogConfig="";
}

static int invoke(float delta, const float *angles, int init) {
    vec3_t to = {initial[0]+delta,initial[1],initial[2]};
    return G_Cod1ActorTeleport(&receiver,to,angles,450,init,current,&live);
}

int main(void) {
    cod1ActorRecord_t *actor=cod1Actors;
    gentity_t *entity=g_entities+receiver.slot;
    unsigned char *path=(unsigned char *)actor->defaults.pathWords;
    const vec3_t angles={3,95,-7};

    reset();
    C1PFSetShort(path,0x380,2);C1PFSetWord(path,0x3d4,1);
    CHECK(invoke(10,NULL,0)==C1_TELEPORT_REFUSED && !queries);
    CHECK(VectorCompare(entity->r.currentOrigin,initial) && actor->defaults.cell0774==4);
    C1PFSetShort(path,0x380,-1);
    CHECK(invoke(10,NULL,0)==C1_TELEPORT_ACCEPTED && !queries);
    CHECK(entity->r.currentOrigin[0]==15 && entity->s.pos.trType==TR_STATIONARY &&
          DotProduct(entity->s.pos.trDelta,entity->s.pos.trDelta)==0 && actor->defaults.allocation.cell025c==7 &&
          actor->defaults.cell0774==0 && !cod1Sentients[0].observation58 &&
          cod1Sentients[0].observation54==7 && cod1Sentients[0].nearestGraphReceipt==12 &&
          actor->motion.velocity[0]==0 && actor->defaults.lifeWords[(0x278-0x26c)/4]==0 &&
          actor->defaults.lifeWords[(0x298-0x26c)/4]==0 && C1PFShort(path,0x380)==0);
    puts("ACTOR_TELEPORT near_signed_path_and_stationary_commit=1");

    reset(); seeingGoal=1;
    CHECK(invoke(129,NULL,0)==C1_TELEPORT_REFUSED && queries==1 &&
          VectorCompare(entity->r.currentOrigin,initial));
    reset(); seeingActor=1;
    CHECK(invoke(129,NULL,0)==C1_TELEPORT_REFUSED && queries==12 &&
          VectorCompare(entity->r.currentOrigin,initial));
    puts("ACTOR_TELEPORT goal_before_old_position_and_refusal_without_writes=1");

    reset();
    CHECK(invoke(128,NULL,0)==C1_TELEPORT_ACCEPTED && queries==22 &&
          entity->s.eFlags==0x100 && actor->nativeData.entity.cell0010==32);
    reset();
    CHECK(invoke(129,angles,0)==C1_TELEPORT_ACCEPTED && queries==22 &&
          entity->s.eFlags==(0x100^EF_TELEPORT_BIT) && actor->nativeData.entity.cell0010==40 &&
          VectorCompare(entity->r.currentAngles,angles) && VectorCompare(entity->s.apos.trBase,angles) &&
          actor->nativeData.orientation.history[2]==31 &&
          actor->nativeData.orientation.pitch==2.999267578125f &&
          actor->nativeData.orientation.lookYaw==94.998779296875f &&
          actor->nativeData.orientation.yawCopy==actor->nativeData.orientation.lookYaw);
    printf("ACTOR_TELEPORT original_sample_world_points");
    for (int i=0;i<11;++i)
        printf(" %.9g,%.9g,%.9g",samples[i][0],samples[i][1],samples[i][2]);
    puts("");

    reset(); seeingGoal=1; seeingActor=1;
    CHECK(invoke(400,angles,1)==C1_TELEPORT_ACCEPTED && !queries && entity->s.eFlags==0x100);
    reset();retireTrace=3;
    CHECK(invoke(129,NULL,0)==C1_TELEPORT_UNAVAILABLE && queries==3 &&
          VectorCompare(entity->r.currentOrigin,initial));
    puts("ACTOR_TELEPORT initialization_and_retirement_fence=1");

    reset();
    fogConfig="C1DFOG1 0 2 1 0 0 0 0";
    CHECK(invoke(129,NULL,0)==C1_TELEPORT_ACCEPTED && !queries);
    puts("ACTOR_TELEPORT retained_fog_range=1");
    return 0;
}
