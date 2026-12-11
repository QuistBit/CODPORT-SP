/* Fixture for the production SERVER volume sight entry. The CM boundary is
 * controlled here so the traversal ownership can be observed independently. */
#include <stdio.h>
#include <float.h>
#include "server.h"
#include "server_sight_sections.inc"
#include <sv_cod1_path_world_sight.inc>

#define TEST_MASK UINT32_C(0x0280e091)
server_t sv;
vec3_t vec3_origin;
static sharedEntity_t entities[16];
static int touched[16], touchedCount, worldCalls, inlineCalls, worldResult;

sharedEntity_t *SV_GentityNum(int slot) {
    return entities + slot;
}
sharedEntity_t *SV_GEntityForSvEntity(svEntity_t *entry) {
    int slot = (int)(entry - sv.svEntities);
    if (touchedCount < 16)
        touched[touchedCount++] = slot;
    return entities + slot;
}
qboolean CM_HasV59(void) { return qtrue; }
int CM_NumInlineModels(void) { return 2; }
qboolean CM_Cod1PathNativeSight(const vec3_t a, const vec3_t b, const vec3_t lo,
 const vec3_t hi, const vec3_t origin, int model, unsigned mask, int *out) {
    return qfalse;
}
qboolean CM_Cod1BoxSight(const vec3_t a, const vec3_t b, const vec3_t lo, const vec3_t hi,
 const vec3_t origin, const vec3_t angles, int model, unsigned mask, int *out) {
    if (mask != TEST_MASK)
        return qfalse;
    if (!model) {
        ++worldCalls;
        if (angles || !VectorCompare(origin, vec3_origin))
            return qfalse;
        *out = worldResult;
        return qtrue;
    }
    ++inlineCalls;
    if (!angles || angles[1] != 90 || lo[0] != -1 || hi[0] != 1 ||
        a[0] != 8 || b[0] != -8 || origin[2] != 0)
        return qfalse;
    *out = 37;
    return qtrue;
}

static void position(int slot, float x, float y, int node) {
    sharedEntity_t *entity = entities + slot;
    svEntity_t *record = sv.svEntities + slot;

    entity->r.currentOrigin[0] = x;
    entity->r.currentOrigin[1] = y;
    entity->r.linked = qtrue;
    entity->r.contents = TEST_MASK;
    entity->r.ownerNum = ENTITYNUM_NONE;
    VectorSet(entity->r.mins, -1, -1, -1);
    VectorSet(entity->r.maxs, 1, 1, 1);
    record->nextEntityInWorldSector = sv_worldSectors[node].entities;
    sv_worldSectors[node].entities = record;
}

static cod1SpatialTraceQuery_t init(void) {
    cod1SpatialTraceQuery_t q = {0};
    int i;

    memset(&sv,0,sizeof(sv));
    memset(entities,0,sizeof(entities));
    memset(sv_worldSectors,0,sizeof(sv_worldSectors));
    sv.gentities = entities;
    sv.gentitySize = sizeof(*entities);
    sv.num_entities = sizeof(entities) / sizeof(*entities);
    sv_numworldSectors = 3;
    sv_worldSectors[0].children[0] = sv_worldSectors + 1;
    sv_worldSectors[0].children[1] = sv_worldSectors + 2;
    sv_worldSectors[1].axis = sv_worldSectors[2].axis = -1;
    for (i = 0; i < sv.num_entities; ++i) {
        entities[i].s.number = i;
        entities[i].r.ownerNum = ENTITYNUM_NONE;
    }
    q.version = COD1_SPATIAL_VERSION;
    q.bytes = sizeof(q);
    q.start[0] = 8;
    q.end[0] = -8;
    q.passEntity[0] = q.passEntity[1] = ENTITYNUM_NONE;
    q.contentsMask = TEST_MASK;
    VectorSet(q.mins, -1,-1,-1);
    VectorSet(q.maxs, 1,1,1);
    worldCalls = inlineCalls = touchedCount = worldResult = 0;
    return q;
}

