/* Exercise the candidate V59 owner after the original brush differential. */
#include <stdio.h>
#include "v59/v59_internal.h"

static int expect(v59_context *context, int model, const float *start, const float *end,
    const float *mins, const float *maxs, const float *origin, uint32_t mask,
    int wantedStatus, int wantedHit) {
    int result = -100;
    int status = v59_box_brush_sight(context, start, end, mins, maxs, origin, mask, model, &result);
    if (status != wantedStatus || result != wantedHit) {
        fprintf(stderr, "model=%d mask=%lx status=%d result=%d\n",
            model, (unsigned long)mask, status, result);
        return 0;
    }
    return 1;
}

int main(void) {
    static brush_plane sides[7] = { [6] = { {0.6f, 0.8f, 0.0f}, 1.6f } };
    static brush blockers[1] = { {1, {-10, -10, -10}, {10, 10, 10}, 7, sides} };
    static float planes[1][4] = { {1, 0, 0, 0} };
    static node nodes[1] = {{{0, -1, -2}}};
    static node leaves[2] = {{{0, 0, 0, 1, 0, 1}}, {{0, 0, 0, 0, 0, 0}}};
    static uint32_t ids[1] = {0};
    static surface surfaces[1] = { {0, 0, 2, {-10, -10, -10, 10, 10, 10}} };
    static model models[2] = { {0}, {{-10, -10, -10, 10, 10, 10}, {0, 0, 0, 1, 0, 1}} };
    static float diagonalStart[3] = {4, 4, 0}, diagonalEnd[3] = {2, 2, 0};
    static float farEnd[3] = {12, 12, 0};
    static float mins[3] = {-1, -1, -1}, maxs[3] = {1, 1, 1}, badMaxs[3] = {-1, 1, 1};
    static float origin[3] = {0, 0, 0}, shift[3] = {16, 8, 0};
    static float inlineStart[3] = {20, 12, 0}, inlineEnd[3] = {18, 10, 0};
    unsigned char brushSeen[1], surfaceSeen[1];
    v59_world world = {0};
    v59_context context = {0};

    world.nb = world.ns = world.np = world.nn = world.nbr = world.nsr = 1;
    world.nl = world.nmodels = 2;
    world.nodes = nodes;
    world.leaves = leaves;
    world.planes = planes;
    world.brushes = blockers;
    world.brushrefs = ids;
    world.surfacerefs = ids;
    world.surfaces = surfaces;
    world.models = models;
    context.w = &world;
    context.brushseen = brushSeen;
    context.surfaceseen = surfaceSeen;

    if (!expect(&context, 0, diagonalStart, diagonalEnd, mins, maxs, origin, 1, 1, 1) ||
        !expect(&context, 0, diagonalStart, farEnd, mins, maxs, origin, 1, 1, 0) ||
        !expect(&context, 0, diagonalStart, diagonalEnd, mins, maxs, origin, 2, 0, -100) ||
        !expect(&context, 0, diagonalStart, diagonalEnd, mins, maxs, origin, 3, 1, 1) ||
        !expect(&context, 1, inlineStart, inlineEnd, mins, maxs, shift, 1, 1, 1) ||
        !expect(&context, 1, inlineStart, inlineEnd, mins, maxs, shift, 2, 0, -100) ||
        !expect(&context, 0, diagonalStart, diagonalEnd, mins, badMaxs, origin, 1, 0, -100) ||
        !expect(&context, 0, diagonalStart, diagonalEnd, mins, maxs, shift, 1, 0, -100))
        return 1;
    puts("PASS 8 V59 box sight provider cases");
    return 0;
}
