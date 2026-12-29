#ifndef BG_COD1_ACTOR_EVICTION_H
#define BG_COD1_ACTOR_EVICTION_H

#include "bg_cod1_actor_teleport.h"

/* 4C226..4C23D calls this selection only after the normal Actor pool
 * search failed for a forced spawn. Iterate the physical pool in order.
 * An Actor with spawnflags 4 is protected in all four passes. */
enum { C1_EVICTION_CAPACITY=32, C1_EVICT_HIDDEN=1, C1_EVICT_BEHIND,
       C1_EVICT_SIDE, C1_EVICT_ANY };

typedef struct {
    float point[3];
    unsigned flags;
} c1EvictionActor;

typedef struct {
    unsigned index;
    int pass;
} c1EvictionChoice;

typedef c1TeleportResult (*c1EvictionSight)(void *context, unsigned index,
                                            const float eye[3], const float origin[3]);

/* The x86 routine rounds pitch and yaw to float radians before
 * computing the three stored components of the forward vector. */
static void C1EvictionForward(const float angles[3], float forward[3]) {
    const float radians=0.01745329238474369f;
    const double pitch=C1TeleportFloat((double)angles[0]*radians);
    const double yaw=C1TeleportFloat((double)angles[1]*radians);
    const float cp=C1TeleportFloat(cos(pitch));
    forward[0]=C1TeleportFloat((double)cp*C1TeleportFloat(cos(yaw)));
    forward[1]=C1TeleportFloat((double)cp*C1TeleportFloat(sin(yaw)));
    forward[2]=-C1TeleportFloat(sin(pitch));
}

/* Return 1 for a selection, 0 for a protected pool, -2 during BSP startup,
 * and -1 for incomplete input. Never skip a failed visibility query. The caller
 * owns the lifetime of the pool and rechecks it before issuing death. */
static int C1EvictionSelect(int loading, const c1EvictionActor *pool, const float eye[3],
    const float angles[3], c1EvictionSight sight, void *context, c1EvictionChoice *out) {
    float d2[C1_EVICTION_CAPACITY], forward[3], farthest=0;
    double dot[C1_EVICTION_CAPACITY];
    unsigned i, best=C1_EVICTION_CAPACITY;
    int pass;
    if (loading) return -2;
    if (!pool || !sight || !out || !C1TeleportFinite(eye)) return -1;
    for (i=0;i<C1_EVICTION_CAPACITY;i++) {
        c1TeleportResult visible;
        if (pool[i].flags&4u) continue;
        if (!C1TeleportFinite(pool[i].point)) return -1;
        d2[i]=C1TeleportDisplacement(eye,pool[i].point);
        if (!isfinite(d2[i])) return -1;
        if (d2[i]<=farthest) continue;
        visible=sight(context,i,eye,pool[i].point);
        if (visible==C1_TELEPORT_ACCEPTED) continue;
        if (visible!=C1_TELEPORT_REFUSED) return -1;
        best=i; farthest=d2[i];
    }
    if (best<C1_EVICTION_CAPACITY) {
        out->index=best; out->pass=C1_EVICT_HIDDEN; return 1;
    }
    if (!C1TeleportFinite(angles)) return -1;
    C1EvictionForward(angles,forward);
    for (pass=C1_EVICT_BEHIND;pass<=C1_EVICT_ANY;pass++) {
        for (i=0;i<C1_EVICTION_CAPACITY;i++) {
            if (pool[i].flags&4u) continue;
            if (pass==C1_EVICT_BEHIND) {
                const float *p=pool[i].point;
                const float x=C1TeleportFloat((double)p[0]-eye[0]);
                const float y=C1TeleportFloat((double)p[1]-eye[1]);
                const float z=C1TeleportFloat((double)p[2]-eye[2]);
                dot[i]=((double)z*forward[2]+(double)y*forward[1])+(double)x*forward[0];
                if (dot[i]>=0) continue;
            } else if (pass==C1_EVICT_SIDE) {
                const double along=C1TeleportFloat(dot[i]);
                if (along*along>=0.5*(double)d2[i]) continue;
            }
            /* Only the last pass (4CB9E) replaces an equal distance. */
            if (d2[i]<farthest || (d2[i]==farthest && pass!=C1_EVICT_ANY)) continue;
            best=i; farthest=d2[i];
        }
        if (best<C1_EVICTION_CAPACITY) {
            out->index=best; out->pass=pass; return 1;
        }
    }
    return 0;
}
#endif