static int record(const char *label, cod1SpatialTraceQuery_t *q, int expectedStatus,
 int expectedResult, int expectedInline) {
    int i, result = 123456;
    int status = SV_Cod1BoxSight(q,&result);
    if (status != expectedStatus || result != expectedResult || inlineCalls != expectedInline ||
        worldCalls != (expectedStatus == COD1_SPATIAL_INVALID ? 0 : 1)) {
        fprintf(stderr,"%s: status=%d result=%d world=%d inline=%d\n",
                label,status,result,worldCalls,inlineCalls);
        return 0;
    }
    printf("%s %d",label,result);
    for (i = 0; i < touchedCount; ++i)
        printf(" %d",touched[i]);
    putchar('\n');
    return 1;
}

int main(void) {
    cod1SpatialTraceQuery_t q;

    q = init(); position(8,6,0,1); worldResult = 29;
    if (!record("world_first",&q,COD1_SPATIAL_OK,29,0)) return 1;

    q = init(); position(8,6,0,1); position(9,-6,0,2); position(10,0,0,0);
    if (!record("positive_then_negative",&q,COD1_SPATIAL_OK,-1,0)) return 1;

    q = init(); position(8,6,0,1); position(9,-6,0,2); position(10,0,0,0);
    q.start[0] = -8; q.end[0] = 8;
    if (!record("negative_then_positive",&q,COD1_SPATIAL_OK,-1,0)) return 1;

    q = init(); position(8,6,8,1); position(9,-6,0,2); position(10,0,0,0);
    if (!record("near_child_clear",&q,COD1_SPATIAL_OK,-1,0)) return 1;

    q = init(); position(8,6,8,1); position(9,-6,8,2); position(10,0,0,0);
    if (!record("both_children_clear",&q,COD1_SPATIAL_OK,-1,0)) return 1;

    q = init(); position(8,6,8,1); position(9,-6,0,2); position(10,0,0,0);
    q.end[0] = 5;
    if (!record("one_side_prunes_far",&q,COD1_SPATIAL_OK,0,0)) return 1;

    q = init(); position(8,6,0,1); position(9,-6,0,2); position(10,0,0,0);
    entities[9].r.ownerNum = 3; q.passEntity[0] = 8; q.passEntity[1] = 3;
    if (!record("two_passes",&q,COD1_SPATIAL_OK,-1,0)) return 1;

    q = init(); position(8,0,0,0); position(9,0,0,0);
    entities[9].r.bmodel = qtrue; entities[9].s.modelindex = 1; entities[9].r.currentAngles[1] = 90;
    if (!record("inline_angles_and_first_blocker",&q,COD1_SPATIAL_OK,-1,1)) return 1;

    q = init(); position(8,0,0,0);
    entities[8].r.bmodel = qtrue; entities[8].s.modelindex = 1;
    if (!record("cm_refusal_preserves_output",&q,COD1_SPATIAL_UNAVAILABLE,123456,1)) return 1;


    q = init(); position(8,0,0,0);
    {
        sharedEntity_t *ent = entities + 8;
        cod1SpatialActorState_t *actor = cod1SpatialActors + 8;
        cod1SpatialEpoch = 5;
        actor->active = 1;
        actor->key.epoch = cod1SpatialEpoch;
        actor->key.slot = 8;
        actor->key.generation = 1;
        actor->key.lease = 1;
        actor->contents = COD1_SPATIAL_ACTOR_CONTENTS;
        actor->entity = ent;
        actor->flags = COD1_SPATIAL_NATIVE_CAPSULE_FLAG;
        ent->r.contents = 0;
        ent->r.svFlags = SVF_NOCLIENT;
        VectorCopy(ent->r.mins,actor->mins);
        VectorCopy(ent->r.maxs,actor->maxs);
        if (!record("registered_native_capsule",&q,COD1_SPATIAL_OK,-1,0)) return 1;
        memset(actor,0,sizeof(*actor));
        cod1SpatialEpoch = 0;
    }

    q = init(); q.maxs[2] = q.mins[2];
    if (!record("invalid_bound_preserves_output",&q,COD1_SPATIAL_INVALID,123456,0)) return 1;

    return 0;
}
