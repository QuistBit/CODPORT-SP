/* Map spawn owns the original copied coordinates (GAME 2005C7C0).
 * A hint has no live entity after class dispatch. Only the map epoch
 * can authorize a borrower of the shared list. */
#include "g_cod1_grenade_hints.h"
#include <math.h>
#include <stdlib.h>

#define COD1_GRENADE_HINT_CAPACITY 128

static struct {
    cod1GrenadeHintView_t view;
    vec3_t locations[COD1_GRENADE_HINT_CAPACITY];
    int ready;
} cod1GrenadeHints;

static void Cod1GrenadeHintsBegin(void) {
    cod1GrenadeHints.view.epoch = g_cod1MapEntities ? G_Cod1EntityMapEpoch() : 0;
    cod1GrenadeHints.view.count = 0;
    cod1GrenadeHints.view.orderRevision = 1;
    cod1GrenadeHints.ready = 0;
}

static void Cod1GrenadeHintsFinish(void) {
    cod1GrenadeHints.ready = cod1GrenadeHints.view.epoch &&
                             cod1GrenadeHints.view.epoch == G_Cod1EntityMapEpoch();
}

static qboolean Cod1GrenadeHintSpawn(gentity_t *entity) {
    GscEntityRef ref;
    uint64_t epoch = cod1GrenadeHints.view.epoch;
    unsigned count = cod1GrenadeHints.view.count;
    const float *origin = entity->r.currentOrigin;

    if (!epoch || !level.spawning || cod1GrenadeHints.ready ||
        !G_Cod1EntityCapture(entity, &ref) || ref.epoch != epoch ||
        !isfinite(origin[0]) || !isfinite(origin[1]) || !isfinite(origin[2])) {
        G_Error("CoD1 info_grenade_hint has no current BSP allocation or valid origin");
        return qfalse;
    }
    if (count >= COD1_GRENADE_HINT_CAPACITY) {
        G_Error("MAX_GRENADE_HINTS (%d) exceeded\n", COD1_GRENADE_HINT_CAPACITY);
        return qfalse;
    }
    VectorCopy(origin, cod1GrenadeHints.locations[count]);
    cod1GrenadeHints.view.count = count + 1;
    G_FreeEntity(entity);
    if (G_Cod1EntitySameAllocation(&ref)) {
        G_Error("CoD1 info_grenade_hint allocation survived class dispatch");
        return qfalse;
    }
    return epoch == G_Cod1EntityMapEpoch();
}

int G_Cod1GrenadeHintView(cod1GrenadeHintView_t *out) {
    if (!out || !cod1GrenadeHints.ready || level.spawning ||
        cod1GrenadeHints.view.epoch != G_Cod1EntityMapEpoch())
        return 0;
    *out = cod1GrenadeHints.view;
    return 1;
}

int G_Cod1GrenadeHintViewCurrent(const cod1GrenadeHintView_t *view) {
    cod1GrenadeHintView_t current;

    return view && G_Cod1GrenadeHintView(&current) && view->epoch==current.epoch &&
        view->count==current.count && view->orderRevision==current.orderRevision;
}

/* 5D100 sorts the single map-owned table. The comparator cannot call into
 * GAME, so its temporary center is used only during this synchronous sort. */
static vec3_t cod1GrenadeHintSortCenter;

static int Cod1GrenadeHintDistanceOrder(const void *left,const void *right) {
    const float *a=left,*b=right;
    double ax=(double)a[0]-cod1GrenadeHintSortCenter[0];
    double ay=(double)a[1]-cod1GrenadeHintSortCenter[1];
    double az=(double)a[2]-cod1GrenadeHintSortCenter[2];
    double bx=(double)b[0]-cod1GrenadeHintSortCenter[0];
    double by=(double)b[1]-cod1GrenadeHintSortCenter[1];
    double bz=(double)b[2]-cod1GrenadeHintSortCenter[2];
    double aDistance=(az*az+ay*ay)+ax*ax,bDistance=(bz*bz+by*by)+bx*bx;

    return (aDistance>bDistance)-(aDistance<bDistance);
}

int G_Cod1GrenadeHintOrderByDistance(const vec3_t origin,cod1GrenadeHintView_t *out) {
    cod1GrenadeHintView_t view;

    if (!origin || !out || !isfinite(origin[0]) || !isfinite(origin[1]) || !isfinite(origin[2]) ||
        !G_Cod1GrenadeHintView(&view))
        return 0;
    if (view.count>1) {
        if (view.orderRevision==UINT64_MAX)
            return 0;
        VectorCopy(origin,cod1GrenadeHintSortCenter);
        qsort(cod1GrenadeHints.locations,view.count,sizeof(vec3_t),Cod1GrenadeHintDistanceOrder);
        ++cod1GrenadeHints.view.orderRevision;
    }
    *out=cod1GrenadeHints.view;
    return 1;
}

int G_Cod1GrenadeHintRead(const cod1GrenadeHintView_t *view, unsigned index, vec3_t out) {
    if (!out || !G_Cod1GrenadeHintViewCurrent(view) || index>=view->count)
        return 0;
    VectorCopy(cod1GrenadeHints.locations[index], out);
    return 1;
}
