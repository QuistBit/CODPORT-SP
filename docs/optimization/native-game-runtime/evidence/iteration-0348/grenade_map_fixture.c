/* Scope the real map hint storage and handler to controlled entity lifetime. */
#include "g_local.h"
#include "g_cod1_entity_host.h"

static gentity_t hintEntity;
static uint64_t epoch = 5;
static int generation, errors, frees;
static qboolean g_cod1MapEntities = qtrue;
extern level_locals_t level;

uint64_t G_Cod1EntityMapEpoch(void) { return epoch; }
int G_Cod1EntityCapture(const gentity_t *entity, GscEntityRef *out) {
    if (entity != &hintEntity || !hintEntity.inuse)
        return 0;
    out->epoch = epoch;
    out->slot = 27;
    out->generation = generation;
    return 1;
}
int G_Cod1EntitySameAllocation(const GscEntityRef *ref) {
    return ref->epoch == epoch && ref->slot == 27 && ref->generation == (unsigned)generation &&
           hintEntity.inuse;
}
void G_FreeEntity(gentity_t *entity) {
    if (entity != &hintEntity || !entity->inuse)
        abort();
    memset(entity,0,sizeof(*entity));
    ++frees;
}
void QDECL G_Error(const char *fmt,...) {
    ++errors;
}

#include "g_cod1_grenade_hints.inc"
#include "spawn_grenade_dispatch.inc"

void MapHintsBegin(void) {
    level.spawning = qtrue;
    Cod1GrenadeHintsBegin();
}
int MapHintSpawn(const vec3_t origin) {
    hintEntity.classname = "info_grenade_hint";
    hintEntity.inuse = qtrue;
    ++generation;
    VectorCopy(origin,hintEntity.r.currentOrigin);
    if (!spawnGrenadeClass(&hintEntity))
        return 0;
    return !hintEntity.inuse;
}
void MapHintsFinish(void) {
    Cod1GrenadeHintsFinish();
    level.spawning = qfalse;
}
int MapHintsLifecycleTest(void) {
    cod1GrenadeHintView_t previous, view;
    vec3_t origin = {7,8,9}, out;
    int i, pass;
    MapHintsBegin();
    if (G_Cod1GrenadeHintView(&view))
        return 0;
    for (i = 0; i < COD1_GRENADE_HINT_CAPACITY; ++i) {
        origin[0] = (float)i;
        if (!MapHintSpawn(origin))
            return 0;
    }
    if (MapHintSpawn(origin) || errors != 1 || frees != COD1_GRENADE_HINT_CAPACITY)
        return 0;
    MapHintsFinish();
    if (!G_Cod1GrenadeHintView(&previous) || previous.count != COD1_GRENADE_HINT_CAPACITY ||
        !G_Cod1GrenadeHintRead(&previous,127,out) || out[0] != 127 ||
        G_Cod1GrenadeHintRead(&previous,128,out))
        return 0;
    ++epoch;
    pass = !G_Cod1GrenadeHintView(&view) && !G_Cod1GrenadeHintRead(&previous,127,out);
    MapHintsBegin();
    MapHintsFinish();
    return pass && G_Cod1GrenadeHintView(&view) && !view.count &&
           !G_Cod1GrenadeHintRead(&previous,0,out);
}
