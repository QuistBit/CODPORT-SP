/* Locational point ray against the ready pose of an ordered DObj. The resource
 * owner prepares one sphere per authored box; the frame owner supplies pose.
 * Server entity filtering and world trace publication remain outside this code. */
#ifndef COD1_DOBJ_BOX_TRACE_H
#define COD1_DOBJ_BOX_TRACE_H

#include "cod1_dobj_topology.h"

typedef struct {
    float center[3];
    float radiusSquared;
} c1dlBoneSphere_t;

typedef struct {
    float axis[3][3];
    float origin[3];
} c1dlBonePose_t;

typedef struct {
    float fraction, normal[3];
    int boneIndex;
    unsigned char classification, startsolid, allsolid;
} c1dlBoxTrace_t;

/* The original model-parts loader rounds each sum before halving it.
 * The derived sphere belongs to the immutable model, not to an animation. */
static int C1DL_BoneSphere(const c1mBounds_t *bounds, c1dlBoneSphere_t *out) {
    c1dlBoneSphere_t sphere;
    double rawCenter[3], dx, dy, dz;
    float midpoint[3];
    int i;

    if (!bounds || !out)
        return 0;
    for (i = 0; i < 3; ++i) {
        if (!isfinite(bounds->mins[i]) || !isfinite(bounds->maxs[i]) ||
            bounds->mins[i] > bounds->maxs[i])
            return 0;
        midpoint[i] = (float)((double)bounds->mins[i] + bounds->maxs[i]);
        rawCenter[i] = (double)midpoint[i] * 0.5;
        sphere.center[i] = (float)rawCenter[i];
    }
    dx = (float)((double)bounds->maxs[0] - rawCenter[0]);
    dy = (double)bounds->maxs[1] - rawCenter[1];
    dz = (double)bounds->maxs[2] - sphere.center[2];
    sphere.radiusSquared = (float)((dz * dz + dy * dy) + dx * dx);
    if (!isfinite(sphere.radiusSquared))
        return 0;
    *out = sphere;
    return 1;
}

static double C1DL_LengthSquared(double x, double y, double z) {
    return (z * z + y * y) + x * x;
}

static int C1DL_Vector(const float v[3]) {
    return isfinite(v[0]) && isfinite(v[1]) && isfinite(v[2]);
}

static int C1DL_SphereAdmits(const c1dlBoneSphere_t *sphere, const c1dlBonePose_t *pose,
    const float start[3], const float end[3], const float delta[3], float reciprocal,
    int stationary, int priorityEqual, float limit) {
    double centerX, projection, distance;
    float centerY, centerZ, offset[3], projected, radial;
    int i;

    centerX = (((double)sphere->center[0] * pose->axis[0][0] +
        (double)sphere->center[2] * pose->axis[2][0]) +
        (double)sphere->center[1] * pose->axis[1][0]) + pose->origin[0];
    centerY = (float)((((double)sphere->center[2] * pose->axis[2][1] +
        (double)sphere->center[1] * pose->axis[1][1]) +
        (double)sphere->center[0] * pose->axis[0][1]) + pose->origin[1]);
    centerZ = (float)((((double)sphere->center[2] * pose->axis[2][2] +
        (double)sphere->center[1] * pose->axis[1][2]) +
        (double)sphere->center[0] * pose->axis[0][2]) + pose->origin[2]);
    offset[0] = (float)((double)start[0] - centerX);
    offset[1] = (float)((double)start[1] - centerY);
    offset[2] = (float)((double)start[2] - centerZ);
    projection = stationary ? 0.0 : -(((double)offset[2] * delta[2] +
        (double)offset[1] * delta[1]) + (double)offset[0] * delta[0]) * reciprocal;
    projected = (float)projection;
    if (projection > 1.0) {
        distance = C1DL_LengthSquared((double)end[0] - centerX,
            (double)end[1] - centerY, (double)end[2] - centerZ);
    } else if (projected > 0) {
        double closest[3];
        for (i = 0; i < 3; ++i)
            closest[i] = (double)projected * delta[i] + offset[i];
        distance = C1DL_LengthSquared(closest[0], closest[1], closest[2]);
    } else {
        distance = C1DL_LengthSquared(offset[0], offset[1], offset[2]);
    }
    radial = (float)((double)sphere->radiusSquared - distance);
    return radial >= 0.0f && (!priorityEqual || stationary ||
        (double)projected - sqrt((double)radial * reciprocal) < limit);
}

