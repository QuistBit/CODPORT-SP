/* No other owner is present in this component. Guard refusal is injected,
 * not a claim that a normal script_model also owns a loop effect. */
#include <float.h>
#include <math.h>
#define COD1_GSC_TEST_WIP 1
static int refuse,failures,swap,used;
static char strings[4][64];
static int g_cod1ScriptScaleRejected;
static int g_cod1MapEntities=1;
static uint64_t cod1ActorEngineSceneBusyEpoch,cod1ActorDObjSceneBusyEpoch;
#define COD1_ACTOR_CAPACITY_TEST 1
static struct {int activation;struct {int present,busy;} dobj;struct {int linked,busy;} spatial;} testActors[COD1_ACTOR_CAPACITY_TEST]={{-1}};
#undef COD1_ACTOR_CAPACITY
#define COD1_ACTOR_CAPACITY COD1_ACTOR_CAPACITY_TEST
#define cod1Actors testActors
static struct {GscEntityRef entity;int dobjPresent,dobjBusy,worldPresent,worldBusy;} cod1AmmoCandidates[MAX_GENTITIES];
static int (*cod1CarbineSpawn)(const char*,const float*,int,GscEntityRef*,char*,size_t);
static uint64_t cod1CarbineSpawnEpoch;
gclient_t g_clients[MAX_CLIENTS];
gitem_t bg_itemlist[2];
int bg_numItems=1;
char *G_NewString(const char *s){CHECK(used<4&&!strcmp(s,"script_model"));return strcpy(strings[used++],s);}
#define G_Cod1RngOwnerPolicy() COD1_RNG_POLICY_FRESH_SP
#define G_Cod1RngOwnerReady() 1
#define G_Cod1GscCampaignRetire47() ((void)0)
#define G_Cod1TurretFactoryMapCleanup() 1
#define G_Cod1VehicleMapCleanup() 1
#define MoveDeltaBankReset() ((void)0)
#define G_Cod1PlayerLifetimeMapReset() ((void)0)
#define G_Cod1LoopSoundMapCleanup() 1
#define G_Cod1LoopFxMapCleanup() 1
#define AmmoWorldSceneCleanup() 1
#define ActorSpatialSceneCleanup() 1
#define G_Cod1NodeRegistryClear() ((void)0)
#define EntityLinksReset() ((void)0)
#define ModelPartReset() ((void)0)
#define ActorPoolReset() ((void)0)
#define TurretReset() ((void)0)
#define StartOriginResourcesReset() ((void)0)
#define DeleteTransactionOwnerReset() ((void)0)
#define G_Cod1ItemLifecycleReset() ((void)0)
#define G_Cod1DroppedItemsReset() ((void)0)
#define G_Cod1YawMotionReset() ((void)0)
#define NativeStaticMapReset() ((void)0)
#define G_Cod1TurretFactoryBeforeFree(r) 1
#define G_Cod1PlayerLifetimeBeforeBirth(e,r) ((void)0)
#define G_Cod1PlayerLifetimeAfterBirth(e) ((void)0)
#define G_Cod1PlayerLifetimeRetire(e) ((void)0)
#define ActorDObjFreeOwner(r) 1
#define ActorSpatialUnlinkOwner(r) 1
#define AmmoDObjFreeOwner(r,a,b,c) 1
#define EntityLinksRetire(r,i) 1
#define ActorRetireEntity(r) ((void)0)
#define AmmoCandidateRetire(r) ((void)0)
#define NativeStaticDetachAndRetire(r) ((void)0)
#define DeleteTransactionFreeGuard(r) 1
#define G_Cod1EntityLinksBeforeFree(r) 1
#define ActorMotionStopOwner(r) ((void)0)
#define G_Cod1VehicleFreePhase(r,p) 1
#define G_Cod1ItemLifecyclePreparedFreeGuard(r) 1
#define G_Cod1LoopSoundBeforeFree(r) 1
static int G_Cod1LoopFxBeforeFree(const GscEntityRef *q){
    if(!refuse)return 1;
    CHECK(G_Cod1EntitySameAllocation(q)&&!g_entities[q->slot].r.linked);
    refuse=0;++failures;return 0;
}
#define G_Cod1LoopFxAfterFree(r) ((void)0)
#define G_Cod1NativeGrenadeBeforeFree(r) ((void)0)
#define G_Cod1NativeGrenadeRetire(r) ((void)0)
#define Cod1PathEntityDispatch(e) ((void)0)
#define Cod1PathEntityModelBorn(e,r) ((void)0)
#define G_SpawnString(...) (abort(),0)
#define G_Cod1ItemLifecycleSpawn(...) (abort(),0)
#define Cod1GrenadeHintSpawn(e) (abort(),0)
#define G_Cod1SpawnerIntake(e) (abort(),0)
#define Cod1ActorRecordBindSpawner(e) (abort(),0)
#define Cod1PathEntitySpawnerBorn(e) abort()
#define Cod1AiDomainObserve(e,a) abort()
#define Cod1ActorPrefixIntake(e) (abort(),0)
int G_Cod1TurretSpawn(gentity_t *e){abort();return 0;}
#define Cod1PathEntityTurretBorn(e) abort()
#define SP_cod1_script_origin(e) abort()
#define G_Cod1MapWeaponItem(s) (abort(),NULL)
#define G_SpawnItem(e,i) abort()
#define G_Script_ScriptParse(e) abort()
#define G_Script_ScriptEvent(...) abort()
#define EntityControlInlineModel(e) (abort(),0)
#define EntityTriggerOriginEligible(e) (abort(),0)
typedef struct {char *name;void (*spawn)(gentity_t*);} spawn_t;
static spawn_t spawns[1];
