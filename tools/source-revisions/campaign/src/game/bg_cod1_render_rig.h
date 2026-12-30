/* Ordered XModel rig carried in the existing script_model snapshot.
 * Identity and time belong to the entity. Only immutable source data and
 * the clip-to-skeleton map may be shared across different owners. */
#ifndef BG_COD1_RENDER_RIG_H
#define BG_COD1_RENDER_RIG_H
#include "bg_cod1_script_entity.h"
#include "bg_cod1_turret_actor_wire.h"
#include "../qcommon/cod1_actor_source_channels14.h"
#ifdef GAMEDLL
#include "../qcommon/cod1_actor_root14.h"
#endif

#define C1RIG14_MARKER 0x52494731
#define C1RIG14_TEXT 1024
typedef struct {
    char model[MAX_QPATH], anim[MAX_QPATH];
    /* The base skeleton is borrowed from dobj for multi-part resources.
     * Single models retain their compact skeleton and original clip map. */
    c1aw14Skeleton_t *skeleton;
    c1ad14Resource_t *dobj;
    char *composition;
    unsigned unmapped;
    c1ab14Clip_t *clip;
#ifdef GAMEDLL
    c1ar14Sample_t start;
    int fixedRoot;
#endif
    unsigned char map[128];
} c1rig14Resource_t;

typedef void *(*c1rig14Read_t)(const char *, const char *, size_t *);

static int C1RIG14_NameChar(unsigned char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
           (c >= '0' && c <= '9') || c == '_' || c == '-';
}

static int C1RIG14_Composition(const char *model, char text[1024], cod1TurretActorResourceState_t *def) {
    size_t used = 5;
    int tag = 0;
    memcpy(text, "c1ta1|", 6);
    while (*model) {
        unsigned char c = (unsigned char)*model++;
        if (used + 4 >= 1024) return 0;
        if (c == '|') {
            if (!tag) text[++used] = '@';
            tag = 0;
        } else if (c == '@') {
            if (tag || !*model || *model == '|') return 0;
            tag = 1;
        } else if (!C1RIG14_NameChar(c)) return 0;
        text[++used] = (char)c;
    }
    if (!tag) text[++used] = '@';
    text[used + 1] = 0;
    return C1TAW_Composition(text, def);
}

static c1ad14Resource_t *C1RIG14_DObj(const cod1TurretActorResourceState_t *def, c1rig14Read_t read) {
    c1at14Input_t in[8] = {0};
    c1ad14Resource_t *dobj = NULL;
    char parts[8][64];
    int i;
    for (i = 0; i < def->partCount; ++i) {
        c1mrModelHeader_t header;
        in[i].modelName = def->model[i];
        in[i].tag = def->tag[i];
        in[i].model = read("xmodel", in[i].modelName, &in[i].modelBytes);
        if (!in[i].model || !C1MR_DecodeModel(in[i].model, in[i].modelBytes, &header) ||
            !C1TAW_Name(header.lodName[0])) goto done;
        strcpy(parts[i], header.lodName[0]);
        in[i].partsName = parts[i];
        in[i].parts = read("xmodelparts", parts[i], &in[i].partsBytes);
        if (!in[i].parts) goto done;
    }
    C1AD14_Create(in, def->partCount, &dobj);
done:
    for (i = 0; i < def->partCount; ++i) {
        free((void *)in[i].model);
        free((void *)in[i].parts);
    }
    return dobj;
}

static int C1RIG14_Name(const char *s) {
    unsigned i;
    if (!s || !*s) return 0;
    for (i = 0; i < MAX_QPATH && s[i]; ++i) {
        if (!C1RIG14_NameChar((unsigned char)s[i])) return 0;
    }
    return i < MAX_QPATH;
}

static const char *C1RIG14_Model(const c1rig14Resource_t *r) {
    return r->composition ? r->composition : r->model;
}

static int C1RIG14_Primary(const char *model, char primary[MAX_QPATH]) {
    size_t n = strcspn(model, "|");
    if (!n || n >= MAX_QPATH) return 0;
    memcpy(primary, model, n);
    primary[n] = 0;
    return C1RIG14_Name(primary);
}

