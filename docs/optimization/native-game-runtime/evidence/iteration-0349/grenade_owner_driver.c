/* Load the native ownership fixture. Collision is the controlled boundary. */
#include <windows.h>
#include <stdio.h>
#include <stdarg.h>
#include "q_shared.h"
#include "g_public.h"
#include "cod1_spatial.h"

typedef void (QDECL *dllEntry_t)(int (QDECL *)(int, ...));
typedef int (QDECL *probe_t)(int, const char *, int, float *);
typedef void (QDECL *mutate_t)(void);
static int scenario, sights, traces, unexpected;
static float terminalX;
static mutate_t mutate;

static int QDECL observe(int command, ...) {
    va_list ap;
    const cod1SpatialTraceQuery_t *query;

    if (command != G_COD1_SPATIAL_BOX_SIGHT && command != G_COD1_SPATIAL_BOX_TRACE) {
        ++unexpected;
        return 0;
    }
    va_start(ap,command);
    query = va_arg(ap,const cod1SpatialTraceQuery_t *);
    if (!query || query->version != COD1_SPATIAL_VERSION || query->bytes != sizeof(*query) ||
        query->contentsMask != 0x0280e091u || query->passEntity[0] != MAX_CLIENTS + 1 ||
        query->passEntity[1] != ENTITYNUM_NONE || query->mins[0] != -1 || query->mins[1] != -1 ||
        query->mins[2] != -1 || query->maxs[0] != 1 || query->maxs[1] != 1) {
        va_end(ap);
        ++unexpected;
        return COD1_SPATIAL_INVALID;
    }
    if (command == G_COD1_SPATIAL_BOX_SIGHT) {
        int *out = va_arg(ap,int *);
        ++sights;
        *out = scenario == 9 ? 23 : 0;
        if (sights == 1 && scenario >= 13 && scenario <= 15)
            mutate();
    } else {
        trace_t *out = va_arg(ap,trace_t *);
        ++traces;
        terminalX = query->end[0];
        memset(out,0,sizeof(*out));
        out->fraction = scenario == 16 ? 0.75f : 1.0f;
        out->entityNum = scenario == 16 ? ENTITYNUM_WORLD : ENTITYNUM_NONE;
    }
    va_end(ap);
    return COD1_SPATIAL_OK;
}

int main(int argc, char **argv) {
    char weapon[16384];
    float result[19];
    HMODULE game;
    dllEntry_t entry;
    probe_t probe;
    FILE *file;
    int i, bytes;

    if (argc != 3 || fopen_s(&file,argv[2],"rb") != 0)
        return 2;
    bytes = (int)fread(weapon,1,sizeof(weapon),file);
    fclose(file);
    if (!bytes || bytes == sizeof(weapon))
        return 3;
    game = LoadLibraryA(argv[1]);
    if (!game)
        return 4;
    entry = (dllEntry_t)GetProcAddress(game,"dllEntry");
    probe = (probe_t)GetProcAddress(game,"GrenadeOwnerProbe");
    mutate = (mutate_t)GetProcAddress(game,"GrenadeOwnerProbeMutate");
    if (!entry || !probe || !mutate)
        return 5;
    entry(observe);
    for (scenario = 0; scenario <= 16; ++scenario) {
        sights = traces = unexpected = 0;
        terminalX = -1;
        if (!probe(scenario,weapon,bytes,result) || unexpected) {
            fprintf(stderr,"actor owner fixture %d failed with %d unexpected traps\n",scenario,unexpected);
            return 6;
        }
        printf("%d %d %d %.9g",scenario,sights,traces,terminalX);
        for (i = 0; i < sizeof(result)/sizeof(result[0]); ++i)
            printf(" %.9g",result[i]);
        putchar('\n');
    }
    FreeLibrary(game);
    return 0;
}
