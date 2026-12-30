/* Internal GAME constructor. The CW registry id is not a network weapon id. */
#ifndef G_COD1_NATIVE_GRENADE_H
#define G_COD1_NATIVE_GRENADE_H

typedef struct {
    GscEntityRef owner;
    vec3_t origin, velocity;
    int fuseMsec, definition;
    unsigned revision, resourceHash;
} cod1NativeGrenadeRequest_t;

/* A successful call publishes one current ET_MISSILE and returns its identity.
 * The caller's authorization is rechecked across GAME/ENGINE calls. */
int G_Cod1NativeGrenadeCreate(const cod1NativeGrenadeRequest_t *request, GscEntityRef *out,
    int (*current)(void *), void *context);

enum { COD1_NATIVE_GRENADE_RAY_UNAVAILABLE = -1,
       COD1_NATIVE_GRENADE_RAY_STILL, COD1_NATIVE_GRENADE_RAY_READY };
int G_Cod1NativeGrenadeFlightRay(const GscEntityRef *ref,cod1LocationTraceResult_t *out);
int G_Cod1NativeGrenadeRetrace(const GscEntityRef *ref,const vec3_t end,int suppressedEntity,
    cod1LocationTraceResult_t *out);
int G_Cod1NativeGrenadeForecastRay(const GscEntityRef *ref,const vec3_t start,
    const vec3_t end,cod1LocationTraceResult_t *out);

typedef struct {
    GscEntityRef missile;
    vec3_t origin;
    int material, normal, direction;
} cod1NativeGrenadeWater_t;

typedef struct {
    cod1LocationTraceResult_t contact;
    vec3_t start, direction, published;
    GscEntityRef target;
} cod1NativeGrenadeMove_t;

int G_Cod1NativeGrenadeSegment(const GscEntityRef *shot,const vec3_t start,const vec3_t end);
int G_Cod1NativeGrenadeImpactBrush(const GscEntityRef *shot,const GscEntityRef *launcher,
    const vec3_t published,const vec3_t contact);

/* A READY move has already linked this allocation. Its contact and original
 * segment feed the subsequent segment/impact phases; STILL has no contact. */
int G_Cod1NativeGrenadeMove(const GscEntityRef *ref,
    int (*publishWater)(void *,const cod1NativeGrenadeWater_t *),void *context,
    cod1NativeGrenadeMove_t *out);
int G_Cod1NativeGrenadePublishWater(void *context,const cod1NativeGrenadeWater_t *contact);

typedef struct {
    qboolean audible, observersPending;
} cod1NativeGrenadeBounce_t;

/* A continuing collision can change the forecast before Actor observers
 * recheck the published result. The terminal impact owner delivers that step. */
int G_Cod1NativeGrenadeBounce(const GscEntityRef *ref,const cod1LocationTraceResult_t *contact,
    const GscEntityRef *target,cod1NativeGrenadeBounce_t *out);

typedef struct {
    vec3_t origin;
    int returnTime, sampleTime;
} cod1NativeGrenadeForecast_t;

/* The cached predictor takes the same allocation that the factory published.
 * A zero XYZ remains the original empty-cache sentinel. */
int G_Cod1NativeGrenadeCachedForecast(const GscEntityRef *ref,cod1NativeGrenadeForecast_t *out);
typedef struct {
    GscEntityRef launcher;
    cod1NativeGrenadeForecast_t forecast;
} cod1NativeGrenadeRetaskSource_t;
int G_Cod1NativeGrenadeReadRetaskSource(const GscEntityRef *ref,cod1NativeGrenadeRetaskSource_t *out);
int G_Cod1NativeGrenadeStorageProtected(const void *pointer,size_t bytes);
/* The native missile dispatch calls this before its physical step. */
int G_Cod1NativeGrenadeNotifyObservers(const GscEntityRef *ref);
int G_Cod1NativeGrenadeObservationSource(const GscEntityRef *ref,GscEntityRef *launcher);
int G_Cod1NativeGrenadeMarkObserved(const GscEntityRef *ref);
void G_Cod1NativeGrenadeBeforeFree(const GscEntityRef *ref);
void G_Cod1NativeGrenadeRetire(const GscEntityRef *ref);
/* Pickup retargets the existing missile's attribution. Its fuse, forecast
 * and independent trace exclusion slot remain owned by the same allocation. */
int G_Cod1NativeGrenadePickup(const GscEntityRef *missile,const GscEntityRef *actor,
    int (*current)(void *),void *context);
int G_Cod1NativeGrenadeRelease(const GscEntityRef *missile,const GscEntityRef *actor,
    const vec3_t launch,const vec3_t velocity,int (*current)(void *),void *context);
/* Called by the checked native dispatcher after contact damage/bounce routing. */
int G_Cod1NativeGrenadeImpactFinish(const GscEntityRef *ref,const cod1LocationTraceResult_t *contact,
    const GscEntityRef *target,const vec3_t start,qboolean markedHit);
/* Fuse returns 1 for an exact not-yet-due or fully dispatched grenade. */
int G_Cod1NativeGrenadeFuse(const GscEntityRef *ref);
/* The native registry discriminates from legacy missiles by allocation. The
 * opaque turn is created only by the real GAME entity dispatcher. */
typedef struct cod1NativeGrenadeTurn cod1NativeGrenadeTurn_t;
int G_Cod1NativeGrenadeFrameRef(const gentity_t *entity,GscEntityRef *out);
const cod1NativeGrenadeTurn_t *G_Cod1NativeGrenadeEnter(const GscEntityRef *ref);
/* The same physical turn owns the event body after ET_MISSILE -> ET_GENERAL. */
const GscEntityRef *G_Cod1MissileTurnCurrent(const cod1NativeGrenadeTurn_t *turn,int type);
const GscEntityRef *G_Cod1NativeGrenadeTurnCurrent(const cod1NativeGrenadeTurn_t *turn);
int G_Cod1NativeGrenadeFlightStep(const cod1NativeGrenadeTurn_t *turn);

/* Borrowed only between the committed body bounce and its surface/fuse work. */
typedef struct cod1NativeGrenadeBounceTurn cod1NativeGrenadeBounceTurn_t;
typedef struct {
    GscEntityRef holder;
    int deadline;
} cod1NativeGrenadeSecondary_t;

const GscEntityRef *G_Cod1NativeGrenadeBounceCurrent(const cod1NativeGrenadeBounceTurn_t *bounce);
int G_Cod1NativeGrenadeBounceSecondary(const cod1NativeGrenadeBounceTurn_t *bounce,
    cod1NativeGrenadeSecondary_t *out);
int G_Cod1NativeGrenadeBounceClaim(const cod1NativeGrenadeBounceTurn_t *bounce,
    const GscEntityRef *actor,const cod1NativeGrenadeSecondary_t *expected);
void G_Cod1NativeGrenadeForgetSecondary(const GscEntityRef *missile,const GscEntityRef *actor);

#endif
