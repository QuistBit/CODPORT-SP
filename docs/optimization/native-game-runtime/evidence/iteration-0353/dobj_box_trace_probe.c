/* Binary fixture input from verify_retail_locational_dobj.py. */
#include <stdio.h>
#include <stdint.h>
#include "qcommon/cod1_dobj_box_trace.h"

typedef struct {
    uint32_t count, priorityCount;
    float start[3], end[3], fraction;
    unsigned char priorities[256];
} ProbeRay;

typedef struct {
    int32_t group, parent, duplicate;
    c1dlBonePose_t pose;
    c1dlBoneSphere_t sphere;
} ProbeBone;

static int Read(FILE *input, void *out, size_t size) {
    return fread(out, size, 1, input) == 1;
}

static int Clip(FILE *input) {
    c1mrResource_t model = {0};
    c1dtTopology_t topology = {0};
    c1dlBonePose_t pose[C1DT_MAX_BONES];
    c1dlBoneSphere_t spheres[C1DT_MAX_BONES];
    c1dlBoxTrace_t hit;
    ProbeRay ray;
    ProbeBone row;
    unsigned i;

    if (!Read(input, &ray, sizeof(ray)) || ray.count >= C1DT_MAX_BONES)
        return 0;
    topology.modelCount = 1;
    topology.boneCount = ray.count;
    topology.models[0].resource = &model;
    topology.models[0].boneCount = ray.count;
    model.skeleton.boneCount = ray.count;
    model.skeleton.hasClassification = 1;
    for (i = 0; i < ray.count; ++i) {
        c1mBoneMetadata_t *metadata = model.skeleton.metadata + i;
        int axis;
        if (!Read(input, &row, sizeof(row)) || row.group < 0 || row.group > 255)
            return 0;
        topology.bones[i].localBone = i;
        topology.bones[i].parentBone = row.parent;
        topology.bones[i].duplicateBone = row.duplicate;
        metadata->classification = (unsigned char)row.group;
        for (axis = 0; axis < 3; ++axis) {
            metadata->bounds.mins[axis] = -1;
            metadata->bounds.maxs[axis] = 1;
        }
        pose[i] = row.pose;
        spheres[i] = row.sphere;
    }
    if (!C1DL_DObjRay(&topology, pose, spheres, ray.count, ray.priorities,
            ray.priorityCount, ray.start, ray.end, ray.fraction, &hit))
        return 0;
    printf("ray %.9g %d %u %u %u %.9g %.9g %.9g\n", hit.fraction, hit.boneIndex,
        hit.classification, hit.startsolid, hit.allsolid, hit.normal[0], hit.normal[1], hit.normal[2]);
    return 1;
}

static int Decode(FILE *input) {
    unsigned char parts[32768];
    c1mrSkeleton_t skeleton;
    c1dlBoneSphere_t sphere;
    uint32_t bytes;
    unsigned i;

    if (!Read(input, &bytes, sizeof(bytes)) || !bytes || bytes > sizeof(parts) ||
        !Read(input, parts, bytes) || !C1MR_DecodeParts(parts, bytes, &skeleton) ||
        !skeleton.hasClassification)
        return 0;
    for (i = 0; i < skeleton.boneCount; ++i) {
        if (!C1DL_BoneSphere(&skeleton.metadata[i].bounds, &sphere))
            return 0;
        printf("asset %u %u %.9g %.9g %.9g %.9g\n", i,
            skeleton.metadata[i].classification, sphere.center[0], sphere.center[1],
            sphere.center[2], sphere.radiusSquared);
    }
    return 1;
}

int main(int argc, char **argv) {
    FILE *input;
    uint32_t kind;
    int passed = 1;

    if (argc != 2 || fopen_s(&input, argv[1], "rb"))
        return 2;
    while (Read(input, &kind, sizeof(kind))) {
        if (!(kind == 1 ? Clip(input) : kind == 2 ? Decode(input) : 0)) {
            passed = 0;
            break;
        }
    }
    if (!feof(input))
        passed = 0;
    fclose(input);
    return passed ? 0 : 1;
}
