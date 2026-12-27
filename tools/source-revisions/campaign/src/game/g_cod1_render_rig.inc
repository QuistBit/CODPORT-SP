/* Include after g_cod1_render_actor.inc. The same decoded XAnim drives
 * GAME's model-space tags and the CGAME body sampled at the snapshot. */
#include "bg_cod1_render_rig.h"
#include "../qcommon/cod1_vehicle_bone14.h"
#include "../qcommon/cod1_animation_start_pose14.h"

typedef struct {
    GscEntityRef owner;
    int config, modelIndex;
} grtRigOwner_t;

static grtRigOwner_t grtRigOwners[MAX_GENTITIES];
static c1rig14Resource_t grtRigClips[MAX_COD1_ACTOR_CONFIGS];
static c1rig14Resource_t grtRigBind[MAX_MODELS];

static void G_RenderTestRigsReset(void) {
    unsigned i;
    for (i = 0; i < MAX_COD1_ACTOR_CONFIGS; ++i) C1RIG14_Free(grtRigClips + i);
    for (i = 0; i < MAX_MODELS; ++i) C1RIG14_Free(grtRigBind + i);
    memset(grtRigOwners, 0, sizeof(grtRigOwners));
}

static int GRT_RigOwner(const grtRigOwner_t *active, const GscEntityRef *owner, int index) {
    return active->owner.epoch == owner->epoch && active->owner.generation == owner->generation &&
           active->owner.slot == owner->slot && active->modelIndex == index &&
           C1TAW_ConfigValid(active->config);
}

static int G_RenderTestRig(gentity_t *ent, const char *model, const char *anim, int elapsed, int reset) {
    char text[C1RIG14_TEXT], primary[MAX_QPATH];
    GscEntityRef owner;
    grtRigOwner_t *active;
    c1rig14Resource_t staged = {0}, *resource = NULL;
    entityState_t before, wire;
    int tick = level.time, config, ok = 0;
    unsigned i;
    if (elapsed < 0 || tick < 0 || !C1RIG14_Text(model, anim, text) ||
        !G_Cod1EntityCapture(ent, &owner) || ent->client) return 0;
    before = ent->s;
    active = grtRigOwners + owner.slot;
    if ((!reset && !GRT_RigOwner(active, &owner, before.modelindex)) ||
        !C1RIG14_Primary(model, primary) || !GRT_Model(before.modelindex, primary) || !GRT_Current(&owner, tick)) return 0;
    if (reset) {
        for (i = 0; i < MAX_COD1_ACTOR_CONFIGS; ++i) {
            if (!strcmp(model, C1RIG14_Model(grtRigClips + i)) && !strcmp(anim, grtRigClips[i].anim)) break;
        }
        if (i == MAX_COD1_ACTOR_CONFIGS && !C1RIG14_Load(&staged, model, anim, GRT_Read)) return 0;
    }
    config = GRT_Config(&owner, tick, text, reset ? 0 : active->config);
    if (!config) goto done;
    resource = grtRigClips + C1RIG14_Index(config);
    if ((!resource->skeleton && !staged.skeleton) ||
        (resource->skeleton && (strcmp(C1RIG14_Model(resource), model) || strcmp(resource->anim, anim)))) goto done;
    wire = before;
    wire.eType = ET_GENERAL;
    wire.frame = 0;
    wire.density = COD1_SCRIPT_MODEL_NET_MARKER;
    wire.angles2[0] = wire.angles2[1] = wire.angles2[2] = 1;
    wire.effect1Time = C1RIG14_MARKER;
    wire.effect2Time = (int)owner.generation;
    wire.effect3Time = (int)(uint32_t)owner.epoch;
    wire.cod1TurretEpochHi = (int)(owner.epoch >> 32);
    wire.cod1TurretVersion = wire.cod1TurretActorVersion = 0;
    wire.cod1TurretActorConfig = config;
    wire.time = elapsed;
    wire.time2 = tick;
    if (!C1RIG14_Valid(&wire, tick) || !GRT_Current(&owner, tick) ||
        memcmp(&before, &ent->s, sizeof(before))) goto done;
    if (!resource->skeleton) {
        *resource = staged;
        memset(&staged, 0, sizeof(staged));
    }
    active->owner = owner;
    active->config = config;
    active->modelIndex = wire.modelindex;
    ent->s = wire;
    ok = 1;
done:
    C1RIG14_Free(&staged);
    return ok;
}

/* Same time-zero queries as GetStartOrigin and GetStartAngles. Keep the
 * root separate from bone skinning and apply it once, before LinkTo. */
static int GRT_RigStart(const GscEntityRef *owner, const float anchor[3], const float angles[3],
                        float origin[3], float facing[3]) {
    const entityState_t *s;
    const grtRigOwner_t *active;
    const c1rig14Resource_t *r;
    vec3_t position, rotation;
    if (!G_Cod1EntitySameAllocation(owner)) return 0;
    s = &g_entities[owner->slot].s;
    active = grtRigOwners + owner->slot;
    if (!C1RIG14_Valid(s, level.time) || !GRT_RigOwner(active, owner, s->modelindex) ||
        active->config != s->cod1TurretActorConfig || s->time2 != level.time ||
        (uint32_t)s->effect2Time != owner->generation || (uint32_t)s->effect3Time != (uint32_t)owner->epoch ||
        (uint32_t)s->cod1TurretEpochHi != (uint32_t)(owner->epoch >> 32)) return 0;
    r = grtRigClips + C1RIG14_Index(active->config);
    if (!r->fixedRoot || !r->clip || !r->skeleton ||
        !C1ASP14_Query(1, anchor, angles, r->start.q2, r->start.translation, position) ||
        !C1ASP14_Query(2, anchor, angles, r->start.q2, r->start.translation, rotation)) return 0;
    VectorCopy(position, origin);
    VectorCopy(rotation, facing);
    return 1;
}

