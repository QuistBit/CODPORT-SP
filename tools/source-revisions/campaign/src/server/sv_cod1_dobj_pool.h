#ifndef SV_COD1_DOBJ_POOL_H
#define SV_COD1_DOBJ_POOL_H

#include "sv_cod1_model_collision.h"
#include "../qcommon/cod1_actor_dobj_pose14.h"

#define CD_RESOURCE_MAX 255

typedef struct {
    int slot;
    uint64_t identity;
} cod1DObjResourceRef_t;

typedef struct {
    unsigned int references;
    uint64_t identity;
    char path[COD1_DOBJ_NAME_MAX];
    c1mrResource_t *resource;
    float (*scriptBind)[4];
    int scriptDecoded;
    svC1ModelCollision_t *collision;
    cod1ModelResourceReference_t registeredBase;
} cod1DObjResourceEntry_t;

typedef struct {
    cod1SpatialActorKey_t key;
    sharedEntity_t *entity;
    uint64_t serial;
    unsigned references; /* Published server slot and retained snapshot associations. */
    c1dtTopology_t topology;
    cod1DObjResourceRef_t resources[COD1_DOBJ_MODELS_MAX];
    unsigned vehicleComposition; /* Assigned only by a validated physical refresh. */
    uint32_t authoredCount;
    cod1DObjModel_t authored[COD1_DOBJ_MODELS_MAX];
} cod1DObjInstance_t;

static cod1DObjResourceEntry_t cod1DObjResources[CD_RESOURCE_MAX];
static cod1DObjInstance_t *cod1DObjInstances[MAX_GENTITIES];

static int CD_Associated(const cod1DObjInstance_t *object) {
    int slot;
    if (!object || !CS_TableReady()) return 0;
    slot = (int)object->key.slot;
    return slot >= 0 && slot < sv.num_entities && slot < ENTITYNUM_WORLD &&
        SV_GentityNum(slot) == object->entity && object->entity->s.number == slot;
}

static void CD_ReleaseResource(cod1DObjResourceRef_t *ref) {
    cod1DObjResourceEntry_t *entry;
    if (!ref->identity || ref->slot < 0 || ref->slot >= CD_RESOURCE_MAX) return;
    entry = &cod1DObjResources[ref->slot];
    if (entry->identity == ref->identity && entry->references) {
        --entry->references;
        if (!entry->references) {
            if (entry->scriptBind) Z_Free(entry->scriptBind);
            if (entry->resource) Z_Free(entry->resource);
            SV_C1CollisionRelease(entry->collision);
            memset(entry, 0, sizeof(*entry));
        }
    }
    ref->identity = 0;
    ref->slot = -1;
}

static cod1DObjInstance_t *CD_NewInstance(void) {
    cod1DObjInstance_t *object = (cod1DObjInstance_t *)Z_Malloc((int)sizeof(*object));
    if (object) {
        memset(object, 0, sizeof(*object));
        object->references = 1;
    }
    return object;
}

static void CD_DisposeInstance(cod1DObjInstance_t *object) {
    unsigned int i;
    if (!object || --object->references) return;
    for (i = 0; i < COD1_DOBJ_MODELS_MAX; ++i) CD_ReleaseResource(&object->resources[i]);
    Z_Free(object);
}

static int CD_ExportOverlap(const void *a, size_t an, const void *b, size_t bn) {
    uintptr_t ap = (uintptr_t)a, bp = (uintptr_t)b;
    if (!a || !b || !an || !bn) return 0;
    return ap <= bp ? bp - ap < an : ap - bp < bn;
}

#endif
