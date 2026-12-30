/* Point-only sight in an immutable V59 world. The returned integer is
 * consumed as a previous primitive by the next query for this observer. */
#ifndef V59_POINT_SIGHT_H
#define V59_POINT_SIGHT_H
#include "v59_path_sight.h"

/* Additional separating axes of 41B690 after the three AABB tests.
 * The three center differences have different intermediate stores. */
static int C1VPBounds(const C1PathSight *t, const float *b) {
    double offset[3], crossTerm, limit;
    float delta[3], size[3];
    int i, j;
    for (i = 0; i < 3; ++i) {
        double ray = (double)t->end[i] + t->start[i];
        double box = (double)b[i + 3] + b[i];
        delta[i] = C1PS_Store((double)t->end[i] - t->start[i]);
        size[i] = C1PS_Store((double)b[i + 3] - b[i]);
        if (i > 0) ray = C1PS_Store(ray);
        if (i == 2) box = C1PS_Store(box);
        offset[i] = i == 2 ? ray - box : C1PS_Store(ray - box);
    }
    for (i = 0; i < 3; ++i) {
        j = (i + 1) % 3;
        crossTerm = offset[i] * delta[j] - offset[j] * delta[i];
        limit = fabs((double)delta[i]) * size[j] + fabs((double)delta[j]) * size[i];
        if (limit * limit < crossTerm * crossTerm) return 0;
    }
    return 1;
}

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
static int C1VPCurve(const C1PathSight *t, const curve *c) {
    int i, j, front;
    for (i = 0; i < c->nf; ++i) {
        const facet *f = &c->facets[i];
        const float *p = c->planes[f->plane].p;
        float face = C1VPPlane(t, p, &front), a;
        double span;
        if (!front || face < 0) continue;
        for (j = 0; j < f->n; ++j) {
            float edgeFraction = C1VPPlane(t, c->planes[f->planes[j]].p, &front);
            if ((front ^ f->inward[j]) ? edgeFraction > face : edgeFraction < face) break;
        }
        if (j != f->n) continue;
        a = C1PS_Store(C1VPDot(t->start, p, 1, 2, 0));
        span = a - C1VPDot(t->end, p, 0, 1, 2);
        if (span > 0 && (a - 0.125) / span < 1) return 1;
    }
    return 0;
}

/* 419580. Intersect the face first. The first barycentric coordinate
 * uses the unrounded z, the second uses the stored intersection point. */
static int C1VPMesh(const C1PathSight *t, const mesh *m) {
    float delta[3], point[3];
    int i, j;
    for (j = 0; j < 3; ++j)
        delta[j] = C1PS_Store((double)t->end[j] - t->start[j]);
    for (i = 0; i < m->nt; ++i) {
        const triangle *tri = m->tri + i;
        const float *p = tri->plane, *u = tri->bary[0];
        double a, b, span, f, z, s, v, biased;
        b = C1VPDot(t->end, p, 1, 0, 2);
        if (b >= 0) continue;
        a = C1VPDot(t->start, p, 2, 1, 0);
        if (a <= 0) continue;
        a = C1PS_Store(a);
        span = a - C1PS_Store(b);
        biased = (a - 0.125) / span;
        if (biased >= 1) continue;
        f = a / span;
        for (j = 0; j < 2; ++j)
            point[j] = C1PS_Store(t->start[j] + f * delta[j]);
        z = t->start[2] + f * delta[2];
        point[2] = C1PS_Store(z);
        s = ((z * u[2] + (double)point[1] * u[1]) + (double)point[0] * u[0]) - u[3];
        if (s < -0.001f || C1PS_Store(s) > 1.001f) continue;
        v = C1VPDot(point, tri->bary[1], 2, 1, 0);
        if (v >= -0.001f && C1PS_Store(s) + v <= 1.001f && C1PS_Store(biased) != 1)
            return 1;
    }
    return 0;
}

static int C1VPSurface(const C1PathSight *t, const surface *s) {
    if (!C1VPBounds(t, s->bounds)) return 0;
    return s->type ? C1VPMesh(t, &s->m) : C1VPCurve(t, &s->c);
}

/* 41EE90. A cached brush hit can immediately supply its own id. The
 * surface path consumes the opposite polarity returned by 415F40 and
 * 41A3B0. A miss there returns 1, a hit continues through the BSP.
 * Neither probe marks the primitive as visited or tests contents. */
static int C1VPWorld(C1VSQuery *q, const float *start, const float *end, int previous, int *out) {
    const v59_world *w = q->w;
    int index, result;
    if (w->nn < 1 || !q->brushseen || !q->surfaceseen) return 0;
    memcpy(q->shape.start, start, 12);
    memcpy(q->shape.end, end, 12);
    if (previous > 0) {
        index = previous - 1;
        if (index < w->nb) {
            if (C1VSBrush(q, w->brushes + index)) {
                *out = previous;
                return 1;
            }
        } else if (index - w->nb < w->ns) {
            const surface *s = w->surfaces + (index - w->nb);
            if (!C1VSBounds(q, s->bounds) || !C1VPSurface(&q->shape, s)) {
                *out = 1;
                return 1;
            }
        }
    }
    memset(q->brushseen, 0, w->nb);
    memset(q->surfaceseen, 0, w->ns);
    result = C1VSWalk(q, 0, 0, 1, q->shape.start, q->shape.end, 0);
    if (q->failure) return 0;
    *out = result;
    return 1;
}
#endif
