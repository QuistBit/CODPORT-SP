/* R84/R85 bounded engine host for script entity references and access.
 * References are copies of an epoch, slot and allocation generation, never
 * engine pointers. This is an internal restoration API, not retail VM ABI.
 * Transform reads copy the current engine pose of any live entity. Writes
 * are limited to nonsolid script_model/script_origin; model assignment is
 * limited to script_model. Brush pushing, actor movement and mission native sets
 * require their own confirmed contracts. */
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
#include "g_cod1_actor_storage_pages.h"
#endif
#include "../g_local.h"
#include "../g_cod1_entity_host.h"
#include "../g_cod1_gsc_test.h"
#include "../g_cod1_damage_source.h"
#include "../g_cod1_native_turret_events.h"
#include "../g_cod1_vehicle.h"
#include "../g_cod1_turret_factory.h"
#include "../g_cod1_player_lifetime.h"
#include "../g_cod1_path_entity_host.h"
#include "../g_cod1_node_host.h"
#include "../g_cod1_actor_thread_authority.h"
#include "../g_cod1_yaw_motion.h"
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
#include "../g_cod1_native_grenade.h"
#endif
#include "../bg_cod1_script_entity.h"
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <math.h>
#include "../bg_cod1_item_spawn.h"
#include "../bg_cod1_ammo_entity.h"
#include "../bg_cod1_ammo_registry.h" /* R207 source dependency; no gameplay admission. */
#include "../g_cod1_ammo_inventory.h"
#include "../g_cod1_item_lifecycle.h"
#include "../g_cod1_dropped_item.h"
#include "../g_cod1_grenade_player.h"

static uint64_t cod1EntityEpoch;
#include "g_cod1_anim_profile31.inc"
static uint32_t cod1ScriptReservation[MAX_GENTITIES];
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityReady, cod1EntityActive;
#include "g_cod1_damage_table.inc"
static int WeaponClassnamePrivate(const void*,size_t);
static int EntityLinkPrivate(const void*,size_t);
static void EntityLinksReset(void);
static void ModelPartReset(void);
static void EntityVisitBorn(const GscEntityRef*);
static void ScriptMotionRetireAllocation(const GscEntityRef*);
static int EntityLinksRetire(const GscEntityRef*,int);
static int ActorFactoryPrivate(const void*,size_t);
static void ActorFactoryReset(void);
static int ActorFactoryCompletedTarget(const cod1ActorLease_t*,uint64_t,uint64_t);
static uint64_t cod1ActorEngineSceneBusyEpoch;
/* R204 selected native-free fence. Ordinary free outside the synchronous
 * transaction retains its existing contract. Implemented with the host below. */
static int DeleteTransactionFreeGuard(const GscEntityRef *);
static void DeleteTransactionOwnerReset(void);
static int RuntimeActorDeletePrivate(const void*,size_t);
static int DeleteStoragePrivate(const void*,size_t);
static void RuntimeActorDeleteReset(void);
static int RuntimeActorDeleteEntry(const GscEntityRef*,const cod1ActorLease_t*);
static int RuntimeActorDeleteQuiesce(const GscEntityRef*,const cod1ActorLease_t*,int(*)(void*),void*);
static void StartOriginResourcesReset(void);
static void TurretReset(void);
static void TurretPlayerRetire(const GscEntityRef*);
static int TurretActorPublisherPrivate(const void *,size_t);
static int ActorUnmountedPublisherPrivate(const void *,size_t);
static int ActorUnmountedTagPrivate(const void *,size_t);
static void ActorUnmountedTagReset(void);
static void ActorUnmountedPublisherReset(void);
static void ActorUnmountedPublisherRetire(const GscEntityRef *);
static int TurretShotPrivate(const void *,size_t);
static void TurretShotReset(void);
static int TurretActorTagPrivate(const void *,size_t);
static void TurretActorTagReset(void);
static int ActorFacePrivate(const void *,size_t);
static void ActorFaceReset(void);
static int ActorScriptedPrivate(const void *,size_t);
static void ActorScriptedReset(void);
static int ActorFaceFramePrivate(const void *,size_t);
static void ActorFaceFrameReset(void);
static void ActorFaceFrameRetire(uint32_t,const GscEntityRef*);
static int ActorFaceClockSelected(unsigned);
static int ActorFacePoseRead(const GscEntityRef*,GscStringCastValue*,char*,size_t);
static int ActorFaceTagPrivate(const void *,size_t);
static void ActorFaceTagReset(void);
static void ActorFaceBonesRetire(unsigned index);
static int ActorGenericPrivate(const void *,size_t);
static void ActorGenericReset(void);
static int BodyAllocationHeld(const GscEntityRef*);
static int BodyAllocationRetire(const GscEntityRef*);
static int BodyAllocationDetach(const GscEntityRef*);
static int BodyMapClose(void);
static void ActorLocomotionReset(void);
static int ActorLocomotionPrivate(const void*,size_t);
static int FreshStoragePrivate(const void*,size_t);
static int ActorNormalPrivate(const void*,size_t);
static void ActorGenericRetire(uint32_t,const GscEntityRef*);
static int ActorGenericLookLoad(void);
static int ActorLookPrivate(const void *,size_t);
static void ActorLookReset(void);
static int ActorImmediatePrivate(const void *,size_t);
static int ActorStancePrivate(const void*,size_t);
static int ActorFloatPrivate(const void*,size_t);
static int MoveDeltaGamePrivate(const void*,size_t);
static void MoveDeltaBankReset(void);
#include "../cod1_gsc/stance-profile.h"
static void ActorImmediateReset(void);
static void TurretActorPublisherReset(void);
static void TurretActorPublisherRetire(const GscEntityRef *);
static int TurretActorPublish(const GscEntityRef *,int,int(*)(void*),void*);
static int TurretMountedPrivate(const void *,size_t);
static void TurretMountedReset(void);
static void TurretMountedRetire(const GscEntityRef *);
static int TurretFitPrivate(const void *,size_t);
static void TurretFitReset(void);
static void TurretFitRetire(const GscEntityRef *);
static int TurretAnimationPrivate(const void *,size_t);
static void TurretAnimationReset(void);
static void TurretAnimationRetire(const GscEntityRef *);
static int TurretMountPrivate(const void *,size_t);
static void TurretMountReset(void);
static void TurretMountFresh(uint32_t,uint64_t);
static void TurretMountRetire(const GscEntityRef *);
static int TurretStoragePrivate(const void *,size_t);

typedef struct {
    GscEntityRef entity;
    cod1AmmoSpawnModel_t model;
    int dobjPresent, dobjBusy;
    cod1DObjSummary_t dobjSummary;
    int nativeStatePresent, nativeStateBusy;
    cod1AmmoSpawnNativeState_t nativeState;
    int worldPresent, worldBusy;
    entityState_t worldPacket, stagedState;
    int stagedServerFlags;
    vec3_t stagedAngles;
} Cod1AmmoCandidate;
static Cod1AmmoCandidate cod1AmmoCandidates[MAX_GENTITIES];
static int cod1AmmoCandidateBusy, cod1AmmoCandidateCancelled;
static int AmmoDObjFreeOwner( const GscEntityRef *entity, int pending,
    char *error, size_t size );
static void AmmoNativeStateInvalidate( const GscEntityRef *entity );
static int AmmoWorldBodyCurrent( const GscEntityRef *entity );
static int AmmoWorldUnpublishOwner( const GscEntityRef *entity, int pending,
    char *error, size_t size );
static int AmmoWorldSceneCleanup( void );

static int AmmoCandidateOwned( const GscEntityRef *entity ) {
    const GscEntityRef *owner;
    if ( !entity || !entity->epoch || !entity->generation || entity->slot >= MAX_GENTITIES ) return 0;
    owner = &cod1AmmoCandidates[entity->slot].entity;
    return owner->epoch == entity->epoch && owner->slot == entity->slot &&
        owner->generation == entity->generation;
}

static void AmmoCandidateRetire( const GscEntityRef *entity ) {
    if ( AmmoCandidateOwned( entity ) )
        memset( &cod1AmmoCandidates[entity->slot], 0, sizeof( cod1AmmoCandidates[0] ) );
}

static int EntityDiagnosticsEnabled( void ) {
    int mode = G_Cod1GscFeature47(C1CP47_F_MODE);
    return mode == 1 || mode == 2 || mode == 3 || mode == 5 || mode == 6 || mode == 7 || mode == 8 || mode == 9 || mode == 10 || mode == 11 || mode == 12 || mode == 13 || mode == 15 || mode == 16 || mode == 17 || mode == 18 || (mode == 19 || mode == 20);
}

static void EntityError( char *error, size_t size, const char *text ) {
    if ( error && size ) {
        size_t n = strlen( text );
        if ( n >= size ) n = size - 1;
        memcpy( error, text, n );
        error[n] = '\0';
    }
}

#include "g_cod1_actor_registry.inc"
/* The benchmark observes the real publications in this translation
 * unit. It owns no gameplay handles, timers, callbacks or random state. */
#define C1_ACTOR_BENCH_EVENTS 1
enum { C1AB_CLAIM = 1, C1AB_ARRIVE, C1AB_HOLD };
typedef struct {
    uint64_t serial,coverGraph,leaderSerial,chainGraph,assignment;
    GscEntityRef owner,leader;
    unsigned cover,stage,lastHeld;
    unsigned destination,lastDestination,seen;
    int tick,routed,approached;
    vec3_t origin,goal;
} C1AB_Actor;
static struct {
    int active;
    unsigned shots,fireEvents,claims,arrivals,holds,switches;
    unsigned bound,pending,goals,routes,moved,arrived,changes;
    C1AB_Actor actor[COD1_ACTOR_CAPACITY];
} c1ab;

void G_Cod1ActorBenchmarkReset(int active) {
    if(active||c1ab.active)memset(&c1ab,0,sizeof(c1ab));
    c1ab.active=active;
}

static C1AB_Actor *C1AB_Row(const cod1ActorRecord_t *a) {
    unsigned index;
    C1AB_Actor *row;
    if(!a->serial||!G_Cod1EntitySameAllocation(&a->owner))return NULL;
    index=cod1ActorByEntity[a->owner.slot];
    if(!index||index>COD1_ACTOR_CAPACITY||cod1Actors+index-1!=a)return NULL;
    row=c1ab.actor+index-1;
    if(row->serial!=a->serial||!ActorRefEqual(&row->owner,&a->owner)){
        memset(row,0,sizeof(*row));
        row->serial=a->serial;row->owner=a->owner;
    }
    return row;
}

/* A search point also uses +40. Only the successful combat cover
 * selection can open this sequence. A release in between two different
 * holds is expected. A new graph or actor starts a separate history. */
static void C1AB_Cover(const cod1ActorRecord_t *a,unsigned physical,unsigned stage) {
    C1AB_Actor *row=C1AB_Row(a);
    const cod1SentientRecord_t *s;
    if(!row||!a->alive||a->sentientIndex>=COD1_SENTIENT_CAPACITY)return;
    s=cod1Sentients+a->sentientIndex;
    if(!s->claimGraph||s->claimGraph!=a->goalGraphReceipt||
       s->serial!=a->serial||!ActorRefEqual(&s->owner,&a->owner)||
       !s->rawGoal.node0040||s->rawGoal.node0040!=physical+1)return;
    if(row->coverGraph!=s->claimGraph){
        row->coverGraph=s->claimGraph;row->cover=row->stage=row->lastHeld=0;
    }
    if(stage==C1AB_CLAIM){
        if(row->cover!=s->rawGoal.node0040){
            row->cover=s->rawGoal.node0040;row->stage=stage;++c1ab.claims;
        }
    }else if(row->cover==s->rawGoal.node0040&&stage==row->stage+1){
        row->stage=stage;
        if(stage==C1AB_ARRIVE)++c1ab.arrivals;
        else if(stage==C1AB_HOLD){
            ++c1ab.holds;
            if(row->lastHeld&&row->lastHeld!=row->cover)++c1ab.switches;
            row->lastHeld=row->cover;
        }
    }
}

#include "../g_cod1_actor_read_phase.h"
#include "g_cod1_script_model_thread.inc"
#include "g_cod1_actor_critical.inc"
#include "g_cod1_actor_damage_owner.inc"
#include "g_cod1_actor_scripted_queue.inc"
#include "g_cod1_actor_presence.inc"
#include "g_cod1_actor_goal.inc"
static int EntityValidate(void *user,const GscEntityRef *ref);
#include "g_cod1_actor_postinit_position.inc"
#include "g_cod1_actor_postinit_placed_target.inc"
#include "g_cod1_entity_native_static.inc"
#include "g_cod1_placed_actor_intake.inc"
#include "g_cod1_actor_spatial.inc"
#include "g_cod1_actor_path_contents.inc"
#include "g_cod1_actor_dobj.inc"
#include "g_cod1_actor_motion.inc"
#include "g_cod1_actor_model_registry.inc"
#include "g_cod1_actor_model_apply.inc"
#include "g_cod1_actor_registered_attachments.inc"
#include "g_cod1_model_string.inc"
#include "g_cod1_actor_model_methods.inc"
#include "g_cod1_tag_fx_provider.inc"

static int ActorEngineSceneCleanup( void ) {
    uint64_t epoch = cod1EntityEpoch;
    int active = cod1EntityActive;
    int status, i;
    if ( epoch && cod1ActorEngineSceneBusyEpoch == epoch ) {
        if (scriptModelScene==epoch) return 0;
        /* A reset callback may have explicitly freed every old lease first.
         * No old engine ownership then remains, so a nested map incarnation
         * needs no second engine reset. Otherwise preserve the busy guard. */
        for ( i = 0; i < COD1_ACTOR_CAPACITY; ++i )
            if ( cod1Actors[i].activation >= 0 &&
                 ( cod1Actors[i].dobj.present || cod1Actors[i].dobj.busy ||
                   cod1Actors[i].spatial.linked || cod1Actors[i].spatial.busy ) ) return 0;
        for ( i = 0; i < MAX_GENTITIES; ++i )
            if ( cod1AmmoCandidates[i].entity.epoch == epoch &&
                 ( cod1AmmoCandidates[i].dobjPresent || cod1AmmoCandidates[i].dobjBusy ||
                   cod1AmmoCandidates[i].worldPresent || cod1AmmoCandidates[i].worldBusy ) ) return 0;
        return 1;
    }
    cod1ActorEngineSceneBusyEpoch = epoch;
    status = AmmoWorldSceneCleanup();
    if ( cod1EntityEpoch == epoch && cod1EntityActive == active && status )
        status = ActorDObjSceneCleanup();
    else status = 0;
    if ( cod1EntityEpoch == epoch && cod1EntityActive == active && status )
        status = ActorSpatialSceneCleanup();
    else status = 0;
    /* A completed map end and the following map begin can see the same
     * numeric epoch. Only the successful owner consumes its scene mark. */
    if (status && cod1EntityEpoch==epoch && cod1EntityActive==active && scriptModelScene==epoch)
        scriptModelScene=0;
    if ( cod1ActorEngineSceneBusyEpoch == epoch ) cod1ActorEngineSceneBusyEpoch = 0;
    return status;
}

void G_Cod1EntityMapBegin( void ) {
    if(!BodyMapClose()){G_Error("body model still owned at map boundary");return;}
    G_Cod1GscCampaignRetire47();
    /* Retire the map graph before freeing its vehicle owners. At a map
     * boundary there is no next actor frame to rebase a seat animation. */
    EntityLinksReset();
    if(!G_Cod1TurretFactoryMapCleanup()||!G_Cod1VehicleMapCleanup()){G_Error("vehicle cleanup refused at map boundary");return;}
    MoveDeltaBankReset();
    G_Cod1PlayerLifetimeMapReset();
    if(!G_Cod1LoopSoundMapCleanup()||!G_Cod1LoopFxMapCleanup()){G_Error("R243 loop FX owner cleanup refused before map boundary");return;}
    uint64_t previousEpoch = cod1EntityEpoch;
    int previousActive = cod1EntityActive;
    int cleaned = ActorEngineSceneCleanup();
    if ( cod1EntityEpoch != previousEpoch || cod1EntityActive != previousActive ) return;
    if ( !cleaned ) { G_Error( "R146: native entity scene cleanup failed before map begin" ); return; }
    ModelPartReset();
    memset(scriptModelThreads,0,sizeof(scriptModelThreads));
    memset(scriptPlaying,0,sizeof(scriptPlaying));
    ActorPoolReset();
    TurretReset();
    StartOriginResourcesReset();
    DeleteTransactionOwnerReset();
    G_Cod1ItemLifecycleReset();
    G_Cod1DroppedItemsReset();
    G_Cod1YawMotionReset();
    NativeStaticMapReset();
    memset( cod1AmmoCandidates, 0, sizeof( cod1AmmoCandidates ) );
    cod1EntityReady = 0;
    cod1EntityActive = 0;
    DamageTableReset();
    if ( cod1EntityEpoch == UINT64_MAX ) {
        /* Never wrap: no reference may alias an earlier map incarnation. */
        return;
    }
    ++cod1EntityEpoch;
    cod1EntityActive = cod1EntityEpoch != UINT64_MAX;
    memset(cod1ScriptReservation,0,sizeof(cod1ScriptReservation));
    memset( cod1EntityGeneration, 0, sizeof( cod1EntityGeneration ) );
    memset( cod1EntityRetired, 0, sizeof( cod1EntityRetired ) );
}

void G_Cod1EntityMapReady( void ) {
    cod1EntityReady = cod1EntityActive && cod1EntityEpoch && cod1EntityEpoch != UINT64_MAX &&
        G_Cod1MapEntities() && g_gametype.integer == GT_SINGLE_PLAYER;
}

void G_Cod1EntityMapEnd( void ) {
    if(!BodyMapClose()){G_Error("body model still owned at map boundary");return;}
    G_Cod1GscCampaignRetire47();
    /* Retire the map graph before freeing its vehicle owners. At a map
     * boundary there is no next actor frame to rebase a seat animation. */
    EntityLinksReset();
    if(!G_Cod1TurretFactoryMapCleanup()||!G_Cod1VehicleMapCleanup()){G_Error("vehicle cleanup refused at map boundary");return;}
    MoveDeltaBankReset();
    G_Cod1PlayerLifetimeMapReset();
    if(!G_Cod1LoopSoundMapCleanup()||!G_Cod1LoopFxMapCleanup()){G_Error("R243 loop FX owner cleanup refused before map boundary");return;}
    uint64_t previousEpoch = cod1EntityEpoch;
    int previousActive = cod1EntityActive;
    int cleaned = ActorEngineSceneCleanup();
    if ( cod1EntityEpoch != previousEpoch || cod1EntityActive != previousActive ) return;
    if ( !cleaned ) { G_Error( "R146: native entity scene cleanup failed before map end" ); return; }
    G_Cod1NodeRegistryClear();
    ModelPartReset();
    memset(scriptModelThreads,0,sizeof(scriptModelThreads));
    memset(scriptPlaying,0,sizeof(scriptPlaying));
    ActorPoolReset();
    TurretReset();
    StartOriginResourcesReset();
    DeleteTransactionOwnerReset();
    G_Cod1ItemLifecycleReset();
    G_Cod1DroppedItemsReset();
    G_Cod1YawMotionReset();
    NativeStaticMapReset();
    memset( cod1AmmoCandidates, 0, sizeof( cod1AmmoCandidates ) );
    cod1EntityReady = 0;
    cod1EntityActive = 0;
    DamageTableReset();
}

void G_Cod1EntityBorn( gentity_t *ent ) {
    int slot;
    GscEntityRef previous;
    if ( !ent ) return;
    slot = ent->s.number;
    if ( slot < 0 || slot >= MAX_GENTITIES || ent != &g_entities[slot] ) return;
    previous.epoch = cod1EntityEpoch;
    previous.slot = (uint32_t)slot;
    previous.generation = cod1EntityGeneration[slot];
    if(!G_Cod1TurretFactoryBeforeFree(&previous)||!G_Cod1VehicleBeforeFree(&previous)){G_Error("vehicle cleanup refused before allocation birth");return;}
    if (!ScriptTreeRelease(&previous)) { G_Error("script model cleanup refused before birth"); return; }
    G_Cod1PlayerLifetimeBeforeBirth(ent,&previous);
    {
        int previousActive = cod1EntityActive;
        int cleaned = ActorDObjFreeOwner( &previous );
        if ( cod1EntityEpoch != previous.epoch || cod1EntityActive != previousActive ||
             cod1EntityGeneration[slot] != previous.generation ) return;
        if ( !cleaned ) { G_Error( "R104: native actor DObj cleanup failed before allocation birth" ); return; }
        cleaned = ActorSpatialUnlinkOwner( &previous );
        if ( cod1EntityEpoch != previous.epoch || cod1EntityActive != previousActive ||
             cod1EntityGeneration[slot] != previous.generation ) return;
        if ( !cleaned ) { G_Error( "R103: native actor cleanup failed before allocation birth" ); return; }
        cleaned = AmmoDObjFreeOwner( &previous, 1, NULL, 0 );
        if ( cod1EntityEpoch != previous.epoch || cod1EntityActive != previousActive ||
             cod1EntityGeneration[slot] != previous.generation ) return;
        if ( !cleaned ) { G_Error( "R143: ammo DObj cleanup failed before allocation birth" ); return; }
    }
    if(!EntityLinksRetire(&previous,1)){G_Error("CoD structural link cleanup refused before birth");return;}
    if(!BodyAllocationRetire(&previous)){G_Error("body model release refused before birth");return;}
    if(cod1EntityEpoch!=previous.epoch||cod1EntityGeneration[slot]!=previous.generation)return;
    if(!BodyAllocationDetach(&previous)){G_Error("body membership refused before birth");return;}
    TurretPlayerRetire(&previous);
    ActorRetireEntity( &previous );
    AmmoCandidateRetire( &previous );
    NativeStaticDetachAndRetire(&previous);
    ScriptMotionRetireAllocation(&previous);
    /* A spawned origin or precache model can have a birth receipt even
     * without a tree. Retire that allocation after the free guards so
     * a later vehicle in this slot selects its own model host. */
    if (!scriptModelThreads[slot].tree.key.lease &&
        !memcmp(&scriptModelThreads[slot].owner,&previous,sizeof(previous)))
        memset(&scriptModelThreads[slot],0,sizeof(scriptModelThreads[slot]));
    if(cod1ScriptReservation[slot]){
        cod1EntityGeneration[slot]=cod1ScriptReservation[slot];
        cod1ScriptReservation[slot]=0;
    }
    if ( cod1EntityGeneration[slot] == UINT32_MAX ) {
        /* An exhausted slot stays retired until a different map epoch. */
        cod1EntityRetired[slot] = 1;
        return;
    }
    ++cod1EntityGeneration[slot];
    NativeStaticSpawnNames(ent);
    EntityVisitBorn(&previous);
    G_Cod1PlayerLifetimeAfterBirth(ent);
}

int G_Cod1ScriptTreeBeforeClear(const GscEntityRef *ref) {
    /* The caller checked the allocation after all other free guards. The
     * paired free cannot re-enter GAME. Check ownership after any dispatch. */
    if (!ref || ref->slot>=MAX_GENTITIES) return 0;
    if (!scriptModelThreads[ref->slot].tree.key.lease) return 1;
    return ScriptTreeRelease(ref) && G_Cod1EntitySameAllocation(ref) &&
        !g_entities[ref->slot].neverFree;
}

