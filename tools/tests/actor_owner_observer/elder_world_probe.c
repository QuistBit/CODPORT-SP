/* Offline world-model replay of Elder's first Training assignment. */
#include "v59_internal.h"

static int primitiveKind, primitiveIndex;

static void remember_hit(v59_context *c, int kind, int index, int stationary) {
    float old = c->t.fraction;
    int solid = c->t.startsolid, all = c->t.allsolid;
    v59_narrow(c, kind, index, stationary);
    if (c->t.fraction < old || c->t.startsolid != solid || c->t.allsolid != all) {
        primitiveKind = kind;
        primitiveIndex = index;
    }
}

/* Observe the primitive which changes the native solver result. */
#define v59_narrow remember_hit
#include "v59_query.c"
#undef v59_narrow

static v59_hit sweep(v59_context *ctx, const char *name, const float *start, const float *end) {
    const float mins[3] = {-15, -15, 0}, maxs[3] = {15, 15, 72};
    v59_hit hit;
    primitiveKind = primitiveIndex = -1;
    if (v59_query(ctx, start, end, mins, maxs, 0x02820011, 0, 1) != 0) exit(2);
    v59_read_hit(ctx, &hit);
    printf("%-7s fraction=%.8f solid=%d/%d end=%.5f,%.5f,%.5f normal=%.5f,%.5f,%.5f "
           "kind=%d primitive=%d contents=%08x\n", name, hit.fraction, hit.startsolid, hit.allsolid,
           hit.end[0], hit.end[1], hit.end[2], hit.normal[0], hit.normal[1], hit.normal[2],
           primitiveKind, primitiveIndex, hit.contents);
    return hit;
}

static void step(v59_context *ctx, const float *start, float stride) {
    const float dx = 4626 - start[0], dy = -3574 - start[1], length = sqrtf(dx*dx + dy*dy);
    float at[3] = {start[0] + dx*stride/length, start[1] + dy*stride/length, start[2]};
    float above[3] = {at[0], at[1], at[2] + 18}, below[3] = {at[0], at[1], at[2] - 128};
    float up[3] = {start[0], start[1], start[2] + 18}, over[3];
    v59_hit floor = sweep(ctx, "floor", above, below);
    if (floor.startsolid) floor = sweep(ctx, "retry", at, below);
    if (floor.startsolid || floor.allsolid || floor.fraction >= 1 || floor.normal[2] < .7f) exit(3);
    memcpy(over, floor.end, sizeof(over));
    over[2] += 18;
    sweep(ctx, "low", start, floor.end);
    sweep(ctx, "raise", start, up);
    sweep(ctx, "high", up, over);
}

int main(int argc, char **argv) {
    const float refused[3] = {4639.02344f, -3560.47754f, -87.87354f};
    const float passed[3] = {4629.421f, -3561.997f, -87.874f};
    FILE *f;
    long length;
    void *bytes;
    char error[256];
    v59_world *world;
    v59_context *ctx;
    if (argc != 2 || !(f = fopen(argv[1], "rb"))) return 1;
    if (fseek(f, 0, SEEK_END) || (length = ftell(f)) <= 0 || fseek(f, 0, SEEK_SET)) return 1;
    bytes = malloc((size_t)length);
    if (!bytes || fread(bytes, 1, (size_t)length, f) != (size_t)length) return 1;
    fclose(f);
    world = v59_load(bytes, (size_t)length, error, sizeof(error));
    if (!world) { fprintf(stderr, "%s\n", error); return 1; }
    ctx = v59_context_create(world);
    if (!ctx) return 1;
    v59_brush_info bounds;
    if (!v59_get_brush(world, 3694, &bounds)) {
        printf("brush 3694 bounds=[%.3f,%.3f,%.3f]..[%.3f,%.3f,%.3f] sides=%d contents=%08x\n",
               bounds.mins[0], bounds.mins[1], bounds.mins[2],
               bounds.maxs[0], bounds.maxs[1], bounds.maxs[2], bounds.sides, bounds.contents);
    }
    puts("candidate-vis-final, blocked position at 48500 ms");
    step(ctx, refused, 6.2349596f);
    puts("control-vis-final, moving position at 46900 ms");
    step(ctx, passed, 5.7992935f);
    v59_context_free(ctx);
    v59_free(world);
    free(bytes);
    return 0;
}
