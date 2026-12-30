#ifndef COD1_CAMPAIGN_FEATURES47_H
#define COD1_CAMPAIGN_FEATURES47_H
/* Known original entry requirements, not an activation certificate. The
 * native descriptors will be selected only by a later map-owned admission.
 * Legacy callers still perform exactly one live cvar read per invocation. */
#include <stddef.h>
#define C1CP47_FEATURES(X) \
 X(ENABLE,g_cod1GscTest,1,1,1) \
 X(MODE,g_cod1GscEntityTest,43,43,43) \
 X(SOUND,g_cod1GscScriptSound,1,1,1) \
 X(OPENING,g_cod1GscTrainingOpening,1,0,0) \
 X(FINALE,g_cod1GscTrainingFinale,1,0,0) \
 X(VOICE,g_cod1GscStreamedVoice,1,1,1) \
 X(SOUND_NOTIFY,g_cod1GscSoundNotify,1,1,1) \
 X(GRENADES,g_cod1GscTrainingGrenades,1,0,0) \
 X(AI_ARRAYS,g_cod1GscAiArrays,1,0,1) \
 X(ACTOR_PREFIX,g_cod1GscActorPrefix,1,0,1) \
 X(DELETE,g_cod1GscDeleteTransactions,1,0,1) \
 X(CARBINE,g_cod1GscTrainingCarbine,1,0,0) \
 X(TURRET,g_cod1GscR232Turret,1,0,0) \
 X(NATIVE_THREADS,g_cod1GscNativeThreads,1,0,0) \
 X(PLACED_INIT,g_cod1GscPlacedInit,1,0,1) \
 X(PLACED_STATE,g_cod1GscPlacedCurrentState,1,0,1) \
 X(CAPTIONS,g_cod1GscLoadedCaptions,1,1,1) \
 X(MOODY,g_cod1GscMoodyCharacter,1,0,0) \
 X(RIGS,g_cod1GscTrainingRigs,1,0,0) \
 X(CLIENT_STARTUP,g_cod1GscClientStartup,1,1,1) \
 X(GRAPH_STARTUP,g_cod1GscGraphStartup,1,0,1) \
 X(BSP_CONSTRUCT,g_cod1GscBspConstruct,1,0,1) \
 X(PLACED_COHORT,g_cod1GscPlacedCohort,1,0,1)
typedef enum {
#define C1CP47_ENUM(id,name,training,intro,pathfinder) C1CP47_F_##id,
 C1CP47_FEATURES(C1CP47_ENUM)
#undef C1CP47_ENUM
 C1CP47_F_COUNT
} c1cp47Feature;
/* Map identity and startup requirements are separate. The three
 * feature columns describe the course, briefing-only BSPs and worlds
 * with Actor/path construction. They never prescribe a next map. */
#define C1CP47_CAMPAIGN_ENTRIES(X) \
 X(TRAINING,training,COURSE) \
 X(US_INTRO,us_intro,BRIEFING) \
 X(PATHFINDER,pathfinder,WORLD) \
 X(AIRFIELD,airfield,WORLD) \
 X(ALLIED_START,allied_start,BRIEFING) \
 X(BERLIN,berlin,WORLD) \
 X(BRECOURT,brecourt,WORLD) \
 X(BURNVILLE,burnville,WORLD) \
 X(CARRIDE,carride,WORLD) \
 X(CHATEAU,chateau,WORLD) \
 X(CREDITS,credits,WORLD) \
 X(DAM,dam,WORLD) \
 X(DAWNVILLE,dawnville,WORLD) \
 X(FACTORY,factory,WORLD) \
 X(HURTGEN,hurtgen,WORLD) \
 X(PAVLOV,pavlov,WORLD) \
 X(PEGASUSDAY,pegasusday,WORLD) \
 X(PEGASUSNIGHT,pegasusnight,WORLD) \
 X(POWCAMP,powcamp,WORLD) \
 X(RAILYARD,railyard,WORLD) \
 X(REDSQUARE,redsquare,WORLD) \
 X(ROCKET,rocket,WORLD) \
 X(RU_STALINGRAD,ru_stalingrad,BRIEFING) \
 X(SEWER,sewer,WORLD) \
 X(SHIP,ship,WORLD) \
 X(STALINGRAD,stalingrad,WORLD) \
 X(TANKDRIVECOUNTRY,tankdrivecountry,WORLD) \
 X(TANKDRIVETOWN,tankdrivetown,WORLD) \
 X(TRAINSTATION,trainstation,WORLD) \
 X(TRUCKRIDE,truckride,WORLD) \
 X(UK_6AB,uk_6ab,BRIEFING) \
 X(UK_SAS,uk_sas,BRIEFING) \
 X(US_MID,us_mid,BRIEFING)
typedef enum {
 C1CP47_PROFILE_NONE,
#define C1CP47_PROFILE(id,name,startup) C1CP47_PROFILE_##id,
 C1CP47_CAMPAIGN_ENTRIES(C1CP47_PROFILE)
#undef C1CP47_PROFILE
 C1CP47_PROFILE_ACTOR_BENCHMARK,
 C1CP47_PROFILE_COUNT
} c1cp47Profile;
enum { C1CP47_COURSE, C1CP47_BRIEFING, C1CP47_WORLD, C1CP47_STARTUPS };
static const unsigned char c1cp47Startups[C1CP47_PROFILE_COUNT]={
 C1CP47_STARTUPS,
#define C1CP47_STARTUP(id,name,startup) C1CP47_##startup,
 C1CP47_CAMPAIGN_ENTRIES(C1CP47_STARTUP)
#undef C1CP47_STARTUP
 C1CP47_WORLD,
};
typedef struct {const char *name;int values[C1CP47_STARTUPS];} c1cp47FeatureSpec;
static const c1cp47FeatureSpec c1cp47Features[C1CP47_F_COUNT]={
#define C1CP47_ROW(id,name,training,intro,pathfinder) {#name,{training,intro,pathfinder}},
 C1CP47_FEATURES(C1CP47_ROW)
#undef C1CP47_ROW
};
#undef C1CP47_FEATURES
static inline const char *C1CP47_FeatureName(c1cp47Feature feature){
 return (unsigned)feature<C1CP47_F_COUNT?c1cp47Features[feature].name:NULL;
}
static inline int C1CP47_ReadLegacy(c1cp47Feature feature,int(*read)(const char*)){
 const char *name=C1CP47_FeatureName(feature);
 return name&&read?read(name):0;
}
/* Values describe existing GAME providers for each admitted map-root
 * descriptor. Constructors and ClientBegin still prove the live grants. */
static inline int C1CP47_ExpectedFeature(c1cp47Profile profile,c1cp47Feature feature,int *out){
 if(!out||(unsigned)feature>=C1CP47_F_COUNT||profile<=C1CP47_PROFILE_NONE||
    profile>=C1CP47_PROFILE_COUNT)return 0;
 *out=c1cp47Features[feature].values[c1cp47Startups[profile]];
 return 1;
}
#endif