int G_Cod1EntityFree( const GscEntityRef *input ) {
    GscEntityRef entity;
    if ( !input ) return 0;
    entity = *input;
    if(G_Cod1EntitySameAllocation(&entity))G_Cod1PlayerLifetimeRetire(g_entities+entity.slot);
    if ( !G_Cod1EntitySameAllocation( &entity ) || !DeleteTransactionFreeGuard(&entity) ||
         !G_Cod1TurretFactoryBeforeFree(&entity) || !G_Cod1VehicleBeforeFree(&entity) ||
         !G_Cod1EntityLinksBeforeFree(&entity) ||
         !ActorDObjFreeOwner( &entity ) ||
         !G_Cod1EntitySameAllocation( &entity ) ||
         g_entities[entity.slot].neverFree ||
         !AmmoDObjFreeOwner( &entity, 1, NULL, 0 ) ||
         !G_Cod1EntitySameAllocation( &entity ) ||
         g_entities[entity.slot].neverFree || !DeleteTransactionFreeGuard(&entity) ) return 0;
    if(!BodyAllocationRetire(&entity)||!G_Cod1EntitySameAllocation(&entity)||
       g_entities[entity.slot].neverFree)return 0;
    ActorMotionStopOwner(&entity);
    if(!G_Cod1EntitySameAllocation(&entity))return 0;
    TurretPlayerRetire(&entity);
    ActorRetireEntity( &entity );
    AmmoCandidateRetire( &entity );
    NativeStaticDetachAndRetire(&entity);
    return 1;
}

uint64_t G_Cod1EntityMapEpoch( void ) {
    return cod1EntityActive ? cod1EntityEpoch : 0;
}

/* Trigger initialization happens before MapReady. These identity-only helpers
 * protect that phase too; VM access continues to require a ready map. */
int G_Cod1EntitySameAllocation( const GscEntityRef *ref ) {
    const gentity_t *ent;
    if ( !cod1EntityActive || !ref || !ref->epoch || !ref->generation ||
         ref->epoch != cod1EntityEpoch || ref->slot >= MAX_GENTITIES ||
         cod1EntityRetired[ref->slot] ||
         ref->generation != cod1EntityGeneration[ref->slot] ||
         ref->slot >= (uint32_t)level.num_entities ) return 0;
    ent = &g_entities[ref->slot];
    return ent->inuse && ent->s.number == (int)ref->slot;
}

int G_Cod1EntityCapture( const gentity_t *ent, GscEntityRef *out ) {
    GscEntityRef ref;
    if ( !out ) return 0;
    memset( out, 0, sizeof( *out ) );
    if ( !ent || ent->s.number < 0 || ent->s.number >= MAX_GENTITIES ||
         ent != &g_entities[ent->s.number] ) return 0;
    ref.epoch = cod1EntityEpoch;
    ref.slot = (uint32_t)ent->s.number;
    ref.generation = cod1EntityGeneration[ref.slot];
    if ( !G_Cod1EntitySameAllocation( &ref ) ) return 0;
    *out = ref;
    return 1;
}

#include "g_cod1_damage_source.inc"


/* Pure admission for the separately selected R113 blast helper. This is an
 * intentionally narrower port domain, not retail entity+0x10c classification.
 * A native actor/sentient reservation cannot be treated as an ordinary model.
 * Client eye/head-tag/capsule semantics require their own confirmed provider. */
int G_Cod1ScriptBlastNonActor(const gentity_t *entity) {
    GscEntityRef ref;
    if (!G_Cod1EntityCapture(entity,&ref)) return 0;
    return !entity->client && entity->s.eType!=ET_PLAYER &&
        !(entity->r.svFlags&SVF_CASTAI) &&
        !cod1ActorByEntity[ref.slot] && !cod1SentientByEntity[ref.slot];
}

/* ENGINE 45F8F0 removes the class key while GAME can keep its physical
 * allocation. Reserve an independent script generation until the next birth.
 * Native DObj, world and link ownership always use the physical generation. */
static uint32_t EntityScriptGeneration(unsigned slot){
    return cod1ScriptReservation[slot]?cod1ScriptReservation[slot]:cod1EntityGeneration[slot];
}
int G_Cod1VehicleEntityHandoff(const GscEntityRef *owner){
    if(!cod1EntityReady||!G_Cod1EntitySameAllocation(owner)||owner->generation==UINT32_MAX||
       cod1ScriptReservation[owner->slot]||!G_Cod1VehicleHandoffCurrent(owner))return 0;
    cod1ScriptReservation[owner->slot]=owner->generation+1;
    return 1;
}
static int EntityValidate( void *user, const GscEntityRef *ref ) {
    GscEntityRef allocation;
    (void)user;
    if(!cod1EntityReady||!ref||ref->slot>=MAX_GENTITIES)return 0;
    if(!cod1ScriptReservation[ref->slot])return G_Cod1EntitySameAllocation(ref);
    if(ref->generation!=cod1ScriptReservation[ref->slot])return 0;
    allocation=*ref;allocation.generation=cod1EntityGeneration[ref->slot];
    return G_Cod1EntitySameAllocation(&allocation)&&G_Cod1VehicleBodyPublished(&allocation);
}

/* The old controller and a newly allocated entity must never pass the
 * wreck's script check. EntityValidate also checks the physical receipt
 * and the zero-health, non-damageable state published by freeVehicle. */
int G_Cod1VehicleScriptBody(const GscEntityRef *ref){
    return ref&&ref->slot>=MAX_CLIENTS&&ref->slot<ENTITYNUM_WORLD&&
        !level.spawning&&!level.restarted&&cod1ScriptReservation[ref->slot]&&
        EntityValidate(NULL,ref);
}
/* Releasing the model removes the published body. Its generation pair
 * remains reserved through the final free callback, until the next birth.
 * The delete phase checks the live or retired physical slot separately. */
int G_Cod1VehicleDeleteBody(const GscEntityRef *script,const GscEntityRef *allocation,int released){
    if(!script||!allocation||!cod1EntityActive||!cod1EntityReady||level.spawning||level.restarted||
       !script->epoch||script->epoch!=cod1EntityEpoch||script->epoch!=allocation->epoch||
       level.num_entities<MAX_CLIENTS||level.num_entities>MAX_GENTITIES||
       script->slot<MAX_CLIENTS||script->slot>=ENTITYNUM_WORLD||script->slot>=(unsigned)level.num_entities||
       script->slot!=allocation->slot||!allocation->generation||allocation->generation==UINT32_MAX||
       script->generation!=allocation->generation+1||cod1ScriptReservation[script->slot]!=script->generation||
       cod1EntityGeneration[script->slot]!=allocation->generation)return 0;
    if(released)return !G_Cod1VehicleBodyPublished(allocation)&&
        (!g_entities[allocation->slot].inuse||ActorOwnerAllowed(allocation,0));
    return G_Cod1VehicleScriptBody(script)&&ActorOwnerAllowed(allocation,0);
}

/* GAME 41EC0 / 41FB0 compare a nonzero type-4 token. The port owns
 * the spelling instead of an intern ID. Only a selected and consumed BSP
 * batch proves coverage of ordinary allocations for the two extra names. */
typedef enum {
    C1_LOOKUP_NONE,C1_LOOKUP_CLASS,C1_LOOKUP_NAME,C1_LOOKUP_TARGET,
    C1_LOOKUP_EXPORT,C1_LOOKUP_NOTE
} C1LookupField;
static C1LookupField EntitySearchField(const char *field){
    if(!strcmp(field,"classname"))return C1_LOOKUP_CLASS;
    if(!strcmp(field,"targetname"))return C1_LOOKUP_NAME;
    if(!strcmp(field,"target"))return C1_LOOKUP_TARGET;
    if(!strcmp(field,"export"))return C1_LOOKUP_EXPORT;
    if(!strcmp(field,"script_noteworthy"))return C1_LOOKUP_NOTE;
    return C1_LOOKUP_NONE;
}
static int EntitySearchReady(C1LookupField field){
    if(field==C1_LOOKUP_NONE)return 0;
    if(field!=C1_LOOKUP_EXPORT&&field!=C1_LOOKUP_NOTE)return 1;
    return cod1EntityReady&&!level.spawning&&!level.restarted&&cod1OrdinaryBsp.consumed&&
        OrdinaryBspCurrent(cod1EntityEpoch,cod1OrdinaryBsp.receipt);
}
/* 1 match, 0 absent or different, -1 inconsistent storage. Never adopt
 * a stale row. Dynamic names written after spawn must participate in the
 * same search as projected and placed names. Vehicle script handoff
 * changes only the returned generation. */
static int EntitySearchMatches(unsigned slot,C1LookupField field,const char *name){
    const gentity_t *e=g_entities+slot;
    const char *text;
    if(!e->inuse)return 0;
    if(field==C1_LOOKUP_CLASS)text=e->classname;
    else if(field==C1_LOOKUP_NAME)text=e->targetname;
    else if(field==C1_LOOKUP_TARGET)text=e->target;
    else {
        const cod1EntityNativeStaticRecord_t *row=cod1EntityNativeStatic+slot;
        const cod1NativeStaticText_t *value;
        if(row->owner.epoch!=cod1EntityEpoch||row->owner.generation!=cod1EntityGeneration[slot]||
           (!row->extrasPresent&&!row->bspNames&&!row->spawnNames))return 0;
        if(row->owner.slot!=slot)return -1;
        value=field==C1_LOOKUP_EXPORT?&row->stored.exportName:&row->stored.scriptNoteworthy;
        if(!NativeStaticTextValid(value))return -1;
        text=value->present?value->text:NULL;
    }
    return text&&!strcmp(text,name);
}
static int EntityLookup( void *user, const char *name, const char *field,
                         GscEntityRef *out, int *found,
                         char *error, size_t size ) {
    int i, match = -1;
    C1LookupField selected;
    GscEntityRef ref;
    (void)user;
    if ( !cod1EntityReady || !name || !field || !out || !found ) {
        EntityError( error, size, "entity host requires a ready fresh CoD SP map" );
        return 0;
    }
    selected=EntitySearchField(field);
    if ( !EntitySearchReady(selected) ) {
        EntityError( error, size, "getent field is outside the selected native string-field domain" );
        return 0;
    }
    /* Exact author spelling, unique match. Leave ambiguous sets to getentarray. */
    for ( i = 0; i < level.num_entities && i < MAX_GENTITIES; ++i ) {
        int foundHere=EntitySearchMatches((unsigned)i,selected,name);
        if(foundHere<0){EntityError(error,size,"getent string field has no bounded value");return 0;}
        if(!foundHere)continue;
        if ( match >= 0 ) {
            EntityError( error, size, "getent string-field match is ambiguous" );
            return 0;
        }
        match = i;
    }
    if ( match < 0 ) {
        memset( out, 0, sizeof( *out ) );
        *found = 0;
        return 1;
    }
    ref.epoch = cod1EntityEpoch;
    ref.slot = (uint32_t)match;
    ref.generation = EntityScriptGeneration((unsigned)match);
    if ( !EntityValidate( NULL, &ref ) ) {
        EntityError( error, size, "entity has no current allocation identity" );
        return 0;
    }
    *out = ref;
    *found = 1;
    return 1;
}

static int EntityBrushOrigin(const GscEntityRef *,const float *);
static int EntityBrushPose(const GscEntityRef *,const float *,int);
static int EntitySetOrigin( void *user, const GscEntityRef *ref,
                            const float origin[3], char *error, size_t size ) {
    gentity_t *ent;
    vec3_t position;
    int i,blend;
    (void)user;
    if ( G_Cod1ItemLifecycleOwns(ref) )
        return G_Cod1ItemLifecycleSetOrigin(ref,origin,error,size);
    if ( !EntityValidate( NULL, ref ) ) {
        EntityError( error, size, "setorigin received a stale entity reference" );
        return 0;
    }
    ent = &g_entities[ref->slot];
    if ( ent->s.eType==ET_ITEM && G_Cod1ScriptHealthOwner(ref) ) {
        if ( G_Cod1ScriptHealthPose(ref,origin,0) ) return 1;
        EntityError(error,size,"script health position lost its live owner");return 0;
    }
    if ( ent->s.eType==ET_ITEM && G_Cod1BspHealthStatus(ref)!=0 ) {
        if ( G_Cod1BspHealthPose(ref,origin,NULL,0) ) return 1;
        EntityError(error,size,"suspended BSP health position lost its live owner");return 0;
    }
    if ( !ref->slot ) {
        if ( G_Cod1PlayerSetOrigin(ref,origin,1) ) return 1;
        EntityError(error,size,"player setorigin requires a current client and finite position");
        return 0;
    }
    if ( ent->classname && !strcmp(ent->classname,"script_brushmodel") ) {
        if ( EntityBrushOrigin(ref,origin) ) return 1;
        EntityError(error,size,"setorigin requires a live unparented inline brush and finite position");
        return 0;
    }
    blend=G_Cod1SoundBlendCurrent(ref);
    if ( !origin || !ent->classname || !C1SM_ScriptHull(ent) || ent->r.bmodel ||
         (ent->r.contents && strcmp(ent->classname,"script_model")) ||
         ent->s.eType != ET_GENERAL ||
         ( strcmp( ent->classname, "script_origin" ) &&
           strcmp( ent->classname, "script_model" ) && !blend ) ) {
        EntityError( error, size, "setorigin requires a current script entity" );
        return 0;
    }
    for ( i = 0; i < 3; ++i ) {
        if ( !isfinite( origin[i] ) ) {
            EntityError( error, size, "setorigin requires three finite coordinates" );
            return 0;
        }
        position[i] = origin[i];
    }
    G_SetOrigin( ent, position );
    VectorCopy( position, ent->s.origin );
    trap_LinkEntity( ent );
    if ( !EntityValidate( NULL, ref ) || (blend && !G_Cod1SoundBlendCurrent(ref)) ) {
        EntityError( error, size, "entity retired during position update" );
        return 0;
    }
    if ( EntityDiagnosticsEnabled() ) {
        G_Printf( "[GSC R84] setorigin entity=%u generation=%u xyz=%.9g,%.9g,%.9g\n",
            (unsigned)ref->slot, (unsigned)ref->generation,
            (double)position[0], (double)position[1], (double)position[2] );
    }
    return 1;
}

int G_Cod1PrepareAmmoSpawn( const char *classname, const float origin[3],
                          int32_t flags, cod1AmmoSpawnInit_t *out,
                          char *error, size_t size ) {
    if ( !cod1EntityReady || level.spawning || !out ) {
        EntityError( error, size, "ammo preparation requires a ready CoD SP map" );
        return 0;
    }
    if ( !CIS_PrepareAmmoSpawn( classname, origin, flags, out ) ) {
        EntityError( error, size, "ammo preparation requires an exact native ammo class and finite origin" );
        return 0;
    }
    return 1;
}

static int cod1AmmoSpawnModelBusy, cod1AmmoSpawnModelCancelled;

static int AmmoSpawnModelMapCurrent( const cod1AmmoSpawnModel_t *model ) {
    cod1ItemDescriptor_t current;
    return model && cod1EntityReady && !level.spawning && !level.restarted &&
        G_Cod1MapEntities() && g_gametype.integer == GT_SINGLE_PLAYER &&
        model->map_epoch && model->map_epoch == G_Cod1EntityMapEpoch() &&
        model->descriptor_fingerprint && model->descriptor_fingerprint == CI_Fingerprint() &&
        CI_Descriptor( model->init.item.index, &current ) && !current.dynamic &&
        current.type == 2 && !memcmp( &current, &model->init.item, sizeof( current ) );
}

int G_Cod1AmmoSpawnModelCurrent( const cod1AmmoSpawnModel_t *model ) {
    return model && model->server_model_slot > 0 &&
        model->server_model_slot <= COD1_PRECACHE_MODELS && AmmoSpawnModelMapCurrent( model );
}

int G_Cod1RegisterAmmoSpawnModel( const char *classname, const float origin[3],
                                int32_t flags, cod1AmmoSpawnModel_t *out,
                                char *error, size_t size ) {
    cod1AmmoSpawnModel_t model;
    cod1ModelPrecache_t request;
    int accepted;
    if ( cod1AmmoSpawnModelBusy ) {
        cod1AmmoSpawnModelCancelled = 1;
        EntityError( error, size, "ammo model registration reentered" );
        return 0;
    }
    if ( !out ) {
        EntityError( error, size, "ammo model registration requires output" );
        return 0;
    }
    memset( &model, 0, sizeof( model ) );
    if ( !G_Cod1PrepareAmmoSpawn( classname, origin, flags, &model.init, error, size ) ) return 0;
    model.map_epoch = G_Cod1EntityMapEpoch();
    model.descriptor_fingerprint = CI_Fingerprint();
    if ( !AmmoSpawnModelMapCurrent( &model ) ) {
        EntityError( error, size, "ammo model registration requires a current native descriptor" );
        return 0;
    }
    memset( &request, 0, sizeof( request ) );
    request.version = COD1_PRECACHE_VERSION;
    request.bytes = sizeof( request );
    strcpy( request.name, model.init.item.models[0] );
    /* The descriptor and pose are already independent copies. The server
     * owns decoding/cache acquisition and may reject, reset or reenter GAME. */
    cod1AmmoSpawnModelBusy = 1;
    cod1AmmoSpawnModelCancelled = 0;
    model.server_model_slot = trap_Cod1ModelPrecache( &request );
    accepted = !cod1AmmoSpawnModelCancelled && G_Cod1AmmoSpawnModelCurrent( &model );
    cod1AmmoSpawnModelBusy = 0;
    if ( !accepted ) {
        EntityError( error, size, "ammo XModel missing/invalid, cache unavailable or map/descriptor changed" );
        return 0;
    }
    *out = model;
    return 1;
}

int G_Cod1ReadAmmoSpawnCandidate( const GscEntityRef *input, cod1AmmoSpawnModel_t *out ) {
    GscEntityRef entity;
    const Cod1AmmoCandidate *candidate;
    const gentity_t *ent;
    if ( !input || !out ) return 0;
    entity = *input;
    if ( !AmmoCandidateOwned( &entity ) || !G_Cod1EntitySameAllocation( &entity ) ) return 0;
    if ( cod1ActorByEntity[entity.slot] || cod1SentientByEntity[entity.slot] ) return 0;
    candidate = &cod1AmmoCandidates[entity.slot];
    ent = &g_entities[entity.slot];
    if ( !G_Cod1AmmoSpawnModelCurrent( &candidate->model ) ||
         !ent->classname || strcmp( ent->classname, candidate->model.init.item.classname ) ||
         ent->spawnflags != candidate->model.init.spawnflags || ent->r.contents || ent->r.bmodel ||
         ent->client || ent->item || ent->physicsObject || ent->neverFree ||
         ent->s.eType != ET_GENERAL ||
         memcmp( ent->s.origin, candidate->model.init.origin, sizeof( ent->s.origin ) ) ||
         memcmp( ent->r.currentOrigin, candidate->model.init.origin, sizeof( ent->r.currentOrigin ) ) ||
         memcmp( ent->r.mins, candidate->model.init.mins, sizeof( ent->r.mins ) ) ||
         memcmp( ent->r.maxs, candidate->model.init.maxs, sizeof( ent->r.maxs ) ) ) return 0;
    if ( candidate->worldPresent ) {
        if ( !AmmoWorldBodyCurrent( &entity ) ) return 0;
    } else if ( ent->r.linked || !( ent->r.svFlags & SVF_NOCLIENT ) || ent->s.modelindex ) return 0;
    *out = candidate->model;
    return 1;
}

#include "g_cod1_ammo_dobj.inc"
#include "g_cod1_ammo_native_state.inc"
#include "g_cod1_ammo_packet.inc"
#include "g_cod1_ammo_world.inc"
#include "g_cod1_ammo_angles.inc"

int G_Cod1DiscardAmmoSpawn( const GscEntityRef *input, char *error, size_t size ) {
    GscEntityRef entity;
    if ( !input ) {
        EntityError( error, size, "ammo discard requires an owned candidate" ); return 0;
    }
    entity = *input;
    if ( !AmmoCandidateOwned( &entity ) || !G_Cod1EntitySameAllocation( &entity ) ||
         g_entities[entity.slot].neverFree ) {
        EntityError( error, size, "ammo discard candidate stale, unowned or protected" ); return 0;
    }
    G_FreeEntity( &g_entities[entity.slot] );
    if ( G_Cod1EntitySameAllocation( &entity ) ) {
        EntityError( error, size, "ammo discard did not retire its allocation" ); return 0;
    }
    return 1;
}

int G_Cod1ReserveAmmoSpawn( const char *classname, const float origin[3],
                          int32_t flags, GscEntityRef *out, char *error, size_t size ) {
    cod1AmmoSpawnModel_t model, checked;
    GscEntityRef entity;
    gentity_t *ent;
    char *stableClass;
    int accepted = 0;
    memset( &entity, 0, sizeof( entity ) );
    if ( cod1AmmoCandidateBusy ) {
        cod1AmmoCandidateCancelled = 1;
        EntityError( error, size, "ammo allocation candidate reentered" ); return 0;
    }
    if ( !out ) { EntityError( error, size, "ammo candidate requires output" ); return 0; }
    cod1AmmoCandidateBusy = 1; cod1AmmoCandidateCancelled = 0;
    if ( !G_Cod1RegisterAmmoSpawnModel( classname, origin, flags, &model, error, size ) ) goto end;
    if ( cod1AmmoCandidateCancelled || !G_Cod1AmmoSpawnModelCurrent( &model ) ||
         level.num_entities < MAX_CLIENTS || level.num_entities > ENTITYNUM_MAX_NORMAL ||
         ( level.num_entities == ENTITYNUM_MAX_NORMAL && !G_EntitiesFree() ) ) {
        EntityError( error, size, "ammo candidate map changed or no normal entity slot" ); goto end;
    }
    ent = G_Spawn();
    /* The production fresh allocator checks its original owner across Locate.
     * Capture that identity before any initialization callback; never adopt a
     * new map's returned slot as the owner of this older registered resource. */
    if ( !ent || !G_Cod1EntityCapture( ent, &entity ) || entity.epoch != model.map_epoch ||
         entity.slot < MAX_CLIENTS || entity.slot >= ENTITYNUM_MAX_NORMAL ) {
        memset( &entity, 0, sizeof( entity ) );
        EntityError( error, size, "ammo allocation lost the registered map" ); goto end;
    }
    cod1AmmoCandidates[entity.slot].entity = entity;
    cod1AmmoCandidates[entity.slot].model = model;
    ent->r.svFlags |= SVF_NOCLIENT;
    stableClass = G_NewString( model.init.item.classname );
    /* A replacement must not receive even the first classname write. */
    if ( !stableClass || cod1AmmoCandidateCancelled || !AmmoCandidateOwned( &entity ) ||
         !G_Cod1EntitySameAllocation( &entity ) || !G_Cod1AmmoSpawnModelCurrent( &model ) ) {
        EntityError( error, size, "ammo candidate retired during classname initialization" ); goto end;
    }
    ent->classname = stableClass;
    ent->spawnflags = model.init.spawnflags;
    VectorCopy( model.init.origin, ent->s.origin );
    VectorCopy( model.init.origin, ent->s.pos.trBase );
    VectorCopy( model.init.origin, ent->r.currentOrigin );
    VectorCopy( model.init.mins, ent->r.mins );
    VectorCopy( model.init.maxs, ent->r.maxs );
    if ( !G_Cod1ReadAmmoSpawnCandidate( &entity, &checked ) ) {
        EntityError( error, size, "ammo candidate initialization invalid" ); goto end;
    }
    *out = entity; accepted = 1;
end:
    if ( !accepted && AmmoCandidateOwned( &entity ) && G_Cod1EntitySameAllocation( &entity ) ) {
        char cleanupError[128];
        if ( !G_Cod1DiscardAmmoSpawn( &entity, cleanupError, sizeof( cleanupError ) ) )
            EntityError( error, size, "ammo candidate refused; owned allocation could not be retired" );
    }
    cod1AmmoCandidateBusy = 0;
    return accepted;
}

