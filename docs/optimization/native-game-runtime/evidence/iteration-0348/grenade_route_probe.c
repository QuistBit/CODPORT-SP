/* GAME -> native VM -> real SERVER sight and controlled collision responses. */
#include <stdio.h>
#include <float.h>
#include "server.h"
#include "vm_local.h"
int trap_Cod1SpatialBoxSight(const cod1SpatialTraceQuery_t *, int *);
int trap_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t *, trace_t *);
#include "gsc_host/g_cod1_actor_grenade_arc.h"
#include "server_sight_sections.inc"
int SV_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t *, trace_t *);
#include "paired_box_sight_sections.inc"

#define SHOOTER 19
server_t sv;
vec3_t vec3_origin;
vm_t *gvm, *currentVM;
static vm_t primaryVM, otherVM;
static sharedEntity_t entities[32];
static int emit, requests, callsToBlock, expireAfter, worldTeamValue, terminalSlot, worldTeamReads;
static float terminalFraction;

sharedEntity_t *SV_GentityNum(int slot) { return entities + slot; }
sharedEntity_t *SV_GEntityForSvEntity(svEntity_t *entry) {
    return entities + (entry - sv.svEntities);
}
qboolean CM_HasV59(void) { return qtrue; }
int CM_NumInlineModels(void) { return 1; }
qboolean CM_Cod1PathNativeSight(const vec3_t a, const vec3_t b, const vec3_t lo,
 const vec3_t hi, const vec3_t origin, int model, unsigned mask, int *out) { return qfalse; }

static void capture(const char *kind, const vec3_t a, const vec3_t b, const vec3_t lo,
 const vec3_t hi, int result) {
    int i;
    ++requests;
    if (!emit)
        return;
    printf("%s %d",kind,result);
    for (i = 0; i < 3; ++i) printf(" %.9g",a[i]);
    for (i = 0; i < 3; ++i) printf(" %.9g",b[i]);
    for (i = 0; i < 3; ++i) printf(" %.9g",lo[i]);
    for (i = 0; i < 3; ++i) printf(" %.9g",hi[i]);
    putchar('\n');
}

qboolean CM_Cod1BoxSight(const vec3_t a, const vec3_t b, const vec3_t lo, const vec3_t hi,
 const vec3_t origin, const vec3_t angles, int model, unsigned mask, int *out) {
    if (mask != COD1_ACTOR_GRENADE_MASK || model || angles || !VectorCompare(origin,vec3_origin))
        return qfalse;
    *out = (requests+1 == callsToBlock || (callsToBlock < 0 && requests+1 <= -callsToBlock)) ? 23 : 0;
    capture("sight",a,b,lo,hi,*out);
    return qtrue;
}
int SV_Cod1SpatialBoxTrace(const cod1SpatialTraceQuery_t *query, trace_t *out) {
    if (query->version != COD1_SPATIAL_VERSION || query->bytes != sizeof(*query) ||
        query->contentsMask != COD1_ACTOR_GRENADE_MASK || query->passEntity[0] != SHOOTER ||
        query->passEntity[1] != ENTITYNUM_NONE)
        return COD1_SPATIAL_UNAVAILABLE;
    memset(out,0,sizeof(*out));
    out->fraction = terminalFraction;
    out->entityNum = terminalSlot == 2046 ? ENTITYNUM_WORLD
                   : terminalSlot == 2047 ? ENTITYNUM_NONE : terminalSlot;
    capture("box",query->start,query->end,query->mins,query->maxs,terminalSlot);
    return COD1_SPATIAL_OK;
}

#include "sv_cod1_path_world_sight.inc"

static int ownerCurrent(void *context) {
    return !expireAfter || requests < expireAfter;
}
static int readWorldTeam(void *context, int *team) {
    ++worldTeamReads;
    if (worldTeamValue < 0)
        return 0;
    *team = worldTeamValue;
    return 1;
}
static int QDECL nativeMain(int command, ...) { return 0; }
void dllEntry(int (QDECL *syscallptr)(int, ...));

