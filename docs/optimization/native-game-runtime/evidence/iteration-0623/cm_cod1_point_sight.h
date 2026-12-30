/* Synchronous private CM interface. The old result applies to the world
 * only. Inline requests always start without a prior obstacle. */
#ifndef CM_COD1_POINT_SIGHT_H
#define CM_COD1_POINT_SIGHT_H
qboolean CM_Cod1PointSight(const vec3_t start, const vec3_t end,
    const vec3_t origin, const vec3_t angles, int model, unsigned mask, int previous, int *out);
#endif