static cod1CarbineSpawnCallback_t cod1CarbineSpawn;
static uint64_t cod1CarbineSpawnEpoch;
int G_Cod1EntitySelectCarbineSpawn(cod1CarbineSpawnCallback_t host) {
 if(!host||!cod1EntityReady||!ActorMapAvailable()||level.spawning||level.restarted)return 0;
 if(cod1CarbineSpawnEpoch==cod1EntityEpoch&&cod1CarbineSpawn&&cod1CarbineSpawn!=host)return 0;
 cod1CarbineSpawn=host;cod1CarbineSpawnEpoch=cod1EntityEpoch;return 1;
}
static int ScriptItemService(void);
static int EntitySpawnWithFlags( void *user, const char *classname,
                        const float origin[3], int32_t flags, GscEntityRef *out,
                        char *error, size_t size ) {
    gentity_t *ent;
    vec3_t position;
    GscEntityRef ref;
    int i,blend=classname&&!strcmp(classname,"sound_blend")&&G_Cod1GscNativeCampaignActive();
    (void)user;
    if(classname&&!blend&&ScriptItemService()&&strcmp(classname,"script_origin")&&
       strcmp(classname,"script_model"))
        return G_Cod1ItemLifecycleSpawn(classname,origin,flags,out,error,size);
    if(classname&&(!strcmp(classname,"weapon_m1carbine")||!strcmp(classname,"weapon_springfield")||!strcmp(classname,"weapon_thompson")))return cod1CarbineSpawn&&cod1CarbineSpawnEpoch==cod1EntityEpoch?cod1CarbineSpawn(classname,origin,flags,out,error,size):0;
    if ( classname && (!strcmp(classname,"weapon_fraggrenade") ||
         !strcmp(classname,"weapon_stielhandgranate") ||
         !strcmp(classname,"weapon_mk1britishfrag") ||
         !strcmp(classname,"weapon_rgd-33russianfrag") ||
         !strcmp(classname,"weapon_panzerfaust") ||
         !strcmp(classname,"item_ammo_stielhandgranate_open") ||
         !strcmp(classname,"item_ammo_stielhandgranate_closed")) )
        return G_Cod1ItemLifecycleSpawn(classname,origin,flags,out,error,size);
    if ( !cod1EntityReady || !classname || !origin || !out || level.spawning ||
         ( !blend && strcmp( classname, "script_origin" ) &&
           strcmp( classname, "script_model" ) ) ) {
        EntityError( error, size, "R84 spawn requires a ready map and a supported script class" );
        return 0;
    }
    for ( i = 0; i < 3; ++i ) {
        if ( !isfinite( origin[i] ) ) {
            EntityError( error, size, "spawn requires three finite coordinates" );
            return 0;
        }
        position[i] = origin[i];
    }
    if ( level.num_entities < MAX_CLIENTS ||
         level.num_entities > ENTITYNUM_MAX_NORMAL ||
         ( level.num_entities == ENTITYNUM_MAX_NORMAL && !G_EntitiesFree() ) ) {
        EntityError( error, size, "spawn has no available normal entity slot" );
        return 0;
    }
    ent = G_Spawn();
    /* Capture ownership before any initialization/link callback can retire
     * this slot, reuse it, or start another map. Never adopt its replacement. */
    ref.epoch = cod1EntityEpoch;
    ref.slot = (uint32_t)ent->s.number;
    ref.generation = cod1EntityGeneration[ref.slot];
    ent->classname = G_NewString( classname );
    VectorCopy( position, ent->s.origin );
    /* Retail spawn 20030f90 stores +0x130 before its class initializer. */
    ent->spawnflags = flags;
    if(blend){
        /* GAME 20270 clears both indices, lerp and contents. The
         * private loop owner transports sound separately from ET_GENERAL.
         * Do not give the new entity a script_origin attachment. */
        ent->s.eType=ET_GENERAL;
        ent->s.apos.trType=TR_STATIONARY;
        ent->r.contents=0;
        ent->r.svFlags|=SVF_NOCLIENT;
        G_SetOrigin(ent,position);
    }else if ( !G_CallSpawn( ent ) ) {
        if ( ref.epoch == cod1EntityEpoch &&
             ref.generation == cod1EntityGeneration[ref.slot] && ent->inuse ) {
            G_FreeEntity( ent );
        }
        EntityError( error, size, "supported script class could not be initialized" );
        return 0;
    }
    if ( !EntityValidate( NULL, &ref ) ) {
        EntityError( error, size, "spawned entity retired during initialization" );
        return 0;
    }
    ScriptModelThreadBorn(&ref);
    if(blend&&!G_Cod1SoundBlendCurrent(&ref)){
        if(G_Cod1EntitySameAllocation(&ref))G_FreeEntity(ent);
        EntityError(error,size,"sound_blend lost its script allocation during spawn");
        return 0;
    }
    *out = ref;
    if ( EntityDiagnosticsEnabled() ) {
        G_Printf( "[GSC R84] spawn class=%s entity=%u generation=%u xyz=%.9g,%.9g,%.9g\n",
            classname, (unsigned)ref.slot, (unsigned)ref.generation,
            (double)position[0], (double)position[1], (double)position[2] );
    }
    return 1;
}

static int EntitySpawn( void *user, const char *classname,
                        const float origin[3], GscEntityRef *out,
                        char *error, size_t size ) {
    return EntitySpawnWithFlags( user, classname, origin, 0, out, error, size );
}

const GscEntityHost *G_Cod1EntityHost( void ) {
    static const GscEntityHost host = {
        NULL, EntityLookup, EntitySetOrigin, EntityValidate, EntitySpawn, EntitySpawnWithFlags
    };
    return &host;
}

/* Read-only pose access has no engine callback and retains no entity pointer.
 * These are restoration properties, not proof of the retail field ABI. */
static int EntityGetPose( const GscEntityRef *ref, float out[3], int angles,
                          char *error, size_t size ) {
    const gentity_t *ent;
    vec3_t copy;
    int i;
    if ( !out || !EntityValidate( NULL, ref ) ) {
        EntityError( error, size, "pose read received a stale entity reference or missing output" );
        return 0;
    }
    ent = &g_entities[ref->slot];
    VectorCopy( angles ? ent->r.currentAngles : ent->r.currentOrigin, copy );
    if ( !angles && !ref->slot && ent->client ) {
        if ( !G_Cod1PlayerLinkReady(ref) || ent->client->ps.clientNum ) {
            EntityError(error,size,"player origin read lost its client");
            return 0;
        }
        copy[2]+=ent->client->ps.mins[2];
    }
    for ( i = 0; i < 3; ++i ) {
        if ( !isfinite( copy[i] ) ) {
            EntityError( error, size, "entity pose contains nonfinite coordinates" );
            return 0;
        }
    }
    VectorCopy( copy, out );
    return 1;
}

static int EntityGetOrigin( void *user, const GscEntityRef *ref, float out[3],
                            char *error, size_t size ) {
    (void)user;
    return EntityGetPose( ref, out, 0, error, size );
}

/* Native GetOrigin is a method, distinct from raw .origin. Original A8
 * selects the committed inline-brush bounds center; ordinary entities copy
 * currentOrigin. XY keeps a wide sum until half, while original Z explicitly
 * stores binary32 before half. No world/pose writes or callbacks occur here.
 * Current finite domain only; full native FP/overflow/CM parity remains OPEN. */
static int EntityOriginMethod(void *user,const GscEntityRef *ref,float out[3],char *error,size_t size) {
    const gentity_t *ent;float copy[3];int i;(void)user;
    if(!out||!EntityValidate(NULL,ref)){EntityError(error,size,"GetOrigin method received stale owner or missing output");return 0;}
    ent=&g_entities[ref->slot];
    if(!ent->r.bmodel)return EntityGetOrigin(user,ref,out,error,size);
    else {
        volatile float zsum;
        for(i=0;i<3;i++)if(!isfinite(ent->r.absmin[i])||!isfinite(ent->r.absmax[i])){
            EntityError(error,size,"GetOrigin brush bounds are nonfinite");return 0;
        }
        copy[0]=(float)(((double)ent->r.absmax[0]+(double)ent->r.absmin[0])*0.5);
        copy[1]=(float)(((double)ent->r.absmax[1]+(double)ent->r.absmin[1])*0.5);
        zsum=(float)((double)ent->r.absmax[2]+(double)ent->r.absmin[2]);
        copy[2]=(float)((double)zsum*0.5);
    }
    for(i=0;i<3;i++)if(!isfinite(copy[i])){EntityError(error,size,"GetOrigin method result is nonfinite");return 0;}
    VectorCopy(copy,out);return 1;
}
const GscEntityOriginMethodHost *G_Cod1OriginMethodHost(void) {
    static const GscEntityOriginMethodHost host={NULL,EntityOriginMethod};return &host;
}

static int EntityGetAngles( void *user, const GscEntityRef *ref, float out[3],
                            char *error, size_t size ) {
    (void)user;
    return EntityGetPose( ref, out, 1, error, size );
}

static int EntityPlayerAngles(const GscEntityRef*,const float*,char*,size_t);
static int EntitySetAngles( void *user, const GscEntityRef *ref,
                            const float angles[3], char *error, size_t size ) {
    gentity_t *ent;
    vec3_t copy;
    int i, turret;
    (void)user;
    if ( G_Cod1ItemLifecycleOwns(ref) )
        return G_Cod1ItemLifecycleSetAngles(ref,angles,error,size);
    if ( !EntityValidate( NULL, ref ) ) {
        EntityError( error, size, "angles assignment received a stale entity reference" );
        return 0;
    }
    ent = &g_entities[ref->slot];
    if ( !ref->slot && ent->client )
        return EntityPlayerAngles(ref,angles,error,size);
    if ( ent->s.eType==ET_ITEM && G_Cod1ScriptHealthOwner(ref) ) {
        if ( G_Cod1ScriptHealthPose(ref,angles,1) ) return 1;
        EntityError(error,size,"script health angles lost their live owner");return 0;
    }
    if ( ent->classname && !strcmp(ent->classname,"script_brushmodel") ) {
        if ( EntityBrushPose(ref,angles,1) ) return 1;
        EntityError(error,size,"angles require a live unparented inline brush and finite rotation");
        return 0;
    }
    turret=G_Cod1TurretFactoryOwns(ref);
    if(!angles||!ent->classname||ent->r.bmodel||
       !(turret||(C1SM_ScriptHull(ent)&&ent->s.eType==ET_GENERAL&&
           ((!ent->r.contents&&!strcmp(ent->classname,"script_origin"))||!strcmp(ent->classname,"script_model")))||
         (cod1CarbineSpawn&&cod1CarbineSpawnEpoch==cod1EntityEpoch&&ent->s.eType==ET_ITEM&&
          G_Cod1GscTestCarbineSpawnAllowed(ent->classname)&&ent->item&&ent->item->giType==IT_WEAPON&&ent->r.linked))) {
        EntityError(error,size,"angles require a current script entity, turret or native carbine item");return 0;
    }
    for ( i = 0; i < 3; ++i ) {
        if ( !isfinite( angles[i] ) ) {
            EntityError( error, size, "angles assignment requires three finite coordinates" );
            return 0;
        }
        copy[i] = angles[i];
    }
    if ( turret ) {
        if ( !G_Cod1TurretFactoryMove(ref,NULL,copy,0) ) {
            EntityError(error,size,"angles require a current turret allocation");
            return 0;
        }
    } else {
        G_SetAngle( ent, copy );
        VectorCopy( copy, ent->s.angles );
    }
    trap_LinkEntity( ent );
    if ( !EntityValidate( NULL, ref ) || (turret &&
        (!G_Cod1TurretFactoryMovable(ref)||memcmp(copy,ent->r.currentAngles,12)||
         memcmp(copy,ent->s.angles,12))) ) {
        EntityError( error, size, "entity retired or changed during angles assignment" );
        return 0;
    }
    if ( EntityDiagnosticsEnabled() ) {
        G_Printf( "[GSC R85] angles entity=%u generation=%u xyz=%.9g,%.9g,%.9g\n",
            (unsigned)ref->slot, (unsigned)ref->generation,
            (double)copy[0], (double)copy[1], (double)copy[2] );
    }
    return 1;
}

static int ScriptSetModelReady(const GscEntityRef *ref,ScriptModelThreadOwner *r) {
    if (!G_Cod1ScriptFrameEntered()) return 0;
    if (r->tree.key.lease) return G_Cod1ScriptTreeCurrent(ref,&r->tree);
    return !r->loading && !r->releasing && r->kind==1 &&
        ScriptModelThreadCurrent(ref,ref->generation);
}

/* Only probe the validated path returned by the model registry. An
 * absent optional model on a new, empty script_model gets no topology.
 * Malformed assets and replacements of a live tree still fail normally. */
static int ScriptModelFilePresent(const char *path){
    fileHandle_t file=0;
    int length=trap_FS_FOpenFile(path,&file,FS_READ);
    if(file)trap_FS_FCloseFile(file);
    if(length<0&&!file){
        G_Printf("^3WARNING: optional script model '%s' was not found\n",path);
        return 0;
    }
    return 1;
}

/* A spawn receipt is required. Registration failures are before the
 * native field prefix. A failed refresh after it cannot restore old fields. */
static int ScriptTreeSetModel(const GscEntityRef *input,const char *model) {
    GscEntityRef ref=*input;
    ScriptModelThreadOwner *r=scriptModelThreads+ref.slot;
    gentity_t *ent=g_entities+ref.slot;
    const char *path=NULL;
    int index=0,now=level.time,frame=level.framenum;
    uint64_t lease=r->tree.key.lease,revision=r->tree.revision;
    if (!model || r->editing || !ScriptSetModelReady(&ref,r)) return 0;
    if (*model) {
        int missing=0,prepared=1;
        r->loading=1;
        index=G_Cod1ScriptModelResolve(model,&path);
        if(!lease&&!r->parts.count&&!ent->s.modelindex&&index>0&&index<MAX_MODELS&&path&&
           !ScriptModelFilePresent(path))missing=1;
        /* Script precache creates a temporary model during map main,
         * calls setmodel, then deletes it. A later Actor attachment
         * needs the server resource as well as the model string. */
        if(!missing&&!lease&&r->born&&index>0&&index<MAX_MODELS&&path&&
           r->loading&&!memcmp(&r->owner,&ref,sizeof(ref))&&
           G_Cod1MapModelStarting(ref.epoch)){
            cod1ModelPrecache_t request;
            int slot;
            memset(&request,0,sizeof(request));
            request.version=COD1_PRECACHE_VERSION;request.bytes=sizeof(request);
            prepared=0;
            if(strlen(path)<sizeof(request.name)&&G_Cod1EntitySameAllocation(&ref)){
                strcpy(request.name,path);
                slot=trap_Cod1ModelPrecache(&request);
                prepared=slot>0&&slot<=COD1_PRECACHE_MODELS&&
                    G_Cod1MapModelStarting(ref.epoch)&&!strcmp(request.name,path);
            }
        }
        if (!r->loading || lease!=r->tree.key.lease ||
            memcmp(&r->owner,&ref,sizeof(ref))) return 0;
        r->loading=0;
        if (!prepared || index<=0 || index>=MAX_MODELS || !path || strlen(path)>=sizeof(((cod1ScriptModelRequest_t*)0)->path) ||
            level.time!=now || level.framenum!=frame || r->tree.revision!=revision ||
            !ScriptSetModelReady(&ref,r)) return 0;
        if(missing){
            if(lease||r->parts.count||ent->s.modelindex||!G_Cod1EntitySameAllocation(&ref))return 0;
            index=0;path=NULL;
        }
    }
    if (!lease) {
        if (!ScriptTreeBeginLease(&ref,r)) return 0;
        lease=r->tree.key.lease;
    }
    ActorNativeStaticInvalidateSource(&ref);
    ent->model=(char*)path;
    ent->s.modelindex=index;
    if (!ScriptTreeRefresh(&ref,r)) return 0;
    revision=r->tree.revision;
    trap_LinkEntity(ent);
    return lease==r->tree.key.lease && revision==r->tree.revision &&
        level.time==now && level.framenum==frame && G_Cod1ScriptFrameEntered() &&
        G_Cod1ScriptTreeCurrent(&ref,&r->tree) && ent->r.linked &&
        ent->s.modelindex==index && ent->model==path;
}

static int EntitySetModel( void *user, const GscEntityRef *ref,
                           const char *model, char *error, size_t size ) {
    gentity_t *ent;
    const char *stablePath = NULL;
    int index;
    (void)user;
    if ( !EntityValidate( NULL, ref ) ) {
        EntityError( error, size, "setmodel received a stale entity reference" );
        return 0;
    }
    if (!scriptModelThreads[ref->slot].tree.key.lease) {
        index = G_Cod1TurretFactorySetModel( ref, model, error, size );
        if ( index >= 0 ) return index;
    }
    if (scriptModelThreads[ref->slot].tree.key.lease || scriptModelThreads[ref->slot].born) {
        if (ScriptTreeSetModel(ref,model)) return 1;
        EntityError(error,size,"script model owner refused model refresh");
        return 0;
    }
    ent = &g_entities[ref->slot];
    if ( ent->classname && !strcmp( ent->classname, "script_vehicle" ) ) {
        GscEntityRef owner=*ref;
        if ( !G_Cod1VehicleSetModel( ref, model, error, size ) ) return 0;
        ActorNativeStaticInvalidateSource(&owner);
        return 1;
    }
    if ( !model || !ent->classname || strcmp( ent->classname, "script_model" ) ||
         !C1SM_ScriptHull(ent) || ent->r.bmodel || ent->s.eType != ET_GENERAL ||
         ent->s.density != COD1_SCRIPT_MODEL_NET_MARKER ) {
        EntityError( error, size, "setmodel requires a current script_model" );
        return 0;
    }
    index = G_Cod1ScriptModelResolve( model, &stablePath );
    /* Configstring reads/publication can cross a retirement or map boundary.
     * Never adopt the new occupant of the referenced slot, even after success. */
    if ( !EntityValidate( NULL, ref ) ) {
        EntityError( error, size, "entity retired during model registration" );
        return 0;
    }
    if ( index <= 0 || index >= MAX_MODELS || !stablePath ) {
        EntityError( error, size, "setmodel rejected the model path or full model table" );
        return 0;
    }
    ent = &g_entities[ref->slot];
    if ( !ent->classname || strcmp( ent->classname, "script_model" ) ||
         !C1SM_ScriptHull(ent) || ent->r.bmodel || ent->s.eType != ET_GENERAL ||
         ent->s.density != COD1_SCRIPT_MODEL_NET_MARKER ) {
        EntityError( error, size, "script_model changed eligibility during model registration" );
        return 0;
    }
    /* Collision bounds/contents are unchanged, so no unlink/link callback
     * is needed. Model name and snapshot index are committed together. */
    ActorNativeStaticInvalidateSource(ref);
    ent->model = (char *)stablePath;
    ent->s.modelindex = index;
    if ( EntityDiagnosticsEnabled() ) {
        G_Printf( "[GSC R85] setmodel entity=%u generation=%u index=%d model=%s\n",
            (unsigned)ref->slot, (unsigned)ref->generation, index, stablePath );
    }
    return 1;
}

const GscEntityAccessHost *G_Cod1EntityAccessHost( void ) {
    static const GscEntityAccessHost host = {
        NULL, EntitySetModel, EntityGetOrigin, EntityGetAngles, EntitySetAngles
    };
    return &host;
}

