#ifndef BG_COD1_ACTOR_TELEPORT_H
#define BG_COD1_ACTOR_TELEPORT_H

#include <math.h>
#include <stddef.h>

typedef enum {
    C1_TELEPORT_UNAVAILABLE = -1,
    C1_TELEPORT_REFUSED,
    C1_TELEPORT_ACCEPTED
} c1TeleportResult;

typedef int (*c1TeleportSight)(void *context, const float eye[3], const float sample[3], int *blocked);

static int C1TeleportFinite(const float point[3]) {
    return point && isfinite(point[0]) && isfinite(point[1]) && isfinite(point[2]);
}

static float C1TeleportFloat(double value) {
    volatile float rounded = (float)value;
    return rounded;
}

static float C1TeleportDisplacement(const float from[3], const float to[3]) {
    const float x = C1TeleportFloat((double)from[0] - to[0]);
    const float y = C1TeleportFloat((double)from[1] - to[1]);
    const float z = C1TeleportFloat((double)from[2] - to[2]);
    return C1TeleportFloat(((double)z * z + (double)y * y) + (double)x * x);
}

static int C1TeleportInSightRange(const float eye[3], const float point[3], float squaredLimit) {
    const double x = (double)eye[0] - point[0];
    const double y = (double)eye[1] - point[1];
    const double z = (double)eye[2] - point[2];
    return ((z * z + y * y) + x * x) * (double)0.6855840086936951f <= squaredLimit;
}

/* Original GAME 6AC50 samples a standing reference hull, independent of the
 * Actor's current stance. A clear sample stops the loop. */
static c1TeleportResult C1TeleportVisible(const float eye[3], const float point[3],
    float squaredLimit, c1TeleportSight sight, void *context) {
    static const float points[][3] = {
        {  0,   0, 0.8f }, {  0,   0, 0.5f }, {  0,   0, 0.2f },
        {-15, -15, 1.0f }, {-15,  15, 1.0f }, { 15,  15, 1.0f }, { 15, -15, 1.0f },
        { 15, -15, 0.0f }, { 15,  15, 0.0f }, {-15,  15, 0.0f }, {-15, -15, 0.0f}
    };
    float sample[3];
    size_t i;
    int blocked;

    if (!C1TeleportFinite(eye) || !C1TeleportFinite(point) || !isfinite(squaredLimit) ||
        squaredLimit < 0 || !sight)
        return C1_TELEPORT_UNAVAILABLE;
    if (!C1TeleportInSightRange(eye,point,squaredLimit))
        return C1_TELEPORT_REFUSED;

    for (i = 0; i < sizeof(points)/sizeof(points[0]); ++i) {
        sample[0] = C1TeleportFloat((double)point[0] + points[i][0]);
        sample[1] = C1TeleportFloat((double)point[1] + points[i][1]);
        sample[2] = C1TeleportFloat((double)points[i][2] * 72 + point[2]);
        blocked = -1;
        if (!C1TeleportFinite(sample) || sight(context,eye,sample,&blocked) != 1 ||
            (blocked != 0 && blocked != 1))
            return C1_TELEPORT_UNAVAILABLE;
        if (!blocked)
            return C1_TELEPORT_ACCEPTED;
    }
    return C1_TELEPORT_REFUSED;
}

#endif
