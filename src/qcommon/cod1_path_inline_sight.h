#ifndef COD1_PATH_INLINE_SIGHT_H
#define COD1_PATH_INLINE_SIGHT_H
#include <math.h>
#include "cod1_path_sight.h"

/* 41EF80 centers the hull in world coordinates before rotating the path.
 * The 41E960 preparation recenters the already rounded bounds. Preserve
 * the rotation for the path capsule's segment when the model is tilted. */
static void C1PS_InlineSinCos(float degrees, float *sine, float *cosine) {
    float radians = C1PS_Store((double)degrees * 0.01745329238474369f);
#if defined(_MSC_VER) && defined(_M_IX86)
    __asm {
        fld radians
        fsincos
        mov eax, cosine
        fstp dword ptr [eax]
        mov eax, sine
        fstp dword ptr [eax]
    }
#else
    *sine = C1PS_Store(sin((double)radians));
    *cosine = C1PS_Store(cos((double)radians));
#endif
}

static void C1PS_InlineAxis(const float *angles, float matrix[3][3]) {
    float sp, cp, sy, cy, sr, cr, srsp, crsp;

    C1PS_InlineSinCos(angles[1], &sy, &cy);
    C1PS_InlineSinCos(angles[0], &sp, &cp);
    C1PS_InlineSinCos(angles[2], &sr, &cr);
    srsp = C1PS_Store((double)sr * sp);
    crsp = C1PS_Store((double)cr * sp);
    matrix[0][0] = C1PS_Store((double)cp * cy);
    matrix[0][1] = C1PS_Store((double)cp * sy);
    matrix[0][2] = -sp;
    matrix[1][0] = -C1PS_Store((double)cr * sy - (double)srsp * cy);
    matrix[1][1] = -C1PS_Store(-(double)cr * cy - (double)srsp * sy);
    matrix[1][2] = -C1PS_Store(-(double)sr * cp);
    matrix[2][0] = C1PS_Store((double)crsp * cy + (double)sr * sy);
    matrix[2][1] = C1PS_Store((double)crsp * sy - (double)sr * cy);
    matrix[2][2] = C1PS_Store((double)cr * cp);
}

static float C1PS_InlineDot(const float *point, const float *axis) {
    return C1PS_Store(((double)point[0] * axis[0] + (double)point[1] * axis[1])
                       + (double)point[2] * axis[2]);
}

static void C1PS_PrepareInline(C1PathSight *shape, const float *start, const float *end,
    const float *mins, const float *maxs, const float *origin, const float *angles,
    float axis[3][3]) {
    float localStart[3], localEnd[3], localMins[3], localMaxs[3];
    int i;

    for (i = 0; i < 3; ++i) {
        float center = C1PS_Store(((double)mins[i] + maxs[i]) * 0.5);
        localStart[i] = C1PS_Store((double)C1PS_Store((double)start[i] + center) - origin[i]);
        localEnd[i] = C1PS_Store((double)C1PS_Store((double)end[i] + center) - origin[i]);
        localMins[i] = C1PS_Store((double)mins[i] - center);
        localMaxs[i] = C1PS_Store((double)maxs[i] - center);
    }
    if (angles[0] != 0.0f || angles[1] != 0.0f || angles[2] != 0.0f) {
        C1PS_InlineAxis(angles, axis);
        for (i = 0; i < 3; ++i) {
            shape->start[i] = C1PS_InlineDot(localStart, axis[i]);
            shape->end[i] = C1PS_InlineDot(localEnd, axis[i]);
        }
    } else {
        for (i = 0; i < 3; ++i) {
            shape->start[i] = localStart[i];
            shape->end[i] = localEnd[i];
        }
    }
    for (i = 0; i < 3; ++i) {
        double center = ((double)localMins[i] + localMaxs[i]) * 0.5;
        shape->start[i] = C1PS_Store((double)shape->start[i] + center);
        shape->end[i] = C1PS_Store((double)shape->end[i] + center);
        shape->extents[i] = C1PS_Store((double)localMaxs[i] - center);
    }
    shape->radius = 0.0f;
    shape->offset = 0.0f;
}

#endif