#include "g_cod1_actor_script_state.inc"
#include "g_cod1_actor_desired_angle.inc"
#include "g_cod1_actor_damage_direction.inc"
#include "g_cod1_actor_script_fields.inc"
#include "g_cod1_script_model_parts.inc"
#include "g_cod1_actor_attachment_queries.inc"
#include "g_cod1_actor_model_read.inc"
#include "g_cod1_actor_weapon_fields.inc"
#include "g_cod1_actor_grenade.inc"
#include "g_cod1_actor_favorite.inc"
#include "g_cod1_actor_teleport.inc"
#include "g_cod1_actor_badplace.inc"
#include "g_cod1_weapon_model.inc"
#include "g_cod1_anim_data.inc"
#include "g_cod1_animation_refs.inc"
#include "g_cod1_animation_start_origin.inc"
static int EntityHintStoragePrivate(const void *,size_t);
/* Pure late flags-reader output separation. No native/path authority. */
int G_Cod1LateDisconnectInputsPrivate(const void*p,size_t n){
 return ActorOverlap(p,n,&level,sizeof(level))||ActorOverlap(p,n,g_entities,sizeof(g_entities))||
  ActorOverlap(p,n,g_clients,sizeof(g_clients))||ActorOverlap(p,n,&cod1EntityEpoch,sizeof(cod1EntityEpoch))||
  ActorOverlap(p,n,cod1EntityGeneration,sizeof(cod1EntityGeneration))||ActorOverlap(p,n,cod1EntityRetired,sizeof(cod1EntityRetired))||
  ActorOverlap(p,n,&cod1EntityReady,sizeof(cod1EntityReady))||ActorOverlap(p,n,&cod1EntityActive,sizeof(cod1EntityActive))||
  ActorOverlap(p,n,cod1Actors,sizeof(cod1Actors))||ActorOverlap(p,n,cod1Sentients,sizeof(cod1Sentients))||
  ActorOverlap(p,n,cod1ActorByEntity,sizeof(cod1ActorByEntity))||ActorOverlap(p,n,cod1SentientByEntity,sizeof(cod1SentientByEntity))||
  ActorOverlap(p,n,&cod1ActorSerial,sizeof(cod1ActorSerial))||ActorOverlap(p,n,&cod1ActorCounter,sizeof(cod1ActorCounter))||
  ActorOverlap(p,n,&cod1SentientCounter,sizeof(cod1SentientCounter));
}
static int PlayerStockPrivate(const void*,size_t);
static int ActorSightPrivate(const void*,size_t);
int G_Cod1EntityStorageProtected(const void *pointer,size_t size) {
    const void *p=pointer;
    size_t n=size;
    int checkFixed=1,pageProbe=0;
#if defined(C1_ACTOR_STORAGE_ISSUED) && !defined(COD1_ENTITY_STORAGE_FULL)
    /* Two bits per x86 64 KiB page. Only a proven miss permits omission.
     * GAME is serialized. No borrowed addresses or caller results persist. */
    enum { C1_PAGE_NEW, C1_PAGE_EXACT, C1_PAGE_CLEAR };
    static uint32_t cod1EntityPageFacts[4096];
    const uintptr_t a=(uintptr_t)pointer;
    const unsigned spanPage=(unsigned)(a>>16), bitShift=(spanPage&15u)*2u;
    unsigned pageState=C1_PAGE_EXACT;
#endif
    if (!size) return 0;
#if defined(C1_ACTOR_STORAGE_ISSUED) && !defined(COD1_ENTITY_STORAGE_FULL)
    /* Page zero and the top page cannot form a full nonnull, nonwrapping
     * probe. All spans across page boundaries keep the exact path too. */
    if(spanPage && spanPage<65535u && size<=65536u-(a&65535u)){
        pageState=(cod1EntityPageFacts[spanPage>>4]>>bitShift)&3u;
        checkFixed=pageState!=C1_PAGE_CLEAR;
    }
#endif
    /* Every ordinary call retains the original refusal order. New readers,
     * external modules and mutable ranges belong on the !pageProbe path with
     * the original pointer,size. Only pure, fixed-lifetime interval tests
     * may use p,n. The second pass is reached after a complete negative. */
    for(;;){
        if(!pageProbe && ActorSightPrivate(pointer,size))return 1;
        if(checkFixed && (PlayerStockPrivate(p,n) ||
            PlacedFieldProofPrivate(p,n)))break;
        if(!pageProbe && G_Cod1Bsp592SealPrivate(pointer,size))return 1;
        if(checkFixed && (ActorOverlap(p,n,scriptModelThreads,sizeof(scriptModelThreads)) ||
            ActorOverlap(p,n,scriptPlaying,sizeof(scriptPlaying))))break;
        if(!pageProbe && (G_Cod1TurretFactoryPrivate(pointer,size) ||
            G_Cod1LateDisconnectPrivate(pointer,size) ||
            G_Cod1PlayerLifetimePrivate(pointer,size)))return 1;
        if(checkFixed && (WeaponClassnamePrivate(p,n) ||
            EntityLinkPrivate(p,n) ||
            ActorFactoryPrivate(p,n)))break;
        if(!pageProbe && ActorModelReadStoragePrivate(pointer,size))return 1;
        if(checkFixed && (ActorAttachmentStoragePrivate(p,n) ||
            DeleteStoragePrivate(p,n) ||
            RuntimeActorDeletePrivate(p,n)))break;
        if(!pageProbe && TurretStoragePrivate(pointer,size))return 1;
        if(checkFixed && G_Cod1DroppedItemStorageProtected(p,n))break;
        if(!pageProbe && (ActorControllerPrivate(pointer,size) ||
            ActorNormalPrivate(pointer,size) ||
            ActorScriptStatePrivate(pointer,size)))return 1;
        if(checkFixed && EntityHintStoragePrivate(p,n))break;
        if(!pageProbe && FreshStoragePrivate(pointer,size))return 1;
        if(checkFixed && (ActorOverlap(p,n,&cod1CarbineSpawn,sizeof(cod1CarbineSpawn)) ||
            ActorOverlap(p,n,&cod1CarbineSpawnEpoch,sizeof(cod1CarbineSpawnEpoch)) ||
            G_Cod1ItemLifecycleStorageProtected(p,n) ||
            G_Cod1YawMotionStorageProtected(p,n)))break;
        if(!pageProbe && G_Cod1NativeGrenadeStorageProtected(pointer,size))return 1;
        if(checkFixed && ActorOverlap(p,n,G_Cod1GrenadePlayerNativeHost(),sizeof(GscPlayerNativeHost)))break;
        if(!pageProbe && StartOriginPrivate(pointer,size))return 1;
        if(checkFixed && (ActorOverlap(p,n,G_Cod1EntityHost(),sizeof(GscEntityHost)) ||
            ActorOverlap(p,n,G_Cod1EntityAccessHost(),sizeof(GscEntityAccessHost)) ||
            ActorOverlap(p,n,G_Cod1EntityControlHost(),sizeof(GscEntityControlHost)) ||
            ActorOverlap(p,n,G_Cod1ActorThreadAuthorityHost(),sizeof(GscThreadEntityAuthorityHost)) ||
            ActorOverlap(p,n,G_Cod1ScriptThreadAuthorityHost(),sizeof(GscThreadEntityAuthorityHost)) ||
            ActorOverlap(p,n,&g_gametype,sizeof(g_gametype))))break;
#if defined(C1_ACTOR_STORAGE_ISSUED) && !defined(COD1_ENTITY_STORAGE_FULL)
        /* Protect the page table after the existing owners, before publication. */
        if(!pageProbe && ActorOverlap(pointer,size,cod1EntityPageFacts,sizeof(cod1EntityPageFacts)))return 1;
        if(pageProbe){
            cod1EntityPageFacts[spanPage>>4]|=(uint32_t)C1_PAGE_CLEAR<<bitShift;
            return 0;
        }
        if(pageState==C1_PAGE_NEW){
            p=(const void *)(a&~(uintptr_t)65535u);
            n=65536u;
            pageProbe=1;
            continue;
        }
#endif
        return 0;
    }
#if defined(C1_ACTOR_STORAGE_ISSUED) && !defined(COD1_ENTITY_STORAGE_FULL)
    if(pageProbe){
        /* An occupied page says nothing about holes within that page. */
        cod1EntityPageFacts[spanPage>>4]|=(uint32_t)C1_PAGE_EXACT<<bitShift;
        return 0;
    }
#endif
    return 1;
}

#include "g_cod1_actor_inherited_entry.inc"
#include "g_cod1_actor_thread_authority.inc"
#include "g_cod1_actor_projected_entry.inc"
#include "g_cod1_actor_bootstrap_services.inc"
#include "g_cod1_actor_placed_entry.inc"
#include "g_cod1_actor_bsp_construction.inc"
#include "g_cod1_actor_aitype_resources.inc"
#include "g_cod1_actor_entity_hooks.inc"

/* R91 controls are an explicitly selected superset, never a relaxation of
 * the earlier access host. Metadata is copied and visibility retains the
 * entity's collision, type, model, link and event/sound transmission. */
static int EntityGetString( void *user, const GscEntityRef *ref,
                            const char *field, char *out, size_t outSize,
                            int *found, char *error, size_t size ) {
    const char *value;
    size_t length;
    (void)user;
    if ( !field || !out || !outSize || !found ||
         !EntityValidate( NULL, ref ) ) {
        EntityError( error, size, "metadata read received a stale reference or missing output" );
        return 0;
    }
    if ( !strcmp( field, "target" ) ) {
        value = g_entities[ref->slot].target;
    } else if ( !strcmp( field, "targetname" ) ) {
        value = g_entities[ref->slot].targetname;
    } else {
        EntityError( error, size, "metadata read supports only target and targetname" );
        return 0;
    }
    if ( !value ) {
        out[0] = '\0';
        *found = 0;
        return 1;
    }
    /* Do not silently truncate an authored target into a different entity's
     * name. An explicit empty string remains a defined string, unlike NULL. */
    for ( length = 0; length < outSize && value[length]; ++length ) {}
    if ( length == outSize ) {
        EntityError( error, size, "metadata string exceeds the output capacity" );
        return 0;
    }
    memcpy( out, value, length + 1 );
    *found = 1;
    return 1;
}

/* GAME entity fields 6 and 7 share a type-4 setter.  Select the pair
 * through the common runtime field host, including non-Actor entities.
 * Older control-only callers still have their original read capability. */
static const char *EntityTargetName(const char *field) {
    if (!field || (*field != 't' && *field != 'T')) return NULL;
    if (!Q_stricmp(field, "target")) return "target";
    if (!Q_stricmp(field, "targetname")) return "targetname";
    return NULL;
}

static int EntityRuntimeFieldClassify(void *user, const GscEntityRef *ref,
    const char *name, char *error, size_t size) {
    if (!EntityTargetName(name)) return ActorScriptClassify(user, ref, name, error, size);
    if (!EntityValidate(NULL, ref)) {
        EntityError(error, size, "target field requires a live entity");
        return -1;
    }
    return GSC_ENTITY_FIELD_VALUE;
}

#include "../cod1_gsc/gsc_actor_field_index.h"
#if C1_ACTOR_FIELDS
/* Supplement the shared class-0 spelling list with the existing reference
 * and control names. origin and angles still use the bridge, not this table. */
static const char *const actorFieldNames[]={
    "enemy","grenade","target","targetname",
#include "../cod1_gsc/gsc_entity_native_fields.inc"
};
static unsigned ActorFieldLower(unsigned char ch){
    return ch>='A'&&ch<='Z'?ch+('a'-'A'):ch;
}
static unsigned ActorFieldSlot(const char *name,size_t n){
    /* Nonempty, NUL-terminated VM span. A one-letter name has name[1]==0. */
    return (ActorFieldLower(name[0])+5u*ActorFieldLower(name[1])+
            23u*ActorFieldLower(name[n-1])+15u*(unsigned)n)&511u;
}
/* Once per binding. No cached names from scripts, owners, allocations,
 * generations or field values. Fail closed to the legacy classifier on
 * ANY collision or unsupported change to the authoritative list. */
void G_Cod1BuildActorFieldIndex(GscActorFieldIndex *index){
    unsigned i,k;
    const size_t count=sizeof(actorFieldNames)/sizeof(actorFieldNames[0]);
    memset(index,0,sizeof(*index));
    if(count>255)return;
    for(i=0;i<count;++i){
        const char *s=actorFieldNames[i];
        size_t n=strlen(s);
        if(!n||n>=128)return;
        k=ActorFieldSlot(s,n);
        if(index->slot[k])return;
        index->slot[k]=(unsigned char)(i+1);
        if(!Q_stricmp(s,"favoriteenemy"))index->favorite=(unsigned char)(i+1);
    }
    index->ready=index->favorite!=0;
}
/* Only a held native entry with a checked spawner-only cohort can call
 * this function. Exactly one allocation read, also on dynamic misses. */
int G_Cod1ActorFieldKind(const GscActorFieldIndex *index,const GscEntityRef *ref,
    const char *name,size_t n,char *error,size_t size){
    unsigned id;
    if(!EntityValidate(NULL,ref)){
        EntityError(error,size,EntityTargetName(name)?"target field requires a live entity":
                    "native field namespace requires current ready-map identity");
        return -1;
    }
    id=index->slot[ActorFieldSlot(name,n)];
    if(!id||Q_stricmp(name,actorFieldNames[id-1]))return GSC_ENTITY_FIELD_DYNAMIC;
    if(id<=2)return GSC_ENTITY_FIELD_REFERENCE;
    if(id==index->favorite)return GSC_ENTITY_FIELD_ASSIGNABLE_REFERENCE;
    return GSC_ENTITY_FIELD_VALUE;
}
#endif

/* ActorInheritedCertificate calls EntityValidate directly. Its normal
 * allocation path and both lease indices are local reads. A vehicle
 * reservation can cross into a separate publication provider. */
int G_Cod1PlacedActorReader(const GscEntityExecutionCertificate*cert){
    return cert&&cert->current==ActorInheritedCertificate&&
        cert->owner.slot<MAX_GENTITIES&&!cod1ScriptReservation[cert->owner.slot];
}
/* Both admissions need the exact native allocator and Actor certificate.
 * Reserved script vehicles may query a distinct publication owner. */
int G_Cod1NativeActorReader(const GscEntityHost *entities,const GscEntityRef *owner,
    const GscReadOnlyContext *scan){
    return scan->actor_current==ActorInheritedCertificate&&
        entities->validate==EntityValidate&&!entities->user&&
        owner->slot<MAX_GENTITIES&&!cod1ScriptReservation[owner->slot];
}
int G_Cod1NativeActorClassifier(const GscEntityFieldHost *fields,const GscEntityHost *entities,
    const GscEntityRef *owner,const GscReadOnlyContext *scan){
    return fields->classify==EntityRuntimeFieldClassify&&!fields->user&&
        G_Cod1NativeActorReader(entities,owner,scan);
}

static int EntityTargetStorage(const void *p, size_t n) {
    return ActorOverlap(p, n, g_entities, sizeof(*g_entities) * MAX_GENTITIES) ||
           ActorOverlap(p, n, cod1EntityNativeStatic, sizeof(cod1EntityNativeStatic));
}

static int EntityRuntimeFieldRead(void *user, const GscEntityRef *ref, const char *name,
    GscStringCastValue *out, char *error, size_t size) {
    const char *field = EntityTargetName(name);
    GscStringCastValue value = {0};
    int found;
    if (!field) return ActorTrainingRead(user, ref, name, out, error, size);
    if (!ref || !out || !ActorArguments(ref, sizeof(*ref), out, sizeof(*out), error, size) ||
        ActorOverlap(ref, sizeof(*ref), out, sizeof(*out)) ||
        EntityTargetStorage(out, sizeof(*out)) || EntityTargetStorage(error, size))
        return 0;
    if (!EntityGetString(NULL, ref, field, value.string, sizeof(value.string), &found, error, size))
        return 0;
    value.type = found ? 1 : 0;
    *out = value;
    return 1;
}

static int EntityRuntimeFieldWrite(void *user, const GscEntityRef *ref, const char *name,
    const GscStringCastValue *value, char *error, size_t size) {
    const char *field = EntityTargetName(name);
    GscEntityRef owner;
    GscStringCastResult text;
    cod1NativeStaticText_t copy, *cell;
    cod1EntityNativeStaticRecord_t *row;
    gentity_t *entity;
    int target;
    if (!field) return ActorTrainingWrite(user, ref, name, value, error, size);
    if (!ref || !value || !ActorArguments(ref, sizeof(*ref), value, sizeof(*value), error, size) ||
        EntityTargetStorage(error, size) || !EntityValidate(NULL, ref)) return 0;
    /* A vehicle can publish a replacement script identity.  Validate it
     * first, then store and retire the string by physical allocation. */
    owner = *ref;
    owner.generation = cod1EntityGeneration[ref->slot];
    if (!G_Cod1EntitySameAllocation(&owner) || level.spawning || level.restarted) return 0;
    row = &cod1EntityNativeStatic[owner.slot];
    if (row->owner.epoch && !ActorRefEqual(&row->owner, &owner)) return 0;
    if (GscStringCast(value, &text, error, size) != 1 ||
        !NativeStaticTextCapture(text.string, &copy)) return 0;

    /* No dispatch from validation through publication.  Replace one cell,
     * retain its sibling and BSP extras and never create source authority.
     * Live static snapshots already read these two cells from the entity. */
    target = !strcmp(field, "target");
    entity = &g_entities[owner.slot];
    cell = target ? &row->stored.target : &row->stored.targetname;
    row->owner = owner;
    row->stored.entity = owner;
    row->everChanged = 1;
    *cell = copy;
    if (target) entity->target = cell->text;
    else entity->targetname = cell->text;
    return 1;
}

const GscEntityFieldHost *G_Cod1ActorTrainingFieldHost(void) {
    static const GscEntityFieldHost host = {
        NULL, EntityRuntimeFieldClassify, EntityRuntimeFieldRead, EntityRuntimeFieldWrite,
        ActorRuntimeReadReference, ActorRuntimeWriteReference
    };
    return &host;
}

/* CS_MODELS has 256 slots, but BSP inline indices use the separate existing
 * 9-bit namespace. Handles 510/511 are temporary collision shapes. Check
 * the authored positive inline spelling against the stored numeric model;
 * the spawn-time CM binding already validated the current world's count. */
static int EntityControlInlineModel( const gentity_t *ent ) {
    const char *digit;
    int index = 0;
    if ( !ent || !ent->model || ent->model[0] != '*' || !ent->model[1] ||
         ent->s.modelindex <= 0 || ent->s.modelindex >= MAX_INLINE_MODELS ) {
        return 0;
    }
    for ( digit = ent->model + 1; *digit; ++digit ) {
        int value = *digit - '0';
        if ( value < 0 || value > 9 ||
             index > ( MAX_INLINE_MODELS - 1 - value ) / 10 ) {
            return 0;
        }
        index = index * 10 + value;
    }
    return index > 0 && index == ent->s.modelindex;
}

#include "g_cod1_r200_collision_owner.inc"
static int EntityVisibilityEligible( const gentity_t *ent ) {
    if ( !ent || !ent->classname || ent->client ||
         ent->s.number < MAX_CLIENTS || ent->s.number >= ENTITYNUM_MAX_NORMAL ) {
        return 0;
    }
    if ( !strcmp( ent->classname, "script_model" ) ) {
        return ent->s.eType == ET_GENERAL &&
            ent->s.density == COD1_SCRIPT_MODEL_NET_MARKER &&
            !ent->r.bmodel && C1SM_ScriptHull(ent);
    }
    if ( !strcmp( ent->classname, "script_origin" ) ) {
        return ent->s.eType == ET_GENERAL && !ent->s.modelindex &&
            !ent->r.bmodel && !ent->r.contents;
    }
    if ( !strcmp( ent->classname, "script_brushmodel" ) ) {
        return ent->s.eType == ET_MOVER && ent->r.bmodel &&
            ent->s.solid == SOLID_BMODEL &&
            EntityControlInlineModel( ent );
    }
    return 0;
}

int G_Cod1EntityReadModelField(const GscEntityRef *input,GscStringCastValue *out,char *error,size_t size) {
    GscEntityRef ref;
    GscStringCastValue result = {0};
    char text[MAX_STRING_CHARS];
    gentity_t *ent;
    int index;
    if (!input || !out || !ActorArguments(input,sizeof(*input),out,sizeof(*out),error,size) ||
        ActorOverlap(input,sizeof(*input),out,sizeof(*out))) return 0;
    ref = *input;
    if (!EntityValidate(NULL,&ref)) return 0;
    ent = &g_entities[ref.slot];
    if (!ent->classname || strcmp(ent->classname,"script_model"))
        return G_Cod1ActorReadModelField(input,out,error,size);
    if (!EntityVisibilityEligible(ent)) return 0;
    index = ent->s.modelindex;
    if (index < 0 || index >= MAX_MODELS) return 0;
    /* GAME 41C42 reads the current model configstring, including slot zero. */
    memset(text,0xa5,sizeof(text));
    trap_GetConfigstring(CS_MODELS+index,text,sizeof(text));
    if (!EntityValidate(NULL,&ref) || memcmp(input,&ref,sizeof(ref)) ||
        !ent->classname || strcmp(ent->classname,"script_model") ||
        !EntityVisibilityEligible(ent) || ent->s.modelindex != index ||
        !memchr(text,0,sizeof(text)) || strlen(text) >= sizeof(result.string)) return 0;
    result.type = 1;
    strcpy(result.string,text);
    *out = result;
    return 1;
}

#include "g_cod1_entity_hints.inc"
#include "g_cod1_model_flags.inc"
static int EntityVisibilityPlaced(const GscEntityRef *ref);
static int ScriptItemSetVisible(const GscEntityRef *,int);
/* A pair of live Actors can hide for one frame while a synchronized
 * animation is prepared. Only change the draw bit. The allocation,
 * collision body and current Actor remain available to the script. */
static int EntityVisibilityActor(const GscEntityRef *ref){
    cod1ActorLease_t lease;
    const gentity_t *e;
    if(!ref||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL)return 0;
    e=g_entities+ref->slot;
    return e->s.number==(int)ref->slot&&!e->client&&!e->r.bmodel&&ActorGoalLease(ref,&lease);
}
static int EntitySetVisible( void *user, const GscEntityRef *ref,
                             int visible, char *error, size_t size ) {
    gentity_t *ent;
    (void)user;
    if ( ( visible != 0 && visible != 1 ) ||
         !EntityValidate( NULL, ref ) ) {
        EntityError( error, size, "visibility requires a live reference and a boolean value" );
        return 0;
    }
    ent = &g_entities[ref->slot];
    if ( ent->s.eType == ET_ITEM ) {
        if ( ScriptItemSetVisible(ref,visible) ) return 1;
        EntityError( error, size, "visibility requires a current script weapon" );
        return 0;
    }
    if ( !EntityVisibilityEligible( ent ) && !EntityVisibilityPlaced(ref) &&
         !EntityVisibilityActor(ref) ) {
        /* Hide leaves the vehicle active. The script can still read its
         * pose, use attached effects and replace the image with a wreck.
         * A detached wreck has its own receipt after the row is reused. */
        GscEntityExecutionCertificate owner;
        if ( !(ent->classname && !strcmp(ent->classname,"script_vehicle") &&
               G_Cod1VehicleThreadRead(ref,&owner)) && !G_Cod1VehicleBodyPublished(ref) ) {
            EntityError( error, size, "visibility requires a supported CoD script entity" );
            return 0;
        }
    }
    /* GAME 33070 / 330C0 change the entity flag only. As in 1EF74,
     * G_RunFrameEntity transfers it to the non-client snapshot on visit.
     * A call after this entity's turn belongs to the next visit. */
    if ( visible ) ent->flags &= ~FL_NODRAW;
    else ent->flags |= FL_NODRAW;
    return 1;
}

static int EntityTriggerOriginEligible( const gentity_t *ent ) {
    if ( !ent || !ent->classname || ent->client ||
         ent->s.number < MAX_CLIENTS || ent->s.number >= ENTITYNUM_MAX_NORMAL ||
         ent->spawnflags || !ent->r.linked || !ent->r.bmodel ||
         ent->r.contents != CONTENTS_TRIGGER || !EntityControlInlineModel( ent ) ||
         ent->s.eType != ET_INVISIBLE || !( ent->r.svFlags & SVF_NOCLIENT ) ) {
        return 0;
    }
    if ( !strcmp( ent->classname, "trigger_use" ) ) {
        return ent->use == G_Cod1TriggerUse && !ent->touch;
    }
    if ( !strcmp( ent->classname, "trigger_multiple" ) ) {
        return ent->touch == G_Cod1TriggerMultipleTouch && !ent->use;
    }
    return 0;
}

