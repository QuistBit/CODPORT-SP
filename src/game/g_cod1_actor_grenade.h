/* Native grenade preparation interface. A cleared feasibility bit is distinct
 * from a failure of the current Actor/weapon/trace transport. */
#ifndef G_COD1_ACTOR_GRENADE_H
#define G_COD1_ACTOR_GRENADE_H
#include "g_cod1_entity_host.h"

typedef enum {
    COD1_ARC_BAD_MODE = -1, COD1_ARC_MIN_ENERGY, COD1_ARC_MIN_TIME, COD1_ARC_MAX_TIME
} cod1ActorArcMode_t;

typedef enum {
    COD1_ACTOR_GRENADE_BAD_MODE = -3,
    COD1_ACTOR_GRENADE_UNPREPARED = -2,
    COD1_ACTOR_GRENADE_UNAVAILABLE = -1,
    COD1_ACTOR_GRENADE_UNDEFINED,
    COD1_ACTOR_GRENADE_READY
} cod1ActorGrenadeResult_t;

typedef struct {
    vec3_t launch, velocity;
    int hasLaunch, hasVelocity;
} cod1ActorGrenadeSolution_t;

cod1ActorGrenadeResult_t G_Cod1ActorGrenadeCheck(const GscEntityRef *actor, const vec3_t offset,
    cod1ActorArcMode_t mode, vec3_t result);
cod1ActorGrenadeResult_t G_Cod1ActorGrenadeRecompute(const GscEntityRef *actor, const vec3_t base,
    const vec3_t offset, cod1ActorArcMode_t mode, qboolean allowHeld, cod1ActorGrenadeSolution_t *out);
cod1ActorGrenadeResult_t G_Cod1ActorGrenadeThrowNew(const GscEntityRef *actor, GscEntityRef *out);
cod1ActorGrenadeResult_t G_Cod1ActorGrenadePickup(const GscEntityRef *actor,
    int (*current)(void *),void *context);
cod1ActorGrenadeResult_t G_Cod1ActorGrenadeThrow(const GscEntityRef *actor,GscEntityRef *out,
    int (*current)(void *),void *context);
struct GscActorMethodRequest;
struct GscActorMethodReply;
const char *G_Cod1ActorGrenadeInvoke(const struct GscActorMethodRequest *,
                                     struct GscActorMethodReply *,
                                     int (*current)(void *), void *context);
int G_Cod1ActorGrenadeEditHeldModel(const GscEntityRef *actor,const char *worldModel,qboolean pickup,
    vec3_t tagOrigin,int (*current)(void *),void *context);
typedef struct {
    vec3_t pickup,launch,velocity;
} cod1ActorGrenadeRetaskPlan_t;
/* Calculates the current held-grenade route target and throw proposal.
 * The Actor route owner must admit the pickup target before publishing it. */
cod1ActorGrenadeResult_t G_Cod1ActorGrenadePlanRetask(const GscEntityRef *actor,const GscEntityRef *missile,
    cod1ActorGrenadeRetaskPlan_t *out);
int G_Cod1ActorGrenadeBroadcast(const GscEntityRef *missile,int frameTime);
void G_Cod1ActorGrenadeForgetObservers(const GscEntityRef *missile);
int G_Cod1ActorGrenadeClearObserved(const GscEntityRef *missile);
struct cod1NativeGrenadeBounceTurn;
int G_Cod1ActorGrenadeBounce(const struct cod1NativeGrenadeBounceTurn *turn);

#endif
