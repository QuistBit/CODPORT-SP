/* Animated script_model with a published XAnim. Unmarked objects keep their
 * regular route. A rejected marked sample cannot turn into a static success. */
#include "../game/bg_cod1_render_rig.h"

typedef struct {
    c1rig14Resource_t source;
    qhandle_t handle;
} cgrRig_t;

static cgrRig_t cgrRigs[MAX_COD1_ACTOR_CONFIGS];
static unsigned cgrRevision;

static void CG_RenderTestRigsReset(void) {
    unsigned i;
    ++cgrRevision;
    for (i = 0; i < MAX_COD1_ACTOR_CONFIGS; ++i) {
        C1RIG14_Free(&cgrRigs[i].source);
        cgrRigs[i].handle = 0;
    }
}

static void *CGR_Read(const char *folder, const char *name, size_t *size) {
    char path[128];
    int n = snprintf(path, sizeof(path), "%s/%s", folder, name);
    void *bytes;
    if (n <= 0 || n >= (int)sizeof(path)) return NULL;
    bytes = CGTA_Read(path, &n);
    if (bytes) *size = (size_t)n;
    return bytes;
}

static int CGR_Config(const entityState_t *s, char model[MAX_QPATH], char anim[MAX_QPATH]) {
    const char *path = CG_ConfigString(CS_MODELS + s->modelindex);
    const char *text, *sep;
    if (!path || strncmp(path, "xmodel/", 7) || !C1RIG14_Name(path + 7)) return 0;
    strcpy(model, path + 7);
    text = CG_ConfigString(s->cod1TurretActorConfig);
    if (!text || strncmp(text, "c1rig1|", 7)) return 0;
    sep = strchr(text + 7, '|');
    if (!sep || (size_t)(sep - text - 7) != strlen(model) ||
        Q_stricmpn(model, text + 7, (int)strlen(model)) || !C1RIG14_Name(sep + 1)) return 0;
    strcpy(anim, sep + 1);
    return 1;
}

static cgrRig_t *CGR_Resource(const centity_t *cent, const entityState_t *s, const char **stage) {
    unsigned revision = cgrRevision;
    char model[MAX_QPATH], anim[MAX_QPATH];
    cgrRig_t *slot = cgrRigs + C1RIG14_Index(s->cod1TurretActorConfig);
    cgrRig_t staged = {0};
    cod1TurretActorResourceState_t def = {0};
    *stage = "rig_config";
    if (!CGR_Config(s, model, anim)) return NULL;
    if (slot->handle) {
        return !strcmp(model, slot->source.model) && !strcmp(anim, slot->source.anim) ? slot : NULL;
    }
    *stage = "rig_decode";
    if (!C1RIG14_Load(&staged.source, model, anim, CGR_Read)) return NULL;
    if (revision != cgrRevision || memcmp(s, &cent->currentState, sizeof(*s))) goto failed;
    *stage = "rig_register";
    def.version = COD1_TURRET_ACTOR_RESOURCE_VERSION;
    def.size = sizeof(def);
    def.partCount = 1;
    strcpy(def.model[0], model);
    staged.handle = trap_R_RegisterCod1TurretActor(&def);
    if (!staged.handle || revision != cgrRevision || slot->handle ||
        memcmp(s, &cent->currentState, sizeof(*s)) || !CGR_Config(s, model, anim) ||
        strcmp(model, staged.source.model) || strcmp(anim, staged.source.anim)) goto failed;
    *slot = staged;
    return slot;
failed:
    C1RIG14_Free(&staged.source);
    return NULL;
}

static int CGR_Elapsed(const centity_t *cent, const entityState_t *s) {
    const entityState_t *b = &cent->nextState;
    if (cent->interpolate && cg.nextSnap && cg.nextSnap->serverTime > cg.snap->serverTime &&
        C1RIG14_Valid(b, cg.nextSnap->serverTime) && b->time2 > s->time2 &&
        b->number == s->number && b->modelindex == s->modelindex &&
        b->effect2Time == s->effect2Time && b->effect3Time == s->effect3Time &&
        b->cod1TurretEpochHi == s->cod1TurretEpochHi &&
        b->cod1TurretActorConfig == s->cod1TurretActorConfig &&
        !((b->eFlags ^ s->eFlags) & EF_TELEPORT_BIT) &&
        b->time >= s->time && b->time - s->time == b->time2 - s->time2 &&
        cg.frameInterpolation >= 0 && cg.frameInterpolation <= 1) {
        return s->time + (int)((double)(b->time - s->time) * cg.frameInterpolation);
    }
    return s->time;
}

static int CG_RenderTestRig(centity_t *cent) {
    const char *stage = "rig_wire";
    entityState_t s;
    cgrRig_t *r;
    c1aw14Pose_t pose;
    cod1TurretActorRenderState_t state = {0};
    unsigned i, k;
    int accepted = 0;
    if (!cent || cent->currentState.density != COD1_SCRIPT_MODEL_NET_MARKER ||
        cent->currentState.effect1Time != C1RIG14_MARKER) return 0;
    s = cent->currentState;
    if (!cg.snap || !cgs.cod1MapEntities || (s.eFlags & EF_NODRAW) ||
        !C1RIG14_Valid(&s, cg.snap->serverTime)) goto done;
    r = CGR_Resource(cent, &s, &stage);
    if (!r || !cg.snap) goto done;
    stage = "rig_pose";
    state.hModel = r->handle;
    if (!C1RIG14_Sample(&r->source, CGR_Elapsed(cent, &s), &pose)) goto done;
    state.version = COD1_TURRET_ACTOR_RENDER_GENERIC_VERSION;
    state.size = sizeof(state);
    state.ownerNum = s.number;
    state.generation = s.effect2Time;
    state.epochHi = s.cod1TurretEpochHi;
    state.epochLo = s.effect3Time;
    state.sampleTick = cg.snap->serverTime;
    state.boneCount = pose.bones;
    VectorCopy(cent->lerpOrigin, state.origin);
    VectorCopy(cent->lerpAngles, state.baseAngles);
    for (i = 0; i < pose.bones; ++i) {
        double norm = 0;
        for (k = 0; k < 4; ++k) norm += (double)pose.q[i][k] * pose.q[i][k];
        if (!(norm > 1e-12 && norm < 1e15)) goto done;
        norm = sqrt(norm);
        for (k = 0; k < 4; ++k) state.q[i][k] = (float)(pose.q[i][k] / norm);
        memcpy(state.p[i], pose.matrix[i] + 12, 12);
    }
    stage = "rig";
    accepted = trap_R_AddCod1TurretActorToScene(&state) == 1;
done:
    if (cg_renderTestActive) CG_RenderTestObserved(cent, stage, state.hModel, accepted);
    return 1;
}