static int EntityControlSetOrigin( void *user, const GscEntityRef *ref,
                                   const float origin[3], char *error, size_t size ) {
    gentity_t *ent;
    vec3_t position;
    int i,role;
    entityShared_t before;
    if ( !EntityValidate( NULL, ref ) ) {
        EntityError( error, size, "control origin received a stale entity reference" );
        return 0;
    }
    ent = &g_entities[ref->slot];
    role=ent->r.bmodel?G_Cod1PathTriggerRole(ref):0;
    /* Only the R50B constructor can prove an absent model key. The role
     * rechecks both that absence and its bound zero model after relink. */
    if(role&&!(role==2&&!ent->model&&!ent->s.modelindex)&&!EntityControlInlineModel(ent)){
        EntityError(error,size,"trigger has an invalid explicit inline model");
        return 0;
    }
    if ( !role && !EntityTriggerOriginEligible( ent ) ) {
        /* Existing nonsolid script entity semantics remain owned by the
         * accepted R84 path. Solid brushes and actors still reach its refusal. */
        return EntitySetOrigin( user, ref, origin, error, size );
    }
    if ( !origin ) {
        EntityError( error, size, "control origin requires three finite coordinates" );
        return 0;
    }
    for ( i = 0; i < 3; ++i ) {
        if ( !isfinite( origin[i] ) ) {
            EntityError( error, size, "control origin requires three finite coordinates" );
            return 0;
        }
        position[i] = origin[i];
    }
    /* This changes an admitted invisible nonsolid trigger's query position,
     * not a solid mover's pushing behavior. Link computes its current bounds.
     * No entity pointer is used after a callback until identity is checked. */
    before=ent->r;
    G_SetOrigin( ent, position );
    VectorCopy( position, ent->s.origin );
    trap_LinkEntity( ent );
    if ( !EntityValidate( NULL, ref ) ) {
        EntityError( error, size, "trigger retired during position update" );
        return 0;
    }
    if ( role ? ((!(role==2&&!ent->model&&!ent->s.modelindex)&&!EntityControlInlineModel(ent))||
                   memcmp(ent->s.origin,position,12)||
                   !G_Cod1PathTriggerRelink(ref,role,&before,position,before.currentAngles)) :
                 !EntityTriggerOriginEligible( &g_entities[ref->slot] ) ) {
        EntityError( error, size, "trigger changed eligibility during position update" );
        return 0;
    }
    return 1;
}

static int EntityControlOriginField( void *user, const GscEntityRef *ref,
                                     const float origin[3], char *error, size_t size ) {
    if ( ref && ref->slot && EntityValidate(NULL,ref) &&
         g_entities[ref->slot].classname &&
         !strcmp(g_entities[ref->slot].classname,"script_vehicle") ) {
        if ( G_Cod1VehicleOriginField(ref,origin) ) return 1;
        EntityError(error,size,"vehicle origin field lost its body, trajectory or current program");
        return 0;
    }
    if ( ref && ref->slot && G_Cod1TurretFactoryOwns(ref) ) {
        if ( EntityValidate(NULL,ref) && G_Cod1TurretFactorySetOrigin(ref,origin) ) return 1;
        EntityError(error,size,"turret origin field requires a live factory body and finite position");
        return 0;
    }
    if ( !ref || ref->slot ) return EntityControlSetOrigin(user,ref,origin,error,size);
    if ( EntityValidate(NULL,ref) && G_Cod1PlayerSetOrigin(ref,origin,0) ) return 1;
    EntityError(error,size,"player origin field requires a current client and finite position");
    return 0;
}

const GscEntityControlHost *G_Cod1EntityControlHost( void ) {
    static const GscEntityControlHost host = {
        NULL, EntityGetString, EntitySetVisible, EntityControlSetOrigin, EntityControlOriginField
    };
    return &host;
}

/* R93 retains its own reentry and membership checks. Both lookups use
 * the same field projection and preserve the original ascending slot scan. */
static int cod1EntityCollectionBusy, cod1EntityCollectionReentered;

static int EntityCollectionOverlap( const void *a, size_t aSize,
                                     const void *b, size_t bSize ) {
    uintptr_t startA = (uintptr_t)a, startB = (uintptr_t)b;
    if ( !a || !b || !aSize || !bSize ) return 0;
    /* Subtraction avoids wrapping an end address for caller-provided sizes. */
    return startA <= startB ? startB - startA < aSize : startA - startB < bSize;
}

static int EntityCollectionContext( uint64_t epoch, int entityCount ) {
    return !cod1EntityCollectionReentered && cod1EntityReady &&
        cod1EntityActive && epoch && epoch == cod1EntityEpoch &&
        entityCount >= 0 && entityCount <= MAX_GENTITIES &&
        entityCount == level.num_entities && !level.spawning &&
        G_Cod1MapEntities() && g_gametype.integer == GT_SINGLE_PLAYER;
}

/* R131 pure ready-map lease; empty spawner arrays still require MapReady. */
int G_Cod1EntityCollectionReady( uint64_t epoch, int entityCount ) {
    return EntityCollectionContext( epoch, entityCount );
}

#include "g_cod1_entity_number_host.inc"

static int EntityCollectionMode( uint64_t epoch, int entityCount, int *capturedMode ) {
    int mode;
    /* Every trap is a possible lifecycle boundary. The final collection scan
     * runs after these callbacks, so no engine pointer crosses a callback. */
    if ( !EntityCollectionContext( epoch, entityCount ) ||
         G_Cod1GscFeature47(C1CP47_F_ENABLE) != 1 ||
         !EntityCollectionContext( epoch, entityCount ) ||
         trap_Cvar_VariableIntegerValue( "savegame_loading" ) != 0 ||
         !EntityCollectionContext( epoch, entityCount ) ) {
        return 0;
    }
    /* R193 FIX1: the shipped mode40 Session already supplies collections.
     * Admit that selected capability here too; keep every lifecycle check
     * and the two-sample mode fence. No blanket future-mode admission. */
    mode = G_Cod1GscFeature47(C1CP47_F_MODE);
    if ( !EntityCollectionContext( epoch, entityCount ) ||
         ( mode != 8 && mode != 9 && mode != 10 && mode != 11 && mode != 12 && mode != 13 && mode != 15 && mode != 16 && mode != 17 && mode != 18 && (mode != 19 && mode != 20) && mode != 30 && mode != 31 && mode != 40 && (mode!=41&&mode!=42&&mode!=43) ) ||
         ( *capturedMode && mode != *capturedMode ) ) return 0;
    /* The second sampling round must preserve the first admitted capability.
     * Later selected supersets include arrays, but switching modes cannot continue one lookup. */
    *capturedMode = mode;
    return 1;
}

typedef char Cod1CollectionSlotCount[(MAX_GENTITIES==GSC_MAP_ENTITY_SLOTS)?1:-1];
static int EntityLookupArray( void *user, const char *name, const char *field,
                              GscEntityRef *out, size_t capacity, size_t *count,
                              char *error, size_t size ) {
    GscEntityRef snapshot[MAX_GENTITIES];
    uint64_t epoch;
    char copiedName[128];
    C1LookupField selected;
    int entityCount, i, success = 0, overlappingError, capturedMode = 0;
    size_t length, matches = 0, seen = 0, outputBytes;
    const char *failure = "collection requires a ready selected collection mode on a CoD SP map";
    (void)user;
    /* Check error aliases before every early refusal, including reentry. The
     * cap is bounded here even for a malformed capacity, avoiding overflow. */
    outputBytes = ( capacity > MAX_GENTITIES ? MAX_GENTITIES : capacity ) * sizeof( *out );
    overlappingError = EntityCollectionOverlap( out, outputBytes, error, size ) ||
        EntityCollectionOverlap( count, sizeof( *count ), error, size );
    if ( cod1EntityCollectionBusy ) {
        /* Refuse the nested call and poison its outer operation too: a trap
         * must not let a second lookup publish a different map incarnation. */
        cod1EntityCollectionReentered = 1;
        if ( !overlappingError ) EntityError( error, size, "entity collection lookup reentered" );
        return 0;
    }
    if ( overlappingError ) return 0;
    if ( !name || !field || !out || !count || !capacity ||
         capacity > MAX_GENTITIES ) {
        EntityError( error, size, "collection requires bounded output and count" );
        return 0;
    }
    /* Distinct output regions are necessary for atomic count/ref publication. */
    if ( EntityCollectionOverlap( out, capacity * sizeof( *out ), count, sizeof( *count ) ) ) {
        EntityError( error, size, "collection output and count overlap" );
        return 0;
    }
    selected=EntitySearchField(field);
    if(!EntitySearchReady(selected)){
        EntityError(error,size,"getentarray field is outside the selected native string-field domain");
        return 0;
    }
    for ( length = 0; length < sizeof( copiedName ) && name[length]; ++length ) {}
    if ( length == sizeof( copiedName ) ) {
        EntityError( error, size, "collection name exceeds 127 bytes" );
        return 0;
    }
    memcpy( copiedName, name, length + 1 );
    epoch = cod1EntityEpoch;
    entityCount = level.num_entities;
    cod1EntityCollectionBusy = 1;
    cod1EntityCollectionReentered = 0;
    if ( !EntityCollectionContext( epoch, entityCount ) ) goto done;
    for ( i = 0; i < entityCount; ++i ) {
        int found=EntitySearchMatches((unsigned)i,selected,copiedName);
        if(found<0){failure="collection string field has no bounded value";goto done;}
        if(!found)continue;
        if ( matches == capacity ) {
            failure = "entity collection exceeds output capacity";
            goto done;
        }
        snapshot[matches].epoch = epoch;
        snapshot[matches].slot = (uint32_t)i;
        snapshot[matches].generation = EntityScriptGeneration((unsigned)i);
        if ( !EntityValidate( NULL, &snapshot[matches] ) ) {
            failure = "collection member has no current allocation identity";
            goto done;
        }
        ++matches;
    }
    if ( !EntityCollectionMode( epoch, entityCount, &capturedMode ) ||
         !EntityCollectionMode( epoch, entityCount, &capturedMode ) || !EntitySearchReady(selected) ) goto done;
    /* Recheck the complete membership, not merely the old references. A trap
     * may rename/add/remove a member without changing level.num_entities.
     * Validation and publication below have no engine callbacks between them. */
    for ( i = 0; i < entityCount; ++i ) {
        int found=EntitySearchMatches((unsigned)i,selected,copiedName);
        if(found<0){failure="collection string field has no bounded value";goto done;}
        if(!found)continue;
        if ( seen >= matches || snapshot[seen].slot != (uint32_t)i ||
             !EntityValidate( NULL, &snapshot[seen] ) ) {
            failure = "entity collection changed during lookup";
            goto done;
        }
        ++seen;
    }
    if ( seen != matches || !EntityCollectionContext( epoch, entityCount ) ) {
        failure = "entity collection changed during lookup";
        goto done;
    }
    if ( matches ) memcpy( out, snapshot, matches * sizeof( *out ) );
    *count = matches;
    success = 1;
done:
    cod1EntityCollectionBusy = 0;
    cod1EntityCollectionReentered = 0;
    if ( !success ) EntityError( error, size, failure );
    return success;
}

const GscEntityCollectionHost *G_Cod1EntityCollectionHost( void ) {
    static const GscEntityCollectionHost host = { NULL, EntityLookupArray };
    return &host;
}

/* The original isalive tests an actor state word when an actor exists, and
 * otherwise tests entity health > 0. Its issentient tests a separate sentient
 * pointer, which player initialization allocates independently of the client.
 * The constructor now owns a separate serial-checked Sentient component.
 * Original200308C0 tests entity+10c, independently of actor health/AI state.
 * Admit that genuine allocation plus ordinary nonactor entities and the
 * canonical native SP player; reject
 * authoritative retained cast/bot state instead of inventing CoD AI meaning.
 * No classname, network eType, positive health or arbitrary client pointer
 * is accepted as evidence of an actor or player. */
static int EntityPredicateRead( const GscEntityRef *entity, int sentient,
                                int *out, char *error, size_t size ) {
    GscEntityRef ref;
    const gentity_t *ent;
    int value, player = 0;
    /* A refused read must not clobber its output or borrowed identity through
     * an aliased diagnostic buffer. The separate output/ref alias is copied
     * safely below and is allowed. */
    if ( EntityCollectionOverlap( out, sizeof( *out ), error, size ) ||
         EntityCollectionOverlap( entity, sizeof( *entity ), error, size ) ) return 0;
    /* A selected entity predicate is pure even for an expired input.
     * Refuse private destinations before the stale-reference false result or
     * any diagnostic can publish there. A local ref/output alias stays valid. */
    if(ActorGoalPrivate(entity,sizeof(*entity))||ActorGoalPrivate(out,sizeof(*out))||ActorGoalPrivate(error,size)||
       ActorGenericPrivate(entity,sizeof(*entity))||ActorGenericPrivate(out,sizeof(*out))||ActorGenericPrivate(error,size))return 0;
    if ( !entity || !out ) {
        EntityError( error, size, "entity predicate requires a reference and output" );
        return 0;
    }
    /* An output may alias the borrowed reference. Snapshot it before any
     * output/error publication, and retain no caller or engine pointer. */
    ref = *entity;
    if ( !cod1EntityReady || !cod1EntityActive || level.spawning ||
         level.num_entities < MAX_CLIENTS || level.num_entities > MAX_GENTITIES ||
         !G_Cod1MapEntities() || g_gametype.integer != GT_SINGLE_PLAYER ) {
        EntityError( error, size, "entity predicate requires a ready fresh CoD SP map" );
        return 0;
    }
    if ( !EntityValidate( NULL, &ref ) ) {
        /* This false result is the bounded port lifetime policy, not proof of
         * how the unavailable original VM treats a freed entity value. */
        *out = 0;
        return 1;
    }
    ent = &g_entities[ref.slot];
    if ( ent->r.svFlags & ( SVF_CASTAI | SVF_BOT ) || ent->aiCharacter ||
         ent->aiAttributes || ent->AIScript_AlertEntity || ent->aiInactive ) {
        EntityError( error, size, "entity predicate requires a confirmed CoD nonactor or player; retained AI is unsupported" );
        return 0;
    }
    if ( ent->client ) {
        /* Check the complete native binding before dereferencing a client.
         * Reserved empty client slots and arbitrary/foreign pointers are not
         * player objects. A dead connected player remains sentient. */
        if ( !level.clients || level.maxclients <= 0 ||
             level.maxclients > MAX_CLIENTS || ref.slot >= MAX_CLIENTS ||
             ref.slot >= (uint32_t)level.maxclients ||
             ent->client != &level.clients[ref.slot] ||
             ent->client->pers.connected != CON_CONNECTED ||
             ent->client->ps.aiChar ||
             ( ent->aiName && strcmp( ent->aiName, "player" ) ) ) {
            EntityError( error, size, "entity predicate has no confirmed native SP player binding" );
            return 0;
        }
        player = 1;
    } else {
        if ( ref.slot < MAX_CLIENTS ) {
            EntityError( error, size, "entity predicate has no native binding for a reserved client slot" );
            return 0;
        }
        if ( ent->aiName ) {
            EntityError( error, size, "entity predicate cannot classify retained named AI as a CoD nonactor" );
            return 0;
        }
    }
    if(cod1SentientByEntity[ref.slot]||cod1ActorByEntity[ref.slot]){
        cod1ActorLease_t lease;const cod1SentientRecord_t *owned;uint32_t index;
        if(!cod1SentientByEntity[ref.slot]||
           (index=cod1SentientByEntity[ref.slot]-1)>=COD1_SENTIENT_CAPACITY){
            EntityError(error,size,"issentient owned component index is inconsistent");return 0;}
        owned=cod1Sentients+index;
        if(owned->kind!=(uint32_t)(player?COD1_ACTOR_LEASE_PLAYER:COD1_ACTOR_LEASE_ACTOR)||
           (player&&cod1ActorByEntity[ref.slot])){
            EntityError(error,size,"issentient owned component kind is inconsistent");return 0;}
        memset(&lease,0,sizeof(lease));
        lease.entity=ref;lease.serial=owned->serial;lease.actorIndex=owned->actorIndex;
        lease.sentientIndex=index;lease.kind=owned->kind;
        if(!ActorLeaseValid(&lease)){
            EntityError(error,size,"issentient owned component identity is inconsistent");return 0;}
        /* Sentient presence is independent of Actor life. For isalive the
         * original Actor branch reads +2A4, represented by the existing owned
         * local-defaults cell. Do not substitute entity health or a->alive.
         * The same reciprocal allocation/serial check protects both reads;
         * inconsistent component ownership never falls back to health. */
        if(sentient){*out=1;return 1;}
        if(lease.kind==COD1_ACTOR_LEASE_ACTOR){
            *out=cod1Actors[lease.actorIndex].defaults.lifeWords[(0x2a4-0x26c)/4]!=0;
            return 1;
        }
    }
    value = sentient ? player : ent->health > 0;
    /* Everything from identity validation through publication is pure. No
     * trap, callback, pointer retention, recapture or slot adoption occurs. */
    *out = value;
    return 1;
}

static int EntityIsAlive( void *user, const GscEntityRef *entity,
                          int *out, char *error, size_t size ) {
    (void)user;
    return EntityPredicateRead( entity, 0, out, error, size );
}

static int EntityIsSentient( void *user, const GscEntityRef *entity,
                             int *out, char *error, size_t size ) {
    (void)user;
    return EntityPredicateRead( entity, 1, out, error, size );
}

const GscEntityPredicateHost *G_Cod1EntityPredicateHost( void ) {
    static const GscEntityPredicateHost host = { NULL, EntityIsAlive, EntityIsSentient };
    return &host;
}
#include "g_cod1_player_natives.inc"

/* A direct player.angles assignment must also update the command delta.
 * Publishing just the entity axis would lose the turn on the next input. */
static int EntityPlayerAnglesCurrent(void *context){
    return G_Cod1ScriptFrameEntered()&&PlayerNativePlayer((const GscEntityRef*)context);
}
static int EntityPlayerAngles(const GscEntityRef *ref,const float *angles,char *error,size_t size){
    GscPlayerNativeRequest request={0};
    GscPlayerNativeResult result={0};
    if(!angles||!ref||!PlayerNativePlayer(ref))return 0;
    request.player=*ref;request.kind=GSC_PLAYER_SET_ANGLES;request.now_ms=level.time;
    memcpy(request.angles_bits,angles,sizeof(request.angles_bits));
    return PlayerViewAnglesInvoke(&request,&result,error,size,EntityPlayerAnglesCurrent,&request.player);
}
#include "g_cod1_script_thread_authority.inc"
#include "g_cod1_ammo_inventory.inc"
#include "g_cod1_campaign_player.inc"
#include "g_cod1_campaign_player_host.inc"
#include "g_cod1_owned_clip_ammo.inc"
#include "g_cod1_acquire_clip_ammo.inc"
#include "g_cod1_grenade_player_natives.inc"
#include "g_cod1_item_lifecycle.inc"
#include "g_cod1_yaw_motion.inc"
/* A launched model visits item physics instead of its script axes. The
 * angular command can still be present when that allocation is deleted.
 * Retire only rows belonging to the departing generation on a proven birth,
 * before a new linked record can claim this slot. No completion is due. */
static void ScriptMotionRetireAllocation(const GscEntityRef*previous){
    unsigned slot=previous->slot;
    int i;
    if(!previous->epoch||!previous->generation)return;
    for(i=0;i<2;++i){
        ScriptMotionAxis *axis=&scriptMotion[slot][i];
        if(ActorRefEqual(previous,&axis->owner))memset(axis,0,sizeof(*axis));
    }
    if(ActorRefEqual(previous,&scriptLaunch[slot].owner))
        memset(scriptLaunch+slot,0,sizeof(scriptLaunch[slot]));
}

#include "g_cod1_entity_delete.inc"
static int EntityLinkPlacedGun(const GscEntityRef*,const float*,const float*,int);
#include "g_cod1_entity_links.inc"

/* Match DELETE's immediate weapon admission, including contact contents,
 * item row, callbacks and a current edge (even before the first linkTo).
 * A static ammo box, a BSP pickup or a dropped gun has no such owner. */
static int ScriptItemVisibilityCurrent(const GscEntityRef *ref){
    C1CWItem item;
    return ref && ref->slot<ENTITYNUM_MAX_NORMAL && ItemPreparedMutation() &&
        cod1LiveItems.rows[ref->slot].immediate==1 && G_Cod1ContactItemRead(ref,&item);
}
static int ScriptItemSetVisible(const GscEntityRef *ref,int visible){
    gentity_t *e;
    if(!ScriptItemVisibilityCurrent(ref))return 0;
    e=g_entities+ref->slot;
    cod1LiveItems.rows[ref->slot].scriptHidden=!visible;
    if(visible)e->flags&=~FL_NODRAW;
    else e->flags|=FL_NODRAW;
    return 1;
}
/* GAME 1D3F4 and 1D568 select type 2 for the ordinary item predicate
 * independently of 134h:400h. Keep all other selection and USE gates. */
int G_Cod1ScriptItemHiddenPickup(const gentity_t *e){
    GscEntityRef ref;
    return e && (e->flags&FL_NODRAW) && G_Cod1EntityCapture(e,&ref) &&
        ScriptItemVisibilityCurrent(&ref);
}

#include "g_cod1_script_record_visit.inc"
#include "g_cod1_actor_route.inc"
#include "g_cod1_weapon_classname.inc"
#include "g_cod1_model_part.inc"
#include "g_cod1_entity_delete_transaction.inc"
#include "g_cod1_spatial_natives.inc"
#include "../g_cod1_campaign_api47.h"
#include "g_cod1_actor_tag_fx.h"
#include "../../qcommon/cod1_capsule_read.h"
static int ActorMapFirstCapsule(int(*)(void*),void*,uint64_t*,unsigned,unsigned);
#include "g_cod1_turret_host.inc"
#include "g_cod1_actor_damage_finish.inc"
/* Spawn registers this allocation only during level.spawning. Reuse requires
 * a different map epoch or entity birth generation. Gun controls and the
 * mounted shooter's lease are independent of the gun's identity as self. */
static int ScriptThreadTurretCurrent(const GscEntityRef *ref,uint64_t birth){
    const C1TRecord *turret;
    const gentity_t *ent;
    if(!ref || !birth || birth!=ref->generation ||
       !cod1EntityReady || level.spawning || level.restarted ||
       !ActorMapAvailable() || !G_Cod1EntitySameAllocation(ref) ||
       cod1TurretResourceEpoch!=ref->epoch || !cod1TurretAnimatedSkeleton ||
       cod1ActorByEntity[ref->slot] || cod1SentientByEntity[ref->slot])return 0;
    turret=TurretFind(ref);
    ent=g_entities+ref->slot;
    return turret && !ent->client && ent->classname &&
           TurretBodyClass(turret,ent->classname) && turret->modelIndex>0 &&
           ent->s.modelindex==turret->modelIndex &&
           ent->s.cod1TurretVersion==COD1_TURRET_WIRE_VERSION &&
           (uint32_t)ent->s.cod1TurretGeneration==ref->generation &&
           (uint32_t)ent->s.cod1TurretEpochLo==(uint32_t)ref->epoch &&
           (uint32_t)ent->s.cod1TurretEpochHi==(uint32_t)(ref->epoch>>32);
}

/* This placed snapshot owner already proves resource, model, map epoch and
 * allocation identity for entity threads. Changing visibility does not grant
 * model access, controller authority or a new thread certificate. */
static int EntityVisibilityPlaced(const GscEntityRef *ref){
    const gentity_t *e;
    if(!ref||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||
       !ScriptThreadTurretCurrent(ref,ref->generation))return 0;
    e=g_entities+ref->slot;
    return e->s.number==(int)ref->slot&&e->s.eType==ET_GENERAL&&
        e->r.linked&&!e->r.bmodel&&!e->r.contents&&!(e->r.svFlags&SVF_NOCLIENT)&&
        e->s.modelindex<MAX_MODELS;
}

#include "g_cod1_actor_placed_init.inc"
/* Only a live native placed gun can publish through a placed edge. Its
 * wire version alone cannot select this validation. The
 * factory uses a separate constructor and its own trajectory receipts. */
