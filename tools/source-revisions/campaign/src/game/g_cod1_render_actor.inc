/* render_test owns the placement, not a campaign AI or a running script.
 * Validate the actual ordered DObj and XAnim at spawn. Publish the regular
 * generic_human source tree. There is no model-only fallback on rejection. */
#include "source_pose_wire.h"
#include "source_walk_wire.h"
#include "../qcommon/cod1_actor_source_channels14.h"

typedef struct {
    unsigned id, fps, intervals, loop;
} grtClip_t;

typedef struct {
    GscEntityRef owner;
    int modelIndex, config;
    unsigned count;
    grtClip_t clip[2];
} grtActor_t;

static int GRT_Current(const GscEntityRef *owner, int tick) {
    return level.time == tick && G_Cod1EntitySameAllocation(owner);
}

/* Never claim a populated campaign slot or the private jumper index. */
static int GRT_Config(const GscEntityRef *owner, int tick, const char *text, int current) {
    char actual[1024];
    int empty = 0;
    unsigned i;
    if (!GRT_Current(owner, tick)) return 0;
    if (current) {
        if (!C1TAW_ConfigValid(current)) return 0;
        trap_GetConfigstring(current, actual, sizeof(actual));
        return GRT_Current(owner, tick) && !strcmp(actual, text) ? current : 0;
    }
    for (i = 0; i < MAX_COD1_ACTOR_CONFIGS; ++i) {
        int index = C1TAW_ConfigIndex(i);
        trap_GetConfigstring(index, actual, sizeof(actual));
        if (!GRT_Current(owner, tick)) return 0;
        if (!strcmp(actual, text)) return index;
        if (!empty && !*actual) empty = index;
    }
    if (!empty) return 0;
    trap_GetConfigstring(empty, actual, sizeof(actual));
    if (*actual || !GRT_Current(owner, tick)) return 0;
    trap_SetConfigstring(empty, text);
    if (!GRT_Current(owner, tick)) return 0;
    trap_GetConfigstring(empty, actual, sizeof(actual));
    return GRT_Current(owner, tick) && !strcmp(text, actual) ? empty : 0;
}

static int GRT_Model(int index, const char *name) {
    char actual[1024];
    if (index <= 0 || index >= MAX_MODELS) return 0;
    trap_GetConfigstring(CS_MODELS + index, actual, sizeof(actual));
    return !Q_stricmpn(actual, "xmodel/", 7) && !Q_stricmp(actual + 7, name);
}

static int GRT_NameChar(unsigned char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
           (c >= '0' && c <= '9') || c == '_' || c == '-';
}

static int GRT_Composition(const char *model, char text[1024], cod1TurretActorResourceState_t *def) {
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
        } else if (!GRT_NameChar(c)) return 0;
        text[++used] = (char)c;
    }
    if (!tag) text[++used] = '@';
    text[used + 1] = 0;
    return C1TAW_Composition(text, def);
}

static void *GRT_Read(const char *folder, const char *name, size_t *size) {
    fileHandle_t file = 0;
    char path[128];
    void *bytes = NULL;
    int n = snprintf(path, sizeof(path), "%s/%s", folder, name);
    if (n <= 0 || n >= (int)sizeof(path)) return NULL;
    n = trap_FS_FOpenFile(path, &file, FS_READ);
    if (!file) return NULL;
    if (n > 0 && n <= 16 * 1024 * 1024) {
        bytes = malloc(n);
        if (bytes && trap_FS_ReadCount(bytes, n, file) != n) {
            free(bytes);
            bytes = NULL;
        }
    }
    trap_FS_FCloseFile(file);
    if (bytes) *size = (size_t)n;
    return bytes;
}

