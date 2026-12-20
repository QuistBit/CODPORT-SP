/* Immutable model collision geometry. Precache and the DObj resource pool
 * retain the same registered geometry; it contains no FS or pose pointers. */
#ifndef SV_COD1_MODEL_COLLISION_H
#define SV_COD1_MODEL_COLLISION_H

#include <limits.h>
#include "../qcommon/cod1_dobj_box_trace.h"

typedef struct {
    float row[3][4]; /* plane, first edge, second edge */
} svC1CollisionPrimitive_t;

typedef struct {
    c1mBounds_t bounds;
    unsigned int firstPrimitive, primitiveCount, bone, contents, surfaceFlags;
} svC1CollisionGroup_t;

typedef struct svC1ModelCollision_s {
    unsigned int references, groupCount, primitiveCount, boneCount, contents;
    int bytes, boxesValid, surfacesValid;
    svC1CollisionPrimitive_t *primitives;
    c1dlBoneSphere_t *spheres;
    svC1CollisionGroup_t groups[];
} svC1ModelCollision_t;

static void SV_C1CollisionRelease(svC1ModelCollision_t *model) {
    if (model && !--model->references)
        Z_Free(model);
}

static int SV_C1CollisionRetain(svC1ModelCollision_t *model) {
    if (!model || model->references == UINT_MAX)
        return 0;
    ++model->references;
    return 1;
}

static svC1ModelCollision_t *SV_C1CollisionCreate(const void *modelData,
    size_t modelSize, size_t collisionStart, const c1mrResource_t *resource) {
    svC1ModelCollision_t *model;
    svC1CollisionGroup_t *group;
    c1mrReader_t reader;
    size_t bytes, primitiveBytes, sphereBytes;
    unsigned int i, j, first = 0, bones = resource->skeleton.boneCount;
    unsigned int groups = resource->model.collisionGroupCount;
    unsigned int primitives = resource->model.collisionPrimitiveCount;

    if (!modelData || collisionStart > modelSize || !bones ||
        bones >= C1MR_BONES_MAX || groups > (modelSize - collisionStart) / 40 ||
        primitives > (modelSize - collisionStart) / 48)
        return NULL;
    bytes = sizeof(*model) + bones * sizeof(*model->spheres);
    if (groups > (INT_MAX - bytes) / sizeof(*model->groups))
        return NULL;
    bytes += groups * sizeof(*model->groups);
    if (primitives > (INT_MAX - bytes) / sizeof(*model->primitives))
        return NULL;
    primitiveBytes = primitives * sizeof(*model->primitives);
    sphereBytes = bones * sizeof(*model->spheres);
    bytes += primitiveBytes;
    model = Z_Malloc((int)bytes);
    if (!model)
        return NULL;
    memset(model, 0, sizeof(*model));
    model->references = 1;
    model->bytes = (int)bytes;
    model->groupCount = groups;
    model->primitiveCount = primitives;
    model->boneCount = bones;
    model->primitives = (void *)(model->groups + groups);
    model->spheres = (void *)(model->primitives + primitives);
    memset(model->spheres, 0, sphereBytes);
    model->boxesValid = model->surfacesValid = 1;
    for (i = 0; i < bones; ++i)
        if (!C1DL_BoneSphere(&resource->skeleton.metadata[i].bounds, &model->spheres[i]))
            model->boxesValid = 0;

    reader.data = modelData; reader.size = modelSize;
    reader.at = collisionStart; reader.ok = 1;
    for (i = 0; i < groups; ++i) {
        group = &model->groups[i];
        group->firstPrimitive = first;
        group->primitiveCount = C1MR_U32(&reader);
        if (!reader.ok || group->primitiveCount > primitives - first ||
            !C1MR_Take(&reader, group->primitiveCount * sizeof(*model->primitives)))
            goto invalid;
        /* CoD1 ENGINE is little-endian and the complete v14 decoder validated
         * binary32 layout. Preserve every coefficient, including signed zero. */
        if (group->primitiveCount)
            memcpy(model->primitives + first,
                reader.data + reader.at - group->primitiveCount * sizeof(*model->primitives),
                group->primitiveCount * sizeof(*model->primitives));
        first += group->primitiveCount;
        if (!C1M_ReadBounds(reader.data, reader.size, &reader.at, &group->bounds))
            goto invalid;
        group->bone = C1MR_U32(&reader);
        group->contents = C1MR_U32(&reader) & 0xDFFF7FFBu;
        group->surfaceFlags = C1MR_U32(&reader);
        if (!reader.ok)
            goto invalid;
        model->contents |= group->contents;
        if (group->bone >= bones && group->primitiveCount && group->contents)
            model->surfacesValid = 0;
        for (j = 0; j < 3; ++j) {
            float low = group->bounds.mins[j], high = group->bounds.maxs[j];
            if (!isfinite(low) || !isfinite(high) || low > high)
                model->surfacesValid = 0;
            group->bounds.mins[j] = (float)((double)low - 0.001f);
            group->bounds.maxs[j] = (float)((double)high + 0.001f);
        }
    }
    if (first != primitives)
        goto invalid;
    for (i = 0; i < primitives; ++i) {
        for (j = 0; j < 3; ++j) {
            const float *row = model->primitives[i].row[j];
            if (!isfinite(row[0]) || !isfinite(row[1]) || !isfinite(row[2]) || !isfinite(row[3]))
                model->surfacesValid = 0;
        }
    }
    return model;

invalid:
    SV_C1CollisionRelease(model);
    return NULL;
}

#endif