static int EntityLinkPlacedGun(const GscEntityRef *ref,const float *origin,const float *angles,int interpolated){
    const C1EntityLink *edge=cod1EntityLinks+ref->slot;
    gentity_t *e=g_entities+ref->slot;
    C1TRecord *gun;
    cod1ActorTurretMount_t *mount=NULL;
    c1tpWorldFlash_t flash;
    GscEntityRef actor;
    cod1ActorLease_t lease;
    unsigned contents;
    float o[3],a[3];
    if(!EntityVisibilityPlaced(ref) || G_Cod1TurretFactoryOwns(ref) ||
       !(gun=TurretFind(ref)) || cod1TurretMountBusyEpoch || cod1TurretAnimationOperation.busy ||
       !G_Cod1TurretNavigationMask(ref,&contents) || contents!=0x200004u ||
       edge->actorSerial || edge->triggerKind || edge->brushIndex ||
       (edge->owner.epoch ? !edge->placed || !EntityLinkOwner(ref) : edge->placed || edge->parent.epoch) ||
       e->tagParent || e->tagName || e->teamchain || e->teammaster || e->item || e->neverFree ||
       e->s.apos.trType!=e->s.pos.trType ||
       (e->s.pos.trType!=TR_STATIONARY && (!edge->parent.epoch || e->s.pos.trType!=TR_INTERPOLATE)) ||
       memcmp(e->s.pos.trBase,e->r.currentOrigin,12) || memcmp(e->s.apos.trBase,e->r.currentAngles,12) ||
       memcmp(e->s.origin,e->r.currentOrigin,12) || memcmp(e->s.angles,e->r.currentAngles,12) ||
       memcmp(e->s.cod1TurretAngles,gun->controls,sizeof(gun->controls)) ||
       e->s.cod1TurretAnimated!=gun->animated ||
       e->s.cod1TurretActorVersion ||
       memcmp(e->s.cod1TurretPhases,gun->phases,sizeof(e->s.cod1TurretPhases)) ||
       memcmp(e->s.cod1TurretWeights,gun->weights,sizeof(e->s.cod1TurretWeights)) ||
       memcmp(&e->s.cod1TurretRecovery.phase,gun->phases+2,sizeof(float)) ||
       memcmp(&e->s.cod1TurretRecovery.weight,gun->weights+2,sizeof(float)))return 0;
    if(gun->actor.epoch){
        if(!TurretMountOwnerCurrent(gun,level.time,&actor) || !EntityLinkSame(&actor,&gun->actor) ||
           !TurretMountOccupantLease(&actor,&lease))return 0;
        mount=&cod1Actors[lease.actorIndex].turretMount;
    }else if(gun->actor.generation || gun->actor.slot)return 0;
    if(!C1TW_Valid(&e->s,level.time))return 0;
    if(!origin && !angles)return 1;
    if(!origin || !angles || !edge->parent.epoch || !edge->placed ||
       !C1TP_WorldFlash(&gun->pose,e->r.currentOrigin,e->r.currentAngles,&flash) ||
       memcmp(&flash,&gun->flash,sizeof(flash)) ||
       !C1TP_WorldFlash(&gun->pose,origin,angles,&flash))return 0;
    /* Detaching can pass the live entity arrays. Keep all reads before
     * publication. Never tick the gun or move its occupant here. Its next
     * collision fit consumes the new parent and the unchanged local offset. */
    memcpy(o,origin,sizeof(o));memcpy(a,angles,sizeof(a));
    EntityLinkPose(e,o,a,interpolated);
    gun->flash=flash;
    if(mount){
        memcpy(mount->parentOrigin,o,sizeof(o));
        memcpy(mount->parentAngles,a,sizeof(a));
    }
    return 1;
}

#include "g_cod1_actor_map_clock.inc"
#include "g_cod1_actor_map_ready.inc"
/* Between the initial replay and a promoted trace only the built-in
 * movement check, local arithmetic and a confirmed static-world trace
 * may run. c is the same private automatic movement context throughout.
 * Prediction, recovery and subsequent movement calls cannot enroll. */
static int ActorMapFirstCapsule(int(*current)(void*),void*ctx,uint64_t*world,unsigned slot,unsigned mask){
    const C1MapMovement *c=ctx;
    const cod1ActorLease_t *lease;
    if(current!=ActorMapMovementCurrent || !c || world!=&c->world || !c->owner)return 0;
    lease=&c->owner->clock.owner.lease;
    return lease->actorIndex<COD1_ACTOR_CAPACITY && lease->entity.slot==slot &&
        !cod1Actors[lease->actorIndex].turretMount.mounted &&
        ActorPredictionMask(c->fields.image+0x10)==mask;
}
#include "g_cod1_actor_map_record.inc"
#include "g_cod1_actor_look_host.inc"
#include "g_cod1_actor_tag_fx.inc"
/* The two dynamic spawn owners in this GAME translation unit only read
 * the Session and VM on success. A pluggable owner must retain the
 * ordinary callback fences. Keep this contract private to this include. */
#define C1_ACTOR_DIRECT_SPAWN_READ 1
#include "g_cod1_actor_spawn_sight.inc"
#undef C1_ACTOR_DIRECT_SPAWN_READ
#include "g_cod1_turret_use.inc"
#include "g_cod1_turret_map_think.inc"
#include "g_cod1_turret_scripted.inc"
#include "g_cod1_turret_factory_shot.inc"
#include "g_cod1_actor_active_prone.inc"
#include "g_cod1_actor_immediate_host.inc"
#include "g_cod1_actor_bullet.inc"
#include "g_cod1_turret_map_ray.inc"
#include "g_cod1_world_shot.inc"
#include "g_cod1_script_tracer.inc"
#include "g_cod1_actor_friendly.inc"
#include <float.h>
static int C1BodyDistance(const float *player,const float *pos,float *out){
    float x=(float)((double)player[0]-pos[0]);
    float y=(float)((double)player[1]-pos[1]);
    float z=(float)((double)player[2]-pos[2]);
    float d=(float)(((double)z*z+(double)y*y)+(double)x*x);
    if(!(d>=0 && d<=FLT_MAX))return 0;
    *out=d;
    return 1;
}
/* Entity membership ends before the allocation is cleared. The retained
 * record and its tree can outlive that membership until the reader phase. */
static int BodyAllocationHeld(const GscEntityRef*ref){
 /* A stale index must also block a new reservation. */
 return ref&&ref->slot<MAX_GENTITIES&&cod1MapTrees.bodyByEntity[ref->slot]!=0;
}
static int BodyMemberAt(unsigned i,const GscEntityRef*ref){
 const C1GARecord*r=cod1MapTrees.body+i;
 return ref->slot<MAX_GENTITIES&&cod1MapTrees.bodyByEntity[ref->slot]==i+1&&
        r->used&&!cod1MapTrees.detached[i]&&ActorRefEqual(&r->lease.entity,ref);
}
static int BodyAllocationDetach(const GscEntityRef*ref){
 unsigned i;
 const C1BodyModel*b;
 if(!ref||ref->slot>=MAX_GENTITIES)return 0;
 i=cod1MapTrees.bodyByEntity[ref->slot];
 if(!i)return 1;
 if(i>C1MAP_BODY_COUNT)return 0;
 --i;
 if(!BodyMemberAt(i,ref))return 0;
 b=cod1MapTrees.models+i;
 if(!cod1MapTrees.closed[i]||b->key.lease||(b->busy&&!(b->busy==1&&b->cancelled)))return 0;
 memset(cod1MapTrees.pose+i,0,sizeof(C1BodyPose));
 cod1MapTrees.detached[i]=1;
 cod1MapTrees.bodyByEntity[ref->slot]=0;
 return 1;
}
int G_Cod1BodyBeforeClear(const GscEntityRef*ref){
 if(!ref||ref->slot>=MAX_GENTITIES)return 0;
 if(!cod1MapTrees.bodyByEntity[ref->slot])return 1;
 return G_Cod1EntitySameAllocation(ref)&&!g_entities[ref->slot].neverFree&&BodyAllocationDetach(ref);
}
typedef struct {
 unsigned index;
 int retained;
 GscEntityRef previous;
} C1MapBodyChoice;
/* No callback or release here. A detached row has no entity, but its tree
 * remains reserved. The first such row must not be skipped for another. */
static int BodyMapSelect(unsigned capacity,const GscEntityRef*player,C1MapBodyChoice*out){
 C1MapBodyChoice choice={0};
 unsigned i;
 float best=-1.0f;
 if(!out||!capacity||capacity>C1MAP_BODY_COUNT||!player||player->slot||
    !cod1MapTrees.ready||cod1MapTrees.closing||!G_Cod1EntitySameAllocation(player)||
    !level.clients||level.maxclients<1||g_entities[0].client!=level.clients)return 0;
 for(i=0;i<capacity;i++){
  const C1GARecord*r=cod1MapTrees.body+i;
  const GscEntityRef*ref=&r->lease.entity;
  const C1BodyModel*m=cod1MapTrees.models+i;
  float score;
  if(m->busy)return 0;
  if(!r->used||cod1MapTrees.detached[i]){
   if(m->key.lease||!!r->used!=!!cod1MapTrees.detached[i]||
      !!r->used!=!!cod1MapTrees.closed[i])return 0;
   memset(&choice,0,sizeof(choice));choice.index=i;choice.retained=!!r->used;
   break;
  }
  if(cod1MapTrees.closed[i]||!BodyMemberAt(i,ref)||ref->slot<MAX_CLIENTS||
     ref->slot>=ENTITYNUM_MAX_NORMAL||!G_Cod1EntitySameAllocation(ref)||
     !C1BodyDistance(g_entities[0].r.currentOrigin,g_entities[ref->slot].r.currentOrigin,&score))return 0;
  if(score>best){best=score;choice.index=i;choice.previous=*ref;choice.retained=1;}
 }
 *out=choice;return 1;
}

/* Private compiled-map storage only. A caller must separately authenticate
 * conversion, the vacant position and the lifetime of every external reader.
 * This pre-DObj branch cannot retire a model or dispatch an event. */
typedef struct {
 cod1ActorBankOwner_t bank;
 cod1ActorLease_t lease;
 uint64_t generation,identity,runtime,catalog,tree,record;
 unsigned slot,capacity;
 GscEntityRef player,displaced;
 uint64_t oldIdentity,oldRecord,oldTree;
 int now;
} C1MapBodyMove;
typedef struct {
 C1MapInitialSnapshot source;
 C1ActorXAnim owner;
 c1XAnimTree_t empty;
 C1GARecord prior;
} C1MapBodySnapshot;

/* Capture simulation state while the original allocation is still held.
 * Model attachment and terrain evaluation follow the ownership change.
 * An unrepresented structural parent is never treated as a free body. */
static int BodyPoseUnattached(const GscEntityRef*ref){
 const C1EntityLink*link=cod1EntityLinks+ref->slot;
 const gentity_t*e=g_entities+ref->slot;
 return !cod1EntityLinkBusy&&!link->owner.epoch&&!link->parent.epoch&&!e->tagParent&&!e->tagName;
}
static int BodyPoseCapture(const cod1ActorRecord_t*a,int now,C1BodyPose*p){
 c1apr14State_t s;
 if(a->scriptedAux.actorSerial!=a->serial||!a->scriptedAux.revision||
    a->scriptedAux.link!=FRESH_LINK_UNATTACHED||!BodyPoseUnattached(&a->owner))return 0;
 ActorProneRead(a,&s);
 if(now<0||now>INT32_MAX-500||s.start<0||s.start>now||s.duration==INT32_MIN||
    (int64_t)s.start+s.duration>INT32_MAX||(int64_t)s.start-s.duration>INT32_MAX||
    !(s.height>=-1048576&&s.height<=1048576&&s.bodyPitch>=-360&&s.bodyPitch<=360&&
      s.feetPitch>=-360&&s.feetPitch<=360))return 0;
 memset(p,0,sizeof(*p));
 p->support=!C1APR14_Active(&s,now)&&a->defaults.allocation.cell025c!=8;
 memcpy(p->cells,&s.disabled,sizeof(p->cells));
 p->tick=now;p->phase=C1BODY_POSE_CAPTURED;
 return 1;
}

/* Removing a faded leaf keeps a free-list entry in the sparse tree.
 * Its nextSibling is a slot index, not an animation ordinal. Validate
 * the complete free chain and all reverse lookups before moving it. */
static int BodyTreeLayout(const c1XAnimTree_t*t){
 unsigned i,n,freeCount=0,live=0;
 if(!t||!t->rows||!t->slots||!t->live||t->live>t->high||
    t->high>t->capacity||t->capacity>t->count)return 0;
 for(n=t->freeHead;n;n=t->rows[n].nextSibling){
  if(n>t->high||t->rows[n].generation||++freeCount>t->high-t->live)return 0;
 }
 if(freeCount!=t->high-t->live)return 0;
 for(i=1;i<=t->high;i++){
  const c1XAnimRow_t*r=t->rows+i;
  if(!r->generation)continue;
  if(r->generation>t->serial||r->ordinal>=t->count||r->slot!=i||t->slots[r->ordinal]!=i)return 0;
  ++live;
 }
 if(live!=t->live)return 0;
 for(i=0;i<t->count;i++)if((n=t->slots[i])!=0&&
    (n>t->high||!t->rows[n].generation||t->rows[n].ordinal!=i))return 0;
 return 1;
}
static void BodyTreeReissue(c1XAnimTree_t*t,uint64_t serial){
 unsigned i;
 t->serial=serial;
 for(i=1;i<=t->high;i++)if(t->rows[i].generation)t->rows[i].generation=++t->serial;
}
static int ActorMapBodyReady(const C1MapBodyMove*q){
 unsigned i=q->lease.actorIndex;
 const cod1ActorRecord_t*a;
 const C1ActorXAnim*o;
 const C1GARecord*r;
 const c1XAnimTree_t*t,*empty;
 C1MapBodyChoice choice;
 if(q->slot>=C1MAP_BODY_COUNT||i>=COD1_ACTOR_CAPACITY||q->lease.kind!=COD1_ACTOR_LEASE_ACTOR||
    !q->identity||!q->runtime||!q->catalog||!q->generation||q->generation!=cod1MapTrees.generation||
    q->now!=level.time||level.spawning||!cod1EntityReady||!cod1EntityActive||
    !G_Cod1ActorPlacedMapDataCurrent(&q->bank,C1GA_COUNT-1)||
    cod1NativeAnimEnabled||cod1NativeDObjEnabled||cod1ActorLookOperation.busy||
    cod1GenericOperation.cancelled||cod1GenericLookBusy||cod1ActorReserve.owner||
    !G_Cod1ActorReserveSettled()||!ActorLeaseValid(&q->lease)||
    !(t=ActorMapTreeForLease(&q->lease)))return 0;
 a=cod1Actors+i;o=cod1ActorXAnim+i;r=cod1GenericActors+i;empty=cod1MapTrees.other+1+q->slot;
 if(cod1MapTrees.poseBusy||!BodyPoseUnattached(&q->lease.entity)||
    a->alive||!a->nativeDataInitialized||!a->dataInitialized||a->modelBusy||a->modelMethodBusy||
    a->dobj.busy||a->dobj.present||a->spatial.busy||a->turretMount.mounted||cod1FaceFrames[i].selected||
    o->importChecked||o->importedRevision||o->commandBaseValid||o->closureBaseValid||
    !r->used||!r->nodes||!r->notify||!r->names||r->detachedMG||r->tick!=q->now||
    memcmp(&r->lease,&q->lease,sizeof(r->lease))||r->runtime!=q->runtime||r->catalog!=q->catalog||
    r->notify->nameCount>t->live||r->notify->ownerIdentity!=q->identity||o->identity!=q->identity||
    !q->record||q->record!=r->revision||q->record!=cod1MapTrees.projection[i].record||
    !q->tree||q->tree!=t->revision||q->tree!=cod1MapTrees.projection[i].tree||
    !ActorReserveProjection(r)||!BodyTreeLayout(t)||
    t->revision>=UINT64_MAX-1||t->serverPoseRevision>=UINT64_MAX-1)return 0;
 if(BodyAllocationHeld(&q->lease.entity)||!BodyMapSelect(q->capacity,&q->player,&choice)||
    choice.index!=q->slot||choice.previous.epoch||cod1MapTrees.deferred[i].used||
    !ActorMapSlotMatches(empty)||empty->slots==t->slots||empty->serial>=UINT64_MAX-t->high||
    empty->revision>=UINT64_MAX-1||empty->serverPoseRevision>=UINT64_MAX-1)return 0;
 if(!choice.retained)return !q->oldIdentity&&!q->oldTree&&!q->oldRecord&&
    !q->displaced.epoch&&!q->displaced.slot&&!q->displaced.generation&&
    !cod1MapTrees.body[q->slot].used&&!cod1MapTrees.body[q->slot].nodes&&
    !empty->live&&!empty->high&&!empty->freeHead&&!empty->capacity&&!empty->rows;
 /* Only a detached row with its exact former allocation, already cleared
  * and not yet recycled. No forwarding of a stale Actor lease. */
 {
  const C1GARecord*old=cod1MapTrees.body+q->slot;
  const GscEntityRef*ref=&q->displaced;
  return q->oldIdentity&&q->identity!=q->oldIdentity&&q->oldTree==empty->revision&&
   q->oldRecord&&old->revision==q->oldRecord&&old->used&&old->nodes&&old->names&&old->notify&&
   old->nodes!=r->nodes&&old->notify!=r->notify&&old->names!=r->names&&
   old->runtime==r->runtime&&old->catalog==r->catalog&&!old->detachedMG&&
   old->notify->nameCount<=empty->live&&old->notify->ownerIdentity==q->oldIdentity&&
   ActorRefEqual(ref,&old->lease.entity)&&ref->epoch==cod1EntityEpoch&&ref->generation&&
   ref->slot>=MAX_CLIENTS&&ref->slot<ENTITYNUM_MAX_NORMAL&&ref->slot<(unsigned)level.num_entities&&
   ref->generation==cod1EntityGeneration[ref->slot]&&!g_entities[ref->slot].inuse&&
   !BodyAllocationHeld(ref)&&!cod1ActorByEntity[ref->slot]&&!cod1SentientByEntity[ref->slot]&&
   empty->rows!=t->rows&&BodyTreeLayout(empty)&&
   t->serial<UINT64_MAX-empty->high;
 }
}

static int ActorMapBodyTransfer(const C1MapBodyMove*input,int(*current)(void*),void*ctx){
 C1MapBodyMove q;
 C1MapSetReview check={0},prior={0};
 C1MapBodySnapshot*s;
 C1BodyPose captured;
 C1GARecord*r;
 C1ActorXAnim*o;
 c1XAnimTree_t*dst;
 unsigned i;
 int live,ok=0;
 if(cod1MapTrees.moving){cod1MapTrees.cancelled=1;return 0;}
 if(!input||!current||cod1MapReview||ActorGenericPrivate(input,sizeof(*input)))return 0;
 memcpy(&q,input,sizeof(q));
 if(!ActorMapBodyReady(&q)||!BodyPoseCapture(cod1Actors+q.lease.actorIndex,q.now,&captured))return 0;
 i=q.lease.actorIndex;r=cod1GenericActors+i;o=cod1ActorXAnim+i;
 dst=cod1MapTrees.other+1+q.slot;
 s=malloc(sizeof(*s));if(!s)return 0;
 memcpy(&s->source.actor,cod1Actors+i,sizeof(s->source.actor));
 memcpy(&s->source.entity,g_entities+q.lease.entity.slot,sizeof(s->source.entity));
 memcpy(&s->source.graph,r,sizeof(*r));memcpy(&s->owner,o,sizeof(*o));memcpy(&s->empty,dst,sizeof(*dst));
 check.snapshot=s;check.snapshotBytes=sizeof(*s);check.items=check.local;check.capacity=4;
 if(q.oldIdentity){
  memcpy(&s->prior,cod1MapTrees.body+q.slot,sizeof(s->prior));
  prior.items=prior.local;prior.capacity=4;
  if(!C1XAnimStart(&prior.tx,dst)||!ActorMapReviewRows(&prior,&s->prior,0))goto done;
 }
 if(!C1XAnimStart(&check.tx,&o->tree)||!ActorMapReviewRows(&check,r,0))goto done;
 cod1MapTrees.moving=1;cod1MapTrees.cancelled=0;cod1MapReview=&check;
 cod1DisplacedReview=q.oldIdentity?&prior:NULL;
 live=current(ctx)==1&&!cod1MapTrees.cancelled;
 cod1DisplacedReview=NULL;cod1MapReview=NULL;cod1MapTrees.moving=cod1MapTrees.cancelled=0;
 if(!live||memcmp(input,&q,sizeof(q))||!ActorMapBodyReady(&q)||
    memcmp(&s->source.actor,cod1Actors+i,sizeof(s->source.actor))||
    memcmp(&s->source.entity,g_entities+q.lease.entity.slot,sizeof(s->source.entity))||
    !ActorGenericReadOwnerCurrent(r,&s->source.graph,q.identity)||
    memcmp(o,&s->owner,sizeof(*o))||memcmp(dst,&s->empty,sizeof(*dst))||
    !ActorMapReviewRows(&check,r,1))goto done;
 if(q.oldIdentity&&(!ActorGenericReadOwnerCurrent(cod1MapTrees.body+q.slot,&s->prior,q.oldIdentity)||
    !ActorMapReviewRows(&prior,&s->prior,1)))goto done;

 /* The storage follows the entity. Revisions and handle histories belong
  * to the header address. Never recycle a body handle across map reload. */
 *dst=s->owner.tree;
 dst->revision=s->empty.revision+1;dst->serverPoseRevision=s->empty.serverPoseRevision+1;
 if(s->empty.serial)BodyTreeReissue(dst,s->empty.serial);
 o->tree=s->empty;
 o->tree.revision=s->owner.tree.revision;o->tree.serial=s->owner.tree.serial;
 o->tree.serverPoseRevision=s->owner.tree.serverPoseRevision;
 if(q.oldIdentity){
  BodyTreeReissue(&o->tree,s->owner.tree.serial);
  cod1MapTrees.deferred[i]=s->prior;
  cod1MapTrees.closed[q.slot]=cod1MapTrees.detached[q.slot]=0;
 }else ++cod1MapTrees.retained;
 cod1MapTrees.body[q.slot]=*r;
 cod1MapTrees.pose[q.slot]=captured;
 cod1MapTrees.bodyByEntity[q.lease.entity.slot]=(unsigned char)(q.slot+1);
 r->nodes=NULL;r->names=NULL;r->notify=NULL;
 ActorMapTreeUnbind(i,q.lease.serial,&q.lease.entity);
 ActorGenericRetire(i,&q.lease.entity);
 ok=1;
done:
 if(prior.items){
  C1XAnimDiscard(&prior.tx);if(prior.items!=prior.local)free(prior.items);
 }
 C1XAnimDiscard(&check.tx);if(check.items!=check.local)free(check.items);
 free(s);return ok;
}

/* A transferred row outlives its Actor. Its entity reference is an
 * allocation identity, never an Actor authorization. No placement, script
 * publication, clock, notification, eviction or live conversion here. */