/* Static attachments can also query a normal vehicle. Apply the same
 * pitch/roll, turret yaw and barrel pitch as CG_VehicleBodySubmit. */
static int GRT_BindPose(const entityState_t *s, const GscEntityRef *owner, int tick,
                        c1rig14Resource_t **resource, c1aw14Pose_t *pose) {
    char path[1024];
    c1ab14Accumulator_t local[128] = {0};
    c1rig14Resource_t *r;
    unsigned i;
    int vehicle = s->density == COD1_VEHICLE_NET_MARKER;
    if (s->modelindex <= 0 || s->modelindex >= MAX_MODELS || s->eType != ET_GENERAL ||
        s->cod1TurretVersion || s->cod1TurretActorVersion || s->frame ||
        s->angles2[0] != 1 || s->angles2[1] != 1 || s->angles2[2] != 1) return 0;
    if (vehicle) {
        if (s->origin2[1] || s->cod1TurretAngles[2] || (uint32_t)s->effect2Time != owner->generation ||
            (uint32_t)s->effect3Time != (uint32_t)owner->epoch ||
            (uint32_t)s->effect1Time != (uint32_t)(owner->epoch >> 32)) return 0;
    } else if (s->density != COD1_SCRIPT_MODEL_NET_MARKER || s->effect1Time) return 0;
    trap_GetConfigstring(CS_MODELS + s->modelindex, path, sizeof(path));
    if (!GRT_Current(owner, tick) || strncmp(path, "xmodel/", 7)) return 0;
    r = grtRigBind + s->modelindex;
    if (!r->skeleton || strcmp(r->model, path + 7)) {
        c1rig14Resource_t staged = {0};
        if (!C1RIG14_Load(&staged, path + 7, "", GRT_Read)) return 0;
        if (!GRT_Current(owner, tick)) {
            C1RIG14_Free(&staged);
            return 0;
        }
        C1RIG14_Free(r);
        *r = staged;
    }
    if (vehicle) {
        for (i = 0; i < r->skeleton->source.boneCount; ++i) {
            const char *name = r->skeleton->source.boneName[i];
            if ((!Q_stricmp(name, "tag_body") && !C1VB14_Body(s->origin2, local + i)) ||
                (!Q_stricmp(name, "tag_turret") && !C1VB14_Turret(s->cod1TurretAngles, local + i)) ||
                (!Q_stricmp(name, "tag_barrel") && !C1VB14_Barrel(s->cod1TurretAngles, local + i))) return 0;
        }
    }
    *resource = r;
    return C1AW14_Build(r->skeleton, local, r->skeleton->source.boneCount, pose);
}

static int G_RenderTestRigTag(const gentity_t *parent, const char *name,
                              vec3_t localOrigin, vec3_t localAngles) {
    int tick = level.time;
    GscEntityRef owner;
    c1rig14Resource_t *r = NULL;
    c1aw14Pose_t pose;
    entityState_t s;
    unsigned i, k;
    vec3_t axis[3];
    if (!name || !*name || !localOrigin || !localAngles ||
        !G_Cod1EntityCapture(parent, &owner) || parent->client) return 0;
    s = parent->s;
    if (s.density == COD1_SCRIPT_MODEL_NET_MARKER && s.effect1Time == C1RIG14_MARKER) {
        grtRigOwner_t *active = grtRigOwners + owner.slot;
        char text[C1RIG14_TEXT];
        if (!C1RIG14_Valid(&s, tick) || !GRT_RigOwner(active, &owner, s.modelindex) ||
            active->config != s.cod1TurretActorConfig ||
            (uint32_t)s.effect2Time != owner.generation || (uint32_t)s.effect3Time != (uint32_t)owner.epoch ||
            (uint32_t)s.cod1TurretEpochHi != (uint32_t)(owner.epoch >> 32)) return 0;
        r = grtRigClips + C1RIG14_Index(active->config);
        if (!C1RIG14_Text(C1RIG14_Model(r), r->anim, text) || !GRT_Model(s.modelindex, r->model) ||
            !GRT_Config(&owner, tick, text, active->config) || !C1RIG14_Sample(r, s.time, &pose)) return 0;
    } else if (!GRT_BindPose(&s, &owner, tick, &r, &pose)) return 0;
    if (!GRT_Current(&owner, tick) || memcmp(&s, &parent->s, sizeof(s))) return 0;
    if (r->dobj) {
        int bone = C1AT14_Find(r->dobj->assembly, name);
        if (bone < 0 || (unsigned)bone >= pose.bones) return 0;
        i = (unsigned)bone;
    } else {
        for (i = 0; i < pose.bones; ++i) if (!Q_stricmp(name, r->skeleton->source.boneName[i])) break;
    }
    if (i == pose.bones) return 0;
    for (k = 0; k < 3; ++k) memcpy(axis[k], pose.matrix[i] + 4 * k, sizeof(vec3_t));
    AxisToAngles(axis, localAngles);
    memcpy(localOrigin, pose.matrix[i] + 12, sizeof(vec3_t));
    return 1;
}
