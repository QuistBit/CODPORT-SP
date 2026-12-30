/* 44E600 tests the entire original segment for every target. Sector
 * clipping only selects candidates. World and entity codes are distinct. */
#include "../qcommon/cm_cod1_point_sight.h"
typedef struct {
    const cod1SpatialTraceQuery_t *query;
    int result, visited;
} C1PointSightWalk;

static int CS_PointCoordinates(const float *v) {
    int i;
    for (i = 0; i < 3; ++i) {
        uint32_t bits;
        memcpy(&bits, v + i, 4);
        bits &= 0x7fffffffu;
        if (bits > 0x49742400u || (bits && bits < 0x00800000u)) return 0;
    }
    return 1;
}

/* Model 511 clips a local point against the supplied bounds. Model 510
 * exchanges shapes (41E4D0) and clips against a zero-sized local box.
 * X and Y keep the live center, Z uses the stored center. */
static int CS_PointBody(const cod1SpatialTraceQuery_t *q, const sharedEntity_t *ent, int capsule) {
    C1PathSight t = {0};
    float enter, leave, halfX = 0;
    int i;
    for (i = 0; i < 3; ++i) {
        t.start[i] = C1PS_Store((double)q->start[i] - ent->r.currentOrigin[i]);
        t.end[i] = C1PS_Store((double)q->end[i] - ent->r.currentOrigin[i]);
        if (capsule) {
            double mid = ((double)ent->r.mins[i] + ent->r.maxs[i]) * 0.5;
            if (i == 2) mid = C1PS_Store(mid);
            t.start[i] = C1PS_Store((double)t.start[i] - mid);
            t.end[i] = C1PS_Store((double)t.end[i] - mid);
            if (!i) halfX = C1PS_Store((double)ent->r.maxs[0] - mid);
            if (i == 2) {
                double halfZ = (double)ent->r.maxs[2] - mid;
                t.extents[0] = t.extents[1] = halfX < halfZ ? halfX : C1PS_Store(halfZ);
                t.extents[2] = C1PS_Store(halfZ);
            }
        }
    }
    return C1PS_AxesEntry(&t, capsule ? vec3_origin : ent->r.mins,
                         capsule ? vec3_origin : ent->r.maxs, &enter, &leave, 1);
}

static int CS_PointTarget(C1PointSightWalk *walk, svEntity_t *entry) {
    const cod1SpatialTraceQuery_t *q = walk->query;
    sharedEntity_t *ent;
    uint32_t contents;
    uintptr_t offset = (uintptr_t)entry - (uintptr_t)sv.svEntities;
    int slot, status, result;
    if (offset >= sizeof(sv.svEntities) || offset % sizeof(*entry)) return COD1_SPATIAL_INVALID;
    slot = (int)(offset / sizeof(*entry));
    if (slot >= sv.num_entities || slot >= ENTITYNUM_WORLD || ++walk->visited > sv.num_entities)
        return COD1_SPATIAL_INVALID;
    ent = SV_GEntityForSvEntity(entry);
    /* A sight ray never consumes the pose of an excluded hull. An
     * Actor may already be turning while its spatial pose still belongs
     * to the last publication. Verify even excluded hulls by lease. */
    status = CS_AreaContents(slot, ent, q->contentsMask, &contents);
    if (status != COD1_SPATIAL_OK || !(contents & q->contentsMask)) return status;
    if (CS_Ignored(slot, ent, q->passEntity)) return COD1_SPATIAL_OK;
    if (!ent->r.linked || !CS_PointCoordinates(ent->r.currentOrigin)) return COD1_SPATIAL_STALE;
    if (ent->r.bmodel) {
        int model = ent->s.modelindex;
        if (model <= 0 || model >= CM_NumInlineModels() || !CS_PointCoordinates(ent->r.currentAngles))
            return COD1_SPATIAL_INVALID;
        if (!CM_Cod1PointSight(q->start, q->end, ent->r.currentOrigin, ent->r.currentAngles,
                               model, q->contentsMask, 0, &result)) return COD1_SPATIAL_UNAVAILABLE;
    } else {
        const cod1SpatialActorState_t *actor = &cod1SpatialActors[slot];
        int capsule = actor->active ? (actor->flags & COD1_SPATIAL_NATIVE_CAPSULE_FLAG) != 0
                                    : (ent->r.svFlags & SVF_CAPSULE) != 0;
        if (!CS_Bounds(ent->r.mins, ent->r.maxs) ||
            !CS_PointCoordinates(ent->r.mins) || !CS_PointCoordinates(ent->r.maxs))
            return COD1_SPATIAL_INVALID;
        result = CS_PointBody(q, ent, capsule);
    }
    if (result) walk->result = -1;
    return COD1_SPATIAL_OK;
}