typedef struct {
 cod1ActorBankOwner_t bank;
 cod1ActorLease_t source;
 unsigned slot;
 uint64_t generation,identity,record,tree;
 int now;
 cod1DObjBuild_t build;
} C1BodyBind;
static int BodyModelFree(const cod1SpatialActorKey_t*key){
 cod1DObjFree_t v={0};
 v.version=COD1_DOBJ_VERSION;v.bytes=sizeof(v);v.key=*key;
 return trap_Cod1DObjFree(&v)==COD1_DOBJ_OK;
}
/* Closing a GAME allocation also prevents a later bind while the entity
 * is still inuse. Only the exact row may revoke the pending or ready key.
 * A failed free keeps the key for a retry. */
static int BodyModelRetire(unsigned i){
 C1BodyModel*b=cod1MapTrees.models+i;
 const C1GARecord*r=cod1MapTrees.body+i;
 const GscEntityRef*ref=&r->lease.entity;
 int ok,outer=b->busy;
 if(outer==2)return 0;
 if(b->key.lease&&(!r->used||!r->notify||b->bank!=cod1MapTrees.generation||
    b->tree!=r->notify->ownerIdentity||ref->epoch!=b->key.epoch||
    ref->slot!=b->key.slot||ref->generation!=b->key.generation))return 0;
 cod1MapTrees.closed[i]=1;
 if(outer)b->cancelled=1;
 if(!b->key.lease)return 1;
 b->busy=2;
 ok=BodyModelFree(&b->key);
 if(ok){
  /* The DObj and its sector link have separate lifetimes. Absent
   * entries are harmless. A replacement key must never be unlinked. */
  cod1SpatialActorUnlink_t unlink={0};
  unlink.version=COD1_SPATIAL_VERSION;unlink.bytes=sizeof(unlink);unlink.key=b->key;
  ok=trap_Cod1SpatialActorUnlink(&unlink)==COD1_SPATIAL_OK;
 }
 b->busy=outer;
 if(ok){
  memset(b,0,sizeof(*b));
  if(outer){b->busy=outer;b->cancelled=1;}
 }
 return ok;
}
static int BodyAllocationRetire(const GscEntityRef*ref){
 unsigned k;
 if(!ref||ref->slot>=MAX_GENTITIES)return 0;
 k=cod1MapTrees.bodyByEntity[ref->slot];
 return !k||(k<=C1MAP_BODY_COUNT&&BodyMemberAt(k-1,ref)&&BodyModelRetire(k-1));
}
static int BodyMapClose(void){
 unsigned i;
 if(cod1MapTrees.poseBusy){cod1MapTrees.poseCancelled=1;return 0;}
 if(!cod1MapTrees.ready)return 1;
 /* A synchronous owner may still need to undo a partially built object.
  * Fail before retiring the Session or freeing any bank storage. */
 if(cod1MapTrees.moving){cod1MapTrees.cancelled=1;return 0;}
 for(i=0;i<C1MAP_BODY_COUNT;i++)if(cod1MapTrees.models[i].busy){
  cod1MapTrees.models[i].cancelled=1;return 0;
 }
 cod1MapTrees.closing=1;
 for(i=0;i<C1MAP_BODY_COUNT;i++)if(cod1MapTrees.models[i].key.lease&&!BodyModelRetire(i))return 0;
 return 1;
}
static int BodyModelSource(const C1BodyBind*q){
 const C1GARecord*r;
 const GscEntityRef*ref=&q->source.entity;
 const gentity_t*e;
 if(q->slot>=C1MAP_BODY_COUNT||!q->generation||cod1MapTrees.generation!=q->generation||
    cod1MapTrees.closing||cod1MapTrees.closed[q->slot]||cod1MapTrees.moving||cod1MapReview||cod1ActorLookOperation.busy||!cod1MapTrees.retained||
    !G_Cod1ActorPlacedMapDataCurrent(&q->bank,C1GA_COUNT-1)||q->bank.epoch!=ref->epoch||
    !cod1EntityReady||!cod1EntityActive||level.spawning||q->now!=level.time||
    !G_Cod1ActorReserveSettled()||!G_Cod1EntitySameAllocation(ref)||
    cod1ActorByEntity[ref->slot]||cod1SentientByEntity[ref->slot]||AmmoCandidateOwned(ref))return 0;
 r=cod1MapTrees.body+q->slot;e=g_entities+ref->slot;
 return BodyMemberAt(q->slot,ref)&&r->nodes&&r->names&&r->notify&&q->identity&&q->identity==r->notify->ownerIdentity&&
    q->record==r->revision&&!memcmp(&q->source,&r->lease,sizeof(r->lease))&&
    ActorMapSlotMatches(cod1MapTrees.other+q->slot+1)&&
    cod1MapTrees.other[q->slot+1].revision==q->tree&&cod1MapTrees.other[q->slot+1].live&&
    !e->client&&!e->r.bmodel&&!e->r.linked&&!e->r.contents&&!e->s.solid&&
    (e->r.svFlags&SVF_NOCLIENT)&&!(e->r.svFlags&(SVF_CASTAI|SVF_BOT));
}
static int BodyModelBind(const C1BodyBind*in,int(*current)(void*),void*ctx){
 C1BodyBind q;
 C1BodyModel*b;
 cod1DObjSummary_t result={0};
 cod1DObjBuild_t request;
 int ok,rc;
 if(!in||!current||ActorGenericPrivate(in,sizeof(*in)))return 0;
 memcpy(&q,in,sizeof(q));
 if(q.slot>=C1MAP_BODY_COUNT)return 0;
 b=cod1MapTrees.models+q.slot;
 if(b->busy){b->cancelled=1;return 0;}
 if(b->key.lease||!BodyModelSource(&q)||q.build.animationTree||!q.build.modelCount||
    q.build.key.lease||q.build.key.epoch||q.build.key.slot||q.build.key.generation||
    q.build.version!=COD1_DOBJ_VERSION||q.build.bytes!=sizeof(q.build))return 0;
 b->busy=1;
 if(current(ctx)!=1||b->cancelled||memcmp(&q,in,sizeof(q))||!BodyModelSource(&q)||
    cod1ActorSerial==UINT64_MAX||cod1ActorSerial<q.source.serial){
  memset(b,0,sizeof(*b));return 0;
 }
 /* Consume a fresh serial even on failure. The Actor's stale key must
  * never acquire cancellation authority over this model. */
 b->key=ActorSpatialKey(&q.source);b->key.lease=++cod1ActorSerial;
 b->bank=q.generation;b->tree=q.identity;
 request=q.build;request.key=b->key;
 rc=trap_Cod1DObjBuild(&request,&result);
 ok=rc==COD1_DOBJ_OK&&!b->cancelled&&result.topologySerial&&
    result.bytes==sizeof(result)&&result.version==COD1_DOBJ_VERSION&&
    BodyModelSource(&q)&&current(ctx)==1&&!b->cancelled&&
    !memcmp(&q,in,sizeof(q))&&BodyModelSource(&q);
 if(ok){b->model=result;b->busy=0;return 1;}
 b->busy=2;
 /* A failed cleanup stays reserved for an explicit, exact-key retry. */
 if(rc!=COD1_DOBJ_OK||!b->key.lease||BodyModelFree(&b->key))memset(b,0,sizeof(*b));
 else{b->busy=0;b->cancelled=1;}
 return 0;
}

#include "g_cod1_pose_ground.inc"
#include "g_cod1_actor_map_death.inc"
/* The first navigation replay stays within GAME, except for negotiated
 * read-only model lookups. A fallback ATR watch can consult the platform
 * while validating a body. Decline the shortcut in that configuration. */
int G_Cod1NavigationDefinitionReadersReady(void){
 return !cod1TurretWatches[0].base&&!cod1TurretWatches[1].base&&
   !cod1LiveItemGuard.active&&!cod1EntityLinkBusy;
}
/* This is a gate for sharing the registry comparison, not item validation.
 * The ordinary Actor, corpse and runtime model checks still run. Require
 * their callback-free negative paths even for stale or overlapping data. */
int G_Cod1WeaponItemReadersIdle(unsigned slot){
 return slot>=MAX_CLIENTS&&slot<ENTITYNUM_MAX_NORMAL&&!cod1ActorByEntity[slot]&&!cod1SentientByEntity[slot]&&
  !cod1MapTrees.bodyByEntity[slot]&&!scriptModelThreads[slot].born;
}

/* One key for the body record and the bound model. No Actor lease or
 * simulation permission follows from this key. It is local to GAME. */
typedef struct {
 cod1ActorBankOwner_t bank;
 GscEntityRef entity;
 unsigned slot;
 uint64_t generation,identity,record,tree,model,topology;
 int now;
} C1BodyPoseKey;
/* A turret can recheck a skipped body while reading the next Actor's
 * eye. Only the read-only physical query may inspect a finished pose
 * in this interval. All pose work still requires an idle Look owner. */
static int BodyPoseOwnerRead(const C1BodyPoseKey*k,int phase){
 unsigned i=k->slot;
 const C1GARecord*r;
 const C1BodyModel*m;
 const C1BodyPose*p;
 const c1XAnimTree_t*t;
 const GscEntityRef*ref=&k->entity;
 if(i>=C1MAP_BODY_COUNT||!k->generation||k->generation!=cod1MapTrees.generation||
    !k->identity||!k->tree||!k->record||!k->model||!k->topology||
    !cod1MapTrees.ready||!cod1MapTrees.retained||cod1MapTrees.moving||cod1MapTrees.closing||
    cod1MapTrees.closed[i]||cod1MapTrees.detached[i]||cod1MapReview||cod1DisplacedReview||
    cod1GenericOperation.busy||level.spawning||level.restarted||
    (cod1ActorLookOperation.busy&&(cod1ActorLookOperation.cancelled||phase!=C1BODY_POSE_READY))||
    !cod1EntityActive||!cod1EntityReady||level.time!=k->now||k->bank.epoch!=ref->epoch||
    (!G_Cod1ActorReserveSettled()&&(phase!=C1BODY_POSE_READY||cod1ActorLookOperation.busy||
     !ActorPredictionBodyRead(ref)))||!G_Cod1ActorPlacedMapDataCurrent(&k->bank,C1GA_COUNT-1)||
    !BodyMemberAt(i,ref)||!G_Cod1EntitySameAllocation(ref)||!BodyPoseUnattached(ref)||
    cod1ActorByEntity[ref->slot]||cod1SentientByEntity[ref->slot]||AmmoCandidateOwned(ref))return 0;
 p=cod1MapTrees.pose+i;r=cod1MapTrees.body+i;m=cod1MapTrees.models+i;t=cod1MapTrees.other+i+1;
 return p->phase==phase&&p->tick<=k->now&&
    (phase==C1BODY_POSE_CAPTURED?p->tick==k->now:p->model==k->model&&p->topology==k->topology)&&
    r->nodes&&r->names&&r->notify&&r->notify->ownerIdentity==k->identity&&r->revision==k->record&&
    ActorMapSlotMatches(t)&&t->live&&t->rows&&t->revision==k->tree&&
    !m->busy&&!m->cancelled&&m->tree==k->identity&&m->bank==k->generation&&
    m->key.lease==k->model&&m->model.topologySerial==k->topology&&
    m->key.epoch==ref->epoch&&m->key.generation==ref->generation&&m->key.slot==ref->slot;
}
static int BodyPoseOwner(const C1BodyPoseKey*k,int phase){
 return !cod1ActorLookOperation.busy&&G_Cod1ActorReserveSettled()&&BodyPoseOwnerRead(k,phase);
}
typedef struct {
 const C1BodyPoseKey*live;
 C1BodyPoseKey key;
 C1BodyPose saved;
 Ground6Provider outer;
 const Ground6Provider*api;
} C1BodyPoseWork;
static int BodyPoseFence(void*ctx,const Ground6Request*request){
 C1BodyPoseWork*w=ctx;
 const gentity_t*e=g_entities+w->key.entity.slot;
 if(cod1MapTrees.poseCancelled||w->outer.current(w->outer.owner,request)!=1||cod1MapTrees.poseCancelled||
    memcmp(w->live,&w->key,sizeof(w->key))||memcmp(w->api,&w->outer,sizeof(w->outer))||
    !BodyPoseOwner(&w->key,C1BODY_POSE_CAPTURED))return 0;
 return !memcmp(cod1MapTrees.pose+w->key.slot,&w->saved,sizeof(w->saved))&&
    !memcmp(e->r.currentOrigin,request->origin,12)&&!memcmp(&e->r.currentAngles[YAW],&request->yaw,4);
}
static int BodyPoseTrace(void*ctx,const Ground6Capsule*q,c1ap14Trace_t*hit){
 C1BodyPoseWork*w=ctx;
 return w->outer.trace(w->outer.owner,q,hit)==1;
}
static int BodyPoseSample(C1BodyPoseWork*w,Ground6Request*request,c1apr14State_t*pose){
 Ground6Borrow b;
 const gentity_t*e=g_entities+w->key.entity.slot;
 b.live=request;b.api.owner=w;b.api.current=BodyPoseFence;b.api.trace=BodyPoseTrace;
 request->now=w->key.now;request->slot=w->key.entity.slot;request->entry=1;
 /* Original conversion writes the body's mask before the first support sample. */
 request->mask=UINT32_C(0x00820011);
 memcpy(request->origin,e->r.currentOrigin,12);request->yaw=e->r.currentAngles[YAW];
 memcpy(&request->pose.disabled,w->saved.cells,sizeof(w->saved.cells));
 if(w->saved.support&&!request->pose.disabled){
  request->pose.disabled=1;request->pose.start=request->now;request->pose.duration=500;
  request->pose.bodyPitch=request->pose.feetPitch=0;
 }
 *pose=request->pose;b.in=*request;
 if(!Ground6Point(request->origin)||!(request->yaw>=-65536&&request->yaw<=65536)||
    !Ground6Current(&b))return 0;
 if(w->saved.support&&(!w->outer.trace||!Ground6Sample(&b,pose)))return 0;
 return Ground6Current(&b);
}
static __declspec(noinline) int BodyPoseFinalize(const C1BodyPoseKey*k,const Ground6Provider*api){
 C1BodyPoseWork w={0};
 c1apr14State_t pose;
 Ground6Request request={0};
 C1BodyPose*p;
 unsigned char fp[108];uint32_t mx;
 int ok;
 if(cod1MapTrees.poseBusy){cod1MapTrees.poseCancelled=1;return 0;}
 if(!k||!api||!api->current||!ActorGoalBuffers(k,sizeof(*k),NULL,0,NULL,0)||ActorGenericPrivate(k,sizeof(*k))||ActorGenericPrivate(api,sizeof(*api))||
    !BodyPoseOwner(k,C1BODY_POSE_CAPTURED))return 0;
 p=cod1MapTrees.pose+k->slot;
 w.live=k;w.key=*k;w.saved=*p;w.api=api;w.outer=*api;
 cod1MapTrees.poseBusy=1;cod1MapTrees.poseCancelled=0;
 __asm fnsave fp
 __asm stmxcsr mx
 Ground6FP();
 ok=BodyPoseSample(&w,&request,&pose);
 __asm ldmxcsr mx
 __asm frstor fp
 ok=ok&&!cod1MapTrees.poseCancelled;
 cod1MapTrees.poseBusy=cod1MapTrees.poseCancelled=0;
 if(!ok)return 0;
 memcpy(p->cells,&pose.disabled,sizeof(p->cells));
 p->model=w.key.model;p->topology=w.key.topology;p->phase=C1BODY_POSE_READY;
 return 1;
}
/* Six simulation fields. Never reinterpret as the v29 controller. */
static int BodyPoseRead(const C1BodyPoseKey*k,uint32_t out[6]){
 if(!k||!out||!ActorGoalBuffers(k,sizeof(*k),out,24,NULL,0)||ActorGenericPrivate(k,sizeof(*k))||ActorGenericPrivate(out,24)||
    !BodyPoseOwner(k,C1BODY_POSE_READY))return 0;
 memcpy(out,cod1MapTrees.pose[k->slot].cells,24);
 return 1;
}

/* Synchronous private GAME source. No VM, model, resource, trace or other
 * provider may run inside the scan. Use the existing allocation and tree. */
static C1PoseRow*PoseReserve(C1PoseTable*t,unsigned ordinal,const GscEntityRef*ref){
 unsigned prior;
 C1PoseRow*r;
 if(ordinal>=C1POSE_COUNT||!ref->generation||ref->epoch!=t->epoch||ref->slot>=MAX_GENTITIES)return NULL;
 prior=t->index[ref->slot];
 if(prior<C1POSE_COUNT&&t->rows[prior].stamp==t->stamp&&t->rows[prior].entity.slot==ref->slot)return NULL;
 r=t->rows+ordinal;
 if(r->stamp==t->stamp)return NULL;
 t->index[ref->slot]=(unsigned char)ordinal;
 r->stamp=t->stamp;r->entity=*ref;
 ++t->count;return r;
}
static int PoseCollect(C1PoseTable*t,uint64_t serial,int now){
 const cod1ActorBankOwner_t*b=&cod1GenericMapOwner;
 unsigned i;
 if(!serial||now<0||now!=level.time||!cod1EntityActive||!cod1EntityReady||level.spawning||level.restarted||
    !cod1MapTrees.generation||cod1MapTrees.moving||cod1MapTrees.closing||cod1MapTrees.poseBusy||
    cod1MapReview||cod1DisplacedReview||cod1ActorLookOperation.busy||!G_Cod1ActorReserveSettled()||
    !G_Cod1ActorPlacedMapDataCurrent(b,C1GA_COUNT-1))return 0;
 t->stamp=serial;t->epoch=b->epoch;t->generation=cod1MapTrees.generation;t->now=now;t->count=0;
 for(i=0;i<COD1_ACTOR_CAPACITY;i++){
  const cod1ActorRecord_t*a=cod1Actors+i;
  const cod1ActorLease_t*l=&cod1ActorXAnim[i].lease;
  C1PoseRow*r;
  if(a->activation<0){if(l->serial)return 0;continue;}
  if(!a->nativeDataInitialized||a->modelBusy||a->modelMethodBusy||a->spatial.busy||a->dobj.busy||
     l->actorIndex!=i||l->kind!=COD1_ACTOR_LEASE_ACTOR||!ActorMapTreeForLease(l)||
     BodyAllocationHeld(&a->owner))return 0;
  r=PoseReserve(t,i,&a->owner);
  if(!r)return 0;
  /* Same six words as ActorProneRead, without copying unrelated nodes. */
  memcpy(r->cells,a->nativeData.actor.zeroCells+3,sizeof(r->cells));
 }
 for(i=0;i<C1MAP_BODY_COUNT;i++){
  const C1GARecord*g=cod1MapTrees.body+i;
  const C1BodyModel*m=cod1MapTrees.models+i;
  C1BodyPoseKey k;
  C1PoseRow*r;
  if(!g->used||cod1MapTrees.detached[i]){
   if(cod1MapTrees.pose[i].phase||m->key.lease||m->busy)return 0;
   continue;
  }
  if(!g->notify)return 0;
  k.bank=*b;k.entity=g->lease.entity;k.slot=i;k.generation=t->generation;
  k.identity=g->notify->ownerIdentity;k.record=g->revision;k.tree=cod1MapTrees.other[i+1].revision;
  k.model=m->key.lease;k.topology=m->model.topologySerial;k.now=now;
  if(!BodyPoseOwner(&k,C1BODY_POSE_READY))return 0;
  r=PoseReserve(t,COD1_ACTOR_CAPACITY+i,&k.entity);
  if(!r)return 0;
  memcpy(r->cells,cod1MapTrees.pose[i].cells,sizeof(r->cells));
 }
 return 1;
}
/* Issue a new serial even for aborted work. Stale index bytes then need no
 * clearing. Do not copy or replace the published side on an invalid source. */
int G_Cod1PublishPoseFields(int now){
 C1PoseOwner*o=&cod1MapTrees.publication;
 const C1PoseTable*cur=o->side+o->front;
 unsigned next=o->front^1;
 if(o->issued==UINT64_MAX||now!=level.time||(cur->stamp&&now<=cur->now))return 0;
 if(!PoseCollect(o->side+next,++o->issued,now))return 0;
 o->front=next;return 1;
}
/* Copy out by the exact published handle. A later source mutation alone
 * cannot modify this result. A new successful publication retires the handle. */
typedef struct {
 GscEntityRef entity;
 uint64_t generation,stamp;
 int now;
} C1PoseRead;
static int PoseReadFields(const C1PoseRead*q,uint32_t cells[6]){
 const C1PoseOwner*o=&cod1MapTrees.publication;
 const C1PoseTable*t=o->side+o->front;
 const C1PoseRow*r;
 unsigned i;
 if(!q||!cells||!ActorGoalBuffers(q,sizeof(*q),cells,24,NULL,0)||
    ActorGenericPrivate(q,sizeof(*q))||ActorGenericPrivate(cells,24)||
    !q->stamp||t->stamp!=q->stamp||t->now!=q->now||t->generation!=q->generation||
    !cod1MapTrees.ready||cod1MapTrees.closing||!cod1EntityActive||level.restarted||
    cod1MapTrees.generation!=t->generation||cod1EntityEpoch!=t->epoch||
    q->entity.epoch!=t->epoch||q->entity.slot>=MAX_GENTITIES)return 0;
 i=t->index[q->entity.slot];
 if(i>=C1POSE_COUNT)return 0;
 r=t->rows+i;
 if(r->stamp!=t->stamp||!ActorRefEqual(&q->entity,&r->entity))return 0;
 memcpy(cells,r->cells,24);
 return 1;
}

extern uint64_t G_Cod1MapBodyPhysical(const GscEntityRef*);
/* A displaced body can still have registered animation names. The clock
 * must have finished delivering its notifications before the switch.
 * Bind those registrations to the reviewed record until its release. */