static void C1DL_ToBone(const c1dlBonePose_t *pose, const float from[3], float local[3]) {
    double offset[3];
    int i;
    for (i = 0; i < 3; ++i)
        offset[i] = (double)from[i] - pose->origin[i];
    for (i = 0; i < 3; ++i)
        local[i] = (float)((offset[0] * pose->axis[i][0] + offset[1] * pose->axis[i][1]) +
            offset[2] * pose->axis[i][2]);
}

/* The incumbent fraction is also the exit bound for this box. A higher
 * priority cannot recover a hit that lies beyond it. */
static int C1DL_ClipBox(const c1dlBonePose_t *pose, const c1mBounds_t *bounds,
    const float start[3], const float end[3], c1dlBoxTrace_t *trace) {
    float p[3], q[3], entry = 0, leave = trace->fraction, normalSign = 0;
    int side, axis, entryAxis = -1, startsInside = 1, endsInside = 1;

    C1DL_ToBone(pose, start, p);
    C1DL_ToBone(pose, end, q);
    for (side = 0; side < 2; ++side) {
        const float *edge = side ? bounds->maxs : bounds->mins;
        const float sign = side ? 1.0f : -1.0f;
        for (axis = 0; axis < 3; ++axis) {
            float a = (float)(((double)p[axis] - edge[axis]) * sign);
            double b = ((double)q[axis] - edge[axis]) * sign;
            double denominator;
            float fraction;

            if (a > 0 && b > 0)
                return 0;
            if (a > 0) {
                denominator = (double)a - b;
                startsInside = 0;
                if ((double)leave * denominator <= a)
                    return 0;
                fraction = (float)((double)a / denominator);
                if (fraction > entry) {
                    entry = fraction;
                    entryAxis = axis;
                    normalSign = sign;
                }
            } else if (b > 0) {
                denominator = (double)a - b;
                endsInside = 0;
                if ((double)leave * denominator < a) {
                    leave = (float)((double)a / denominator);
                    if (entry >= leave)
                        return 0;
                }
            }
        }
    }
    if (startsInside) {
        trace->startsolid = 1;
        if (!endsInside)
            return 0;
        trace->allsolid = 1;
        trace->fraction = 0;
        memset(trace->normal, 0, sizeof(trace->normal));
        return 1;
    }
    if (entryAxis < 0 || entry >= trace->fraction)
        return 0;
    trace->fraction = entry;
    for (axis = 0; axis < 3; ++axis)
        trace->normal[axis] = normalSign * pose->axis[entryAxis][axis];
    return 1;
}

static void C1DL_BonePoseFromRow(const float row[16],c1dlBonePose_t *pose) {
    unsigned i;
    for (i=0;i<3;++i)
        memcpy(pose->axis[i],row+4*i,sizeof(pose->axis[i]));
    memcpy(pose->origin,row+12,sizeof(pose->origin));
}

