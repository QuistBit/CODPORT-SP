#ifndef COD1_ACTOR_LOD_H
#define COD1_ACTOR_LOD_H

#include <math.h>

static inline float C1LOD_ViewMultiplier(float fovX, float fovY, float scale) {
    const float radiansPerHalfDegree = 0.008726646192371845f;
    const double referenceAngle = 0.6981317400932312;
    double halfAngle = (double)(fovX < fovY ? fovX : fovY) * radiansPerHalfDegree;

    return (float)(tan(halfAngle) / tan(referenceAngle) * scale);
}

static inline float C1LOD_Distance(const float eye[3], const float origin[3],
                                 float scale, float bias, float entityScale) {
    float x = eye[0] - origin[0], y = eye[1] - origin[1], z = eye[2] - origin[2];
    float length = (float)sqrt(((double)z * z + (double)y * y) + (double)x * x);
    float distance = (float)((double)length * scale + bias);
    return entityScale != 0 ? distance / entityScale : distance;
}

/* The effective r_lodViewDist in recorded SP cvar setup is zero when
 * the override is disabled. Preserve the cvar itself for console queries. */
static inline float C1LOD_ForcedDistance(float setting) {
    return setting > 0.0f ? setting : 0.0f;
}

static inline int C1LOD_Select(float distance, const float bands[3], unsigned count,
                              const float overrides[3], float forced) {
    if (forced > 0) distance = forced;
    for (unsigned level = 0; level < count; ++level) {
        float end = overrides ? overrides[level] : bands[level];
        if (end == 0 || distance < end) return (int)level;
    }
    return -1;
}

#endif
