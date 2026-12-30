/* Isolated native GAME grenade creation fixture. */
#include <windows.h>
#include <stdio.h>
#include <stdarg.h>
#include "q_shared.h"
#include "bg_public.h"
#include "g_public.h"
#include "cod1_precache.h"
#include "cod1_spatial.h"

typedef void (QDECL *dllEntry_t)(int (QDECL *)(int, ...));
typedef int (QDECL *probe_t)(int, const char *, int, float *);
typedef void (QDECL *control_t)(void *, int);

static control_t control;
static const char projectile[] = "xmodel/projectile_USGrenade";
static char model[MAX_QPATH];
static int scenario, unexpected, locate, precaches, queries, validations, configReads, configWrites;
static int links, unlinks, sights, traces;
static float aim;

static int QDECL observe(int command, ...) {
    va_list ap;
    int result = 0;
    va_start(ap,command);
    switch (command) {
    case G_CVAR_VARIABLE_INTEGER_VALUE:
        if (strcmp(va_arg(ap,const char *),"savegame_loading"))
            ++unexpected;
        break;
    case G_MILLISECONDS:
        result = scenario == 9 ? 1 : 0x50182918;
        break;
    case G_COD1_RESOURCE_MODEL_PRECACHE: {
        const cod1ModelPrecache_t *arg = va_arg(ap,const cod1ModelPrecache_t *);
        ++precaches;
        if (!arg || arg->version != COD1_PRECACHE_VERSION || arg->bytes != sizeof(*arg) ||
            strcmp(arg->name,projectile))
            ++unexpected;
        control(NULL,1);
        result = 43;
        break;
    }
    case G_COD1_MODEL_RESOURCE_REFERENCE: {
        const cod1ModelResourceReference_t *arg = va_arg(ap,const cod1ModelResourceReference_t *);
        cod1ModelResourceReference_t *out = va_arg(ap,cod1ModelResourceReference_t *);
        if (!arg || !out || arg->version != COD1_MODEL_RESOURCE_REFERENCE_VERSION ||
            arg->bytes != sizeof(*arg) || strcmp(arg->name,projectile) || arg->slot != 43 || arg->reserved) {
            ++unexpected;
            break;
        }
        *out = *arg;
        if (arg->operation == COD1_MODEL_RESOURCE_QUERY && !arg->scene && !arg->serverId) {
            ++queries;
            out->scene = 104;
            out->serverId = 3;
        } else if (arg->operation == COD1_MODEL_RESOURCE_VALIDATE && arg->scene == 104 &&
                   arg->serverId == 3) {
            ++validations;
            if (scenario == 21 && validations == 2)
                ++out->scene;
        } else {
            ++unexpected;
        }
        result = 1;
        break;
    }
    case G_GET_CONFIGSTRING: {
        int index = va_arg(ap,int);
        char *out = va_arg(ap,char *);
        int cap = va_arg(ap,int);
        ++configReads;
        if (!out || cap < sizeof(model) || index != CS_MODELS+1) {
            ++unexpected;
            break;
        }
        strcpy(out,model);
        break;
    }
    case G_SET_CONFIGSTRING: {
        int index = va_arg(ap,int);
        const char *value = va_arg(ap,const char *);
        ++configWrites;
        if (index != CS_MODELS+1 || model[0] || strcmp(value,projectile))
            ++unexpected;
        else
            strcpy(model,value);
        break;
    }
    case G_LOCATE_GAME_DATA:
        ++locate;
        break;
    case G_LINKENTITY:
        ++links;
        control(va_arg(ap,void *),2);
        break;
    case G_UNLINKENTITY:
        ++unlinks;
        control(va_arg(ap,void *),0);
        break;
    case G_COD1_SPATIAL_BOX_SIGHT: {
        const cod1SpatialTraceQuery_t *arg = va_arg(ap,const cod1SpatialTraceQuery_t *);
        int *out = va_arg(ap,int *);
        ++sights;
        if (!arg || !out || arg->contentsMask != 0x0280e091u || arg->passEntity[0] != MAX_CLIENTS+1) {
            ++unexpected;
            break;
        }
        *out = 0;
        result = COD1_SPATIAL_OK;
        break;
    }
    case G_COD1_SPATIAL_BOX_TRACE: {
        const cod1SpatialTraceQuery_t *arg = va_arg(ap,const cod1SpatialTraceQuery_t *);
        trace_t *out = va_arg(ap,trace_t *);
        ++traces;
        if (!arg || !out || arg->contentsMask != 0x0280e091u || arg->passEntity[0] != MAX_CLIENTS+1) {
            ++unexpected;
            break;
        }
        aim = arg->end[0];
        memset(out,0,sizeof(*out));
        out->fraction = 1;
        out->entityNum = ENTITYNUM_NONE;
        result = COD1_SPATIAL_OK;
        break;
    }
    default:
        ++unexpected;
        fprintf(stderr,"unexpected syscall %d in factory case %d\n",command,scenario);
        break;
    }
    va_end(ap);
    return result;
}

int main(int argc, char **argv) {
    char weapons[3][16384];
    int bytes[3], i, variant;
    float result[40];
    HMODULE game;
    dllEntry_t entry;
    probe_t probe;
    FILE *file;

    if (argc != 5)
        return 2;
    for (i = 0; i < 3; ++i) {
        if (fopen_s(&file,argv[i+2],"rb") != 0)
            return 3;
        bytes[i] = (int)fread(weapons[i],1,sizeof(weapons[i]),file);
        fclose(file);
        if (!bytes[i] || bytes[i] == sizeof(weapons[i]))
            return 4;
    }
    game = LoadLibraryA(argv[1]);
    if (!game)
        return 5;
    entry = (dllEntry_t)GetProcAddress(game,"dllEntry");
    probe = (probe_t)GetProcAddress(game,"GrenadeFactoryProbe");
    control = (control_t)GetProcAddress(game,"GrenadeFactoryControl");
    if (!entry || !probe || !control)
        return 6;
    entry(observe);
    for (scenario = 0; scenario <= 25; ++scenario) {
        unexpected = locate = precaches = queries = validations = configReads = configWrites = 0;
        links = unlinks = sights = traces = 0;
        aim = -1;
        model[0] = 0;
        if (scenario == 22)
            strcpy(model,projectile);
        variant = scenario == 4 ? 1 : scenario == 5 ? 2 : 0;
        if (!probe(scenario,weapons[variant],bytes[variant],result) || unexpected) {
            fprintf(stderr,"factory probe %d failed with %d unexpected traps\n",scenario,unexpected);
            return 7;
        }
        printf("%d %d %d %d %d %d %d %d %d %d %d %.9g",scenario,locate,precaches,queries,validations,
            configReads,configWrites,links,unlinks,sights,traces,aim);
        for (i = 0; i < sizeof(result)/sizeof(result[0]); ++i)
            printf(" %.9g",result[i]);
        putchar('\n');
    }
    FreeLibrary(game);
    return 0;
}