static int C1DL_DObjRayCore(const c1dtTopology_t *topology, const c1dlBonePose_t *pose,
    const c1dlBoneSphere_t *spheres,const c1dlBoneSphere_t *const *banks,
    const float (*rows)[16],unsigned poseCount,const unsigned char *priorities,
    unsigned priorityCount, const float start[3], const float end[3], float fraction,
    c1dlBoxTrace_t *out) {
    c1dlBoxTrace_t result = {0};
    unsigned char groups[C1DT_MAX_BONES];
    float delta[3], reciprocal = 0;
    double lengthSquared;
    unsigned part, local, index = 0, bestPriority = 2;

    if (!topology || ((!pose || !spheres) && (!rows || !banks)) || !priorities || !priorityCount || priorityCount > 256 ||
        !start || !end || !out || !C1DL_Vector(start) || !C1DL_Vector(end) ||
        !(fraction >= 0.0f && fraction <= 1.0f) ||
        topology->modelCount > C1DT_MAX_MODELS || topology->boneCount >= C1DT_MAX_BONES ||
        poseCount != topology->boneCount)
        return 0;
    for (local = 0; local < 3; ++local)
        delta[local] = (float)((double)end[local] - start[local]);
    if (!C1DL_Vector(delta))
        return 0;
    lengthSquared = C1DL_LengthSquared(delta[0], delta[1], delta[2]);
    if (lengthSquared > 0) {
        reciprocal = (float)(1.0 / lengthSquared);
        if (!isfinite(reciprocal) || reciprocal == 0)
            return 0;
    }
    result.fraction = fraction;
    result.boneIndex = -1;

    for (part = 0; part < topology->modelCount; ++part) {
        const c1dtModel_t *model = topology->models + part;
        const c1mrResource_t *resource = model->resource;
        if (!resource || resource->skeleton.hasClassification != 1 || model->firstBone != index ||
            !model->boneCount || model->boneCount != resource->skeleton.boneCount ||
            model->boneCount > topology->boneCount - index)
            return 0;
        for (local = 0; local < model->boneCount; ++local, ++index) {
            const c1dtBone_t *bone = topology->bones + index;
            const c1mBoneMetadata_t *metadata = resource->skeleton.metadata + local;
            const c1dlBoneSphere_t *sphere;
            const c1dlBonePose_t *basis;
            c1dlBonePose_t unpacked;
            unsigned group = metadata->classification, priority;

            if (group >= priorityCount || bone->modelIndex != part || bone->localBone != local)
                return 0;
            priority = priorities[group];
            if (priority == 1) {
                int source = bone->duplicateBone >= 0 ? bone->duplicateBone : bone->parentBone;
                if (source < -1 || source >= (int)index)
                    return 0;
                group = source >= 0 ? groups[source] : 0;
                priority = priorities[group];
            }
            groups[index] = (unsigned char)group;
            if (priority < bestPriority)
                continue;
            sphere=banks ? banks[part]+local : spheres+index;
            if (sphere->radiusSquared == 0.0f)
                continue;
            basis=pose ? pose+index : &unpacked;
            if (rows) C1DL_BonePoseFromRow(rows[index],&unpacked);
            if (!(sphere->radiusSquared > 0.0f) || !isfinite(sphere->radiusSquared) ||
                !C1DL_Vector(sphere->center) || !C1DL_Vector(basis->origin) ||
                !C1DL_Vector(basis->axis[0]) || !C1DL_Vector(basis->axis[1]) ||
                !C1DL_Vector(basis->axis[2]))
                return 0;
            if (C1DL_SphereAdmits(sphere, basis, start, end, delta, reciprocal,
                    lengthSquared == 0, priority == bestPriority, result.fraction) &&
                C1DL_ClipBox(basis, &metadata->bounds, start, end, &result)) {
                result.boneIndex = (int)index;
                result.classification = (unsigned char)group;
                bestPriority = priority;
                if (result.allsolid) {
                    *out = result;
                    return 1;
                }
            }
        }
    }
    if (index != topology->boneCount)
        return 0;
    *out = result;
    return 1;
}
static int C1DL_DObjRay(const c1dtTopology_t *topology,const c1dlBonePose_t *pose,
    const c1dlBoneSphere_t *spheres,unsigned count,const unsigned char *priorities,
    unsigned priorityCount,const float start[3],const float end[3],float fraction,
    c1dlBoxTrace_t *out) {
    return C1DL_DObjRayCore(topology,pose,spheres,NULL,NULL,count,priorities,priorityCount,
        start,end,fraction,out);
}

static int C1DL_DObjRayFromRows(const c1dtTopology_t *topology,const float (*rows)[16],
    const c1dlBoneSphere_t *const *banks,unsigned count,const unsigned char *priorities,
    unsigned priorityCount,const float start[3],const float end[3],float fraction,
    c1dlBoxTrace_t *out) {
    return C1DL_DObjRayCore(topology,NULL,NULL,banks,rows,count,priorities,priorityCount,
        start,end,fraction,out);
}
#endif