static int BodyRegistrationsIdle(const C1GARecord*r){
 unsigned i;
 if(!r->notify||!r->names||r->notify->nameCount>C1GA_COUNT)return 0;
 for(i=0;i<C1GA_COUNT;i++)
  if(r->notify->pending[i]||r->notify->pendingTick[i])return 0;
 return 1;
}
typedef struct {
 cod1ActorBankOwner_t bank;
 cod1ActorLease_t displaced,survivor;
 unsigned slot;
 uint64_t generation,oldIdentity,oldGraph,oldTree,identity,graph,tree,model,topology;
 uint64_t oldRegistration;
 unsigned oldNames;
 int now;
} C1BodyRelease;
static int BodyReleaseValid(const C1BodyRelease*q){
 unsigned i=q->survivor.actorIndex,j=q->slot;
 const C1BodyModel*m;
 const C1GARecord*d,*r;
 const C1ActorXAnim*owner;
 const c1XAnimTree_t*old,*live;
 const GscEntityRef*ref=&q->survivor.entity;
 if(i>=COD1_ACTOR_CAPACITY||j>=C1MAP_BODY_COUNT||!q->generation||!q->identity||
    !q->oldIdentity||q->oldIdentity==q->identity||!q->model||!q->topology||
    cod1MapTrees.closing||!cod1MapTrees.ready||!cod1MapTrees.retained||
    cod1MapTrees.generation!=q->generation||cod1MapTrees.closed[j]||cod1MapTrees.detached[j]||
    cod1MapReview||cod1DisplacedReview||cod1GenericOperation.busy||cod1ActorLookOperation.busy||
    cod1NativeAnimEnabled||cod1NativeDObjEnabled||!cod1EntityActive||!cod1EntityReady||
    level.time!=q->now||level.spawning||level.restarted||cod1ActorReserve.owner||
    !G_Cod1ActorReserveSettled()||!G_Cod1ActorPlacedMapDataCurrent(&q->bank,C1GA_COUNT-1)||
    q->bank.epoch!=ref->epoch||!G_Cod1EntitySameAllocation(ref)||!BodyMemberAt(j,ref)||
    cod1ActorByEntity[ref->slot]||cod1SentientByEntity[ref->slot]||
    cod1Actors[i].activation>=0||cod1GenericActors[i].used)return 0;
 m=cod1MapTrees.models+j;r=cod1MapTrees.body+j;d=cod1MapTrees.deferred+i;
 owner=cod1ActorXAnim+i;old=&owner->tree;live=cod1MapTrees.other+1+j;
 /* The ordinary physical reader must see the linked model both before
  * and after the guarded callback. It cannot run during a tree move. */
 return G_Cod1MapBodyPhysical(ref)==q->model&&
  !owner->lease.serial&&!owner->identity&&!m->busy&&!m->cancelled&&
  m->key.lease==q->model&&m->model.topologySerial==q->topology&&
  m->key.slot==ref->slot&&m->key.epoch==ref->epoch&&m->key.generation==ref->generation&&
  m->bank==q->generation&&m->tree==q->identity&&
  d->used&&d->nodes&&BodyRegistrationsIdle(d)&&d->notify->nameCount==q->oldNames&&
  d->notify->serial==q->oldRegistration&&q->oldNames<=old->live&&
  r->used&&r->nodes&&r->notify&&r->names&&d->nodes!=r->nodes&&d->notify!=r->notify&&d->names!=r->names&&
  d->revision==q->oldGraph&&r->revision==q->graph&&
  d->notify->ownerIdentity==q->oldIdentity&&r->notify->ownerIdentity==q->identity&&
  !memcmp(&d->lease,&q->displaced,sizeof(d->lease))&&!memcmp(&r->lease,&q->survivor,sizeof(r->lease))&&
  old->revision==q->oldTree&&live->revision==q->tree&&ActorMapSlotMatches(old)&&ActorMapSlotMatches(live)&&
  old->live&&live->live&&old->rows&&live->rows&&old->rows!=live->rows&&old->slots!=live->slots&&
  old->revision<UINT64_MAX-1&&old->serverPoseRevision<UINT64_MAX-1;
}
static int BodyReleaseDeferred(const C1BodyRelease*input,
 int(*switched)(const C1BodyRelease*,void*),void*ctx){
 C1BodyRelease key;
 C1GARecord*d;
 int ok;
 if(cod1MapTrees.moving){cod1MapTrees.cancelled=1;return 0;}
 if(!input||!switched||ActorGenericPrivate(input,sizeof(*input)))return 0;
 memcpy(&key,input,sizeof(key));
 if(!BodyReleaseValid(&key))return 0;
 cod1MapTrees.moving=1;cod1MapTrees.cancelled=0;
 ok=switched(input,ctx)==1&&!cod1MapTrees.cancelled;
 cod1MapTrees.moving=cod1MapTrees.cancelled=0;
 if(!ok||memcmp(input,&key,sizeof(key))||!BodyReleaseValid(&key))return 0;
 d=cod1MapTrees.deferred+key.survivor.actorIndex;
 ActorMapDropRows(&cod1ActorXAnim[key.survivor.actorIndex].tree);
 ActorGenericFreeOwned(d);
 memset(d,0,sizeof(*d));
 return 1;
}

#include "g_cod1_actor_map_body.inc"
/* A body has no live Actor or Sentient. Check the original body row,
 * model, pose, clock and drained registrations before and after the
 * explicit script delete notification. G_FreeEntity unlinks the entity
 * before its first guard, but keeps the body model until both guards. */
static int DeleteBodyCurrent(const GscEntityRef*ref,const Cod1DeleteBody*b,int linked){
 C1BodyPoseKey k;
 const C1GARecord*r;
 const C1BodyPose*p;
 const gentity_t*e;
 unsigned j=b->slot;
 if(j>=C1MAP_BODY_COUNT||!ActorRefEqual(ref,&b->lease.entity)||
    !ActorMapOutsideClock()||cod1MapTrees.poseBusy||!G_Cod1BspBodyOwner(&b->lease)||
    !BodyMemberAt(j,ref)||b->generation!=cod1MapTrees.generation)return 0;
 r=cod1MapTrees.body+j;p=cod1MapTrees.pose+j;e=g_entities+ref->slot;
 if(e->neverFree||!!e->r.linked!=linked||p->open||p->frame!=b->frame||p->gameFrame!=b->gameFrame||
    r->tick!=b->tick||r->notify->serial!=b->registration||r->notify->nameCount!=b->names||
    !BodyRegistrationsIdle(r)||b->placed!=(PlacedFind(ref)!=NULL)||
    (b->placed&&cod1MapTrees.evicted[b->lease.actorIndex].serial))return 0;
 memset(&k,0,sizeof(k));
 k.bank=cod1GenericMapOwner;k.entity=*ref;k.slot=j;k.now=level.time;
 k.generation=b->generation;k.identity=b->identity;k.tree=b->tree;k.record=b->record;
 k.model=b->model;k.topology=b->topology;
 return BodyPoseOwner(&k,C1BODY_POSE_READY)&&(!linked||G_Cod1MapBodyPhysical(ref)==b->model);
}
static int DeleteBodyCapture(const GscEntityRef*ref,Cod1DeleteBody*out){
 Cod1DeleteBody b={0};
 const C1GARecord*r;
 const C1BodyPose*p;
 unsigned j;
 if(!ref||!out||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||
    (j=cod1MapTrees.bodyByEntity[ref->slot]-1)>=C1MAP_BODY_COUNT||!BodyMemberAt(j,ref))return 0;
 r=cod1MapTrees.body+j;p=cod1MapTrees.pose+j;
 if(!r->notify)return 0;
 b.lease=r->lease;b.slot=j;b.generation=cod1MapTrees.generation;
 b.identity=r->notify->ownerIdentity;b.tree=cod1MapTrees.other[j+1].revision;b.record=r->revision;
 b.model=p->model;b.topology=p->topology;b.frame=p->frame;b.gameFrame=p->gameFrame;
 b.tick=r->tick;b.registration=r->notify->serial;b.names=r->notify->nameCount;
 b.placed=PlacedFind(ref)!=NULL;
 if(!DeleteBodyCurrent(ref,&b,1))return 0;
 *out=b;return 1;
}
/* Retain the closed animation tree for the same deferred release as
 * ordinary body replacement. Only a placed declaration needs a receipt. */
static int DeleteBodyRetired(const GscEntityRef*ref,const Cod1DeleteBody*b){
 const unsigned j=b->slot;
 const C1GARecord*r;
 if(j>=C1MAP_BODY_COUNT||b->generation!=cod1MapTrees.generation||
    !G_Cod1EntityDeleteRetiredIdentity(ref,&b->lease)||BodyAllocationHeld(ref)||
    !cod1MapTrees.closed[j]||!cod1MapTrees.detached[j]||cod1MapTrees.models[j].key.lease||
    cod1MapTrees.models[j].busy||cod1MapTrees.other[j+1].revision!=b->tree)return 0;
 r=cod1MapTrees.body+j;
 if(!r->used||!r->notify||memcmp(&r->lease,&b->lease,sizeof(b->lease))||
    r->notify->ownerIdentity!=b->identity||r->revision!=b->record||
    r->notify->serial!=b->registration||r->notify->nameCount!=b->names||!BodyRegistrationsIdle(r))return 0;
 if(b->placed){
  if(cod1MapTrees.evicted[b->lease.actorIndex].serial)return 0;
  cod1MapTrees.evicted[b->lease.actorIndex]=b->lease;
 }
 return 1;
}
#include "g_cod1_entity_delete_runtime_actor.inc"
#include "g_cod1_dropped_item.inc"
#include "g_cod1_actor_spawn_factory.inc"
#include "g_cod1_entity_delete_factory_actor.inc"
#include "g_cod1_actor_eviction.inc"
#include "g_cod1_move_delta.inc"
#include "g_cod1_navigation_actor_input.inc"

static void C1AB_First(C1AB_Actor *row,unsigned bit,unsigned *count) {
    if(!(row->seen&bit)){row->seen|=bit;++*count;}
}

/* Sample a closed step with a fresh pose. The unmounted path publishes
 * that pose after ActorMapGoalFrame updates the range result. Pending
 * orders can retain a previous position. They prove no route or arrival. */
static void C1AB_Follow(const cod1ActorRecord_t *a,const cod1SentientRecord_t *s,const gentity_t *e) {
    const GscEntityRef *ref=&s->rawGoal.entityGoal;
    const unsigned node=s->rawGoal.node004c;
    const unsigned char *path=(const unsigned char*)a->defaults.pathWords;
    const cod1SentientRecord_t *leader;
    C1AB_Actor *row;
    unsigned index;
    int same;
    if(!a->alive||!a->nativeDataInitialized||!a->spatial.linked||
       a->goal.assigned||!a->goal.assignment||a->turretMount.mounted||
       !s->followSerial||!s->chainGraph||s->chainGraph!=a->goalGraphReceipt||
       s->followTime!=level.time||s->followPending!=(unsigned)!node||
       !G_Cod1EntitySameAllocation(ref)||!g_entities[ref->slot].client)return;
    index=cod1SentientByEntity[ref->slot];
    if(!index||index>COD1_SENTIENT_CAPACITY)return;
    leader=cod1Sentients+index-1;
    if(leader->kind!=COD1_ACTOR_LEASE_PLAYER||leader->serial!=s->followSerial||
       leader->chainGraph!=s->chainGraph||!leader->node0044||leader->anchorTime>level.time||
       !ActorRefEqual(ref,&leader->owner))return;
    row=C1AB_Row(a);
    if(!row)return;
    C1AB_First(row,1,&c1ab.bound);
    if(row->chainGraph!=s->chainGraph||row->leaderSerial!=leader->serial||
       row->assignment!=a->goal.assignment||!ActorRefEqual(&row->leader,ref)){
        row->chainGraph=s->chainGraph;row->leaderSerial=leader->serial;
        row->assignment=a->goal.assignment;row->leader=*ref;
        row->destination=row->lastDestination=0;
    }
    if(!node){
        C1AB_First(row,2,&c1ab.pending);
        row->destination=0;
        return;
    }
    if(memcmp(s->rawGoal.position,a->goal.position,sizeof(row->goal)))return;
    C1AB_First(row,4,&c1ab.goals);
    if(row->lastDestination&&row->lastDestination!=node)++c1ab.changes;
    row->lastDestination=node;
    same=row->destination==node&&level.time>=50&&row->tick==level.time-50&&
         !memcmp(row->goal,a->goal.position,sizeof(row->goal));
    if(!same)row->routed=row->approached=0;
    row->destination=node;row->tick=level.time;
    if(!a->mapPath.frame||a->mapPath.goal!=a->goal.assignment||s->rawGoal.node0040){
        row->destination=0;
        return;
    }
    if(!row->routed&&a->pathGraphReceipt==s->chainGraph&&C1PFData(path,e->r.currentOrigin)&&
       C1PFFloat(path,0x38c)==a->goal.position[0]&&C1PFFloat(path,0x390)==a->goal.position[1]&&
       C1PFFloat(path,0x394)==a->goal.position[2]){
        C1AB_First(row,8,&c1ab.routes);row->routed=1;
    }
    if(same&&row->routed&&!row->approached&&
       (row->origin[0]!=e->r.currentOrigin[0]||row->origin[1]!=e->r.currentOrigin[1])){
        double before=0,after=0;
        for(int i=0;i<3;i++){
            const double b=(double)row->origin[i]-row->goal[i];
            const double x=(double)e->r.currentOrigin[i]-row->goal[i];
            before+=b*b;after+=x*x;
        }
        if(after<before){C1AB_First(row,16,&c1ab.moved);row->approached=1;}
    }
    if(row->approached&&a->rawGoalCell078f==1)C1AB_First(row,32,&c1ab.arrived);
    VectorCopy(a->goal.position,row->goal);
    VectorCopy(e->r.currentOrigin,row->origin);
}

static void C1AB_Finish(void) {
    if(!c1ab.active)return;
    c1ab.active=0;
    G_Printf("[ActorBench] actions shots=%u fireevents=%u cover_claim=%u cover_arrive=%u cover_hold=%u cover_switch=%u "
             "follow_bound=%u follow_pending=%u follow_goal=%u follow_route=%u follow_moved=%u follow_arrive=%u follow_switch=%u\n",
             c1ab.shots,c1ab.fireEvents,c1ab.claims,c1ab.arrivals,c1ab.holds,c1ab.switches,
             c1ab.bound,c1ab.pending,c1ab.goals,c1ab.routes,c1ab.moved,c1ab.arrived,c1ab.changes);
}

/* Optional evidence for a short interval of an actual Actor Benchmark.
 * Begin reads ab_trace once. No reference into gameplay survives a sample.
 * The five local signatures restart at the requested window. The ordinary
 * simulation signature keeps its own initial value and update order. */
typedef struct {
    int first,last;
    uint32_t roll[5];
} C1ABTrace;

static int C1AB_TraceMs(const char **at) {
    const char *s=*at;
    int n=0;
    while(*s>='0'&&*s<='9'&&(s - *at)<6)n=n*10+(*s++-'0');
    if(s==*at||n>600000||n%50)return -1;
    *at=s;
    return n;
}

static void C1AB_TraceInit(C1ABTrace *t) {
    char text[32];
    const char *s=text;
    int lo,hi;
    t->last=-1;
    if(!c1ab.active)return;
    trap_Cvar_VariableStringBuffer("ab_trace",text,sizeof(text));
    if(!*s||!strcmp(s,"0"))return;
    if((lo=C1AB_TraceMs(&s))<0||*s++!='-'||(hi=C1AB_TraceMs(&s))<lo||*s||hi-lo>2000){
        G_Printf("[ABTrace] invalid ab_trace, use elapsed ms e.g. 1050-2000 (50 ms steps, span <= 2000)\n");
        return;
    }
    t->first=lo;t->last=hi;
    for(int k=0;k<5;k++)t->roll[k]=2166136261u;
}

/* Log bit patterns even for -0. Each word has eight lower-case hex digits. */
static char *C1AB_TraceHex(char *dst,uint32_t x) {
    for(int n=28;n>=0;n-=4)*dst++="0123456789abcdef"[(x>>n)&15];
    return dst;
}

static void C1AB_TraceActor(C1ABTrace *t,int ms,const uint32_t fields[15],const entityState_t *s) {
    uint32_t words[98],mask[4]={0};
    unsigned version=s->cod1TurretActorTick==level.time?(unsigned)s->cod1TurretActorVersion:0;
    char data[8*(15+1+4+98)+1],*at=data;
    _Static_assert(sizeof(words)==sizeof(s->cod1TurretActorGenericCurrent),"Actor Benchmark wire changed");
    _Static_assert(sizeof(data)+48<1024,"G_Printf buffer");
    for(unsigned i=0;i<15;i++){
        unsigned k=i<9?0:i<12?1:2;
        t->roll[k]=(t->roll[k]^fields[i])*16777619u;
        at=C1AB_TraceHex(at,fields[i]);
    }
    at=C1AB_TraceHex(at,version);
    if(version){
        const unsigned char *p=(const unsigned char *)s->cod1TurretActorGenericCurrent;
        memcpy(words,p,sizeof(words));
        /* Version 29 stores 60 weights followed by the first 38 phases
         * in the measured bank. Other versions keep their raw offsets. */
        for(unsigned i=0;i<sizeof(words);i++){
            unsigned k=i<60*4?3:4;
            t->roll[k]=(t->roll[k]^p[i])*16777619u;
        }
        for(unsigned i=0;i<98;i++)if(words[i])mask[i/32]|=1u<<(i%32);
        for(unsigned i=0;i<4;i++)at=C1AB_TraceHex(at,mask[i]);
        for(unsigned i=0;i<98;i++)if(words[i])at=C1AB_TraceHex(at,words[i]);
    }
    *at=0;
    G_Printf("[ABTrace] a %d %s\n",ms,data);
}

static void C1AB_TraceTick(C1ABTrace *t,int ms,unsigned population,unsigned signature) {
    char data[32*8+1],*at=data;
    const gclient_t *cl=level.num_entities>0&&g_entities[0].inuse?g_entities[0].client:NULL;
    if(cl){
        const usercmd_t *cmd=&cl->pers.cmd;
        const playerState_t *ps=&cl->ps;
        uint32_t p[32]={
            ps->commandTime,cmd->serverTime,cl->lastCmdTime,
            cmd->buttons,cmd->wbuttons,cmd->weapon,
            cmd->forwardmove,cmd->rightmove,cmd->upmove,
            cmd->angles[0],cmd->angles[1],cmd->angles[2],
            ps->pm_type,ps->pm_flags,ps->groundEntityNum,ps->viewheight,
            ps->weapon,ps->weaponstate,g_entities[0].health,ps->eFlags
        };
        memcpy(p+20,ps->origin,12);memcpy(p+23,ps->velocity,12);
        memcpy(p+26,ps->viewangles,12);memcpy(p+29,g_entities[0].r.currentOrigin,12);
        for(int i=0;i<32;i++)at=C1AB_TraceHex(at,p[i]);
    }else *at++='-';
    *at=0;
    for(int k=0;k<5;k++)t->roll[k]=(t->roll[k]^population)*16777619u;
    G_Printf("[ABTrace] s %d %d %u %08x %08x%08x%08x%08x%08x %s\n",
        ms,level.time,population,signature,t->roll[0],t->roll[1],t->roll[2],t->roll[3],t->roll[4],data);
}

/* Read-only check of the population actually reached by the benchmark.
 * No per-entity scans in ordinary levels. No VM reads, plays or pose calls.
 * The rolling signature covers logical simulation fields, never addresses,
 * struct padding, QPC or the varying number of draws between GAME ticks. */
void G_Cod1ActorBenchmarkSample(int elapsed,int last) {
    static struct {
        unsigned hash,steps,peak,born,moved,hurt,died,acquired,poses;
        struct {uint64_t serial; vec3_t pos; int hp,alive,enemy;} prior[COD1_ACTOR_CAPACITY];
    } run;
    static C1ABTrace window={0,-1,{0}};
    int tracing;
    unsigned i,k,population=0,live=0,visible=0,moving=0,enemies=0;
    if(!elapsed){
        memset(&run,0,sizeof(run));
        run.hash=2166136261u;
        C1AB_TraceInit(&window);
    }
    tracing=c1ab.active&&elapsed>=window.first&&elapsed<=window.last;
    if(tracing&&elapsed==window.first)
        G_Printf("[ABTrace] begin %d %d %08x %d\n",window.first,window.last,run.hash,g_syncronousClients.integer);
    run.steps++;
    for(i=0;i<COD1_ACTOR_CAPACITY;i++){
        const cod1ActorRecord_t *a=cod1Actors+i;
        const cod1SentientRecord_t *s;
        const gentity_t *e;
        unsigned slot=a->owner.slot,enemy=0;
        uint32_t fields[15];
        if(!a->serial||slot>=(unsigned)level.num_entities||cod1ActorByEntity[slot]!=i+1||
           a->sentientIndex>=COD1_SENTIENT_CAPACITY)continue;
        s=cod1Sentients+a->sentientIndex;
        e=g_entities+slot;
        if(!e->inuse||s->serial!=a->serial||!ActorRefEqual(&s->owner,&a->owner))continue;
        population++;
        if(a->alive&&a->nativeDataInitialized&&a->spatial.linked)live++;
        /* The spatial owner stays NOCLIENT. Count GAME's owned pose packet,
         * not snapshot admission (that is measured separately in SERVER). */
        if(e->r.linked&&e->s.cod1TurretActorVersion&&e->s.cod1TurretActorTick==level.time){
            visible++;run.poses++;
            if(c1ab.active&&s->rawGoal.entityGoal.epoch)C1AB_Follow(a,s,e);
        }
        if(s->enemyKnown&&s->enemy.epoch){enemy=s->enemy.slot+1;enemies++;}
        if(run.prior[i].serial!=a->serial){
            run.born++;
            if(enemy)run.acquired++;
        }else{
            if(e->r.currentOrigin[0]!=run.prior[i].pos[0]||
               e->r.currentOrigin[1]!=run.prior[i].pos[1]){
                moving++;run.moved++;
            }
            if(e->health<run.prior[i].hp)run.hurt++;
            if(!a->alive&&run.prior[i].alive)run.died++;
            if(enemy&&enemy!=run.prior[i].enemy)run.acquired++;
        }
        run.prior[i].serial=a->serial;
        VectorCopy(e->r.currentOrigin,run.prior[i].pos);
        run.prior[i].hp=e->health;run.prior[i].alive=a->alive;run.prior[i].enemy=enemy;
        fields[0]=slot;fields[1]=i;fields[2]=e->health;fields[3]=a->alive;
        fields[4]=enemy;fields[5]=a->nativeDataInitialized;fields[6]=a->goal.assigned;
        fields[7]=(uint32_t)a->scriptedController.selectionSerial;
        fields[8]=a->dobj.summary.modelCount;
        memcpy(fields+9,e->r.currentOrigin,12);memcpy(fields+12,e->r.currentAngles,12);
        for(k=0;k<15;k++)run.hash=(run.hash^fields[k])*16777619u;
        if(e->s.cod1TurretActorTick==level.time&&e->s.cod1TurretActorVersion){
            const unsigned char *p=(const unsigned char *)e->s.cod1TurretActorGenericCurrent;
            for(k=0;k<sizeof(e->s.cod1TurretActorGenericCurrent);k++)
                run.hash=(run.hash^p[k])*16777619u;
        }
        if(tracing)C1AB_TraceActor(&window,elapsed,fields,&e->s);
    }
    run.hash=(run.hash^population)*16777619u;
    if(tracing)C1AB_TraceTick(&window,elapsed,population,run.hash);
    if(population>run.peak)run.peak=population;
    if(last||!(elapsed%1000))
        G_Printf("[ActorBench] sample ms=%d steps=%u actors=%u live=%u wire=%u moving=%u enemies=%u peak=%u born=%u moved=%u hurt=%u died=%u acquired=%u poses=%u state=%08x\n",
            elapsed,run.steps,population,live,visible,moving,enemies,run.peak,run.born,
            run.moved,run.hurt,run.died,run.acquired,run.poses,run.hash);
    if(last)C1AB_Finish();
}

#else
typedef int cod1_entity_host_disabled_translation_unit;
#endif

#include "g_cod1_r243_stance.inc"
#include "g_cod1_actor_float.inc"
#include "g_cod1_r243_animtime.inc"
