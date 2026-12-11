/* Load an installed V59 map and exercise the candidate's actual world owner. */
#include <stdio.h>
#include "v59/v59_internal.h"

#define GRENADE_MASK 0x0280E091u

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

int main(int argc, char **argv) {
    unsigned char *buffer;
    size_t bytes;
    char error[512] = {0};
    v59_world *world;
    v59_context *ctx;
    const float mins[3] = {-1,-1,-1}, maxs[3] = {1,1,5}, origin[3] = {0,0,0};
    int tried[2] = {0,0}, hits[2] = {0,0}, brushHits = 0, clear = 0;
    int i, pass, result, rc = 1;

    if (argc != 2 || !(buffer = read_map(argv[1], &bytes)))
        return 2;
    world = v59_load(buffer, bytes, error, sizeof(error));
    free(buffer);
    if (!world) {
        fprintf(stderr, "%s\n", error);
        return 3;
    }
    ctx = v59_context_create(world);
    if (!ctx) {
        v59_free(world);
        return 4;
    }

    for (i = 0; i < world->ns; ++i) {
        const surface *face = world->surfaces+i;
        int kind = face->type != 0;
        float start[3] = {0}, end[3] = {0};
        if (!(face->contents & GRENADE_MASK) || tried[kind] >= 512)
            continue;
        ++tried[kind];
        start[0] = end[0] = (face->bounds[0]+face->bounds[3])*0.5f;
        start[1] = end[1] = (face->bounds[1]+face->bounds[4])*0.5f;
        for (pass = 0; pass <= 1; ++pass) {
            start[2] = pass ? face->bounds[2]-16 : face->bounds[5]+16;
            end[2] = pass ? face->bounds[5]+16 : face->bounds[2]-16;
            result = -1;
            if (!v59_box_sight(ctx,start,end,mins,maxs,origin,GRENADE_MASK,0,&result) ||
                result < 0 || result > world->nb + world->ns)
                goto done;
            if (!result)
                ++clear;
            else if (result <= world->nb)
                ++brushHits;
            else {
                int hitKind = world->surfaces[result-world->nb-1].type != 0;
                ++hits[hitKind];
            }
        }
    }

    printf("world_brushes=%d world_surfaces=%d curve_faces=%d terrain_faces=%d clear=%d brushes=%d curves=%d terrain=%d\n",
           world->nb, world->ns, tried[0], tried[1], clear, brushHits, hits[0], hits[1]);
    rc = (clear && brushHits && hits[0] && hits[1]) ? 0 : 5;
done:
    v59_context_free(ctx);
    v59_free(world);
    return rc;
}