static c1ad14Resource_t *GRT_DObj(const cod1TurretActorResourceState_t *def) {
    c1at14Input_t in[8] = {0};
    c1ad14Resource_t *dobj = NULL;
    char parts[8][64];
    int i;
    for (i = 0; i < def->partCount; ++i) {
        c1mrModelHeader_t header;
        in[i].modelName = def->model[i];
        in[i].tag = def->tag[i];
        in[i].model = GRT_Read("xmodel", in[i].modelName, &in[i].modelBytes);
        if (!in[i].model || !C1MR_DecodeModel(in[i].model, in[i].modelBytes, &header) ||
            !C1TAW_Name(header.lodName[0])) goto done;
        strcpy(parts[i], header.lodName[0]);
        in[i].partsName = parts[i];
        in[i].parts = GRT_Read("xmodelparts", parts[i], &in[i].partsBytes);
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

static int GRT_Clip(const c1ad14Resource_t *dobj, const char *name, grtClip_t *out) {
    unsigned char map[128];
    c1ab14Clip_t *clip = NULL;
    unsigned i;
    size_t n;
    int ok = 0;
    void *raw = GRT_Read("xanim", name, &n);
    if (raw && C1AB14_Decode(raw, n, &clip) && clip->fps && C1ASC14_Map(dobj, clip, map)) {
        for (i = 0; i < clip->bones; ++i) {
            if (map[i] >= dobj->assembly->topology.boneCount) continue;
            out->fps = clip->fps;
            out->intervals = clip->intervals;
            out->loop = clip->flags & 1u;
            ok = 1;
            break;
        }
    }
    C1AB14_Free(clip);
    free(raw);
    return ok;
}

/* Bind, one leaf, or two equally weighted leaves. All source parents stay
 * present. Exclusive branch weights split at their actual common parent. */
static int GRT_Clips(grtActor_t *actor, const char *anim, int reset) {
    unsigned count = 0;
    while (*anim) {
        const char *end = strchr(anim, '+');
        size_t len = end ? (size_t)(end - anim) : strlen(anim);
        unsigned id;
        if (count >= 2 || !len || len >= MAX_QPATH || (end && !end[1])) return 0;
        if (reset) {
            for (id = 0; id < C1ASP14_RESOURCES; ++id) {
                if (strlen(c1asp14Name[id]) == len && !Q_stricmpn(c1asp14Name[id], anim, (int)len)) break;
            }
            if (id == C1ASP14_RESOURCES || c1asp14Source[id] == 892 ||
                (count && actor->clip[0].id == id)) return 0;
            actor->clip[count].id = id;
        } else {
            if (count >= actor->count) return 0;
            id = actor->clip[count].id;
            if (strlen(c1asp14Name[id]) != len || Q_stricmpn(c1asp14Name[id], anim, (int)len)) return 0;
        }
        ++count;
        if (!end) break;
        anim = end + 1;
    }
    if (reset) actor->count = count;
    return count == actor->count;
}

static int GRT_Packet(const grtActor_t *actor, int elapsed, c1asp14Packet_t *p) {
    unsigned i, j;
    memset(p, 0, sizeof(*p));
    p->count = 1;
    p->weight[0] = 1;
    for (i = 0; i < actor->count; ++i) {
        const grtClip_t *clip = &actor->clip[i];
        unsigned leaf = c1asp14Source[clip->id], source = leaf;
        uint64_t time = (uint64_t)elapsed * clip->fps, span = (uint64_t)clip->intervals * 1000;
        if (span && clip->loop) time %= span;
        if (time > span) time = span;
        while (source) {
            for (j = 1; j < p->count && p->source[j] < source; ++j) {}
            if (j < p->count && p->source[j] == source) break;
            if (p->count >= C1ASP14_MAX) return 0;
            memmove(p->source + j + 1, p->source + j, (p->count - j) * sizeof(*p->source));
            memmove(p->phase + j + 1, p->phase + j, (p->count - j) * sizeof(*p->phase));
            p->source[j] = source;
            p->phase[j] = (source == leaf && span) ? (float)((double)time / span) : 0;
            ++p->count;
            source = c1asp14Definition[source].parent;
        }
    }
    for (i = 1; i < p->count; ++i) {
        p->weight[i] = 1;
        for (j = 1; j < i; ++j) {
            if (c1asp14Definition[p->source[i]].parent == c1asp14Definition[p->source[j]].parent)
                p->weight[i] = p->weight[j] = .5f;
        }
    }
    return 1;
}

static int G_RenderTestActor(gentity_t *ent, const char *model, const char *anim, int elapsed, int reset) {
    static grtActor_t actors[MAX_GENTITIES];
    grtActor_t next = {0};
    cod1TurretActorResourceState_t def;
    c1asp14Packet_t packet;
    GscEntityRef owner;
    entityState_t before, wire;
    char text[1024];
    int tick = level.time;
    if (!model || !anim || elapsed < 0 || tick < 0 || !G_Cod1EntityCapture(ent, &owner) ||
        ent->client || !GRT_Composition(model, text, &def)) return 0;
    before = ent->s;
    if (!GRT_Model(before.modelindex, def.model[0]) || !GRT_Current(&owner, tick)) return 0;
    if (reset) {
        c1ad14Resource_t *dobj;
        unsigned i;
        next.owner = owner;
        next.modelIndex = before.modelindex;
        if (!GRT_Clips(&next, anim, 1)) return 0;
        dobj = GRT_DObj(&def);
        if (!dobj) return 0;
        for (i = 0; i < next.count; ++i) {
            if (!GRT_Clip(dobj, c1asp14Name[next.clip[i].id], next.clip + i)) break;
        }
        C1AD14_Free(dobj);
        if (i != next.count) return 0;
    } else {
        next = actors[owner.slot];
        if (next.owner.epoch != owner.epoch || next.owner.generation != owner.generation ||
            next.modelIndex != before.modelindex || !GRT_Clips(&next, anim, 0)) return 0;
    }
    if (!GRT_Packet(&next, elapsed, &packet)) return 0;
    wire = before;
    C1SourceWalkClear(&wire);
    wire.eType = ET_GENERAL;
    wire.pos.trType = wire.apos.trType = TR_STATIONARY;
    wire.cod1TurretVersion = 0;
    wire.cod1TurretEpochLo = (int)(uint32_t)owner.epoch;
    wire.cod1TurretEpochHi = (int)(owner.epoch >> 32);
    wire.cod1TurretActorVersion = COD1_SOURCE_POSE_WIRE_VERSION;
    wire.cod1TurretActorGeneration = owner.generation;
    wire.cod1TurretActorGun = -1;
    wire.cod1TurretActorGunGeneration = 0;
    wire.cod1TurretActorTick = tick;
    wire.cod1TurretActorFlags = 1;
    wire.frame = 0;
    if (!C1SourcePoseWireWrite(&wire, &packet)) return 0;
    next.config = GRT_Config(&owner, tick, text, next.config);
    wire.cod1TurretActorConfig = next.config;
    if (!next.config || !C1SourcePoseWireValid(&wire, tick) || !GRT_Current(&owner, tick) ||
        memcmp(&before, &ent->s, sizeof(before))) return 0;
    ent->s = wire;
    actors[owner.slot] = next;
    return 1;
}
