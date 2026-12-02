#ifndef C1_CANONICAL_DISTANCE_H
#define C1_CANONICAL_DISTANCE_H

#include <stdint.h>
#include <math.h>
#include <string.h>
/* The unrelated, unused C1DP_Direct in this historical header names a float
 * dx. In MSVC inline assembly dx denotes a register. Rename that local for
 * this test translation unit; the measured C1DP_Distance has no such token. */
#define dx c1HistoricalDirectDeltaX
#include "bg_cod1_actor_direct_path.h"
#undef dx

/* Input is a committed, lifetime-checked actor path (actor + 0x374).
 * The owning GAME call is responsible for retaining/rechecking that snapshot.
 * Converts only the amounts read by original GAME63010. */
static int C1DP_CanonicalDistance(const unsigned char *path, size_t size, float *out) {
    c1dpRecord_t distances = {0};
    int16_t count, lower, upper;
    int i;
    if (!path || size != 984 || !out) return 0;
    memcpy(&count, path + 0x380, sizeof(count));
    distances.count = count;
    if (!count) return C1DP_Distance(&distances, out);
    if (count < 0 || count > 32) return 0;
    memcpy(&lower, path + 0x386, sizeof(lower));
    memcpy(&upper, path + 0x388, sizeof(upper));
    if (lower < 0 || upper < lower || upper >= count) return 0;
    distances.lower = lower;
    distances.upper = upper;
    memcpy(&distances.partial, path + 0x3b4, sizeof(float));
    memcpy(&distances.lookahead, path + 0x3ac, sizeof(float));
    i = upper - 1;
    if (i >= lower && i == count - 2) {
        memcpy(&distances.tail, path + 0x3c4, sizeof(float));
        --i;
    }
    for (; i >= lower; --i)
        memcpy(distances.length + i, path + i*28 + 20, sizeof(float));
    return C1DP_Distance(&distances, out);
}

#endif
