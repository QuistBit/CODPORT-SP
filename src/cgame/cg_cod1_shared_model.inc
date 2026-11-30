/* A render submission from an older pose provider can use the same retained
 * composition, even when that provider has different clock inputs. The v1
 * renderer skins the base and attaches the other models itself. */
typedef struct {
    c1spRead_t read;
    int handle, version, result;
    unsigned bones;
} cgspModelBinding_t;

static cgspModelBinding_t cgspModelBindings[MAX_GENTITIES];
static struct {
    unsigned checked[4], submissions[4], missing, mismatches;
} cgspModels;

static int CGSP_MatchesComposition(const c1spModels_t *models,
                                   const cod1TurretActorResourceState_t *definition,
                                   unsigned submittedBones, int baseOnly) {
    unsigned i;
    if (!models->topology || !models->count || models->count > C1SP_MODEL_LIMIT ||
        models->count != (unsigned)definition->partCount ||
        submittedBones != (baseOnly ? models->baseBones : models->bones)) return 0;
    for (i = 0; i < models->count; ++i) {
        const char *path = models->models[i].model;
        if (strncmp(path, "xmodel/", 7) || strcmp(path+7, definition->model[i]) ||
            strcmp(models->models[i].tag, definition->tag[i])) return 0;
    }
    return 1;
}

static void CGSP_SubmittedModel(const snapshot_t *snap, const entityState_t *actor,
                                const cod1TurretActorResourceState_t *definition, int handle, unsigned bones) {
    c1spRead_t read = {0};
    cgspModelBinding_t *bound;
    c1spModels_t models;
    int side, version = actor->cod1TurretActorVersion;
    if (version < 1 || version > 3 || (unsigned)actor->number >= MAX_GENTITIES) return;
    if (snap == &cg.activeSnapshots[0]) side = 0;
    else if (snap == &cg.activeSnapshots[1]) side = 1;
    else return;

    read.abi = C1SP_ABI;
    read.session = cg.sharedDObjSnapshot[side].session;
    read.message = cg.sharedDObjSnapshot[side].message;
    read.time = snap->serverTime;
    read.slot = (unsigned)actor->number;
    read.epoch = ((uint64_t)(uint32_t)actor->cod1TurretEpochHi << 32) | (uint32_t)actor->cod1TurretEpochLo;
    read.generation = actor->cod1TurretActorGeneration;
    read.actorTick = actor->cod1TurretActorTick;
    bound = cgspModelBindings + read.slot;
    if (bound->handle != handle || bound->version != version || bound->bones != bones ||
        bound->read.session != read.session || bound->read.message != read.message ||
        bound->read.time != read.time || bound->read.epoch != read.epoch ||
        bound->read.generation != read.generation || bound->read.actorTick != read.actorTick) {
        bound->read = read;
        bound->handle = handle;
        bound->version = version;
        bound->bones = bones;
        bound->result = 0;
        if (!read.session || !trap_C1SP_Model(&read, &models)) {
            ++cgspModels.missing;
        } else if (!CGSP_MatchesComposition(&models, definition, bones, version == COD1_TURRET_ACTOR_WIRE_VERSION)) {
            ++cgspModels.mismatches;
        } else {
            bound->result = 1;
            ++cgspModels.checked[version];
        }
    }
    if (bound->result) ++cgspModels.submissions[version];
}

static void CGSP_LogModels(const char *reason) {
    CG_Printf("[shared models] map=%s reason=%s message=%d checked1=%u checked2=%u checked3=%u "
              "submitted1=%u submitted2=%u submitted3=%u missing=%u mismatch=%u\n",
        cgs.mapname, reason, cgs.processedSnapshotNum, cgspModels.checked[1], cgspModels.checked[2],
        cgspModels.checked[3], cgspModels.submissions[1], cgspModels.submissions[2], cgspModels.submissions[3],
        cgspModels.missing, cgspModels.mismatches);
}
static void CGSP_ResetModels(void) {
    memset(cgspModelBindings, 0, sizeof(cgspModelBindings));
    memset(&cgspModels, 0, sizeof(cgspModels));
}
