/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef V59_POINT_CURVE_H
#define V59_POINT_CURVE_H
#include "v59_internal.h"
#include "../cod1_path_sight.h"

static double C1VPDot(const float *v, const float *p, int i, int j, int k) {
    return ((double)v[i] * p[i] + (double)v[j] * p[j]) + (double)v[k] * p[k] - p[3];
}

/* 415690. Compute the plane entries needed by each facet directly.
 * A parallel plane and a nonpositive intersection use the same sentinel. */
static float C1VPPlane(const C1PathSight *t, const float *p, int *front) {
    float a = C1PS_Store(C1VPDot(t->start, p, 0, 1, 2));
    double b = C1VPDot(t->end, p, 2, 0, 1), f;
    *front = a > 0;
    if (a == b) return 99999.0f;
    f = a / (a - b);
    return f > 0 ? C1PS_Store(f) : 99999.0f;
}

/* A point crosses both sides of a zero-thickness facet at once. Test the
 * true face intersection against the oriented borders before applying the
 * contact bias. Sight has no previous trace fraction to clip against. */
static int C1VPFacet(const C1PathSight *t, const curve *c, const facet *f,
                     float limit, float *fraction) {
    const float *p = c->planes[f->plane].p;
    int j, front;
    float face = C1VPPlane(t, p, &front), a;
    double span, biased;
    if (!front || face < 0 || (fraction && face > limit)) return 0;
    for (j = 0; j < f->n; ++j) {
        float edge = C1VPPlane(t, c->planes[f->planes[j]].p, &front);
        if ((front ^ f->inward[j]) ? edge > face : edge < face) return 0;
    }
    a = C1PS_Store(C1VPDot(t->start, p, 1, 2, 0));
    span = a - C1VPDot(t->end, p, 0, 1, 2);
    if (!(span > 0)) return 0;
    biased = (a - 0.125) / span;
    if (!(biased < 1)) return 0;
    if (fraction) *fraction = biased > 0 ? C1PS_Store(biased) : 0;
    return 1;
}
#endif
