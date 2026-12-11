#include <math.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "v59/v59_internal.h"
#include <cod1_path_inline_sight.h>

#define GRENADE_MASK 0x0280E091u

static unsigned bits(float value) {
    unsigned word;
    memcpy(&word, &value, sizeof(word));
    return word;
}

static int run_component(void) {
    float start[3], end[3], mins[3], maxs[3], origin[3], angles[3], brushMin[3], brushMax[3];
    int fields;
#if defined(_MSC_VER) && defined(_M_IX86)
    unsigned short nearest = 0x027f;
    __asm fldcw nearest
#endif
    while ((fields = scanf_s("%f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f %f",
        start, start + 1, start + 2, end, end + 1, end + 2, mins, mins + 1, mins + 2,
        maxs, maxs + 1, maxs + 2, origin, origin + 1, origin + 2, angles, angles + 1, angles + 2,
        brushMin, brushMin + 1, brushMin + 2, brushMax, brushMax + 1, brushMax + 2)) == 24) {
        C1PathSight shape;
        float enter, leave;
        brush localBrush = {GRENADE_MASK, {0, 0, 0}, {0, 0, 0}, 6, NULL};
        model models[2] = {0};
        v59_world world = {0};
        unsigned char brushSeen = 0, surfaceSeen = 0;
        uint32_t surfaceRef = 0;
        v59_context ctx = {0};
        int i, hit, nativeResult = -1;

        memcpy(localBrush.mins, brushMin, sizeof(brushMin));
        memcpy(localBrush.maxs, brushMax, sizeof(brushMax));
        models[1].ranges[5] = 1;
        world.nmodels = 2;
        world.models = models;
        world.nb = 1;
        world.brushes = &localBrush;
        world.surfacerefs = &surfaceRef;
        ctx.w = &world;
        ctx.brushseen = &brushSeen;
        ctx.surfaceseen = &surfaceSeen;
        C1PS_PrepareInlineBox(&shape, start, end, mins, maxs, origin, angles);
        hit = C1PS_Axes(&shape, brushMin, brushMax, &enter, &leave);
        if (!v59_box_inline_sight(&ctx,start,end,mins,maxs,origin,angles,GRENADE_MASK,1,&nativeResult) ||
            nativeResult != hit)
            return 2;
        printf("%d", hit);
        for (i = 0; i < 3; ++i) printf(" %08x", bits(shape.start[i]));
        for (i = 0; i < 3; ++i) printf(" %08x", bits(shape.end[i]));
        for (i = 0; i < 3; ++i) printf(" %08x", bits(shape.extents[i]));
        putchar('\n');
    }
    return fields == EOF && !ferror(stdin) ? 0 : 1;
}


static unsigned char *read_map(const char *path, size_t *size) {
    FILE *file;
    long length;
    unsigned char *memory;
    if (fopen_s(&file, path, "rb") != 0)
        return NULL;
    if (fseek(file, 0, SEEK_END) != 0 || (length = ftell(file)) <= 0 ||
        fseek(file, 0, SEEK_SET) != 0) {
        fclose(file);
        return NULL;
    }
    memory = malloc((size_t)length);
    if (memory && fread(memory, 1, (size_t)length, file) != (size_t)length) {
        free(memory);
        memory = NULL;
    }
    fclose(file);
    if (memory)
        *size = (size_t)length;
    return memory;
}


static int run_map(const char *path) {
    const float mins[3] = {-1,-1,-1}, maxs[3] = {1,1,1};
    const float zero[3] = {0,0,0}, origin[3] = {37,-19,23}, yaw[3] = {0,90,0};
    const float away[3] = {32768,32768,32768};
    unsigned char *buffer;
    size_t size;
    char error[512] = {0};
    v59_world *world;
    v59_context *ctx;
    int modelId, found = 0, compared = 0, firstBrushChanges = 0, rc = 1;

    buffer = read_map(path, &size);
    if (!buffer)
        return 2;
    world = v59_load(buffer,size,error,sizeof(error));
    free(buffer);
    if (!world) {
        fprintf(stderr,"%s\n",error);
        return 3;
    }
    ctx = v59_context_create(world);
    if (!ctx) {
        v59_free(world);
        return 4;
    }

    for (modelId = 1; modelId < world->nmodels && modelId < 510; ++modelId) {
        const model *active = world->models + modelId;
        unsigned index;
        int clear = -1;
        if (!active->ranges[5])
            continue;
        for (index = 0; index < active->ranges[5] && index < 8; ++index) {
            const brush *solid = world->brushes + active->ranges[4] + index;
            float point[3], rotated[3];
            int i, unrotated = -1, transformed = -1;
            if (!(solid->contents & GRENADE_MASK))
                continue;
            for (i = 0; i < 3; ++i)
                point[i] = (solid->mins[i] + solid->maxs[i]) * 0.5f;
            rotated[0] = origin[0] - point[1];
            rotated[1] = origin[1] + point[0];
            rotated[2] = origin[2] + point[2];
            if (!v59_box_inline_sight(ctx,point,point,mins,maxs,zero,zero,GRENADE_MASK,modelId,&unrotated) ||
                !v59_box_inline_sight(ctx,rotated,rotated,mins,maxs,origin,yaw,GRENADE_MASK,modelId,&transformed) ||
                (unrotated != 0) != (transformed != 0)) {
                fprintf(stderr,"inline %d brush %u centered %d rotated %d\n",modelId,index,unrotated,transformed);
                goto done;
            }
            ++compared;
            if (unrotated != transformed)
                ++firstBrushChanges;
            if (transformed)
                ++found;
        }
        if (!v59_box_inline_sight(ctx,away,away,mins,maxs,origin,yaw,GRENADE_MASK,modelId,&clear) || clear) {
            fprintf(stderr,"inline %d distant result %d\n",modelId,clear);
            goto done;
        }
    }
    {
        float invalid[3] = {NAN,0,0};
        float aliased[3] = {0,90,0}, snapshot[3];
        int unchanged = -1;
        memcpy(snapshot,aliased,sizeof(snapshot));
        if (v59_box_inline_sight(ctx,away,away,mins,maxs,origin,yaw,GRENADE_MASK,0,&unchanged) ||
            v59_box_inline_sight(ctx,away,away,mins,maxs,origin,NULL,GRENADE_MASK,1,&unchanged) ||
            v59_box_inline_sight(ctx,away,away,mins,maxs,origin,invalid,GRENADE_MASK,1,&unchanged) ||
            v59_box_inline_sight(ctx,away,away,mins,maxs,origin,aliased,GRENADE_MASK,1,(int *)aliased) ||
            unchanged != -1 || memcmp(snapshot,aliased,sizeof(snapshot)))
            goto done;
    }
    printf("world_models=%d rotated_centers=%d blocking_centers=%d first_primitive_changes=%d invalid_refusals=4\n",
           world->nmodels, compared, found, firstBrushChanges);
    rc = (compared && found) ? 0 : 5;
done:
    v59_context_free(ctx);
    v59_free(world);
    return rc;
}

int main(int argc, char **argv) {
    return argc == 1 ? run_component() : argc == 2 ? run_map(argv[1]) : 6;
}