/* 420540. A point on the split follows the side containing the segment.
 * Both endpoints on the split select the positive child. */
static int CS_PointSector(C1PointSightWalk *walk, const worldSector_t *node,
                          const float *start, const float *end, unsigned depth) {
    uintptr_t offset = (uintptr_t)node - (uintptr_t)sv_worldSectors;
    svEntity_t *entry;
    int axis, status;
    if (depth > AREA_DEPTH || offset % sizeof(*node) ||
        offset / sizeof(*node) >= (unsigned)sv_numworldSectors) return COD1_SPATIAL_INVALID;
    axis = node->axis;
    if (axis != -1) {
        double first;
        float last;
        if ((unsigned)axis >= 3 || !(node->dist >= -FLT_MAX && node->dist <= FLT_MAX))
            return COD1_SPATIAL_INVALID;
        first = (double)start[axis] - node->dist;
        last = C1PS_Store((double)end[axis] - node->dist);
        if (first >= 0 && last >= 0)
            status = CS_PointSector(walk, node->children[0], start, end, depth + 1);
        else if (first <= 0 && last <= 0)
            status = CS_PointSector(walk, node->children[1], start, end, depth + 1);
        else {
            int side = first < 0;
            float mid[3];
            CS_BoxSightPoint(start, end, first / (first - last), mid);
            status = CS_PointSector(walk, node->children[side], start, mid, depth + 1);
            if (status != COD1_SPATIAL_OK || walk->result) return status;
            status = CS_PointSector(walk, node->children[side ^ 1], mid, end, depth + 1);
        }
        if (status != COD1_SPATIAL_OK || walk->result) return status;
    }
    for (entry = node->entities; entry; entry = entry->nextEntityInWorldSector) {
        status = CS_PointTarget(walk, entry);
        if (status != COD1_SPATIAL_OK || walk->result) return status;
    }
    return COD1_SPATIAL_OK;
}

static int CS_PointSightNative(const cod1SpatialTraceQuery_t *query, int previous, int *out) {
    cod1SpatialTraceQuery_t q;
    C1PointSightWalk walk = {0};
    int i, status;
    uintptr_t a = (uintptr_t)query, b = (uintptr_t)out;
    if (!query || !out || (a <= b ? b - a < sizeof(*query) : a - b < sizeof(*out)))
        return COD1_SPATIAL_INVALID;
    q = *query;
    if (q.version != COD1_SPATIAL_VERSION || q.bytes != sizeof(q) ||
        !CS_PointCoordinates(q.start) || !CS_PointCoordinates(q.end))
        return COD1_SPATIAL_INVALID;
    for (i = 0; i < 3; ++i)
        if (q.mins[i] != 0 || q.maxs[i] != 0) return COD1_SPATIAL_INVALID;
    if (!CS_TableReady() || !CM_HasV59() || sv_numworldSectors < 1 || sv_numworldSectors > AREA_NODES)
        return COD1_SPATIAL_UNAVAILABLE;
    if (!CS_Passes(q.passEntity)) return COD1_SPATIAL_INVALID;
    if (!CM_Cod1PointSight(q.start, q.end, vec3_origin, NULL, 0, q.contentsMask, previous, &walk.result))
        return COD1_SPATIAL_UNAVAILABLE;
    if (!walk.result) {
        walk.query = &q;
        status = CS_PointSector(&walk, sv_worldSectors, q.start, q.end, 0);
        if (status != COD1_SPATIAL_OK) return status;
    }
    *out = walk.result;
    return COD1_SPATIAL_OK;
}