/* Version one remains byte-identical for a single model. Version two
 * carries the entire ordered description and one terminal XAnim name. */
static int C1RIG14_Text(const char *model, const char *anim, char text[C1RIG14_TEXT]) {
    int length, multi;
    if (!model || !C1RIG14_Name(anim)) return 0;
    multi = strchr(model, '|') != NULL;
    if (multi) {
        char composition[1024];
        cod1TurretActorResourceState_t def;
        if (!C1RIG14_Composition(model, composition, &def)) return 0;
    } else if (!C1RIG14_Name(model)) return 0;
    length = snprintf(text, C1RIG14_TEXT, multi ? "c1rig2|%s|%s" : "c1rig1|%s|%s", model, anim);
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
    if (r->dobj) C1AD14_Free(r->dobj);
    else C1AW14_Free(r->skeleton);
    free(r->composition);
    memset(r, 0, sizeof(*r));
}

/* An empty clip is permitted only for an explicit bind-space tag query.
 * Both the publisher and the snapshot parser require a named XAnim. */
static int C1RIG14_Load(c1rig14Resource_t *out, const char *model, const char *anim,
                        c1rig14Read_t read) {
    c1rig14Resource_t r = {0};
    c1mrModelHeader_t header;
    size_t n;
    void *raw = NULL;
    if (!model || !anim || (*anim && !C1RIG14_Name(anim))) return 0;
    if (strchr(model, '|')) {
        cod1TurretActorResourceState_t def;
        char text[1024];
        if (!*anim || !C1RIG14_Composition(model, text, &def)) return 0;
        r.dobj = C1RIG14_DObj(&def, read);
        if (!r.dobj) goto failed;
        r.skeleton = r.dobj->raw[0];
        r.composition = malloc(strlen(model) + 1);
        if (!r.composition) goto failed;
        strcpy(r.composition, model);
        strcpy(r.model, def.model[0]);
    } else {
        if (!C1RIG14_Name(model)) return 0;
        raw = read("xmodel", model, &n);
        if (!raw || !C1MR_DecodeModel(raw, n, &header) || !C1TAW_Name(header.lodName[0])) goto failed;
        free(raw);
        raw = read("xmodelparts", header.lodName[0], &n);
        if (!raw || !C1AW14_Decode(raw, n, &r.skeleton)) goto failed;
        strcpy(r.model, model);
    }
    if (*anim) {
        free(raw);
        raw = read("xanim", anim, &n);
        if (!raw || !C1AB14_Decode(raw, n, &r.clip) || !r.clip->fps) goto failed;
#ifdef GAMEDLL
        /* The body decoder strips root motion. A stationary scripted attachment
         * needs the independent root from exactly the same bytes. Retain only
         * a validated constant track, never approximate a moving one. */
        if (r.clip->flags & 2u) {
            c1ar14Root_t *delta = NULL;
            r.fixedRoot = C1AR14_Decode(raw, n, &delta) && delta->fps == r.clip->fps &&
                delta->intervals == r.clip->intervals && delta->bones == r.clip->bones &&
                delta->rotationKeys <= 1 && delta->translationKeys <= 1 &&
                C1AR14_SampleRaw(delta, 0, &r.start);
            C1AR14_Free(delta);
        }
#endif
        /* Native DObj channels may target bones absent from a given assembly.
         * Keep the established sentinel, reject an entirely unrelated clip,
         * and report partial binding separately from full binding. */
        if (r.dobj) {
            unsigned i;
            if (!C1ASC14_Map(r.dobj, r.clip, r.map)) goto failed;
            for (i = 0; i < r.clip->bones; ++i) if (r.map[i] == 127) ++r.unmapped;
            if (r.unmapped == r.clip->bones) goto failed;
        } else if (!C1AW14_Map(r.skeleton, r.clip, r.map)) goto failed;
    }
    free(raw);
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
    for (i = 0; i < clip->bones; ++i) {
        if (r->map[i] != 127) mapped[r->map[i]] = local[i];
    }
    if (r->dobj) return C1AD14_Build(r->dobj, mapped, r->dobj->assembly->topology.boneCount, pose);
    return C1AW14_Build(r->skeleton, mapped, r->skeleton->source.boneCount, pose);
}
#endif
