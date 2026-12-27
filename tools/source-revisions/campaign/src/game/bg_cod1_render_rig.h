/* Single XModel rig carried in the existing script_model snapshot.
 * Identity and time belong to the entity. Only immutable source data and
 * the clip-to-skeleton map may be shared across different owners. */
#ifndef BG_COD1_RENDER_RIG_H
#define BG_COD1_RENDER_RIG_H
#include "bg_cod1_script_entity.h"
#include "bg_cod1_turret_actor_wire.h"
#include "../qcommon/cod1_actor_world14.h"

#define C1RIG14_MARKER 0x52494731
#define C1RIG14_TEXT (8 + MAX_QPATH * 2)
typedef struct {
    char model[MAX_QPATH], anim[MAX_QPATH];
    c1aw14Skeleton_t *skeleton;
    c1ab14Clip_t *clip;
    unsigned char map[128];
} c1rig14Resource_t;

typedef void *(*c1rig14Read_t)(const char *, const char *, size_t *);

static int C1RIG14_Name(const char *s) {
    unsigned i;
    if (!s || !*s) return 0;
    for (i = 0; i < MAX_QPATH && s[i]; ++i) {
        unsigned char c = (unsigned char)s[i];
        if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
            (c >= '0' && c <= '9') || c == '_' || c == '-') continue;
        return 0;
    }
    return i < MAX_QPATH;
}

static int C1RIG14_Text(const char *model, const char *anim, char text[C1RIG14_TEXT]) {
    int length;
    if (!C1RIG14_Name(model) || !C1RIG14_Name(anim)) return 0;
    length = snprintf(text, C1RIG14_TEXT, "c1rig1|%s|%s", model, anim);
    return length > 0 && length < C1RIG14_TEXT;
}

static int C1RIG14_Valid(const entityState_t *s, int now) {
    return s && s->number >= 0 && s->number < MAX_GENTITIES &&
           s->eType == ET_GENERAL && s->density == COD1_SCRIPT_MODEL_NET_MARKER &&
           s->modelindex > 0 && s->modelindex < MAX_MODELS && !s->frame &&
           s->effect1Time == C1RIG14_MARKER && s->effect2Time &&
           (s->cod1TurretEpochHi | s->effect3Time) &&
           !s->cod1TurretVersion && !s->cod1TurretActorVersion &&
           s->time >= 0 && s->time2 >= 0 && s->time2 <= now &&
           C1TAW_ConfigValid(s->cod1TurretActorConfig) &&
           s->angles2[0] == 1 && s->angles2[1] == 1 && s->angles2[2] == 1;
}

/* Inverse of C1TAW_ConfigIndex for a validated ordinary slot. */
static unsigned C1RIG14_Index(int config) {
    if (config >= CS_COD1_TURRET_ACTORS) return (unsigned)(config - CS_COD1_TURRET_ACTORS);
    return MAX_COD1_TURRET_ACTORS + (unsigned)(config - CS_COD1_ACTOR_EXTRA);
}

static void C1RIG14_Free(c1rig14Resource_t *r) {
    C1AB14_Free(r->clip);
    C1AW14_Free(r->skeleton);
    memset(r, 0, sizeof(*r));
}

/* An empty clip is permitted only for an explicit bind-space tag query.
 * Both the publisher and the snapshot parser require a named XAnim. */
static int C1RIG14_Load(c1rig14Resource_t *out, const char *model, const char *anim,
                        c1rig14Read_t read) {
    c1rig14Resource_t r = {0};
    c1mrModelHeader_t header;
    size_t n;
    void *raw;
    if (!C1RIG14_Name(model) || !anim || (*anim && !C1RIG14_Name(anim))) return 0;
    raw = read("xmodel", model, &n);
    if (!raw || !C1MR_DecodeModel(raw, n, &header) || !C1TAW_Name(header.lodName[0])) goto failed;
    free(raw);
    raw = read("xmodelparts", header.lodName[0], &n);
    if (!raw || !C1AW14_Decode(raw, n, &r.skeleton)) goto failed;
    if (*anim) {
        free(raw);
        raw = read("xanim", anim, &n);
        if (!raw || !C1AB14_Decode(raw, n, &r.clip) || !r.clip->fps ||
            !C1AW14_Map(r.skeleton, r.clip, r.map)) goto failed;
    }
    free(raw);
    strcpy(r.model, model);
    strcpy(r.anim, anim);
    *out = r;
    return 1;
failed:
    free(raw);
    C1RIG14_Free(&r);
    return 0;
}

static int C1RIG14_Sample(const c1rig14Resource_t *r, int elapsed, c1aw14Pose_t *pose) {
    c1ab14Accumulator_t local[128] = {0}, mapped[128] = {0};
    const c1ab14Clip_t *clip = r->clip;
    uint64_t time, span;
    unsigned i;
    float phase;
    if (!clip || !r->skeleton || elapsed < 0) return 0;
    time = (uint64_t)elapsed * clip->fps;
    span = (uint64_t)clip->intervals * 1000;
    if (span && (clip->flags & 1u)) time %= span;
    if (time > span) time = span;
    phase = span ? (float)((double)time / span) : 0;
    if (!C1AB14_Accumulate(clip, phase, 1, local, clip->bones)) return 0;
    for (i = 0; i < clip->bones; ++i) mapped[r->map[i]] = local[i];
    return C1AW14_Build(r->skeleton, mapped, r->skeleton->source.boneCount, pose);
}
#endif