static int test_pair(void) {
    cod1SpatialTraceQuery_t q = {0};
    int out = 999;
    q.version = COD1_SPATIAL_VERSION;
    q.bytes = sizeof(q);
    q.contentsMask = COD1_ACTOR_GRENADE_MASK;
    q.passEntity[0] = SHOOTER;
    q.passEntity[1] = ENTITYNUM_NONE;
    VectorSet(q.mins, -1,-1,-1);
    VectorSet(q.maxs, 1,1,1);
    q.end[2] = 10;
    if (trap_Cod1SpatialBoxSight(&q,&out) != COD1_SPATIAL_OK || out)
        return 0;
    currentVM = &otherVM;
    out = 999;
    if (trap_Cod1SpatialBoxSight(&q,&out) != COD1_SPATIAL_UNAVAILABLE || out != 999)
        return 0;
    currentVM = &primaryVM;
    primaryVM.dllHandle = NULL;
    if (trap_Cod1SpatialBoxSight(&q,&out) != COD1_SPATIAL_UNAVAILABLE || out != 999)
        return 0;
    primaryVM.dllHandle = &primaryVM;
    if (trap_Cod1SpatialBoxSight(&q,(int *)&q) != COD1_SPATIAL_INVALID || q.version != COD1_SPATIAL_VERSION)
        return 0;
    q.passEntity[1] = 99999;
    if (trap_Cod1SpatialBoxSight(&q,&out) != COD1_SPATIAL_INVALID || out != 999)
        return 0;
    q.passEntity[1] = 3;
    callsToBlock = requests + 1;
    if (trap_Cod1SpatialBoxSight(&q,&out) != COD1_SPATIAL_OK || out != 23)
        return 0;
    callsToBlock = 0;
    sv_worldSectors[0].entities = sv.svEntities + 3;
    entities[3].r.linked = qtrue;
    entities[3].r.contents = COD1_ACTOR_GRENADE_MASK;
    VectorSet(entities[3].r.mins, -1,-1,-1);
    VectorSet(entities[3].r.maxs, 1,1,1);
    q.passEntity[1] = ENTITYNUM_NONE;
    if (trap_Cod1SpatialBoxSight(&q,&out) != COD1_SPATIAL_OK || out != -1)
        return 0;
    q.passEntity[1] = 3;
    if (trap_Cod1SpatialBoxSight(&q,&out) != COD1_SPATIAL_OK || out != 0)
        return 0;
    sv_worldSectors[0].entities = NULL;
    return pairedGameABI(GAME_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t)) == 78 &&
           pairedGameABI(GAME_COD1_STATE_ABI,sizeof(playerState_t)-4,sizeof(usercmd_t)) == -1 &&
           pairedGameABI(GAME_COD1_STATE_ABI,sizeof(playerState_t),sizeof(usercmd_t)-4) == -1 &&
           COD1_STATE_PROTOCOL == 58 && G_COD1_PATH_WORLD_SIGHT == 1030;
}

void MapHintsBegin(void);
int MapHintSpawn(const vec3_t origin);
void MapHintsFinish(void);
int MapHintsLifecycleTest(void);

static int readHints(int count) {
    int i;
    MapHintsBegin();
    for (i = 0; i < count; ++i) {
        vec3_t hint;
        if (scanf_s("%f %f %f", hint, hint+1, hint+2) != 3 || !MapHintSpawn(hint))
            return 0;
    }
    MapHintsFinish();
    return 1;
}

int main(int argc, char **argv) {
    vec3_t start, target;
    float gravity;
    int mode, i, hintCount;
    cod1ActorArcOwner_t owner = {SHOOTER, 1, ownerCurrent, readWorldTeam, NULL};

    sv.gentities = entities;
    sv.gentitySize = sizeof(*entities);
    sv.num_entities = sizeof(entities) / sizeof(*entities);
    sv_numworldSectors = 1;
    sv_worldSectors[0].axis = -1;
    for (i = 0; i < sv.num_entities; ++i) {
        entities[i].s.number = i;
        entities[i].r.ownerNum = ENTITYNUM_NONE;
    }
    primaryVM.dllHandle = &primaryVM;
    primaryVM.entryPoint = nativeMain;
    primaryVM.systemCall = pairedDispatch;
    otherVM = primaryVM;
    gvm = currentVM = &primaryVM;
    dllEntry(VM_DllSyscall);
    if (!test_pair() || !MapHintsLifecycleTest())
        return 2;
    emit = 1;
    if (argc == 2 && !strcmp(argv[1],"--launch")) {
        vec3_t pos, dest, offsets, launch, aim;
#if defined(_MSC_VER) && defined(_M_IX86)
        unsigned short nearest = 0x027f;
        __asm fldcw nearest
#endif
        while (scanf_s("%f %f %f %f %f %f %f %f %f", pos,pos+1,pos+2,dest,dest+1,dest+2,
                       offsets,offsets+1,offsets+2) == 9) {
            C1AG_Launch(pos,dest,offsets,launch,aim);
            printf("%.9g %.9g %.9g %.9g %.9g %.9g\n",launch[0],launch[1],launch[2],aim[0],aim[1],aim[2]);
        }
        return 0;
    }
    if (argc == 2 && !strcmp(argv[1],"--map")) {
        cod1GrenadeHintView_t read;
        if (scanf_s("%d",&hintCount) != 1 || !readHints(hintCount) || !G_Cod1GrenadeHintView(&read))
            return 3;
        for (i = 0; i < hintCount; ++i) {
            vec3_t hint;
            if (!G_Cod1GrenadeHintRead(&read,i,hint))
                return 3;
            printf("%.9g %.9g %.9g\n",hint[0],hint[1],hint[2]);
        }
        return read.count == (unsigned)hintCount ? 0 : 3;
    }

    while (scanf_s("%d %f %f %f %f %f %f %f %d %f %d %d %d %d", &mode,
        start,start+1,start+2,target,target+1,target+2,&gravity,&callsToBlock,
        &terminalFraction,&terminalSlot,&worldTeamValue,&expireAfter,&hintCount) == 14) {
        cod1ActorArcResult_t status;
        cod1ActorArcPreparation_t prepared;
        VectorSet(prepared.velocity, -11,-22,-33);
        prepared.hasVelocity = -1;
        if (!readHints(hintCount)) return 3;
        requests = worldTeamReads = 0;
        status = C1AG_Prepare(&owner,(cod1ActorArcMode_t)mode,start,target,gravity,&prepared);
        printf("result %d %.9g %.9g %.9g %d %d\n",status,prepared.velocity[0],prepared.velocity[1],prepared.velocity[2],worldTeamReads,prepared.hasVelocity);
    }
    return 0;
}
